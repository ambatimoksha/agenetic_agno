import streamlit as st
from auth import authenticate_user, init_auth_db, register_user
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
    [data-testid="stToolbar"] {
        display: none !important;
    }
    [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] label p,
    [data-baseweb="tab"] {
        color: #f8fafc !important;
    }
    [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(15, 23, 42, 0.55);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.2);
    }
    [aria-selected="true"][data-baseweb="tab"] {
        background: linear-gradient(135deg, #4f46e5 0%, #0891b2 100%) !important;
        border-radius: 8px !important;
    }
    [data-testid="stForm"] {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.85) 0%, rgba(23, 37, 84, 0.78) 100%);
        border: 1px solid rgba(129, 140, 248, 0.3);
        border-radius: 14px;
        padding: 1.5rem;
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

init_auth_db()


def render_login_register() -> bool:
    """Show Login & Register tabs until the user is authenticated."""
    if st.session_state.get("user_id") is not None:
        return True

    st.title("🎥 AI YouTube Video Analyzer")
    st.caption("Sign in or create an account to analyze YouTube videos with AI.")

    login_tab, register_tab = st.tabs(["🔐 Login", "📝 Register (New User)"])

    with login_tab:
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            login_submitted = st.form_submit_button("Log In", use_container_width=True)

        if login_submitted:
            user, error = authenticate_user(username, password)
            if error:
                st.error(error)
                return False
            st.session_state["user_id"] = user["id"]
            st.session_state["username"] = user["username"]
            st.rerun()

    with register_tab:
        with st.form("register_form", clear_on_submit=False):
            new_username = st.text_input("Choose a Username", placeholder="e.g. Moksha")
            new_password = st.text_input(
                "Create Password", type="password", placeholder="Minimum 4 characters"
            )
            confirm_password = st.text_input(
                "Confirm Password", type="password", placeholder="Re-enter your password"
            )
            register_submitted = st.form_submit_button("Register & Start", use_container_width=True)

        if register_submitted:
            if new_password != confirm_password:
                st.error("Passwords do not match.")
                return False
            user, error = register_user(new_username, new_password)
            if error:
                st.error(error)
                return False
            st.success(f"Account created for **{user['username']}**! Please switch to the **🔐 Login** tab to log in.")
            return False

    return False


if not render_login_register():
    st.stop()

with st.sidebar:
    st.caption(f"👤 Logged in as **{st.session_state.get('username', '')}**")
    if st.button("🚪 Log Out", use_container_width=True):
        st.session_state.pop("user_id", None)
        st.session_state.pop("username", None)
        st.rerun()

has_openai = bool(get_secret("OPENAI_API_KEY"))
has_groq = bool(get_secret("GROQ_API_KEY"))
provider = "Groq" if (has_groq or not has_openai) else "OpenAI"
active_key = get_secret("GROQ_API_KEY" if provider == "Groq" else "OPENAI_API_KEY")

st.title("🎥 AI YouTube Video Analyzer")
st.caption("Powered by Agno — paste any YouTube URL to get a structured overview, timestamps, and key takeaways.")

video_url = st.text_input("Enter YouTube Video Link", placeholder="https://www.youtube.com/watch?v=...")
analyze_clicked = st.button("Analyze Video", use_container_width=True)

if analyze_clicked:
    if not video_url.strip():
        st.error("Please enter a valid YouTube video URL.")
    elif not active_key:
        st.error("API key is not configured. Please contact the app administrator.")
    else:
        with st.spinner("Analyzing video..."):
            try:
                agent = build_youtube_agent(provider=provider, api_key=active_key)
                response = agent.run(f"Analyze this video: {video_url.strip()}")
                st.markdown("### Analysis Report")
                st.markdown(response.content)
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")
