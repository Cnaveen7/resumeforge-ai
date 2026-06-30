from sqlalchemy.orm import Session
from backend.repositories.base import BaseRepository
from backend.models.match_analysis import MatchAnalysis
from typing import List, Optional

class MatchAnalysisRepository(BaseRepository[MatchAnalysis]):
    def __init__(self):
        super().__init__(MatchAnalysis)

    def get_by_resume(self, db: Session, resume_id: str) -> List[MatchAnalysis]:
        return db.query(MatchAnalysis).filter(MatchAnalysis.resume_id == resume_id).order_by(MatchAnalysis.created_at.desc()).all()

    def get_by_job(self, db: Session, job_id: str) -> List[MatchAnalysis]:
        return db.query(MatchAnalysis).filter(MatchAnalysis.job_id == job_id).all()

    def get_match(self, db: Session, resume_id: str, job_id: str) -> Optional[MatchAnalysis]:
        return db.query(MatchAnalysis).filter(
            MatchAnalysis.resume_id == resume_id,
            MatchAnalysis.job_id == job_id
        ).first()

match_analysis_repository = MatchAnalysisRepository()
