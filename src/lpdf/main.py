from fastapi import FastAPI

from lpdf.middleware import request_stats
from lpdf.routes import history, predictions, system, users

app = FastAPI(title="London Property Demand Forecast")

app.middleware("http")(request_stats)

app.include_router(predictions.router)
app.include_router(history.router)
app.include_router(users.router)
app.include_router(system.router)
