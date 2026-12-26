import time

from google import genai
from google.genai import types

from app.core.config import settings


class GeminiService:
    """Handles reliable communication with the Gemini AI model."""

    def __init__(self):
        settings.validate()

        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
            http_options=types.HttpOptions(
                timeout=60000
            )
        )

        self.model = settings.GEMINI_MODEL

    def _is_temporary_error(self, error):
        """Identify errors that may succeed when retried."""

        status_code = getattr(error, "code", None)

        if callable(status_code):
            try:
                status_code = status_code()
            except Exception:
                status_code = None

        if status_code is None:
            status_code = getattr(error, "status_code", None)

        if status_code in (408, 429, 500, 502, 503, 504):
            return True

        error_message = str(error).upper()

        temporary_messages = (
            "UNAVAILABLE",
            "RESOURCE_EXHAUSTED",
            "INTERNAL SERVER ERROR",
            "DEADLINE EXCEEDED",
            "TIMED OUT",
            "TIMEOUT",
            "CONNECTION ERROR",
        )

        return any(
            message in error_message
            for message in temporary_messages
        )

    def generate_content(self, prompt, config=None):
        """Generate content with automatic retries."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        max_attempts = 3

        for attempt in range(1, max_attempts + 1):

            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=config
                )

                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                return response

            except Exception as error:

                if (
                    attempt < max_attempts
                    and self._is_temporary_error(error)
                ):
                    wait_time = 2 ** attempt

                    print(
                        f"Temporary Gemini error. "
                        f"Retrying in {wait_time} seconds "
                        f"(attempt {attempt}/{max_attempts})..."
                    )

                    time.sleep(wait_time)
                    continue

                raise RuntimeError(
                    f"Gemini AI generation failed after "
                    f"{attempt} attempt(s): {error}"
                ) from error

    def generate_text(
        self,
        prompt: str,
        system_instruction: str = None,
        max_output_tokens: int = 2048,
        response_mime_type: str = None,
    ) -> str:
        """Generate text using Gemini with configurable output."""

        config = types.GenerateContentConfig(
            temperature=0.2,
            max_output_tokens=max_output_tokens,
            response_mime_type=response_mime_type,
            system_instruction=system_instruction
        )

        response = self.generate_content(
            prompt=prompt,
            config=config
        )

        return response.text.strip()


gemini_service = GeminiService()