import pytest
from io import BytesIO

def test_read_root(client):
    """
    Sanity check for root API.
    """
    response = client.get("/")
    assert response.status_code == 200
    assert "ResumeForge AI" in response.json()["message"]

def test_upload_resume_api(client):
    """
    Test resume file upload endpoint.
    """
    # Create a mock PDF file
    file_content = b"%PDF-1.4 mock pdf contents"
    file_io = BytesIO(file_content)
    
    response = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("resume.pdf", file_io, "application/pdf")}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["file_name"] == "resume.pdf"
    assert data["file_type"] == "pdf"
    assert data["is_active"] is True # First upload becomes active
    assert data["parsed_resume"] is not None
    assert data["parsed_resume"]["name"] == "John Doe"

def test_list_and_active_resumes_api(client):
    """
    Test listing uploaded resumes and checking the active resume.
    """
    # Upload first
    file_io = BytesIO(b"docx contents")
    client.post(
        "/api/v1/resumes/upload",
        files={"file": ("resume.docx", file_io, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    )
    
    # List resumes
    list_resp = client.get("/api/v1/resumes")
    assert list_resp.status_code == 200
    resumes = list_resp.json()
    assert len(resumes) == 1
    resume_id = resumes[0]["id"]
    
    # Get specific resume
    get_resp = client.get(f"/api/v1/resumes/{resume_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == resume_id
    
    # Get active resume
    active_resp = client.get("/api/v1/resumes/active")
    assert active_resp.status_code == 200
    assert active_resp.json()["id"] == resume_id

def test_evaluate_resume_api(client):
    """
    Test triggering automated evaluations.
    """
    # Upload first
    file_io = BytesIO(b"pdf contents")
    upload_resp = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("resume.pdf", file_io, "application/pdf")}
    )
    resume_id = upload_resp.json()["id"]
    
    # Evaluate
    eval_resp = client.post(f"/api/v1/resumes/{resume_id}/evaluate")
    assert eval_resp.status_code == 200
    eval_data = eval_resp.json()
    assert eval_data["status"] == "success"
    assert "evaluations" in eval_data
    assert "completeness" in eval_data["evaluations"]
    assert "accuracy" in eval_data["evaluations"]
