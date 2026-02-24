"""
LLM engine for resume optimization using OpenAI API (or compatible endpoint).
"""
import os
from typing import List

from pathlib import Path
from dotenv import load_dotenv

_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_env_path)
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL")  # Optional: for Azure or other compatible APIs


def get_client():
    """Return OpenAI client (openai package)."""
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("Please install openai: pip install openai")
    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is not set. Add it to .env or set the environment variable."
        )
    kwargs = {"api_key": OPENAI_API_KEY}
    if OPENAI_BASE_URL:
        kwargs["base_url"] = OPENAI_BASE_URL
    return OpenAI(**kwargs)


def optimize_resume(
    resume_text: str,
    job_description: str,
    missing_keywords: List[str],
    model: str = "gpt-4o-mini",
    temperature: float = 0.5,
    max_tokens: int = 4096,
) -> str:
    """
    Local fallback optimization (no OpenAI required)
    """

    optimized = resume_text.strip()

    # Add a professional summary if not present
    if "summary" not in optimized.lower():
        optimized = "Professional Summary:\nMotivated candidate with relevant experience.\n\n" + optimized

    # Add missing keywords section
    if missing_keywords:
        optimized += "\n\nSkills Added for ATS:\n"
        optimized += ", ".join(missing_keywords)

    # Improve formatting slightly
    optimized += "\n\n--- End of Optimized Resume ---"

    return optimized
