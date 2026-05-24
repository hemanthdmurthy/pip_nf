import uuid
from datetime import datetime
from typing import List
from sqlalchemy import String, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, contest_problem_association

class Contest(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "contests"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    # Relationships
    problems: Mapped[List["Problem"]] = relationship(
        "Problem",
        secondary=contest_problem_association,
        back_populates="contests",
    )
