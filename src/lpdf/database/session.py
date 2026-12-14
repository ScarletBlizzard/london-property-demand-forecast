import os
from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

DATABASE_URL = os.environ["DATABASE_URL"]

# управление подключениями к БД. Настройки + пул коннектов к БД
engine = create_async_engine(DATABASE_URL)

# фабрика сессий
SessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False,  # не помечать поля объектов как устаревшие после commit
)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
