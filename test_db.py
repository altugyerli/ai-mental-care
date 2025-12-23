import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load environment variables
load_dotenv(dotenv_path="/Users/altug/Desktop/ai mental care/backend/.env")

DATABASE_URL = os.getenv("DATABASE_URL")
print(f"All env vars: {os.environ}")
print(f"DATABASE_URL: {DATABASE_URL}")
print(f"Connecting to: {DATABASE_URL}")

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version()"))
        print("Database connection successful!")
        print("Version:", result.fetchone()[0])
except Exception as e:
    print(f"Database connection failed: {e}")