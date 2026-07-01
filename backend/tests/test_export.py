import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy.orm import Session
from backend.schemas.resume_version import LatexGenerationGeminiSchema
from backend.services.latex_validation_service import latex_validation_service
from backend.services.latex_compilation_service import latex_compilation_service
from backend.services.resume_export_service import resume_export_service
from backend.models.resume_version import ResumeVersion
from backend.models.resume import Resume
from backend.models.user import User

# =====================================================================
# 1. Schema Compatibility Test
# =====================================================================
def test_latex_schema_compatibility():
    """
    Ensure LatexGenerationGeminiSchema compiles without nested Field metadata,
    unions, or optional fields that generate "allOf" or "anyOf" references in JSON schema.
    """
    schema = LatexGenerationGeminiSchema.model_json_schema()
    schema_str = json.dumps(schema)
    assert "allOf" not in schema_str
    assert "anyOf" not in schema_str
    assert "oneOf" not in schema_str

# =====================================================================
# 2. LaTeX Validation Service Tests
# =====================================================================
def test_latex_validation_success():
    valid_latex = (
        "\\documentclass{article}\n"
        "\\begin{document}\n"
        "Hello World. Escaped character: \\&.\n"
        "\\begin{itemize}\n"
        "\\item Simple point\n"
        "\\end{itemize}\n"
        "\\end{document}"
    )
    errors = latex_validation_service.validate_latex(valid_latex)
    assert len(errors) == 0

def test_latex_validation_unbalanced_braces():
    invalid_latex = (
        "\\documentclass{article}\n"
        "\\begin{document}\n"
        "Unbalanced { open brace.\n"
        "\\end{document}"
    )
    errors = latex_validation_service.validate_latex(invalid_latex)
    assert len(errors) > 0
    assert any("balancing" in err.lower() or "unbalanced" in err.lower() for err in errors)

def test_latex_validation_security_violation():
    malicious_latex = (
        "\\documentclass{article}\n"
        "\\begin{document}\n"
        "Running cmd: \\write18{ls -la}.\n"
        "\\end{document}"
    )
    errors = latex_validation_service.validate_latex(malicious_latex)
    assert len(errors) > 0
    assert any("security" in err.lower() or "forbidden" in err.lower() for err in errors)

def test_latex_validation_environment_mismatch():
    mismatched_latex = (
        "\\documentclass{article}\n"
        "\\begin{document}\n"
        "\\begin{itemize}\n"
        "\\item Point\n"
        "\\end{enumerate}\n"  # Closed with enumerate instead of itemize
        "\\end{document}"
    )
    errors = latex_validation_service.validate_latex(mismatched_latex)
    assert len(errors) > 0
    assert any("mismatch" in err.lower() or "imbalance" in err.lower() for err in errors)

# =====================================================================
# 3. LaTeX Compilation Service Tests
# =====================================================================
def test_latex_compilation_fallback():
    """
    Ensure the compiler falls back to mock mode when no latex compiler binary is in PATH,
    generating a file and returning successfully.
    """
    latex_code = "\\documentclass{article}\\begin{document}Mock\\end{document}"
    
    # Force find_latex_compiler to return None to test the fallback mock mode
    with patch.object(latex_compilation_service, "_find_latex_compiler", return_value=None):
        result = latex_compilation_service.compile_latex(latex_code, "test_mock_run")
        
        assert result["success"] is True
        assert result["compiler_used"] == "mock_compiler"
        assert result["pdf_path"] is not None
        assert result["pdf_file_size"] > 0
        assert result["pdf_page_count"] == 1
        
        # Cleanup mock file
        if result["pdf_path"] and os.path.exists(result["pdf_path"]):
            os.remove(result["pdf_path"])

# =====================================================================
# 4. Resume Export Service Integration Workflow Tests
# =====================================================================
@pytest.mark.asyncio
async def test_resume_export_flow_success(db_session):
    # Setup test models in db
    test_user = User(
        id="test-user-id",
        email="jane@example.com",
    )
    db_session.add(test_user)
    
    test_resume = Resume(
        id="test-resume-id",
        user_id="test-user-id",
        file_name="resume.pdf",
        file_type="pdf",
        file_path="/tmp/resume.pdf",
        raw_text="Jane Doe's resume content",
        parsed_resume={"name": "Jane Doe", "skills": ["Python"]},
        is_active=True
    )
    db_session.add(test_resume)
    
    test_version = ResumeVersion(
        id="test-version-id",
        resume_id="test-resume-id",
        job_id="test-job-id",
        version_number=1,
        tailored_resume={
            "career_summary": "Tailored career summary.",
            "skills": ["Python"],
            "experience": [],
            "projects": []
        },
        ats_score=85,
        keyword_coverage=0.9
    )
    db_session.add(test_version)
    db_session.commit()

    mock_latex_result = LatexGenerationGeminiSchema(
        latex_code="\\documentclass{article}\\begin{document}Tailored Resume\\end{document}"
    )

    # Mock LatexGeneratorAgent to prevent real network calls
    mock_agent = AsyncMock()
    mock_agent.prompt_version = "v1"
    mock_agent.generate_latex.return_value = (
        mock_latex_result,
        {"total_token_count": 100},
        '{"latex_code": "..."}',
        "gemini-3.5-flash",
        0,
        ""
    )

    with patch.object(resume_export_service, "agent", mock_agent):
        # Run export service
        updated_version = await resume_export_service.generate_export(
            db=db_session,
            user_id="test-user-id",
            version_id="test-version-id"
        )
        
        assert updated_version.export_status == "COMPLETED"
        assert updated_version.latex_source == mock_latex_result.latex_code
        assert updated_version.compiled_pdf_path is not None
        assert updated_version.pdf_file_size > 0
        assert updated_version.pdf_page_count == 1
        assert updated_version.template_name == "ResumeForge Standard"
        assert updated_version.template_version == "1.0"
        
        # Verify compiled file cleanup
        if updated_version.compiled_pdf_path and os.path.exists(updated_version.compiled_pdf_path):
            os.remove(updated_version.compiled_pdf_path)

import os
