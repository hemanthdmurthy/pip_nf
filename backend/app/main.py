from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import engine
from app.models import Base
from app.api.v1.router import api_router
from app.core.redis import check_redis_connection

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Bootstrap all database tables asynchronously if they don't exist
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("Database tables initialized successfully.")
        
        # Seed companies if empty (crucial for local SQLite transient memories)
        from app.core.database import SessionLocal
        from app.models.company import Company
        from sqlalchemy.future import select
        async with SessionLocal() as session:
            result = await session.execute(select(Company))
            existing = result.scalars().first()
            if not existing:
                companies_seed = [
                    Company(
                        name="Google",
                        logo_url="https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png",
                        frequent_topics="Graphs,Dynamic Programming,Trees,Binary Search",
                        difficulty_distribution="Easy: 15%, Medium: 60%, Hard: 25%",
                        interview_rounds="Online Assessment, Technical Phone Screen, 3x Coding Loops, 1x Googliness Screen",
                        coding_trends="High focus on recursive graph traversals (BFS/DFS), matrix dynamic programming optimizations, and custom trie structures.",
                        insight_summary="Google interviewers assess algorithmic rigor, optimization checks, clean interface modularity, and strong test coverage specifications."
                    ),
                    Company(
                        name="Meta",
                        logo_url="https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Meta_Platforms_Inc._logo.svg/800px-Meta_Platforms_Inc._logo.svg.png",
                        frequent_topics="Arrays,Strings,Sliding Window,Hashing",
                        difficulty_distribution="Easy: 30%, Medium: 60%, Hard: 10%",
                        interview_rounds="Technical Phone Screen, 2x Coding Blocks, 1x Behavioral (Jedi) Screen, 1x System Design Screen",
                        coding_trends="Strong prioritization of sliding window techniques, recursive division-and-conquer, string parsing regex, and custom heaps.",
                        insight_summary="Meta evaluated checks focus on high speed and optimal implementation. Explaining your code while typing is heavily required."
                    ),
                    Company(
                        name="Amazon",
                        logo_url="https://upload.wikimedia.org/wikipedia/commons/thumb/a/a9/Amazon_logo.svg/800px-Amazon_logo.svg.png",
                        frequent_topics="Heaps,Queues,Greedy Algorithms,Tries",
                        difficulty_distribution="Easy: 20%, Medium: 55%, Hard: 25%",
                        interview_rounds="Online Assessment, 3x Technical Loops, 1x System Design Loop, Leadership Principles Focus",
                        coding_trends="Recurrent evaluations of LRU caches, greedy pathfinding algorithms, custom stack tracking, and priority queue sorting.",
                        insight_summary="Amazon assesses coding logic in lockstep with the 16 Leadership Principles. Focus heavily on scale, customer obsession, and deep-dive audits."
                    )
                ]
                session.add_all(companies_seed)
                await session.commit()
                print("Database seeded with Google, Meta, and Amazon preparation intelligence successfully.")
                
            # Seed default student user "murthy@placementintelportal.com" if missing
            from app.models.user import User
            from app.models.profile import StudentProfile
            from app.core.security import get_password_hash
            
            result_user = await session.execute(select(User).where(User.email == "murthy@placementintelportal.com"))
            existing_user = result_user.scalars().first()
            if not existing_user:
                murthy_user = User(
                    email="murthy@placementintelportal.com",
                    hashed_password=get_password_hash("murthyPassword123"),
                    is_active=True,
                    is_superuser=False
                )
                session.add(murthy_user)
                await session.commit()
                await session.refresh(murthy_user)
                print("Database seeded with default user murthy@placementintelportal.com successfully.")
                
                # Seed matching StudentProfile with default companies context
                murthy_profile = StudentProfile(
                    user_id=murthy_user.id,
                    skill_level="Beginner",
                    prep_goal="FAANG Placement Prep",
                    weekly_hours=10,
                    preferred_companies="Google,Meta,Amazon"
                )
                session.add(murthy_profile)
                await session.commit()
                print("Database seeded with default StudentProfile for murthy successfully.")
    except Exception as e:
        print(f"CRITICAL: Failed to initialize database tables or seed data: {e}")

    # Startup: Verify Redis connectivity
    redis_ok = await check_redis_connection()
    if redis_ok:
        print("Redis connection verified successfully.")
    else:
        print("WARNING: Redis host unreachable on startup.")
        
    yield
    
    # Shutdown: Clean up database connections and engine pools
    await engine.dispose()
    print("Database connection pools disposed.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

# Set up CORS middleware for secure web access (development settings)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to frontend domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount all endpoint groups
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    """Default backend landing index"""
    return {
        "message": "Welcome to the Placement Intel Portal API",
        "documentation": "/docs",
        "health_check": f"{settings.API_V1_STR}/health"
    }
