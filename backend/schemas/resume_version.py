from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

# ==========================================
# Gemini SDK schemas (strict constraints)
# ==========================================
class TailoredExperienceSectionGemini(BaseModel):
    company: str = Field(description="Name of the company or organization")
    role: str = Field(description="Job title or role name")
    years: str = Field(description="Years of employment (e.g. 2021 - 2024 or 2 years)")
    description: str = Field(description="Optimized bullet points or paragraph of achievements and responsibilities, incorporating keywords")

class TailoredProjectSectionGemini(BaseModel):
    title: str = Field(description="Name or title of the project")
    technologies: List[str] = Field(description="List of technologies used in this project")
    description: str = Field(description="Optimized bullet points or paragraph description highlighting relevant keywords and fit")

class TailoredResumeSchemaGemini(BaseModel):
    career_summary: str = Field(description="ATS-optimized professional summary tailored to the job description")
    skills: List[str] = Field(description="Optimized list of skills highlighting target keywords first")
    experience: List[TailoredExperienceSectionGemini] # NO Field(description=...) here to avoid allOf generation
    projects: List[TailoredProjectSectionGemini]       # NO Field(description=...) here to avoid allOf generation
    ats_keywords: List[str] = Field(description="List of ATS keywords added or optimized in this tailored resume")
    recruiter_optimizations: List[str] = Field(description="Optimizations done specifically for recruiter readability and impact")

class LatexGenerationGeminiSchema(BaseModel):
    latex_code: str = Field(description="The complete, compile-ready LaTeX code for the resume")

# ==========================================
# Internal Application schemas
# ==========================================
class ResumeVersionBase(BaseModel):
    resume_id: str
    job_id: str
    version_number: int
    tailored_resume: Dict[str, Any]
    ats_score: int
    keyword_coverage: float
    latex_source: Optional[str] = None
    compiled_pdf_path: Optional[str] = None
    export_status: Optional[str] = "PENDING"
    latex_compilation_error: Optional[str] = None
    pdf_file_size: Optional[int] = None
    pdf_page_count: Optional[int] = None
    template_name: Optional[str] = None
    template_version: Optional[str] = None

class ResumeVersionCreate(BaseModel):
    resume_id: str
    job_id: str
    tailored_resume: Dict[str, Any]
    ats_score: int
    keyword_coverage: float
    latex_source: Optional[str] = None
    compiled_pdf_path: Optional[str] = None
    export_status: Optional[str] = "PENDING"
    latex_compilation_error: Optional[str] = None
    pdf_file_size: Optional[int] = None
    pdf_page_count: Optional[int] = None
    template_name: Optional[str] = None
    template_version: Optional[str] = None

class ResumeVersionOut(ResumeVersionBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True
