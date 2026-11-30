import streamlit as st
from branding import apply_ghost_theme, render_sidebar_auth, require_login

# ==========================================
# 1. PAGE & THEME CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Ghost Robotics | App Template",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Use lock_scroll=False for standard scrollable pages/dashboards,
# or lock_scroll=True for full-viewport interactive canvases/plots.
apply_ghost_theme(lock_scroll=False)
render_sidebar_auth()

if not st.session_state.get("authenticated", False):
    st.warning("Please log in on the starting page first.")
    st.page_link("GhostApps.py", label="Go to Login Page →")
    st.stop()

# Optional: App-specific subtle card & slider styling matching Ghost monochrome UI
st.markdown(
    """
    <style>
    [data-testid="stSlider"] [role="slider"] {
        background-color: #FFFFFF !important;
        border: 2px solid #000000 !important;
    }
    [data-testid="stSlider"] [data-baseweb="slider"] > div > div {
        background-color: #FFFFFF !important;
    }
    .ghost-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 12px;
        padding: 1.25rem 1.4rem;
        margin-bottom: 1rem;
    }
    .ghost-subtitle {
        color: rgba(255, 255, 255, 0.65);
        font-size: 0.95rem;
        margin-top: -0.4rem;
        margin-bottom: 1.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# 2. REUSABLE UI HELPERS
# ==========================================
def render_sidebar_brand(title: str) -> None:
    """Renders the Ghost mascot icon + app title in the sidebar."""
    st.markdown(
        f"""
        <div style="display: flex; align-items: center; gap: 10px; margin-top: 0.25rem; margin-bottom: 1rem;">
            <svg width="24" height="24" viewBox="55 65 265 270" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path fill="#FFFFFF" d="M314.44,187.52c0-.07-.01-.14-.03-.21-.46-2.68-2.01-5.27-4.23-6.67-.48-.32-.98-.55-1.47-.71-.21-.07-.43-.14-.63-.18-5.28-1.22-11.01,4.38-19.06,3.48-6.5-.73-11.37-5.35-15.19-10.22-1.52-1.92-2.88-3.89-4.1-5.67-.22-.32-.44-.63-.65-.96-.01-.02-.03-.03-.04-.06-5.64-8.56-7.01-15.31-9.28-24.86-.39-1.63-.81-3.36-1.28-5.18-.38-1.52-.81-3.12-1.3-4.79-4.14-14.55-7.75-27.19-15.51-37.92l-.2-.28c-1.4-1.92-2.94-3.77-4.63-5.56-2.14-2.27-18.97-19.46-44.4-19.46h-.37c-26.09.17-43.54,18.41-44.9,19.87-2.84,3.06-5.28,6.34-7.41,9.82h0c-14.58,23.78-14.33,55.74-23.98,75.42-.04.09-.09.19-.14.28-1.78,3.59-3.89,6.75-6.49,9.37-.79.8-1.64,1.61-2.58,2.39-.95.82-1.98,1.6-3.09,2.33-.22.15-.43.29-.64.42-.22.14-.44.28-.67.42-2.05,1.2-4.36,2.23-6.97,2.88-.17.04-.32.09-.48.12-1.65.4-3.16.39-4.57.18-4.79-.73-8.44-3.88-13.45-2.18-.1.03-.2.07-.31.11-.2.07-1.19.45-2.4,1.25-.01,0-.02.01-.03.02-1.65,1.07-3.71,2.88-4.79,5.63-.1.27-.21.54-.29.83-.03.09-.06.19-.08.28-.72,2.67-.47,5.78.62,8.15.63,1.4,1.55,2.53,2.73,3.17.1.06.18.09.27.13.53.24,1.04.34,1.54.37h.01c2.43.14,4.72-1.66,7.63-.21h.01c2.89,1.45,2.56,4.21,4.37,6.05.03.02.05.05.07.08.28.27.62.52,1.02.74.05.03.11.06.15.08,0,0,.01.01.03.01,1.33.68,2.63.61,3.95.26,2.8-.74,5.71-2.74,9.23-1.62.01,0,.02.01.02.01,1.78.58,3.33,1.84,4.56,3.45.02.02.02.03.03.04,1.79,2.33,2.88,5.38,2.95,8.13.03.91-.05,1.84-.23,2.74-.03.24-.08.49-.12.73-.13.58-.29,1.14-.47,1.71-.18.59-.4,1.15-.63,1.7-1.15,2.79-2.73,5.24-3.85,6.96-1.78,2.7-2.73,3.36-2.9,5.26-.31,3.34,2.07,7.28,5.17,8.87.75.39,1.55.64,2.36.71.84.07,1.67-.05,2.43-.24.12-.03.23-.06.36-.11.46-.14.9-.3,1.27-.46.18-.07.35-.16.52-.24.32-.15.56-.28.72-.37,1.72-.94,1.98-1.67,3.93-2.55.64-.29,2.19-.96,4.16-1.05,2.71-.12,4.76.97,5.79,1.53.09.05.17.1.26.16.03.01.06.03.09.04,4.61,2.68,6.62,7.62,7.82,10.66.14.36.31.8.48,1.31,0,.01.02.02.02.03.75,2.21,1.71,5.75,1.88,10.23.02.62.04,1.21.02,1.77-.05,6.47-1.83,9.37.42,13.32.19.32.5.85.95,1.42.08.12.19.23.29.35.7.81,1.69,1.62,2.99,1.96.05.02.12.04.18.05,2.43.53,4.63-.83,5.47-1.45.13-.09.22-.16.28-.2,3.22-2.55,2.77-6.18,3.59-11.12v-.03c.32-1.94.86-4.08,1.87-6.43.29-.67.77-1.77,1.39-2.97.03-.04.04-.06.05-.09,1.42-2.72,3.61-5.95,6.12-6.02,2.12-.05,4.14,2.17,5.9,5.25,3.45,5.98,5.96,15.19,6.47,17.07.42,1.52.81,3.13,1.2,4.8,2.52,10.81,4.66,24.08,8.97,31.85.01.03.01.04.03.05.16.29.33.57.49.84.89,1.45,2.26,3.31,4.24,3.84.17.06.35.1.53.12.29.05.58.05.86.03.08.02.16,0,.24,0,2.22-.25,4.12-2.04,5.13-3.07.1-.11.18-.2.26-.28,5.29-5.58,6.37-14.42,9.38-32.46.23-1.43.48-2.91.75-4.46,0,0,.84-4.95,6.29-17.3.14-.3.27-.6.41-.9.9-2.02,2.23-4.84,4.15-4.93.96-.05,2.48.57,4.55,4.49.01.01.01.02.02.04.13.24.26.49.39.76,3.41,6.93,4.14,14.33,4.73,20.6h0c.4,4.36.75,8.16,1.87,10.88.49,1.2,1.14,2.2,2.02,2.93.3.25.95.81,1.87,1.19.03.02.05.03.07.03.13.06.27.11.41.14.03.02.08.04.12.05.36.11.76.18,1.17.21h.01c.06.01.12.01.18.01h.25c2.06-.04,3.69-1.36,4.54-2.15.15-.14.28-.27.38-.36,4.34-4.27,3.22-15.73,4.31-25.41.59-5.37,1.87-10.2,5.15-12.94.15-.12.3-.24.45-.36,1.11-.81,2.99-1.82,4.91-2.09.99-.14,1.98-.07,2.86.32h.02s.03.02.05.03c2.47,1.12,2.21,3.88,5.49,6.74.01,0,.01.01.02.03.08.08.17.15.27.23.78.66,2.6,2.16,4.64,2.55.48.11.98.14,1.49.09.12-.02.23-.04.35-.06.03,0,.07,0,.09-.01,4.28-.87,6.67-7.52,7.24-9.27.04-.11.06-.19.09-.26,2.12-6.5-1.31-18.6-1.94-25.72-.04-.49-.08-1-.09-1.52-.01-.04-.01-.09-.01-.12-.11-2.37,0-4.96.36-7.49.84-6.21,3.13-12.11,7.26-13.87.05-.02.1-.03.14-.06,3.59-1.43,7.41.64,9.89-.6.01,0,.03-.02.05-.03.36-.19.69-.44.99-.79.17-.2.31-.4.4-.61.86-1.62.05-3.5,1.46-6.68.06-.14.13-.29.2-.44.32-.67,1.58-3.16,4.12-4.95.68-.49,1.32-.83,1.94-1.08,1.03-.4,1.99-.54,2.92-.62,1.88-.16,3.7-.11,5.91-1.53.03-.02.14-.08.28-.18t0-.02c.9-.64,3.59-2.84,4.43-6.25.13-.51.21-1.05.25-1.61.03-.63,0-1.26-.11-1.89ZM246.17,191.82c-1.59,6.07-7.27,6.78-11.03-1.57-2.18-4.82-2.3-15.69-8.08-13.99-5.18,1.5-2.25,31.45-9.45,33.12-9,2.09-6.69-25.84-12.22-26.82-8.23-1.45-2.95,27.48-11.83,27.62-8.2.12-6.54-29.25-16.93-24.46-1.48.67-5.59,9.05-7.5,9.85-10.63,4.47-7.07-17.12-10.63-18.92-5.55-2.8-5.15,11.91-10.64,13.81-7.43,2.54-7.27-12.2-7.68-21.52-.94-21.92.48-48.22,14.57-66.26,7.58-9.69,22.02-19.12,34.48-19.91,26.2-1.67,46.51,22.82,52.21,46.34,2.09,8.65,6.43,56.21,4.73,62.71Z"/>
                <path fill="#111111" d="M246.17,191.82c-1.59,6.07-7.27,6.78-11.03-1.57-2.18-4.82-2.3-15.69-8.08-13.99-5.18,1.5-2.25,31.45-9.45,33.12-9,2.09-6.69-25.84-12.22-26.82-8.23-1.45-2.95,27.48-11.83,27.62-8.2.12-6.54-29.25-16.93-24.46-1.48.67-5.59,9.05-7.5,9.85-10.63,4.47-7.07-17.12-10.63-18.92-5.55-2.8-5.15,11.91-10.64,13.81-7.43,2.54-7.27-12.2-7.68-21.52-.94-21.92.48-48.22,14.57-66.26,7.58-9.69,22.02-19.12,34.48-19.91,26.2-1.67,46.51,22.82,52.21,46.34,2.09,8.65,6.43,56.21,4.73,62.71Z"/>
                <path fill="#FFFFFF" d="M213.32,155.66c-20.48-2.47-19.93-45.29-3.14-46.78,23.63-2.12,37.04,50.89,3.14,46.78Z"/>
                <path fill="#FFFFFF" d="M173.25,155.28c-33.65,7.43-24.63-43.9-3.13-46.4,22.3-2.6,20.84,42.48,3.13,46.4Z"/>
            </svg>
            <span style="font-size: 1.35rem; font-weight: 700; color: #FFFFFF; letter-spacing: -0.01em;">
                {title}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==========================================
# 3. SIDEBAR INPUTS & PARAMETERS
# ==========================================
with st.sidebar:
    render_sidebar_brand("App Settings")

    mode = st.radio(
        "Mode",
        options=["Standard", "Advanced"],
        index=0,
        horizontal=True,
    )

    with st.expander("Primary Parameters", expanded=True):
        param_a = st.number_input("Parameter A [mm]", min_value=0.0, max_value=5000.0, value=457.0, step=5.0)
        param_b = st.slider("Parameter B [%]", min_value=0.0, max_value=100.0, value=75.0, step=1.0)
        enable_feature = st.checkbox("Enable Option", value=True)


# ==========================================
# 4. CORE CALCULATIONS / LOGIC
# ==========================================
def run_calculation(a: float, b: float, active: bool) -> dict:
    factor = 1.0 if active else 0.85
    result_primary = (a * (b / 100.0)) * factor
    result_secondary = a - result_primary
    return {
        "primary": result_primary,
        "secondary": result_secondary,
        "ratio": (result_primary / a * 100.0) if a > 0 else 0.0,
    }


results = run_calculation(param_a, param_b, enable_feature)


# ==========================================
# 5. MAIN VIEWPORT LAYOUT
# ==========================================
st.subheader("New Ghost Application")
st.markdown(
    '<p class="ghost-subtitle">Replace this subtitle and the sections below with your tool’s visualization or workflow.</p>',
    unsafe_allow_html=True,
)

# Top KPI Row
col1, col2, col3, col4 = st.columns(4)
col1.metric("Primary Output", f"{results['primary']:.2f} mm")
col2.metric("Remaining Margin", f"{results['secondary']:.2f} mm")
col3.metric("Efficiency", f"{results['ratio']:.1f}%")
col4.metric("Active Mode", mode)

# Main Content Area
left_col, right_col = st.columns([2, 1], gap="large")

with left_col:
    st.markdown(
        """
        <div class="ghost-card">
            <h4 style="margin: 0 0 0.5rem 0; color: #FFFFFF;">Main Workspace</h4>
            <p style="margin: 0; color: rgba(255,255,255,0.75); font-size: 0.9rem;">
                Drop your Plotly chart, HTML/SVG canvas, data table, or interactive simulator here.
                Keep Plotly backgrounds transparent (<code>paper_bgcolor="rgba(0,0,0,0)"</code>,
                <code>plot_bgcolor="rgba(0,0,0,0)"</code>) so the Ghost watermark shows through cleanly.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with right_col:
    st.markdown(
        """
        <div class="ghost-card">
            <h4 style="margin: 0 0 0.5rem 0; color: #FFFFFF;">Notes & Summary</h4>
            <p style="margin: 0; color: rgba(255,255,255,0.75); font-size: 0.9rem;">
                Use this side column for breakdown tables, validation checks, or export controls.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )