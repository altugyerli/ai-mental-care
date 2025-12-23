from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# SQLAlchemy database URL - use SQLite for development
# To use PostgreSQL, set DATABASE_URL environment variable
# SQLAlchemy database URL - prioritize environment variable (PostgreSQL)
SQLALCHEMY_DATABASE_URL = settings.database_url or "sqlite:///./mental_health_chatbot.db"

# Create engine with appropriate arguments based on DB type
is_sqlite = SQLALCHEMY_DATABASE_URL.startswith("sqlite")
engine_args = {"check_same_thread": False} if is_sqlite else {}

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args=engine_args
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency to get DB session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()





