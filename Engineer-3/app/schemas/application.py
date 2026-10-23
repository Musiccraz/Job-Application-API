from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ApplicationStatus
from app.schemas.company import CompanyRead


class ApplicationCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    company_id: int
    role: str = Field(min_length=1, max_length=255)
    job_url: str | None = Field(default=None, max_length=500)
    notes: str | None = None
    status: ApplicationStatus = ApplicationStatus.APPLIED


class ApplicationUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    company_id: int | None = None
    role: str | None = Field(default=None, min_length=1, max_length=255)
    job_url: str | None = Field(default=None, max_length=500)
    notes: str | None = None
    status: ApplicationStatus | None = None


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: CompanyRead
    role: str
    job_url: str | None
    status: ApplicationStatus
    notes: str | None
    created_at: datetime
    updated_at: datetime
    status_changed_at: datetime


class ApplicationPage(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    items: list[ApplicationRead]
    total: int
    skip: int
    limit: int


class NotesUpdate(BaseModel):
    notes: str | None = Field(default=None, max_length=5000)
