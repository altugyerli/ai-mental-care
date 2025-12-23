from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class WeeklyReport(Base):
    """Model for storing AI-generated weekly mental health reports"""
    __tablename__ = "weekly_reports"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Report period
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    
    # Report content
    summary = Column(Text, nullable=False)
    key_achievements = Column(JSON, nullable=True, default=[])
    risk_factors = Column(JSON, nullable=True, default=[])
    advice_points = Column(JSON, nullable=True, default=[])
    
    # Metrics
    overall_sentiment_score = Column(Float, nullable=True)
    dominant_mood = Column(String(50), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", backref="weekly_reports")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "summary": self.summary,
            "key_achievements": self.key_achievements or [],
            "risk_factors": self.risk_factors or [],
            "advice_points": self.advice_points or [],
            "overall_sentiment_score": self.overall_sentiment_score,
            "dominant_mood": self.dominant_mood,
            "created_at": self.created_at.isoformat()
        }
