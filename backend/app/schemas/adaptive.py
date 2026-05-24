import uuid
from typing import List
from pydantic import BaseModel
from app.schemas.problem import ProblemResponse

class TopicMetric(BaseModel):
    topic: str
    accuracy: float
    avg_speed_ratio: float
    status: str # e.g. "Mastered", "Needs Review", "Weak"

class AdaptiveRecommendationResponse(BaseModel):
    current_calibrated_difficulty: str
    weak_topics: List[TopicMetric]
    retry_recommendations: List[ProblemResponse]
    smart_practice_queue: List[ProblemResponse]
    ai_insights: str

    class Config:
        from_attributes = True
