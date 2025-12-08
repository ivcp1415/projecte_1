# config.py
from sqlmodel import create_engine, Session
import os
from dotenv import load_dotenv

# Load environment
load_dotenv(dotenv_path=".env")
URL = os.getenv("DATABASE_URL")

# Create engine once (singleton)
engine = create_engine(URL)

def get_engine():
    return engine

def get_session() -> Session:
    """
    Returns session to be utilised accross app
    """
    return Session(engine)

def get_db():
    """"Fast api dependency for db sessions"""
    db = Session(engine)
    try:
        yield db
    finally:
        db.close()

