import uuid
from typing import List
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, problem_company_association

class Company(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    logo_url: Mapped[str] = mapped_column(String(500), nullable=True)
    
    # AI-readable Preparation Intelligence Attributes
    frequent_topics: Mapped[str] = mapped_column(
        String(1000), 
        default="Arrays,Dynamic Programming,Graphs", 
        nullable=False
    )
    difficulty_distribution: Mapped[str] = mapped_column(
        String(500), 
        default="Easy: 25%, Medium: 55%, Hard: 20%", 
        nullable=False
    )
    interview_rounds: Mapped[str] = mapped_column(
        String(1000), 
        default="Online Assessment, Technical Screen, Coding Loop, System Design", 
        nullable=False
    )
    coding_trends: Mapped[str] = mapped_column(
        String(1000), 
        default="Focus on graph traversals, tree operations, and space optimization constraints.", 
        nullable=False
    )
    insight_summary: Mapped[str] = mapped_column(
        String(2000), 
        default="Targeted interview evaluations focus on code modularity, precise big-O complexity explanations, and structural edge case scanning.", 
        nullable=False
    )

    # Relationships
    problems: Mapped[List["Problem"]] = relationship(
        "Problem",
        secondary=problem_company_association,
        back_populates="companies",
    )
