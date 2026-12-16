from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.deps import CurrentUser, DbSession, get_session_factory
from app.schemas.reminder import ReminderLogRead
from app.services import reminder_service

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.post("/run", status_code=status.HTTP_202_ACCEPTED)
async def run_reminders(
    background_tasks: BackgroundTasks,
    current_user: CurrentUser,
    session_factory: Annotated[
        async_sessionmaker[AsyncSession], Depends(get_session_factory)
    ],
) -> dict[str, str]:
    background_tasks.add_task(
        reminder_service.run_reminder_job, session_factory, current_user.id
    )
    return {"detail": "Reminder processing started"}


@router.get("", response_model=list[ReminderLogRead])
async def list_reminders(
    db: DbSession,
    current_user: CurrentUser,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return await reminder_service.list_reminders(
        db, current_user.id, skip=skip, limit=limit
    )
