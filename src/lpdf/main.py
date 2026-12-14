from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from lpdf.auth import current_user, make_token, pwd
from lpdf.db import get_session
from lpdf.forecaster import Forecaster
from lpdf.models import Forecast, User

app = FastAPI(title="London Property Demand Forecast")
forecaster = Forecaster()


def get_forecaster() -> Forecaster:
    return forecaster


# Схемы Pydantic


class ForecastRequest(BaseModel):
    borough: str = Field(min_length=1)
    months: int = Field(default=6, ge=1, le=24)


class ForecastResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )  # from_attributes=True позволяет Pydantic читать поля из атрибутов ORM-объекта

    id: int
    borough: str
    months: int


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


@app.get("/ping")
async def ping():
    return {"status": "ok"}


@app.post("/forward", status_code=201)
async def forward(
    data: ForecastRequest,
    model: Annotated[Forecaster, Depends(get_forecaster)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    if data.borough not in model.history.borough.values:
        raise HTTPException(
            status_code=404,
            detail="Район не найден",
        )

    forecast = Forecast(
        borough=data.borough,
        months=data.months,
    )

    session.add(forecast)
    await session.commit()

    # читать их после коммита как раз позволяет expire_on_commit=False
    return {
        "id": forecast.id,
        "borough": forecast.borough,
        "months": forecast.months,
    }


@app.get("/history", response_model=list[ForecastResponse])
async def get_history(
    session: Annotated[AsyncSession, Depends(get_session)],
):
    result = await session.scalars(select(Forecast).order_by(Forecast.id))
    return result.all()


@app.get("/history/{forecast_id}", response_model=ForecastResponse)
async def get_forecast(
    forecast_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    forecast = await session.get(Forecast, forecast_id)

    if forecast is None:
        raise HTTPException(
            status_code=404,
            detail="Запись истории не найдена",
        )

    return forecast


@app.delete(
    "/history/{forecast_id}",
    status_code=204,
    dependencies=[Depends(current_user)],  # проверка пользака перед обработкой
)
async def delete_forecast(
    forecast_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
):
    forecast = await session.get(Forecast, forecast_id)

    if forecast is None:
        raise HTTPException(
            status_code=404,
            detail="Запись истории не найдена",
        )

    await session.delete(forecast)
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


@app.get("/db-check")
async def db_check(
    session: Annotated[AsyncSession, Depends(get_session)],
):
    result = await session.execute(text("SELECT 1"))
    return {"result": result.scalar_one()}
