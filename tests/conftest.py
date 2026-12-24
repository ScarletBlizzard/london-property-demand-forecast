import os

# session.py и jwt.py читают переменные окружения при импорте, поэтому задаём их до импорта lpdf.
# Значения перезаписываем: тесты не должны случайно подключиться к настоящей БД из окружения.
os.environ["DATABASE_URL"] = "sqlite+aiosqlite://"
# не короче 64 байт: иначе PyJWT предупреждает в тесте с чужим алгоритмом HS512
os.environ["JWT_SECRET"] = "test-secret-for-pytest-only-" + "0" * 40

from pathlib import Path

import pandas as pd
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from lpdf.database import session as db
from lpdf.database.models import Base, History, User
from lpdf.main import app
from lpdf.security.jwt import make_token
from lpdf.security.passwords import pwd
from lpdf.services.forecaster import get_forecaster

PASSWORD = "correct-password"


class SalesModel:
    """Заглушка модели: в /info и /models попадает только имя класса."""


class PriceModel:
    pass


class FakeForecaster:
    """Подменяет Forecaster в маршрутах, чтобы тесты API не зависели от CSV и pickle-моделей."""

    def __init__(self) -> None:
        self.history = pd.DataFrame(
            {
                "borough": ["Barnet", "Barnet", "Westminster"],
                "month": pd.to_datetime(["2025-08-01", "2025-09-01", "2025-09-01"]),
            }
        )
        self.model_files = {
            "sales_count": Path("models/sales_count.pickle"),
            "price_median": Path("models/price_median.pickle"),
        }
        self.models = {
            "sales_count": {"model": SalesModel()},
            "price_median": {"model": PriceModel()},
        }
        self.model_hashes = {"sales_count": "a" * 64, "price_median": "b" * 64}
        self.calls: list[tuple[str, int]] = []

    def predict(self, borough: str, months: int = 12) -> pd.DataFrame:
        self.calls.append((borough, months))
        index = pd.date_range("2025-10-01", periods=months, freq="MS", name="month")
        return pd.DataFrame(
            {
                "sales_count": [100.0 + step for step in range(months)],
                "price_median": [500_000.0 + 1_000 * step for step in range(months)],
            },
            index=index,
        )


@pytest.fixture
def anyio_backend():
    """Асинхронные тесты запускаются плагином anyio (идёт вместе с FastAPI) на asyncio."""
    return "asyncio"


@pytest.fixture
async def session_factory(tmp_path, monkeypatch):
    """Новая SQLite-БД в файле на каждый тест: таблицы создаются по моделям, без миграций.

    Файл, а не :memory:, чтобы каждая сессия получала своё соединение, как с Postgres."""
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    # middleware открывает сессию сам, мимо get_session: направляем его в ту же БД
    monkeypatch.setattr(db, "SessionLocal", factory)
    yield factory
    await engine.dispose()


@pytest.fixture
async def session(session_factory):
    """Сессия теста для подготовки данных и проверки того, что записал API."""
    async with session_factory() as session:
        yield session


@pytest.fixture
def fake_forecaster():
    return FakeForecaster()


@pytest.fixture
async def client(session_factory, fake_forecaster):
    """HTTP-клиент к приложению с тестовой БД и поддельным Forecaster."""

    async def override_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[db.get_session] = override_session
    app.dependency_overrides[get_forecaster] = lambda: fake_forecaster
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def make_user(session):
    """Создаёт пользователя напрямую в БД, минуя /users."""

    async def make(email, password=PASSWORD, name="Test User"):
        user = User(email=email, name=name, hashed_password=pwd.hash(password))
        session.add(user)
        await session.commit()
        return user

    return make


@pytest.fixture
def make_history(session):
    """Создаёт запись истории с точками в том виде, в каком её сохраняет /forward."""

    async def make(user, borough="Barnet", months=1):
        dates = pd.date_range("2025-10-01", periods=months, freq="MS")
        history = History(
            borough=borough,
            months=months,
            points=[
                {
                    "month": f"{month:%Y-%m-%d}",
                    "sales_count": 100.0 + step,
                    "price_median": 500_000.0,
                }
                for step, month in enumerate(dates)
            ],
            user_id=user.id if user is not None else None,
        )
        session.add(history)
        await session.commit()
        return history

    return make


@pytest.fixture
def password():
    """Пароль, с которым make_user создаёт пользователей по умолчанию."""
    return PASSWORD


def bearer(email):
    return {"Authorization": f"Bearer {make_token(email)}"}


@pytest.fixture
async def user(make_user):
    return await make_user("petya@example.com", name="Petya")


@pytest.fixture
async def other_user(make_user):
    return await make_user("vova@example.com", name="Vova")


@pytest.fixture
def auth_headers(user):
    return bearer(user.email)


@pytest.fixture
def other_auth_headers(other_user):
    return bearer(other_user.email)
