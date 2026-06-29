from sqlalchemy.orm import Session
from backend.repositories.base import BaseRepository
from backend.models.agent_run import AgentRun
from typing import List

class AgentRunRepository(BaseRepository[AgentRun]):
    def __init__(self):
        super().__init__(AgentRun)

    def get_by_user(self, db: Session, user_id: str, limit: int = 20) -> List[AgentRun]:
        return db.query(AgentRun).filter(AgentRun.user_id == user_id).order_by(AgentRun.created_at.desc()).limit(limit).all()

agent_run_repository = AgentRunRepository()
