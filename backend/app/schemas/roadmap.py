import uuid
from typing import List, Optional
from pydantic import BaseModel, Field

class RoadmapGenerateRequest(BaseModel):
    preferred_companies: str = Field(..., example="Google, Meta")
    skill_level: str = Field(..., example="Intermediate")
    weak_topics: str = Field(..., example="Dynamic Programming, Graphs")
    placement_timeline: str = Field(..., example="3 months")

class RoadmapStepSchema(BaseModel):
    id: uuid.UUID
    roadmap_id: uuid.UUID
    title: str
    description: Optional[str] = None
    order: int
    is_completed: bool

    class Config:
        from_attributes = True

class RoadmapResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    description: Optional[str] = None
    steps: List[RoadmapStepSchema]

    class Config:
        from_attributes = True
