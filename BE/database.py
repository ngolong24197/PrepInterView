from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv



env_file = ".env.local" if os.getenv("ENVIRONMENT", "development") == "development" else ".env.production"
load_dotenv(env_file)

# Database URL from .env 
DATABASE_URL = os.getenv("DATABASE_URL")
print("test",DATABASE_URL)
if not DATABASE_URL:
    raise Exception("DATABASE_URL not found in .env file!")

# Check environment
IS_PRODUCTION = os.getenv("ENVIRONMENT", "development") == "production"

# SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=not IS_PRODUCTION  
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()

# Dependency for FastAPI routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
