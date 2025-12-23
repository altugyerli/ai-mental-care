from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.models.mood_history import MoodHistory
import logging

logger = logging.getLogger(__name__)


class MoodService:
    """Service for handling mood history and analytics"""

    def __init__(self, db: Session):
        self.db = db

    async def save_mood_state(
        self,
        user_id: int,
        overall_state: Dict[str, Any],
        conversation_id: Optional[str] = None,
        message_id: Optional[str] = None
    ) -> MoodHistory:
        """
        Save user's emotional state from AI analysis
        
        Args:
            user_id: User ID
            overall_state: Emotional state from AI analysis
            conversation_id: Optional conversation ID
            message_id: Optional message ID
            
        Returns:
            Created MoodHistory record
        """
        try:
            mood_record = MoodHistory(
                user_id=user_id,
                conversation_id=conversation_id,
                message_id=message_id,
                overall_mood=overall_state.get("overall_mood", "nötr"),
                mood_trend=overall_state.get("mood_trend"),
                emotional_summary=overall_state.get("emotional_summary"),
                support_level=overall_state.get("support_level"),
                concern_level=overall_state.get("concern_level"),
                key_emotions=overall_state.get("key_emotions", []),
                positive_signs=overall_state.get("positive_signs", []),
                areas_of_concern=overall_state.get("areas_of_concern", [])
            )
            
            self.db.add(mood_record)
            self.db.commit()
            self.db.refresh(mood_record)
            
            logger.info(f"Saved mood state for user {user_id}: {mood_record.overall_mood}")
            return mood_record
            
        except Exception as e:
            logger.error(f"Error saving mood state: {str(e)}")
            self.db.rollback()
            raise

    async def get_user_mood_history(
        self,
        user_id: int,
        days: int = 30,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get user's mood history for specified period
        
        Args:
            user_id: User ID
            days: Number of days to look back
            limit: Maximum number of records
            
        Returns:
            List of mood history records
        """
        try:
            start_date = datetime.utcnow() - timedelta(days=days)
            
            records = self.db.query(MoodHistory).filter(
                MoodHistory.user_id == user_id,
                MoodHistory.created_at >= start_date
            ).order_by(desc(MoodHistory.created_at)).limit(limit).all()
            
            return [record.to_dict() for record in records]
            
        except Exception as e:
            logger.error(f"Error fetching mood history: {str(e)}")
            raise

    async def get_mood_analytics(
        self,
        user_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get mood analytics and trends for user
        
        Args:
            user_id: User ID
            days: Number of days to analyze
            
        Returns:
            Analytics data including trends, distributions, and summaries
        """
        try:
            start_date = datetime.utcnow() - timedelta(days=days)
            
            # Get all records in period
            records = self.db.query(MoodHistory).filter(
                MoodHistory.user_id == user_id,
                MoodHistory.created_at >= start_date
            ).order_by(MoodHistory.created_at).all()
            
            if not records:
                return {
                    "total_entries": 0,
                    "period_days": days,
                    "mood_distribution": {},
                    "trend": "no_data",
                    "most_common_mood": None,
                    "concern_levels": {},
                    "support_levels": {},
                    "common_emotions": [],
                    "weekly_summary": []
                }
            
            # Calculate mood distribution
            mood_counts = {}
            concern_counts = {}
            support_counts = {}
            all_emotions = []
            
            for record in records:
                # Mood distribution
                mood = record.overall_mood or "nötr"
                mood_counts[mood] = mood_counts.get(mood, 0) + 1
                
                # Concern level distribution
                concern = record.concern_level or "normal"
                concern_counts[concern] = concern_counts.get(concern, 0) + 1
                
                # Support level distribution
                support = record.support_level or "normal"
                support_counts[support] = support_counts.get(support, 0) + 1
                
                # Collect emotions
                if record.key_emotions:
                    all_emotions.extend(record.key_emotions)
            
            # Most common emotions
            emotion_counts = {}
            for emotion in all_emotions:
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            common_emotions = sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True)[:5]
            
            # Calculate trend (comparing first and last third of records)
            if len(records) >= 3:
                third = len(records) // 3
                early_moods = [r.overall_mood for r in records[:third]]
                late_moods = [r.overall_mood for r in records[-third:]]
                
                def mood_score(mood):
                    scores = {"pozitif": 1, "nötr": 0, "karışık": -0.5, "negatif": -1}
                    return scores.get(mood, 0)
                
                early_avg = sum(mood_score(m) for m in early_moods) / len(early_moods)
                late_avg = sum(mood_score(m) for m in late_moods) / len(late_moods)
                
                if late_avg > early_avg + 0.2:
                    trend = "iyileşiyor"
                elif late_avg < early_avg - 0.2:
                    trend = "kötüleşiyor"
                else:
                    trend = "stabil"
            else:
                trend = "yetersiz_veri"
            
            # Weekly summary
            weekly_data = {}
            for record in records:
                week_start = record.created_at - timedelta(days=record.created_at.weekday())
                week_key = week_start.strftime("%Y-%m-%d")
                
                if week_key not in weekly_data:
                    weekly_data[week_key] = {"moods": [], "count": 0}
                
                weekly_data[week_key]["moods"].append(record.overall_mood)
                weekly_data[week_key]["count"] += 1
            
            weekly_summary = []
            for week_key in sorted(weekly_data.keys()):
                data = weekly_data[week_key]
                most_common = max(set(data["moods"]), key=data["moods"].count)
                weekly_summary.append({
                    "week_start": week_key,
                    "entry_count": data["count"],
                    "dominant_mood": most_common
                })
            
            return {
                "total_entries": len(records),
                "period_days": days,
                "mood_distribution": mood_counts,
                "trend": trend,
                "most_common_mood": max(mood_counts, key=mood_counts.get) if mood_counts else None,
                "concern_levels": concern_counts,
                "support_levels": support_counts,
                "common_emotions": [{"emotion": e, "count": c} for e, c in common_emotions],
                "weekly_summary": weekly_summary
            }
            
        except Exception as e:
            logger.error(f"Error calculating mood analytics: {str(e)}")
            raise

    async def get_latest_mood(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user's latest mood record"""
        try:
            record = self.db.query(MoodHistory).filter(
                MoodHistory.user_id == user_id
            ).order_by(desc(MoodHistory.created_at)).first()
            
            return record.to_dict() if record else None
            
        except Exception as e:
            logger.error(f"Error fetching latest mood: {str(e)}")
            raise
