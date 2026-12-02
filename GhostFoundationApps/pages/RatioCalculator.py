import math
import streamlit as st
from branding import apply_ghost_theme, render_sidebar_auth, require_login

# ==========================================
# 1. PAGE & THEME CONFIGURATION
# ==========================================

require_login("GhostApps.py")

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

    /* Keep sidebar scrollable when many stages are added while main viewport stays locked */
    [data-testid="stSidebar"] > div:first-child {
        overflow-y: auto !important;
        max-height: 100vh !important;
    }

    /* Compact vertical rhythm on the main canvas only so the curve gets maximum height */
    [data-testid="stMain"] .block-container {
        padding-top: 0.45rem !important;
        padding-bottom: 0.2rem !important;
    }
    [data-testid="stMain"] [data-testid="stVerticalBlock"] {
        gap: 0.1rem !important;
    }
    [data-testid="stMain"] [data-testid="stCaptionContainer"] {
        margin-top: 10px !important;
        margin-bottom: 0.25rem !important;
    }
    [data-testid="stMain"] [data-testid="stMetric"] {
        padding: 0rem !important;
        margin-bottom: 0rem !important;
    }

    .ghost-panel {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 14px;
        padding: 0.55rem 0.95rem;
        margin-bottom: 10px;
    }
    .panel-header {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: rgba(255, 255, 255, 0.55);
        margin-bottom: 0.08rem;
    }
    .panel-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.3rem;
        padding-bottom: 0.25rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    }

    /* Compact single-line stage rows */
    .stages-list {
        max-height: 16vh;
        overflow-y: auto;
        padding-right: 2px;
        padding-bottom: 0.15rem;
        margin-bottom: 0.35rem;
    }
    .stage-compact {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 9px;
        padding: 0.26rem 0.65rem;
        margin-bottom: 0.18rem;
        font-size: 0.88rem;
    }
    .stage-compact:last-child {
        margin-bottom: 0.05rem;
    }
    .stage-left {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.35rem 0.5rem;
        color: #FFFFFF;
        font-weight: 700;
        min-width: 0;
    }
    .stage-red {
        font-size: 0.74rem;
        color: rgba(255, 255, 255, 0.62);
        font-weight: 500;
    }
    .stage-tag {
        font-size: 0.72rem;
        font-weight: 700;
        color: rgba(255, 255, 255, 0.65);
        background: rgba(255, 255, 255, 0.08);
        border-radius: 5px;
        padding: 2px 6px;
        min-width: 26px;
        text-align: center;
    }
    .stage-teeth {
        font-variant-numeric: tabular-nums;
    }
    .stage-arrow {
        color: rgba(255, 255, 255, 0.45);
        margin: 0 3px;
    }
    .stage-badge {
        font-size: 0.72rem;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        padding: 2px 8px;
        border-radius: 999px;
        border: 1px solid rgba(255, 255, 255, 0.28);
        background: rgba(255, 255, 255, 0.08);
        color: #FFFFFF;
        white-space: nowrap;
    }
    .stage-badge-od {
        border-color: rgba(255, 255, 255, 0.18);
        background: rgba(255, 255, 255, 0.04);
        color: rgba(255, 255, 255, 0.8);
    }

    /* Full-width maximized curve card underneath the 3 columns */
    .curve-panel {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 14px;
        padding: 0.55rem 1rem 0.4rem 1rem;
        margin-top: 0.25rem;
    }
    .curve-top-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-bottom: 0.2rem;
    }
    .curve-title {
        font-size: 0.92rem;
        font-weight: 700;
        color: #FFFFFF;
    }
    .curve-target-readout {
        font-size: 0.76rem;
        color: rgba(255, 255, 255, 0.85);
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 999px;
        padding: 2px 10px;
        font-variant-numeric: tabular-nums;
    }
    .curve-legend {
        display: flex;
        align-items: center;
        gap: 0.95rem;
        font-size: 0.76rem;
        color: rgba(255, 255, 255, 0.78);
    }
    .legend-item {
        display: flex;
        align-items: center;
        gap: 0.35rem;
    }
    .legend-swatch-torque {
        width: 12px;
        height: 3px;
        background: #FFFFFF;
        border-radius: 2px;
    }
    .legend-swatch-power {
        width: 12px;
        height: 3px;
        background: #9CA3AF;
        border-radius: 2px;
    }
    .legend-swatch-eff {
        width: 12px;
        height: 0px;
        border-top: 2px dashed #60A5FA;
    }
    .legend-swatch-target {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #F59E0B;
        display: inline-block;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# 2. MOTOR & REDUCTOR DATABASES
# ==========================================
NOMINAL_VOLTAGE = 12.0

REDUCTOR_TYPES = {
    "Spur / Helical Gears": {"low_eff": 94.0, "range_label": "94%–98%"},
    "Timing Belts & Pulleys": {"low_eff": 95.0, "range_label": "95%–98%"},
    "Chain & Sprockets": {"low_eff": 93.0, "range_label": "93%–97%"},
    "Friction Pulleys (Flat/Round Belt)": {"low_eff": 80.0, "range_label": "80%–92%"},
    "Bevel Gears": {"low_eff": 50.0, "range_label": "50%–90%"},
    "Worm Gears": {"low_eff": 40.0, "range_label": "30%–85%"},
    "Spindle (Lead / Trapezoidal Screw)": {"low_eff": 30.0, "range_label": "20%–70%"},
    "Spindle (Ball Screw)": {"low_eff": 90.0, "range_label": "85%–95%"},
}


def is_spindle_reductor(red_name: str) -> bool:
    return red_name.startswith("Spindle")


FTC_MOTORS = {
    "goBILDA Yellow Jacket (Bare Motor - 6000 RPM)": {
        "free_rpm": 6000.0,
        "stall_torque_nm": 0.167,
        "stall_current_a": 9.2,
        "free_current_a": 0.25,
    },
    "goBILDA Yellow Jacket 5202/5203 (3.7:1 - 1620 RPM)": {
        "free_rpm": 1620.0,
        "stall_torque_nm": 0.618,
        "stall_current_a": 9.2,
        "free_current_a": 0.25,
    },
    "goBILDA Yellow Jacket 5202/5203 (5.2:1 - 1150 RPM)": {
        "free_rpm": 1150.0,
        "stall_torque_nm": 0.869,
        "stall_current_a": 9.2,
        "free_current_a": 0.25,
    },
    "goBILDA Yellow Jacket 5202/5203 (13.7:1 - 435 RPM)": {
        "free_rpm": 435.0,
        "stall_torque_nm": 2.29,
        "stall_current_a": 9.2,
        "free_current_a": 0.25,
    },
    "goBILDA Yellow Jacket 5202/5203 (19.2:1 - 312 RPM)": {
        "free_rpm": 312.0,
        "stall_torque_nm": 3.21,
        "stall_current_a": 9.2,
        "free_current_a": 0.25,
    },
    "goBILDA Yellow Jacket 5202/5203 (26.9:1 - 223 RPM)": {
        "free_rpm": 223.0,
        "stall_torque_nm": 4.49,
        "stall_current_a": 9.2,
        "free_current_a": 0.25,
    },
    "goBILDA Yellow Jacket 5202/5203 (50.9:1 - 117 RPM)": {
        "free_rpm": 117.0,
        "stall_torque_nm": 8.50,
        "stall_current_a": 9.2,
        "free_current_a": 0.25,
    },
    "REV HD Hex Motor (Bare - 6000 RPM)": {
        "free_rpm": 6000.0,
        "stall_torque_nm": 0.105,
        "stall_current_a": 8.5,
        "free_current_a": 0.4,
    },
    "REV HD Hex Motor (20:1 - 300 RPM)": {
        "free_rpm": 300.0,
        "stall_torque_nm": 2.10,
        "stall_current_a": 8.5,
        "free_current_a": 0.4,
    },
    "REV HD Hex Motor (40:1 - 150 RPM)": {
        "free_rpm": 150.0,
        "stall_torque_nm": 4.20,
        "stall_current_a": 8.5,
        "free_current_a": 0.4,
    },
    "REV Core Hex Motor (72:1 - 125 RPM)": {
        "free_rpm": 125.0,
        "stall_torque_nm": 3.20,
        "stall_current_a": 4.4,
        "free_current_a": 0.15,
    },
    "AndyMark NeveRest Classic 40 (40:1 - 160 RPM)": {
        "free_rpm": 160.0,
        "stall_torque_nm": 2.68,
        "stall_current_a": 11.5,
        "free_current_a": 0.4,
    },
    "AndyMark NeveRest Orbital 20 (19.2:1 - 340 RPM)": {
        "free_rpm": 340.0,
        "stall_torque_nm": 1.75,
        "stall_current_a": 11.5,
        "free_current_a": 0.4,
    },
    "Tetrix TorqueNADO (60:1 - 100 RPM)": {
        "free_rpm": 100.0,
        "stall_torque_nm": 4.94,
        "stall_current_a": 9.5,
        "free_current_a": 0.25,
    },
}

FRC_MOTORS = {
    "WCP Kraken X60": {
        "free_rpm": 6000.0,
        "stall_torque_nm": 7.09,
        "stall_current_a": 366.0,
        "free_current_a": 2.0,
    },
    "WCP Kraken X44": {
        "free_rpm": 7530.0,
        "stall_torque_nm": 4.05,
        "stall_current_a": 275.0,
        "free_current_a": 1.4,
    },
    "REV NEO Vortex": {
        "free_rpm": 6784.0,
        "stall_torque_nm": 3.60,
        "stall_current_a": 211.0,
        "free_current_a": 3.6,
    },
    "REV NEO Brushless": {
        "free_rpm": 5676.0,
        "stall_torque_nm": 2.60,
        "stall_current_a": 105.0,
        "free_current_a": 1.8,
    },
    "REV NEO 550": {
        "free_rpm": 11000.0,
        "stall_torque_nm": 0.97,
        "stall_current_a": 100.0,
        "free_current_a": 1.4,
    },
    "CTRE Falcon 500": {
        "free_rpm": 6380.0,
        "stall_torque_nm": 4.69,
        "stall_current_a": 257.0,
        "free_current_a": 1.5,
    },
    "CIM Motor": {
        "free_rpm": 5330.0,
        "stall_torque_nm": 2.41,
        "stall_current_a": 131.0,
        "free_current_a": 2.7,
    },
    "Mini CIM Motor": {
        "free_rpm": 5840.0,
        "stall_torque_nm": 1.41,
        "stall_current_a": 89.0,
        "free_current_a": 3.0,
    },
    "VEX BAG Motor": {
        "free_rpm": 13180.0,
        "stall_torque_nm": 0.43,
        "stall_current_a": 53.0,
        "free_current_a": 1.8,
    },
    "VEX 775pro": {
        "free_rpm": 18730.0,
        "stall_torque_nm": 0.71,
        "stall_current_a": 134.0,
        "free_current_a": 0.7,
    },
}


# ==========================================
# 3. SESSION STATE FOR DYNAMIC STAGES
# ==========================================
DEFAULT_REDUCTOR = "Spur / Helical Gears"
DEFAULT_EFF_PCT = float(REDUCTOR_TYPES[DEFAULT_REDUCTOR]["low_eff"])

if "stages" not in st.session_state:
    st.session_state.stages = [
        {
            "driving": 15,
            "driven": 30,
            "pitch_mm": 4.0,
            "reductor": DEFAULT_REDUCTOR,
            "efficiency_pct": DEFAULT_EFF_PCT,
        },
        {
            "driving": 20,
            "driven": 25,
            "pitch_mm": 4.0,
            "reductor": DEFAULT_REDUCTOR,
            "efficiency_pct": DEFAULT_EFF_PCT,
        },
    ]
else:
    for _stg in st.session_state.stages:
        if _stg.get("reductor") not in REDUCTOR_TYPES:
            _stg["reductor"] = DEFAULT_REDUCTOR
        if "efficiency_pct" not in _stg:
            _stg["efficiency_pct"] = float(REDUCTOR_TYPES[_stg["reductor"]]["low_eff"])
        if "pitch_mm" not in _stg:
            _stg["pitch_mm"] = 4.0

if "target_val" not in st.session_state:
    st.session_state.target_val = 300.0


def add_stage():
    st.session_state.stages.append(
        {
            "driving": 18,
            "driven": 36,
            "pitch_mm": 4.0,
            "reductor": DEFAULT_REDUCTOR,
            "efficiency_pct": DEFAULT_EFF_PCT,
        }
    )


def remove_stage():
    if len(st.session_state.stages) > 1:
        st.session_state.stages.pop()


# ==========================================
# 4. SIDEBAR CONTROLS
# ==========================================
with st.sidebar:
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 10px; margin-top: 0.25rem; margin-bottom: 1rem;">
            <svg width="24" height="24" viewBox="55 65 265 270" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path fill="#FFFFFF" d="M314.44,187.52c0-.07-.01-.14-.03-.21-.46-2.68-2.01-5.27-4.23-6.67-.48-.32-.98-.55-1.47-.71-.21-.07-.43-.14-.63-.18-5.28-1.22-11.01,4.38-19.06,3.48-6.5-.73-11.37-5.35-15.19-10.22-1.52-1.92-2.88-3.89-4.1-5.67-.22-.32-.44-.63-.65-.96-.01-.02-.03-.03-.04-.06-5.64-8.56-7.01-15.31-9.28-24.86-.39-1.63-.81-3.36-1.28-5.18-.38-1.52-.81-3.12-1.3-4.79-4.14-14.55-7.75-27.19-15.51-37.92l-.2-.28c-1.4-1.92-2.94-3.77-4.63-5.56-2.14-2.27-18.97-19.46-44.4-19.46h-.37c-26.09.17-43.54,18.41-44.9,19.87-2.84,3.06-5.28,6.34-7.41,9.82h0c-14.58,23.78-14.33,55.74-23.98,75.42-.04.09-.09.19-.14.28-1.78,3.59-3.89,6.75-6.49,9.37-.79.8-1.64,1.61-2.58,2.39-.95.82-1.98,1.6-3.09,2.33-.22.15-.43.29-.64.42-.22.14-.44.28-.67.42-2.05,1.2-4.36,2.23-6.97,2.88-.17.04-.32.09-.48.12-1.65.4-3.16.39-4.57.18-4.79-.73-8.44-3.88-13.45-2.18-.1.03-.2.07-.31.11-.2.07-1.19.45-2.4,1.25-.01,0-.02.01-.03.02-1.65,1.07-3.71,2.88-4.79,5.63-.1.27-.21.54-.29.83-.03.09-.06.19-.08.28-.72,2.67-.47,5.78.62,8.15.63,1.4,1.55,2.53,2.73,3.17.1.06.18.09.27.13.53.24,1.04.34,1.54.37h.01c2.43.14,4.72-1.66,7.63-.21h.01c2.89,1.45,2.56,4.21,4.37,6.05.03.02.05.05.07.08.28.27.62.52,1.02.74.05.03.11.06.15.08,0,0,.01.01.03.01,1.33.68,2.63.61,3.95.26,2.8-.74,5.71-2.74,9.23-1.62.01,0,.02.01.02.01,1.78.58,3.33,1.84,4.56,3.45.02.02.02.03.03.04,1.79,2.33,2.88,5.38,2.95,8.13.03.91-.05,1.84-.23,2.74-.03.24-.08.49-.12.73-.13.58-.29,1.14-.47,1.71-.18.59-.4,1.15-.63,1.7-1.15,2.79-2.73,5.24-3.85,6.96-1.78,2.7-2.73,3.36-2.9,5.26-.31,3.34,2.07,7.28,5.17,8.87.75.39,1.55.64,2.36.71.84.07,1.67-.05,2.43-.24.12-.03.23-.06.36-.11.46-.14.9-.3,1.27-.46.18-.07.35-.16.52-.24.32-.15.56-.28.72-.37,1.72-.94,1.98-1.67,3.93-2.55.64-.29,2.19-.96,4.16-1.05,2.71-.12,4.76.97,5.79,1.53.09.05.17.1.26.16.03.01.06.03.09.04,4.61,2.68,6.62,7.62,7.82,10.66.14.36.31.8.48,1.31,0,.01.02.02.02.03.75,2.21,1.71,5.75,1.88,10.23.02.62.04,1.21.02,1.77-.05,6.47-1.83,9.37.42,13.32.19.32.5.85.95,1.42.08.12.19.23.29.35.7.81,1.69,1.62,2.99,1.96.05.02.12.04.18.05,2.43.53,4.63-.83,5.47-1.45.13-.09.22-.16.28-.2,3.22-2.55,2.77-6.18,3.59-11.12v-.03c.32-1.94.86-4.08,1.87-6.43.29-.67.77-1.77,1.39-2.97.03-.04.04-.06.05-.09,1.42-2.72,3.61-5.95,6.12-6.02,2.12-.05,4.14,2.17,5.9,5.25,3.45,5.98,5.96,15.19,6.47,17.07.42,1.52.81,3.13,1.2,4.8,2.52,10.81,4.66,24.08,8.97,31.85.01.03.01.04.03.05.16.29.33.57.49.84.89,1.45,2.26,3.31,4.24,3.84.17.06.35.1.53.12.29.05.58.05.86.03.08.02.16,0,.24,0,2.22-.25,4.12-2.04,5.13-3.07.1-.11.18-.2.26-.28,5.29-5.58,6.37-14.42,9.38-32.46.23-1.43.48-2.91.75-4.46,0,0,.84-4.95,6.29-17.3.14-.3.27-.6.41-.9.9-2.02,2.23-4.84,4.15-4.93.96-.05,2.48.57,4.55,4.49.01.01.01.02.02.04.13.24.26.49.39.76,3.41,6.93,4.14,14.33,4.73,20.6h0c.4,4.36.75,8.16,1.87,10.88.49,1.2,1.14,2.2,2.02,2.93.3.25.95.81,1.87,1.19.03.02.05.03.07.03.13.06.27.11.41.14.03.02.08.04.12.05.36.11.76.18,1.17.21h.01c.06.01.12.01.18.01h.25c2.06-.04,3.69-1.36,4.54-2.15.15-.14.28-.27.38-.36,4.34-4.27,3.22-15.73,4.31-25.41.59-5.37,1.87-10.2,5.15-12.94.15-.12.3-.24.45-.36,1.11-.81,2.99-1.82,4.91-2.09.99-.14,1.98-.07,2.86.32h.02s.03.02.05.03c2.47,1.12,2.21,3.88,5.49,6.74.01,0,.01.01.02.03.08.08.17.15.27.23.78.66,2.6,2.16,4.64,2.55.48.11.98.14,1.49.09.12-.02.23-.04.35-.06.03,0,.07,0,.09-.01,4.28-.87,6.67-7.52,7.24-9.27.04-.11.06-.19.09-.26,2.12-6.5-1.31-18.6-1.94-25.72-.04-.49-.08-1-.09-1.52-.01-.04-.01-.09-.01-.12-.11-2.37,0-4.96.36-7.49.84-6.21,3.13-12.11,7.26-13.87.05-.02.1-.03.14-.06,3.59-1.43,7.41.64,9.89-.6.01,0,.03-.02.05-.03.36-.19.69-.44.99-.79.17-.2.31-.4.4-.61.86-1.62.05-3.5,1.46-6.68.06-.14.13-.29.2-.44.32-.67,1.58-3.16,4.12-4.95.68-.49,1.32-.83,1.94-1.08,1.03-.4,1.99-.54,2.92-.62,1.88-.16,3.7-.11,5.91-1.53.03-.02.14-.08.28-.18t0-.02c.9-.64,3.59-2.84,4.43-6.25.13-.51.21-1.05.25-1.61.03-.63,0-1.26-.11-1.89ZM246.17,191.82c-1.59,6.07-7.27,6.78-11.03-1.57-2.18-4.82-2.3-15.69-8.08-13.99-5.18,1.5-2.25,31.45-9.45,33.12-9,2.09-6.69-25.84-12.22-26.82-8.23-1.45-2.95,27.48-11.83,27.62-8.2.12-6.54-29.25-16.93-24.46-1.48.67-5.59,9.05-7.5,9.85-10.63,4.47-7.07-17.12-10.63-18.92-5.55-2.8-5.15,11.91-10.64,13.81-7.43,2.54-7.27-12.2-7.68-21.52-.94-21.92.48-48.22,14.57-66.26,7.58-9.69,22.02-19.12,34.48-19.91,26.2-1.67,46.51,22.82,52.21,46.34,2.09,8.65,6.43,56.21,4.73,62.71Z"/>
                <path fill="#111111" d="M246.17,191.82c-1.59,6.07-7.27,6.78-11.03-1.57-2.18-4.82-2.3-15.69-8.08-13.99-5.18,1.5-2.25,31.45-9.45,33.12-9,2.09-6.69-25.84-12.22-26.82-8.23-1.45-2.95,27.48-11.83,27.62-8.2.12-6.54-29.25-16.93-24.46-1.48.67-5.59,9.05-7.5,9.85-10.63,4.47-7.07-17.12-10.63-18.92-5.55-2.8-5.15,11.91-10.64,13.81-7.43,2.54-7.27-12.2-7.68-21.52-.94-21.92.48-48.22,14.57-66.26,7.58-9.69,22.02-19.12,34.48-19.91,26.2-1.67,46.51,22.82,52.21,46.34,2.09,8.65,6.43,56.21,4.73,62.71Z"/>
                <path fill="#FFFFFF" d="M213.32,155.66c-20.48-2.47-19.93-45.29-3.14-46.78,23.63-2.12,37.04,50.89,3.14,46.78Z"/>
                <path fill="#FFFFFF" d="M173.25,155.28c-33.65,7.43-24.63-43.9-3.13-46.4,22.3-2.6,20.84,42.48,3.13,46.4Z"/>
            </svg>
            <span style="font-size: 1.35rem; font-weight: 700; color: #FFFFFF; letter-spacing: -0.01em;">
                Ratio Settings
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    competition = st.radio(
        "Competition",
        options=["FTC", "FRC", "Custom"],
        index=0,
        horizontal=True,
    )

    if competition == "FTC":
        st.caption("FTC BIOBUZZ — Legal 12V DC Motors")
        motor_catalog = FTC_MOTORS
        selected_motor_name = st.selectbox(
            "Motor Model",
            options=list(motor_catalog.keys()),
            index=0,
        )
        motor_spec = {**motor_catalog[selected_motor_name], "voltage_v": NOMINAL_VOLTAGE}
    elif competition == "FRC":
        st.caption("FRC — Legal 12V Competition Motors")
        motor_catalog = FRC_MOTORS
        selected_motor_name = st.selectbox(
            "Motor Model",
            options=list(motor_catalog.keys()),
            index=0,
        )
        motor_spec = {**motor_catalog[selected_motor_name], "voltage_v": NOMINAL_VOLTAGE}
    else:
        st.caption("Custom — Enter Your Own Motor Specs")
        custom_motor_name = st.text_input(
            "Custom Motor Label",
            value="Custom DC Motor",
            key="custom_motor_name",
        )
        c_m1, c_m2 = st.columns(2)
        with c_m1:
            custom_free_rpm = st.number_input(
                "Free Speed [RPM]",
                min_value=1.0,
                max_value=100000.0,
                value=6000.0,
                step=50.0,
                key="custom_free_rpm",
            )
            custom_stall_torque = st.number_input(
                "Stall Torque [Nm]",
                min_value=0.001,
                max_value=500.0,
                value=1.500,
                step=0.050,
                format="%.3f",
                key="custom_stall_torque",
            )
        with c_m2:
            custom_stall_current = st.number_input(
                "Stall Current [A]",
                min_value=0.1,
                max_value=2000.0,
                value=25.0,
                step=0.5,
                key="custom_stall_current",
            )
            custom_free_current = st.number_input(
                "Free Current [A]",
                min_value=0.0,
                max_value=500.0,
                value=0.80,
                step=0.05,
                format="%.2f",
                key="custom_free_current",
            )
        custom_voltage_v = st.number_input(
            "Nominal Voltage [V]",
            min_value=0.1,
            max_value=240.0,
            value=NOMINAL_VOLTAGE,
            step=0.5,
            format="%.1f",
            key="custom_voltage_v",
        )
        selected_motor_name = custom_motor_name.strip() or "Custom DC Motor"
        motor_spec = {
            "free_rpm": float(custom_free_rpm),
            "stall_torque_nm": float(custom_stall_torque),
            "stall_current_a": float(custom_stall_current),
            "free_current_a": float(custom_free_current),
            "voltage_v": float(custom_voltage_v),
        }

    num_motors = st.number_input(
        "Number of Motors Coupled",
        min_value=1,
        max_value=8,
        value=1,
        step=1,
    )

    last_stage_obj = st.session_state.stages[-1] if st.session_state.stages else None
    last_is_spindle = bool(last_stage_obj and is_spindle_reductor(last_stage_obj.get("reductor", "")))

    _preview_ratio = 1.0
    for _stg in st.session_state.stages[:-1]:
        if _stg["driving"] > 0:
            _preview_ratio *= _stg["driven"] / _stg["driving"]

    if last_is_spindle and last_stage_obj:
        _pitch_mm = max(1e-3, float(last_stage_obj.get("pitch_mm", 4.0)))
        _rpm_before_spindle = (
            (motor_spec["free_rpm"] / _preview_ratio) if _preview_ratio > 0 else motor_spec["free_rpm"]
        )
        _preview_max_speed_mms = (_rpm_before_spindle / 60.0) * _pitch_mm
        max_speed_slider = max(0.1, round(_preview_max_speed_mms, 1))
        clamped_default_speed = max(0.0, min(float(st.session_state.target_val), max_speed_slider))
    else:
        _last_stg = st.session_state.stages[-1]
        if _last_stg["driving"] > 0:
            _preview_ratio *= _last_stg["driven"] / _last_stg["driving"]
        _preview_out_free_rpm = (
            (motor_spec["free_rpm"] / _preview_ratio) if _preview_ratio > 0 else motor_spec["free_rpm"]
        )
        max_rpm_slider = max(1.0, round(_preview_out_free_rpm, 1))
        clamped_default_rpm = max(0.0, min(float(st.session_state.target_val), max_rpm_slider))

    st.divider()
    st.markdown("**Target Operating Point**")
    show_target = st.checkbox("Show Target Speed Marker", value=True)
    if show_target:
        if last_is_spindle:
            target_val = st.slider(
                "Target Linear Speed [mm/s]",
                min_value=0.0,
                max_value=max_speed_slider,
                value=clamped_default_speed,
                step=max(0.1, round(max_speed_slider / 200.0, 1)),
                key="target_speed_slider",
            )
        else:
            target_val = st.slider(
                "Target Output Speed [RPM]",
                min_value=0.0,
                max_value=max_rpm_slider,
                value=clamped_default_rpm,
                step=max(0.5, round(max_rpm_slider / 200.0, 1)),
                key="target_rpm_slider",
            )
        st.session_state.target_val = target_val
    else:
        target_val = clamped_default_speed if last_is_spindle else clamped_default_rpm

    st.divider()
    st.markdown("**Transmission Stages**")
    st.caption("Format: **Driving Teeth** (Input) : **Driven Teeth** (Output) or **Spindle Pitch** [mm/rev]")

    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        st.button("+ Add Stage", on_click=add_stage, use_container_width=True)
    with btn_col2:
        st.button(
            "- Remove",
            on_click=remove_stage,
            disabled=(len(st.session_state.stages) <= 1),
            use_container_width=True,
        )

    reductor_names = list(REDUCTOR_TYPES.keys())
    with st.container(height=280):
        for idx, stage in enumerate(st.session_state.stages):
            current_red = stage.get("reductor", DEFAULT_REDUCTOR)
            red_idx = reductor_names.index(current_red) if current_red in reductor_names else 0
            stage_is_spindle = is_spindle_reductor(current_red)
            expander_label = (
                f"Stage {idx + 1} ({stage.get('pitch_mm', 4.0):.1f} mm/rev) • {current_red.split()[0]}"
                if stage_is_spindle
                else f"Stage {idx + 1} ({stage['driving']}:{stage['driven']}) • {current_red.split()[0]}"
            )
            with st.expander(expander_label, expanded=(idx == 0)):
                selected_reductor = st.selectbox(
                    "Reductor",
                    options=reductor_names,
                    index=red_idx,
                    key=f"red_{idx}",
                )
                red_info = REDUCTOR_TYPES[selected_reductor]

                if selected_reductor != current_red:
                    default_eff = float(red_info["low_eff"])
                    st.session_state.stages[idx]["efficiency_pct"] = default_eff
                    st.session_state[f"eff_{idx}"] = default_eff

                current_eff = float(
                    st.session_state.stages[idx].get("efficiency_pct", red_info["low_eff"])
                )
                stage_eff_input = st.number_input(
                    f"Efficiency [%] (typical: {red_info['range_label']})",
                    min_value=1.0,
                    max_value=100.0,
                    value=max(1.0, min(100.0, current_eff)),
                    step=1.0,
                    format="%.1f",
                    key=f"eff_{idx}",
                )

                if is_spindle_reductor(selected_reductor):
                    pitch_mm = st.number_input(
                        "Lead Screw Pitch [mm/rev]",
                        min_value=0.1,
                        max_value=200.0,
                        value=float(stage.get("pitch_mm", 4.0)),
                        step=0.5,
                        format="%.2f",
                        key=f"pitch_{idx}",
                    )
                    driving = int(stage["driving"])
                    driven = int(stage["driven"])
                else:
                    pitch_mm = float(stage.get("pitch_mm", 4.0))
                    c1, c2 = st.columns(2)
                    with c1:
                        driving = st.number_input(
                            "Driving (In)",
                            min_value=1,
                            max_value=500,
                            value=int(stage["driving"]),
                            step=1,
                            key=f"drv_{idx}",
                        )
                    with c2:
                        driven = st.number_input(
                            "Driven (Out)",
                            min_value=1,
                            max_value=500,
                            value=int(stage["driven"]),
                            step=1,
                            key=f"drn_{idx}",
                        )

                st.session_state.stages[idx]["reductor"] = selected_reductor
                st.session_state.stages[idx]["efficiency_pct"] = float(stage_eff_input)
                st.session_state.stages[idx]["driving"] = driving
                st.session_state.stages[idx]["driven"] = driven
                st.session_state.stages[idx]["pitch_mm"] = float(pitch_mm)


# ==========================================
# 5. COMPOUND RATIO, FORCE & TORQUE CALCULATIONS
# ==========================================
in_free_rpm = motor_spec["free_rpm"]
in_stall_torque_nm = motor_spec["stall_torque_nm"] * num_motors
in_stall_current_a = motor_spec["stall_current_a"] * num_motors
in_free_current_a = motor_spec["free_current_a"] * num_motors
active_voltage_v = float(motor_spec.get("voltage_v", NOMINAL_VOLTAGE))

total_ratio = 1.0
total_efficiency = 1.0
stage_summaries = []

num_stages = len(st.session_state.stages)
final_is_spindle = is_spindle_reductor(st.session_state.stages[-1].get("reductor", DEFAULT_REDUCTOR))

for idx, stg in enumerate(st.session_state.stages):
    drv = stg["driving"]
    drn = stg["driven"]
    pitch_mm = float(stg.get("pitch_mm", 4.0))
    red_name = stg.get("reductor", DEFAULT_REDUCTOR)
    red_info = REDUCTOR_TYPES.get(red_name, REDUCTOR_TYPES[DEFAULT_REDUCTOR])
    stage_eff_pct = float(stg.get("efficiency_pct", red_info["low_eff"]))
    stage_eff = stage_eff_pct / 100.0
    stg_is_spindle = is_spindle_reductor(red_name)

    if stg_is_spindle:
        total_efficiency *= stage_eff
        stage_summaries.append(
            {
                "index": idx + 1,
                "driving": drv,
                "driven": drn,
                "pitch_mm": pitch_mm,
                "reductor": red_name,
                "efficiency_pct": stage_eff_pct,
                "ratio": None,
                "type": "Spindle",
                "is_overdrive": False,
                "is_spindle": True,
            }
        )
    else:
        ratio = drn / drv
        total_ratio *= ratio
        total_efficiency *= stage_eff

        if ratio > 1.0:
            ratio_type = "Reduction"
        elif ratio < 1.0:
            ratio_type = "Overdrive"
        else:
            ratio_type = "1:1 Direct"

        stage_summaries.append(
            {
                "index": idx + 1,
                "driving": drv,
                "driven": drn,
                "pitch_mm": pitch_mm,
                "reductor": red_name,
                "efficiency_pct": stage_eff_pct,
                "ratio": ratio,
                "type": ratio_type,
                "is_overdrive": ratio < 1.0,
                "is_spindle": False,
            }
        )

total_ratio_type = (
    "Reduction" if total_ratio > 1.0 else ("Overdrive" if total_ratio < 1.0 else "1:1 Direct")
)

if final_is_spindle:
    spindle_stage = st.session_state.stages[-1]
    spindle_pitch_mm = max(1e-3, float(spindle_stage.get("pitch_mm", 4.0)))
    spindle_pitch_m = spindle_pitch_mm / 1000.0
    spindle_eff = float(spindle_stage.get("efficiency_pct", REDUCTOR_TYPES[spindle_stage["reductor"]]["low_eff"])) / 100.0

    rpm_into_spindle = in_free_rpm / total_ratio
    torque_into_spindle_nm = in_stall_torque_nm * total_ratio * (total_efficiency / max(spindle_eff, 1e-9))

    out_max_speed_mms = (rpm_into_spindle / 60.0) * spindle_pitch_mm
    out_max_speed_mps = out_max_speed_mms / 1000.0
    out_stall_force_n = (2.0 * math.pi * torque_into_spindle_nm * spindle_eff) / spindle_pitch_m
    out_max_power_w = (out_stall_force_n * out_max_speed_mps) / 4.0

    def eval_at_output_speed(speed_mms: float):
        clamped_speed_mms = max(0.0, min(speed_mms, out_max_speed_mms))
        speed_frac = (clamped_speed_mms / out_max_speed_mms) if out_max_speed_mms > 0 else 0.0
        load_frac = 1.0 - speed_frac
        force_n = out_stall_force_n * load_frac
        power_w = force_n * (clamped_speed_mms / 1000.0)
        current_a = in_free_current_a + (in_stall_current_a - in_free_current_a) * load_frac
        elec_power_w = active_voltage_v * current_a
        eff_pct = max(0.0, min(100.0, (power_w / elec_power_w) * 100.0)) if elec_power_w > 0 else 0.0
        return clamped_speed_mms, force_n, power_w, eff_pct

    num_pts = 81
    peak_eff_pct = 0.0
    peak_eff_x = 0.0
    for i in range(num_pts):
        spd_i = out_max_speed_mms * i / (num_pts - 1)
        _, _, _, e_i = eval_at_output_speed(spd_i)
        if e_i > peak_eff_pct:
            peak_eff_pct = e_i
            peak_eff_x = spd_i
else:
    out_free_rpm = in_free_rpm / total_ratio
    out_stall_torque_nm = in_stall_torque_nm * total_ratio * total_efficiency
    out_omega_free = out_free_rpm * (2.0 * math.pi / 60.0)
    out_max_power_w = (out_stall_torque_nm * out_omega_free) / 4.0

    def eval_at_output_rpm(rpm: float):
        clamped_rpm = max(0.0, min(rpm, out_free_rpm))
        speed_frac = (clamped_rpm / out_free_rpm) if out_free_rpm > 0 else 0.0
        load_frac = 1.0 - speed_frac
        torque = out_stall_torque_nm * load_frac
        omega = clamped_rpm * (2.0 * math.pi / 60.0)
        power = torque * omega
        current_a = in_free_current_a + (in_stall_current_a - in_free_current_a) * load_frac
        elec_power_w = active_voltage_v * current_a
        eff_pct = max(0.0, min(100.0, (power / elec_power_w) * 100.0)) if elec_power_w > 0 else 0.0
        return clamped_rpm, torque, power, eff_pct

    num_pts = 81
    peak_eff_pct = 0.0
    peak_eff_x = 0.0
    for i in range(num_pts):
        rpm_i = out_free_rpm * i / (num_pts - 1)
        _, _, _, e_i = eval_at_output_rpm(rpm_i)
        if e_i > peak_eff_pct:
            peak_eff_pct = e_i
            peak_eff_x = rpm_i


# ==========================================
# 6. LEFT -> MIDDLE -> RIGHT FIXED VIEWPORT
# ==========================================
st.subheader("Gear Ratio Calculator")

col_left, col_mid, col_right = st.columns([1.0, 1.2, 1.0], gap="medium")

# ---------- LEFT: INCOMING VALUES ----------
with col_left:
    st.markdown(
        f"""
        <div class="ghost-panel">
            <div class="panel-header">Input • Motor Stage</div>
            <div class="panel-title">Incoming ({num_motors}× Motor)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(f"**{selected_motor_name}** ({active_voltage_v:.1f}V)")
    l_row1_c1, l_row1_c2 = st.columns(2)
    l_row1_c1.metric("Starting Stall Torque", f"{in_stall_torque_nm:.3f} Nm")
    l_row1_c2.metric("Total Stall Current", f"{in_stall_current_a:.1f} A")

    l_row2_c1, l_row2_c2 = st.columns(2)
    l_row2_c1.metric("Incoming Free Speed", f"{in_free_rpm:,.0f} RPM")
    l_row2_c2.metric("Total Free Current", f"{in_free_current_a:.2f} A")

# ---------- MIDDLE: COMPACT TRANSMISSION RATIOS ----------
with col_mid:
    rows_html = []
    for stg in stage_summaries:
        if stg["is_spindle"]:
            detail_html = f'<span class="stage-teeth">Pitch {stg["pitch_mm"]:.2f} mm/rev</span>'
            badge_html = '<span class="stage-badge stage-badge-od">Spindle</span>'
        else:
            detail_html = (
                f'<span class="stage-teeth">{stg["driving"]}T <span class="stage-arrow">→</span> {stg["driven"]}T</span>'
            )
            badge_cls = "stage-badge stage-badge-od" if stg["is_overdrive"] else "stage-badge"
            badge_html = f'<span class="{badge_cls}">{stg["ratio"]:.2f} : 1 ({stg["type"]})</span>'

        rows_html.append(
            f'<div class="stage-compact">'
            f'<div class="stage-left">'
            f'<span class="stage-tag">S{stg["index"]}</span>'
            f'{detail_html}'
            f'<span class="stage-red">{stg["reductor"]} ({stg["efficiency_pct"]:.0f}%)</span>'
            f'</div>'
            f'{badge_html}'
            f'</div>'
        )

    st.markdown(
        f"""
        <div class="ghost-panel">
            <div class="panel-header">Transmission • {num_stages} Stage{"s" if num_stages != 1 else ""}</div>
            <div class="panel-title">Gear Ratios</div>
            <div class="stages-list">
                {''.join(rows_html)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m1, m2 = st.columns(2)
    m1.metric(f"Gear Ratio ({total_ratio_type})", f"{total_ratio:.2f} : 1")
    m2.metric("Efficiency", f"{total_efficiency * 100.0:.1f}%")

# ---------- RIGHT: OUTCOMING VALUES ----------
with col_right:
    st.markdown(
        """
        <div class="ghost-panel">
            <div class="panel-header">Output • Final Stage</div>
            <div class="panel-title">Outcoming Values</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(f"After **{num_stages}** transmission stage{'s' if num_stages != 1 else ''}")
    r_row1_c1, r_row1_c2 = st.columns(2)
    r_row2_c1, r_row2_c2 = st.columns(2)

    if final_is_spindle:
        r_row1_c1.metric("Output Axial Force", f"{out_stall_force_n:,.1f} N")
        r_row1_c2.metric("Peak Mechanical Power", f"{out_max_power_w:.1f} W")
        r_row2_c1.metric("Output Linear Speed", f"{out_max_speed_mms:,.1f} mm/s")
        r_row2_c2.metric("Max Current Draw (Stall)", f"{in_stall_current_a:.1f} A")
    else:
        r_row1_c1.metric(
            "Output Stall Torque",
            f"{out_stall_torque_nm:.3f} Nm",
            delta=f"{out_stall_torque_nm - in_stall_torque_nm:+.3f} Nm",
        )
        r_row1_c2.metric("Peak Mechanical Power", f"{out_max_power_w:.1f} W")
        r_row2_c1.metric(
            "Output Free Speed",
            f"{out_free_rpm:,.1f} RPM",
            delta=f"{out_free_rpm - in_free_rpm:+,.1f} RPM",
        )
        r_row2_c2.metric("Max Current Draw (Stall)", f"{in_stall_current_a:.1f} A")


# ==========================================
# 7. OUTPUT MOTOR PERFORMANCE CURVE
# ==========================================
svg_w, svg_h = 1000, 420
pad_l, pad_r, pad_t, pad_b = 58, 62, 16, 26
plot_w = svg_w - pad_l - pad_r
plot_h = svg_h - pad_t - pad_b

torque_pts = []
power_pts = []
eff_pts = []

if final_is_spindle:
    max_load = max(out_stall_force_n, 1e-6)
    max_p = max(out_max_power_w, 1e-6)
    max_x = max(out_max_speed_mms, 1e-6)

    for i in range(num_pts):
        spd_i = out_max_speed_mms * i / (num_pts - 1)
        _, f_i, p_i, e_i = eval_at_output_speed(spd_i)
        x = pad_l + (spd_i / max_x) * plot_w
        y_l = pad_t + (1.0 - f_i / max_load) * plot_h
        y_p = pad_t + (1.0 - p_i / max_p) * plot_h
        y_e = pad_t + (1.0 - e_i / 100.0) * plot_h
        torque_pts.append(f"{x:.1f},{y_l:.1f}")
        power_pts.append(f"{x:.1f},{y_p:.1f}")
        eff_pts.append(f"{x:.1f},{y_e:.1f}")

    t_spd, t_force, t_power, t_eff = eval_at_output_speed(target_val)
    tgt_x = pad_l + (t_spd / max_x) * plot_w
    tgt_y_l = pad_t + (1.0 - t_force / max_load) * plot_h
    tgt_y_p = pad_t + (1.0 - t_power / max_p) * plot_h
    tgt_y_e = pad_t + (1.0 - t_eff / 100.0) * plot_h

    curve_heading = "Output Spindle Curve (Axial Force, Mechanical Power &amp; Efficiency vs. Linear Speed)"
    load_legend_label = f"Force ({out_stall_force_n:,.1f} N)"
    load_top_label = f"{out_stall_force_n:,.0f}N"
    x_mid_label = f"{out_max_speed_mms * 0.5:,.1f} mm/s"
    x_max_label = f"{out_max_speed_mms:,.1f} mm/s"
    peak_eff_x_label = f"{peak_eff_x:,.1f} mm/s"
    target_readout_text = f"Target @ {t_spd:,.1f} mm/s: {t_force:,.1f} N • {t_power:.1f} W • {t_eff:.1f}% eff"
else:
    max_load = max(out_stall_torque_nm, 1e-6)
    max_p = max(out_max_power_w, 1e-6)
    max_x = max(out_free_rpm, 1e-6)

    for i in range(num_pts):
        rpm_i = out_free_rpm * i / (num_pts - 1)
        _, t_i, p_i, e_i = eval_at_output_rpm(rpm_i)
        x = pad_l + (rpm_i / max_x) * plot_w
        y_l = pad_t + (1.0 - t_i / max_load) * plot_h
        y_p = pad_t + (1.0 - p_i / max_p) * plot_h
        y_e = pad_t + (1.0 - e_i / 100.0) * plot_h
        torque_pts.append(f"{x:.1f},{y_l:.1f}")
        power_pts.append(f"{x:.1f},{y_p:.1f}")
        eff_pts.append(f"{x:.1f},{y_e:.1f}")

    t_rpm, t_torque, t_power, t_eff = eval_at_output_rpm(target_val)
    tgt_x = pad_l + (t_rpm / max_x) * plot_w
    tgt_y_l = pad_t + (1.0 - t_torque / max_load) * plot_h
    tgt_y_p = pad_t + (1.0 - t_power / max_p) * plot_h
    tgt_y_e = pad_t + (1.0 - t_eff / 100.0) * plot_h

    curve_heading = "Output Shaft Curve (Torque, Mechanical Power &amp; Efficiency vs. Speed)"
    load_legend_label = f"Torque ({out_stall_torque_nm:.3f} Nm)"
    load_top_label = f"{out_stall_torque_nm:.2f}Nm"
    x_mid_label = f"{out_free_rpm * 0.5:,.0f} RPM"
    x_max_label = f"{out_free_rpm:,.0f} RPM"
    peak_eff_x_label = f"{peak_eff_x:,.0f} RPM"
    target_readout_text = f"Target @ {t_rpm:,.1f} RPM: {t_torque:.3f} Nm • {t_power:.1f} W • {t_eff:.1f}% eff"

peak_x = pad_l + 0.5 * plot_w
peak_y = pad_t + (1.0 - (out_max_power_w / max_p)) * plot_h

target_marker_svg = ""
target_readout_html = ""
target_legend_html = ""
if show_target:
    target_marker_svg = (
        f'<line x1="{tgt_x:.1f}" y1="{pad_t}" x2="{tgt_x:.1f}" y2="{pad_t + plot_h}" '
        f'stroke="rgba(245,158,11,0.55)" stroke-dasharray="4,3" stroke-width="1.4"/>'
        f'<circle cx="{tgt_x:.1f}" cy="{tgt_y_l:.1f}" r="4.5" fill="#FFFFFF" stroke="#F59E0B" stroke-width="2"/>'
        f'<circle cx="{tgt_x:.1f}" cy="{tgt_y_p:.1f}" r="4.5" fill="#9CA3AF" stroke="#F59E0B" stroke-width="2"/>'
        f'<circle cx="{tgt_x:.1f}" cy="{tgt_y_e:.1f}" r="4.5" fill="#60A5FA" stroke="#F59E0B" stroke-width="2"/>'
    )
    target_readout_html = (
        f'<span class="curve-target-readout">'
        f'{target_readout_text}'
        f'</span>'
    )
    target_legend_html = '<span class="legend-item"><span class="legend-swatch-target"></span>Target</span>'

eff_pts_str = " ".join(eff_pts)
power_pts_str = " ".join(power_pts)
torque_pts_str = " ".join(torque_pts)

curve_html = (
    '<div class="curve-panel">'
    '<div class="curve-top-bar">'
    f'<span class="curve-title">{curve_heading}</span>'
    f"{target_readout_html}"
    '<div class="curve-legend">'
    f'<span class="legend-item"><span class="legend-swatch-torque"></span>{load_legend_label}</span>'
    f'<span class="legend-item"><span class="legend-swatch-power"></span>Power ({out_max_power_w:.1f} W max)</span>'
    f'<span class="legend-item"><span class="legend-swatch-eff"></span>Efficiency ({peak_eff_pct:.1f}% peak @ {peak_eff_x_label})</span>'
    f"{target_legend_html}"
    "</div>"
    "</div>"
    f'<svg viewBox="0 0 {svg_w} {svg_h}" width="100%" height="420" xmlns="http://www.w3.org/2000/svg">'
    f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>'
    f'<line x1="{pad_l + plot_w}" y1="{pad_t}" x2="{pad_l + plot_w}" y2="{pad_t + plot_h}" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>'
    f'<line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{pad_l + plot_w}" y2="{pad_t + plot_h}" stroke="rgba(255,255,255,0.28)" stroke-width="1"/>'
    f'<line x1="{peak_x:.1f}" y1="{peak_y:.1f}" x2="{peak_x:.1f}" y2="{pad_t + plot_h}" stroke="rgba(255,255,255,0.16)" stroke-dasharray="3,3" stroke-width="1"/>'
    f'<polyline fill="none" stroke="#60A5FA" stroke-dasharray="5,3" stroke-width="1.8" points="{eff_pts_str}"/>'
    f'<polyline fill="none" stroke="#9CA3AF" stroke-width="2.2" points="{power_pts_str}"/>'
    f'<polyline fill="none" stroke="#FFFFFF" stroke-width="2.4" points="{torque_pts_str}"/>'
    f'<circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="4" fill="#FFFFFF"/>'
    f"{target_marker_svg}"
    f'<text x="{pad_l - 6}" y="{pad_t + 10}" text-anchor="end" fill="rgba(255,255,255,0.65)" font-size="11">{load_top_label}</text>'
    f'<text x="{pad_l - 6}" y="{pad_t + plot_h}" text-anchor="end" fill="rgba(255,255,255,0.5)" font-size="11">0</text>'
    f'<text x="{pad_l + plot_w + 6}" y="{pad_t + 10}" text-anchor="start" fill="#60A5FA" font-size="11">100%</text>'
    f'<text x="{pad_l + plot_w + 6}" y="{pad_t + 24}" text-anchor="start" fill="rgba(255,255,255,0.55)" font-size="10">{out_max_power_w:.1f}W</text>'
    f'<text x="{pad_l + plot_w + 6}" y="{pad_t + plot_h}" text-anchor="start" fill="rgba(255,255,255,0.5)" font-size="11">0</text>'
    f'<text x="{pad_l}" y="{svg_h - 6}" text-anchor="start" fill="rgba(255,255,255,0.6)" font-size="11">0</text>'
    f'<text x="{peak_x:.1f}" y="{svg_h - 6}" text-anchor="middle" fill="rgba(255,255,255,0.6)" font-size="11">{x_mid_label}</text>'
    f'<text x="{pad_l + plot_w}" y="{svg_h - 6}" text-anchor="end" fill="rgba(255,255,255,0.6)" font-size="11">{x_max_label}</text>'
    "</svg>"
    "</div>"
)

st.markdown(curve_html, unsafe_allow_html=True)