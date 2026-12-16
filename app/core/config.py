import os
from pathlib import Path

from dotenv import load_dotenv


# Find the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables from .env
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE)


class Settings:
    """Application configuration."""

    APP_NAME = "LexiAI Legal Contract Intelligence"
    APP_VERSION = "2.0.0"

    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    @classmethod
    def validate(cls):
        """Check whether required configuration exists."""

        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY is missing. "
                "Please configure it in your .env file."
            )

        if cls.GEMINI_API_KEY == "your_gemini_api_key_here":
            raise ValueError("Please replace the placeholder API key.")

        return True


settings = Settings()