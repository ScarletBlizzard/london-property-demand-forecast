from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import HTTPException

from lpdf.security.jwt import ALGORITHM, SECRET, current_user, make_token

pytestmark = pytest.mark.anyio


def encode(payload, secret=SECRET, algorithm=ALGORITHM):
    return jwt.encode(payload, secret, algorithm=algorithm)


def in_minutes(minutes):
    return datetime.now(UTC) + timedelta(minutes=minutes)


def test_make_token_contains_email_and_30_minute_expiry():
    """Токен подписан нашим секретом, выдан на email и живёт 30 минут."""
    payload = jwt.decode(
        make_token("petya@example.com"), SECRET, algorithms=[ALGORITHM]
    )

    assert payload["sub"] == "petya@example.com"
    expires_at = datetime.fromtimestamp(payload["exp"], UTC)
    assert abs(expires_at - in_minutes(30)) < timedelta(seconds=5)


async def test_current_user_returns_token_owner(session, user, other_user):
    """По токену находится именно его владелец, а не первый пользователь в таблице."""
    found = await current_user(make_token(other_user.email), session)

    assert found.id == other_user.id


# Каждый токен ломает одно требование: формат, подпись, алгоритм, срок или обязательные поля.
@pytest.mark.parametrize(
    "make_bad_token",
    [
        pytest.param(lambda email: "not-a-jwt", id="garbage"),
        pytest.param(
            lambda email: encode(
                {"sub": email, "exp": in_minutes(30)}, secret="x" * 40
            ),
            id="foreign-secret",
        ),
        pytest.param(
            lambda email: encode(
                {"sub": email, "exp": in_minutes(30)}, algorithm="HS512"
            ),
            id="other-algorithm",
        ),
        pytest.param(
            lambda email: encode({"sub": email, "exp": in_minutes(-1)}), id="expired"
        ),
        pytest.param(lambda email: encode({"sub": email}), id="no-exp"),
        pytest.param(lambda email: encode({"exp": in_minutes(30)}), id="no-sub"),
    ],
)
async def test_current_user_rejects_invalid_token(session, user, make_bad_token):
    with pytest.raises(HTTPException) as error:
        await current_user(make_bad_token(user.email), session)

    assert error.value.status_code == 401
    assert error.value.detail == "Недействительный или истёкший токен"
    assert error.value.headers == {"WWW-Authenticate": "Bearer"}


async def test_current_user_rejects_valid_token_of_missing_user(session, user):
    """Подпись верна, но пользователя с таким email в БД нет (например, удалён)."""
    with pytest.raises(HTTPException) as error:
        await current_user(make_token("ghost@example.com"), session)

    assert error.value.status_code == 401
    assert error.value.detail == "Пользователь не найден"
    assert error.value.headers == {"WWW-Authenticate": "Bearer"}
