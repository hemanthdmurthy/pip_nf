import uuid
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class CompanyReadiness(BaseModel):
    company_name: str
    readiness_score: int # 0 to 100
    probability: str # "High", "Medium", "Low"

class TopicMastery(BaseModel):
    topic_name: str
    mastery_percentage: int

class PerformanceGraphPoint(BaseModel):
    date: str
    score: int

class HeatmapData(BaseModel):
    date: str
    count: int

class PlacementAnalyticsResponse(BaseModel):
    overall_readiness_score: int
    company_readiness: List[CompanyReadiness]
    topic_mastery: List[TopicMastery]
    coding_streak_days: int
    performance_graph: List[PerformanceGraphPoint]
    activity_heatmap: List[HeatmapData]
    total_solved: int
    easy_solved: int
    medium_solved: int
    hard_solved: int
    accuracy: float
