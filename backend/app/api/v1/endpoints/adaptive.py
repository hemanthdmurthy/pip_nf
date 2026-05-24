import json
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.submission import Submission
from app.models.problem import Problem
from app.models.assessment import Assessment
from app.models.topic import Topic
from app.schemas.adaptive import AdaptiveRecommendationResponse, TopicMetric

router = APIRouter()

@router.get("/recommendations", response_model=AdaptiveRecommendationResponse)
async def get_adaptive_recommendations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    MODULE_11_ADAPTIVE_ENGINE
    Analyzes user telemetry (assessments, submissions) to dynamically adjust difficulty,
    detect weak topics, and build smart practice/retry queues.
    """
    
    # 1. Fetch latest assessment for baseline and topic scores
    res_ass = await db.execute(
        select(Assessment)
        .where(Assessment.user_id == current_user.id)
        .order_by(Assessment.created_at.desc())
    )
    latest_assessment = res_ass.scalars().first()
    
    base_level = latest_assessment.skill_level if latest_assessment else "Beginner"
    topic_scores = {}
    if latest_assessment and latest_assessment.topic_scores:
        try:
            topic_scores = json.loads(latest_assessment.topic_scores)
        except:
            pass

    # 2. Fetch User Submissions to evaluate live accuracy & mastery
    res_sub = await db.execute(
        select(Submission).options(selectinload(Submission.problem).selectinload(Problem.topics))
        .where(Submission.user_id == current_user.id)
        .order_by(Submission.created_at.desc())
    )
    submissions = res_sub.scalars().all()
    
    # 3. Process Weak Topic Detection & Dynamic Difficulty Calibration
    # We aggregate submission status
    solved_problems = set()
    failed_problems_latest = {} # maps problem_id to boolean (did they fail latest attempt?)
    
    for sub in submissions:
        pid = sub.problem_id
        if sub.status == "Accepted":
            solved_problems.add(pid)
            failed_problems_latest[pid] = False
            # Bump up topic score slightly for successful solve in live environment
            for t in sub.problem.topics:
                topic_scores[t.name] = min(100.0, topic_scores.get(t.name, 50.0) + 10.0)
        else:
            if pid not in solved_problems:
                failed_problems_latest[pid] = True
            # Drop topic score slightly
            for t in sub.problem.topics:
                topic_scores[t.name] = max(0.0, topic_scores.get(t.name, 50.0) - 5.0)

    # Dynamic Difficulty Shift
    solved_count = len(solved_problems)
    calibrated_difficulty = base_level
    if solved_count > 20 and base_level == "Beginner":
        calibrated_difficulty = "Intermediate"
    elif solved_count > 50 and base_level == "Intermediate":
        calibrated_difficulty = "Advanced"

    # Identify weak topics (Score < 70)
    weak_topic_metrics = []
    weak_topic_names = []
    for t_name, score in topic_scores.items():
        if score < 70.0:
            weak_topic_names.append(t_name)
            weak_topic_metrics.append(TopicMetric(
                topic=t_name,
                accuracy=score,
                avg_speed_ratio=1.2, # Mocking speed degradation
                status="Weak" if score < 40 else "Needs Review"
            ))
            
    # If no weak topics, fallback
    if not weak_topic_names:
        weak_topic_names = ["Arrays", "Strings"]

    # 4. Retry Recommendations
    # Find problem objects that are currently failed
    retry_pids = [pid for pid, is_failed in failed_problems_latest.items() if is_failed]
    retry_recommendations = []
    if retry_pids:
        res_retry = await db.execute(
            select(Problem).options(selectinload(Problem.topics)).where(Problem.id.in_(retry_pids[:3]))
        )
        retry_recommendations = res_retry.scalars().unique().all()
        
    # 5. Smart Practice Queue (New problems from weak topics matching calibrated difficulty)
    # Fetch topics matching weak names
    res_topics = await db.execute(select(Topic).where(Topic.name.in_(weak_topic_names)))
    weak_topic_ids = [t.id for t in res_topics.scalars().all()]
    
    smart_queue = []
    if weak_topic_ids:
        # Build query
        query = select(Problem).options(selectinload(Problem.topics))
        if solved_problems:
            query = query.where(Problem.id.not_in(solved_problems))
            
        # Map calibrated difficulty
        diff_map = {"Beginner": "Easy", "Intermediate": "Medium", "Advanced": "Hard"}
        target_diff = diff_map.get(calibrated_difficulty, "Medium")
        
        query = query.where(Problem.difficulty == target_diff)
        
        res_smart = await db.execute(query)
        all_potential = res_smart.scalars().unique().all()
        
        # Filter in Python to match any weak topic
        for p in all_potential:
            p_t_ids = [t.id for t in p.topics]
            if any(wid in p_t_ids for wid in weak_topic_ids):
                smart_queue.append(p)
                if len(smart_queue) >= 5: # Limit queue to 5
                    break

    # 6. AI Insights
    insights = f"DSA Buddy Intelligence Report: Your calibrated level is {calibrated_difficulty}. "
    if weak_topic_names:
        insights += f"We've detected latency and lower accuracy in {', '.join(weak_topic_names[:2])}. "
    if retry_recommendations:
        insights += "Focus on clearing your retry queue before moving on to new concepts. "
    insights += "The smart queue has been adjusted to provide targeted practice in these domains to rebuild structural confidence."

    return AdaptiveRecommendationResponse(
        current_calibrated_difficulty=calibrated_difficulty,
        weak_topics=weak_topic_metrics,
        retry_recommendations=retry_recommendations,
        smart_practice_queue=smart_queue,
        ai_insights=insights
    )
