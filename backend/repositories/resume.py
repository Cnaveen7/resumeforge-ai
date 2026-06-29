from sqlalchemy.orm import Session
from backend.repositories.base import BaseRepository
from backend.models.resume import Resume
from typing import List, Optional

class ResumeRepository(BaseRepository[Resume]):
    def __init__(self):
        super().__init__(Resume)

    def get_by_user(self, db: Session, user_id: str) -> List[Resume]:
        return db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.created_at.desc()).all()
        
    def get_active(self, db: Session, user_id: str) -> Optional[Resume]:
        return db.query(Resume).filter(Resume.user_id == user_id, Resume.is_active == True).first()

    def set_active(self, db: Session, user_id: str, resume_id: str) -> Optional[Resume]:
        # Set all resumes for this user to inactive
        db.query(Resume).filter(Resume.user_id == user_id).update({Resume.is_active: False})
        
        # Set target resume to active
        resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == user_id).first()
        if resume:
            resume.is_active = True
            db.commit()
            db.refresh(resume)
        return resume

resume_repository = ResumeRepository()
