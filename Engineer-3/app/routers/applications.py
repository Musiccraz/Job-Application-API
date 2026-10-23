from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app.core.deps import CurrentUser, DbSession
from app.models import ApplicationStatus
from app.schemas.application import (
    ApplicationCreate,
    ApplicationPage,
    ApplicationRead,
    ApplicationUpdate,
    NotesUpdate,
)
from app.services import application_service as svc

router = APIRouter(prefix="/applications", tags=["applications"])

NOT_FOUND = "Application not found"


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
async def create_application(
    data: ApplicationCreate, db: DbSession, current_user: CurrentUser
):
    try:
        return await svc.create_application(db, current_user.id, data)
    except svc.CompanyNotFoundError as exc:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, detail="Company not found"
        ) from exc


@router.get("", response_model=ApplicationPage)
async def list_applications(
    db: DbSession,
    current_user: CurrentUser,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    status_filter: Annotated[ApplicationStatus | None, Query(alias="status")] = None,
    company_id: int | None = None,
    q: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
):
    items, total = await svc.list_applications(
        db,
        current_user.id,
        skip=skip,
        limit=limit,
        status=status_filter,
        company_id=company_id,
        q=q,
    )
    return {"items": items, "total": total, "skip": skip, "limit": limit}


@router.get("/{application_id}", response_model=ApplicationRead)
async def get_application(
    application_id: int, db: DbSession, current_user: CurrentUser
):
    try:
        return await svc.get_owned_application(db, current_user.id, application_id)
    except svc.ApplicationNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=NOT_FOUND) from exc


@router.patch("/{application_id}", response_model=ApplicationRead)
async def update_application(
    application_id: int,
    data: ApplicationUpdate,
    db: DbSession,
    current_user: CurrentUser,
):
    try:
        return await svc.update_application(db, current_user.id, application_id, data)
    except svc.ApplicationNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=NOT_FOUND) from exc
    except svc.CompanyNotFoundError as exc:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, detail="Company not found"
        ) from exc
    except svc.InvalidStatusTransitionError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_application(
    application_id: int, db: DbSession, current_user: CurrentUser
):
    try:
        await svc.delete_application(db, current_user.id, application_id)
    except svc.ApplicationNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=NOT_FOUND) from exc


@router.put("/{application_id}/notes", response_model=ApplicationRead)
async def update_notes(
    application_id: int, data: NotesUpdate, db: DbSession, current_user: CurrentUser
):
    try:
        return await svc.update_notes(db, current_user.id, application_id, data.notes)
    except svc.ApplicationNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=NOT_FOUND) from exc
