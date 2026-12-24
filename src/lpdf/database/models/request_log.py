from datetime import UTC, datetime

from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column

from lpdf.database.models.base import Base


class RequestLog(Base):
    """Один вызов API: из этих записей /stats считает число вызовов и квантили времени ответа."""

    __tablename__ = "request_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    method: Mapped[str]
    route: Mapped[str]  # шаблон маршрута, например /history/{history_id}
    status_code: Mapped[int]
    duration_ms: Mapped[float]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        index=True,  # /stats фильтрует по ?since=
    )
