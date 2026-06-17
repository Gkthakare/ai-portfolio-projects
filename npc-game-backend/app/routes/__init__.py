from fastapi import APIRouter

from app.routes import health, npc

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(npc.router, prefix="/npc", tags=["npc"])
