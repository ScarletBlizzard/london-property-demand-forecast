from sqlalchemy import JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from lpdf.database.models.base import Base


class History(Base):
    __tablename__ = "history"  # имя таблицы в pg

    id: Mapped[int] = mapped_column(primary_key=True)
    borough: Mapped[str]  # SQLAlchemy сопоставит столбцам соответствующих типов
    months: Mapped[int]
    points: Mapped[list[dict[str, str | float]]] = (
        mapped_column(  # точки прогноза (для каждого месяца)
            JSON,
            server_default="[]",
        )
    )
    user_id: Mapped[int | None] = (
        mapped_column(  # int | None - разрешаем записи без владельца, т.к. для уже созданных без владельца проставлять не хочется
            ForeignKey("users.id", name="fk_forecasts_user_id_users"),
            index=True,  # индекс для поиска истории поиска по владельцу
        )
    )
