import uuid
from typing import List
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import (
    UUIDPrimaryKeyMixin, 
    TimestampMixin, 
    problem_company_association, 
    problem_topic_association,
    contest_problem_association,
    revision_plan_problem_association
)

class Problem(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "problems"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. Easy, Medium, Hard
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    constraints: Mapped[str] = mapped_column(Text, nullable=True)
    examples: Mapped[str] = mapped_column(Text, nullable=True) # JSON string
    hidden_test_cases: Mapped[str] = mapped_column(Text, nullable=True) # JSON string
    solution_template: Mapped[str] = mapped_column(Text, nullable=True)
    # Relationships
    topics: Mapped[List["Topic"]] = relationship(
        "Topic",
        secondary=problem_topic_association,
        back_populates="problems",
    )
    companies: Mapped[List["Company"]] = relationship(
        "Company",
        secondary=problem_company_association,
        back_populates="problems",
    )
    submissions: Mapped[List["Submission"]] = relationship(
        "Submission", 
        back_populates="problem", 
        cascade="all, delete-orphan",
    )
    contests: Mapped[List["Contest"]] = relationship(
        "Contest",
        secondary=contest_problem_association,
        back_populates="problems",
    )
    revision_plans: Mapped[List["RevisionPlan"]] = relationship(
        "RevisionPlan",
        secondary=revision_plan_problem_association,
        back_populates="problems",
    )
