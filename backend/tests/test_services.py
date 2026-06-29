import pytest
from backend.services.resume_service import resume_service
from backend.services.evaluation_service import evaluation_service
from backend.models.resume import Resume
from backend.schemas.resume import ResumeProfile

def test_chunk_text():
    """
    Test the sliding window text chunking algorithm.
    """
    text = "abcdefghij" # 10 chars
    # Size 4, overlap 2
    # Chunk 1: start 0, end 4 -> "abcd"
    # Chunk 2: start 2 (4-2), end 6 -> "cdef"
    # Chunk 3: start 4 (6-2), end 8 -> "efgh"
    # Chunk 4: start 6 (8-2), end 10 -> "ghij"
    chunks = resume_service._chunk_text(text, chunk_size=4, overlap=2)
    assert chunks == ["abcd", "cdef", "efgh", "ghij", "ij"]

@pytest.mark.asyncio
async def test_evaluation_service(db_session):
    """
    Test completeness and accuracy rules calculations on parsed profile.
    """
    # Create fake resume in SQLite
    profile_data = {
        "name": "Jane Doe",
        "email": "janedoe@resumeforge.ai",
        "phone": "+1-555-0100",
        "linkedin": "linkedin.com/in/janedoe",
        "github": "",
        "skills": ["Python", "FastAPI"],
        "experience": [
            {
                "company": "App Corp",
                "role": "Engineer",
                "years": "1 year",
                "description": "API work"
            }
        ],
        "projects": [],
        "education": [],
        "certifications": [],
        "candidate_type": "Backend Developer",
        "seniority": "Junior",
        "years_of_experience": 1,
        "primary_stack": ["Python"],
        "secondary_stack": ["FastAPI"],
        "domains": ["Web Development"],
        "strengths": ["FastAPI Development"],
        "weaknesses": ["Frontend"],
        "career_summary": "Aspiring Backend Engineer."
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

    # Trigger evaluation
    eval_results = await evaluation_service.evaluate_resume_extraction(db_session, "test-resume-uuid")
    
    assert "completeness" in eval_results
    assert "accuracy" in eval_results
    
    # Check completeness calculations
    # Email, name, skills, experience, candidate_type, seniority, years_of_experience, primary_stack, career_summary are non-empty
    # Projects and education are empty
    # Total core fields checked = 11.
    assert eval_results["completeness"]["score"] > 50.0
    
    # Check accuracy calculations
    # Email is valid, years_of_experience is positive, stack has overlap with skills (Python is in skills) -> Should be 100
    assert eval_results["accuracy"]["score"] == 100.0
