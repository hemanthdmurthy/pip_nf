from fastapi import APIRouter
from app.api.v1.endpoints import health, users, auth, profiles, companies, assessments, roadmaps, problems, submissions, adaptive, hints, analytics, revisions, contests, websockets, admin, dsa_buddy, arena

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(profiles.router, prefix="/profiles", tags=["profiles"])
api_router.include_router(companies.router, prefix="/companies", tags=["companies"])
api_router.include_router(assessments.router, prefix="/assessments", tags=["assessments"])
api_router.include_router(roadmaps.router, prefix="/roadmaps", tags=["roadmaps"])
api_router.include_router(problems.router, prefix="/problems", tags=["problems"])
api_router.include_router(submissions.router, prefix="/submissions", tags=["submissions"])
api_router.include_router(adaptive.router, prefix="/adaptive", tags=["adaptive"])
api_router.include_router(hints.router, prefix="/hints", tags=["hints"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(revisions.router, prefix="/revisions", tags=["revisions"])
api_router.include_router(contests.router, prefix="/contests", tags=["contests"])
api_router.include_router(websockets.router, prefix="/ws", tags=["websockets"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(dsa_buddy.router, prefix="/dsa-buddy", tags=["dsa-buddy"])
api_router.include_router(arena.router, prefix="/arena", tags=["arena"])


