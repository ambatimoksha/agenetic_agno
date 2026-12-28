import os
from textwrap import dedent
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.openai import OpenAIResponses
from agno.tools.youtube import YouTubeTools

load_dotenv()


def get_secret(name: str, default: str = "") -> str:
    """Read a secret from environment variables or Streamlit secrets."""
    value = os.environ.get(name, "").strip()
    if value:
        return value
    try:
        import streamlit as st

        if hasattr(st, "secrets") and name in st.secrets:
            return str(st.secrets[name]).strip()
    except Exception:
        pass
    return default


def _pick_groq_model(api_key: str) -> str:
    """Pick the best chat model available for the given Groq API key."""
    preferred = [
        "llama-3.3-70b-versatile",
        "openai/gpt-oss-120b",
        "qwen/qwen3.8-27b",
        "openai/gpt-oss-20b",
        "llama-3.1-8b-instant",
    ]
    skip_tokens = ("whisper", "orpheus", "prompt-guard", "safeguard", "tts")
    try:
        from groq import Groq as GroqClient

        models = GroqClient(api_key=api_key).models.list().data
        available = [
            m.id for m in models if not any(tok in m.id.lower() for tok in skip_tokens)
        ]
        for candidate in preferred:
            if candidate in available:
                return candidate
        if available:
            return available[0]
    except Exception:
        pass
    return "openai/gpt-oss-120b"


def build_youtube_agent(provider: str = "OpenAI", api_key: str | None = None) -> Agent:
    """Build the YouTube analyzer agent using OpenAI or Groq."""
    if provider == "Groq":
        key = (api_key or get_secret("GROQ_API_KEY")).strip()
        if not key:
            raise ValueError("GROQ_API_KEY is missing. Add it to .env, Streamlit Secrets, or the sidebar.")
        model = Groq(id=_pick_groq_model(key), api_key=key)
    else:
        key = (api_key or get_secret("OPENAI_API_KEY")).strip()
        if not key:
            raise ValueError("OPENAI_API_KEY is missing. Add it to .env, Streamlit Secrets, or the sidebar.")
        model = OpenAIResponses(id="gpt-4o-mini", api_key=key)

    return Agent(
        name="YouTube Agent",
        model=model,
        tools=[YouTubeTools()],
        instructions=dedent("""\
            You are an expert YouTube content analyst with a keen eye for detail! 🎓
            Follow these steps for comprehensive video analysis:
            1. Video Overview
            - Check video length and basic metadata
            - Identify video type (tutorial, review, lecture, etc.)
            - Note the content structure
            2. Timestamp Creation
            - Create precise, meaningful timestamps
            - Focus on major topic transitions
            - Highlight key moments and demonstrations
            - Format: [start_time, end_time, detailed_summary]
            3. Content Organization
            - Group related segments
            - Identify main themes
            - Track topic progression

            Your analysis style:
            - Begin with a video overview
            - Use clear, descriptive segment titles
            - Include relevant emojis for content types:
            📚 Educational
            💻 Technical
            🎮 Gaming
            📱 Tech Review
            🎨 Creative
            - Highlight key learning points
            - Note practical demonstrations
            - Mark important references

            Quality Guidelines:
            - Verify timestamp accuracy
            - Avoid timestamp hallucination
            - Ensure comprehensive coverage
            - Maintain consistent detail level
            - Focus on valuable content markers
        """),
        add_datetime_to_context=True,
        markdown=True,
    )
