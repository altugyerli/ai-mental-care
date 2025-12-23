from fastapi import APIRouter
from app.api.v1.endpoints import chat, auth, mood, profile, reports

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(mood.router, prefix="/mood", tags=["mood"])
api_router.include_router(profile.router, prefix="/profile", tags=["profile"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])

