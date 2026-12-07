"""Simulation view component: 60 FPS rendering with HUD overlay."""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, Arrow
import io
from typing import Optional, Dict, Any

import streamlit as st

from ...config import VehicleConfig, VehicleType
from ...config.loader import load_planet, load_vehicle, load_landing_criteria
from ...env import AeroPilotEnv
from .utils import (
    get_metric_color, get_outcome_color, get_outcome_icon,
    format_metric, format_percentage, rad2deg, world_to_screen,
    get_phase_label, rotate_point
)


# Canvas constants
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 600
DEFAULT_ZOOM = 8.0  # px/m
TARGET_FPS = 60


def render_simulation_view(
    frame: np.ndarray,
    telemetry: Dict[str, Any],
    outcome: Optional[str],
    episode_reward: float,
    sim_running: bool,
    vehicle_config: VehicleConfig,
    landing_criteria,
) -> None:
    """
    Render simulation view with HUD overlay.

    Args:
        frame: RGB array from env.render() (600, 800, 3)
        telemetry: Live telemetry dict
        outcome: Current outcome string
        episode_reward: Cumulative episode reward
        sim_running: True during active simulation
        vehicle_config: Vehicle config for thresholds
        landing_criteria: Landing criteria for thresholds
    """
    if frame is None:
        st.info("Click 'Run' to start simulation")
        return

    # Main layout: simulation view (70%) + telemetry (30%)
    col_sim, col_tel = st.columns([7, 3], gap="medium")

    with col_sim:
        # Simulation canvas
        st.image(frame, use_container_width=True)

        # HUD overlay info below canvas
        render_hud(telemetry, episode_reward)

    with col_tel:
        # Telemetry is rendered by telemetry.py component
        # This column is filled by the telemetry component
        pass


def render_hud(telemetry: Dict[str, Any], episode_reward: float) -> None:
    """Render HUD overlay below simulation canvas."""
    if not telemetry:
        return

    # Extract telemetry values
    pos_x = telemetry.get("pos_x", 0)
    pos_z = telemetry.get("pos_z", 0)
    vel_x = telemetry.get("vel_x", 0)
    vel_z = telemetry.get("vel_z", 0)
    angle = telemetry.get("angle", 0)
    ang_vel = telemetry.get("ang_vel", 0)
    prop_frac = telemetry.get("propellant_frac", 0)
    prev_throttle = telemetry.get("prev_throttle", 0)
    prev_gimbal = telemetry.get("prev_gimbal", 0)
    leg_contact_l = telemetry.get("leg_contact_left", False)
    leg_contact_r = telemetry.get("leg_contact_right", False)
    leg_stroke_l = telemetry.get("leg_stroke_left", 0)
    leg_stroke_r = telemetry.get("leg_stroke_right", 0)
    step = telemetry.get("step_count", 0)

    # HUD in expander
    with st.expander("📊 HUD Overlay", expanded=True):
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Altitude", f"{pos_z:.1f} m")
            st.metric("Vertical Vel", f"{vel_z:.1f} m/s")

        with col2:
            st.metric("Horizontal Pos", f"{pos_x:.1f} m")
            st.metric("Horizontal Vel", f"{vel_x:.1f} m/s")

        with col3:
            st.metric("Pitch Angle", f"{np.rad2deg(angle):.1f}°")
            st.metric("Pitch Rate", f"{np.rad2deg(ang_vel):.1f}°/s")

        with col4:
            st.metric("Fuel", f"{prop_frac:.0%}")
            st.metric("Throttle", f"{prev_throttle:.0%}")

        # Second row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            leg_status = "✅" if leg_contact_l else "⭕"
            st.metric(f"Left Leg {leg_status}", f"{leg_stroke_l:.2f} m")
        with col2:
            leg_status = "✅" if leg_contact_r else "⭕"
            st.metric(f"Right Leg {leg_status}", f"{leg_stroke_r:.2f} m")
        with col3:
            st.metric("Step", f"{step}")
        with col4:
            st.metric("Reward", f"{episode_reward:.1f}")


def render_frame_matplotlib(
    env,
    telemetry: Dict[str, Any],
    zoom: float = DEFAULT_ZOOM,
) -> np.ndarray:
    """
    Render frame using matplotlib (current implementation).

    Returns:
        RGB array (600, 800, 3)
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle, Polygon
    import io

    s = telemetry  # Use telemetry for rendering (more current than env state)

    fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
    ax.set_aspect("equal")

    # Ground
    ax.axhline(y=0, color="gray", linewidth=3)
    ax.fill_between([-20, 20], -2, 0, color="lightgray", alpha=0.5)

    # Landing pad
    pad_radius = 2.0  # Default landing zone radius
    pad = Rectangle((-pad_radius, -0.1), 2*pad_radius, 0.2,
                    facecolor="green", alpha=0.5, edgecolor="darkgreen")
    ax.add_patch(pad)

    # Lander body
    body_x, body_z = s.get("pos_x", 0), s.get("pos_z", 0)
    angle = s.get("angle", 0)

    body_width = 2.0
    body_height = 6.0
    corners = np.array([
        [-body_width/2, -body_height/2],
        [body_width/2, -body_height/2],
        [body_width/2, body_height/2],
        [-body_width/2, body_height/2],
    ])
    ca, sa = np.cos(angle), np.sin(angle)
    R = np.array([[ca, -sa], [sa, ca]])
    corners = (R @ corners.T).T + [body_x, body_z]
    body_poly = Polygon(corners, facecolor="white", edgecolor="black", linewidth=2)
    ax.add_patch(body_poly)

    # Legs
    half_width = 2.0
    leg_len = 1.5 + 0.3 * 2  # stroke + footpad*2
    for i, (contact, stroke) in enumerate([
        (telemetry.get("leg_contact_left", False), telemetry.get("leg_stroke_left", 0)),
        (telemetry.get("leg_contact_right", False), telemetry.get("leg_stroke_right", 0))
    ]):
        x_body = -half_width if i == 0 else half_width
        footpad_x = body_x + ca * x_body - sa * (-leg_len + stroke)
        footpad_z = body_z + sa * x_body + ca * (-leg_len + stroke)

        # Leg line
        leg_top_x = body_x + ca * x_body - sa * 0
        leg_top_z = body_z + sa * x_body + ca * 0
        ax.plot([leg_top_x, footpad_x], [leg_top_z, footpad_z], "k-", linewidth=3)

        # Footpad
        fp = Circle((footpad_x, footpad_z), 0.3, facecolor="gray", edgecolor="black")
        ax.add_patch(fp)

        if contact:
            ax.plot(footpad_x, footpad_z, "go", markersize=8)

    # Thrust visualization
    throttle = telemetry.get("prev_throttle", 0)
    gimbal = telemetry.get("prev_gimbal", 0)
    if throttle > 0:
        thrust_len = 10 * throttle
        thrust_angle = angle + gimbal
        tx = body_x + thrust_len * np.sin(thrust_angle)
        tz = body_z + thrust_len * np.cos(thrust_angle)
        ax.plot([body_x, tx], [body_z, tz], "orange", linewidth=4, alpha=0.7)

    # Velocity vector
    vel_x = telemetry.get("vel_x", 0)
    vel_z = telemetry.get("vel_z", 0)
    if abs(vel_x) > 0.1 or abs(vel_z) > 0.1:
        vx = body_x + 2 * vel_x
        vz = body_z + 2 * vel_z
        ax.arrow(body_x, body_z, vx - body_x, vz - body_z,
                 head_width=0.5, head_length=0.5, fc="blue", ec="blue", alpha=0.7)

    # Trajectory trace (optional - would need history)
    # ... could be added from env history

    # Set limits
    margin = 20
    ax.set_xlim(body_x - margin, body_x + margin)
    ax.set_ylim(-5, max(200, body_z + margin))

    ax.set_xlabel("Horizontal Position [m]")
    ax.set_ylabel("Altitude [m]")
    ax.set_title(f"AeroPilot  •  Step: {telemetry.get('step_count', 0)}")
    ax.grid(True, alpha=0.3)

    # Render to array
    buf = io.BytesIO()
    plt.savefig(buf, format="rgba", dpi=100)
    buf.seek(0)
    img = np.frombuffer(buf.read(), dtype=np.uint8).reshape(600, 800, 4)
    plt.close(fig)

    return img[:, :, :3]  # RGB


def render_scale_bar(zoom: float = DEFAULT_ZOOM) -> None:
    """Render scale bar in sidebar or overlay."""
    scale_m = 50 / zoom  # 50m visual scale
    st.markdown(f"""
    <div style="text-align: right; font-family: monospace; font-size: 11px; color: #666;">
        Scale: {scale_m:.0f}m per 50px
    </div>
    """, unsafe_allow_html=True)


def render_compass(pitch_deg: float) -> None:
    """Render compass/orientation indicator."""
    st.markdown(f"""
    <div style="text-align: right; font-family: monospace; font-size: 12px;">
        Pitch: {pitch_deg:+.1f}°
    </div>
    """, unsafe_allow_html=True)


def render_simulation_view_streamlit(
    frame: np.ndarray,
    telemetry: Dict[str, Any],
    outcome: Optional[str],
    episode_reward: float,
    sim_running: bool,
    vehicle_config,
    landing_criteria,
) -> None:
    """
    Main entry point for Streamlit - renders simulation view with HUD.
    This is the main function called from app.py.
    """
    if frame is None:
        st.info("Click 'Run' to start simulation")
        return

    # Main layout
    col_sim, col_tel = st.columns([7, 3], gap="medium")

    with col_sim:
        st.image(frame, use_container_width=True)
        render_hud(telemetry, episode_reward)

    with col_tel:
        # Telemetry is rendered by telemetry.py component
        # This is a placeholder - telemetry.py will fill this column
        st.empty()


def extract_telemetry(info: dict) -> dict:
    """Extract telemetry dict from env info for session state."""
    return {
        "pos_x": info.get("pos_x", 0),
        "pos_z": info.get("pos_z", 0),
        "vel_x": info.get("vel_x", 0),
        "vel_z": info.get("vel_z", 0),
        "angle": info.get("angle", 0),
        "ang_vel": info.get("ang_vel", 0),
        "propellant_frac": info.get("propellant_frac", 0),
        "leg_contact_left": info.get("leg_contact_left", False),
        "leg_contact_right": info.get("leg_contact_right", False),
        "leg_stroke_left": info.get("leg_stroke_left", 0),
        "leg_stroke_right": info.get("leg_stroke_right", 0),
        "prev_throttle": info.get("prev_throttle", 0),
        "prev_gimbal": info.get("prev_gimbal", 0),
        "step_count": info.get("step_count", 0),
    }


# Backward compatibility
render_simulation_view = render_simulation_view_streamlit