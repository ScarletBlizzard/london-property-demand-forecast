from pydantic import BaseModel, ConfigDict

from lpdf.schemas.predictions import ForecastPoint


class HistoryItemResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )  # from_attributes=True позволяет Pydantic читать поля из атрибутов ORM-объекта

    id: int
    borough: str
    months: int
    points: list[ForecastPoint]


class DeleteHistoryResponse(BaseModel):
    deleted: int
