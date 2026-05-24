import uuid
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from app.schemas.problem import ProblemResponse

class RevisionReminder(BaseModel):
    problem: ProblemResponse
    days_since_solved: int
    urgency: str # "High", "Medium", "Low"
    reason: str

class ForgottenTopic(BaseModel):
    topic: str
    last_practiced_days_ago: int
    retention_warning: str

class RevisionScheduleResponse(BaseModel):
    plan_id: Optional[uuid.UUID] = None
    today_reminders: List[RevisionReminder]
    upcoming_schedule: List[RevisionReminder]
    forgotten_topics: List[ForgottenTopic]
    ai_retention_insight: str
