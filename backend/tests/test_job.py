import pytest
from unittest.mock import MagicMock
from backend.agents.job_analysis_agent import JobAnalysisAgent, JobAnalysisResultSchema
from backend.services.job_service import job_service
from backend.models.resume import Resume
from backend.models.job import Job
from backend.models.match_analysis import MatchAnalysis
from backend.models.evaluation import Evaluation

@pytest.mark.asyncio
async def test_job_agent_analysis():
    """
    Test the JobAnalysisAgent directly.
    """
    agent = JobAnalysisAgent()
    mock_resume_profile = {
        "name": "John Doe",
        "candidate_type": "Software Engineer",
        "seniority": "Senior",
        "experience": [],
        "domains": ["Web"],
        "skills": ["Python", "FastAPI"]
    }
    job_desc = "Staff Software Engineer Python role at Google. Requires Python, Go, and Distributed Systems."
    result, usage_metadata, raw_text, model_used = await agent.analyze_job(job_desc, mock_resume_profile)

    assert isinstance(result, JobAnalysisResultSchema)
    assert result.job_details.title == "Staff Software Engineer"
    assert result.job_details.company == "Google"
    assert result.match_analysis.match_score == 85
    assert "Python" in result.match_analysis.matched_skills

@pytest.mark.asyncio
async def test_job_service(db_session, monkeypatch):
    """
    Test the JobService end-to-end (except HTTP calls).
    """
    # Create fake active resume in SQLite db session
    profile_data = {
        "name": "John Doe",
        "email": "johndoe@example.com",
        "candidate_type": "Software Engineer",
        "seniority": "Senior",
        "experience": [],
        "domains": ["Web"],
        "skills": ["Python", "FastAPI"]
    }
    resume = Resume(
        id="test-resume-uuid",
        user_id="00000000-0000-0000-0000-000000000000",
        file_name="resume.pdf",
        file_type="pdf",
        file_path="/tmp/resume.pdf",
        raw_text="Jane Doe. Python, FastAPI.",
        parsed_resume=profile_data,
        is_active=True
    )
    db_session.add(resume)
    db_session.commit()

    # Call job service
    job, match = await job_service.analyze_and_match_job(
        db=db_session,
        user_id="00000000-0000-0000-0000-000000000000",
        job_description="Staff Software Engineer Python role at Google. Requires Python, Go, and Distributed Systems."
    )

    # Check persistence
    assert isinstance(job, Job)
    assert isinstance(match, MatchAnalysis)
    assert job.title == "Staff Software Engineer"
    assert job.company == "Google"
    assert match.match_score == 85

    # Check evaluation persistence
    evals = db_session.query(Evaluation).all()
    assert len(evals) > 0
    metric_names = [e.metric_name for e in evals]
    assert "job_parsing_accuracy" in metric_names
    assert "skill_gap_accuracy" in metric_names
    assert "match_score_confidence" in metric_names
    assert "recommendation_quality" in metric_names
    assert "latency" in metric_names

    # Check version column is populated
    for ev in evals:
        assert ev.version == "1.0.0"

def test_job_api(client, db_session):
    """
    Test jobs API endpoints.
    """
    # Create fake active resume
    profile_data = {
        "name": "John Doe",
        "email": "johndoe@example.com",
        "candidate_type": "Software Engineer",
        "seniority": "Senior",
        "experience": [],
        "domains": ["Web"],
        "skills": ["Python", "FastAPI"]
    }
    resume = Resume(
        id="test-resume-uuid",
        user_id="00000000-0000-0000-0000-000000000000",
        file_name="resume.pdf",
        file_type="pdf",
        file_path="/tmp/resume.pdf",
        raw_text="John Doe. Python, FastAPI.",
        parsed_resume=profile_data,
        is_active=True
    )
    db_session.add(resume)
    db_session.commit()

    # Call analyze job
    response = client.post(
        "/api/v1/jobs/analyze",
        json={"job_description": "Staff Software Engineer Python role at Google. Requires Python, Go, and Distributed Systems."}
    )
    assert response.status_code == 201
    data = response.json()
    assert "job" in data
    assert "match_analysis" in data
    assert data["job"]["title"] == "Staff Software Engineer"
    assert data["match_analysis"]["match_score"] == 85

    # Test list jobs
    list_resp = client.get("/api/v1/jobs")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    # Test recent analyses list
    recent_resp = client.get("/api/v1/jobs/recent")
    assert recent_resp.status_code == 200
    recent_data = recent_resp.json()
    assert len(recent_data) == 1
    assert recent_data[0]["title"] == "Staff Software Engineer"
    assert recent_data[0]["match_score"] == 85


@pytest.mark.asyncio
async def test_job_agent_validation_errors(monkeypatch):
    """
    Verify that JobAnalysisAgent raises ValueError when Gemini returns null fields.
    """
    agent = JobAnalysisAgent()
    mock_resume_profile = {
        "candidate_type": "Software Engineer",
        "seniority": "Senior",
        "experience": [],
        "domains": ["Web"],
        "skills": ["Python"]
    }
    
    # 1. Null Company Test
    mock_genai_client = MagicMock()
    resp = MagicMock()
    resp.text = """
    {
      "job_details": {
        "title": "Staff Software Engineer",
        "company": null,
        "location": "Mountain View, CA",
        "required_skills": ["Python"],
        "preferred_skills": [],
        "experience_requirements": "5+ years",
        "technologies": ["Python"],
        "domain_knowledge": ["Search"]
      },
      "match_analysis": {
        "match_score": 85,
        "matched_skills": ["Python"],
        "missing_skills": [],
        "strengths": ["Strong candidate"],
        "weaknesses": [],
        "recommendations": ["Prepare well"],
        "explanation": "Fit"
      }
    }
    """
    mock_genai_client.models.generate_content.return_value = resp
    monkeypatch.setattr(agent, "_client", mock_genai_client)
    
    with pytest.raises(ValueError) as excinfo:
        await agent.analyze_job("Valid job description that has at least fifty characters in length.", mock_resume_profile)
    assert "Missing required field: company" in str(excinfo.value)

    # 2. Null Location Test
    resp.text = """
    {
      "job_details": {
        "title": "Staff Software Engineer",
        "company": "Google",
        "location": null,
        "required_skills": ["Python"],
        "preferred_skills": [],
        "experience_requirements": "5+ years",
        "technologies": ["Python"],
        "domain_knowledge": ["Search"]
      },
      "match_analysis": {
        "match_score": 85,
        "matched_skills": ["Python"],
        "missing_skills": [],
        "strengths": ["Strong candidate"],
        "weaknesses": [],
        "recommendations": ["Prepare well"],
        "explanation": "Fit"
      }
    }
    """
    with pytest.raises(ValueError) as excinfo:
        await agent.analyze_job("Valid job description that has at least fifty characters in length.", mock_resume_profile)
    assert "Missing required field: location" in str(excinfo.value)

    # 3. Null Title Test
    resp.text = """
    {
      "job_details": {
        "title": null,
        "company": "Google",
        "location": "Mountain View, CA",
        "required_skills": ["Python"],
        "preferred_skills": [],
        "experience_requirements": "5+ years",
        "technologies": ["Python"],
        "domain_knowledge": ["Search"]
      },
      "match_analysis": {
        "match_score": 85,
        "matched_skills": ["Python"],
        "missing_skills": [],
        "strengths": ["Strong candidate"],
        "weaknesses": [],
        "recommendations": ["Prepare well"],
        "explanation": "Fit"
      }
    }
    """
    with pytest.raises(ValueError) as excinfo:
        await agent.analyze_job("Valid job description that has at least fifty characters in length.", mock_resume_profile)
    assert "Missing required field: title" in str(excinfo.value)

    # 4. Null Experience Test
    resp.text = """
    {
      "job_details": {
        "title": "Staff Software Engineer",
        "company": "Google",
        "location": "Mountain View, CA",
        "required_skills": ["Python"],
        "preferred_skills": [],
        "experience_requirements": null,
        "technologies": ["Python"],
        "domain_knowledge": ["Search"]
      },
      "match_analysis": {
        "match_score": 85,
        "matched_skills": ["Python"],
        "missing_skills": [],
        "strengths": ["Strong candidate"],
        "weaknesses": [],
        "recommendations": ["Prepare well"],
        "explanation": "Fit"
      }
    }
    """
    with pytest.raises(ValueError) as excinfo:
        await agent.analyze_job("Valid job description that has at least fifty characters in length.", mock_resume_profile)
    assert "Missing required field: experience" in str(excinfo.value)


@pytest.mark.asyncio
async def test_job_agent_input_validation():
    """
    Verify that JobAnalysisAgent raises ValueError on invalid inputs (partial / malformed job descriptions).
    """
    agent = JobAnalysisAgent()
    mock_resume_profile = {
        "candidate_type": "Software Engineer",
        "seniority": "Senior",
        "experience": [],
        "domains": ["Web"],
        "skills": ["Python"]
    }
    
    # Partial/too short job description
    with pytest.raises(ValueError) as excinfo:
        await agent.analyze_job("Too short", mock_resume_profile)
    assert "Job description is too short or malformed" in str(excinfo.value)

    # Malformed inputs (empty resume profile field)
    invalid_profile = mock_resume_profile.copy()
    invalid_profile["seniority"] = None
    with pytest.raises(ValueError) as excinfo:
        await agent.analyze_job("Valid job description that has at least fifty characters in length.", invalid_profile)
    assert "Missing required field: seniority" in str(excinfo.value)


@pytest.mark.asyncio
async def test_job_agent_malformed_json_response(monkeypatch):
    """
    Verify that JobAnalysisAgent raises ValueError when Gemini returns malformed JSON.
    """
    agent = JobAnalysisAgent()
    mock_resume_profile = {
        "candidate_type": "Software Engineer",
        "seniority": "Senior",
        "experience": [],
        "domains": ["Web"],
        "skills": ["Python"]
    }
    mock_genai_client = MagicMock()
    resp = MagicMock()
    resp.text = "This is not valid JSON"
    mock_genai_client.models.generate_content.return_value = resp
    monkeypatch.setattr(agent, "_client", mock_genai_client)

    with pytest.raises(ValueError) as excinfo:
        await agent.analyze_job("Valid job description that has at least fifty characters in length.", mock_resume_profile)
    assert "Malformed job description or invalid JSON response from Gemini" in str(excinfo.value)


def test_job_analysis_schema_compatibility():
    """
    Verify that JobAnalysisResultSchema doesn't generate 'allOf' schema wrappers,
    avoiding the google-genai SDK attribute crash.
    """
    import json
    schema = JobAnalysisResultSchema.model_json_schema()
    schema_json = json.dumps(schema)
    assert "allOf" not in schema_json
