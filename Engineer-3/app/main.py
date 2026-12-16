from fastapi import FastAPI

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.core.middleware import RequestLoggingMiddleware
from app.routers import (
    applications,
    auth,
    companies,
    health,
    interview_stages,
    reminders,
)

settings = get_settings()
setup_logging(settings.log_level)

app = FastAPI(title=settings.app_name)
app.add_middleware(RequestLoggingMiddleware)

app.include_router(auth.router)
app.include_router(companies.router)
app.include_router(applications.router)
app.include_router(interview_stages.router)
app.include_router(reminders.router)
app.include_router(health.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
