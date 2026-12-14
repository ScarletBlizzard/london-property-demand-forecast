from datetime import date

from pydantic import BaseModel, Field


class ForecastRequest(BaseModel):
    borough: str = Field(min_length=1)
    months: int = Field(default=6, ge=1, le=24)


class ForecastPoint(BaseModel):
    month: date
    sales_count: float = Field(ge=0)
    price_median: float = Field(gt=0)


class PredictionResponse(BaseModel):
    id: int
    borough: str
    months: int
    points: list[ForecastPoint]
