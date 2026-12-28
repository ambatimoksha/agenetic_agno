import hmac
import streamlit as st
from youtube_analyzer import build_youtube_agent, get_secret

st.set_page_config(
    page_title="AI YouTube Video Analyzer",
    page_icon="🎥",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at 15% 20%, rgba(99, 102, 241, 0.25) 0%, transparent 45%),
            radial-gradient(circle at 85% 25%, rgba(6, 182, 212, 0.22) 0%, transparent 42%),
            linear-gradient(135deg, #0b1021 0%, #151e3d 55%, #0f2438 100%);
        color: #f8fafc;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.96) 0%, rgba(30, 27, 75, 0.94) 100%);
        color: #f8fafc;
    }
    [data-testid="stHeader"] {
        background: transparent !important;
    }
    [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] label p {
        color: #f8fafc !important;
    }
    .stButton > button, [data-testid="stBaseButton-secondaryFormSubmit"] {
        background: linear-gradient(135deg, #4f46e5 0%, #0891b2 100%);
        color: #ffffff;
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 10px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def check_password_gate() -> bool:
    """Require APP_PASSWORD if configured in .env or Streamlit Secrets."""
    configured_password = get_secret("APP_PASSWORD")
    if not configured_password:
        return True

    if st.session_state.get("authenticated"):
        return True

    st.title("🎥 AI YouTube Video Analyzer")
    st.markdown("#### Enter your access password to continue")

    with st.form("password_gate_form"):
        entered = st.text_input("App Password", type="password", placeholder="Enter password")
        submitted = st.form_submit_button("Unlock App", use_container_width=True)

    if submitted:
        if hmac.compare_digest(entered, configured_password):
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password. Please try again.")

    return False


if not check_password_gate():
    st.stop()

with st.sidebar:
    st.header("⚙️ Configuration")
    if get_secret("APP_PASSWORD"):
        if st.button("🚪 Log Out", use_container_width=True):
            st.session_state.pop("authenticated", None)
            st.rerun()
        st.divider()

    has_openai = bool(get_secret("OPENAI_API_KEY"))
    has_groq = bool(get_secret("GROQ_API_KEY"))
    default_index = 1 if (has_groq and not has_openai) else 0
    provider = st.selectbox("Model Provider", ["OpenAI", "Groq"], index=default_index)
    env_key_name = "OPENAI_API_KEY" if provider == "OpenAI" else "GROQ_API_KEY"
    display_key_name = "OPENAI_API_KEY" if provider == "OpenAI" else "Moksha-groq-key"
    stored_key = get_secret(env_key_name)

    if stored_key:
        st.success(f"🔑 {display_key_name} loaded securely")
    else:
        st.warning(f"⚠️ {display_key_name} not found in Secrets/.env")

    custom_key = st.text_input(
        f"Override / Enter {display_key_name}",
        type="password",
        placeholder="Paste new key (kept in session only)",
    )

st.title("🎥 AI YouTube Video Analyzer")
st.caption("Powered by Agno — paste any YouTube URL to get a structured overview, timestamps, and key takeaways.")

active_key = custom_key.strip() or stored_key
video_url = st.text_input("Enter YouTube Video Link", placeholder="https://www.youtube.com/watch?v=...")
analyze_clicked = st.button("Analyze Video", use_container_width=True)

if analyze_clicked:
    if not video_url.strip():
        st.error("Please enter a valid YouTube video URL.")
    elif not active_key:
        st.error(f"Please add `{display_key_name}` in `.env`, Streamlit Secrets, or the sidebar.")
    else:
        with st.spinner("Analyzing video..."):
            try:
                agent = build_youtube_agent(provider=provider, api_key=active_key)
                response = agent.run(f"Analyze this video: {video_url.strip()}")
                st.markdown("### Analysis Report")
                st.markdown(response.content)
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")
