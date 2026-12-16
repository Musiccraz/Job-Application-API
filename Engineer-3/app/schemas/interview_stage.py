from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

StageOutcome = Literal["Pending", "Passed", "Failed"]


class InterviewStageCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    stage_name: str = Field(min_length=1, max_length=100)
    scheduled_at: datetime | None = None
    outcome: StageOutcome = "Pending"
    details: str | None = None


class InterviewStageUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    stage_name: str | None = Field(default=None, min_length=1, max_length=255)
    scheduled_at: datetime | None = None
    outcome: StageOutcome | None = None
    details: str | None = None


class InterviewStageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    stage_name: str
    scheduled_at: datetime | None
    outcome: str | None
    details: str | None
