from fastapi import APIRouter, HTTPException, status

from app.core.deps import CurrentUser, DbSession
from app.schemas.interview_stage import (
    InterviewStageCreate,
    InterviewStageRead,
    InterviewStageUpdate,
)
from app.services import interview_stage_service as svc
from app.services.application_service import ApplicationNotFoundError

router = APIRouter(
    prefix="/applications/{application_id}/stages", tags=["interview stages"]
)

APP_NOT_FOUND = "Application not found"
STAGE_NOT_FOUND = "Interview stage not found"


@router.post("", response_model=InterviewStageRead, status_code=status.HTTP_201_CREATED)
async def create_stage(
    application_id: int,
    data: InterviewStageCreate,
    db: DbSession,
    current_user: CurrentUser,
):
    try:
        return await svc.create_stage(db, current_user.id, application_id, data)
    except ApplicationNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=APP_NOT_FOUND) from exc


@router.get("", response_model=list[InterviewStageRead])
async def list_stages(application_id: int, db: DbSession, current_user: CurrentUser):
    try:
        return await svc.list_stages(db, current_user.id, application_id)
    except ApplicationNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=APP_NOT_FOUND) from exc


@router.patch("/{stage_id}", response_model=InterviewStageRead)
async def update_stage(
    application_id: int,
    stage_id: int,
    data: InterviewStageUpdate,
    db: DbSession,
    current_user: CurrentUser,
):
    try:
        return await svc.update_stage(
            db, current_user.id, application_id, stage_id, data
        )
    except svc.InterviewStageNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=STAGE_NOT_FOUND) from exc


@router.delete("/{stage_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_stage(
    application_id: int, stage_id: int, db: DbSession, current_user: CurrentUser
):
    try:
        await svc.delete_stage(db, current_user.id, application_id, stage_id)
    except svc.InterviewStageNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=STAGE_NOT_FOUND) from exc
