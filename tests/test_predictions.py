import pytest
from sqlalchemy import func, select

from lpdf.database.models import History

pytestmark = pytest.mark.anyio


async def count_history(session):
    return await session.scalar(select(func.count()).select_from(History))


async def test_forward_returns_points_and_saves_them_to_history(
    client, session, fake_forecaster, user, auth_headers
):
    response = await client.post(
        "/forward", json={"borough": "Barnet", "months": 3}, headers=auth_headers
    )

    assert response.status_code == 201
    body = response.json()
    # Значения задаёт FakeForecaster: маршрут должен перенести их без изменений.
    expected_points = [
        {"month": "2025-10-01", "sales_count": 100.0, "price_median": 500_000.0},
        {"month": "2025-11-01", "sales_count": 101.0, "price_median": 501_000.0},
        {"month": "2025-12-01", "sales_count": 102.0, "price_median": 502_000.0},
    ]
    assert body == {
        "id": body["id"],
        "borough": "Barnet",
        "months": 3,
        "points": expected_points,
    }
    assert fake_forecaster.calls == [("Barnet", 3)]

    saved = await session.get(History, body["id"])
    assert saved is not None
    assert saved.user_id == user.id
    assert (saved.borough, saved.months) == ("Barnet", 3)
    assert saved.points == expected_points


async def test_forward_default_horizon_is_six_months(
    client, fake_forecaster, auth_headers
):
    response = await client.post(
        "/forward", json={"borough": "Barnet"}, headers=auth_headers
    )

    assert response.status_code == 201
    assert response.json()["months"] == 6
    assert len(response.json()["points"]) == 6
    assert fake_forecaster.calls == [("Barnet", 6)]


@pytest.mark.parametrize("months", [1, 24])
async def test_forward_accepts_horizon_bounds(client, auth_headers, months):
    response = await client.post(
        "/forward", json={"borough": "Barnet", "months": months}, headers=auth_headers
    )

    assert response.status_code == 201
    assert len(response.json()["points"]) == months


async def test_forward_requires_token(client, session, fake_forecaster):
    response = await client.post("/forward", json={"borough": "Barnet"})

    assert response.status_code == 401
    assert fake_forecaster.calls == []
    assert await count_history(session) == 0


async def test_forward_unknown_borough(client, session, fake_forecaster, auth_headers):
    response = await client.post(
        "/forward", json={"borough": "Atlantis"}, headers=auth_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Район не найден"
    # До модели запрос не доходит, в истории ничего не появляется.
    assert fake_forecaster.calls == []
    assert await count_history(session) == 0


@pytest.mark.parametrize(
    "data",
    [
        pytest.param({"borough": "Barnet", "months": 0}, id="months-0"),
        pytest.param({"borough": "Barnet", "months": 25}, id="months-25"),
        pytest.param({"borough": "Barnet", "months": 1.5}, id="months-fraction"),
        pytest.param({"borough": ""}, id="empty-borough"),
        pytest.param({"months": 6}, id="no-borough"),
    ],
)
async def test_forward_validation(client, session, fake_forecaster, auth_headers, data):
    response = await client.post("/forward", json=data, headers=auth_headers)

    assert response.status_code == 422
    assert fake_forecaster.calls == []
    assert await count_history(session) == 0
