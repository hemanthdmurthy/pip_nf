import uuid
import json
import asyncio
from datetime import datetime, timezone
from typing import List, Dict
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db, async_session_maker
from app.core.redis import CacheService
from app.api.deps import get_current_user
from app.models.user import User
from app.models.contest import Contest
from app.models.problem import Problem
from app.models.submission import Submission
from app.schemas.contest import ContestResponse, ContestCreate

router = APIRouter()

# -------------------------------------------------------------------
# WebSocket Manager for Live Rankings & Contest Timers
# -------------------------------------------------------------------
class ContestConnectionManager:
    def __init__(self):
        # Maps contest_id to a list of active websocket connections
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, contest_id: str):
        await websocket.accept()
        if contest_id not in self.active_connections:
            self.active_connections[contest_id] = []
        self.active_connections[contest_id].append(websocket)

    def disconnect(self, websocket: WebSocket, contest_id: str):
        if contest_id in self.active_connections:
            if websocket in self.active_connections[contest_id]:
                self.active_connections[contest_id].remove(websocket)
            if not self.active_connections[contest_id]:
                del self.active_connections[contest_id]

    async def broadcast_leaderboard(self, contest_id: str):
        if contest_id not in self.active_connections or not self.active_connections[contest_id]:
            return
            
        # 1. Attempt to fetch from Redis Leaderboard Cache first
        cache_key = f"contest_leaderboard_{contest_id}"
        cached_board = await CacheService.get(cache_key)
        
        if cached_board is not None:
            leaderboard_data = cached_board
        else:
            # 2. Dynamically calculate leaderboard inside an async DB session
            leaderboard_data = []
            async with async_session_maker() as db:
                res_contest = await db.execute(
                select(Contest).options(selectinload(Contest.problems))
                .where(Contest.id == uuid.UUID(contest_id))
            )
            contest = res_contest.scalars().first()
            
            if contest:
                problem_ids = [p.id for p in contest.problems]
                if problem_ids:
                    # Query submissions for these problems within the contest timeframe
                    res_subs = await db.execute(
                        select(Submission).options(selectinload(Submission.user))
                        .where(
                            Submission.problem_id.in_(problem_ids),
                            Submission.created_at >= contest.start_time,
                            Submission.created_at <= contest.end_time,
                            Submission.status == "Accepted"
                        )
                    )
                    submissions = res_subs.scalars().all()
                    
                    user_scores = {}
                    for sub in submissions:
                        uid = sub.user_id
                        if uid not in user_scores:
                            user_scores[uid] = {
                                "username": sub.user.full_name or sub.user.email,
                                "score": 0,
                                "solved": set(),
                                "penalty": 0.0
                            }
                        
                        # Only count first accepted submission for a problem
                        if sub.problem_id not in user_scores[uid]["solved"]:
                            user_scores[uid]["solved"].add(sub.problem_id)
                            user_scores[uid]["score"] += 100 # Mock scoring 100 pts per problem
                            
                            # Add time penalty (minutes since contest start)
                            delta = sub.created_at - contest.start_time
                            user_scores[uid]["penalty"] += delta.total_seconds() / 60.0

                    # Convert to list and sort (highest score, then lowest penalty)
                    for data in user_scores.values():
                        leaderboard_data.append({
                            "username": data["username"],
                            "score": data["score"],
                            "problems_solved": len(data["solved"]),
                            "total_time_penalty": round(data["penalty"], 1)
                        })
                        
                    leaderboard_data.sort(key=lambda x: (-x["score"], x["total_time_penalty"]))

            # Save the computed leaderboard in Redis (Cache for 5 seconds)
            cache_key = f"contest_leaderboard_{contest_id}"
            await CacheService.set(cache_key, leaderboard_data, expire_seconds=5)

        # Send to all connected clients
        payload = {
            "type": "leaderboard_update",
            "data": leaderboard_data,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        dead_connections = []
        for connection in self.active_connections[contest_id]:
            try:
                await connection.send_json(payload)
            except:
                dead_connections.append(connection)
                
        for dead in dead_connections:
            self.disconnect(dead, contest_id)

manager = ContestConnectionManager()

# Background task to push live updates periodically
async def leaderboard_broadcaster(contest_id: str):
    while contest_id in manager.active_connections:
        await manager.broadcast_leaderboard(contest_id)
        await asyncio.sleep(5) # Broadcast every 5 seconds

@router.websocket("/ws/{contest_id}")
async def websocket_contest_endpoint(websocket: WebSocket, contest_id: str):
    """Realtime WebSocket endpoint for live rankings and timers"""
    await manager.connect(websocket, contest_id)
    
    # Start broadcast task if it's the first connection
    if len(manager.active_connections[contest_id]) == 1:
        asyncio.create_task(leaderboard_broadcaster(contest_id))
        
    try:
        while True:
            data = await websocket.receive_text()
            # Can handle incoming WS messages (e.g., ping)
    except WebSocketDisconnect:
        manager.disconnect(websocket, contest_id)


# -------------------------------------------------------------------
# REST API Endpoints
# -------------------------------------------------------------------

@router.get("", response_model=List[ContestResponse])
async def get_contests(db: AsyncSession = Depends(get_db)):
    """Retrieve all competitive contests"""
    res = await db.execute(select(Contest).order_by(Contest.start_time.desc()))
    contests = res.scalars().all()
    
    now = datetime.now(timezone.utc)
    
    response = []
    for c in contests:
        # Determine if active
        # Convert c.start_time to UTC if naive
        st = c.start_time.replace(tzinfo=timezone.utc) if c.start_time.tzinfo is None else c.start_time
        et = c.end_time.replace(tzinfo=timezone.utc) if c.end_time.tzinfo is None else c.end_time
        
        is_active = st <= now <= et
        
        response.append(ContestResponse(
            id=c.id,
            title=c.title,
            description=c.description,
            start_time=c.start_time,
            end_time=c.end_time,
            is_active=is_active
        ))
    return response

@router.post("", response_model=ContestResponse)
async def create_contest(
    contest_in: ContestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Admin: Create a new contest"""
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Not enough privileges")
        
    # Verify problems
    res_probs = await db.execute(select(Problem).where(Problem.id.in_(contest_in.problem_ids)))
    problems = res_probs.scalars().all()
    
    if len(problems) != len(contest_in.problem_ids):
        raise HTTPException(status_code=400, detail="Some problem IDs are invalid")
        
    new_contest = Contest(
        title=contest_in.title,
        description=contest_in.description,
        start_time=contest_in.start_time,
        end_time=contest_in.end_time,
        problems=problems
    )
    db.add(new_contest)
    await db.commit()
    await db.refresh(new_contest)
    
    return ContestResponse(
        id=new_contest.id,
        title=new_contest.title,
        description=new_contest.description,
        start_time=new_contest.start_time,
        end_time=new_contest.end_time,
        is_active=False
    )
