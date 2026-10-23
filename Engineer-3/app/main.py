from fastapi import FastAPI

from app.core.config import get_settings
from app.routers import applications, auth, companies, interview_stages, reminders

settings = get_settings()

app = FastAPI(title=settings.app_name)

app.include_router(auth.router)
app.include_router(companies.router)
app.include_router(applications.router)
app.include_router(interview_stages.router)
app.include_router(reminders.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "Ok"}
