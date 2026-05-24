import asyncio
from sqlalchemy.future import select
from app.models.company import Company
from app.core.database import SessionLocal

async def seed():
    async with SessionLocal() as session:
        result = await session.execute(select(Company))
        existing = result.scalars().all()
        if existing:
            print("Database already has indexed companies. Skipping seeding.")
            return
            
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
        print("Indexed 3 premium company intelligence entities successfully!")

if __name__ == "__main__":
    asyncio.run(seed())
