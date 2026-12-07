"""Shared utilities for dashboard components: color coding, formatting, transforms."""

from typing import Optional
import numpy as np

from aeropilot.config import VehicleConfig, LandingOutcome


def get_metric_color(metric_name: str, value: float, vehicle_config: Optional[VehicleConfig] = None) -> str:
    """Return color category for metric value based on engineering thresholds."""
    # Altitude (meters)
    if metric_name in ("altitude", "pos_z"):
        if value > 100:
            return "green"
        elif value > 10:
            return "yellow"
        else:
            return "red"

    # Vertical speed (m/s)
    if metric_name in ("vertical_speed", "vel_z", "vertical_vel"):
        if -1.0 <= value <= 0:
            return "green"
        elif -5.0 <= value < -1.0:
            return "yellow"
        else:
            return "red"

    # Horizontal speed (m/s)
    if metric_name in ("horizontal_speed", "vel_x", "horizontal_vel", "speed"):
        if abs(value) < 0.5:
            return "green"
        elif abs(value) < 2.0:
            return "yellow"
        else:
            return "red"

    # Pitch angle (degrees)
    if metric_name in ("pitch_angle", "angle", "pitch"):
        if abs(value) < 2.0:
            return "green"
        elif abs(value) < 5.0:
            return "yellow"
        else:
            return "red"

    # Pitch rate (deg/s)
    if metric_name in ("pitch_rate", "ang_vel", "pitch_rate"):
        if abs(value) < 5.0:
            return "green"
        elif abs(value) < 15.0:
            return "yellow"
        else:
            return "red"

    # Fuel percentage
    if metric_name in ("fuel", "propellant_frac", "propellant_pct"):
        if value > 20:
            return "green"
        elif value > 5:
            return "yellow"
        else:
            return "red"

    # Throttle percentage
    if metric_name in ("throttle", "throttle_pct"):
        if 30 <= value <= 80:
            return "green"
        elif (10 <= value < 30) or (80 < value <= 95):
            return "yellow"
        else:
            return "red"

    # Leg stroke percentage
    if metric_name in ("leg_stroke", "leg_stroke_pct", "max_leg_stroke_pct"):
        if value < 50:
            return "green"
        elif value < 80:
            return "yellow"
        else:
            return "red"

    # Dynamic pressure (kPa)
    if metric_name in ("dynamic_pressure", "dyn_pressure", "q"):
        if value < 5:
            return "green"
        elif value < 20:
            return "yellow"
        else:
            return "red"

    # Altitude (km)
    if metric_name == "altitude_km":
        if value > 10:
            return "green"
        elif value > 1:
            return "yellow"
        else:
            return "red"

    # Default
    return "blue"


def get_outcome_color(outcome: str) -> str:
    """Map outcome string to Streamlit color: 'success' | 'warning' | 'error' | 'info'."""
    mapping = {
        "SUCCESS": "success",
        "HARD_LANDING": "warning",
        "CRASH": "error",
        "TIP_OVER": "error",
        "ABORT_FUEL": "error",
        "ABORT_CONTROL": "error",
        "ABORT_SENSOR": "error",
        "TIMEOUT": "info",
    }
    return mapping.get(outcome, "info")


def get_outcome_icon(outcome: str) -> str:
    """Return emoji icon for outcome."""
    mapping = {
        "SUCCESS": "✅",
        "HARD_LANDING": "⚠️",
        "CRASH": "❌",
        "TIP_OVER": "💥",
        "ABORT_FUEL": "⛽",
        "ABORT_CONTROL": "🎮",
        "ABORT_SENSOR": "📡",
        "TIMEOUT": "⏱️",
    }
    return mapping.get(outcome, "ℹ️")


def format_metric(value: float, unit: str, precision: int = 1) -> str:
    """Format metric with unit."""
    if unit and abs(value) >= 1000:
        return f"{value/1000:.{precision}f} km"
    return f"{value:.{precision}f} {unit}"


def format_percentage(frac: float) -> str:
    """Format fraction as percentage."""
    return f"{frac * 100:.0f}%"


def format_time(seconds: float) -> str:
    """Format seconds."""
    if seconds >= 60:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.0f}s"
    return f"{seconds:.1f}s"


def get_phase_label(phase: int) -> str:
    """Phase enum → label."""
    labels = ["DESCENT", "TERMINAL", "HOVER", "LANDING", "LANDED"]
    if 0 <= phase < len(labels):
        return labels[phase]
    return "UNKNOWN"


def world_to_screen(x_m: float, z_m: float, center_x: float, zoom: float = 8.0) -> tuple[int, int]:
    """World meters → screen pixels."""
    screen_x = int(400 + (x_m - center_x) * zoom)
    screen_y = int(600 - z_m * zoom)
    return screen_x, screen_y


def rad2deg(rad: float) -> float:
    """Radians to degrees."""
    return rad * 180.0 / 3.141592653589793


def get_phase_label(phase: int) -> str:
    """Phase enum → label."""
    labels = ["DESCENT", "TERMINAL", "HOVER", "LANDING", "LANDED"]
    if 0 <= phase < len(labels):
        return labels[phase]
    return "UNKNOWN"


def get_outcome_icon(outcome: str) -> str:
    """Return emoji icon for outcome."""
    mapping = {
        "SUCCESS": "✅",
        "HARD_LANDING": "⚠️",
        "CRASH": "❌",
        "TIP_OVER": "💥",
        "ABORT_FUEL": "⛽",
        "ABORT_CONTROL": "🎮",
        "ABORT_SENSOR": "📡",
        "TIMEOUT": "⏱️",
    }
    return mapping.get(outcome, "ℹ️")