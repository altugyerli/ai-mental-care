from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.user_profile import UserProfile
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ProfileService:
    """Service for handling user profile and persona information"""

    def __init__(self, db: Session):
        self.db = db

    async def get_or_create_profile(self, user_id: int) -> UserProfile:
        """Get user profile or create a default one if it doesn't exist"""
        profile = self.db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        
        if not profile:
            profile = UserProfile(user_id=user_id)
            self.db.add(profile)
            self.db.commit()
            self.db.refresh(profile)
            logger.info(f"Created default profile for user {user_id}")
            
        return profile

    async def update_profile(self, user_id: int, data: Dict[str, Any]) -> UserProfile:
        """Update user profile with new information"""
        profile = await self.get_or_create_profile(user_id)
        
        for key, value in data.items():
            if hasattr(profile, key) and value is not None:
                setattr(profile, key, value)
        
        self.db.commit()
        self.db.refresh(profile)
        logger.info(f"Updated profile for user {user_id}")
        return profile

    async def update_discovery_info(self, user_id: int, discovered_info: Dict[str, Any]):
        """Update profile fields discovered by AI during conversation"""
        if not discovered_info:
            return
            
        profile = await self.get_or_create_profile(user_id)
        updated = False
        
        # Mapping from discovery keys to model keys
        # The AI returns keys like "age", "occupation", etc.
        for key, value in discovered_info.items():
            if value and hasattr(profile, key) and not getattr(profile, key):
                setattr(profile, key, value)
                updated = True
            elif key == "goals" and isinstance(value, list) and value:
                current_goals = profile.goals or []
                for goal in value:
                    if goal not in current_goals:
                        current_goals.append(goal)
                        updated = True
                profile.goals = current_goals
                
        if updated:
            profile.last_discovery_question_at = datetime.utcnow()
            self.db.commit()
            logger.info(f"Profile discovery update for user {user_id}")
