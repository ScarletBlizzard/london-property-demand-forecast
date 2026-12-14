from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# общий базовый класс наших ORM-моделей - собирает сведения о таблицах в Base.metadata
class Base(DeclarativeBase):
    pass


class Forecast(Base):
    __tablename__ = "forecasts"  # имя таблицы в pg

    id: Mapped[int] = mapped_column(primary_key=True)
    borough: Mapped[str]  # SQLAlchemy сопоставит столбцам соответствующих типов
    months: Mapped[int]


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    hashed_password: Mapped[str]
