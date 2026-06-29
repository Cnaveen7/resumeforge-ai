from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.core.database import get_db
from backend.api.deps import get_current_user_id
from backend.schemas.resume import ResumeOut, ResumeMetadataUpdate
from backend.services.resume_service import resume_service
from backend.services.evaluation_service import evaluation_service
from backend.repositories.resume import resume_repository
from backend.core.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/resumes", tags=["resumes"])

@router.post("/upload", response_model=ResumeOut, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Upload a resume file (PDF or DOCX), parse its content, extract candidate profile details,
    generate chunks & embeddings, and store details in Postgres and Qdrant.
    """
    logger.info(f"API received resume upload request: {file.filename}")
    
    # Read file content
    contents = await file.read()
    
    try:
        resume = await resume_service.upload_and_process_resume(
            db=db,
            user_id=user_id,
            file_bytes=contents,
            file_name=file.filename,
            file_type=file.content_type or ""
        )
        return resume
    except ValueError as e:
        logger.error(f"Validation/Parsing error in upload API: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Unexpected error in upload API: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error while processing resume.")

@router.get("", response_model=List[ResumeOut])
async def list_resumes(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    List all uploaded resumes for the current local user.
    """
    return resume_repository.get_by_user(db, user_id=user_id)

@router.get("/active", response_model=ResumeOut)
async def get_active_resume(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Get the currently active resume.
    """
    resume = resume_repository.get_active(db, user_id=user_id)
    if not resume:
        raise HTTPException(status_code=404, detail="No active resume found. Please upload a resume first.")
    return resume

@router.get("/{id}", response_model=ResumeOut)
async def get_resume(
    id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Get details of a specific resume.
    """
    resume = resume_repository.get(db, id=id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Resume not found.")
    return resume

@router.post("/{id}/active", response_model=ResumeOut)
async def set_active_resume(
    id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Set a specific resume as active.
    """
    resume = resume_repository.set_active(db, user_id=user_id, resume_id=id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    return resume

@router.post("/{id}/evaluate")
async def evaluate_resume(
    id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Trigger automated metrics evaluation for a specific parsed resume.
    """
    # Fetch resume first to ensure authorization
    resume = resume_repository.get(db, id=id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Resume not found.")
        
    try:
        evaluation_results = await evaluation_service.evaluate_resume_extraction(db, resume_id=id)
        return {
            "status": "success",
            "resume_id": id,
            "evaluations": evaluation_results
        }
    except Exception as e:
        logger.exception(f"Failed to execute resume evaluation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to run evaluation: {str(e)}")
