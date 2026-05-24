import uuid
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

# Shared properties
class CompanyBase(BaseModel):
    name: str
    logo_url: Optional[str] = None
    frequent_topics: Optional[str] = "Arrays,Dynamic Programming,Graphs"
    difficulty_distribution: Optional[str] = "Easy: 25%, Medium: 55%, Hard: 20%"
    interview_rounds: Optional[str] = "Online Assessment, Technical Screen, Coding Loop, System Design"
    coding_trends: Optional[str] = "Focus on graph traversals, tree operations, and space optimization constraints."
    insight_summary: Optional[str] = "Targeted interview evaluations focus on code modularity, precise big-O complexity explanations, and structural edge case scanning."

# Properties to receive on company creation
class CompanyCreate(CompanyBase):
    pass

# Properties to receive on company update
class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    logo_url: Optional[str] = None
    frequent_topics: Optional[str] = None
    difficulty_distribution: Optional[str] = None
    interview_rounds: Optional[str] = None
    coding_trends: Optional[str] = None
    insight_summary: Optional[str] = None

# Properties to return via API
class CompanyResponse(CompanyBase):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)

# Properties to return for interview readiness intelligence
class CompanyReadinessResponse(BaseModel):
    company_id: uuid.UUID
    company_name: str
    readiness_percentage: int
    matched_solved_count: int
    total_required_count: int
    readiness_status: str # e.g. Low, Moderate, High, Excellent
    priority_topics: List[str]
