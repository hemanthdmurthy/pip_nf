from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.core.database import get_db
from app.api.deps import get_current_active_superuser
from app.models.user import User
from app.models.company import Company
from app.models.problem import Problem
from app.models.submission import Submission

router = APIRouter()

@router.get("/stats")
async def get_system_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_superuser)
):
    """
    MODULE_18_ADMIN_PANEL
    Global Analytics Controls: Fetch system-wide metrics.
    """
    users_count = await db.scalar(select(func.count()).select_from(User))
    companies_count = await db.scalar(select(func.count()).select_from(Company))
    problems_count = await db.scalar(select(func.count()).select_from(Problem))
    submissions_count = await db.scalar(select(func.count()).select_from(Submission))
    
    return {
        "total_users": users_count,
        "total_companies": companies_count,
        "total_problems": problems_count,
        "total_submissions": submissions_count
    }

@router.post("/ai-tune")
async def tune_ai_parameters(
    payload: dict,
    current_user: User = Depends(get_current_active_superuser)
):
    """
    AI Tuning Controls: Updates internal configurations for the recommendation engine
    (Mock endpoint demonstrating the control panel connection).
    """
    # e.g., payload = {"difficulty_scaling_factor": 1.2, "enable_experimental_hints": True}
    return {
        "status": "success",
        "message": "AI model parameters successfully re-calibrated.",
        "active_parameters": payload
    }

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_superuser)
):
    """Manage Users: Purge user from system"""
    res = await db.execute(select(User).where(User.id == user_id))
    user = res.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    await db.delete(user)
    await db.commit()
    return {"status": "success", "message": f"User {user.email} removed from ecosystem."}
