import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

class ContestBase(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime

class ContestCreate(ContestBase):
    problem_ids: List[uuid.UUID]

class ContestResponse(ContestBase):
    id: uuid.UUID
    is_active: bool

    class Config:
        from_attributes = True

class LeaderboardEntry(BaseModel):
    username: str
    score: int
    problems_solved: int
    total_time_penalty: float
