from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.services.profile_service import ProfileService
from typing import Dict, Any

router = APIRouter()


@router.get("/")
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's profile"""
    service = ProfileService(db)
    profile = await service.get_or_create_profile(current_user.id)
    return profile.to_dict()


@router.patch("/")
async def update_profile(
    data: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user's profile information"""
    service = ProfileService(db)
    profile = await service.update_profile(current_user.id, data)
    return profile.to_dict()
