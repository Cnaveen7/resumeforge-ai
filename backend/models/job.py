from sqlalchemy import Column, String, DateTime, JSON
from sqlalchemy.sql import func
from backend.core.database import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=True)
    company = Column(String, nullable=True)
    location = Column(String, nullable=True)
    job_url = Column(String, nullable=True)
    job_description = Column(String, nullable=False)
    parsed_job_json = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
