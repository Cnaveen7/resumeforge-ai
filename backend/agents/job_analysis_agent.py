import os
import time
import asyncio
import json
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List, Optional, Tuple, Dict, Any
from backend.core.config import settings
from backend.core.logger import get_logger, log_latency

logger = get_logger(__name__)

# Pydantic schemas for Gemini Structured Output
class JobDetailsSchema(BaseModel):
    title: str = Field(description="Job title extracted from description")
    company: str = Field(description="Company name extracted from description. Use 'Unknown' if not found.")
    location: str = Field(description="Location extracted from description. Use 'Remote' or 'Unknown' if not found.")
    required_skills: List[str] = Field(description="Key skills explicitly required for the role")
    preferred_skills: List[str] = Field(description="Skills preferred or desired but not strictly required")
    experience_requirements: str = Field(description="Summary of required experience (e.g. '3+ years', 'Senior')")
    technologies: List[str] = Field(description="Key tools, frameworks, databases, and programming languages mentioned")
    domain_knowledge: List[str] = Field(description="Industry or subject matter domains required (e.g. Fintech, Healthcare, Cloud)")

class MatchAnalysisDetailsSchema(BaseModel):
    match_score: int = Field(description="Overall match score between 0 and 100 based on fit")
    matched_skills: List[str] = Field(description="Skills from the candidate profile that align with the job requirements")
    missing_skills: List[str] = Field(description="Job requirement skills that are missing or weak in candidate's profile")
    strengths: List[str] = Field(description="Key alignment points and highlights why the candidate fits the role")
    weaknesses: List[str] = Field(description="Areas where the candidate profile does not meet the job requirements")
    recommendations: List[str] = Field(description="Actionable steps the candidate can take to improve match (e.g. highlight specific projects, acquire certifications)")
    explanation: str = Field(description="A brief explanation of how the match score was determined")

class JobAnalysisResultSchema(BaseModel):
    job_details: JobDetailsSchema
    match_analysis: MatchAnalysisDetailsSchema


class JobAnalysisAgent:
    def __init__(self):
        self.primary_model = settings.PRIMARY_MODEL
        self.secondary_model = settings.SECONDARY_MODEL
        self.fallback_model = settings.FALLBACK_MODEL
        self.prompt_version = "v1"
        self._client = None
        self._last_raw_response = None

        # Load prompt v1
        prompt_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "prompts",
            "job_analysis_agent_v1.md"
        )
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                self.system_instruction = f.read()
        except Exception as e:
            logger.error(f"Failed to load prompt from {prompt_path}: {str(e)}")
            self.system_instruction = "Extract job details and compare with candidate resume profile."

    @property
    def client(self):
        if self._client is None:
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY or None)
        return self._client

    async def extract_description_from_html(self, html_content: str) -> str:
        """
        Takes raw HTML content and extracts the clean job description text.
        """
        # Truncate HTML to avoid token bloat
        truncated_html = html_content[:60000]
        try:
            response = self.client.models.generate_content(
                model=self.primary_model,
                contents=(
                    f"Extract the clean, readable plain-text job description (including title, company, requirements, and responsibilities) "
                    f"from the following raw HTML content of a job post page. Omit boilerplate headers, footers, sidebars, and navigation links.\n\n"
                    f"Raw HTML:\n{truncated_html}"
                ),
                config=types.GenerateContentConfig(temperature=0.1)
            )
            return response.text or ""
        except Exception as e:
            logger.error(f"Failed to extract job description from HTML using AI: {str(e)}")
            raise

    async def analyze_job(self, job_description: str, resume_profile: Dict[str, Any]) -> Tuple[JobAnalysisResultSchema, Dict[str, Any], str, str]:
        """
        Extracts JobDetails and MatchAnalysisDetails by comparing job description text
        against the candidate resume profile. Supports fallback models and retries.
        """
        self._last_raw_response = None

        # 1. Validate Input job description
        if not job_description or not job_description.strip():
            raise ValueError("Missing required field: job_description")
        if len(job_description.strip()) < 50:
            raise ValueError("Job description is too short or malformed")

        # 2. Validate Input resume profile fields
        if not resume_profile:
            raise ValueError("Missing resume profile data")

        candidate_type = resume_profile.get("candidate_type")
        if not candidate_type or not str(candidate_type).strip():
            raise ValueError("Missing required field: candidate_type")

        seniority = resume_profile.get("seniority")
        if not seniority or not str(seniority).strip():
            raise ValueError("Missing required field: seniority")

        exp = resume_profile.get("experience")
        if exp is None:
            raise ValueError("Missing required field: experience")

        dom = resume_profile.get("domains")
        if dom is None:
            raise ValueError("Missing required field: domain")

        skills = resume_profile.get("skills")
        if skills is None:
            raise ValueError("Missing required field: technologies")

        extra_log = {
            "primary_model": self.primary_model,
            "secondary_model": self.secondary_model,
            "fallback_model": self.fallback_model,
            "job_desc_len": len(job_description),
            "prompt_version": self.prompt_version
        }

        max_retries = 3
        backoff_factor = 2

        content_to_send = (
            f"{self.system_instruction}\n\n"
            f"=== Candidate Resume Profile ===\n"
            f"{resume_profile}\n\n"
            f"=== Job Description ===\n"
            f"{job_description}"
        )

        with log_latency(logger, "Gemini Job Analysis and Resume Match", extra_log):
            for attempt in range(1, max_retries + 1):
                # Try PRIMARY, then SECONDARY, then FALLBACK
                if attempt == 1:
                    current_model = self.primary_model
                elif attempt == 2:
                    current_model = self.secondary_model
                else:
                    current_model = self.fallback_model

                logger.info(f"Initiating generate_content for job matching using model string: {current_model} (attempt {attempt}/{max_retries})")

                try:
                    response = self.client.models.generate_content(
                        model=current_model,
                        contents=content_to_send,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=JobAnalysisResultSchema,
                            temperature=0.1,
                        )
                    )

                    raw_text = response.text or ""
                    self._last_raw_response = raw_text

                    if not raw_text:
                        raise ValueError(f"Gemini returned empty response text using model {current_model}")

                    # 3. Output validation & sanitization
                    try:
                        data = json.loads(raw_text)
                    except Exception as json_err:
                        raise ValueError(f"Malformed job description or invalid JSON response from Gemini: {str(json_err)}")

                    if not isinstance(data, dict):
                        raise ValueError("Gemini returned invalid JSON structure (not a dictionary)")

                    # Ensure nesting structure exists
                    if "job_details" not in data or not isinstance(data["job_details"], dict):
                        raise ValueError("Missing required field: job_details")
                    if "match_analysis" not in data or not isinstance(data["match_analysis"], dict):
                        raise ValueError("Missing required field: match_analysis")

                    jd = data["job_details"]
                    ma = data["match_analysis"]

                    # Check required job details fields
                    for field in ["title", "company", "location"]:
                        val = jd.get(field)
                        if val is None or str(val).strip().lower() in ["", "null", "none"]:
                            raise ValueError(f"Missing required field: {field}")

                    # Check experience requirements
                    exp_req = jd.get("experience_requirements")
                    if exp_req is None or str(exp_req).strip().lower() in ["", "null", "none"]:
                        raise ValueError("Missing required field: experience")

                    # Check domain knowledge
                    dom_know = jd.get("domain_knowledge")
                    if dom_know is None or (isinstance(dom_know, list) and len([d for d in dom_know if d]) == 0):
                        raise ValueError("Missing required field: domain")

                    # Check technologies
                    techs = jd.get("technologies")
                    if techs is None or (isinstance(techs, list) and len([t for t in techs if t]) == 0):
                        raise ValueError("Missing required field: technologies")

                    # Re-validate with Pydantic schema
                    try:
                        result = JobAnalysisResultSchema.model_validate(data)
                    except Exception as pydantic_err:
                        raise ValueError(f"Schema validation failed: {str(pydantic_err)}")

                    # Extract token usage metadata
                    usage_metadata = {}
                    if hasattr(response, "usage_metadata") and response.usage_metadata:
                        usage_metadata = {
                            "prompt_token_count": response.usage_metadata.prompt_token_count,
                            "candidates_token_count": response.usage_metadata.candidates_token_count,
                            "total_token_count": response.usage_metadata.total_token_count
                        }

                    return result, usage_metadata, raw_text, current_model

                except Exception as e:
                    err_msg = str(e)
                    is_transient = "503" in err_msg or "UNAVAILABLE" in err_msg or "rate limit" in err_msg.lower() or "demand" in err_msg.lower()
                    if is_transient and attempt < max_retries:
                        sleep_time = backoff_factor ** attempt
                        logger.warning(
                            f"Gemini API failure using {current_model} (attempt {attempt}/{max_retries}): {err_msg}. "
                            f"Retrying in {sleep_time}s..."
                        )
                        await asyncio.sleep(sleep_time)
                    else:
                        logger.exception(f"Gemini job analysis failed using {current_model} after {attempt} attempts: {err_msg}")
                        raise
