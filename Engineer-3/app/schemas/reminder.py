from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReminderLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    company_name: str
    role: str
    status: str
    reminder_period: int
    reminded_at: datetime
