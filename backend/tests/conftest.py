import os
os.environ["GEMINI_API_KEY"] = "mock_key"

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.core.database import Base, get_db
from backend.api.main import app
from fastapi.testclient import TestClient
from unittest.mock import MagicMock

# Use in-memory SQLite for testing database operations
from sqlalchemy.pool import StaticPool
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """
    Creates a clean database session for each test.
    """
    from backend.models import User, Resume, AgentRun, Evaluation, ResumeVersion
    print("Base.metadata.tables keys:", list(Base.metadata.tables.keys()))
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        # Seed default user for testing
        from backend.models.user import User
        default_user_id = "00000000-0000-0000-0000-000000000000"
        user = User(id=default_user_id, email="testuser@resumeforge.ai")
        db.add(user)
        db.commit()
        
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session):
    """
    Overrides the FastAPI dependency injection with a mock test database session.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture(autouse=True)
def mock_gemini_and_qdrant(monkeypatch):
    """
    Mocks Google GenAI Client and Qdrant Client to prevent external network calls during tests.
    """
    # 1. Mock QdrantClient
    mock_qdrant = MagicMock()
    # Mock return list of collections
    mock_collection_list = MagicMock()
    mock_collection_list.collections = []
    mock_qdrant.get_collections.return_value = mock_collection_list
    
    # Mock recreate collection and scroll
    mock_qdrant.recreate_collection.return_value = True
    # mock scroll return values (points and offset)
    mock_qdrant.scroll.return_value = ([], None)
    
    monkeypatch.setattr("backend.services.resume_service.QdrantClient", lambda *args, **kwargs: mock_qdrant)
    monkeypatch.setattr("backend.services.evaluation_service.QdrantClient", lambda *args, **kwargs: mock_qdrant)

    # Mock PDF and DOCX text extraction functions on the singleton resume_service
    from backend.services.resume_service import resume_service
    resume_service.qdrant_client = mock_qdrant
    monkeypatch.setattr(resume_service, "_extract_text_from_pdf", lambda file_path: "mock extracted text from pdf")
    monkeypatch.setattr(resume_service, "_extract_text_from_docx", lambda file_path: "mock extracted text from docx")

    # 2. Mock GenAI client for ResumeAgent, JobAnalysisAgent, and Embeddings
    mock_genai_client = MagicMock()
    
    resume_profile_text = """
    {
      "name": "John Doe",
      "email": "johndoe@example.com",
      "phone": "+1-555-0199",
      "linkedin": "linkedin.com/in/johndoe",
      "github": "github.com/johndoe",
      "skills": ["Python", "FastAPI", "React", "Docker"],
      "experience": [
        {
          "company": "Tech Corp",
          "role": "Software Engineer",
          "years": "2021 - 2024",
          "description": "Built backend services."
        }
      ],
      "projects": [
        {
          "title": "Resume Forge",
          "technologies": ["React", "FastAPI"],
          "description": "Resume tools."
        }
      ],
      "education": [
        {
          "institution": "State University",
          "degree": "BS",
          "field_of_study": "Computer Science",
          "graduation_year": "2021"
        }
      ],
      "certifications": ["AWS Practitioner"],
      "candidate_type": "Full Stack Engineer",
      "seniority": "Mid Level",
      "years_of_experience": 3,
      "primary_stack": ["Python", "FastAPI", "React"],
      "secondary_stack": ["Docker", "PostgreSQL"],
      "domains": ["Web Development"],
      "strengths": ["API Design", "Frontend State"],
      "weaknesses": ["Cloud Ops"],
      "career_summary": "Skilled Software Engineer."
    }
    """
    
    mock_usage = MagicMock()
    mock_usage.prompt_token_count = 120
    mock_usage.candidates_token_count = 80
    mock_usage.total_token_count = 200

    def mock_generate_content(model, contents, config=None, **kwargs):
        resp = MagicMock()
        resp.usage_metadata = mock_usage
        
        schema_class = getattr(config, "response_schema", None) if config else None
        schema_name = getattr(schema_class, "__name__", "") if schema_class else ""
        
        if "JobAnalysisResultSchema" in schema_name or "Job" in schema_name:
            resp.text = """
            {
              "job_details": {
                "title": "Staff Software Engineer",
                "company": "Google",
                "location": "Mountain View, CA",
                "required_skills": ["Python", "Go", "Distributed Systems"],
                "preferred_skills": ["Kubernetes", "GCP"],
                "experience_requirements": "5+ years",
                "technologies": ["Python", "Go", "Docker"],
                "domain_knowledge": ["Search", "Cloud Infrastructure"]
              },
              "match_analysis": {
                "match_score": 85,
                "matched_skills": ["Python"],
                "missing_skills": ["Go", "Distributed Systems"],
                "strengths": ["Strong Python experience", "Backend scaling design"],
                "weaknesses": ["Lack of Go experience", "No Kubernetes experience listed"],
                "recommendations": ["Add Go projects to resume", "Highlight GCP certifications"],
                "explanation": "Candidate is strong in Python but lacks Go and distributed systems design."
              }
            }
            """
        elif "TailoredResumeSchemaGemini" in schema_name:
            resp.text = """
            {
              "career_summary": "Tailored career summary highlighting Python and FastAPI skills.",
              "skills": ["Python", "FastAPI", "React", "Docker"],
              "experience": [
                {
                  "company": "Tech Corp",
                  "role": "Software Engineer",
                  "years": "2021 - 2024",
                  "description": "Built backend services using Python and FastAPI."
                }
              ],
              "projects": [
                {
                  "title": "Resume Forge",
                  "technologies": ["React", "FastAPI"],
                  "description": "Resume tools."
                }
              ],
              "ats_keywords": ["Python", "FastAPI", "React"],
              "recruiter_optimizations": ["Highlighted API development expertise"]
            }
            """
        elif config is None or schema_class is None:
            resp.text = "Staff Software Engineer at Google. Requires Python, Go, and Distributed Systems. Location: Mountain View, CA."
        else:
            resp.text = resume_profile_text
            
        return resp

    mock_genai_client.models.generate_content = mock_generate_content

    # Mock embeddings generation
    mock_embedding_obj = MagicMock()
    mock_embedding_obj.values = [0.1] * 768 # mock 768 dimension vector
    
    mock_embed_response = MagicMock()
    mock_embed_response.embeddings = [mock_embedding_obj] * 50 # support multiple batch embeddings
    mock_genai_client.models.embed_content.return_value = mock_embed_response

    monkeypatch.setattr("backend.agents.resume_agent.genai.Client", lambda *args, **kwargs: mock_genai_client)
    monkeypatch.setattr("backend.services.resume_service.genai.Client", lambda *args, **kwargs: mock_genai_client)
    monkeypatch.setattr("backend.agents.job_analysis_agent.genai.Client", lambda *args, **kwargs: mock_genai_client)
    
    return {
        "qdrant": mock_qdrant,
        "gemini": mock_genai_client
    }
