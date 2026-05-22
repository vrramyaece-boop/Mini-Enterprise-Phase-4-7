# database.py — Sets up the database connection

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

# Load values from .env file
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# create_engine → connects Python to the database
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # needed only for SQLite
)

# SessionLocal → used to talk to the database in each request
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base → all models (tables) will inherit from this
Base = declarative_base()


# This function gives us a DB session per request, then closes it
def get_db():
    db = SessionLocal()
    try:
        yield db          # hand over the session to the route
    finally:
        db.close()        # always close after the request is done
