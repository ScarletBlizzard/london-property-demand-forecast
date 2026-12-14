"""rename forecasts to history

Revision ID: 6036835ca664
Revises: af979e38cd69
Create Date: 2026-12-14 17:22:14.277520

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "6036835ca664"
down_revision: str | Sequence[str] | None = "af979e38cd69"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


# сделаем это...вручную


def upgrade() -> None:
    op.rename_table("forecasts", "history")
    op.execute("ALTER INDEX ix_forecasts_user_id RENAME TO ix_history_user_id")


def downgrade() -> None:
    op.execute("ALTER INDEX ix_history_user_id RENAME TO ix_forecasts_user_id")
    op.rename_table("history", "forecasts")
