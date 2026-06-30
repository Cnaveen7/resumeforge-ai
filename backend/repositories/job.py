from sqlalchemy.orm import Session
from backend.repositories.base import BaseRepository
from backend.models.job import Job
from typing import List

class JobRepository(BaseRepository[Job]):
    def __init__(self):
        super().__init__(Job)

    def get_latest_jobs(self, db: Session, limit: int = 20) -> List[Job]:
        return db.query(Job).order_by(Job.created_at.desc()).limit(limit).all()

job_repository = JobRepository()
