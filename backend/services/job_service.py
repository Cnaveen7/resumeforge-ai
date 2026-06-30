import uuid
import time
import httpx
from typing import Optional
from sqlalchemy.orm import Session
from backend.core.config import settings
from backend.core.logger import get_logger, log_latency
from backend.models.job import Job
from backend.models.match_analysis import MatchAnalysis
from backend.models.agent_run import AgentRun
from backend.repositories.resume import resume_repository
from backend.repositories.job import job_repository
from backend.repositories.match_analysis import match_analysis_repository
from backend.agents.job_analysis_agent import JobAnalysisAgent
from backend.services.evaluation_service import evaluation_service

logger = get_logger(__name__)

class JobService:
    def __init__(self):
        self.agent = JobAnalysisAgent()

    async def _fetch_url_content(self, url: str) -> str:
        """
        Attempts to fetch raw HTML content from the provided URL.
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                response = await client.get(url, headers=headers)
                if response.status_code != 200:
                    raise ValueError(f"HTTP error {response.status_code} when fetching URL")
                return response.text
        except Exception as e:
            logger.error(f"Error fetching job URL {url}: {str(e)}")
            raise ValueError("Could not fetch content from URL. Please copy and paste the job description text directly.")

    async def analyze_and_match_job(
        self,
        db: Session,
        user_id: str,
        job_description: Optional[str] = None,
        job_url: Optional[str] = None
    ) -> tuple[Job, MatchAnalysis]:
        """
        Retrieves the active resume, fetches job content from URL if needed,
        analyzes the job description, compares it with the resume profile,
        persists the Job and MatchAnalysis, and runs evaluations.
        """
        # 1. Fetch active resume
        resume = resume_repository.get_active(db, user_id=user_id)
        if not resume or not resume.parsed_resume:
            raise ValueError("No active resume found. Please upload and activate a resume first.")

        # 2. Extract job description if URL is provided and text is empty
        final_desc = job_description or ""
        extracted_from_url = False
        
        if job_url and not final_desc.strip():
            logger.info(f"Fetching job content from URL: {job_url}")
            html = await self._fetch_url_content(job_url)
            final_desc = await self.agent.extract_description_from_html(html)
            if not final_desc.strip():
                raise ValueError("Could not parse readable text from the job webpage. Please paste the job description text manually.")
            extracted_from_url = True

        if not final_desc.strip():
            raise ValueError("Either Job Description or Job URL must be provided.")

        # 3. Create AgentRun entry to track execution metadata & prompt version
        agent_run_id = str(uuid.uuid4())
        run_record = AgentRun(
            id=agent_run_id,
            user_id=user_id,
            agent_name="JobAnalysisAgent",
            status="started",
            input_data={
                "job_url": job_url,
                "has_job_description": bool(job_description),
                "extracted_from_url": extracted_from_url,
                "prompt_version": self.agent.prompt_version,
                "models": {
                    "primary": self.agent.primary_model,
                    "secondary": self.agent.secondary_model,
                    "fallback": self.agent.fallback_model
                }
            }
        )
        db.add(run_record)
        db.commit()

        start_time = time.time()
        try:
            # 4. Invoke agent analysis
            result, usage_metadata, raw_text, model_used = await self.agent.analyze_job(final_desc, resume.parsed_resume)
            execution_time_ms = int((time.time() - start_time) * 1000)

            # 5. Persist Job details
            job_id = str(uuid.uuid4())
            job_obj = Job(
                id=job_id,
                title=result.job_details.title,
                company=result.job_details.company,
                location=result.job_details.location,
                job_url=job_url,
                job_description=final_desc,
                parsed_job_json=result.job_details.model_dump()
            )
            job_repository.create(db, job_obj)

            # 6. Persist MatchAnalysis details
            match_id = str(uuid.uuid4())
            match_obj = MatchAnalysis(
                id=match_id,
                resume_id=resume.id,
                job_id=job_id,
                match_score=result.match_analysis.match_score,
                matched_skills=result.match_analysis.matched_skills,
                missing_skills=result.match_analysis.missing_skills,
                strengths=result.match_analysis.strengths,
                weaknesses=result.match_analysis.weaknesses,
                recommendations=result.match_analysis.recommendations
            )
            match_analysis_repository.create(db, match_obj)

            # 7. Update AgentRun details on success
            run_record.status = "completed"
            run_record.output_data = {
                "job_id": job_id,
                "match_analysis_id": match_id,
                "job_details": result.job_details.model_dump(),
                "match_analysis": result.match_analysis.model_dump(),
                "usage_metadata": usage_metadata,
                "raw_llm_response": raw_text,
                "validation_errors": None,
                "model_used": model_used
            }
            run_record.execution_time_ms = execution_time_ms
            db.commit()

            # 8. Run evaluations
            logger.info(f"Running evaluations for Job Match run: {agent_run_id}")
            await evaluation_service.evaluate_job_match(
                db=db,
                agent_run_id=agent_run_id,
                job_details=result.job_details.model_dump(),
                match_analysis=result.match_analysis.model_dump(),
                latency_ms=execution_time_ms
            )

            return job_obj, match_obj

        except Exception as e:
            execution_time_ms = int((time.time() - start_time) * 1000)
            run_record.status = "failed"
            run_record.error_message = str(e)
            run_record.execution_time_ms = execution_time_ms
            
            # Save raw response & validation errors in output_data on failure
            raw_text = getattr(self.agent, "_last_raw_response", None)
            validation_err = str(e) if isinstance(e, ValueError) else None
            run_record.output_data = {
                "raw_llm_response": raw_text,
                "validation_errors": validation_err
            }
            db.commit()
            logger.error(f"Job Service matching failed: {str(e)}")
            raise ValueError(f"Job analysis failed: {str(e)}")

job_service = JobService()
