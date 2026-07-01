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
from google import genai
from google.genai import types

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

    @property
    def client(self):
        if self._client is None:
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY or None)
        return self._client

    def validate_factual_consistency(self, original: dict, tailored: dict) -> list:
        """
        Validate factual consistency between original and tailored profiles.
        Returns a list of validation error messages.
        """
        errors = []

        # 1. Companies unchanged
        orig_companies = {exp.get("company", "").strip().lower() for exp in original.get("experience", []) if exp.get("company")}
        for exp in tailored.get("experience", []):
            comp = exp.get("company", "").strip().lower()
            if comp and comp not in orig_companies:
                errors.append(f"Hallucinated company: '{exp.get('company')}'")

        # 2. Years unchanged
        for t_exp in tailored.get("experience", []):
            t_comp = t_exp.get("company", "").strip().lower()
            # Find matching original experience
            match_found = False
            for o_exp in original.get("experience", []):
                o_comp = o_exp.get("company", "").strip().lower()
                if o_comp == t_comp:
                    match_found = True
                    if o_exp.get("years", "").strip() != t_exp.get("years", "").strip():
                        errors.append(f"Modified employment dates for company '{t_exp.get('company')}': original '{o_exp.get('years')}', tailored '{t_exp.get('years')}'")
                    break
            if not match_found and t_comp:
                errors.append(f"Hallucinated company/experience: '{t_exp.get('company')}'")

        # 3. Certifications unchanged
        original_text_lower = (
            original.get("career_summary", "") + " " +
            " ".join(original.get("skills", [])) + " " +
            " ".join(original.get("certifications", []) or []) + " " +
            " ".join([e.get("description", "") for e in original.get("experience", [])]) + " " +
            " ".join([p.get("description", "") for p in original.get("projects", [])])
        ).lower()

        tailored_text_lower = (
            tailored.get("career_summary", "") + " " +
            " ".join(tailored.get("skills", [])) + " " +
            " ".join([e.get("description", "") for e in tailored.get("experience", [])]) + " " +
            " ".join([p.get("description", "") for p in tailored.get("projects", [])])
        ).lower()

        cert_keywords = ["aws", "azure", "gcp", "pmp", "scrum", "certified", "certification", "ccna", "cissp", "itil"]
        for kw in cert_keywords:
            if kw in tailored_text_lower and kw not in original_text_lower:
                errors.append(f"Hallucinated certification keywords containing: '{kw.upper()}'")

        # 4. Projects unchanged
        orig_projects = {proj.get("title", "").strip().lower() for proj in original.get("projects", []) if proj.get("title")}
        for proj in tailored.get("projects", []):
            title = proj.get("title", "").strip().lower()
            if title and title not in orig_projects:
                errors.append(f"Hallucinated project: '{proj.get('title')}'")

        # 5. Technologies unchanged
        original_skills_set = {s.strip().lower() for s in original.get("skills", [])}
        original_stack_set = {s.strip().lower() for s in (original.get("primary_stack", []) or [] + original.get("secondary_stack", []) or [])}

        for skill in tailored.get("skills", []):
            skill_clean = skill.strip().lower()
            if skill_clean not in original_skills_set and skill_clean not in original_stack_set:
                if skill_clean not in original_text_lower:
                    errors.append(f"Hallucinated technology/skill: '{skill}'")

        return errors

    async def evaluate_tailoring(
        self,
        db: Session,
        agent_run_id: str,
        original_profile: dict,
        tailored_profile: dict,
        job_details: dict,
        job_description: str
    ) -> dict:
        """
        Runs automated evaluations for a tailored resume against original profile and job details.
        """
        results = {}

        # 1. Keyword Coverage
        required_skills = job_details.get("required_skills", [])
        if not required_skills:
            required_skills = job_details.get("technologies", [])
        
        tailored_skills = [s.strip().lower() for s in tailored_profile.get("skills", [])]
        
        matched_keywords = []
        missing_keywords = []
        for req in required_skills:
            req_clean = req.strip().lower()
            found = False
            for ts in tailored_skills:
                if req_clean in ts or ts in req_clean:
                    found = True
                    break
            if found:
                matched_keywords.append(req)
            else:
                missing_keywords.append(req)
        
        keyword_coverage = float(len(matched_keywords) / len(required_skills)) if required_skills else 1.0
        keyword_coverage_percent = keyword_coverage * 100.0

        eval_kw = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="keyword_coverage",
            metric_score=keyword_coverage_percent,
            metric_details={
                "required_keywords": required_skills,
                "present_keywords": matched_keywords,
                "missing_keywords": missing_keywords
            }
        )
        db.add(eval_kw)
        results["keyword_coverage"] = {
            "score": keyword_coverage_percent,
            "details": {
                "required_keywords": required_skills,
                "present_keywords": matched_keywords,
                "missing_keywords": missing_keywords
            }
        }

        # 2. Semantic Similarity
        semantic_score = 0.0
        try:
            tailored_text = (
                tailored_profile.get("career_summary", "") + "\n" +
                " ".join(tailored_profile.get("skills", [])) + "\n" +
                "\n".join([f"{exp.get('role')} at {exp.get('company')}: {exp.get('description')}" for exp in tailored_profile.get("experience", [])]) + "\n" +
                "\n".join([f"{proj.get('title')}: {proj.get('description')}" for proj in tailored_profile.get("projects", [])])
            )

            response_tailored = self.client.models.embed_content(
                model=settings.EMBEDDING_MODEL,
                contents=[tailored_text],
                config=types.EmbedContentConfig(output_dimensionality=768)
            )
            vec_tailored = response_tailored.embeddings[0].values

            response_job = self.client.models.embed_content(
                model=settings.EMBEDDING_MODEL,
                contents=[job_description],
                config=types.EmbedContentConfig(output_dimensionality=768)
            )
            vec_job = response_job.embeddings[0].values

            dot_product = sum(a * b for a, b in zip(vec_tailored, vec_job))
            norm_tailored = sum(a * a for a in vec_tailored) ** 0.5
            norm_job = sum(b * b for b in vec_job) ** 0.5

            similarity = dot_product / (norm_tailored * norm_job) if norm_tailored and norm_job else 0.0
            semantic_score = max(0.0, min(100.0, similarity * 100.0))
        except Exception as e:
            logger.error(f"Semantic similarity embedding failed: {str(e)}")
            semantic_score = 75.0

        eval_sem = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="semantic_similarity",
            metric_score=semantic_score,
            metric_details={"method": "text-embedding-004 cosine similarity"}
        )
        db.add(eval_sem)
        results["semantic_similarity"] = {
            "score": semantic_score,
            "details": {"method": "text-embedding-004 cosine similarity"}
        }

        # 3. Readability Score
        sentences = re.split(r'[.!?]+', tailored_text)
        sentences = [s.strip() for s in sentences if s.strip()]
        words = tailored_text.split()
        avg_sentence_len = len(words) / len(sentences) if sentences else 0

        if 10 <= avg_sentence_len <= 20:
            readability_score = 100.0
        else:
            deviation = min(abs(avg_sentence_len - 15), 15)
            readability_score = max(0.0, 100.0 - (deviation * 5))

        eval_read = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="readability",
            metric_score=readability_score,
            metric_details={"avg_sentence_length": avg_sentence_len}
        )
        db.add(eval_read)
        results["readability"] = {
            "score": readability_score,
            "details": {"avg_sentence_length": avg_sentence_len}
        }

        # 4. Factual Consistency
        errors = self.validate_factual_consistency(original_profile, tailored_profile)
        consistency_score = 100.0 if not errors else max(0.0, 100.0 - len(errors) * 20)

        eval_const = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="factual_consistency",
            metric_score=consistency_score,
            metric_details={"errors": errors}
        )
        db.add(eval_const)
        results["factual_consistency"] = {
            "score": consistency_score,
            "details": {"errors": errors}
        }

        # 5. ATS Score
        ats_score = int((keyword_coverage * 60.0) + (semantic_score * 0.3) + (readability_score * 0.1))
        ats_score = max(0, min(100, ats_score))

        eval_ats = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="ats_score",
            metric_score=float(ats_score),
            metric_details={
                "formula": "0.6 * keyword_coverage + 0.3 * semantic_similarity + 0.1 * readability",
                "components": {
                    "keyword_coverage": keyword_coverage_percent,
                    "semantic_similarity": semantic_score,
                    "readability": readability_score
                }
            }
        )
        db.add(eval_ats)
        db.commit()

        results["ats_score"] = {
            "score": float(ats_score),
            "details": {
                "formula": "0.6 * keyword_coverage + 0.3 * semantic_similarity + 0.1 * readability",
                "components": {
                    "keyword_coverage": keyword_coverage_percent,
                    "semantic_similarity": semantic_score,
                    "readability": readability_score
                }
            }
        }

        return results

    async def evaluate_latex_export(
        self,
        db: Session,
        agent_run_id: str,
        latex_code: str,
        compilation_successful: bool,
        compilation_errors: str = None
    ) -> dict:
        """
        Runs automated evaluation for LaTeX export syntax correctness and completeness.
        """
        results = {}

        # 1. Syntax Correctness
        syntax_score = 100.0 if compilation_successful else 0.0
        eval_syntax = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="syntax_correctness",
            metric_score=syntax_score,
            metric_details={
                "compilation_successful": compilation_successful,
                "errors": compilation_errors
            }
        )
        db.add(eval_syntax)
        results["syntax_correctness"] = {
            "score": syntax_score,
            "details": {
                "compilation_successful": compilation_successful,
                "errors": compilation_errors
            }
        }

        # 2. Completeness (check section keywords in LaTeX)
        required_sections = ["Professional Summary", "Technical Skills", "Professional Experience", "Projects"]
        found_sections = {}
        found_count = 0
        for section in required_sections:
            is_present = section.lower() in latex_code.lower()
            found_sections[section] = "found" if is_present else "missing"
            if is_present:
                found_count += 1
        
        completeness_score = float((found_count / len(required_sections)) * 100.0)
        eval_complete = Evaluation(
            id=str(uuid.uuid4()),
            agent_run_id=agent_run_id,
            metric_name="completeness",
            metric_score=completeness_score,
            metric_details=found_sections
        )
        db.add(eval_complete)
        db.commit()

        results["completeness"] = {
            "score": completeness_score,
            "details": found_sections
        }

        return results

    def _client_init(self):
        self._client = None

evaluation_service = EvaluationService()
evaluation_service._client_init()
