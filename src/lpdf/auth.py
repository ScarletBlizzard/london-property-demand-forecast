import os
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lpdf.db import get_session
from lpdf.models import User

pwd = PasswordHash.recommended()

SECRET = os.environ["JWT_SECRET"]
ALGORITHM = "HS256"


def make_token(email: str) -> str:
    expires_at = datetime.now(UTC) + timedelta(minutes=30)

    return jwt.encode(  # создаёт токен и подписывает его нашим секретом
        {
            "sub": email,  # кому выдан токен
            "exp": expires_at,  # время окончания действия
        },
        SECRET,
        algorithm=ALGORITHM,
    )


# извлекает токен из заголовка Authorization: Bearer ... - иначе 401
oauth2 = OAuth2PasswordBearer(
    tokenUrl="login"
)  # tokenUrl - сообщает где получать токен


async def current_user(
    token: Annotated[str, Depends(oauth2)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> User:
    try:
        payload = jwt.decode(  # проверяет подпись и срок действия
            token,
            SECRET,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Недействительный или истёкший токен",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    user = await session.scalar(select(User).where(User.email == payload["sub"]))

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Пользователь не найден",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user
