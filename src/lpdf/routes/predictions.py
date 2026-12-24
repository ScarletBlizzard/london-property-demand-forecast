from typing import Annotated

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from lpdf.database.models import History, User
from lpdf.database.session import get_session
from lpdf.schemas.predictions import (
    ForecastPoint,
    ForecastRequest,
    PredictionResponse,
)
from lpdf.security.jwt import current_user
from lpdf.services.forecaster import Forecaster, get_forecaster

router = APIRouter(tags=["Прогнозы"])


@router.post("/forward", response_model=PredictionResponse, status_code=201)
async def forward(
    data: ForecastRequest,
    model: Annotated[Forecaster, Depends(get_forecaster)],
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[User, Depends(current_user)],
) -> PredictionResponse:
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
            sales_count=float(sales_count),
            price_median=float(price_median),
        )
        for month, sales_count, price_median in zip(
            pd.DatetimeIndex(prediction.index),
            prediction.sales_count,
            prediction.price_median,
        )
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
