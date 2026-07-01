import os
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from pydantic import BaseModel

from backend.core.database import get_db
from backend.api.deps import get_current_user_id
from backend.schemas.resume_version import ResumeVersionOut
from backend.services.resume_tailoring_service import resume_tailoring_service
from backend.services.resume_export_service import resume_export_service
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

@router.post("/versions/{id}/export", response_model=ResumeVersionOut)
async def export_resume_version(
    id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Generates LaTeX and compiles PDF for a tailored resume version.
    """
    try:
        version = await resume_export_service.generate_export(db, user_id, id)
        return version
    except ValueError as e:
        logger.error(f"Validation or compilation error in export: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Unexpected error in export API: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal export engine error")

@router.get("/versions/{id}/download/pdf")
async def download_pdf(
    id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Downloads the compiled PDF for a tailored resume version.
    """
    version = resume_version_repository.get(db, id=id)
    if not version or not version.compiled_pdf_path:
        raise HTTPException(status_code=404, detail="PDF not found or not compiled yet.")
    
    if not os.path.exists(version.compiled_pdf_path):
         raise HTTPException(status_code=404, detail="Compiled PDF file does not exist on disk.")

    return FileResponse(
        path=version.compiled_pdf_path,
        media_type="application/pdf",
        filename=f"tailored_resume_v{version.version_number}.pdf"
    )

@router.get("/versions/{id}/download/latex")
async def download_latex(
    id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Downloads the generated LaTeX source for a tailored resume version.
    """
    import tempfile
    version = resume_version_repository.get(db, id=id)
    if not version or not version.latex_source:
        raise HTTPException(status_code=404, detail="LaTeX source not found or not generated yet.")

    # Write to a temporary file to serve via FileResponse
    with tempfile.NamedTemporaryFile(suffix=".tex", delete=False, mode="w", encoding="utf-8") as tmp:
        tmp.write(version.latex_source)
        tmp_path = tmp.name

    return FileResponse(
        path=tmp_path,
        media_type="application/x-latex",
        filename=f"tailored_resume_v{version.version_number}.tex"
    )
