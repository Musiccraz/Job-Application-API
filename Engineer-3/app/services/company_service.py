from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Company
from app.schemas.company import CompanyCreate


class CompanyAlreadyExitsError(Exception):
    pass


async def create_company(db: AsyncSession, data: CompanyCreate):
    existing = await db.scalar(select(Company).where(Company.name == data.name))

    if existing is not None:
        raise CompanyAlreadyExitsError

    company = Company(name=data.name, website=data.website)
    db.add(company)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise CompanyAlreadyExitsError from exc
    return company


async def list_companies(db: AsyncSession) -> list[Company]:
    result = await db.scalars(select(Company).order_by(Company.name))
    return list(result.all())
