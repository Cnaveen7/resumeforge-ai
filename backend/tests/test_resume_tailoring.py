import pytest
import json
from unittest.mock import MagicMock
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

from backend.schemas.resume_version import TailoredResumeSchemaGemini, ResumeVersionOut
from backend.services.evaluation_service import evaluation_service
from backend.services.resume_tailoring_service import resume_tailoring_service
from backend.models.resume import Resume
from backend.models.job import Job
from backend.models.match_analysis import MatchAnalysis
from backend.models.resume_version import ResumeVersion
from backend.models.agent_run import AgentRun
from backend.models.evaluation import Evaluation

# =====================================================================
# 1. Schema Compatibility Test
# =====================================================================
def test_schema_compatibility():
    """
    Ensure the Gemini SDK schema compiles cleanly without nested Field metadata,
    unions, or optional fields that generate "allOf" references in JSON schema.
    """
    schema = TailoredResumeSchemaGemini.model_json_schema()
    schema_str = json.dumps(schema)
    
    # Assert "allOf" is completely absent from the serialized schema.
    assert "allOf" not in schema_str
    
    # Also assert that there are no Optional or Union structures that Gemini SDK dislikes
    assert "anyOf" not in schema_str
    assert "oneOf" not in schema_str

# =====================================================================
# 2. Factual Consistency Regression Tests
# =====================================================================
@pytest.fixture
def mock_profiles():
    original = {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "skills": ["Python", "FastAPI"],
        "primary_stack": ["Python"],
        "secondary_stack": ["FastAPI"],
        "experience": [
            {
                "company": "Alphabet",
                "role": "Engineer",
                "years": "2020 - 2023",
                "description": "Wrote backend code."
            }
        ],
        "projects": [
            {
                "title": "Acapella",
                "technologies": ["Python"],
                "description": "Music app."
            }
        ],
        "certifications": ["AWS Practitioner"]
    }
    tailored = {
        "career_summary": "Tailored career summary.",
        "skills": ["Python", "FastAPI"],
        "experience": [
            {
                "company": "Alphabet",
                "role": "Engineer",
                "years": "2020 - 2023",
                "description": "Wrote backend code in Python."
            }
        ],
        "projects": [
            {
                "title": "Acapella",
                "technologies": ["Python"],
                "description": "Music app."
            }
        ],
        "ats_keywords": ["Python"],
        "recruiter_optimizations": ["Optimized skills order"]
    }
    return original, tailored

def test_validate_factual_consistency_success(mock_profiles):
    original, tailored = mock_profiles
    errors = evaluation_service.validate_factual_consistency(original, tailored)
    assert len(errors) == 0

def test_validate_factual_consistency_hallucinated_company(mock_profiles):
    original, tailored = mock_profiles
    tailored["experience"][0]["company"] = "Meta"  # Hallucination!
    errors = evaluation_service.validate_factual_consistency(original, tailored)
    assert any("Hallucinated company" in err for err in errors)

def test_validate_factual_consistency_hallucinated_project(mock_profiles):
    original, tailored = mock_profiles
    tailored["projects"][0]["title"] = "SkyNet"  # Hallucination!
    errors = evaluation_service.validate_factual_consistency(original, tailored)
    assert any("Hallucinated project" in err for err in errors)

def test_validate_factual_consistency_hallucinated_technology(mock_profiles):
    original, tailored = mock_profiles
    tailored["skills"].append("Rust")  # Hallucination!
    errors = evaluation_service.validate_factual_consistency(original, tailored)
    assert any("Hallucinated technology" in err for err in errors)

def test_validate_factual_consistency_hallucinated_certification(mock_profiles):
    original, tailored = mock_profiles
    tailored["career_summary"] = "Google Cloud Professional certified architect."  # Hallucination!
    errors = evaluation_service.validate_factual_consistency(original, tailored)
    assert any("Hallucinated certification" in err for err in errors)

def test_validate_factual_consistency_modified_employment_dates(mock_profiles):
    original, tailored = mock_profiles
    tailored["experience"][0]["years"] = "2019 - 2024"  # Shifted dates!
    errors = evaluation_service.validate_factual_consistency(original, tailored)
    assert any("Modified employment dates" in err for err in errors)

# =====================================================================
# 3. Malformed Gemini Response and Error Persistence Tests
# =====================================================================
@pytest.mark.asyncio
async def test_malformed_gemini_response_persistence(db_session, monkeypatch):
    # Setup database with a resume and a job
    resume = Resume(
        id="test-res-uuid",
        user_id="00000000-0000-0000-0000-000000000000",
        file_name="resume.pdf",
        file_type="pdf",
        file_path="/tmp/resume.pdf",
        raw_text="Jane Doe. Python, FastAPI.",
        parsed_resume={
            "name": "Jane", "email": "jane@example.com", "skills": ["Python"],
            "experience": [{"company": "A", "role": "E", "years": "2020", "description": "d"}],
            "projects": [{"title": "P", "technologies": ["Python"], "description": "d"}],
            "certifications": []
        },
        is_active=True
    )
    job = Job(
        id="test-job-uuid",
        title="Engineer",
        company="Tech Corp",
        job_description="Requires Python and Django.",
        parsed_job_json={"required_skills": ["Python"], "technologies": ["Python"]}
    )
    db_session.add(resume)
    db_session.add(job)
    db_session.commit()

    # Mock agent to return raw invalid JSON content
    mock_agent = MagicMock()
    async def mock_tailor(*args, **kwargs):
        raise ValueError("Malformed JSON response from Gemini: Expecting property name")
    mock_agent.tailor_resume = mock_tailor
    mock_agent.prompt_version = "v1"
    mock_agent.primary_model = "gemini-3.5-flash"
    monkeypatch.setattr(resume_tailoring_service, "agent", mock_agent)

    # Calling the service should raise a ValueError and record a failed AgentRun
    with pytest.raises(ValueError) as exc:
        await resume_tailoring_service.tailor_resume(db_session, "00000000-0000-0000-0000-000000000000", "test-res-uuid", "test-job-uuid")

    assert "Malformed JSON" in str(exc.value)
    
    # Query database for AgentRun
    run = db_session.query(AgentRun).filter(AgentRun.agent_name == "ResumeTailoringAgent").first()
    assert run is not None
    assert run.status == "failed"
    assert "Malformed JSON" in run.error_message
    assert run.output_data["validation_errors"] is not None

# =====================================================================
# 4. Service End-to-End & Rollback Tests
# =====================================================================
@pytest.mark.asyncio
async def test_resume_tailoring_service_flow(db_session, monkeypatch):
    # Setup DB
    resume = Resume(
        id="test-res-flow",
        user_id="00000000-0000-0000-0000-000000000000",
        file_name="resume.pdf",
        file_type="pdf",
        file_path="/tmp/resume.pdf",
        raw_text="John Doe. Python, FastAPI.",
        parsed_resume={
            "name": "John Doe", "email": "johndoe@example.com", "skills": ["Python", "FastAPI", "React", "Docker"],
            "experience": [{"company": "Tech Corp", "role": "Software Engineer", "years": "2021 - 2024", "description": "Built backend services."}],
            "projects": [{"title": "Resume Forge", "technologies": ["React", "FastAPI"], "description": "Resume tools."}],
            "certifications": ["AWS Practitioner"]
        },
        is_active=True
    )
    job = Job(
        id="test-job-flow",
        title="Staff Software Engineer",
        company="Google",
        job_description="Staff Software Engineer Python role. Requires Python, Go, and Distributed Systems.",
        parsed_job_json={"required_skills": ["Python", "Go"], "technologies": ["Python", "Go"]}
    )
    db_session.add(resume)
    db_session.add(job)
    db_session.commit()

    # Call service
    version_record = await resume_tailoring_service.tailor_resume(
        db=db_session,
        user_id="00000000-0000-0000-0000-000000000000",
        resume_id="test-res-flow",
        job_id="test-job-flow"
    )

    assert isinstance(version_record, ResumeVersion)
    assert version_record.version_number == 1
    assert version_record.ats_score > 0
    assert version_record.keyword_coverage > 0.0

    # Ensure before_ats, after_ats, ats_improvement exist
    tailored = version_record.tailored_resume
    assert "before_ats_score" in tailored
    assert "after_ats_score" in tailored
    assert "ats_improvement_score" in tailored
    assert "diff_metadata" in tailored

    # Ensure AgentRun is completed
    run = db_session.query(AgentRun).filter(AgentRun.agent_name == "ResumeTailoringAgent", AgentRun.status == "completed").first()
    assert run is not None
    assert run.output_data["ats_score"] == version_record.ats_score
    assert run.output_data["ats_improvement_score"] is not None

    # Test Rollback Capability
    rollback_record = await resume_tailoring_service.rollback_to_version(
        db=db_session,
        resume_id="test-res-flow",
        job_id="test-job-flow",
        version_number=1
    )
    assert rollback_record.version_number == 2
    assert rollback_record.ats_score == version_record.ats_score
    assert rollback_record.tailored_resume["after_ats_score"] == version_record.tailored_resume["after_ats_score"]

# =====================================================================
# 5. API Endpoints Integration Tests
# =====================================================================
def test_tailor_api_endpoints(client, db_session):
    # Setup data
    resume = Resume(
        id="test-res-api",
        user_id="00000000-0000-0000-0000-000000000000",
        file_name="resume.pdf",
        file_type="pdf",
        file_path="/tmp/resume.pdf",
        raw_text="John Doe. Python, FastAPI.",
        parsed_resume={
            "name": "John Doe", "email": "johndoe@example.com", "skills": ["Python", "FastAPI", "React", "Docker"],
            "experience": [{"company": "Tech Corp", "role": "Software Engineer", "years": "2021 - 2024", "description": "Built backend services."}],
            "projects": [{"title": "Resume Forge", "technologies": ["React", "FastAPI"], "description": "Resume tools."}],
            "certifications": ["AWS Practitioner"]
        },
        is_active=True
    )
    job = Job(
        id="test-job-api",
        title="Staff Software Engineer",
        company="Google",
        job_description="Staff Software Engineer Python role. Requires Python, Go, and Distributed Systems.",
        parsed_job_json={"required_skills": ["Python", "Go"], "technologies": ["Python", "Go"]}
    )
    db_session.add(resume)
    db_session.add(job)
    db_session.commit()

    # 1. POST /api/v1/tailor
    response = client.post(
        "/api/v1/tailor",
        json={"resume_id": "test-res-api", "job_id": "test-job-api"}
    )
    assert response.status_code == 218 or response.status_code == 201  # HTTP_201_CREATED
    data = response.json()
    assert data["version_number"] == 1
    assert data["ats_score"] > 0

    # 2. GET /api/v1/tailor/versions/{resume_id}/{job_id}
    response_list = client.get("/api/v1/tailor/versions/test-res-api/test-job-api")
    assert response_list.status_code == 200
    list_data = response_list.json()
    assert len(list_data) == 1
    assert list_data[0]["version_number"] == 1

    # 3. GET /api/v1/tailor/versions/{id}
    version_id = list_data[0]["id"]
    response_detail = client.get(f"/api/v1/tailor/versions/{version_id}")
    assert response_detail.status_code == 200
    detail_data = response_detail.json()
    assert detail_data["id"] == version_id

    # 4. POST /api/v1/tailor/rollback
    response_rollback = client.post(
        "/api/v1/tailor/rollback",
        json={"resume_id": "test-res-api", "job_id": "test-job-api", "version_number": 1}
    )
    assert response_rollback.status_code == 200
    rb_data = response_rollback.json()
    assert rb_data["version_number"] == 2
