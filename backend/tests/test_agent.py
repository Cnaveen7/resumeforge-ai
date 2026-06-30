import pytest
from backend.agents.resume_agent import ResumeAgent
from backend.schemas.resume import ResumeProfile

@pytest.mark.asyncio
async def test_resume_agent_extraction():
    """
    Verify that ResumeAgent parses raw text and instantiates a valid ResumeProfile schema.
    """
    agent = ResumeAgent()
    profile, usage_metadata, model_used = await agent.extract_profile("My name is John Doe. Email: johndoe@example.com.")
    
    # Assert standard fields extracted by mock
    assert isinstance(profile, ResumeProfile)
    assert profile.name == "John Doe"
    assert profile.email == "johndoe@example.com"
    assert "Python" in profile.skills
    
    # Assert extended fields present
    assert profile.candidate_type == "Full Stack Engineer"
    assert profile.seniority == "Mid Level"
    assert profile.years_of_experience == 3
    assert "FastAPI" in profile.primary_stack
    assert "API Design" in profile.strengths
    assert "Cloud Ops" in profile.weaknesses
