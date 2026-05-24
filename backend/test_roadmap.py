import asyncio
from app.core.database import SessionLocal, engine
from app.models.base import Base
from app.models.user import User
from app.schemas.roadmap import RoadmapGenerateRequest
from app.api.v1.endpoints.roadmaps import generate_roadmap

async def test():
    async with SessionLocal() as db:
        # Create user
        test_user = User(
            email="roadmap_test@example.com",
            hashed_password="hash",
            full_name="Roadmap Test User"
        )
        db.add(test_user)
        await db.commit()
        await db.refresh(test_user)
        
        request = RoadmapGenerateRequest(
            preferred_companies="Google, Amazon",
            skill_level="Intermediate",
            weak_topics="Dynamic Programming, Trees",
            placement_timeline="3 months"
        )
        
        roadmap = await generate_roadmap(request, db, test_user)
        print("Roadmap Title:", roadmap.title)
        print("Roadmap Description:", roadmap.description)
        
        for step in roadmap.steps:
            print(f"Step {step.order}: {step.title}")
            print(f"Description: {step.description}\n")

if __name__ == "__main__":
    asyncio.run(test())
