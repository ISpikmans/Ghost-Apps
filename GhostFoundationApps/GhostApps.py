import hmac
from pathlib import Path
import tomllib
import streamlit as st
from branding import apply_ghost_theme, render_sidebar_auth

st.set_page_config(
    page_title="Ghost Robotics Tools",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_ghost_theme()
render_sidebar_auth()

# Card & login styling specific to the hub launcher
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem !important;
    }
    .ghost-card {
        background: rgba(17, 17, 17, 0.85);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: border-color 0.2s ease, background 0.2s ease;
    }
    .ghost-card:hover {
        border-color: rgba(255, 255, 255, 0.55);
        background: rgba(28, 28, 28, 0.9);
    }
    .ghost-card-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.4rem;
    }
    .ghost-card-desc {
        font-size: 0.92rem;
        color: rgba(255, 255, 255, 0.72);
        margin-bottom: 1rem;
        line-height: 1.45;
    }
    .ghost-login-box {
        max-width: 440px;
        margin: 4rem auto 0 auto;
        background: rgba(17, 17, 17, 0.9);
        border: 1px solid rgba(255, 255, 255, 0.18);
        border-radius: 14px;
        padding: 2rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# AUTHENTICATION STATE & HELPERS
# ==========================================
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "auth_user" not in st.session_state:
    st.session_state.auth_user = ""


def _load_users_toml() -> dict:
    """Loads credentials from users.toml (checks .streamlit/users.toml and project root)."""
    candidates = [
        Path(__file__).resolve().parent / ".streamlit" / "users.toml",
        Path(__file__).resolve().parent / "users.toml",
    ]
    for path in candidates:
        if path.exists():
            with path.open("rb") as f:
                return tomllib.load(f)
    return {}


def _verify_credentials(username: str, password: str) -> bool:
    data = _load_users_toml()
    users = data.get("users", {})
    expected_pw = users.get(username.strip())
    if expected_pw is None:
        return False
    return hmac.compare_digest(str(expected_pw), password)


def _logout():
    st.session_state.authenticated = False
    st.session_state.auth_user = ""


# ==========================================
# LOGIN GATE (STARTING PAGE)
# ==========================================
if not st.session_state.authenticated:
    _, login_col, _ = st.columns([1, 1.3, 1])
    with login_col:
        st.markdown(
            """
            <div class="ghost-login-box">
                <div class="ghost-card-title" style="font-size: 1.5rem;">Ghost Robotics Login</div>
                <div class="ghost-card-desc" style="margin-bottom: 0.5rem;">
                    Sign in to access the engineering hub and calculators.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("ghost_login_form", clear_on_submit=False):
            username = st.text_input("Username / Team ID")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign In", use_container_width=True)

        if submitted:
            if _verify_credentials(username, password):
                st.session_state.authenticated = True
                st.session_state.auth_user = username.strip()
                st.rerun()
            else:
                st.error("Invalid credentials or `users.toml` is missing/misconfigured.")

    st.stop()


# ==========================================
# HUB HOME PAGE & NAVIGATION ROUTER
# ==========================================
def _hub_home() -> None:
    st.title("Ghost Robotics Engineering Tools")
    st.markdown(
        "Select a tool below or use the sidebar menu to switch between applications."
    )
    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div class="ghost-card">
                <div class="ghost-card-title">Shot Calculator</div>
                <div class="ghost-card-desc">
                    2D & 3D aerodynamic projectile simulator with Magnus spin, air drag,
                    interactive robot positioning, and BIOBUZZ HIVE scoring analysis.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.page_link("pages/ShotCalculator.py", label="Open Shot Calculator ->")

        st.markdown(
            """
            <div class="ghost-card">
                <div class="ghost-card-title">Design Process</div>
                <div class="ghost-card-desc">
                    Interactive Ghost Robotics engineering workflow diagram with phase
                    summaries, key activities, deliverables, and iteration loops.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.page_link("pages/DesignProcess.py", label="Open Design Process ->")

    with col2:
        st.markdown(
            """
            <div class="ghost-card">
                <div class="ghost-card-title">Intake Speed Calculator</div>
                <div class="ghost-card-desc">
                    Interactive side-profile schematic and subsystem velocity simulator
                    for drivetrain, intake, feeder, and flywheel salvo timing.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.page_link("pages/IntakeSpeedCalculator.py", label="Open Intake Speed Calculator ->")

        st.markdown(
            """
            <div class="ghost-card">
                <div class="ghost-card-title">Ratio Calculator</div>
                <div class="ghost-card-desc">
                    Gear ratio, reduction, and mechanical advantage calculator for
                    drivetrain and actuator subsystems.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.page_link("pages/RatioCalculator.py", label="Open Ratio Calculator ->")


# Hide Streamlit's default stSidebarNav since we render custom nav links right below Log Out
st.markdown(
    """
    <style>
    [data-testid="stSidebarNav"] {
        display: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

home_page = st.Page(_hub_home, title="GhostApps", default=True)
design_page = st.Page("pages/DesignProcess.py", title="DesignProcess")
intake_page = st.Page("pages/IntakeSpeedCalculator.py", title="IntakeSpeedCalculator")
ratio_page = st.Page("pages/RatioCalculator.py", title="RatioCalculator")
shot_page = st.Page("pages/ShotCalculator.py", title="ShotCalculator")

pages = [home_page, design_page, intake_page, ratio_page, shot_page]

nav = st.navigation(pages, position="hidden")

with st.sidebar:
    st.page_link(home_page, label="GhostApps")
    st.page_link(design_page, label="DesignProcess")
    st.page_link(intake_page, label="IntakeSpeedCalculator")
    st.page_link(ratio_page, label="RatioCalculator")
    st.page_link(shot_page, label="ShotCalculator")
    st.divider()

nav.run()