# чтобы Alembic видел все таблицы в Base.metadata

from lpdf.database.models.base import Base as Base
from lpdf.database.models.history import History as History
from lpdf.database.models.request_log import RequestLog as RequestLog
from lpdf.database.models.user import User as User
