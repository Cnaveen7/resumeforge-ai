from sqlalchemy.orm import Session
from backend.repositories.base import BaseRepository
from backend.models.resume_version import ResumeVersion
from typing import List, Optional

class ResumeVersionRepository(BaseRepository[ResumeVersion]):
    def __init__(self):
        super().__init__(ResumeVersion)

    def get_by_resume_and_job(self, db: Session, resume_id: str, job_id: str) -> List[ResumeVersion]:
        return db.query(ResumeVersion).filter(
            ResumeVersion.resume_id == resume_id,
            ResumeVersion.job_id == job_id
        ).order_by(ResumeVersion.version_number.desc()).all()

    def get_latest_version(self, db: Session, resume_id: str, job_id: str) -> Optional[ResumeVersion]:
        return db.query(ResumeVersion).filter(
            ResumeVersion.resume_id == resume_id,
            ResumeVersion.job_id == job_id
        ).order_by(ResumeVersion.version_number.desc()).first()

    def get_version(self, db: Session, resume_id: str, job_id: str, version_number: int) -> Optional[ResumeVersion]:
        return db.query(ResumeVersion).filter(
            ResumeVersion.resume_id == resume_id,
            ResumeVersion.job_id == job_id,
            ResumeVersion.version_number == version_number
        ).first()

resume_version_repository = ResumeVersionRepository()
