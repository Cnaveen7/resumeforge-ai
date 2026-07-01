import time
import uuid
from sqlalchemy.orm import Session
from backend.core.logger import get_logger, log_latency
from backend.models.resume_version import ResumeVersion
from backend.models.agent_run import AgentRun
from backend.models.user import User
from backend.models.resume import Resume
from backend.repositories.resume_version import resume_version_repository
from backend.agents.latex_generator_agent import LatexGeneratorAgent
from backend.services.latex_validation_service import latex_validation_service
from backend.services.latex_compilation_service import latex_compilation_service
from backend.services.evaluation_service import evaluation_service

logger = get_logger(__name__)

class ResumeExportService:
    def __init__(self):
        self.agent = LatexGeneratorAgent()
        self.template_name = "ResumeForge Standard"
        self.template_version = "1.0"

    async def generate_export(
        self,
        db: Session,
        user_id: str,
        version_id: str
    ) -> ResumeVersion:
        """
        Orchestrates the resume export lifecycle:
        PENDING -> GENERATING_LATEX -> COMPILING_PDF -> COMPLETED or FAILED.
        """
        # 1. Fetch resume version and verify
        version = resume_version_repository.get(db, id=version_id)
        if not version:
            raise ValueError(f"Resume version {version_id} not found.")

        # Verify ownership / permissions
        resume = db.query(Resume).filter(Resume.id == version.resume_id).first()
        if not resume:
            raise ValueError(f"Associated resume {version.resume_id} not found.")
        
        user = db.query(User).filter(User.id == resume.user_id).first()
        parsed_resume = resume.parsed_resume or {}
        candidate_info = {
            "name": parsed_resume.get("name") or (user.email.split("@")[0] if user else "Candidate Name"),
            "email": parsed_resume.get("email") or (user.email if user else "email@example.com"),
            "linkedin": parsed_resume.get("linkedin") or "linkedin.com/in/username",
            "github": parsed_resume.get("github") or "github.com/username"
        }

        # 2. Update status to PENDING
        version.export_status = "PENDING"
        db.commit()

        # Create AgentRun for LatexGeneratorAgent
        agent_run_id = str(uuid.uuid4())
        run_record = AgentRun(
            id=agent_run_id,
            user_id=user_id,
            agent_name="LatexGeneratorAgent",
            status="started",
            input_data={
                "resume_version_id": version_id,
                "resume_id": version.resume_id,
                "prompt_version": self.agent.prompt_version
            }
        )
        db.add(run_record)
        db.commit()

        start_time = time.time()

        try:
            # 3. Phase: GENERATING_LATEX
            version.export_status = "GENERATING_LATEX"
            db.commit()

            latex_schema, token_usage, raw_llm_response, model_used, retry_count, validation_errors = await self.agent.generate_latex(
                tailored_resume_data=version.tailored_resume,
                candidate_info=candidate_info
            )
            latex_code = latex_schema.latex_code

            # 4. Run LatexValidationService
            validation_errors_list = latex_validation_service.validate_latex(latex_code)
            if validation_errors_list:
                error_msg = f"LaTeX structural validation failed: {'; '.join(validation_errors_list)}"
                logger.error(error_msg)
                
                # Mark as FAILED
                version.export_status = "FAILED"
                version.latex_compilation_error = error_msg
                db.commit()

                # Fail AgentRun
                run_record.status = "failed"
                run_record.error_message = error_msg
                run_record.execution_time_ms = int((time.time() - start_time) * 1000)
                run_record.output_data = {
                    "model_used": model_used,
                    "prompt_version": self.agent.prompt_version,
                    "raw_llm_response": raw_llm_response,
                    "validation_errors": error_msg,
                    "retry_count": retry_count,
                    "token_usage": token_usage
                }
                db.commit()
                raise ValueError(error_msg)

            # 5. Phase: COMPILING_PDF
            version.export_status = "COMPILING_PDF"
            db.commit()

            # Compile
            compilation_result = latex_compilation_service.compile_latex(
                latex_code=latex_code,
                filename_prefix=f"{version.resume_id}_{version.version_number}"
            )

            execution_time_ms = int((time.time() - start_time) * 1000)

            # 6. Save compiler metadata inside AgentRun output_data
            compiler_metadata = {
                "compiler_used": compilation_result.get("compiler_used"),
                "exit_code": compilation_result.get("exit_code"),
                "compilation_success": compilation_result.get("success"),
                "compilation_errors": compilation_result.get("errors"),
                "pdf_file_size": compilation_result.get("pdf_file_size"),
                "pdf_page_count": compilation_result.get("pdf_page_count")
            }

            if not compilation_result["success"]:
                comp_error = compilation_result.get("errors") or "Compilation failed."
                # Mark as FAILED
                version.export_status = "FAILED"
                version.latex_source = latex_code
                version.latex_compilation_error = comp_error
                version.template_name = self.template_name
                version.template_version = self.template_version
                db.commit()

                # Fail AgentRun
                run_record.status = "failed"
                run_record.error_message = comp_error
                run_record.execution_time_ms = execution_time_ms
                run_record.output_data = {
                    "model_used": model_used,
                    "prompt_version": self.agent.prompt_version,
                    "raw_llm_response": raw_llm_response,
                    "validation_errors": comp_error,
                    "retry_count": retry_count,
                    "token_usage": token_usage,
                    "compiler_metadata": compiler_metadata
                }
                db.commit()

                # Trigger evaluation for the failure
                await evaluation_service.evaluate_latex_export(
                    db=db,
                    agent_run_id=agent_run_id,
                    latex_code=latex_code,
                    compilation_successful=False,
                    compilation_errors=comp_error
                )
                raise ValueError(f"LaTeX Compilation Error: {comp_error}")

            # 7. Phase: COMPLETED
            version.export_status = "COMPLETED"
            version.latex_source = latex_code
            version.compiled_pdf_path = compilation_result["pdf_path"]
            version.pdf_file_size = compilation_result["pdf_file_size"]
            version.pdf_page_count = compilation_result["pdf_page_count"]
            version.latex_compilation_error = None
            version.template_name = self.template_name
            version.template_version = self.template_version
            db.commit()

            # Complete AgentRun
            run_record.status = "completed"
            run_record.execution_time_ms = execution_time_ms
            run_record.output_data = {
                "model_used": model_used,
                "prompt_version": self.agent.prompt_version,
                "raw_llm_response": raw_llm_response,
                "validation_errors": None,
                "retry_count": retry_count,
                "token_usage": token_usage,
                "compiler_metadata": compiler_metadata
            }
            db.commit()

            # Trigger evaluation
            await evaluation_service.evaluate_latex_export(
                db=db,
                agent_run_id=agent_run_id,
                latex_code=latex_code,
                compilation_successful=True,
                compilation_errors=None
            )

            return version

        except Exception as e:
            if version.export_status not in ["COMPLETED", "FAILED"]:
                version.export_status = "FAILED"
                version.latex_compilation_error = str(e)
                db.commit()

            if run_record.status == "started":
                execution_time_ms = int((time.time() - start_time) * 1000)
                run_record.status = "failed"
                run_record.error_message = str(e)
                run_record.execution_time_ms = execution_time_ms
                raw_text = getattr(self.agent, "_last_raw_response", None)
                model_used = getattr(self.agent, "primary_model", None)
                run_record.output_data = {
                    "model_used": str(model_used) if model_used else None,
                    "prompt_version": self.agent.prompt_version,
                    "raw_llm_response": str(raw_text) if raw_text else None,
                    "validation_errors": str(e),
                    "retry_count": 0,
                    "token_usage": None
                }
                db.commit()
            logger.exception(f"Error in resume export workflow: {str(e)}")
            raise

resume_export_service = ResumeExportService()
