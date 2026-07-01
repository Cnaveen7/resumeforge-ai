import uuid
import time
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any

from backend.core.logger import get_logger, log_latency
from backend.models.resume_version import ResumeVersion
from backend.models.agent_run import AgentRun
from backend.repositories.resume import resume_repository
from backend.repositories.job import job_repository
from backend.repositories.match_analysis import match_analysis_repository
from backend.repositories.resume_version import resume_version_repository
from backend.agents.resume_tailoring_agent import ResumeTailoringAgent
from backend.services.evaluation_service import evaluation_service

logger = get_logger(__name__)

class ResumeTailoringService:
    def __init__(self):
        self.agent = ResumeTailoringAgent()

    async def tailor_resume(
        self,
        db: Session,
        user_id: str,
        resume_id: str,
        job_id: str
    ) -> ResumeVersion:
        """
        Loads inputs, runs tailoring agent, performs factual validation,
        runs before/after evaluations, computes diff metadata, and persists the version.
        """
        # 1. Fetch active resume and job details
        resume = resume_repository.get(db, id=resume_id)
        if not resume or not resume.parsed_resume:
            raise ValueError("Resume not found or has not been parsed.")
        
        job = job_repository.get(db, id=job_id)
        if not job or not job.parsed_job_json:
            raise ValueError("Job not found or has not been parsed.")

        # Match analysis
        match = db.query(match_analysis_repository.model).filter(
            match_analysis_repository.model.resume_id == resume_id,
            match_analysis_repository.model.job_id == job_id
        ).first()
        if not match:
            # Create a mock match analysis for fallback
            match_data = {
                "matched_skills": [],
                "missing_skills": job.parsed_job_json.get("required_skills", []),
                "strengths": [],
                "weaknesses": [],
                "recommendations": []
            }
        else:
            match_data = {
                "matched_skills": match.matched_skills,
                "missing_skills": match.missing_skills,
                "strengths": match.strengths,
                "weaknesses": match.weaknesses,
                "recommendations": match.recommendations
            }

        original_profile = resume.parsed_resume
        job_details = job.parsed_job_json
        job_description = job.job_description

        # 2. Record AgentRun
        agent_run_id = str(uuid.uuid4())
        run_record = AgentRun(
            id=agent_run_id,
            user_id=user_id,
            agent_name="ResumeTailoringAgent",
            status="started",
            input_data={
                "resume_id": resume_id,
                "job_id": job_id,
                "prompt_version": self.agent.prompt_version
            }
        )
        db.add(run_record)
        db.commit()

        start_time = time.time()
        try:
            # 3. Call Agent
            tailored_schema, token_usage, raw_llm_response, model_used, retry_count, validation_errors = await self.agent.tailor_resume(
                resume_profile=original_profile,
                job_description=job_description,
                match_analysis=match_data
            )
            execution_time_ms = int((time.time() - start_time) * 1000)

            tailored_dict = tailored_schema.model_dump()

            # 4. Factual Consistency Validation
            factual_errors = evaluation_service.validate_factual_consistency(original_profile, tailored_dict)
            if factual_errors:
                error_msg = f"Factual consistency validation failed: {'; '.join(factual_errors)}"
                logger.error(error_msg)
                
                # Mark AgentRun as failed with validation errors
                run_record.status = "failed"
                run_record.error_message = error_msg
                run_record.execution_time_ms = execution_time_ms
                run_record.output_data = {
                    "model_used": model_used,
                    "prompt_version": self.agent.prompt_version,
                    "raw_llm_response": raw_llm_response,
                    "validation_errors": error_msg,
                    "retry_count": retry_count,
                    "token_usage": token_usage,
                    "ats_score": None,
                    "keyword_coverage": None
                }
                db.commit()
                raise ValueError(error_msg)

            # 5. Run before and after evaluations
            # Before tailoring:
            before_results = await evaluation_service.evaluate_tailoring(
                db=db,
                agent_run_id=agent_run_id,
                original_profile=original_profile,
                tailored_profile=original_profile,
                job_details=job_details,
                job_description=job_description
            )
            before_ats = before_results["ats_score"]["score"]

            # After tailoring:
            after_results = await evaluation_service.evaluate_tailoring(
                db=db,
                agent_run_id=agent_run_id,
                original_profile=original_profile,
                tailored_profile=tailored_dict,
                job_details=job_details,
                job_description=job_description
            )
            after_ats = after_results["ats_score"]["score"]
            ats_improvement = after_ats - before_ats

            keyword_coverage_val = after_results["keyword_coverage"]["score"]

            # 6. Compute Diff Metadata
            diff_metadata = self.compute_diff_metadata(original_profile, tailored_dict)

            # Add evaluation details and diff metadata to the tailored resume dictionary
            tailored_dict["before_ats_score"] = before_ats
            tailored_dict["after_ats_score"] = after_ats
            tailored_dict["ats_improvement_score"] = ats_improvement
            tailored_dict["diff_metadata"] = diff_metadata

            # 7. Get next version number
            latest_ver_record = resume_version_repository.get_latest_version(db, resume_id, job_id)
            next_version = (latest_ver_record.version_number + 1) if latest_ver_record else 1

            # 8. Create ResumeVersion record
            version_id = str(uuid.uuid4())
            version_record = ResumeVersion(
                id=version_id,
                resume_id=resume_id,
                job_id=job_id,
                version_number=next_version,
                tailored_resume=tailored_dict,
                ats_score=int(after_ats),
                keyword_coverage=float(keyword_coverage_val)
            )
            resume_version_repository.create(db, version_record)

            # 9. Update AgentRun status
            run_record.status = "completed"
            run_record.execution_time_ms = execution_time_ms
            run_record.output_data = {
                "model_used": model_used,
                "prompt_version": self.agent.prompt_version,
                "raw_llm_response": raw_llm_response,
                "validation_errors": None,
                "retry_count": retry_count,
                "token_usage": token_usage,
                "ats_score": int(after_ats),
                "keyword_coverage": float(keyword_coverage_val),
                "before_ats_score": before_ats,
                "after_ats_score": after_ats,
                "ats_improvement_score": ats_improvement
            }
            db.commit()

            return version_record

        except Exception as e:
            if run_record.status == "started":
                execution_time_ms = int((time.time() - start_time) * 1000)
                run_record.status = "failed"
                run_record.error_message = str(e)
                run_record.execution_time_ms = execution_time_ms
                raw_text = getattr(self.agent, "_last_raw_response", None)
                if raw_text is not None and not isinstance(raw_text, str):
                    raw_text = str(raw_text)
                model_used = getattr(self.agent, "primary_model", None)
                if model_used is not None and not isinstance(model_used, str):
                    model_used = str(model_used)
                run_record.output_data = {
                    "model_used": model_used,
                    "prompt_version": self.agent.prompt_version,
                    "raw_llm_response": raw_text,
                    "validation_errors": str(e),
                    "retry_count": 0,
                    "token_usage": None,
                    "ats_score": None,
                    "keyword_coverage": None
                }
                db.commit()
            logger.exception(f"Error tailoring resume: {str(e)}")
            raise

    def compute_diff_metadata(self, original: dict, tailored: dict) -> dict:
        """
        Computes diff metadata: added keywords, removed keywords, reordered sections, optimized sections.
        """
        orig_skills = {s.strip().lower() for s in original.get("skills", [])}
        tailored_skills = {s.strip().lower() for s in tailored.get("skills", [])}

        added_keywords = sorted(list(tailored_skills - orig_skills))
        removed_keywords = sorted(list(orig_skills - tailored_skills))

        # Check section reorderings (e.g. project titles reordering)
        orig_proj_titles = [p.get("title", "").strip().lower() for p in original.get("projects", []) if p.get("title")]
        tailored_proj_titles = [p.get("title", "").strip().lower() for p in tailored.get("projects", []) if p.get("title")]
        
        reordered_sections = []
        if orig_proj_titles != tailored_proj_titles and set(orig_proj_titles) == set(tailored_proj_titles):
            reordered_sections.append("projects")

        orig_comp_titles = [e.get("company", "").strip().lower() for e in original.get("experience", []) if e.get("company")]
        tailored_comp_titles = [e.get("company", "").strip().lower() for e in tailored.get("experience", []) if e.get("company")]
        if orig_comp_titles != tailored_comp_titles and set(orig_comp_titles) == set(tailored_comp_titles):
            reordered_sections.append("experience")

        # Check optimized sections (any content changed)
        optimized_sections = []
        if original.get("career_summary") != tailored.get("career_summary"):
            optimized_sections.append("summary")
        if original.get("skills") != tailored.get("skills"):
            optimized_sections.append("skills")

        # If description of matching experiences changed, mark as optimized
        exp_changed = False
        for t_exp in tailored.get("experience", []):
            t_comp = t_exp.get("company", "").strip().lower()
            for o_exp in original.get("experience", []):
                if o_exp.get("company", "").strip().lower() == t_comp:
                    if o_exp.get("description") != t_exp.get("description"):
                        exp_changed = True
                        break
        if exp_changed:
            optimized_sections.append("experience")

        proj_changed = False
        for t_proj in tailored.get("projects", []):
            t_title = t_proj.get("title", "").strip().lower()
            for o_proj in original.get("projects", []):
                if o_proj.get("title", "").strip().lower() == t_title:
                    if o_proj.get("description") != t_proj.get("description"):
                        proj_changed = True
                        break
        if proj_changed:
            optimized_sections.append("projects")

        return {
            "added_keywords": added_keywords,
            "removed_keywords": removed_keywords,
            "reordered_sections": reordered_sections,
            "optimized_sections": optimized_sections
        }

    async def rollback_to_version(
        self,
        db: Session,
        resume_id: str,
        job_id: str,
        version_number: int
    ) -> ResumeVersion:
        """
        Creates a new resume version copying content from the specified past version.
        """
        target_version = resume_version_repository.get_version(db, resume_id, job_id, version_number)
        if not target_version:
            raise ValueError(f"Version {version_number} not found for this resume and job.")

        latest_ver_record = resume_version_repository.get_latest_version(db, resume_id, job_id)
        next_version = (latest_ver_record.version_number + 1) if latest_ver_record else 1

        new_version = ResumeVersion(
            id=str(uuid.uuid4()),
            resume_id=resume_id,
            job_id=job_id,
            version_number=next_version,
            tailored_resume=target_version.tailored_resume,
            ats_score=target_version.ats_score,
            keyword_coverage=target_version.keyword_coverage
        )
        return resume_version_repository.create(db, new_version)

resume_tailoring_service = ResumeTailoringService()
