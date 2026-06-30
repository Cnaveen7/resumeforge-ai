import re
from sqlalchemy.orm import Session
from backend.repositories.evaluation import evaluation_repository
from backend.repositories.agent_run import agent_run_repository
from backend.repositories.resume import resume_repository
from backend.models.evaluation import Evaluation
from backend.core.logger import get_logger, log_latency
from qdrant_client import QdrantClient
from backend.core.config import settings
import uuid

logger = get_logger(__name__)

class EvaluationService:
    def __init__(self):
        self.qdrant_client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.collection_name = "resume_chunks"

    async def evaluate_resume_extraction(self, db: Session, resume_id: str) -> dict:
        """
        Runs automated evaluations for completeness, accuracy, and vector indexing success.
        Persists evaluations linked to the latest completed AgentRun.
        """
        with log_latency(logger, "Automated Resume Intelligence Evaluation", {"resume_id": resume_id}):
            # 1. Fetch resume and check details
            resume = resume_repository.get(db, id=resume_id)
            if not resume or not resume.parsed_resume:
                raise ValueError("Resume not found or has not been parsed yet.")

            parsed = resume.parsed_resume

            # Find latest completed agent run for this resume
            runs = db.query(agent_run_repository.model).filter(
                agent_run_repository.model.agent_name == "ResumeAgent",
                agent_run_repository.model.status == "completed"
            ).order_by(agent_run_repository.model.created_at.desc()).all()
            
            # Link to run or create a fallback run ID
            agent_run_id = None
            matched_run = None
            for run in runs:
                # Compare the output data (parsed resume details)
                if run.output_data:
                    profile_data = run.output_data.get("profile", {})
                    # Support both nested and flat output structure formats
                    name_val = profile_data.get("name") if isinstance(profile_data, dict) else run.output_data.get("name")
                    if name_val == parsed.get("name"):
                        agent_run_id = run.id
                        matched_run = run
                        break
            
            if not agent_run_id:
                # If no matching run, use the latest run or create a mock run record
                if runs:
                    agent_run_id = runs[0].id
                    matched_run = runs[0]
                else:
                    # Fallback run record
                    agent_run_id = str(uuid.uuid4())

            results = {}

            # Metric 1: Completeness (0-100)
            # Evaluates percentage of core fields that are successfully extracted
            core_fields = [
                "name", "email", "skills", "experience", "projects", 
                "education", "candidate_type", "seniority", "years_of_experience", 
                "primary_stack", "career_summary"
            ]
            non_empty_count = 0
            details_completeness = {}
            
            for field in core_fields:
                val = parsed.get(field)
                if val:
                    if isinstance(val, list) and len(val) > 0:
                        non_empty_count += 1
                        details_completeness[field] = "extracted"
                    elif isinstance(val, (str, int)) and str(val).strip() != "":
                        non_empty_count += 1
                        details_completeness[field] = "extracted"
                    else:
                        details_completeness[field] = "empty"
                else:
                    details_completeness[field] = "missing"
                    
            completeness_score = float((non_empty_count / len(core_fields)) * 100)
            
            # Save completeness evaluation
            eval_comp = Evaluation(
                id=str(uuid.uuid4()),
                agent_run_id=agent_run_id,
                metric_name="completeness",
                metric_score=completeness_score,
                metric_details=details_completeness
            )
            db.add(eval_comp)
            results["completeness"] = {
                "score": completeness_score,
                "details": details_completeness
            }

            # Metric 2: Accuracy (0-100)
            # Checks factual validation rules (email regex, years_of_experience correctness check, stacks overlap)
            accuracy_score = 100.0
            details_accuracy = {}
            
            # Rule 1: Email Validation (deduct 25 points if invalid or missing)
            email = parsed.get("email", "")
            email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
            if not email or not re.match(email_pattern, email):
                accuracy_score -= 25.0
                details_accuracy["email_validation"] = "Failed (Invalid or missing email)"
            else:
                details_accuracy["email_validation"] = "Passed"
                
            # Rule 2: Experience level check (deduct 25 points if years of experience is negative)
            yoe = parsed.get("years_of_experience", 0)
            if yoe < 0:
                accuracy_score -= 25.0
                details_accuracy["experience_years_check"] = "Failed (Negative years of experience)"
            else:
                details_accuracy["experience_years_check"] = "Passed"

            # Rule 3: Primary stack matches skills list (deduct 25 points if primary stack has no overlap with overall skills)
            skills = parsed.get("skills", [])
            primary_stack = parsed.get("primary_stack", [])
            if primary_stack and skills:
                overlap = [s for s in (primary_stack or []) if s and any(skill and (str(s).lower() in str(skill).lower() or str(skill).lower() in str(s).lower()) for skill in (skills or []))]
                if not overlap:
                    accuracy_score -= 25.0
                    details_accuracy["stack_alignment"] = "Failed (Primary stack does not overlap with general skills list)"
                else:
                    details_accuracy["stack_alignment"] = "Passed"
            else:
                details_accuracy["stack_alignment"] = "Passed (No primary stack or skills to check)"

            # Ensure accuracy score doesn't fall below 0
            accuracy_score = max(0.0, accuracy_score)

            eval_acc = Evaluation(
                id=str(uuid.uuid4()),
                agent_run_id=agent_run_id,
                metric_name="accuracy",
                metric_score=accuracy_score,
                metric_details=details_accuracy
            )
            db.add(eval_acc)
            results["accuracy"] = {
                "score": accuracy_score,
                "details": details_accuracy
            }

            # Metric 3: Vector Indexing Success (Pass/Fail)
            # Checks if there are any points inside Qdrant matching this resume_id
            vector_indexed = False
            points_count = 0
            try:
                scroll_res = self.qdrant_client.scroll(
                    collection_name=self.collection_name,
                    scroll_filter={
                        "must": [
                            {"key": "resume_id", "match": {"value": resume_id}}
                        ]
                    },
                    limit=1,
                    with_payload=False,
                    with_vectors=False
                )
                if scroll_res and scroll_res[0]:
                    vector_indexed = True
                    points_count = len(scroll_res[0])
            except Exception as e:
                logger.error(f"Qdrant lookup failed during evaluation: {str(e)}")
            
            metric_score_vector = 100.0 if vector_indexed else 0.0
            eval_vec = Evaluation(
                id=str(uuid.uuid4()),
                agent_run_id=agent_run_id,
                metric_name="embedding_success",
                metric_score=metric_score_vector,
                metric_details={"vector_indexed": vector_indexed, "points_found": points_count}
            )
            db.add(eval_vec)

            # Metric 4: Latency (score = execution time in ms)
            latency_score = float(matched_run.execution_time_ms) if matched_run and matched_run.execution_time_ms else 0.0
            eval_lat = Evaluation(
                id=str(uuid.uuid4()),
                agent_run_id=agent_run_id,
                metric_name="latency",
                metric_score=latency_score,
                metric_details={"execution_time_ms": latency_score}
            )
            db.add(eval_lat)
            db.commit()

            results["embedding_success"] = {
                "score": metric_score_vector,
                "vector_indexed": vector_indexed
            }
            results["latency"] = {
                "score": latency_score,
                "details": {"execution_time_ms": latency_score}
            }

            return results

    async def evaluate_job_match(
        self,
        db: Session,
        agent_run_id: str,
        job_details: dict,
        match_analysis: dict,
        latency_ms: int
    ) -> dict:
        """
        Runs automated evaluations for job parsing accuracy, skill gap accuracy,
        match score confidence, recommendation quality, and latency.
        Persists evaluations linked to the Job Match AgentRun.
        """
        results = {}

        # 1. Job Parsing Accuracy (0-100)
        # title, company, location, required_skills are evaluated
        parsing_score = 0.0
        details_parsing = {}
        
        title = job_details.get("title")
        if title and str(title).lower() != "unknown":
            parsing_score += 25.0
            details_parsing["title_check"] = "Passed"
        else:
            details_parsing["title_check"] = "Failed (Missing or Unknown)"
            
        company = job_details.get("company")
        if company and str(company).lower() != "unknown":
            parsing_score += 25.0
            details_parsing["company_check"] = "Passed"
        else:
            details_parsing["company_check"] = "Failed (Missing or Unknown)"
            
        location = job_details.get("location")
        if location and str(location).lower() != "unknown":
            parsing_score += 25.0
            details_parsing["location_check"] = "Passed"
        else:
            details_parsing["location_check"] = "Failed (Missing or Unknown)"
            
        req_skills = job_details.get("required_skills", [])
        if req_skills and len(req_skills) > 0:
            parsing_score += 25.0
            details_parsing["required_skills_check"] = f"Passed ({len(req_skills)} extracted)"
        else:
            details_parsing["required_skills_check"] = "Failed (Empty required skills)"

        eval_parsing = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="job_parsing_accuracy",
            metric_score=parsing_score,
            metric_details=details_parsing,
            version="1.0.0"
        )
        db.add(eval_parsing)
        results["job_parsing_accuracy"] = {"score": parsing_score, "details": details_parsing}

        # 2. Skill Gap Accuracy (0-100)
        # Check matched_skills and missing_skills
        gap_score = 0.0
        details_gap = {}
        matched_skills = match_analysis.get("matched_skills", [])
        missing_skills = match_analysis.get("missing_skills", [])
        
        if matched_skills and len(matched_skills) > 0:
            gap_score += 50.0
            details_gap["matched_skills_check"] = f"Passed ({len(matched_skills)} matched)"
        else:
            details_gap["matched_skills_check"] = "Empty matched skills list"
            
        if missing_skills and len(missing_skills) > 0:
            gap_score += 50.0
            details_gap["missing_skills_check"] = f"Passed ({len(missing_skills)} missing)"
        else:
            details_gap["missing_skills_check"] = "Empty missing skills list"

        eval_gap = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="skill_gap_accuracy",
            metric_score=gap_score,
            metric_details=details_gap,
            version="1.0.0"
        )
        db.add(eval_gap)
        results["skill_gap_accuracy"] = {"score": gap_score, "details": details_gap}

        # 3. Match Score Confidence (0-100)
        # Evaluate consistency of match score
        confidence_score = 100.0
        details_conf = {}
        match_score = match_analysis.get("match_score", 0)
        
        if match_score < 0 or match_score > 100:
            confidence_score = 0.0
            details_conf["range_check"] = "Failed (Out of 0-100 bounds)"
        else:
            details_conf["range_check"] = "Passed"
            
            if match_score > 80 and not matched_skills:
                confidence_score -= 50.0
                details_conf["high_score_check"] = "Failed (High match score but no matched skills listed)"
            else:
                details_conf["high_score_check"] = "Passed"
                
            if match_score < 40 and not missing_skills:
                confidence_score -= 50.0
                details_conf["low_score_check"] = "Failed (Low match score but no missing skills listed)"
            else:
                details_conf["low_score_check"] = "Passed"
                
            if not matched_skills and not missing_skills:
                confidence_score -= 30.0
                details_conf["skills_empty_check"] = "Failed (Both matched and missing skills lists are empty)"
            else:
                details_conf["skills_empty_check"] = "Passed"

        confidence_score = max(0.0, confidence_score)
        eval_conf = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="match_score_confidence",
            metric_score=confidence_score,
            metric_details=details_conf,
            version="1.0.0"
        )
        db.add(eval_conf)
        results["match_score_confidence"] = {"score": confidence_score, "details": details_conf}

        # 4. Recommendation Quality (0-100)
        rec_score = 0.0
        details_rec = {}
        recommendations = match_analysis.get("recommendations", [])
        
        if recommendations and len(recommendations) >= 2:
            rec_score += 50.0
            details_rec["count_check"] = f"Passed ({len(recommendations)} recommendations)"
        else:
            details_rec["count_check"] = f"Failed (Need at least 2, found {len(recommendations)})"
            
        if recommendations:
            avg_len = sum(len(r) for r in recommendations) / len(recommendations)
            if avg_len > 15.0:
                rec_score += 50.0
                details_rec["length_check"] = f"Passed (Average length {avg_len:.1f} characters)"
            else:
                details_rec["length_check"] = f"Failed (Average length {avg_len:.1f} is too short)"
        else:
            details_rec["length_check"] = "Failed (No recommendations to evaluate)"

        eval_rec = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="recommendation_quality",
            metric_score=rec_score,
            metric_details=details_rec,
            version="1.0.0"
        )
        db.add(eval_rec)
        results["recommendation_quality"] = {"score": rec_score, "details": details_rec}

        # 5. Processing Latency
        latency_val = float(latency_ms)
        eval_lat = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="latency",
            metric_score=latency_val,
            metric_details={"execution_time_ms": latency_val},
            version="1.0.0"
        )
        db.add(eval_lat)
        db.commit()

        results["latency"] = {
            "score": latency_val,
            "details": {"execution_time_ms": latency_val}
        }

        return results

evaluation_service = EvaluationService()
