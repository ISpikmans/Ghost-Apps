import math
import streamlit as st
import plotly.graph_objects as go
from branding import apply_ghost_theme, render_sidebar_auth, require_login

require_login("GhostApps.py")

# ==========================================
# INTERACTIVE SCHEMATIC COMPONENT (LOCKED SHAPES, XY-ONLY BALL DRAG)
# ==========================================
SCHEMATIC_CSS = """
.ghost-canvas-wrap {
    position: relative;
    width: 100%;
    height: 440px;
    background: transparent;
    user-select: none;
    -webkit-user-select: none;
    touch-action: none;
}
.ghost-canvas-wrap svg {
    width: 100%;
    height: 100%;
    display: block;
    overflow: visible;
}
.gp-node {
    cursor: grab;
}
.gp-node:active, .gp-node.dragging {
    cursor: grabbing;
}
.gp-node:hover .gp-ball {
    fill: rgba(250, 204, 21, 0.34);
    stroke: #FACC15;
    stroke-width: 2.5;
}
.gp-hud {
    position: absolute;
    top: 8px;
    left: 12px;
    padding: 5px 10px;
    border-radius: 6px;
    background: rgba(17, 17, 17, 0.78);
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: #D4D4D4;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11px;
    pointer-events: none;
}
"""

SCHEMATIC_HTML = """
<div class="ghost-canvas-wrap">
    <div class="gp-hud" id="gp-hud">Drag yellow gamepieces to adjust XY position</div>
    <svg id="robot-svg" preserveAspectRatio="xMidYMid meet"></svg>
</div>
"""

SCHEMATIC_JS = """
export default function (component) {
    const { data, setStateValue, parentElement } = component;
    if (!data) return;

    const svg = parentElement.querySelector("#robot-svg");
    const hud = parentElement.querySelector("#gp-hud");
    const SVG_NS = "http://www.w3.org/2000/svg";

    const b = data.bounds;
    const vbX = b.x_min;
    const vbY = -b.y_max;
    const vbW = b.x_max - b.x_min;
    const vbH = b.y_max - b.y_min;
    svg.setAttribute("viewBox", `${vbX} ${vbY} ${vbW} ${vbH}`);

    function el(tag, attrs = {}, parent = svg) {
        const node = document.createElementNS(SVG_NS, tag);
        for (const [k, v] of Object.entries(attrs)) {
            node.setAttribute(k, String(v));
        }
        parent.appendChild(node);
        return node;
    }

    svg.innerHTML = "";

    // Locked layer for all static robot parts
    const staticLayer = el("g", { "pointer-events": "none" });

    // 1. Ground Reference Line
    el("line", {
        x1: b.x_min, y1: 0, x2: b.x_max, y2: 0,
        stroke: "rgba(255, 255, 255, 0.30)",
        "stroke-width": 2,
        "stroke-dasharray": "6 5"
    }, staticLayer);

    // 2. Dynamic Gamepiece Path Polyline (updates live while dragging)
    const gpCoords = data.gp_coords.map(p => [Number(p[0]), Number(p[1])]);
    const pathLine = el("polyline", {
        fill: "none",
        stroke: "rgba(250, 204, 21, 0.55)",
        "stroke-width": 2,
        "stroke-dasharray": "4 4"
    }, staticLayer);

    // Connector from lead ball to shooter entry & launch ball
    const leadToLaunchLine = el("line", {
        x1: gpCoords[gpCoords.length - 1][0],
        y1: -gpCoords[gpCoords.length - 1][1],
        x2: data.launch_ball.x,
        y2: -data.launch_ball.y,
        stroke: "rgba(56, 189, 248, 0.45)",
        "stroke-width": 1.6,
        "stroke-dasharray": "3 4"
    }, staticLayer);

    // 3. Static Rectangles (supports, towers, chassis frame)
    for (const r of data.rects) {
        el("rect", {
            x: r.x0,
            y: -r.y1,
            width: r.x1 - r.x0,
            height: r.y1 - r.y0,
            fill: r.fill,
            stroke: r.stroke,
            "stroke-width": r.width
        }, staticLayer);
    }

    // 4. Static Circles (drivetrain wheels, intake, feeder, shooter)
    for (const c of data.circles) {
        el("circle", {
            cx: c.cx,
            cy: -c.cy,
            r: c.r,
            fill: c.fill,
            stroke: c.stroke,
            "stroke-width": c.width
        }, staticLayer);
    }

    // 5. Tangent Launch Location Ghost Ball (Excluded from loaded count)
    const lb = data.launch_ball;
    const gpRadius = Number(data.gp_radius);

    el("circle", {
        cx: lb.x,
        cy: -lb.y,
        r: gpRadius,
        fill: "rgba(56, 189, 248, 0.14)",
        stroke: "#38BDF8",
        "stroke-width": 2,
        "stroke-dasharray": "5 3"
    }, staticLayer);

    // Trajectory Arrow exiting tangent from Launch Ball
    const arrowLen = Math.max(gpRadius * 2.1, 65);
    const tipX = lb.x + lb.ux * arrowLen;
    const tipY = lb.y + lb.uy * arrowLen;
    el("line", {
        x1: lb.x,
        y1: -lb.y,
        x2: tipX,
        y2: -tipY,
        stroke: "#38BDF8",
        "stroke-width": 2.2
    }, staticLayer);

    // Arrowhead
    const headLen = 10;
    const wingAngle = 0.45;
    const baseAngle = Math.atan2(lb.uy, lb.ux);
    const leftWingX = tipX - headLen * Math.cos(baseAngle - wingAngle);
    const leftWingY = tipY - headLen * Math.sin(baseAngle - wingAngle);
    const rightWingX = tipX - headLen * Math.cos(baseAngle + wingAngle);
    const rightWingY = tipY - headLen * Math.sin(baseAngle + wingAngle);
    el("polygon", {
        points: `${tipX.toFixed(1)},${(-tipY).toFixed(1)} ${leftWingX.toFixed(1)},${(-leftWingY).toFixed(1)} ${rightWingX.toFixed(1)},${(-rightWingY).toFixed(1)}`,
        fill: "#38BDF8"
    }, staticLayer);

    const launchTag = el("text", {
        x: lb.x,
        y: -(lb.y + gpRadius + 8),
        fill: "#38BDF8",
        "font-size": 9.5,
        "font-weight": "700",
        "font-family": "monospace",
        "text-anchor": "middle"
    }, staticLayer);
    launchTag.textContent = `LAUNCH (${lb.angle_deg}° ${lb.spin.toUpperCase()})`;

    // 6. Component Labels
    for (const lbl of data.labels) {
        const t = el("text", {
            x: lbl.x,
            y: -lbl.y,
            fill: "#A3A3A3",
            "font-size": 10,
            "font-family": "monospace",
            "text-anchor": "middle"
        }, staticLayer);
        t.textContent = lbl.text;
    }

    // 7. Draggable Yellow Gamepieces (fixed radius from sidebar, XY translation only)
    const gpLayer = el("g");

    function computePathLength(pts) {
        let total = 0;
        for (let i = 0; i < pts.length - 1; i++) {
            total += Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
        }
        return total;
    }

    function refreshPathVisuals(activeIdx = null) {
        const ptsStr = gpCoords.map(p => `${p[0].toFixed(1)},${(-p[1]).toFixed(1)}`).join(" ");
        pathLine.setAttribute("points", ptsStr);

        const last = gpCoords[gpCoords.length - 1];
        leadToLaunchLine.setAttribute("x1", last[0]);
        leadToLaunchLine.setAttribute("y1", -last[1]);

        const totalLen = computePathLength(gpCoords);
        if (activeIdx !== null) {
            const [bx, by] = gpCoords[activeIdx];
            hud.textContent = `Ball #${activeIdx + 1}: X = ${bx.toFixed(1)} mm, Y = ${by.toFixed(1)} mm  |  Queue Span: ${totalLen.toFixed(1)} mm`;
        } else {
            hud.textContent = `Queue Span: ${totalLen.toFixed(1)} mm  |  Drag yellow gamepieces to adjust XY`;
        }
    }

    function clientToSvg(clientX, clientY) {
        const pt = svg.createSVGPoint();
        pt.x = clientX;
        pt.y = clientY;
        const ctm = svg.getScreenCTM();
        if (!ctm) return { x: 0, y: 0 };
        return pt.matrixTransform(ctm.inverse());
    }

    gpCoords.forEach(([gx, gy], idx) => {
        const g = el("g", { class: "gp-node" }, gpLayer);
        const circle = el("circle", {
            class: "gp-ball",
            cx: gx,
            cy: -gy,
            r: gpRadius,
            fill: "rgba(250, 204, 21, 0.22)",
            stroke: "rgba(250, 204, 21, 0.80)",
            "stroke-width": 1.8
        }, g);

        const num = el("text", {
            x: gx,
            y: -gy + 3.5,
            fill: "#FACC15",
            "font-size": 10,
            "font-weight": "700",
            "font-family": "monospace",
            "text-anchor": "middle",
            "pointer-events": "none"
        }, g);
        num.textContent = String(idx + 1);

        let dragging = false;
        let offsetX = 0;
        let offsetY = 0;

        g.addEventListener("pointerdown", (e) => {
            e.preventDefault();
            e.stopPropagation();
            dragging = true;
            g.classList.add("dragging");
            g.setPointerCapture(e.pointerId);

            const p = clientToSvg(e.clientX, e.clientY);
            offsetX = p.x - gpCoords[idx][0];
            offsetY = (-p.y) - gpCoords[idx][1];
            refreshPathVisuals(idx);
        });

        g.addEventListener("pointermove", (e) => {
            if (!dragging) return;
            const p = clientToSvg(e.clientX, e.clientY);
            const newX = Math.round((p.x - offsetX) * 10) / 10;
            const newY = Math.max(0, Math.round(((-p.y) - offsetY) * 10) / 10);

            gpCoords[idx] = [newX, newY];
            circle.setAttribute("cx", newX);
            circle.setAttribute("cy", -newY);
            num.setAttribute("x", newX);
            num.setAttribute("y", -newY + 3.5);
            refreshPathVisuals(idx);
        });

        const endDrag = (e) => {
            if (!dragging) return;
            dragging = false;
            g.classList.remove("dragging");
            if (g.hasPointerCapture(e.pointerId)) {
                g.releasePointerCapture(e.pointerId);
            }
            refreshPathVisuals(null);
            setStateValue("coords", gpCoords.map(p => [p[0], p[1]]));
        };

        g.addEventListener("pointerup", endDrag);
        g.addEventListener("pointercancel", endDrag);
    });

    refreshPathVisuals(null);
}
"""

HAS_COMPONENTS_V2 = hasattr(st, "components") and hasattr(st.components, "v2")
if HAS_COMPONENTS_V2:
    robot_schematic_widget = st.components.v2.component(
        name="ghost_robot_schematic",
        html=SCHEMATIC_HTML,
        css=SCHEMATIC_CSS,
        js=SCHEMATIC_JS,
    )


def build_default_gp_path(count, p_intake, p_feeder, p_shooter):
    """Generates default gamepiece centers along Intake -> Feeder -> Shooter."""
    if count <= 1:
        return [[round(p_intake[0], 1), round(p_intake[1], 1)]]
    if count == 2:
        return [
            [round(p_intake[0], 1), round(p_intake[1], 1)],
            [round(p_shooter[0], 1), round(p_shooter[1], 1)],
        ]
    if count == 3:
        return [
            [round(p_intake[0], 1), round(p_intake[1], 1)],
            [round(p_feeder[0], 1), round(p_feeder[1], 1)],
            [round(p_shooter[0], 1), round(p_shooter[1], 1)],
        ]

    seg1 = math.hypot(p_feeder[0] - p_intake[0], p_feeder[1] - p_intake[1])
    seg2 = math.hypot(p_shooter[0] - p_feeder[0], p_shooter[1] - p_feeder[1])
    total = seg1 + seg2
    if total <= 1e-6:
        return [[round(p_intake[0], 1), round(p_intake[1], 1)] for _ in range(count)]

    coords = []
    for i in range(count):
        target_d = (i / (count - 1)) * total
        if target_d <= seg1 and seg1 > 0:
            t = target_d / seg1
            x = p_intake[0] + t * (p_feeder[0] - p_intake[0])
            y = p_intake[1] + t * (p_feeder[1] - p_intake[1])
        else:
            t = (target_d - seg1) / seg2 if seg2 > 0 else 1.0
            x = p_feeder[0] + t * (p_shooter[0] - p_feeder[0])
            y = p_feeder[1] + t * (p_shooter[1] - p_feeder[1])
        coords.append([round(x, 1), round(y, 1)])
    return coords


def compute_tangent_launch_state(
    shooter_x, shooter_y, shooter_r, gp_r, launch_angle_deg, shot_dir, spin_type
):
    """
    Computes the tangent launch ball center (X_L, Y_L), unit launch trajectory (ux, uy),
    and shooter wheel rotation direction (+1 CCW, -1 CW) for a given launch angle and spin.
    """
    alpha = math.radians(launch_angle_deg)
    r_tan = shooter_r + gp_r

    if shot_dir == "Right (+X)":
        ux, uy = math.cos(alpha), math.sin(alpha)
        if spin_type == "Topspin":
            nx, ny = math.sin(alpha), -math.cos(alpha)
            wheel_ccw = 1
        else:
            nx, ny = -math.sin(alpha), math.cos(alpha)
            wheel_ccw = -1
    else:
        ux, uy = -math.cos(alpha), math.sin(alpha)
        if spin_type == "Topspin":
            nx, ny = -math.sin(alpha), -math.cos(alpha)
            wheel_ccw = -1
        else:
            nx, ny = math.sin(alpha), math.cos(alpha)
            wheel_ccw = 1

    lx = shooter_x + r_tan * nx
    ly = shooter_y + r_tan * ny
    phi_exit = math.atan2(ny, nx)
    return lx, ly, ux, uy, phi_exit, wheel_ccw


def compute_salvo_from_positions(
    gp_coords,
    feeder_x,
    shooter_x,
    shooter_y,
    shooter_r,
    gp_r,
    phi_exit,
    wheel_ccw,
    v_intake_m_s,
    v_feeder_m_s,
    v_shooter_m_s,
    recovery_ms,
):
    """
    Calculates exact individual launch times from the current dragged positions of all balls.
    Ball #N (index -1) is closest to the shooter and fires 1st; Ball #1 (index 0) fires last.
    """
    n = len(gp_coords)
    r_tan = shooter_r + gp_r

    # 1. Lead ball (#N) entry into shooter nip and wrap arc to the tangent launch ball
    lead_x, lead_y = gp_coords[-1]
    dx_lead = lead_x - shooter_x
    dy_lead = lead_y - shooter_y
    dist_lead_to_center = math.hypot(dx_lead, dy_lead)

    approach_to_nip_mm = max(0.0, dist_lead_to_center - r_tan)
    time_approach_ms = ((approach_to_nip_mm / 1000.0) / v_feeder_m_s) * 1000.0

    phi_entry = math.atan2(dy_lead, dx_lead) if dist_lead_to_center > 1e-6 else -math.pi / 2.0
    if wheel_ccw == 1:
        wrap_rad = (phi_exit - phi_entry) % (2.0 * math.pi)
    else:
        wrap_rad = (phi_entry - phi_exit) % (2.0 * math.pi)

    shooter_wrap_arc_mm = shooter_r * wrap_rad
    time_shooter_wrap_ms = ((shooter_wrap_arc_mm / 1000.0) / v_shooter_m_s) * 1000.0

    # 2. Segment transit times between consecutive balls (i -> i+1)
    segment_times_ms = []
    for i in range(n - 1):
        ax, ay = gp_coords[i]
        bx, by = gp_coords[i + 1]
        seg_mm = math.hypot(bx - ax, by - ay)
        mid_x = 0.5 * (ax + bx)

        is_intake_zone = (mid_x < feeder_x) if feeder_x <= shooter_x else (mid_x > feeder_x)
        seg_speed = v_intake_m_s if is_intake_zone else v_feeder_m_s
        segment_times_ms.append(((seg_mm / 1000.0) / seg_speed) * 1000.0)

    # 3. Sequential firing schedule: Ball #N fires 1st, down to Ball #1
    shot_timestamps_ms = []
    for firing_idx in range(n):
        ball_idx = n - 1 - firing_idx
        queue_travel_ms = sum(segment_times_ms[ball_idx:])
        unimpeded_launch_ms = queue_travel_ms + time_approach_ms + time_shooter_wrap_ms

        if firing_idx == 0:
            actual_launch_ms = unimpeded_launch_ms
        else:
            actual_launch_ms = max(unimpeded_launch_ms, shot_timestamps_ms[-1] + recovery_ms)

        shot_timestamps_ms.append(actual_launch_ms)

    first_shot_ms = shot_timestamps_ms[0]
    total_salvo_ms = shot_timestamps_ms[-1]
    lead_feeder_to_launch_ms = time_approach_ms + time_shooter_wrap_ms

    return first_shot_ms, total_salvo_ms, lead_feeder_to_launch_ms, shooter_wrap_arc_mm, shot_timestamps_ms


# ==========================================
# SIDEBAR PARAMETERS & HEADER
# ==========================================
with st.sidebar:
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 10px; margin-top: 0.5rem; margin-bottom: 1rem;">
            <svg width="24" height="24" viewBox="55 65 265 270" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path fill="#FFFFFF" d="M314.44,187.52c0-.07-.01-.14-.03-.21-.46-2.68-2.01-5.27-4.23-6.67-.48-.32-.98-.55-1.47-.71-.21-.07-.43-.14-.63-.18-5.28-1.22-11.01,4.38-19.06,3.48-6.5-.73-11.37-5.35-15.19-10.22-1.52-1.92-2.88-3.89-4.1-5.67-.22-.32-.44-.63-.65-.96-.01-.02-.03-.03-.04-.06-5.64-8.56-7.01-15.31-9.28-24.86-.39-1.63-.81-3.36-1.28-5.18-.38-1.52-.81-3.12-1.3-4.79-4.14-14.55-7.75-27.19-15.51-37.92l-.2-.28c-1.4-1.92-2.94-3.77-4.63-5.56-2.14-2.27-18.97-19.46-44.4-19.46h-.37c-26.09.17-43.54,18.41-44.9,19.87-2.84,3.06-5.28,6.34-7.41,9.82h0c-14.58,23.78-14.33,55.74-23.98,75.42-.04.09-.09.19-.14.28-1.78,3.59-3.89,6.75-6.49,9.37-.79.8-1.64,1.61-2.58,2.39-.95.82-1.98,1.6-3.09,2.33-.22.15-.43.29-.64.42-.22.14-.44.28-.67.42-2.05,1.2-4.36,2.23-6.97,2.88-.17.04-.32.09-.48.12-1.65.4-3.16.39-4.57.18-4.79-.73-8.44-3.88-13.45-2.18-.1.03-.2.07-.31.11-.2.07-1.19.45-2.4,1.25-.01,0-.02.01-.03.02-1.65,1.07-3.71,2.88-4.79,5.63-.1.27-.21.54-.29.83-.03.09-.06.19-.08.28-.72,2.67-.47,5.78.62,8.15.63,1.4,1.55,2.53,2.73,3.17.1.06.18.09.27.13.53.24,1.04.34,1.54.37h.01c2.43.14,4.72-1.66,7.63-.21h.01c2.89,1.45,2.56,4.21,4.37,6.05.03.02.05.05.07.08.28.27.62.52,1.02.74.05.03.11.06.15.08,0,0,.01.01.03.01,1.33.68,2.63.61,3.95.26,2.8-.74,5.71-2.74,9.23-1.62.01,0,.02.01.02.01,1.78.58,3.33,1.84,4.56,3.45.02.02.02.03.03.04,1.79,2.33,2.88,5.38,2.95,8.13.03.91-.05,1.84-.23,2.74-.03.24-.08.49-.12.73-.13.58-.29,1.14-.47,1.71-.18.59-.4,1.15-.63,1.7-1.15,2.79-2.73,5.24-3.85,6.96-1.78,2.7-2.73,3.36-2.9,5.26-.31,3.34,2.07,7.28,5.17,8.87.75.39,1.55.64,2.36.71.84.07,1.67-.05,2.43-.24.12-.03.23-.06.36-.11.46-.14.9-.3,1.27-.46.18-.07.35-.16.52-.24.32-.15.56-.28.72-.37,1.72-.94,1.98-1.67,3.93-2.55.64-.29,2.19-.96,4.16-1.05,2.71-.12,4.76.97,5.79,1.53.09.05.17.1.26.16.03.01.06.03.09.04,4.61,2.68,6.62,7.62,7.82,10.66.14.36.31.8.48,1.31,0,.01.02.02.02.03.75,2.21,1.71,5.75,1.88,10.23.02.62.04,1.21.02,1.77-.05,6.47-1.83,9.37.42,13.32.19.32.5.85.95,1.42.08.12.19.23.29.35.7.81,1.69,1.62,2.99,1.96.05.02.12.04.18.05,2.43.53,4.63-.83,5.47-1.45.13-.09.22-.16.28-.2,3.22-2.55,2.77-6.18,3.59-11.12v-.03c.32-1.94.86-4.08,1.87-6.43.29-.67.77-1.77,1.39-2.97.03-.04.04-.06.05-.09,1.42-2.72,3.61-5.95,6.12-6.02,2.12-.05,4.14,2.17,5.9,5.25,3.45,5.98,5.96,15.19,6.47,17.07.42,1.52.81,3.13,1.2,4.8,2.52,10.81,4.66,24.08,8.97,31.85.01.03.01.04.03.05.16.29.33.57.49.84.89,1.45,2.26,3.31,4.24,3.84.17.06.35.1.53.12.29.05.58.05.86.03.08.02.16,0,.24,0,2.22-.25,4.12-2.04,5.13-3.07.1-.11.18-.2.26-.28,5.29-5.58,6.37-14.42,9.38-32.46.23-1.43.48-2.91.75-4.46,0,0,.84-4.95,6.29-17.3.14-.3.27-.6.41-.9.9-2.02,2.23-4.84,4.15-4.93.96-.05,2.48.57,4.55,4.49.01.01.01.02.02.04.13.24.26.49.39.76,3.41,6.93,4.14,14.33,4.73,20.6h0c.4,4.36.75,8.16,1.87,10.88.49,1.2,1.14,2.2,2.02,2.93.3.25.95.81,1.87,1.19.03.02.05.03.07.03.13.06.27.11.41.14.03.02.08.04.12.05.36.11.76.18,1.17.21h.01c.06.01.12.01.18.01h.25c2.06-.04,3.69-1.36,4.54-2.15.15-.14.28-.27.38-.36,4.34-4.27,3.22-15.73,4.31-25.41.59-5.37,1.87-10.2,5.15-12.94.15-.12.3-.24.45-.36,1.11-.81,2.99-1.82,4.91-2.09.99-.14,1.98-.07,2.86.32h.02s.03.02.05.03c2.47,1.12,2.21,3.88,5.49,6.74.01,0,.01.01.02.03.08.08.17.15.27.23.78.66,2.6,2.16,4.64,2.55.48.11.98.14,1.49.09.12-.02.23-.04.35-.06.03,0,.07,0,.09-.01,4.28-.87,6.67-7.52,7.24-9.27.04-.11.06-.19.09-.26,2.12-6.5-1.31-18.6-1.94-25.72-.04-.49-.08-1-.09-1.52-.01-.04-.01-.09-.01-.12-.11-2.37,0-4.96.36-7.49.84-6.21,3.13-12.11,7.26-13.87.05-.02.1-.03.14-.06,3.59-1.43,7.41.64,9.89-.6.01,0,.03-.02.05-.03.36-.19.69-.44.99-.79.17-.2.31-.4.4-.61.86-1.62.05-3.5,1.46-6.68.06-.14.13-.29.2-.44.32-.67,1.58-3.16,4.12-4.95.68-.49,1.32-.83,1.94-1.08,1.03-.4,1.99-.54,2.92-.62,1.88-.16,3.7-.11,5.91-1.53.03-.02.14-.08.28-.18t0-.02c.9-.64,3.59-2.84,4.43-6.25.13-.51.21-1.05.25-1.61.03-.63,0-1.26-.11-1.89ZM246.17,191.82c-1.59,6.07-7.27,6.78-11.03-1.57-2.18-4.82-2.3-15.69-8.08-13.99-5.18,1.5-2.25,31.45-9.45,33.12-9,2.09-6.69-25.84-12.22-26.82-8.23-1.45-2.95,27.48-11.83,27.62-8.2.12-6.54-29.25-16.93-24.46-1.48.67-5.59,9.05-7.5,9.85-10.63,4.47-7.07-17.12-10.63-18.92-5.55-2.8-5.15,11.91-10.64,13.81-7.43,2.54-7.27-12.2-7.68-21.52-.94-21.92.48-48.22,14.57-66.26,7.58-9.69,22.02-19.12,34.48-19.91,26.2-1.67,46.51,22.82,52.21,46.34,2.09,8.65,6.43,56.21,4.73,62.71Z"/>
                <path fill="#111111" d="M246.17,191.82c-1.59,6.07-7.27,6.78-11.03-1.57-2.18-4.82-2.3-15.69-8.08-13.99-5.18,1.5-2.25,31.45-9.45,33.12-9,2.09-6.69-25.84-12.22-26.82-8.23-1.45-2.95,27.48-11.83,27.62-8.2.12-6.54-29.25-16.93-24.46-1.48.67-5.59,9.05-7.5,9.85-10.63,4.47-7.07-17.12-10.63-18.92-5.55-2.8-5.15,11.91-10.64,13.81-7.43,2.54-7.27-12.2-7.68-21.52-.94-21.92.48-48.22,14.57-66.26,7.58-9.69,22.02-19.12,34.48-19.91,26.2-1.67,46.51,22.82,52.21,46.34,2.09,8.65,6.43,56.21,4.73,62.71Z"/>
                <path fill="#FFFFFF" d="M213.32,155.66c-20.48-2.47-19.93-45.29-3.14-46.78,23.63-2.12,37.04,50.89,3.14,46.78Z"/>
                <path fill="#FFFFFF" d="M173.25,155.28c-33.65,7.43-24.63-43.9-3.13-46.4,22.3-2.6,20.84,42.48,3.13,46.4Z"/>
            </svg>
            <span style="font-size: 1.35rem; font-weight: 700; color: #FFFFFF; letter-spacing: -0.01em;">
                Ghost Robotics
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Chassis Dimensions [mm]", expanded=False):
        wheel_diameter = st.number_input("Wheel Diameter [mm]", min_value=20.0, max_value=300.0, value=100.0, step=0.5)
        wheelbase = st.number_input("Wheel-to-Wheel Distance [mm]", min_value=50.0, max_value=1000.0, value=350.0, step=0.5)
        frame_length = st.number_input("Frame Length [mm]", min_value=100.0, max_value=1200.0, value=457.0, step=0.5)
        ground_clearance = st.number_input("Ground Clearance [mm]", min_value=0.0, max_value=200.0, value=25.0, step=0.5)
        chassis_h = st.number_input("Frame Rail Height [mm]", min_value=10.0, max_value=150.0, value=50.0, step=0.5)

    with st.expander("Drivetrain Motor & Gear Ratio", expanded=False):
        motor_rpm = st.number_input("Motor Free Speed [RPM]", min_value=1.0, max_value=30000.0, value=435.0, step=5.0)
        motor_teeth = st.number_input("Motor / Driving Gear", min_value=0.1, max_value=1000.0, value=1.0, step=0.1, help="Teeth or input ratio value")
        wheel_teeth = st.number_input("Wheel / Driven Gear", min_value=0.1, max_value=1000.0, value=1.0, step=0.1, help="Teeth or output reduction (default 1:1)")

    with st.expander("Intake & Gamepiece Dimensions", expanded=False):
        symmetric_intake_feeder = st.checkbox(
            "Symmetric Intake & Feeder (Both Sides)",
            value=False,
            help="Mirrors both the intake and feeder assemblies across the center of the robot (X = 0)",
        )

        col_iw, col_iw_unit = st.columns([1.65, 1.35], vertical_alignment="bottom")
        with col_iw:
            intake_wheel_val = st.number_input("Intake Wheel Diameter", min_value=0.5, max_value=300.0, value=72.0, step=0.5)
        with col_iw_unit:
            intake_wheel_unit = st.selectbox("Unit", ["mm", "in"], key="iw_unit", label_visibility="collapsed")
        intake_wheel_dia_mm = intake_wheel_val if intake_wheel_unit == "mm" else intake_wheel_val * 25.4

        intake_x_offset = st.number_input(
            "Intake X Offset from Center [mm]",
            min_value=-600.0,
            max_value=400.0,
            value=round(-(frame_length / 2.0) + 12.0, 1),
            step=1.0,
            help="Negative is toward the front of the robot, positive is toward the back",
        )
        intake_wheel_height = st.number_input("Intake Wheel Center Height [mm]", min_value=30.0, max_value=500.0, value=140.0, step=0.5)

        col_gp, col_gp_unit = st.columns([1.65, 1.35], vertical_alignment="bottom")
        with col_gp:
            gamepiece_val = st.number_input("Gamepiece Diameter", min_value=0.5, max_value=300.0, value=71.0, step=0.5)
        with col_gp_unit:
            gamepiece_unit = st.selectbox("Unit", ["mm", "in"], key="gp_unit", label_visibility="collapsed")
        gamepiece_dia_mm = gamepiece_val if gamepiece_unit == "mm" else gamepiece_val * 25.4

    with st.expander("Feeder & Indexer", expanded=False):
        ball_capacity = st.number_input("Balls Loaded in Robot", min_value=1, max_value=10, value=4, step=1)
        feeder_rpm = st.number_input("Feeder Wheel Speed [RPM]", min_value=1.0, max_value=30000.0, value=2500.0, step=50.0)
        col_fw, col_fw_unit = st.columns([1.65, 1.35], vertical_alignment="bottom")
        with col_fw:
            feeder_wheel_val = st.number_input("Feeder Wheel Diameter", min_value=0.5, max_value=300.0, value=50.0, step=0.5)
        with col_fw_unit:
            feeder_wheel_unit = st.selectbox("Unit", ["mm", "in"], key="fw_unit", label_visibility="collapsed")
        feeder_wheel_dia_mm = feeder_wheel_val if feeder_wheel_unit == "mm" else feeder_wheel_val * 25.4

        feeder_x_offset = st.number_input("Feeder X Offset from Center [mm]", min_value=-400.0, max_value=400.0, value=-30.0, step=1.0, help="Negative is toward the intake (front), positive is toward the back")
        feeder_height = st.number_input("Feeder Center Height [mm]", min_value=30.0, max_value=600.0, value=175.0, step=1.0)

    with st.expander("Shooter / Flywheel", expanded=False):
        shooter_rpm = st.number_input("Shooter Flywheel Speed [RPM]", min_value=1.0, max_value=30000.0, value=4500.0, step=50.0)
        col_sw, col_sw_unit = st.columns([1.65, 1.35], vertical_alignment="bottom")
        with col_sw:
            shooter_wheel_val = st.number_input("Shooter Wheel Diameter", min_value=0.5, max_value=300.0, value=100.0, step=0.5)
        with col_sw_unit:
            shooter_wheel_unit = st.selectbox("Unit", ["mm", "in"], key="sw_unit", label_visibility="collapsed")
        shooter_wheel_dia_mm = shooter_wheel_val if shooter_wheel_unit == "mm" else shooter_wheel_val * 25.4

        shooter_x_offset = st.number_input("Shooter X Offset from Center [mm]", min_value=-400.0, max_value=400.0, value=0.0, step=1.0, help="Negative is toward the front, positive is toward the back")
        shooter_height = st.number_input("Shooter Center Height [mm]", min_value=30.0, max_value=800.0, value=280.0, step=1.0)
        flywheel_recovery_ms = st.number_input("Flywheel Recovery per Shot [ms]", min_value=0.0, max_value=500.0, value=50.0, step=5.0, help="Spin-up recovery delay between consecutive shots")

        st.markdown("---")
        launch_angle_deg = st.number_input(
            "Launch Exit Angle [deg]",
            min_value=0.0,
            max_value=90.0,
            value=60.0,
            step=1.0,
            help="Trajectory angle above horizontal at the tangent release point",
        )
        col_dir, col_spin = st.columns(2)
        with col_dir:
            shot_direction = st.selectbox("Shot Direction", ["Right (+X)", "Left (-X)"], index=0)
        with col_spin:
            spin_type = st.selectbox("Shot Spin", ["Backspin", "Topspin"], index=0)

# ==========================================
# CALCULATIONS
# ==========================================
wheel_radius = wheel_diameter / 2.0
intake_wheel_radius = intake_wheel_dia_mm / 2.0
gamepiece_radius = gamepiece_dia_mm / 2.0
feeder_wheel_radius = feeder_wheel_dia_mm / 2.0
shooter_wheel_radius = shooter_wheel_dia_mm / 2.0

# Drivetrain
gear_reduction = wheel_teeth / motor_teeth
wheel_rpm = motor_rpm / gear_reduction
wheel_circumference_mm = math.pi * wheel_diameter
speed_mm_s = (wheel_rpm / 60.0) * wheel_circumference_mm
speed_m_s = speed_mm_s / 1000.0

# Golden standard intake surface speed (2.0x to 2.5x robot speed)
intake_speed_min_m_s = speed_m_s * 2.0
intake_speed_max_m_s = speed_m_s * 2.5
intake_circumference_m = (math.pi * intake_wheel_dia_mm) / 1000.0
intake_rpm_min = (intake_speed_min_m_s / intake_circumference_m) * 60.0
intake_rpm_max = (intake_speed_max_m_s / intake_circumference_m) * 60.0

# Feeder & Shooter Surface Speeds
feeder_circumference_m = (math.pi * feeder_wheel_dia_mm) / 1000.0
feeder_surface_speed_m_s = (feeder_rpm / 60.0) * feeder_circumference_m

shooter_circumference_m = (math.pi * shooter_wheel_dia_mm) / 1000.0
shooter_surface_speed_m_s = (shooter_rpm / 60.0) * shooter_circumference_m

# ==========================================
# GAMEPIECE PATH STATE & TANGENT LAUNCH GEOMETRY
# ==========================================
half_frame = frame_length / 2.0
intake_wheel_x = intake_x_offset
feeder_x = feeder_x_offset
feeder_y = feeder_height
shooter_x = shooter_x_offset
shooter_y = shooter_height

# Default anchor points along subsystems
p_intake_default = (intake_wheel_x, gamepiece_radius)
p_feeder_default = (feeder_x, feeder_y - feeder_wheel_radius - gamepiece_radius + 4.0)
p_shooter_default = (shooter_x, shooter_y - shooter_wheel_radius - gamepiece_radius + 4.0)
default_gp_coords = build_default_gp_path(
    int(ball_capacity), p_intake_default, p_feeder_default, p_shooter_default
)

if (
    "gp_coords" not in st.session_state
    or len(st.session_state.gp_coords) != int(ball_capacity)
):
    st.session_state.gp_coords = default_gp_coords
    st.session_state.gp_widget_rev = st.session_state.get("gp_widget_rev", 0) + 1

# Read updated XY coordinates from the interactive schematic when a ball is dragged
comp_key = f"robot_schematic_{st.session_state.get('gp_widget_rev', 0)}"
comp_state = st.session_state.get(comp_key, {})
if isinstance(comp_state, dict) and "coords" in comp_state:
    dragged = comp_state["coords"]
    if isinstance(dragged, list) and len(dragged) == int(ball_capacity):
        st.session_state.gp_coords = [[float(p[0]), float(p[1])] for p in dragged]

gp_coords = st.session_state.gp_coords

# Compute tangent launch ghost ball geometry
launch_x, launch_y, launch_ux, launch_uy, phi_exit, wheel_ccw = compute_tangent_launch_state(
    shooter_x=shooter_x,
    shooter_y=shooter_y,
    shooter_r=shooter_wheel_radius,
    gp_r=gamepiece_radius,
    launch_angle_deg=launch_angle_deg,
    shot_dir=shot_direction,
    spin_type=spin_type,
)

# Effective ball translation speeds
roller_efficiency = 0.425
v_intake_ball_m_s = max(((intake_speed_min_m_s + intake_speed_max_m_s) / 2.0) * roller_efficiency, 0.05)
v_feeder_ball_m_s = max(feeder_surface_speed_m_s * roller_efficiency, 0.05)
v_shooter_ball_m_s = max(shooter_surface_speed_m_s * roller_efficiency, 0.05)

# Calculate exact per-ball firing times from current dragged positions to tangent launch location
(
    first_shot_ms,
    total_salvo_time_ms,
    lead_feeder_to_launch_ms,
    shooter_wrap_arc_mm,
    shot_timestamps_ms,
) = compute_salvo_from_positions(
    gp_coords=gp_coords,
    feeder_x=feeder_x,
    shooter_x=shooter_x,
    shooter_y=shooter_y,
    shooter_r=shooter_wheel_radius,
    gp_r=gamepiece_radius,
    phi_exit=phi_exit,
    wheel_ccw=wheel_ccw,
    v_intake_m_s=v_intake_ball_m_s,
    v_feeder_m_s=v_feeder_ball_m_s,
    v_shooter_m_s=v_shooter_ball_m_s,
    recovery_ms=flywheel_recovery_ms,
)

# ==========================================
# SCHEMATIC VIEW
# ==========================================
st.title("Robot Full Side-Profile Schematic")

half_wb = wheelbase / 2.0
left_wheel_x = -half_wb
right_wheel_x = half_wb

tube_width = 16.0
intake_base_y = ground_clearance + chassis_h
intake_wheel_y = intake_wheel_height

intake_sides = (
    [intake_wheel_x, -intake_wheel_x]
    if symmetric_intake_feeder and abs(intake_wheel_x) > 1e-6
    else [intake_wheel_x]
)
feeder_sides = (
    [feeder_x, -feeder_x]
    if symmetric_intake_feeder and abs(feeder_x) > 1e-6
    else [feeder_x]
)

gp_xs = [p[0] for p in gp_coords] + [launch_x]
gp_ys = [p[1] for p in gp_coords] + [launch_y]

arrow_pad = max(gamepiece_radius * 2.1, 65.0)
x_left_bound = min(
    -half_frame,
    left_wheel_x - wheel_radius,
    min(intake_sides) - max(intake_wheel_radius, gamepiece_radius),
    min(feeder_sides) - feeder_wheel_radius,
    shooter_x - shooter_wheel_radius,
    min(gp_xs) - gamepiece_radius,
    launch_x + launch_ux * arrow_pad - 20.0,
) - 50.0

x_right_bound = max(
    half_frame,
    right_wheel_x + wheel_radius,
    max(intake_sides) + max(intake_wheel_radius, gamepiece_radius),
    max(feeder_sides) + feeder_wheel_radius,
    shooter_x + shooter_wheel_radius + 35.0,
    max(gp_xs) + gamepiece_radius,
    launch_x + launch_ux * arrow_pad + 20.0,
) + 50.0

y_min = -15.0
y_max = max(
    wheel_diameter,
    intake_base_y,
    intake_wheel_y + intake_wheel_radius,
    feeder_y + feeder_wheel_radius,
    shooter_y + shooter_wheel_radius + 35.0,
    max(gp_ys) + gamepiece_radius + 20.0,
    launch_y + launch_uy * arrow_pad + 20.0,
) + 35.0

# Build locked robot shapes payload
rects = []
tube_top_y = max(intake_base_y + 10.0, intake_wheel_y)

for ix in intake_sides:
    if ix - (tube_width / 2.0) < -half_frame:
        rects.append({
            "x0": ix - (tube_width / 2.0), "y0": intake_base_y - 12.0,
            "x1": -half_frame, "y1": intake_base_y,
            "fill": "rgba(255, 255, 255, 0.10)", "stroke": "#737373", "width": 1.5,
        })
    elif ix + (tube_width / 2.0) > half_frame:
        rects.append({
            "x0": half_frame, "y0": intake_base_y - 12.0,
            "x1": ix + (tube_width / 2.0), "y1": intake_base_y,
            "fill": "rgba(255, 255, 255, 0.10)", "stroke": "#737373", "width": 1.5,
        })

    rects.append({
        "x0": ix - (tube_width / 2.0), "y0": intake_base_y,
        "x1": ix + (tube_width / 2.0), "y1": tube_top_y,
        "fill": "rgba(255, 255, 255, 0.14)", "stroke": "#A3A3A3", "width": 2.0,
    })

shooter_tower_w = 14.0
if shooter_y > intake_base_y:
    rects.append({
        "x0": shooter_x - (shooter_tower_w / 2.0), "y0": intake_base_y,
        "x1": shooter_x + (shooter_tower_w / 2.0), "y1": shooter_y,
        "fill": "rgba(255, 255, 255, 0.08)", "stroke": "#737373", "width": 1.8,
    })

rects.append({
    "x0": -half_frame, "y0": ground_clearance,
    "x1": half_frame, "y1": ground_clearance + chassis_h,
    "fill": "rgba(255, 255, 255, 0.08)", "stroke": "#A3A3A3", "width": 2.5,
})

circles = []
labels = []

for ix in intake_sides:
    circles.append({
        "cx": ix, "cy": intake_wheel_y, "r": intake_wheel_radius,
        "fill": "rgba(17, 17, 17, 0.85)", "stroke": "#FFFFFF", "width": 2.5,
    })
    labels.append({"x": ix, "y": intake_wheel_y + intake_wheel_radius + 14, "text": "INTAKE"})

for fx in feeder_sides:
    circles.append({
        "cx": fx, "cy": feeder_y, "r": feeder_wheel_radius,
        "fill": "rgba(38, 38, 38, 0.90)", "stroke": "#D4D4D4", "width": 2.5,
    })
    labels.append({"x": fx, "y": feeder_y + feeder_wheel_radius + 14, "text": "FEEDER"})

circles.extend([
    {
        "cx": shooter_x, "cy": shooter_y, "r": shooter_wheel_radius,
        "fill": "rgba(17, 17, 17, 0.92)", "stroke": "#FFFFFF", "width": 3.0,
    },
    {
        "cx": left_wheel_x, "cy": wheel_radius, "r": wheel_radius,
        "fill": "rgba(17, 17, 17, 0.85)", "stroke": "#FFFFFF", "width": 3.0,
    },
    {
        "cx": right_wheel_x, "cy": wheel_radius, "r": wheel_radius,
        "fill": "rgba(17, 17, 17, 0.85)", "stroke": "#FFFFFF", "width": 3.0,
    },
])
labels.append({"x": shooter_x, "y": shooter_y + shooter_wheel_radius + 14, "text": "SHOOTER"})

if HAS_COMPONENTS_V2:
    robot_schematic_widget(
        data={
            "bounds": {
                "x_min": x_left_bound,
                "x_max": x_right_bound,
                "y_min": y_min,
                "y_max": y_max,
            },
            "rects": rects,
            "circles": circles,
            "labels": labels,
            "gp_coords": gp_coords,
            "gp_radius": gamepiece_radius,
            "launch_ball": {
                "x": launch_x,
                "y": launch_y,
                "ux": launch_ux,
                "uy": launch_uy,
                "angle_deg": int(round(launch_angle_deg)),
                "spin": spin_type,
            },
        },
        default={"coords": gp_coords},
        key=comp_key,
        on_coords_change=lambda: None,
    )
else:
    # Static Plotly fallback if running on Streamlit < 1.50
    fig = go.Figure()
    fig.add_shape(type="line", x0=x_left_bound, y0=0, x1=x_right_bound, y1=0, line=dict(color="rgba(255,255,255,0.30)", width=2, dash="dash"))
    for i in range(len(gp_coords) - 1):
        fig.add_shape(type="line", x0=gp_coords[i][0], y0=gp_coords[i][1], x1=gp_coords[i + 1][0], y1=gp_coords[i + 1][1], line=dict(color="rgba(250,204,21,0.55)", width=2, dash="dot"))
    for r in rects:
        fig.add_shape(type="rect", x0=r["x0"], y0=r["y0"], x1=r["x1"], y1=r["y1"], fillcolor=r["fill"], line=dict(color=r["stroke"], width=r["width"]))
    for c in circles:
        fig.add_shape(type="circle", x0=c["cx"] - c["r"], y0=c["cy"] - c["r"], x1=c["cx"] + c["r"], y1=c["cy"] + c["r"], fillcolor=c["fill"], line=dict(color=c["stroke"], width=c["width"]))
    for gx, gy in gp_coords:
        fig.add_shape(type="circle", x0=gx - gamepiece_radius, y0=gy - gamepiece_radius, x1=gx + gamepiece_radius, y1=gy + gamepiece_radius, fillcolor="rgba(250,204,21,0.22)", line=dict(color="rgba(250,204,21,0.80)", width=1.8))
    fig.add_shape(type="circle", x0=launch_x - gamepiece_radius, y0=launch_y - gamepiece_radius, x1=launch_x + gamepiece_radius, y1=launch_y + gamepiece_radius, fillcolor="rgba(56,189,248,0.14)", line=dict(color="#38BDF8", width=2, dash="dash"))
    for lbl in labels:
        fig.add_annotation(x=lbl["x"], y=lbl["y"], text=lbl["text"], showarrow=False, font=dict(size=10, color="#A3A3A3", family="monospace"))
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis=dict(range=[x_left_bound, x_right_bound], scaleanchor="y", scaleratio=1, visible=False, fixedrange=True), yaxis=dict(range=[y_min, y_max], visible=False, fixedrange=True), height=440, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

# ==========================================
# SUBSYSTEM SPEED & TIMING OUTPUT
# ==========================================
st.subheader("Subsystem Speed & Launch Timing Output")

shot_schedule_str = " → ".join(
    f"#{int(ball_capacity) - idx}: {t_ms:.0f}ms"
    for idx, t_ms in enumerate(shot_timestamps_ms)
)

col1, col2, col3, col4 = st.columns(4)
col1.metric(
    "Robot Linear Speed",
    f"{speed_m_s:.2f} m/s",
    f"{speed_mm_s:.0f} mm/s | {wheel_rpm:.0f} RPM",
)
col2.metric(
    "Target Intake Speed",
    f"{intake_speed_min_m_s:.2f} – {intake_speed_max_m_s:.2f} m/s",
    f"{intake_rpm_min:.0f} – {intake_rpm_max:.0f} RPM (2.0x–2.5x)",
)
col3.metric(
    f"Salvo Launch Time ({int(ball_capacity)} Balls)",
    f"{total_salvo_time_ms:.0f} ms",
    f"{total_salvo_time_ms / 1000.0:.2f} s total | 1st Shot (#{int(ball_capacity)}): {first_shot_ms:.0f} ms",
)
col4.metric(
    "Shooter Wrap & Release",
    f"{lead_feeder_to_launch_ms:.0f} ms",
    f"{shooter_wrap_arc_mm:.0f} mm arc @ {v_shooter_ball_m_s:.2f} m/s ({spin_type})",
)

st.caption(f"Shot release timeline from current ball positions: {shot_schedule_str}")