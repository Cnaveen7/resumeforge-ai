from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from backend.core.database import get_db
from backend.api.deps import get_current_user_id
from backend.schemas.job import JobCreate, JobOut
from backend.schemas.match_analysis import MatchAnalysisOut
from backend.services.job_service import job_service
from backend.repositories.job import job_repository
from backend.repositories.match_analysis import match_analysis_repository
from backend.core.logger import get_logger
from backend.models.job import Job
from backend.models.match_analysis import MatchAnalysis

logger = get_logger(__name__)
router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.post("/analyze", status_code=status.HTTP_201_CREATED)
async def analyze_job(
    payload: JobCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Analyzes job description/URL and matches it against the active resume of the current user.
    """
    logger.info(f"Received job analysis request. URL: {payload.job_url}")
    try:
        job, match = await job_service.analyze_and_match_job(
            db=db,
            user_id=user_id,
            job_description=payload.job_description,
            job_url=payload.job_url
        )
        return {
            "job": JobOut.model_validate(job),
            "match_analysis": MatchAnalysisOut.model_validate(match)
        }
    except ValueError as e:
        logger.error(f"Validation or Processing error in job analysis API: {str(e)}")
        reason = str(e)
        if "Job analysis failed:" in reason:
            reason = reason.replace("Job analysis failed:", "").strip()
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=400,
            content={
                "error": "Job analysis failed",
                "reason": reason
            }
        )
    except Exception as e:
        logger.exception(f"Unexpected error in job analysis API: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("", response_model=List[JobOut])
async def list_jobs(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Lists all job descriptions parsed in the system.
    """
    return job_repository.get_latest_jobs(db, limit=50)

@router.get("/recent")
async def list_recent_analyses(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Returns recent job match analyses with metadata for the sidebar/history panel.
    """
    try:
        # Query MatchAnalysis joining Job table
        results = db.query(MatchAnalysis, Job).join(Job, MatchAnalysis.job_id == Job.id).order_by(MatchAnalysis.created_at.desc()).limit(15).all()
        
        history = []
        for match, job in results:
            history.append({
                "match_analysis_id": match.id,
                "job_id": job.id,
                "title": job.title or "Unknown Role",
                "company": job.company or "Unknown Company",
                "match_score": match.match_score,
                "created_at": match.created_at
            })
        return history
    except Exception as e:
        logger.exception(f"Failed to fetch recent analyses: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/matches/{id}", response_model=MatchAnalysisOut)
async def get_match_analysis(
    id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Retrieves a specific MatchAnalysis result.
    """
    match = match_analysis_repository.get(db, id=id)
    if not match:
        raise HTTPException(status_code=404, detail="Match analysis not found.")
    return match

@router.get("/{id}")
async def get_job_and_match(
    id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """
    Retrieves the job details along with its match analysis if it exists.
    """
    job = job_repository.get(db, id=id)
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found.")
    
    match = db.query(MatchAnalysis).filter(MatchAnalysis.job_id == id).first()
    
    return {
        "job": JobOut.model_validate(job),
        "match_analysis": MatchAnalysisOut.model_validate(match) if match else None
    }
