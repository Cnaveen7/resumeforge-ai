from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ExperienceSection(BaseModel):
    company: str = Field(description="Name of the company or organization")
    role: str = Field(description="Job title / role name")
    years: str = Field(description="Years of employment, e.g. 2020 - 2024 or 2 years")
    description: str = Field(description="Key responsibilities and achievements")

class ProjectSection(BaseModel):
    title: str = Field(description="Name/title of the project")
    technologies: List[str] = Field(description="List of technologies used in the project. Return empty list if none.")
    description: str = Field(description="Brief summary of the project and your role in it")

class EducationSection(BaseModel):
    institution: str = Field(description="Name of the university/school")
    degree: str = Field(description="Degree name, e.g. Bachelor of Science")
    field_of_study: str = Field(description="Major/field of study")
    graduation_year: str = Field(description="Year of graduation, e.g. 2022")

class ResumeProfile(BaseModel):
    name: str = Field(description="Full name of the candidate")
    email: str = Field(description="Email address of the candidate")
    phone: Optional[str] = Field(description="Contact phone number. Use empty string or null if not found.")
    linkedin: Optional[str] = Field(description="LinkedIn profile URL. Use empty string or null if not found.")
    github: Optional[str] = Field(description="GitHub profile URL. Use empty string or null if not found.")
    skills: List[str] = Field(description="List of all key technical skills")
    experience: List[ExperienceSection] = Field(description="List of professional work experiences")
    projects: List[ProjectSection] = Field(description="List of professional or personal projects")
    education: List[EducationSection] = Field(description="List of degrees and educational institutions")
    certifications: List[str] = Field(description="List of certificates and achievements")
    
    # Extended candidate classification metadata
    candidate_type: str = Field(description="Classification of candidate role, e.g. Full Stack Engineer, Frontend Engineer, AI Engineer")
    seniority: str = Field(description="Seniority level, e.g. Junior, Mid Level, Senior, Lead")
    years_of_experience: int = Field(description="Calculated total years of professional experience as an integer")
    primary_stack: List[str] = Field(description="List of primary technologies/languages (e.g. Python, React, TypeScript)")
    secondary_stack: List[str] = Field(description="List of secondary technologies/databases (e.g. FastAPI, PostgreSQL, Qdrant)")
    domains: List[str] = Field(description="Domains of expertise, e.g. Web Development, GenAI, FinTech, Cloud Computing")
    strengths: List[str] = Field(description="List of key technical or architectural strengths")
    weaknesses: List[str] = Field(description="Areas of relative weakness or missing skills (e.g. Cloud Infrastructure, Kubernetes)")
    career_summary: str = Field(description="A 2-3 sentence career summary tailored to the candidate profile")

class ResumeOut(BaseModel):
    id: str
    user_id: str
    file_name: str
    file_type: str
    file_path: str
    is_active: bool
    parsed_resume: Optional[ResumeProfile] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ResumeMetadataUpdate(BaseModel):
    is_active: Optional[bool] = None
