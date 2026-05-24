import uuid
from sqlalchemy import String, Text, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin

class Submission(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "submissions"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    problem_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("problems.id", ondelete="CASCADE"), nullable=False, index=True)
    
    status: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. Accepted, Wrong Answer
    language: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. python, cpp
    code: Mapped[str] = mapped_column(Text, nullable=False)
    runtime: Mapped[float] = mapped_column(Float, nullable=True) # in ms
    memory: Mapped[float] = mapped_column(Float, nullable=True) # in MB

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="submissions")
    problem: Mapped["Problem"] = relationship("Problem", back_populates="submissions")
