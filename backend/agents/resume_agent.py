import os
import time
from google import genai
from google.genai import types
from backend.core.config import settings
from backend.core.logger import get_logger, log_latency
from backend.schemas.resume import ResumeProfile

logger = get_logger(__name__)

class ResumeAgent:
    def __init__(self):
        self.primary_model = settings.PRIMARY_MODEL
        self.secondary_model = settings.SECONDARY_MODEL
        self.fallback_model = settings.FALLBACK_MODEL
        self._client = None
        
        # Load prompt v1
        prompt_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "prompts",
            "resume_agent_v1.md"
        )
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                self.system_instruction = f.read()
        except Exception as e:
            logger.error(f"Failed to load prompt from {prompt_path}: {str(e)}")
            self.system_instruction = "Extract structured profile details from this resume."
        
    @property
    def client(self):
        if self._client is None:
            # Passes explicit api_key or falls back to env var
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY or None)
        return self._client

    async def extract_profile(self, raw_text: str) -> tuple:
        """
        Calls Gemini using structured output schema constraints
        to extract the candidate ResumeProfile. Supports fallback models and retries.
        """
        extra_log = {"primary_model": self.primary_model, "secondary_model": self.secondary_model, "fallback_model": self.fallback_model, "raw_text_len": len(raw_text)}
        
        max_retries = 3
        backoff_factor = 2
        
        with log_latency(logger, "Gemini Structured Profile Extraction", extra_log):
            for attempt in range(1, max_retries + 1):
                # Try PRIMARY, then SECONDARY, then FALLBACK
                if attempt == 1:
                    current_model = self.primary_model
                elif attempt == 2:
                    current_model = self.secondary_model
                else:
                    current_model = self.fallback_model
                    
                logger.info(f"Initiating generate_content using model string: {current_model} (attempt {attempt}/{max_retries})")
                
                try:
                    response = self.client.models.generate_content(
                        model=current_model,
                        contents=f"{self.system_instruction}\n\nCandidate Resume Text:\n{raw_text}",
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=ResumeProfile,
                            temperature=0.1,
                        )
                    )
                    
                    if not response.text:
                        raise ValueError(f"Gemini returned empty response text using model {current_model}")
                    
                    profile = ResumeProfile.model_validate_json(response.text)
                    
                    # Extract token usage metadata
                    usage_metadata = {}
                    if hasattr(response, "usage_metadata") and response.usage_metadata:
                        usage_metadata = {
                            "prompt_token_count": response.usage_metadata.prompt_token_count,
                            "candidates_token_count": response.usage_metadata.candidates_token_count,
                            "total_token_count": response.usage_metadata.total_token_count
                        }
                    return profile, usage_metadata, current_model
                    
                except Exception as e:
                    err_msg = str(e)
                    is_transient = "503" in err_msg or "UNAVAILABLE" in err_msg or "rate limit" in err_msg.lower() or "demand" in err_msg.lower()
                    if is_transient and attempt < max_retries:
                        sleep_time = backoff_factor ** attempt
                        logger.warning(
                            f"Gemini API failure using {current_model} (attempt {attempt}/{max_retries}): {err_msg}. "
                            f"Retrying in {sleep_time}s..."
                        )
                        import asyncio
                        await asyncio.sleep(sleep_time)
                    else:
                        logger.exception(f"Gemini call or validation failed using {current_model} after {attempt} attempts: {err_msg}")
                        raise
