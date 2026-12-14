from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from lpdf.forecaster import Forecaster

app = FastAPI(title="London Property Demand Forecast")
forecaster = Forecaster()


def get_forecaster() -> Forecaster:
    return forecaster


class ForecastRequest(BaseModel):
    borough: str = Field(min_length=1)
    months: int = Field(default=6, ge=1, le=24)


@app.get("/ping")
async def ping():
    return {"status": "ok"}


@app.post("/forward")
async def forward(
    data: ForecastRequest,
    model: Annotated[
        Forecaster, Depends(get_forecaster)
    ],  # грязнулька для того, чтобы RUFF не ругался на B008
):
    if data.borough not in model.history.borough.values:
        raise HTTPException(
            status_code=404,
            detail="Район не найден",
        )

    return data.model_dump()
