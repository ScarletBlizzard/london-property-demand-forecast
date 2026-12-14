from datetime import date

from pydantic import BaseModel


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
