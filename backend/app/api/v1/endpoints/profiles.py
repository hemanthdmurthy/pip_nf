from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.profile import StudentProfile
from app.schemas.profile import StudentProfileCreate, StudentProfileUpdate, StudentProfileResponse

router = APIRouter()

@router.get("/me", response_model=StudentProfileResponse)
async def read_my_profile(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve current authenticated user's student profile settings (Protected Route)"""
    result = await db.execute(select(StudentProfile).where(StudentProfile.user_id == current_user.id))
    profile = result.scalars().first()
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found. Please complete onboarding."
        )
    return profile

@router.post("", response_model=StudentProfileResponse, status_code=status.HTTP_201_CREATED)
async def upsert_my_profile(
    profile_in: StudentProfileCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create or update (upsert) current authenticated user's student profile settings"""
    result = await db.execute(select(StudentProfile).where(StudentProfile.user_id == current_user.id))
    existing_profile = result.scalars().first()
    
    if existing_profile:
        # Update existing profile attributes
        existing_profile.skill_level = profile_in.skill_level
        existing_profile.prep_goal = profile_in.prep_goal
        existing_profile.weekly_hours = profile_in.weekly_hours
        existing_profile.preferred_companies = profile_in.preferred_companies
        db.add(existing_profile)
        await db.commit()
        await db.refresh(existing_profile)
        return existing_profile
        
    # Create fresh onboarding profile
    db_profile = StudentProfile(
        user_id=current_user.id,
        skill_level=profile_in.skill_level,
        prep_goal=profile_in.prep_goal,
        weekly_hours=profile_in.weekly_hours,
        preferred_companies=profile_in.preferred_companies
    )
    db.add(db_profile)
    await db.commit()
    await db.refresh(db_profile)
    return db_profile
