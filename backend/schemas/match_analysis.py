from pydantic import BaseModel, Field
from typing import List
from datetime import datetime

class MatchAnalysisOut(BaseModel):
    id: str
    resume_id: str
    job_id: str
    match_score: int
    matched_skills: List[str]
    missing_skills: List[str]
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    created_at: datetime

    class Config:
        from_attributes = True
