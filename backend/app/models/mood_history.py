from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class MoodHistory(Base):
    """Model for storing user's emotional state history"""
    __tablename__ = "mood_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=True, index=True)
    message_id = Column(String(36), nullable=True, index=True)
    
    # Mood data
    overall_mood = Column(String(50), nullable=False)  # pozitif, negatif, karışık, nötr
    mood_trend = Column(String(50), nullable=True)  # iyileşiyor, kötüleşiyor, stabil, dalgalı
    emotional_summary = Column(Text, nullable=True)
    support_level = Column(String(50), nullable=True)  # kritik, yoğun, destekleyici, normal
    concern_level = Column(String(50), nullable=True)  # yüksek, orta, düşük, normal
    key_emotions = Column(JSON, nullable=True)  # List of emotions
    positive_signs = Column(JSON, nullable=True)
    areas_of_concern = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User", back_populates="mood_history")
    conversation = relationship("Conversation", back_populates="mood_history")

    def to_dict(self):
        """Convert to dictionary for API response"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "conversation_id": self.conversation_id,
            "message_id": self.message_id,
            "overall_mood": self.overall_mood,
            "mood_trend": self.mood_trend,
            "emotional_summary": self.emotional_summary,
            "support_level": self.support_level,
            "concern_level": self.concern_level,
            "key_emotions": self.key_emotions or [],
            "positive_signs": self.positive_signs or [],
            "areas_of_concern": self.areas_of_concern or [],
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
