from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.api.deps import get_current_user
from app.models.user import User
from app.services.mood_service import MoodService
from app.core.database import get_db
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/history")
async def get_mood_history(
    days: int = Query(30, ge=1, le=365, description="Number of days to look back"),
    limit: int = Query(100, ge=1, le=500, description="Maximum records to return"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's mood history for the specified period
    """
    try:
        mood_service = MoodService(db)
        history = await mood_service.get_user_mood_history(
            user_id=current_user.id,
            days=days,
            limit=limit
        )
        return {"history": history, "count": len(history)}
    except Exception as e:
        logger.error(f"Error fetching mood history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch mood history: {str(e)}")


@router.get("/analytics")
async def get_mood_analytics(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get mood analytics and trends for the specified period
    """
    try:
        mood_service = MoodService(db)
        analytics = await mood_service.get_mood_analytics(
            user_id=current_user.id,
            days=days
        )
        return analytics
    except Exception as e:
        logger.error(f"Error calculating mood analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to calculate analytics: {str(e)}")


@router.get("/latest")
async def get_latest_mood(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's most recent mood record
    """
    try:
        mood_service = MoodService(db)
        latest = await mood_service.get_latest_mood(user_id=current_user.id)
        
        if not latest:
            return {"message": "No mood records found", "mood": None}
        
        return {"mood": latest}
    except Exception as e:
        logger.error(f"Error fetching latest mood: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch latest mood: {str(e)}")
