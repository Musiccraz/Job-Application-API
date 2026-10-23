import logging

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.time import utcnow
from app.models import Application, ApplicationStatus, Company
from app.schemas.application import ApplicationCreate, ApplicationUpdate

logger = logging.getLogger(__name__)

S = ApplicationStatus
ALLOWED_TRANSITIONS: dict[ApplicationStatus, set[ApplicationStatus]] = {
    S.APPLIED: {S.INTERVIEW, S.REJECTED, S.WITHDRAWN},
    S.INTERVIEW: {S.OFFER, S.REJECTED, S.WITHDRAWN},
    S.OFFER: {S.REJECTED, S.WITHDRAWN},
    S.REJECTED: set(),
    S.WITHDRAWN: set(),
}


class ApplicationNotFoundError(Exception):
    pass


class CompanyNotFoundError(Exception):
    pass


class InvalidStatusTransitionError(Exception):
    def __init__(self, current: ApplicationStatus, new: ApplicationStatus) -> None:
        super().__init__(f"Cannot change status from {current.value} to {new.value}")


async def get_owned_application(
    db: AsyncSession, user_id: int, application_id: int
) -> Application:
    result = await db.execute(
        select(Application)
        .where(Application.id == application_id, Application.user_id == user_id)
        .options(selectinload(Application.company))
        .execution_options(populate_existing=True)
    )
    application = result.scalar_one_or_none()
    if application is None:
        raise ApplicationNotFoundError
    return application


async def create_application(
    db: AsyncSession, user_id: int, data: ApplicationCreate
) -> Application:
    if await db.get(Company, data.company_id) is None:
        raise CompanyNotFoundError

    application = Application(user_id=user_id, **data.model_dump())
    db.add(application)
    await db.commit()
    return await get_owned_application(db, user_id, application.id)


async def list_applications(
    db: AsyncSession,
    user_id: int,
    *,
    skip: int,
    limit: int,
    status: ApplicationStatus | None,
    company_id: int | None,
    q: str | None,
) -> tuple[list[Application], int]:
    conditions = [Application.user_id == user_id]
    if status is not None:
        conditions.append(Application.status == status)
    if company_id is not None:
        conditions.append(Application.company_id == company_id)
    if q:
        conditions.append(Application.role.ilike(f"%{q}%"))

    total = await db.scalar(
        select(func.count()).select_from(Application).where(*conditions)
    )
    result = await db.execute(
        select(Application)
        .where(*conditions)
        .options(selectinload(Application.company))
        .order_by(Application.created_at.desc(), Application.id.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all()), total or 0


async def update_application(
    db: AsyncSession, user_id: int, application_id: int, data: ApplicationUpdate
) -> Application:
    application = await get_owned_application(db, user_id, application_id)

    changes = data.model_dump(exclude_unset=True)
    new_status = changes.pop("status", None)
    company_id = changes.pop("company_id", None)
    role = changes.pop("role", None)

    # Validate everything before changing anything.
    status_changed = new_status is not None and new_status != application.status
    if status_changed and new_status not in ALLOWED_TRANSITIONS[application.status]:
        raise InvalidStatusTransitionError(application.status, new_status)
    if company_id is not None and company_id != application.company_id:
        if await db.get(Company, company_id) is None:
            raise CompanyNotFoundError
        application.company_id = company_id
    if role is not None:
        application.role = role

    # job_url and notes may be set to null on purpose, so only exclude_unset applies.
    for field, value in changes.items():
        setattr(application, field, value)

    if status_changed:
        old_status = application.status
        application.status = new_status
        application.status_changed_at = utcnow()
        logger.info(
            "application status changed",
            extra={
                "event": "status_changed",
                "application_id": application.id,
                "old_status": old_status.value,
                "new_status": new_status.value,
            },
        )

    await db.commit()
    return await get_owned_application(db, user_id, application_id)


async def delete_application(
    db: AsyncSession, user_id: int, application_id: int
) -> None:
    result = await db.execute(
        select(Application)
        .where(Application.id == application_id, Application.user_id == user_id)
        .options(
            selectinload(Application.interview_stages),
            selectinload(Application.reminder_logs),
        )
    )
    application = result.scalar_one_or_none()
    if application is None:
        raise ApplicationNotFoundError
    await db.delete(application)
    await db.commit()


async def update_notes(
    db: AsyncSession, user_id: int, application_id: int, notes: str | None
) -> Application:
    application = await get_owned_application(db, user_id, application_id)
    application.notes = notes
    await db.commit()
    return await get_owned_application(db, user_id, application_id)
