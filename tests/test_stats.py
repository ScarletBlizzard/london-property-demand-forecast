from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from lpdf.database.models import RequestLog
from lpdf.services.stats import _latency, compute_stats, record_request

EMPTY = {
    "count": 0,
    "error_count": 0,
    "mean_ms": None,
    "p50_ms": None,
    "p95_ms": None,
    "p99_ms": None,
}


def log(method, route, status_code, duration_ms, created_at=None):
    row = RequestLog(
        method=method, route=route, status_code=status_code, duration_ms=duration_ms
    )
    if created_at is not None:
        row.created_at = created_at
    return row


async def add_logs(session, *rows):
    session.add_all(rows)
    await session.commit()


# _latency: чистая функция, БД не нужна


def test_latency_without_calls():
    assert _latency([], []).model_dump() == EMPTY


def test_latency_counts_errors_and_quantiles():
    # Квантили с линейной интерполяцией: p95 = 40 + 0.8 * (100 - 40), p99 = 40 + 0.96 * 60.
    stats = _latency([10, 20, 30, 40, 100], [200, 201, 404, 500, 200])

    assert stats.model_dump() == {
        "count": 5,
        "error_count": 2,  # 404 и 500; 2xx ошибками не считаются
        "mean_ms": 40.0,
        "p50_ms": 30.0,
        "p95_ms": 88.0,
        "p99_ms": 97.6,
    }


@pytest.mark.parametrize("status, errors", [(399, 0), (400, 1)])
def test_latency_error_threshold_is_400(status, errors):
    assert _latency([1.0], [status]).error_count == errors


def test_latency_single_call_and_rounding():
    stats = _latency([1.23456], [200])

    assert stats.count == 1
    assert stats.mean_ms == stats.p50_ms == stats.p95_ms == stats.p99_ms == 1.235


# record_request и compute_stats работают с БД


@pytest.mark.anyio
async def test_record_request_saves_call(session):
    await record_request(
        session,
        method="GET",
        route="/history/{history_id}",
        status_code=404,
        duration_ms=12.5,
    )

    row = (await session.scalars(select(RequestLog))).one()
    assert (row.method, row.route, row.status_code, row.duration_ms) == (
        "GET",
        "/history/{history_id}",
        404,
        12.5,
    )
    assert row.created_at is not None


@pytest.mark.anyio
async def test_compute_stats_without_calls(session):
    stats = await compute_stats(session)

    assert stats.since is None
    assert stats.total.model_dump() == EMPTY
    assert stats.routes == []


@pytest.mark.anyio
async def test_compute_stats_groups_by_method_and_route(session):
    await add_logs(
        session,
        log("POST", "/forward", 201, 30.0),
        log("GET", "/history", 200, 10.0),
        log("GET", "/history/{history_id}", 403, 5.0),
        log("GET", "/history", 404, 20.0),
        log("DELETE", "/history", 200, 8.0),
    )

    stats = await compute_stats(session)

    # Маршруты отсортированы по (метод, шаблон пути).
    summary = [
        (route.method, route.route, route.count, route.error_count, route.mean_ms)
        for route in stats.routes
    ]
    assert summary == [
        ("DELETE", "/history", 1, 0, 8.0),
        ("GET", "/history", 2, 1, 15.0),
        ("GET", "/history/{history_id}", 1, 1, 5.0),
        ("POST", "/forward", 1, 0, 30.0),
    ]
    assert stats.total.count == 5
    assert stats.total.error_count == 2
    assert stats.total.mean_ms == 14.6


@pytest.mark.anyio
async def test_compute_stats_since(session):
    # В SQLite часовой пояс не хранится, поэтому все даты в тесте в UTC.
    await add_logs(
        session,
        log("GET", "/history", 200, 10.0, created_at=datetime(2026, 1, 1, tzinfo=UTC)),
        log("GET", "/history", 500, 30.0, created_at=datetime(2026, 6, 1, tzinfo=UTC)),
        log("GET", "/me", 200, 50.0, created_at=datetime(2026, 7, 1, tzinfo=UTC)),
    )
    since = datetime(2026, 3, 1, tzinfo=UTC)

    stats = await compute_stats(session, since)

    assert stats.since == since
    assert stats.total.count == 2
    assert [
        (route.route, route.count, route.error_count) for route in stats.routes
    ] == [
        ("/history", 1, 1),
        ("/me", 1, 0),
    ]
