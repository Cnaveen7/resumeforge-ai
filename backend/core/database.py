from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.core.config import settings
from backend.core.logger import get_logger

logger = get_logger(__name__)

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def seed_default_user():
    """
    Ensure the single local user exists in the database for PRP1.
    """
    from backend.models.user import User
    
    db = SessionLocal()
    try:
        default_user_id = "00000000-0000-0000-0000-000000000000"
        user = db.query(User).filter(User.id == default_user_id).first()
        if not user:
            logger.info("Seeding default local user in database...", extra={"extra": {"user_id": default_user_id}})
            new_user = User(
                id=default_user_id,
                email="localuser@resumeforge.ai"
            )
            db.add(new_user)
            db.commit()
            logger.info("Seeded default local user successfully.")
        else:
            logger.info("Default local user already exists.")
    except Exception as e:
        logger.error(f"Error seeding default user: {str(e)}")
        db.rollback()
    finally:
        db.close()
