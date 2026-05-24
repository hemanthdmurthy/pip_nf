import asyncio
from sqlalchemy.future import select
from app.models.user import User
from app.models.company import Company
from app.core.database import SessionLocal

async def test():
    async with SessionLocal() as db:
        user_result = await db.execute(select(User))
        user = user_result.scalars().first()
        print(f"Testing with User: {user.email if user else 'None'}")
        
        comp_result = await db.execute(select(Company))
        comp = comp_result.scalars().first()
        print(f"Testing with Company: {comp.name if comp else 'None'}")
        
        if not user or not comp:
            print("Missing user or company records.")
            return
            
        from app.models.profile import StudentProfile
        profile_result = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))
        profile = profile_result.scalars().first()
        
        skill_boost = 0
        if profile:
            print(f"Loaded StudentProfile. Skill: {profile.skill_level}")
            if profile.skill_level == "Intermediate":
                skill_boost = 10
            elif profile.skill_level == "Advanced":
                skill_boost = 25
                
        total_required = 50
        solved_count = 24
        pct = min(int(((solved_count / total_required) * 100) + skill_boost), 100)
        
        status_level = "Low"
        if pct >= 80:
            status_level = "Excellent"
        elif pct >= 60:
            status_level = "High"
        elif pct >= 40:
            status_level = "Moderate"
            
        priority_list = [topic.strip() for topic in comp.frequent_topics.split(",") if topic.strip()]
        
        print("Calculated Successfully:")
        print(f"Readiness Percentage: {pct}%")
        print(f"Readiness Status: {status_level}")
        print(f"Priority Topics: {priority_list}")

if __name__ == "__main__":
    asyncio.run(test())
