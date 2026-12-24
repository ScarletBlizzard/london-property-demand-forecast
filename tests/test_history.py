import pytest
from sqlalchemy import select

from lpdf.database.models import History

pytestmark = pytest.mark.anyio


async def history_ids(session):
    """id записей в БД. Запрос столбца, а не объектов: identity map сессии теста не мешает."""
    return set((await session.scalars(select(History.id))).all())


def ids(response):
    return [item["id"] for item in response.json()]


# GET /history


async def test_list_returns_only_own_records_newest_first(
    client, user, other_user, auth_headers, make_history
):
    first = await make_history(user)
    await make_history(other_user)
    second = await make_history(user, borough="Westminster", months=2)

    response = await client.get("/history", headers=auth_headers)

    assert response.status_code == 200
    assert ids(response) == [second.id, first.id]
    assert response.json()[0] == {
        "id": second.id,
        "borough": "Westminster",
        "months": 2,
        "points": second.points,
    }


async def test_list_is_empty_without_records(client, user, auth_headers):
    response = await client.get("/history", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == []


async def test_list_filters_by_borough(client, user, auth_headers, make_history):
    barnet = await make_history(user, borough="Barnet")
    await make_history(user, borough="Westminster")

    response = await client.get(
        "/history", params={"borough": "Barnet"}, headers=auth_headers
    )

    assert ids(response) == [barnet.id]


async def test_list_limit_and_offset(client, user, auth_headers, make_history):
    records = [await make_history(user) for _ in range(5)]
    newest_first = [record.id for record in reversed(records)]

    response = await client.get(
        "/history", params={"limit": 2, "offset": 1}, headers=auth_headers
    )

    assert ids(response) == newest_first[1:3]


@pytest.mark.parametrize(
    "params",
    [
        pytest.param({"limit": 0}, id="limit-0"),
        pytest.param({"limit": 101}, id="limit-101"),
        pytest.param({"offset": -1}, id="negative-offset"),
        pytest.param({"borough": ""}, id="empty-borough"),
    ],
)
async def test_list_validation(client, user, auth_headers, params):
    response = await client.get("/history", params=params, headers=auth_headers)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "method, url",
    [
        ("GET", "/history"),
        ("GET", "/history/1"),
        ("DELETE", "/history"),
        ("DELETE", "/history/1"),
    ],
)
async def test_history_requires_token(client, session, user, make_history, method, url):
    await make_history(user)

    response = await client.request(method, url)

    assert response.status_code == 401
    assert len(await history_ids(session)) == 1


# GET /history/{history_id}


async def test_get_own_record(client, user, auth_headers, make_history):
    record = await make_history(user, months=3)

    response = await client.get(f"/history/{record.id}", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == {
        "id": record.id,
        "borough": "Barnet",
        "months": 3,
        "points": record.points,
    }


async def test_get_foreign_record_is_forbidden(
    client, user, other_user, auth_headers, make_history
):
    foreign = await make_history(other_user)

    response = await client.get(f"/history/{foreign.id}", headers=auth_headers)

    assert response.status_code == 403


async def test_get_record_without_owner_is_forbidden(
    client, user, auth_headers, make_history
):
    """Старые записи без владельца недоступны никому."""
    orphan = await make_history(None)

    response = await client.get(f"/history/{orphan.id}", headers=auth_headers)

    assert response.status_code == 403


async def test_get_missing_record(client, user, auth_headers):
    response = await client.get("/history/999", headers=auth_headers)

    assert response.status_code == 404


async def test_get_record_with_non_numeric_id(client, user, auth_headers):
    response = await client.get("/history/abc", headers=auth_headers)

    assert response.status_code == 422


# DELETE /history/{history_id}


async def test_delete_own_record(client, session, user, auth_headers, make_history):
    record = await make_history(user)
    kept = await make_history(user)

    response = await client.delete(f"/history/{record.id}", headers=auth_headers)

    assert response.status_code == 204
    assert response.content == b""
    assert await history_ids(session) == {kept.id}


async def test_delete_foreign_record_is_forbidden(
    client, session, user, other_user, auth_headers, make_history
):
    foreign = await make_history(other_user)

    response = await client.delete(f"/history/{foreign.id}", headers=auth_headers)

    assert response.status_code == 403
    assert await history_ids(session) == {foreign.id}


async def test_delete_missing_record(client, user, auth_headers):
    response = await client.delete("/history/999", headers=auth_headers)

    assert response.status_code == 404


# DELETE /history


async def test_clear_deletes_only_own_records(
    client, session, user, other_user, auth_headers, make_history
):
    await make_history(user, borough="Barnet")
    await make_history(user, borough="Westminster")
    foreign = await make_history(other_user)

    response = await client.delete("/history", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == {"deleted": 2}
    assert await history_ids(session) == {foreign.id}


async def test_clear_by_borough(
    client, session, user, other_user, auth_headers, make_history
):
    await make_history(user, borough="Barnet")
    westminster = await make_history(user, borough="Westminster")
    foreign_barnet = await make_history(other_user, borough="Barnet")

    response = await client.delete(
        "/history", params={"borough": "Barnet"}, headers=auth_headers
    )

    assert response.json() == {"deleted": 1}
    assert await history_ids(session) == {westminster.id, foreign_barnet.id}


async def test_clear_without_records(client, user, auth_headers):
    response = await client.delete("/history", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == {"deleted": 0}
