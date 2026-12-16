from fastapi import APIRouter, Depends, HTTPException, status

from app.core.deps import DbSession, get_current_user
from app.schemas.company import CompanyCreate, CompanyRead
from app.services import company_service

router = APIRouter(
    prefix="/companies", tags=["companies"], dependencies=[Depends(get_current_user)]
)


@router.post("", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
async def create_company(data: CompanyCreate, db: DbSession):
    try:
        return await company_service.create_company(db, data)
    except company_service.CompanyAlreadyExistsError as exc:
        raise HTTPException(
            status.HTTP_409_CONFLICT, detail="Company already exists"
        ) from exc


@router.get("", response_model=list[CompanyRead])
async def list_companies(db: DbSession):
    return await company_service.list_companies(db)
