from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

class JobCreate(BaseModel):
    job_description: Optional[str] = Field(None, description="Raw text of the job description")
    job_url: Optional[str] = Field(None, description="URL of the job posting")

class JobOut(BaseModel):
    id: str
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    job_url: Optional[str] = None
    job_description: str
    parsed_job_json: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True
