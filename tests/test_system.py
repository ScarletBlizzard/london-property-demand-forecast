from datetime import UTC, datetime

import pytest
from sqlalchemy.exc import OperationalError

from lpdf.database.models import RequestLog
from lpdf.database.session import get_session
from lpdf.main import app

pytestmark = pytest.mark.anyio

EXPECTED_MODELS = [
    {
        "target": "sales_count",
        "model_type": "SalesModel",
        "sha256": "a" * 64,
        "file": "models/sales_count.pickle",
    },
    {
        "target": "price_median",
        "model_type": "PriceModel",
        "sha256": "b" * 64,
        "file": "models/price_median.pickle",
    },
]


class BrokenSession:
    """Сессия, у которой любой запрос к БД падает с заданной ошибкой."""

    def __init__(self, error):
        self.error = error

    async def execute(self, *args, **kwargs):
        raise self.error


async def test_health(client):
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize(
    "error",
    [
        pytest.param(
            OperationalError("SELECT 1", {}, Exception("down")), id="sqlalchemy"
        ),
        pytest.param(ConnectionRefusedError("refused"), id="network"),
    ],
)
async def test_health_when_database_is_down(client, error):
    # client уже подменил get_session; меняем подмену, после теста fixture её очистит
    app.dependency_overrides[get_session] = lambda: BrokenSession(error)

    response = await client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "БД недоступна"}


async def test_info(client):
    response = await client.get("/info")

    assert response.status_code == 200
    body = response.json()
    # Последний месяц истории FakeForecaster — сентябрь 2025.
    assert body["history_end"] == "2025-09-01"
    assert body["models"] == EXPECTED_MODELS
    assert body["description"]
    assert len(body["limitations"]) == 3


async def test_models(client):
    response = await client.get("/models")

    assert response.status_code == 200
    assert response.json() == {"history_end": "2025-09-01", "models": EXPECTED_MODELS}


async def test_stats(client, session):
    session.add_all(
        [
            RequestLog(
                method="GET",
                route="/history",
                status_code=200,
                duration_ms=10.0,
                created_at=datetime(2026, 1, 1, tzinfo=UTC),
            ),
            RequestLog(
                method="POST",
                route="/forward",
                status_code=422,
                duration_ms=30.0,
                created_at=datetime(2026, 6, 1, tzinfo=UTC),
            ),
        ]
    )
    await session.commit()

    everything = await client.get("/stats")
    recent = await client.get("/stats", params={"since": "2026-03-01T00:00:00Z"})

    assert everything.status_code == 200
    assert everything.json()["since"] is None
    assert everything.json()["total"]["count"] == 2
    assert [route["route"] for route in everything.json()["routes"]] == [
        "/history",
        "/forward",
    ]

    assert recent.status_code == 200
    body = recent.json()
    assert datetime.fromisoformat(body["since"]) == datetime(2026, 3, 1, tzinfo=UTC)
    assert body["total"]["count"] == 1
    assert body["total"]["error_count"] == 1
    assert [(route["method"], route["route"]) for route in body["routes"]] == [
        ("POST", "/forward")
    ]


async def test_stats_rejects_bad_since(client):
    response = await client.get("/stats", params={"since": "yesterday"})

    assert response.status_code == 422
