from sqlalchemy.orm import Session
from fastapi import Depends
from backend.core.database import get_db

def get_current_user_id() -> str:
    """
    Returns the single default local user ID for PRP1.
    """
    return "00000000-0000-0000-0000-000000000000"
