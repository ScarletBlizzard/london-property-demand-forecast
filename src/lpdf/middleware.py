import logging
from collections.abc import Awaitable, Callable
from time import perf_counter

from fastapi import Request, Response
from starlette.routing import Route

from lpdf.database import session as db
from lpdf.services.stats import record_request

logger = logging.getLogger(__name__)

# служебные маршруты в статистику не попадают
EXCLUDED_ROUTES = {
    "/docs",
    "/docs/oauth2-redirect",
    "/redoc",
    "/openapi.json",
    "/health",
    "/stats",
}


async def request_stats(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Замеряет время ответа и записывает вызов в request_log для /stats."""
    started = perf_counter()
    response = await call_next(request)
    duration_ms = (perf_counter() - started) * 1000

    # Starlette кладёт найденный маршрут в scope: берём его шаблон, а не реальный путь.
    # На несуществующие пути маршрута нет — такие запросы не записываем.
    route = request.scope.get("route")
    if not isinstance(route, Route) or route.path in EXCLUDED_ROUTES:
        return response

    try:
        async with db.SessionLocal() as session:
            await record_request(
                session,
                method=request.method,
                route=route.path,
                status_code=response.status_code,
                duration_ms=duration_ms,
            )
    except Exception:  # статистика не должна ронять API
        logger.warning("Не удалось записать вызов в request_log", exc_info=True)

    return response
