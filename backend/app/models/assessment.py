import uuid
from sqlalchemy import String, Integer, Float, ForeignKey, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin

class Assessment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "assessments"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )
    
    skill_level: Mapped[str] = mapped_column(String(50), nullable=False)  # Level taken: Beginner, Intermediate, Advanced
    score: Mapped[int] = mapped_column(Integer, nullable=False)  # 0 to 100
    accuracy: Mapped[float] = mapped_column(Float, nullable=False)  # 0.0 to 100.0
    speed_index: Mapped[float] = mapped_column(Float, nullable=False)  # Overall seconds taken
    speed_category: Mapped[str] = mapped_column(String(50), default="Optimal", nullable=False)  # Optimal, Standard, Slow
    topic_scores: Mapped[str] = mapped_column(Text, nullable=False)  # JSON-encoded dictionary of topic-wise performance
    ai_analysis: Mapped[str] = mapped_column(Text, nullable=False)  # Markdown AI comprehensive analysis and action plan
    completed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="assessments")
