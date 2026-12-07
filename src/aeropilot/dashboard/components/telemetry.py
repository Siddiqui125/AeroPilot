"""Telemetry component: Live telemetry grid, landing gear, outcome banner."""

import streamlit as st
import numpy as np
from typing import Dict, Any, Optional

from ...config import VehicleConfig
from ...config.loader import load_landing_criteria
from .utils import (
    get_metric_color, get_outcome_color, get_outcome_icon,
    format_metric, format_percentage, rad2deg
)


def render_telemetry_grid(
    telemetry: Dict[str, Any],
    vehicle_config: VehicleConfig,
) -> None:
    """Render 4×3 telemetry grid with color-coded cards."""
    if not telemetry:
        st.info("Telemetry will appear during simulation")
        return

    max_leg_stroke = vehicle_config.legs.stroke_m

    # Extract and derive telemetry
    pos_x = telemetry.get("pos_x", 0)
    pos_z = telemetry.get("pos_z", 0)
    vel_x = telemetry.get("vel_x", 0)
    vel_z = telemetry.get("vel_z", 0)
    angle = telemetry.get("angle", 0)
    ang_vel = telemetry.get("ang_vel", 0)
    prop_frac = telemetry.get("propellant_frac", 0)
    prev_throttle = telemetry.get("prev_throttle", 0)
    prev_gimbal = telemetry.get("prev_gimbal", 0)
    leg_stroke_l = telemetry.get("leg_stroke_left", 0)
    leg_stroke_r = telemetry.get("leg_stroke_right", 0)
    leg_contact_l = telemetry.get("leg_contact_left", False)
    leg_contact_r = telemetry.get("leg_contact_right", False)
    step = telemetry.get("step_count", 0)

    # Derived values
    altitude = pos_z
    vertical_speed = vel_z
    horizontal_pos = pos_x
    vertical_vel = vel_z
    horizontal_vel = vel_x
    horiz_speed = np.sqrt(vel_x**2 + vel_z**2)
    pitch_deg = np.rad2deg(angle)
    pitch_rate_deg = np.rad2deg(ang_vel)
    propellant_pct = prop_frac * 100
    throttle_pct = prev_throttle * 100
    gimbal_deg = np.rad2deg(prev_gimbal)
    leg_stroke_pct_l = (leg_stroke_l / max_leg_stroke * 100) if max_leg_stroke > 0 else 0
    leg_stroke_pct_r = (leg_stroke_r / max_leg_stroke * 100) if max_leg_stroke > 0 else 0
    max_leg_stroke_pct = max(leg_stroke_l, leg_stroke_r) / max_leg_stroke * 100 if max_leg_stroke > 0 else 0

    # Define metric cards: (label, value, unit, metric_name_for_color)
    metrics = [
        ("ALTITUDE", altitude, "m", "altitude"),
        ("VERTICAL SPEED", vertical_speed, "m/s", "vertical_speed"),
        ("HORIZONTAL POS", horizontal_pos, "m", "horizontal_pos"),
        ("VERTICAL VEL", vertical_vel, "m/s", "vertical_speed"),
        ("HORIZONTAL VEL", horizontal_vel, "m/s", "horizontal_speed"),
        ("HORIZ SPEED", horiz_speed, "m/s", "horizontal_speed"),
        ("PITCH ANGLE", pitch_deg, "°", "pitch_angle"),
        ("PITCH RATE", pitch_rate_deg, "°/s", "pitch_rate"),
        ("FUEL", propellant_pct, "%", "fuel"),
        ("THROTTLE", prev_throttle * 100, "%", "throttle"),
        ("GIMBAL", gimbal_deg, "°", "gimbal"),
        ("STEP / TIME", f"{step} / {step/60:.1f}s", "", "step"),
    ]

    # Render 4 rows × 3 columns
    for row_idx in range(4):
        cols = st.columns(3)
        for col_idx in range(3):
            metric_idx = row_idx * 3 + col_idx
            if metric_idx < len(metrics):
                label, value, unit, metric_name = metrics[metric_idx]
                with cols[col_idx]:
                    render_metric_card(label, value, unit, metric_name)


def render_metric_card(label: str, value: float, unit: str, metric_name: str) -> None:
    """Render a single metric card with color-coded progress bar."""
    color = get_metric_color(metric_name, value)
    color_map = {"green": "#2E7D32", "yellow": "#F9A825", "red": "#C62828", "blue": "#1565C0", "gray": "#757575"}

    # Determine bar value (0-1) based on metric
    if metric_name == "altitude":
        bar_val = min(1.0, value / 2000)  # 2km max
    elif metric_name == "vertical_speed":
        bar_val = min(1.0, abs(value) / 10)  # 10 m/s max
    elif metric_name == "horizontal_speed":
        bar_val = min(1.0, value / 5)  # 5 m/s max
    elif metric_name == "pitch_angle":
        bar_val = min(1.0, abs(value) / 10)  # 10° max
    elif metric_name == "fuel":
        bar_val = value / 100
    elif metric_name == "throttle":
        bar_val = value / 100
    elif metric_name == "pitch_rate":
        bar_val = min(1.0, abs(value) / 30)  # 30°/s max
    else:
        bar_val = 0.5

    color_hex = color_map.get(color, "#1565C0")

    st.markdown(f"""
    <div style="
        background: white;
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 8px;
    ">
        <div style="font-size: 11px; font-weight: 600; color: #757575; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;">
            {label}
        </div>
        <div style="font-size: 20px; font-weight: 600; color: #212121; line-height: 1.2;">
            {format_metric(value, "")}{f" {unit}" if unit else ""}
        </div>
        <div style="height: 4px; border-radius: 2px; background: #E0E0E0; margin-top: 4px;">
            <div style="width: {bar_val*100}%; height: 100%; border-radius: 2px; background: {color_hex}; transition: width 0.3s ease;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_landing_gear(
    telemetry: Dict[str, Any],
    vehicle_config: VehicleConfig,
) -> None:
    """Render dual leg status with progress bars and contact state."""
    if not telemetry:
        return

    max_leg_stroke = vehicle_config.legs.stroke_m
    leg_stroke_l = telemetry.get("leg_stroke_left", 0)
    leg_stroke_r = telemetry.get("leg_stroke_right", 0)
    leg_contact_l = telemetry.get("leg_contact_left", False)
    leg_contact_r = telemetry.get("leg_contact_right", False)

    st.markdown("### 🛬 Landing Gear")

    col1, col2 = st.columns(2)

    for col, side, stroke, contact in [
        (st.columns(2)[0], "Left", telemetry.get("leg_stroke_left", 0), telemetry.get("leg_contact_left", False)),
        (st.columns(2)[1], "Right", telemetry.get("leg_stroke_right", 0), telemetry.get("leg_contact_right", False)),
    ]:
        with col:
            max_stroke = vehicle_config.legs.stroke_m
            pct = (stroke / max_leg_stroke * 100) if max_leg_stroke > 0 else 0
            color = "red" if pct > 80 else ("green" if contact else "blue")

            st.markdown(f"**{side} Leg**")
            st.progress(min(pct / 100, 1.0), text=f"Stroke: {stroke:.2f}m / {max_leg_stroke:.2f}m ({pct:.0f}%)")

            contact_icon = "✅" if contact else "⭕"
            contact_color = "green" if contact else "gray"
            st.markdown(f":{contact_color}[{contact_icon} {'CONTACT' if contact else 'NO CONTACT'}]")

    # Overall status
    max_pct = max(
        telemetry.get("leg_stroke_left", 0) / vehicle_config.legs.stroke_m * 100,
        telemetry.get("leg_stroke_right", 0) / vehicle_config.legs.stroke_m * 100
    ) if vehicle_config.legs.stroke_m > 0 else 0

    all_contact = telemetry.get("leg_contact_left", False) and telemetry.get("leg_contact_right", False)
    status_color = "red" if max_pct > 80 else ("green" if all_contact else "blue")
    st.markdown(f"**Max Stroke: {max_pct:.0f}%**  |  **All Legs: {'✅ CONTACT' if all_contact else '⭕ NO CONTACT'}**")


def render_outcome_banner(
    outcome: Optional[str],
    info: Dict[str, Any],
    episode_reward: float,
) -> None:
    """Render color-coded outcome banner with key final state."""
    if not outcome:
        return

    color = get_outcome_color(outcome)
    icon = get_outcome_icon(outcome)

    # Extract key final state
    final_vel_z = info.get("vel_z", 0)
    final_vel_x = info.get("vel_x", 0)
    final_angle = np.rad2deg(info.get("angle", 0))
    final_fuel = info.get("propellant_frac", 0) * 100

    # Use Streamlit's built-in status containers
    if outcome == "SUCCESS":
        st.success(f"{icon} **OUTCOME: {outcome}**  |  Reward: {episode_reward:.0f}  |  Vel: ({info.get('vel_x', 0):.1f}, {info.get('vel_z', 0):.1f}) m/s  |  Angle: {np.rad2deg(info.get('angle', 0)):.1f}°  |  Fuel: {info.get('propellant_frac', 0)*100:.0f}%")
    elif outcome == "HARD_LANDING":
        st.warning(f"{icon} **OUTCOME: {outcome}**  |  Reward: {episode_reward:.0f}  |  Vel: ({info.get('vel_x', 0):.1f}, {info.get('vel_z', 0):.1f}) m/s  |  Angle: {np.rad2deg(info.get('angle', 0)):.1f}°  |  Fuel: {info.get('propellant_frac', 0)*100:.0f}%")
    elif outcome in ("CRASH", "TIP_OVER", "ABORT_FUEL", "ABORT_CONTROL", "ABORT_SENSOR"):
        st.error(f"{icon} **OUTCOME: {outcome}**  |  Reward: {episode_reward:.0f}  |  Vel: ({info.get('vel_x', 0):.1f}, {info.get('vel_z', 0):.1f}) m/s  |  Angle: {np.rad2deg(info.get('angle', 0)):.1f}°  |  Fuel: {info.get('propellant_frac', 0)*100:.0f}%")
    elif outcome == "TIMEOUT":
        st.info(f"{icon} **OUTCOME: {outcome}**  |  Reward: {episode_reward:.0f}  |  Max steps reached")
    else:
        st.info(f"ℹ️ **OUTCOME: {outcome}**  |  Reward: {episode_reward:.0f}")


def render_env_params_panel(
    planet,
    telemetry: Dict[str, Any],
) -> None:
    """Render collapsible sidebar panel with static + dynamic env params."""
    with st.sidebar.expander("Environment Parameters", expanded=False):
        # Static
        st.write(f"**Gravity:** {planet.gravity} m/s² ({planet.gravity_model.value})")
        st.write(f"**Atmosphere:** {'Yes' if planet.has_atmosphere else 'No'}")
        if planet.has_atmosphere:
            st.write(f"  Density: {planet.sea_level_density} kg/m³")
            st.write(f"  Scale Height: {planet.scale_height/1000:.1f} km")
        st.write(f"**Wind:** {planet.wind_model.value}")
        st.write(f"**Surface μ:** {planet.surface_friction}")
        st.write(f"**Max Slope:** {planet.max_slope_deg}°")

        st.divider()

        # Dynamic
        st.write("**Current Conditions:**")
        st.write(f"Altitude: {telemetry.get('pos_z', 0):.1f} m")
        st.write(f"Density: {telemetry.get('atm_density', 0):.3f} kg/m³")
        st.write(f"Wind: ({telemetry.get('wind_x', 0):.1f}, {telemetry.get('wind_z', 0):.1f}) m/s")
        st.write(f"Dyn. Press: {telemetry.get('dynamic_pressure', 0)/1000:.2f} kPa")


# ============================================================
# Main render function for telemetry column
# ============================================================

def render_telemetry_column(
    telemetry: Dict[str, Any],
    vehicle_config: VehicleConfig,
    outcome: Optional[str],
    info: Dict[str, Any],
    episode_reward: float,
) -> None:
    """Main entry point - renders full telemetry column."""
    if not telemetry and not outcome:
        st.info("Telemetry will appear during simulation")
        return

    # Telemetry grid
    if telemetry:
        render_telemetry_grid(telemetry, vehicle_config)

    # Landing gear
    if telemetry:
        render_landing_gear(telemetry, vehicle_config)

    # Outcome banner
    if outcome:
        render_outcome_banner(outcome, info, episode_reward)