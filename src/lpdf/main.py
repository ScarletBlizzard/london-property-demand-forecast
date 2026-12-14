from fastapi import FastAPI

from lpdf.routes import history, predictions, system, users

app = FastAPI(title="London Property Demand Forecast")

app.include_router(predictions.router)
app.include_router(history.router)
app.include_router(users.router)
app.include_router(system.router)
