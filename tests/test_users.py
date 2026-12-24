import jwt
import pytest
from sqlalchemy import func, select

from lpdf.database.models import User
from lpdf.security.jwt import ALGORITHM, SECRET
from lpdf.security.passwords import pwd

pytestmark = pytest.mark.anyio

NEW_USER = {
    "email": "maxim@example.com",
    "name": "Максим",
    "password": "secret-password",
}


async def test_create_user(client, session):
    response = await client.post("/users", json=NEW_USER)

    assert response.status_code == 201
    body = response.json()
    # Пароль и его хеш наружу не отдаются.
    assert body == {"id": body["id"], "email": NEW_USER["email"], "name": "Максим"}

    hashed = await session.scalar(
        select(User.hashed_password).where(User.id == body["id"])
    )
    assert hashed != NEW_USER["password"]
    assert pwd.verify(NEW_USER["password"], hashed)


async def test_create_user_with_taken_email(client, session, user):
    response = await client.post("/users", json={**NEW_USER, "email": user.email})

    assert response.status_code == 409
    count = await session.scalar(
        select(func.count()).select_from(User).where(User.email == user.email)
    )
    assert count == 1


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"email": "not-an-email"}, id="bad-email"),
        pytest.param({"password": "1234567"}, id="short-password"),
        pytest.param({"name": ""}, id="empty-name"),
        pytest.param({"email": None}, id="no-email"),
    ],
)
async def test_create_user_validation(client, session, changes):
    data = {
        key: value
        for key, value in {**NEW_USER, **changes}.items()
        if value is not None
    }
    response = await client.post("/users", json=data)

    assert response.status_code == 422
    assert await session.scalar(select(func.count()).select_from(User)) == 0


async def test_login_returns_token_for_user(client, user, password):
    # /login принимает форму OAuth2, а не JSON
    response = await client.post(
        "/login", data={"username": user.email, "password": password}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    payload = jwt.decode(body["access_token"], SECRET, algorithms=[ALGORITHM])
    assert payload["sub"] == user.email


async def test_login_errors_do_not_reveal_whether_user_exists(client, user, password):
    """Неверный пароль и неизвестный email дают одинаковый ответ."""
    wrong_password = await client.post(
        "/login", data={"username": user.email, "password": "wrong-password"}
    )
    unknown_user = await client.post(
        "/login", data={"username": "unknown@example.com", "password": password}
    )

    for response in (wrong_password, unknown_user):
        assert response.status_code == 401
        assert response.headers["WWW-Authenticate"] == "Bearer"
    assert wrong_password.json() == unknown_user.json()


async def test_me(client, user, auth_headers):
    response = await client.get("/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == {"id": user.id, "email": user.email, "name": "Petya"}


@pytest.mark.parametrize(
    "headers",
    [
        pytest.param({}, id="no-header"),
        pytest.param({"Authorization": "Bearer not-a-jwt"}, id="bad-token"),
    ],
)
async def test_me_requires_valid_token(client, user, headers):
    response = await client.get("/me", headers=headers)

    assert response.status_code == 401
