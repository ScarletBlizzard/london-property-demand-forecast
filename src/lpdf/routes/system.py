from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from lpdf.database.session import get_session
from lpdf.schemas.stats import StatsResponse
from lpdf.schemas.system import (
    HealthResponse,
    InfoResponse,
    ModelInfoResponse,
    ModelsResponse,
)
from lpdf.services.forecaster import Forecaster, get_forecaster
from lpdf.services.stats import compute_stats

router = APIRouter(tags=["Сервис"])


def _describe_models(model: Forecaster) -> list[ModelInfoResponse]:
    return [
        ModelInfoResponse(
            target=target,
            model_type=type(
                saved["model"]
            ).__name__,  # получаем название класса обученной модели
            sha256=model.model_hashes[target],
            file=model.model_files[target].as_posix(),
        )
        for target, saved in model.models.items()
    ]


@router.get("/info", response_model=InfoResponse)
async def info(
    model: Annotated[Forecaster, Depends(get_forecaster)],
) -> InfoResponse:
    return InfoResponse(
        description="Прогноз числа продаж и медианной цены жилья по районам Лондона.",
        models=_describe_models(model),
        history_end=model.history.month.max().date(),
        limitations=[
            "Прогноз начинается после последнего месяца истории, а не текущей даты.",
            "Внешние признаки остаются на последнем доступном уровне.",
            "После шестого месяца лаги включают предыдущие прогнозы модели.",
        ],
    )


@router.get("/models", response_model=ModelsResponse)
async def models(
    model: Annotated[Forecaster, Depends(get_forecaster)],
) -> ModelsResponse:
    return ModelsResponse(
        history_end=model.history.month.max().date(),
        models=_describe_models(model),
    )


@router.get("/stats", response_model=StatsResponse)
async def stats(
    session: Annotated[AsyncSession, Depends(get_session)],
    since: Annotated[
        datetime | None,
        Query(description="Учитывать только вызовы начиная с этого момента"),
    ] = None,
) -> StatsResponse:
    """Число вызовов, ошибок и квантили времени ответа по маршрутам (служебные не учитываются)."""
    return await compute_stats(session, since)


@router.get(
    "/health",
    response_model=HealthResponse,
    responses={503: {"description": "База данных недоступна"}},
)
async def health(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> HealthResponse:
    try:
        await session.execute(text("SELECT 1"))
    except SQLAlchemyError, OSError:  # OSError - чтобы сетевые соединения поймать
        raise HTTPException(
            status_code=503,
            detail="БД недоступна",
        ) from None

    return HealthResponse(status="ok")
