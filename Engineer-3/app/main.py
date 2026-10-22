from fastapi import FastAPI

from app.core.config import get_settings
from app.routers import auth

settings = get_settings()

app = FastAPI(title=settings.app_name)

app.include_router(auth.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "Ok"}
