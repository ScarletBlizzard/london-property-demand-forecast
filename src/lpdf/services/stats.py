from collections import defaultdict
from datetime import datetime

import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lpdf.database.models import RequestLog
from lpdf.schemas.stats import LatencyStats, RouteStats, StatsResponse


async def record_request(
    session: AsyncSession,
    method: str,
    route: str,
    status_code: int,
    duration_ms: float,
) -> None:
    session.add(
        RequestLog(
            method=method,
            route=route,
            status_code=status_code,
            duration_ms=duration_ms,
        )
    )
    await session.commit()


def _latency(durations: list[float], statuses: list[int]) -> LatencyStats:
    if not durations:
        return LatencyStats(
            count=0, error_count=0, mean_ms=None, p50_ms=None, p95_ms=None, p99_ms=None
        )
    p50, p95, p99 = np.percentile(durations, [50, 95, 99])
    return LatencyStats(
        count=len(durations),
        error_count=sum(status >= 400 for status in statuses),
        mean_ms=round(float(np.mean(durations)), 3),
        p50_ms=round(float(p50), 3),
        p95_ms=round(float(p95), 3),
        p99_ms=round(float(p99), 3),
    )


async def compute_stats(
    session: AsyncSession, since: datetime | None = None
) -> StatsResponse:
    """Считает квантили в Python: percentile_cont есть в Postgres, но не в SQLite тестов."""
    query = select(
        RequestLog.method,
        RequestLog.route,
        RequestLog.status_code,
        RequestLog.duration_ms,
    )
    if since is not None:
        query = query.where(RequestLog.created_at >= since)

    rows = (await session.execute(query)).all()

    groups: defaultdict[tuple[str, str], tuple[list[float], list[int]]] = defaultdict(
        lambda: ([], [])
    )
    for method, route, status_code, duration_ms in rows:
        durations, statuses = groups[(method, route)]
        durations.append(duration_ms)
        statuses.append(status_code)

    routes = [
        RouteStats(
            method=method,
            route=route,
            **_latency(durations, statuses).model_dump(),
        )
        for (method, route), (durations, statuses) in sorted(groups.items())
    ]

    return StatsResponse(
        since=since,
        total=_latency(
            [row.duration_ms for row in rows], [row.status_code for row in rows]
        ),
        routes=routes,
    )
