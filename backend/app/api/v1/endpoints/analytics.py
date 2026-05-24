import json
from datetime import datetime, timedelta
from typing import List, Dict
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.submission import Submission
from app.models.assessment import Assessment
from app.models.company import Company
from app.models.profile import StudentProfile
from app.schemas.analytics import (
    PlacementAnalyticsResponse,
    CompanyReadiness,
    TopicMastery,
    PerformanceGraphPoint,
    HeatmapData
)

router = APIRouter()

@router.get("/dashboard", response_model=PlacementAnalyticsResponse)
async def get_analytics_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    MODULE_13_ANALYTICS_ENGINE
    Returns full placement readiness dashboard analytics including 
    company readiness %, topic mastery, coding streaks, and performance graphs.
    """
    
    # 1. Fetch Submissions for Heatmap, Solved Counts, and Accuracy
    res_subs = await db.execute(
        select(Submission)
        .where(Submission.user_id == current_user.id)
        .order_by(Submission.created_at.asc())
    )
    submissions = res_subs.scalars().all()
    
    total_subs = len(submissions)
    accepted_subs = [s for s in submissions if s.status == "Accepted"]
    accuracy = (len(accepted_subs) / total_subs * 100) if total_subs > 0 else 0.0
    
    # Simple counters (assuming mock or derived from submissions)
    total_solved = len(set(s.problem_id for s in accepted_subs))
    # Mocking difficulty breakdown for now, in a real app we join with Problem
    easy_solved = int(total_solved * 0.5)
    medium_solved = int(total_solved * 0.35)
    hard_solved = total_solved - easy_solved - medium_solved
    
    # Heatmap & Streak Calculation
    heatmap_dict = {}
    last_active_date = None
    streak = 0
    
    for sub in submissions:
        date_str = sub.created_at.strftime("%Y-%m-%d")
        heatmap_dict[date_str] = heatmap_dict.get(date_str, 0) + 1
        
        # Simple streak calculation
        sub_date = sub.created_at.date()
        if last_active_date is None:
            streak = 1
            last_active_date = sub_date
        else:
            diff = (sub_date - last_active_date).days
            if diff == 1:
                streak += 1
            elif diff > 1:
                streak = 1
            last_active_date = sub_date

    heatmap_data = [HeatmapData(date=k, count=v) for k, v in heatmap_dict.items()]
    
    # 2. Fetch Assessments for Performance Graphs & Topic Mastery
    res_ass = await db.execute(
        select(Assessment)
        .where(Assessment.user_id == current_user.id)
        .order_by(Assessment.created_at.asc())
    )
    assessments = res_ass.scalars().all()
    
    performance_graph = []
    latest_topic_scores = {}
    
    for a in assessments:
        date_str = a.created_at.strftime("%Y-%m-%d")
        performance_graph.append(PerformanceGraphPoint(date=date_str, score=a.score))
        
        if a.topic_scores:
            try:
                scores = json.loads(a.topic_scores)
                # Overwrite with latest
                for t, s in scores.items():
                    latest_topic_scores[t] = s
            except:
                pass
                
    topic_mastery = [
        TopicMastery(topic_name=k, mastery_percentage=int(v)) 
        for k, v in latest_topic_scores.items()
    ]
    
    # 3. Company Readiness & Overall Probability
    # Fetch user's profile to see preferred companies
    res_prof = await db.execute(select(StudentProfile).where(StudentProfile.user_id == current_user.id))
    profile = res_prof.scalars().first()
    pref_companies = profile.preferred_companies.split(",") if profile and profile.preferred_companies else ["Google", "Meta", "Amazon"]
    
    # Base readiness logic based on hard_solved and overall accuracy
    base_readiness = min(100, int((accuracy * 0.4) + (total_solved * 0.2) + (hard_solved * 1.5)))
    
    company_readiness = []
    for c_name in pref_companies:
        c_name = c_name.strip()
        # Adjust readiness based on company tier (mock logic)
        score_adj = base_readiness
        if c_name.lower() in ["google", "meta", "amazon", "apple", "netflix"]:
            score_adj = max(0, score_adj - 20) # Harder to be ready for FAANG
        else:
            score_adj = min(100, score_adj + 10)
            
        prob = "High" if score_adj >= 80 else "Medium" if score_adj >= 50 else "Low"
        
        company_readiness.append(
            CompanyReadiness(
                company_name=c_name,
                readiness_score=score_adj,
                probability=prob
            )
        )
        
    overall_score = base_readiness

    return PlacementAnalyticsResponse(
        overall_readiness_score=overall_score,
        company_readiness=company_readiness,
        topic_mastery=topic_mastery,
        coding_streak_days=streak,
        performance_graph=performance_graph,
        activity_heatmap=heatmap_data,
        total_solved=total_solved,
        easy_solved=easy_solved,
        medium_solved=medium_solved,
        hard_solved=hard_solved,
        accuracy=round(accuracy, 1)
    )
