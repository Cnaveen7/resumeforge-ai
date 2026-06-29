from sqlalchemy.orm import Session
from backend.repositories.base import BaseRepository
from backend.models.evaluation import Evaluation
from typing import List

class EvaluationRepository(BaseRepository[Evaluation]):
    def __init__(self):
        super().__init__(Evaluation)

    def get_by_run(self, db: Session, agent_run_id: str) -> List[Evaluation]:
        return db.query(Evaluation).filter(Evaluation.agent_run_id == agent_run_id).all()

evaluation_repository = EvaluationRepository()
