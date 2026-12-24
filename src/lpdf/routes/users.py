from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from lpdf.database.models import User
from lpdf.database.session import get_session
from lpdf.schemas.users import TokenResponse, UserRequest, UserResponse
from lpdf.security.jwt import current_user, make_token
from lpdf.security.passwords import pwd

router = APIRouter(tags=["Пользователи"])


@router.post("/users", response_model=UserResponse, status_code=201)
async def create_user(
    data: UserRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> User:
    user = User(
        email=str(data.email),
        name=data.name,
        hashed_password=pwd.hash(
            data.password
        ),  # превращает полученный пароль в хеш перед сохранением
    )

    session.add(user)

    try:
        await session.commit()
    except IntegrityError:  # повторный email нарушает ограничение unique=True
        await session.rollback()  # в этом случае откатываем транзакцию
        raise HTTPException(
            status_code=409,
            detail="Пользователь с таким email уже существует",
        ) from None

    return user


@router.post("/login", response_model=TokenResponse)
async def login(
    form: Annotated[
        OAuth2PasswordRequestForm, Depends()
    ],  # читает логин и пароль из формы, а не JSON
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TokenResponse:
    user = await session.scalar(
        select(User).where(User.email == form.username)  # ищем пользаков по email
    )

    if user is None or not pwd.verify(
        form.password, user.hashed_password
    ):  # + проверяем пароль по сохраненному хешу
        raise HTTPException(
            status_code=401,
            detail="Неверный email, пароль, либо такого пользователя не существует",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenResponse(
        access_token=make_token(user.email)
    )  # если все ок - выдаем токен пользаку


@router.get("/me", response_model=UserResponse)
async def me(
    user: Annotated[User, Depends(current_user)],
) -> User:
    return user
