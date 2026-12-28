# agenetic_agno

AI agents built with **Agno**, **Streamlit**, **OpenAI**, and **Groq** — featuring a YouTube Video Analyzer UI, travel agent, finance analyst, memory agent, and multi-language team.

## Setup & Secret Management

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Add your real API keys and optional `APP_PASSWORD` in `.env` (`.env` is gitignored so your keys are never pushed to GitHub).
3. Install dependencies and run the Streamlit UI:
   ```bash
   pip install -r requirements.txt
   streamlit run ui.py
   ```

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select repository `ambatimoksha/agenetic_agno`, branch `main`, and main file path `ui.py`.
4. Open **Advanced settings -> Secrets** and paste:
   ```toml
   OPENAI_API_KEY = "your-new-openai-key"
   GROQ_API_KEY = "your-new-groq-key"
   APP_PASSWORD = "your-app-password"
   ```
5. Click **Deploy**.
