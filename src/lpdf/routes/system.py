from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from lpdf.database.session import get_session
from lpdf.schemas.system import (
    HealthResponse,
    InfoResponse,
    ModelInfoResponse,
)
from lpdf.services.forecaster import Forecaster, get_forecaster

router = APIRouter(tags=["Сервис"])


@router.get("/info", response_model=InfoResponse)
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


@router.get(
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
