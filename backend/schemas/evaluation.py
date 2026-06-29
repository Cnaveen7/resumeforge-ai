from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class EvaluationBase(BaseModel):
    agent_run_id: str
    metric_name: str
    metric_score: float
    metric_details: Optional[Dict[str, Any]] = None

class EvaluationOut(EvaluationBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True
