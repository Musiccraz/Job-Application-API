from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.application import Application


class InterviewStage(Base):
    __tablename__ = "interview_stages"

    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"), index=True
    )
    stage_name: Mapped[str] = mapped_column(String(100))
    scheduled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=None
    )
    outcome: Mapped[str | None] = mapped_column(String(50), default=None)
    details: Mapped[str | None] = mapped_column(Text, default=None)

    application: Mapped["Application"] = relationship(back_populates="interview_stages")
