import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.time import utcnow
from app.models import Application, ApplicationStatus, ReminderLog

logger = logging.getLogger(__name__)


def _as_utc(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=UTC)


async def generate_reminders(
    db: AsyncSession, *, now: datetime | None = None, user_id: int | None = None
) -> list[ReminderLog]:
    now = now or utcnow()
    days = get_settings().reminder_after_days
    cutoff = now - timedelta(days=days)

    query = (
        select(Application)
        .where(
            Application.status == ApplicationStatus.APPLIED,
            Application.status_changed_at <= cutoff,
        )
        .options(selectinload(Application.company))
    )
    if user_id is not None:
        query = query.where(Application.user_id == user_id)
    applications = list((await db.scalars(query)).all())
    if not applications:
        return []

    existing_rows = await db.execute(
        select(ReminderLog.application_id, ReminderLog.reminder_period).where(
            ReminderLog.application_id.in_([a.id for a in applications])
        )
    )
    existing = {(row.application_id, row.reminder_period) for row in existing_rows}

    created: list[ReminderLog] = []
    for application in applications:
        elapsed = now - _as_utc(application.status_changed_at)
        period = elapsed.days // days
        if period < 1 or (application.id, period) in existing:
            continue
        log = ReminderLog(
            application_id=application.id,
            company_name=application.company.name,
            role=application.role,
            status=application.status.value,
            reminder_period=period,
            reminded_at=now,
        )
        db.add(log)
        created.append(log)

    try:
        await db.commit()
    except IntegrityError:
        # Another run created the same reminders first, which is fine.
        await db.rollback()
        return []

    for log in created:
        logger.info(
            "reminder generated",
            extra={
                "event": "reminder_generated",
                "application_id": log.application_id,
                "company": log.company_name,
                "role": log.role,
                "status": log.status,
                "reminder_period": log.reminder_period,
            },
        )
    return created


async def list_reminders(
    db: AsyncSession, user_id: int, *, skip: int, limit: int
) -> list[ReminderLog]:
    result = await db.scalars(
        select(ReminderLog)
        .join(Application, ReminderLog.application_id == Application.id)
        .where(Application.user_id == user_id)
        .order_by(ReminderLog.reminded_at.desc(), ReminderLog.id.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.all())


async def run_reminder_job(
    session_factory: async_sessionmaker[AsyncSession], user_id: int | None = None
) -> None:
    """Entry point for the background task. It opens its own session."""
    try:
        async with session_factory() as db:
            await generate_reminders(db, user_id=user_id)
    except Exception:
        logger.exception("reminder job failed")
