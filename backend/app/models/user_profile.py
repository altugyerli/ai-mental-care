from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class UserProfile(Base):
    """Model for storing user persona and profile information"""
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    
    # Profile details
    age = Column(Integer, nullable=True)
    occupation = Column(String(100), nullable=True)
    education_level = Column(String(100), nullable=True)
    relationship_status = Column(String(50), nullable=True)
    
    # Personal information
    goals = Column(JSON, nullable=True, default=[])
    interests = Column(JSON, nullable=True, default=[])
    known_constraints = Column(JSON, nullable=True, default=[])
    
    # Agent metadata
    last_discovery_question_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", backref="profile", uselist=False)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "age": self.age,
            "occupation": self.occupation,
            "education_level": self.education_level,
            "relationship_status": self.relationship_status,
            "goals": self.goals or [],
            "interests": self.interests or [],
            "known_constraints": self.known_constraints or [],
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
