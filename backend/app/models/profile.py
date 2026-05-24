import uuid
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin

class StudentProfile(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "student_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False
    )
    
    skill_level: Mapped[str] = mapped_column(String(50), default="Beginner", nullable=False) # e.g. Beginner, Intermediate, Advanced
    prep_goal: Mapped[str] = mapped_column(String(255), default="FAANG Interview Prep", nullable=False) # e.g. FAANG Prep, Placement Exam
    weekly_hours: Mapped[int] = mapped_column(Integer, default=10, nullable=False) # hours available per week
    preferred_companies: Mapped[str] = mapped_column(String(500), default="Google,Meta,Amazon", nullable=False) # comma-separated list

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="profile")
