import uuid
from typing import List
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, revision_plan_problem_association

class RevisionPlan(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "revision_plans"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="revision_plans")
    problems: Mapped[List["Problem"]] = relationship(
        "Problem",
        secondary=revision_plan_problem_association,
        back_populates="revision_plans",
    )
