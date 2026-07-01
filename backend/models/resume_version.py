from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Float, JSON
from sqlalchemy.sql import func
from backend.core.database import Base

class ResumeVersion(Base):
    __tablename__ = "resume_versions"

    id = Column(String, primary_key=True, index=True)
    resume_id = Column(String, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(String, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    tailored_resume = Column(JSON, nullable=False) # Stores the TailoredResumeSchema JSON
    ats_score = Column(Integer, nullable=False)
    keyword_coverage = Column(Float, nullable=False)
    latex_source = Column(String, nullable=True)
    compiled_pdf_path = Column(String, nullable=True)
    export_status = Column(String, nullable=True, default="PENDING")
    latex_compilation_error = Column(String, nullable=True)
    pdf_file_size = Column(Integer, nullable=True)
    pdf_page_count = Column(Integer, nullable=True)
    template_name = Column(String, nullable=True)
    template_version = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
