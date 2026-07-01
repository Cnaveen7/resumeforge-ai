from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from pydantic import BaseModel

from backend.core.database import get_db
from backend.api.deps import get_current_user_id
from backend.schemas.resume_version import ResumeVersionOut
from backend.services.resume_tailoring_service import resume_tailoring_service
from backend.repositories.resume_version import resume_version_repository
from backend.core.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/tailor", tags=["tailor"])

class TailorRequest(BaseModel):
    resume_id: str
    job_id: str

class RollbackRequest(BaseModel):
    resume_id: str
    job_id: str
    version_number: int

@router.post("", response_model=ResumeVersionOut, status_code=status.HTTP_201_CREATED)
async def tailor_resume(
    payload: TailorRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Orchestrates the resume tailoring engine.
    """
    logger.info(f"Received resume tailoring request. Resume ID: {payload.resume_id}, Job ID: {payload.job_id}")
    try:
        version = await resume_tailoring_service.tailor_resume(
            db=db,
            user_id=user_id,
            resume_id=payload.resume_id,
            job_id=payload.job_id
        )
        return version
    except ValueError as e:
        logger.error(f"Factual consistency or validation error in tailoring: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.exception(f"Unexpected error in tailoring API: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal tailoring engine error: {str(e)}"
        )

@router.get("/versions/{resume_id}/{job_id}", response_model=List[ResumeVersionOut])
async def get_versions(
    resume_id: str,
    job_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Retrieves all tailored versions for a specific resume and job description.
    """
    try:
        versions = resume_version_repository.get_by_resume_and_job(db, resume_id, job_id)
        return versions
    except Exception as e:
        logger.exception(f"Failed to fetch resume versions: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/versions/{id}", response_model=ResumeVersionOut)
async def get_version_detail(
    id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Retrieves the details of a specific tailored resume version.
    """
    version = resume_version_repository.get(db, id=id)
    if not version:
        raise HTTPException(status_code=404, detail="Resume version not found.")
    return version

@router.post("/rollback", response_model=ResumeVersionOut)
async def rollback_version(
    payload: RollbackRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Rolls back to a specific tailored version number (creates a new version copy).
    """
    try:
        new_version = await resume_tailoring_service.rollback_to_version(
            db=db,
            resume_id=payload.resume_id,
            job_id=payload.job_id,
            version_number=payload.version_number
        )
        return new_version
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Failed to rollback version: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
