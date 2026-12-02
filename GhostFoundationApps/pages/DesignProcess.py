import json
import streamlit as st
from branding import require_login

require_login("GhostApps.py")

st.markdown(
    """
    <style>
    /* Keep entire page non-scrollable and locked to viewport */
    html, body,
    [data-testid="stAppViewContainer"],
    section[data-testid="stMain"],
    .block-container {
        overflow: hidden !important;
        height: 100vh !important;
        max-height: 100vh !important;
    }

    /* Keep Streamlit header transparent so Deploy stays visible */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Trim padding so the graph gets maximum height and reaches top/bottom edges */
    .block-container {
        padding-top: 0rem !important;
        padding-bottom: 0rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    /* Make iframe fill the non-scrollable viewport */
    [data-testid="stIFrame"],
    [data-testid="stIFrame"] > iframe {
        display: block !important;
        width: 100% !important;
        height: 100vh !important;
        max-height: 100vh !important;
    }

    /* Make title compact if you keep one above the graph */
    h1 {
        margin-bottom: 0.35rem !important;
        font-size: 1.6rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# SIDEBAR NAVIGATION & GUIDE
# ==========================================
with st.sidebar:
    st.markdown("**Interactive Diagram Guide:**")
    st.caption(
        "• **Hover** over any phase or iteration loop for a quick summary.\n\n"
        "• **Click** any node to open a pop-up window with full activities and deliverables."
    )

# ==========================================
# PROCESS NODES & LOOP DATA
# ==========================================
NODES = [
    {
        "id": "launch",
        "phase": "PHASE 1 • KICKOFF",
        "title": "Game Video Launch",
        "short": "Watch the season reveal, read the game manual, and capture initial field geometry & scoring rules.",
        "desc": "The season starts at kickoff. The entire team watches the game reveal together, dissects the official manual, and documents exact field dimensions, scoring values, and penalty boundaries.",
        "activities": [
            "Watch official game animation and field walkthrough",
            "Extract exact field and target dimensions into CAD reference",
            "Flag critical robot size, weight, and extension rules",
        ],
        "outputs": [
            "Annotated Game Manual & Rule Summary",
            "Master Field Reference Dimensions",
            "Initial Kickoff Brainstorm Notes",
        ],
        "next": "Game Analysis",
    },
    {
        "id": "analysis",
        "phase": "PHASE 1 • DECONSTRUCTION",
        "title": "Game Analysis",
        "short": "Break down point ceilings, cycle bottlenecks, and autonomous vs. endgame scoring leverage.",
        "desc": "We model the match economy mathematically to determine where points are actually won or lost, separating high-leverage scoring paths from low-return traps.",
        "activities": [
            "Calculate maximum theoretical points per match phase",
            "Analyze field traffic patterns and defensive choke points",
            "Benchmark realistic cycle times for scoring and traversal",
        ],
        "outputs": [
            "Match Point Economy Breakdown",
            "Cycle-Time Sensitivity Model",
            "Parallel Split: Strategy & Free Prototyping",
        ],
        "next": "Strategy & Prototyping (Free)",
    },
    {
        "id": "strategy",
        "phase": "PHASE 2A • PLANNING",
        "title": "Strategy",
        "short": "Define our match archetype, priority scoring sequence, and role within an alliance.",
        "desc": "Using the Game Analysis math, we commit to a clear robot identity—deciding which tasks we will dominate and which tasks we intentionally leave out to keep the robot simple and fast.",
        "activities": [
            "Define Auto, Teleop, and Endgame match scripts",
            "Prioritize capabilities into Must-Have vs. Won't-Do",
            "Align drivetrain speed and intake capacity with match plan",
        ],
        "outputs": [
            "Season Match Strategy Brief",
            "Prioritized Capability Tier List",
            "Target Match Score & Cycle Goals",
        ],
        "next": "Requirements",
    },
    {
        "id": "requirements",
        "phase": "PHASE 2A • SPECIFICATION",
        "title": "Requirements",
        "short": "Translate match strategy into hard engineering numbers: cycle times, capacities, and envelopes.",
        "desc": "Qualitative strategy becomes quantitative engineering constraints. Every subsystem receives measurable targets before detailed CAD begins.",
        "activities": [
            "Set exact target milliseconds for intake, indexing, and shot recovery",
            "Allocate weight, battery, and volume budgets per subsystem",
            "Define worst-case field tolerance and reliability thresholds",
        ],
        "outputs": [
            "Quantitative Robot Requirements Matrix",
            "Subsystem Weight & Space Budgets",
            "Pass/Fail Benchmark Criteria",
        ],
        "next": "Prototyping (Strategy)",
    },
    {
        "id": "proto_free",
        "phase": "PHASE 2B • EXPLORATION",
        "title": "Prototyping (Free)",
        "short": "Rapid, unconstrained hands-on experiments to discover how gamepieces actually behave.",
        "desc": "In parallel with Strategy, builders test wild ideas using wood, 3D prints, and shop scrap—focusing purely on physical intuition and gamepiece physics without over-constraining early creativity.",
        "activities": [
            "Build fast, low-cost test rigs for intakes and launchers",
            "Test different wheel durometers, compressions, and geometries",
            "Discover unexpected gamepiece behaviors early",
        ],
        "outputs": [
            "Working Proof-of-Concept Test Rigs",
            "Empirical Friction & Compression Observations",
            "Eliminated Dead-End Concepts",
        ],
        "next": "Prototyping (Strategy)",
    },
    {
        "id": "proto_strategy",
        "phase": "PHASE 3 • CONVERGENCE",
        "title": "Prototyping (Strategy)",
        "short": "Refine promising prototypes against our exact Requirements and cycle-time targets.",
        "desc": "Here the two parallel branches merge. Prototypes are modified and instrumented to prove they can actually meet the quantitative Requirements (e.g., shooting a 4-ball salvo within target milliseconds, intaking from any orientation).",
        "activities": [
            "Adapt top prototypes to match robot packaging envelopes",
            "Measure throughput, jams, recovery time, and repeatability",
            "Test subsystem handoffs (Intake -> Feeder -> Shooter)",
        ],
        "outputs": [
            "Validated subsystem performance metrics",
            "Known motor, gear ratio, and geometry parameters",
            "Ready for Concept Choice",
        ],
        "next": "Concept Choice",
    },
    {
        "id": "concept",
        "phase": "PHASE 3 • ARCHITECTURE",
        "title": "Concept Choice",
        "short": "Lock in the winning subsystem architectures and freeze full-robot packaging layout.",
        "desc": "We evaluate validated prototypes using weighted trade studies and lock in the final mechanical architecture so CAD, electrical, and software can execute in parallel.",
        "activities": [
            "Score candidate mechanisms on reliability, speed, and serviceability",
            "Finalize 2D/3D master packaging skeleton and pivot points",
            "Conduct team-wide architecture sign-off",
        ],
        "outputs": [
            "Locked Robot Architecture & Subsystem Selection",
            "Master Skeleton Geometry & Datum Planes",
            "Entry into Iterative Engineering Loop",
        ],
        "next": "Design (Iterative Loop)",
    },
    {
        "id": "design",
        "phase": "ITERATIVE LOOP • STEP 1",
        "title": "Design",
        "short": "Detailed parametric CAD, gearboxes, sensor mounts, and electronics packaging.",
        "desc": "Full top-down CAD modeling of every bracket, shaft, gearbox, and wire path—incorporating exact dimensions proven during Prototyping (Strategy).",
        "activities": [
            "Model parametric assemblies with standardized fasteners and bearings",
            "Run full-motion interference and service-access checks",
            "Generate DXF, STEP, and 3D-print manufacturing packets",
        ],
        "outputs": [
            "Released Production CAD & BOM",
            "CAM & 3D-Print Fabrication Files",
            "Feeds into Manufacturing (and sub-loop with Verify)",
        ],
        "next": "Manufacturing",
    },
    {
        "id": "manufacturing",
        "phase": "ITERATIVE LOOP • STEP 2",
        "title": "Manufacturing",
        "short": "CNC routing, 3D printing, lathe/mill machining, and COTS part preparation.",
        "desc": "Released CAD packets are fabricated in-house and prepped with strict tolerance checks so parts bolt together cleanly without rework.",
        "activities": [
            "CNC machine structural plates and polycarbonate panels",
            "3D print custom rollers, shrouds, and sensor mounts",
            "Cut, face, and tap shafts, spacers, and extrusion",
        ],
        "outputs": [
            "Completed Part Kits per Subsystem",
            "Inspected Critical Tolerances & Bore Fits",
            "Spare Parts Inventory",
        ],
        "next": "Build",
    },
    {
        "id": "build",
        "phase": "ITERATIVE LOOP • STEP 3",
        "title": "Build",
        "short": "Sub-assembly integration, drivetrain assembly, and clean CAN/power wiring.",
        "desc": "Manufactured parts come together into sub-assemblies, get bench-tested for smooth mechanical motion, and integrate onto the chassis with labeled wiring.",
        "activities": [
            "Assemble gearboxes, intakes, and turrets with threadlocker",
            "Route CAN bus, power distribution, and sensor harnesses",
            "Verify frame squareness, weight, and center of gravity",
        ],
        "outputs": [
            "Integrated, Competition-Ready Physical Robot",
            "CAN ID & Port Wiring Map",
            "Passed Electrical & Mechanical Safety Check",
        ],
        "next": "Program",
    },
    {
        "id": "program",
        "phase": "ITERATIVE LOOP • STEP 4",
        "title": "Program",
        "short": "Closed-loop motor control, odometry, vision pose estimation, and automated routines.",
        "desc": "Software brings the hardware to life—implementing PID/feedforward loops, trajectory calculators, camera localization, and driver-assist automation.",
        "activities": [
            "Characterize drivetrains, flywheels, and hood actuators",
            "Implement vision pose estimation and auto-aiming pipelines",
            "Build multi-piece autonomous routines and state machines",
        ],
        "outputs": [
            "Tuned Closed-Loop Subsystem Controllers",
            "Automated Scoring & Autonomous Routines",
            "Feeds into Test (and sub-loop with Test)",
        ],
        "next": "Test",
    },
    {
        "id": "test",
        "phase": "ITERATIVE LOOP • STEP 5",
        "title": "Test",
        "short": "On-field stress testing, driver practice, cycle timing, and fault logging.",
        "desc": "We push the robot under realistic match speeds and edge cases to uncover mechanical wear, software bugs, or cycle bottlenecks before competition.",
        "activities": [
            "Run timed full-match simulations and rapid cycle drills",
            "Log telemetry for shot accuracy, current spikes, and recovery",
            "Stress-test failure recovery and pit turnaround procedures",
        ],
        "outputs": [
            "Empirical Cycle-Time & Accuracy Telemetry",
            "Prioritized Bug & Mechanical Wear Log",
            "Feedback into Program & Verify",
        ],
        "next": "Verify",
    },
    {
        "id": "verify",
        "phase": "ITERATIVE LOOP • STEP 6",
        "title": "Verify",
        "short": "Audit real-world performance against our original Requirements and trigger next loop revisions.",
        "desc": "We compare measured Test telemetry directly against the Requirements defined in Phase 2A. Any gap feeds straight back into Design for the next iteration.",
        "activities": [
            "Verify every Requirement metric (cycle time, accuracy, weight)",
            "Approve competition readiness or scope V2 CAD upgrades",
            "Close the loop back into Design for continuous improvement",
        ],
        "outputs": [
            "Signed-Off Requirements Verification Checklist",
            "Targeted V2 Design Revision Scope",
            "Feeds back into Design",
        ],
        "next": "Design",
    },
    {
        "id": "loop_design_verify",
        "phase": "INNER ITERATION SUB-LOOP",
        "title": "Design ↔ Verify Iteration",
        "short": "Rapid engineering refinement between CAD updates and requirement verification.",
        "desc": "When Verify uncovers a packaging interference, tolerance stack-up, or performance gap against Requirements, we execute a tight Design ↔ Verify sub-loop before committing to full manufacturing.",
        "activities": [
            "Compare measured geometry & performance against Requirements",
            "Update parametric CAD tolerances, clearances, and kinematics",
            "Re-verify interference and weight budgets prior to release",
        ],
        "outputs": [
            "Verified CAD Revision",
            "Updated Tolerance & Clearance Sign-Off",
            "Reduced Manufacturing Rework",
        ],
        "next": "Manufacturing",
    },
    {
        "id": "loop_program_test",
        "phase": "INNER ITERATION SUB-LOOP",
        "title": "Program ↔ Test Iteration",
        "short": "High-frequency tuning loop between control code, vision parameters, and on-field testing.",
        "desc": "Software tuning happens at high speed on the practice field—iterating PID gains, shooter lookup tables, and autonomous paths directly from live Test telemetry.",
        "activities": [
            "Adjust feedforward, PID, and trajectory lookup tables",
            "Re-test shot consistency and auto path accuracy immediately",
            "Log edge-case sensor noise and recovery behaviors",
        ],
        "outputs": [
            "Competition-Tuned Constants & Lookup Tables",
            "Validated Autonomous Paths",
            "Ready for Full-System Verify",
        ],
        "next": "Verify",
    },
]

nodes_json = json.dumps(NODES)

html_diagram = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    width: 100%;
    height: 100%;
    background: transparent;
    overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #FFFFFF;
  }}
  #stage {{
    position: relative;
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: transparent;
    overflow: visible;
  }}

  /* Full-bleed vertical lines synced to viewport edges */
  .edge-line-bottom {{
    position: fixed;
    bottom: 0;
    width: 2px;
    background: rgba(255, 255, 255, 0.62);
    pointer-events: none;
    z-index: 2;
  }}
  .edge-line-top {{
    position: fixed;
    top: 0;
    width: 2px;
    background: rgba(255, 255, 255, 0.62);
    pointer-events: none;
    z-index: 2;
  }}

  svg#flowchart {{
    position: relative;
    z-index: 3;
    width: 100%;
    height: 100%;
    max-width: 100%;
    max-height: 100%;
    user-select: none;
  }}

  /* Interactive Node Groups */
  .node-group {{
    cursor: pointer;
    transition: filter 0.18s ease, transform 0.18s ease;
  }}
  .node-group:hover {{
    filter: drop-shadow(0 0 8px rgba(255, 255, 255, 0.65));
  }}
  .node-label {{
    font-size: 14.5px;
    font-weight: 700;
    fill: #FFFFFF;
    letter-spacing: -0.01em;
  }}
  .section-tag {{
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.12em;
    fill: rgba(255, 255, 255, 0.42);
  }}

  /* Sub-loop interactive rings */
  .subloop-group {{
    cursor: pointer;
    transition: filter 0.18s ease;
  }}
  .subloop-group:hover {{
    filter: drop-shadow(0 0 8px rgba(255, 255, 255, 0.75));
  }}

  /* Floating Hover Tooltip */
  #hover-card {{
    position: fixed;
    display: none;
    width: 310px;
    background: rgba(14, 14, 14, 0.96);
    border: 1px solid rgba(255, 255, 255, 0.28);
    border-radius: 12px;
    padding: 14px 16px;
    pointer-events: none;
    z-index: 50;
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.75);
    backdrop-filter: blur(8px);
  }}
  #hover-phase {{
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: rgba(255, 255, 255, 0.55);
    margin-bottom: 4px;
    text-transform: uppercase;
  }}
  #hover-title {{
    font-size: 15px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 6px;
  }}
  #hover-desc {{
    font-size: 12.5px;
    line-height: 1.45;
    color: rgba(255, 255, 255, 0.82);
    margin-bottom: 8px;
  }}
  #hover-cta {{
    font-size: 11px;
    font-weight: 600;
    color: #FFFFFF;
  }}

  /* Modal Overlay */
  #modal-backdrop {{
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.72);
    backdrop-filter: blur(4px);
    display: none;
    align-items: flex-start !important;
    justify-content: center;
    z-index: 100;
    padding: 24px 20px 20px 20px;
  }}
  #modal-card {{
    width: 100%;
    max-width: 680px;
    margin-top: 175px;
    transform: translateY(-40px);
    background: #111111;
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 16px;
    padding: 26px 28px 22px 28px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.88);
    position: relative;
  }}
  #modal-close {{
    position: absolute;
    top: 20px;
    right: 20px;
    width: 32px;
    height: 32px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: #FFFFFF;
    font-size: 16px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  #modal-close:hover {{
    background: rgba(255, 255, 255, 0.16);
  }}
  #modal-badge {{
    display: inline-block;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.22);
    color: rgba(255, 255, 255, 0.88);
    margin-bottom: 12px;
  }}
  #modal-title {{
    font-size: 24px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 10px;
  }}
  #modal-desc {{
    font-size: 14px;
    line-height: 1.55;
    color: rgba(255, 255, 255, 0.82);
    margin-bottom: 18px;
  }}
  .modal-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin-bottom: 18px;
  }}
  .modal-box {{
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 12px;
    padding: 14px 16px;
  }}
  .modal-box h4 {{
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: rgba(255, 255, 255, 0.92);
    margin-bottom: 10px;
  }}
  .modal-box ul {{
    padding-left: 16px;
    font-size: 13px;
    line-height: 1.5;
    color: rgba(255, 255, 255, 0.84);
  }}
  .modal-box li {{
    margin-bottom: 6px;
  }}
  .modal-footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 12px;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
    font-size: 12px;
    color: rgba(255, 255, 255, 0.55);
  }}
</style>
</head>
<body>
<div id="stage">
  <div id="line-concept-bottom" class="edge-line-bottom"></div>
  <div id="line-loop-top" class="edge-line-top"></div>

  <svg id="flowchart" viewBox="0 0 1280 540" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="arrow" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
        <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="rgba(255, 255, 255, 0.72)" />
      </marker>
    </defs>

    <!-- Section Headers shifted left to clear the vertical lines -->
    <text x="115" y="24" text-anchor="middle" class="section-tag">DISCOVERY &amp; ARCHITECTURE</text>
    <text x="720" y="24" text-anchor="middle" class="section-tag">ITERATIVE EXECUTION LOOP</text>
    <line x1="565" y1="-100" x2="565" y2="512" stroke="rgba(255, 255, 255, 0.12)" stroke-dasharray="4,5" stroke-width="1.2" />

    <!-- ========================================== -->
    <!-- CONNECTOR ARROWS (LEFT SIDE + TOP ENTRY)   -->
    <!-- ========================================== -->
    <g stroke="rgba(255, 255, 255, 0.62)" stroke-width="2" fill="none">
      <!-- Game Video Launch -> Game Analysis -->
      <line x1="295" y1="68" x2="295" y2="96" marker-end="url(#arrow)" />

      <!-- Game Analysis -> Strategy (left branch) -->
      <path d="M 227 118 L 155 118 L 155 146" marker-end="url(#arrow)" />

      <!-- Game Analysis -> Prototyping (Free) (right branch) -->
      <path d="M 363 118 L 455 118 L 455 146" marker-end="url(#arrow)" />

      <!-- Strategy -> Requirements -->
      <line x1="155" y1="184" x2="155" y2="216" marker-end="url(#arrow)" />

      <!-- Requirements -> Prototyping (Strategy) -->
      <path d="M 155 258 L 155 316 L 210 316" marker-end="url(#arrow)" />

      <!-- Prototyping (Free) -> Prototyping (Strategy) -->
      <path d="M 455 184 L 455 316 L 392 316" marker-end="url(#arrow)" />

      <!-- Prototyping (Strategy) -> Concept Choice -->
      <line x1="295" y1="338" x2="295" y2="376" marker-end="url(#arrow)" />

      <!-- Short arrow stub ending cleanly above the top of the circle -->
      <line x1="955" y1="44" x2="955" y2="52" marker-end="url(#arrow)" />
    </g>

    <!-- ========================================== -->
    <!-- MAIN ITERATIVE CIRCLE (MIDPOINT AT y=205)  -->
    <!-- ========================================== -->
    <g>
      <circle cx="955" cy="205" r="145" fill="none" stroke="rgba(255, 255, 255, 0.35)" stroke-width="2.2" />
      <!-- Cardinal clockwise directional arrowheads on main ring -->
      <polygon points="966,60.3 956,55.5 956,66.5" fill="rgba(255, 255, 255, 0.78)" />
      <polygon points="1100,211 1094.5,201 1105.5,201" fill="rgba(255, 255, 255, 0.78)" />
      <polygon points="949,350 959,344.5 959,355.5" fill="rgba(255, 255, 255, 0.78)" />
      <polygon points="810,199 804.5,209 815.5,209" fill="rgba(255, 255, 255, 0.78)" />
    </g>

    <!-- ========================================== -->
    <!-- TWO INNER ITERATION RINGS                  -->
    <!-- ========================================== -->
    <!-- Top-Right Sub-loop (Design <-> Verify) -->
    <g class="subloop-group" data-node="loop_design_verify">
      <circle cx="1064" cy="115" r="30" fill="rgba(255,255,255,0.01)" stroke="rgba(255, 255, 255, 0.85)" stroke-width="2" />
      <polygon points="0,-5 10,0 0,5" fill="#FFFFFF" transform="translate(1041.0, 134.3) rotate(-130)" />
    </g>

    <!-- Bottom-Left Sub-loop (Program <-> Test) -->
    <g class="subloop-group" data-node="loop_program_test">
      <circle cx="846" cy="295" r="30" fill="rgba(255,255,255,0.01)" stroke="rgba(255, 255, 255, 0.85)" stroke-width="2" />
      <polygon points="0,-5 10,0 0,5" fill="#FFFFFF" transform="translate(869.0, 275.7) rotate(50)" />
    </g>

    <!-- ========================================== -->
    <!-- LEFT BRANCHING & ARCHITECTURE NODES        -->
    <!-- ========================================== -->

    <!-- 1. Game Video Launch -->
    <g class="node-group" data-node="launch" transform="translate(213, 38)">
      <rect x="-8" y="-6" width="180" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 2 C15 6 16 11 16 16 L8 16 C8 11 9 6 12 2 Z" />
        <path d="M8 13 L5 17 L8 17" />
        <path d="M16 13 L19 17 L16 17" />
        <circle cx="12" cy="10" r="1.5" />
        <path d="M9 19 Q10.5 21 12 19 Q13.5 21 15 19" />
      </g>
      <text x="27" y="16" class="node-label">Game Video Launch</text>
    </g>

    <!-- 2. Game Analysis -->
    <g class="node-group" data-node="analysis" transform="translate(229, 100)">
      <rect x="-8" y="-6" width="152" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round">
        <line x1="6" y1="3" x2="6" y2="19" />
        <line x1="11" y1="3" x2="11" y2="19" />
        <line x1="16" y1="3" x2="16" y2="19" />
        <circle cx="6" cy="8" r="2" fill="#111111" />
        <circle cx="11" cy="14" r="2" fill="#111111" />
        <circle cx="16" cy="9" r="2" fill="#111111" />
        <path d="M19 6 A 6 6 0 0 1 19 16" />
      </g>
      <text x="28" y="16" class="node-label">Game Analysis</text>
    </g>

    <!-- 3. Strategy -->
    <g class="node-group" data-node="strategy" transform="translate(108, 152)">
      <rect x="-8" y="-6" width="108" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <rect x="4" y="3" width="11" height="16" rx="1.5" />
        <line x1="7" y1="7" x2="12" y2="7" />
        <line x1="7" y1="11" x2="12" y2="11" />
        <line x1="7" y1="15" x2="10" y2="15" />
        <polygon points="18,8 22,11 18,14" />
      </g>
      <text x="28" y="16" class="node-label">Strategy</text>
    </g>

    <!-- 4. Requirements -->
    <g class="node-group" data-node="requirements" transform="translate(96, 224)">
      <rect x="-8" y="-6" width="134" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="3" width="10" height="16" rx="1.5" />
        <polyline points="5.5,8 7,9.5 10,6.5" />
        <polyline points="5.5,14 7,15.5 10,12.5" />
        <polygon points="18,9 21.5,11 21.5,15 18,17 14.5,15 14.5,11" />
      </g>
      <text x="27" y="16" class="node-label">Requirements</text>
    </g>

    <!-- 5. Prototyping (Free) -->
    <g class="node-group" data-node="proto_free" transform="translate(381, 152)">
      <rect x="-8" y="-6" width="166" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <path d="M6 14 H16 A3.5 3.5 0 0 0 16 7 A4.5 4.5 0 0 0 7.5 6 A3.5 3.5 0 0 0 6 14 Z" />
        <polyline points="11.5,6.5 9.5,10 12,10 10.5,13.5" />
        <circle cx="7" cy="18" r="1.2" />
        <circle cx="11" cy="18" r="1.2" />
        <circle cx="15" cy="18" r="1.2" />
      </g>
      <text x="27" y="16" class="node-label">Prototyping (Free)</text>
    </g>

    <!-- 6. Prototyping (Strategy) -->
    <g class="node-group" data-node="proto_strategy" transform="translate(212, 304)">
      <rect x="-8" y="-6" width="184" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <rect x="4" y="4" width="4" height="14" rx="0.8" />
        <polygon points="11,18 19,18 19,7" />
      </g>
      <text x="26" y="16" class="node-label">Prototyping (Strategy)</text>
    </g>

    <!-- 7. Concept Choice -->
    <g class="node-group" data-node="concept" transform="translate(229, 384)">
      <rect x="-8" y="-6" width="146" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <polygon points="13,3 18,6 18,12 13,15 8,12 8,6" />
        <path d="M4 11 V18 H18 V15" />
        <circle cx="13" cy="18" r="1.5" />
      </g>
      <text x="26" y="16" class="node-label">Concept Choice</text>
    </g>

    <!-- ========================================== -->
    <!-- SIX PERIMETER NODES AROUND MAIN LOOP       -->
    <!-- ========================================== -->

    <!-- 8. Design (Top Right) -->
    <g class="node-group" data-node="design" transform="translate(1108, 102)">
      <rect x="-8" y="-6" width="94" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <rect x="4" y="4" width="14" height="10" rx="1.2" />
        <circle cx="11" cy="9" r="2.3" />
        <line x1="2" y1="17" x2="20" y2="17" />
      </g>
      <text x="27" y="15" class="node-label">Design</text>
    </g>

    <!-- 9. Manufacturing (Middle Right) -->
    <g class="node-group" data-node="manufacturing" transform="translate(1124, 196)">
      <rect x="-8" y="-6" width="142" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <path d="M6 12 L11 6 L16 12 V18 H6 Z" />
        <line x1="11" y1="3" x2="11" y2="6" />
        <rect x="13" y="13" width="6" height="5" />
        <line x1="3" y1="18" x2="21" y2="18" />
      </g>
      <text x="27" y="15" class="node-label">Manufacturing</text>
    </g>

    <!-- 10. Build (Bottom Right) -->
    <g class="node-group" data-node="build" transform="translate(1108, 290)">
      <rect x="-8" y="-6" width="84" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <polygon points="13,9 18,12 18,17 13,20 8,17 8,12" />
        <polyline points="8,12 13,15 18,12" />
        <line x1="13" y1="15" x2="13" y2="20" />
        <polygon points="6,5 9,6.8 9,10.2 6,12 3,10.2 3,6.8" />
      </g>
      <text x="26" y="15" class="node-label">Build</text>
    </g>

    <!-- 11. Program (Bottom Left) -->
    <g class="node-group" data-node="program" transform="translate(708, 290)">
      <rect x="-8" y="-6" width="106" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="5" width="12" height="10" rx="1.5" />
        <circle cx="9" cy="10" r="2" />
        <polyline points="15,12 18,12 18,16" />
        <circle cx="18" cy="17.5" r="1.5" />
      </g>
      <text x="27" y="15" class="node-label">Program</text>
    </g>

    <!-- 12. Test (Middle Left) -->
    <g class="node-group" data-node="test" transform="translate(698, 196)">
      <rect x="-8" y="-6" width="82" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <polygon points="9,4 14,7 14,13 9,16 4,13 4,7" />
        <polygon points="16,11 20,13.2 20,17.8 16,20 12,17.8 12,13.2" />
      </g>
      <text x="27" y="15" class="node-label">Test</text>
    </g>

    <!-- 13. Verify (Top Left) -->
    <g class="node-group" data-node="verify" transform="translate(722, 102)">
      <rect x="-8" y="-6" width="88" height="34" rx="8" fill="transparent" />
      <g stroke="#FFFFFF" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <rect x="4" y="4" width="6" height="6" rx="1" />
        <rect x="13" y="4" width="6" height="6" rx="1" />
        <rect x="4" y="13" width="6" height="6" rx="1" />
        <rect x="13" y="13" width="6" height="6" rx="1" />
      </g>
      <text x="26" y="15" class="node-label">Verify</text>
    </g>
  </svg>
</div>

<!-- Hover Summary Card -->
<div id="hover-card">
  <div id="hover-phase"></div>
  <div id="hover-title"></div>
  <div id="hover-desc"></div>
  <div id="hover-cta">Click for full details &rarr;</div>
</div>

<!-- Click Detail Modal -->
<div id="modal-backdrop">
  <div id="modal-card">
    <button id="modal-close" aria-label="Close">&times;</button>
    <div id="modal-badge"></div>
    <div id="modal-title"></div>
    <div id="modal-desc"></div>
    <div class="modal-grid">
      <div class="modal-box">
        <h4>Key Activities</h4>
        <ul id="modal-activities"></ul>
      </div>
      <div class="modal-box">
        <h4>Outputs &amp; Exit Gate</h4>
        <ul id="modal-outputs"></ul>
      </div>
    </div>
    <div class="modal-footer">
      <span id="modal-next"></span>
      <span>Press ESC or click outside to close</span>
    </div>
  </div>
</div>

<script>
  const NODES = {nodes_json};
  const nodeMap = Object.fromEntries(NODES.map(n => [n.id, n]));

  const stage = document.getElementById("stage");
  const lineConceptBottom = document.getElementById("line-concept-bottom");
  const lineLoopTop = document.getElementById("line-loop-top");

  function syncEdgeLines() {{
    const stageRect = stage.getBoundingClientRect();
    const vbW = 1280;
    const vbH = 540;
    const scale = Math.min(stageRect.width / vbW, stageRect.height / vbH);
    const renderedW = vbW * scale;
    const renderedH = vbH * scale;
    const offsetX = stageRect.left + (stageRect.width - renderedW) / 2;
    const offsetY = stageRect.top + (stageRect.height - renderedH) / 2;

    const conceptX = offsetX + (295 / vbW) * renderedW;
    const conceptBottomY = offsetY + (418 / vbH) * renderedH;
    lineConceptBottom.style.left = conceptX + "px";
    lineConceptBottom.style.height = Math.max(0, window.innerHeight - conceptBottomY) + "px";

    const loopX = offsetX + (955 / vbW) * renderedW;
    const loopTopY = offsetY + (44 / vbH) * renderedH;
    lineLoopTop.style.left = loopX + "px";
    lineLoopTop.style.top = "0px";
    lineLoopTop.style.height = Math.max(0, loopTopY) + "px";
  }}

  window.addEventListener("resize", syncEdgeLines);
  setTimeout(syncEdgeLines, 0);
  setTimeout(syncEdgeLines, 150);
  syncEdgeLines();

  const hoverCard = document.getElementById("hover-card");
  const hoverPhase = document.getElementById("hover-phase");
  const hoverTitle = document.getElementById("hover-title");
  const hoverDesc = document.getElementById("hover-desc");

  const modalBackdrop = document.getElementById("modal-backdrop");
  const modalClose = document.getElementById("modal-close");
  const modalBadge = document.getElementById("modal-badge");
  const modalTitle = document.getElementById("modal-title");
  const modalDesc = document.getElementById("modal-desc");
  const modalActivities = document.getElementById("modal-activities");
  const modalOutputs = document.getElementById("modal-outputs");
  const modalNext = document.getElementById("modal-next");

  function positionHoverCard(clientX, clientY) {{
    const pad = 16;
    const cardW = hoverCard.offsetWidth || 310;
    const cardH = hoverCard.offsetHeight || 140;
    let left = clientX + pad;
    let top = clientY + pad;

    if (left + cardW > window.innerWidth - 10) {{
      left = Math.max(10, clientX - cardW - pad);
    }}
    if (top + cardH > window.innerHeight - 10) {{
      top = Math.max(10, clientY - cardH - pad);
    }}
    hoverCard.style.left = left + "px";
    hoverCard.style.top = top + "px";
  }}

  function openModal(nodeId) {{
    const item = nodeMap[nodeId];
    if (!item) return;
    hoverCard.style.display = "none";
    modalBadge.textContent = item.phase;
    modalTitle.textContent = item.title;
    modalDesc.textContent = item.desc;

    modalActivities.innerHTML = item.activities.map(a => `<li>${{a}}</li>`).join("");
    modalOutputs.innerHTML = item.outputs.map(o => `<li>${{o}}</li>`).join("");
    modalNext.textContent = "Next Step: " + item.next;

    modalBackdrop.style.display = "flex";
  }}

  function closeModal() {{
    modalBackdrop.style.display = "none";
  }}

  document.querySelectorAll("[data-node]").forEach(el => {{
    const id = el.getAttribute("data-node");
    el.addEventListener("mouseenter", (e) => {{
      const item = nodeMap[id];
      if (!item || modalBackdrop.style.display === "flex") return;
      hoverPhase.textContent = item.phase;
      hoverTitle.textContent = item.title;
      hoverDesc.textContent = item.short;
      hoverCard.style.display = "block";
      positionHoverCard(e.clientX, e.clientY);
    }});
    el.addEventListener("mousemove", (e) => {{
      if (hoverCard.style.display === "block") {{
        positionHoverCard(e.clientX, e.clientY);
      }}
    }});
    el.addEventListener("mouseleave", () => {{
      hoverCard.style.display = "none";
    }});
    el.addEventListener("click", () => openModal(id));
  }});

  modalClose.addEventListener("click", closeModal);
  modalBackdrop.addEventListener("click", (e) => {{
    if (e.target === modalBackdrop) closeModal();
  }});
  document.addEventListener("keydown", (e) => {{
    if (e.key === "Escape") closeModal();
  }});
</script>
</body>
</html>
"""

st.components.v1.html(html_diagram, height=780, scrolling=False)