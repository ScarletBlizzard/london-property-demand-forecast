from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Response
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from lpdf.auth import current_user, make_token, pwd
from lpdf.db import get_session
from lpdf.forecaster import Forecaster
from lpdf.models import History, User

app = FastAPI(title="London Property Demand Forecast")
forecaster = Forecaster()


def get_forecaster() -> Forecaster:
    return forecaster


# Схемы Pydantic


class ForecastRequest(BaseModel):
    borough: str = Field(min_length=1)
    months: int = Field(default=6, ge=1, le=24)


# описывает прогноз на один месяц
class ForecastPoint(BaseModel):
    month: date
    sales_count: float = Field(ge=0)
    price_median: float = Field(gt=0)


class PredictionResponse(BaseModel):
    id: int
    borough: str
    months: int
    points: list[ForecastPoint]


class HistoryItemResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )  # from_attributes=True позволяет Pydantic читать поля из атрибутов ORM-объекта

    id: int
    borough: str
    months: int
    points: list[ForecastPoint]


class UserRequest(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1)
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ModelInfoResponse(BaseModel):
    target: str
    model_type: str
    sha256: str


class InfoResponse(BaseModel):
    description: str
    models: list[ModelInfoResponse]
    history_end: date
    limitations: list[str]


class HealthResponse(BaseModel):
    status: str


@app.post("/forward", response_model=PredictionResponse, status_code=201)
async def forward(
    data: ForecastRequest,
    model: Annotated[Forecaster, Depends(get_forecaster)],
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[User, Depends(current_user)],
):
    if data.borough not in model.history.borough.values:
        raise HTTPException(
            status_code=404,
            detail="Район не найден",
        )

    # выполним синхронный model.predict() в отдельном потоке
    prediction = await run_in_threadpool(
        model.predict,
        data.borough,
        data.months,
    )

    # собираем каждый месяц прогноза
    points = [
        ForecastPoint(
            month=month.date(),
            sales_count=float(row.sales_count),
            price_median=float(row.price_median),
        )
        for month, row in prediction.iterrows()
    ]

    # сохраняем в историю прогнозов
    history = History(
        borough=data.borough,
        months=data.months,
        points=[
            point.model_dump(mode="json") for point in points
        ],  # сериализуем точки в json
        user_id=user.id,
    )

    session.add(history)
    await session.commit()

    return PredictionResponse(
        id=history.id,
        borough=history.borough,
        months=history.months,
        points=points,
    )


@app.get("/history", response_model=list[HistoryItemResponse])
async def get_history(
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[User, Depends(current_user)],
    borough: Annotated[str | None, Query(min_length=1)] = None,  # можно не указывать
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    query = select(History).where(History.user_id == user.id)

    if borough is not None:
        query = query.where(History.borough == borough)

    query = (
        query.order_by(History.id.desc())  # сначала новые записи
        .limit(limit)
        .offset(offset)
    )

    result = await session.scalars(query)
    return result.all()


@app.get("/history/{history_id}", response_model=HistoryItemResponse)
async def get_history_item(
    history_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[User, Depends(current_user)],
):
    history = await session.scalar(
        select(History).where(
            History.id == history_id,
            History.user_id == user.id,
        )
    )

    if history is None:
        raise HTTPException(
            status_code=404,
            detail="Запись истории не найдена",
        )

    return history


@app.delete("/history/{history_id}", status_code=204)
async def delete_history(
    history_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[User, Depends(current_user)],
):
    history = await session.scalar(
        select(History).where(
            History.id == history_id,
            History.user_id == user.id,
        )
    )

    if history is None:
        raise HTTPException(
            status_code=404,
            detail="Запись истории не найдена",
        )

    await session.delete(history)
    await session.commit()

    return Response(status_code=204)


@app.post("/users", response_model=UserResponse, status_code=201)
async def create_user(
    data: UserRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    user = User(
        email=str(data.email),
        name=data.name,
        hashed_password=pwd.hash(
            data.password
        ),  # превращает полученный пароль в хеш перед сохранением
    )

    session.add(user)

    try:
        await session.commit()
    except IntegrityError:  # повторный email нарушает ограничение unique=True
        await session.rollback()  # в этом случае откатываем транзакцию
        raise HTTPException(
            status_code=409,
            detail="Пользователь с таким email уже существует",
        ) from None

    return user


@app.post("/login", response_model=TokenResponse)
async def login(
    form: Annotated[
        OAuth2PasswordRequestForm, Depends()
    ],  # читает логин и пароль из формы, а не JSON
    session: Annotated[AsyncSession, Depends(get_session)],
):
    user = await session.scalar(
        select(User).where(User.email == form.username)  # ищем пользаков по email
    )

    if user is None or not pwd.verify(
        form.password, user.hashed_password
    ):  # + проверяем пароль по сохраненному хешу
        raise HTTPException(
            status_code=401,
            detail="Неверный email, пароль, либо такого пользователя не существует",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenResponse(
        access_token=make_token(user.email)
    )  # если все ок - выдаем токен пользаку


@app.get("/me", response_model=UserResponse)
async def me(
    user: Annotated[User, Depends(current_user)],
):
    return user


@app.get("/info", response_model=InfoResponse)
async def info(
    model: Annotated[Forecaster, Depends(get_forecaster)],
):
    return InfoResponse(
        description="Прогноз числа продаж и медианной цены жилья по районам Лондона.",
        models=[
            ModelInfoResponse(
                target=target,
                model_type=type(
                    saved["model"]
                ).__name__,  # получаем название класса обученной модели
                sha256=model.model_hashes[target],
            )
            for target, saved in model.models.items()
        ],
        history_end=model.history.month.max().date(),
        limitations=[
            "Прогноз начинается после последнего месяца истории, а не текущей даты.",
            "Внешние признаки остаются на последнем доступном уровне.",
            "После шестого месяца лаги включают предыдущие прогнозы модели.",
        ],
    )


@app.get(
    "/health",
    response_model=HealthResponse,
    responses={503: {"description": "База данных недоступна"}},
)
async def health(
    session: Annotated[AsyncSession, Depends(get_session)],
):
    try:
        await session.execute(text("SELECT 1"))
    except SQLAlchemyError, OSError:  # OSError - чтобы сетевые соединения поймать
        raise HTTPException(
            status_code=503,
            detail="БД недоступна",
        ) from None

    return HealthResponse(status="ok")
