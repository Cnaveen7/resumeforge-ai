import os
import time
import asyncio
import json
from google import genai
from google.genai import types
from typing import Dict, Any, Tuple
from backend.core.config import settings
from backend.core.logger import get_logger, log_latency
from backend.schemas.resume_version import LatexGenerationGeminiSchema

logger = get_logger(__name__)

class LatexGeneratorAgent:
    def __init__(self):
        self.primary_model = settings.PRIMARY_MODEL
        self.secondary_model = settings.SECONDARY_MODEL
        self.fallback_model = settings.FALLBACK_MODEL
        self.prompt_version = "v1"
        self._client = None
        self._last_raw_response = None

        prompt_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "prompts",
            "latex_generator_agent_v1.md"
        )
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                self.system_instruction = f.read()
        except Exception as e:
            logger.error(f"Failed to load prompt from {prompt_path}: {str(e)}")
            self.system_instruction = "Generate ATS-safe LaTeX source code for the given tailored resume JSON."

    @property
    def client(self):
        if self._client is None:
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY or None)
        return self._client

    async def generate_latex(
        self,
        tailored_resume_data: Dict[str, Any],
        candidate_info: Dict[str, Any]
    ) -> Tuple[LatexGenerationGeminiSchema, Dict[str, Any], str, str, int, str]:
        """
        Invokes Gemini with strict schema formatting to generate LaTeX code from a tailored resume.
        Returns:
            (latex_result, token_usage_dict, raw_response_text, model_used, retry_count, validation_errors_string)
        """
        self._last_raw_response = None

        if not tailored_resume_data:
            raise ValueError("Missing tailored resume data")

        content_to_send = (
            f"{self.system_instruction}\n\n"
            f"=== Candidate Personal Info ===\n"
            f"{json.dumps(candidate_info, indent=2)}\n\n"
            f"=== Tailored Resume JSON ===\n"
            f"{json.dumps(tailored_resume_data, indent=2)}"
        )

        max_retries = 3
        backoff_factor = 2
        retry_count = 0
        validation_errors = ""
        last_exception = None

        extra_log = {
            "primary_model": self.primary_model,
            "prompt_version": self.prompt_version,
        }

        with log_latency(logger, "Gemini LaTeX Generation", extra_log):
            for attempt in range(1, max_retries + 1):
                if attempt > 1:
                    retry_count += 1

                # Model selection strategy
                if attempt == 1:
                    current_model = self.primary_model
                elif attempt == 2:
                    current_model = self.secondary_model
                else:
                    current_model = self.fallback_model

                logger.info(f"Initiating generate_content for LaTeX generation using model: {current_model} (attempt {attempt}/{max_retries})")

                try:
                    response = self.client.models.generate_content(
                        model=current_model,
                        contents=content_to_send,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=LatexGenerationGeminiSchema,
                            temperature=0.1,
                        )
                    )

                    raw_text = response.text or ""
                    self._last_raw_response = raw_text

                    if not raw_text:
                        raise ValueError(f"Gemini returned empty response text using model {current_model}")

                    # Validate JSON
                    try:
                        data = json.loads(raw_text)
                    except Exception as json_err:
                        raise ValueError(f"Invalid JSON response from Gemini: {str(json_err)}")

                    # Validate with Pydantic schema
                    try:
                        result = LatexGenerationGeminiSchema.model_validate(data)
                    except Exception as pydantic_err:
                        raise ValueError(f"Schema validation failed: {str(pydantic_err)}")

                    # Extract usage metadata
                    usage_metadata = {}
                    if hasattr(response, "usage_metadata") and response.usage_metadata:
                        usage_metadata = {
                            "prompt_token_count": response.usage_metadata.prompt_token_count,
                            "candidates_token_count": response.usage_metadata.candidates_token_count,
                            "total_token_count": response.usage_metadata.total_token_count
                        }

                    return result, usage_metadata, raw_text, current_model, retry_count, ""

                except Exception as e:
                    last_exception = e
                    validation_errors = str(e)
                    err_msg = str(e)
                    is_transient = "503" in err_msg or "UNAVAILABLE" in err_msg or "rate limit" in err_msg.lower() or "demand" in err_msg.lower()

                    if is_transient and attempt < max_retries:
                        sleep_time = backoff_factor ** attempt
                        logger.warning(
                            f"Gemini API failure in LatexGeneratorAgent (attempt {attempt}/{max_retries}): {err_msg}. "
                            f"Retrying in {sleep_time}s..."
                        )
                        await asyncio.sleep(sleep_time)
                    else:
                        logger.exception(f"LaTeX generator agent attempt {attempt} failed: {err_msg}")
                        if attempt == max_retries:
                            raise ValueError(f"LaTeX generator agent failed after {max_retries} attempts. Last error: {err_msg}")

            # Fallback raise (should not reach here)
            raise last_exception or ValueError("Failed to run LatexGeneratorAgent")
