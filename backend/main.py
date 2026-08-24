from fastapi import FastAPI

from errors import register_error_handlers
from routers import tanks

app = FastAPI(title="AquaLog API")

register_error_handlers(app)
app.include_router(tanks.router)


@app.get("/api/v1/health")
def health_check() -> dict:
    return {"data": {"status": "ok"}, "error": None}
