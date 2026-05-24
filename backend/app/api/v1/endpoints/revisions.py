from datetime import datetime, timezone
from typing import List, Dict
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.submission import Submission
from app.models.problem import Problem
from app.models.revision_plan import RevisionPlan
from app.schemas.revision import RevisionScheduleResponse, RevisionReminder, ForgottenTopic

router = APIRouter()

SPACED_REPETITION_INTERVALS = [1, 3, 7, 21, 30, 60]

@router.get("/schedule", response_model=RevisionScheduleResponse)
async def get_revision_schedule(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    MODULE_14_REVISION_ENGINE
    Returns an AI-driven spaced repetition schedule.
    Detects forgotten topics and provides retention reminders.
    """
    
    # 1. Fetch user's successful submissions to trace learning history
    res_subs = await db.execute(
        select(Submission)
        .options(selectinload(Submission.problem).selectinload(Problem.topics))
        .where(Submission.user_id == current_user.id, Submission.status == "Accepted")
        .order_by(Submission.created_at.desc())
    )
    submissions = res_subs.scalars().all()
    
    # Track the last solved date for problems and topics
    last_solved_problem = {}
    last_solved_topic = {}
    
    now = datetime.now(timezone.utc)
    
    for sub in submissions:
        pid = sub.problem.id
        sub_date = sub.created_at
        if sub_date.tzinfo is None:
            sub_date = sub_date.replace(tzinfo=timezone.utc)
            
        if pid not in last_solved_problem:
            last_solved_problem[pid] = (sub.problem, sub_date)
            
        # Track topics
        for topic in sub.problem.topics:
            if topic.name not in last_solved_topic:
                last_solved_topic[topic.name] = sub_date
            else:
                if sub_date > last_solved_topic[topic.name]:
                    last_solved_topic[topic.name] = sub_date

    today_reminders = []
    upcoming_schedule = []
    
    # 2. Spaced Repetition Logic
    for pid, (problem, last_date) in last_solved_problem.items():
        days_since = (now - last_date).days
        
        # Check against intervals
        closest_interval = min(SPACED_REPETITION_INTERVALS, key=lambda x: abs(x - days_since))
        
        # If the days_since is exactly or just passed an interval, it's due today
        if days_since in SPACED_REPETITION_INTERVALS or (days_since > closest_interval and days_since - closest_interval <= 2):
            urgency = "High" if days_since >= 21 else "Medium"
            today_reminders.append(
                RevisionReminder(
                    problem=problem,
                    days_since_solved=days_since,
                    urgency=urgency,
                    reason=f"Spaced repetition target hit ({closest_interval}-day curve)."
                )
            )
        # If it's upcoming in the next 1-3 days
        elif closest_interval > days_since and closest_interval - days_since <= 3:
            upcoming_schedule.append(
                RevisionReminder(
                    problem=problem,
                    days_since_solved=days_since,
                    urgency="Low",
                    reason=f"Upcoming {closest_interval}-day milestone."
                )
            )

    # 3. Forgotten Topic Detection
    forgotten_topics = []
    for topic_name, last_date in last_solved_topic.items():
        days_since = (now - last_date).days
        if days_since >= 14: # 2 weeks without touching a topic
            forgotten_topics.append(
                ForgottenTopic(
                    topic=topic_name,
                    last_practiced_days_ago=days_since,
                    retention_warning="High risk of structural memory decay. Practice recommended."
                )
            )

    # Sort topics by most forgotten
    forgotten_topics.sort(key=lambda x: x.last_practiced_days_ago, reverse=True)

    # 4. Generate AI Insight
    insight = "Your neural retention is strong, but active recall is needed. "
    if forgotten_topics:
        insight += f"We've detected memory decay in {forgotten_topics[0].topic} since you haven't practiced it in {forgotten_topics[0].last_practiced_days_ago} days. "
    if today_reminders:
        insight += f"You have {len(today_reminders)} problems in the optimal Ebbinghaus forgetting curve window today. "
    else:
        insight += "No critical reviews due today. Keep pushing forward with the smart queue!"

    return RevisionScheduleResponse(
        plan_id=None,
        today_reminders=today_reminders,
        upcoming_schedule=upcoming_schedule,
        forgotten_topics=forgotten_topics,
        ai_retention_insight=insight
    )
