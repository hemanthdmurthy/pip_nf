from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.roadmap import Roadmap, RoadmapStep
from app.schemas.roadmap import RoadmapGenerateRequest, RoadmapResponse

router = APIRouter()

@router.post("/generate", response_model=RoadmapResponse)
async def generate_roadmap(
    request: RoadmapGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    MODULE_08_ROADMAP_GENERATOR
    AI Logic to generate personalized learning roadmaps.
    """
    
    # 1. AI Logic Generation
    title = f"AI Personalized Roadmap for {request.preferred_companies}"
    description = f"A custom {request.placement_timeline} placement strategy tailored for a {request.skill_level} level engineer focusing on {request.weak_topics}."
    
    steps_data = []
    
    # Step 1: Topic Priorities
    priorities = f"Based on your goal for {request.preferred_companies} and current {request.skill_level} level, your top priorities are mastering {request.weak_topics}. "
    if "Google" in request.preferred_companies or "Meta" in request.preferred_companies:
        priorities += "Focus heavily on Graph algorithms, Dynamic Programming, and System Design basics."
    steps_data.append({
        "title": "Topic Priorities",
        "description": priorities
    })
    
    # Step 2: Daily Goals
    daily = "1. Solve 2-3 Leetcode questions daily.\n2. Spend 30 mins reviewing core CS fundamentals.\n3. Participate in daily mock interviews or pair programming."
    steps_data.append({
        "title": "Daily Goals",
        "description": daily
    })
    
    # Step 3: Weekly Plans
    weekly = f"Week 1-2: Deep dive into {request.weak_topics}.\nWeek 3-4: Start mock assessments for {request.preferred_companies}.\nContinue iterating and increasing problem difficulty."
    steps_data.append({
        "title": "Weekly Plans",
        "description": weekly
    })
    
    # Step 4: Revision Checkpoints
    revision = f"Checkpoint 1 (End of Week 2): Complete a timed diagnostic on {request.weak_topics}.\nCheckpoint 2 (Mid-timeline): Re-assess overall {request.skill_level} capabilities."
    steps_data.append({
        "title": "Revision Checkpoints",
        "description": revision
    })
    
    # 2. Persist to Database
    db_roadmap = Roadmap(
        user_id=current_user.id,
        title=title,
        description=description
    )
    db.add(db_roadmap)
    await db.flush()  # Flush to get db_roadmap.id
    
    db_steps = []
    for idx, s_data in enumerate(steps_data):
        step = RoadmapStep(
            roadmap_id=db_roadmap.id,
            title=s_data["title"],
            description=s_data["description"],
            order=idx,
            is_completed=False
        )
        db_steps.append(step)
    
    db.add_all(db_steps)
    await db.commit()
    await db.refresh(db_roadmap)
    
    return db_roadmap

@router.get("", response_model=List[RoadmapResponse])
async def get_my_roadmaps(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve all roadmaps generated for the current user."""
    result = await db.execute(
        select(Roadmap)
        .where(Roadmap.user_id == current_user.id)
        .order_by(Roadmap.created_at.desc())
    )
    roadmaps = result.scalars().unique().all()
    return roadmaps
