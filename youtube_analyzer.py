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


def build_youtube_agent(provider: str = "OpenAI", api_key: str | None = None) -> Agent:
    """Build the YouTube analyzer agent using OpenAI or Groq."""
    if provider == "Groq":
        key = (api_key or get_secret("GROQ_API_KEY")).strip()
        if not key:
            raise ValueError("GROQ_API_KEY is missing. Add it to .env, Streamlit Secrets, or the sidebar.")
        model = Groq(id="llama-3.3-70b-versatile", api_key=key)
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
