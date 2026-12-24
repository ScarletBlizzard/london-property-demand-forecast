from datetime import datetime

from pydantic import BaseModel


class LatencyStats(BaseModel):
    count: int
    error_count: int  # ответы со статусом >= 400
    mean_ms: float | None  # None, если вызовов не было
    p50_ms: float | None
    p95_ms: float | None
    p99_ms: float | None


class RouteStats(LatencyStats):
    method: str
    route: str


class StatsResponse(BaseModel):
    since: datetime | None
    total: LatencyStats
    routes: list[RouteStats]
