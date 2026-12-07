"""AeroPilot Streamlit Dashboard.

Run with: streamlit run src/aeropilot/dashboard/app.py
"""

import streamlit as st
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
import io
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "src"))

from aeropilot.env import AeroPilotEnv
from aeropilot.config import load_planet, load_vehicle, load_landing_criteria
from stable_baselines3 import PPO


# Page config
st.set_page_config(
    page_title="AeroPilot - Rocket Landing Simulator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)


# Session state initialization
if "sim_running" not in st.session_state:
    st.session_state.sim_running = False
if "sim_thread" not in st.session_state:
    st.session_state.sim_thread = None
if "env" not in st.session_state:
    st.session_state.env = None
if "model" not in st.session_state:
    st.session_state.model = None
if "frame" not in st.session_state:
    st.session_state.frame = None
if "telemetry" not in st.session_state:
    st.session_state.telemetry = {}
if "outcome" not in st.session_state:
    st.session_state.outcome = None
if "episode_reward" not in st.session_state:
    st.session_state.episode_reward = 0.0


def render_sidebar():
    """Render sidebar with configuration controls."""
    st.sidebar.title("🚀 AeroPilot Controls")

    # Configuration section
    st.sidebar.header("Configuration")

    # Planet selection
    planets = ["earth", "moon", "mars"]
    planet = st.sidebar.selectbox(
        "Planet",
        planets,
        index=planets.index("earth"),
        help="Select planetary body for simulation"
    )

    # Vehicle selection
    vehicles = ["rocket_vtv", "lander"]
    vehicle = st.sidebar.selectbox(
        "Vehicle",
        vehicles,
        index=vehicles.index("rocket_vtv"),
        help="Select vehicle type"
    )

    # Load configs for display
    p = load_planet(planet)
    v = load_vehicle(vehicle)

    # Show environment parameters
    with st.sidebar.expander("Environment Parameters", expanded=False):
        st.write(f"**Gravity:** {p.gravity} m/s²")
        st.write(f"**Atmosphere:** {'Yes' if p.has_atmosphere else 'No'}")
        if p.has_atmosphere:
            st.write(f"  Density: {p.sea_level_density} kg/m³")
            st.write(f"  Scale Height: {p.scale_height/1000:.1f} km")
        st.write(f"**Surface Friction:** {p.surface_friction}")
        st.write(f"**Max Slope:** {p.max_slope_deg}°")

    with st.sidebar.expander("Vehicle Parameters", expanded=False):
        st.write(f"**Type:** {v.vehicle_type.value}")
        st.write(f"**Dry Mass:** {v.dry_mass_kg:,} kg")
        st.write(f"**Propellant:** {v.propellant_mass_kg:,} kg")
        st.write(f"**Max Thrust:** {v.total_max_thrust_N/1000:.0f} kN")
        st.write(f"**Min Thrust:** {v.total_min_thrust_N/1000:.0f} kN")
        st.write(f"**ISP:** {v.engines[0].isp_s} s")
        if v.vehicle_type.value == "lander" and v.rcs:
            st.write(f"**RCS Thrusters:** {v.rcs.thruster_count} × {v.rcs.thrust_N} N")

    # Model selection
    st.sidebar.header("Model")
    model_dir = Path("experiments")
    model_files = list(model_dir.glob("**/model.zip")) if model_dir.exists() else []

    if model_files:
        model_options = [str(f) for f in model_files]
        selected_model = st.sidebar.selectbox(
            "Trained Model",
            model_options,
            format_func=lambda x: Path(x).parent.name
        )
    else:
        st.sidebar.warning("No trained models found. Train a model first.")
        selected_model = None

    # Simulation settings
    st.sidebar.header("Simulation")
    max_steps = st.sidebar.number_input(
        "Max Steps",
        min_value=100,
        max_value=5000,
        value=1000,
        step=100
    )

    deterministic = st.sidebar.checkbox("Deterministic Policy", value=True)

    # Run button
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("▶️ Run", type="primary", disabled=st.session_state.sim_running or not selected_model):
            start_simulation(planet, vehicle, selected_model, max_steps, deterministic)

    with col2:
        if st.button("⏹️ Stop", disabled=not st.session_state.sim_running):
            stop_simulation()

    return planet, vehicle, selected_model, max_steps, deterministic


def start_simulation(planet: str, vehicle: str, model_path: str, max_steps: int, deterministic: bool):
    """Initialize and start simulation in background."""
    st.session_state.sim_running = True
    st.session_state.outcome = None
    st.session_state.episode_reward = 0.0

    # Create environment
    env = AeroPilotEnv(
        planet=planet,
        vehicle=vehicle,
        landing_criteria="landing_criteria",
        render_mode="rgb_array",
        max_episode_steps=max_steps,
    )

    # Load model
    model = PPO.load(model_path)

    st.session_state.env = env
    st.session_state.model = model
    st.session_state.deterministic = deterministic
    st.session_state.max_steps = max_steps

    # Reset environment
    obs, _ = env.reset(seed=42)
    st.session_state.obs = obs


def stop_simulation():
    """Stop simulation and clean up."""
    if st.session_state.env:
        st.session_state.env.close()
    st.session_state.sim_running = False
    st.session_state.env = None
    st.session_state.model = None


def run_simulation_step():
    """Run one simulation step and update session state."""
    if not st.session_state.sim_running:
        return

    env = st.session_state.env
    model = st.session_state.model
    deterministic = st.session_state.deterministic

    # Step
    action, _ = model.predict(st.session_state.obs, deterministic=deterministic)
    obs, reward, terminated, truncated, info = env.step(action)

    st.session_state.obs = obs
    st.session_state.episode_reward += reward

    # Render frame
    frame = env.render()
    st.session_state.frame = frame

    # Update telemetry
    st.session_state.telemetry = {
        "pos_x": info.get("pos_x", 0),
        "pos_z": info.get("pos_z", 0),
        "vel_x": info.get("vel_x", 0),
        "vel_z": info.get("vel_z", 0),
        "angle": np.rad2deg(info.get("angle", 0)),
        "ang_vel": np.rad2deg(info.get("ang_vel", 0)),
        "propellant_frac": info.get("propellant_frac", 0),
        "leg_contact_left": info.get("leg_contact_left", False),
        "leg_contact_right": info.get("leg_contact_right", False),
        "leg_stroke_left": info.get("leg_stroke_left", 0),
        "leg_stroke_right": info.get("leg_stroke_right", 0),
        "step": info.get("step_count", 0),
    }

    # Check termination
    if terminated or truncated:
        st.session_state.outcome = info.get("outcome", "UNKNOWN")
        st.session_state.sim_running = False
        env.close()
        st.session_state.env = None
        st.session_state.model = None


def render_simulation_view():
    """Render the simulation visualization."""
    if st.session_state.frame is not None:
        st.image(st.session_state.frame, caption="Simulation View", use_container_width=True)
    else:
        st.info("Click 'Run' to start simulation")


def render_telemetry():
    """Render live telemetry panels."""
    if not st.session_state.telemetry:
        st.info("Telemetry will appear during simulation")
        return

    t = st.session_state.telemetry

    # Main metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Altitude", f"{t['pos_z']:.1f} m")
        st.metric("Vertical Vel", f"{t['vel_z']:.1f} m/s")

    with col2:
        st.metric("Horizontal Pos", f"{t['pos_x']:.1f} m")
        st.metric("Horizontal Vel", f"{t['vel_x']:.1f} m/s")

    with col3:
        st.metric("Pitch Angle", f"{t['angle']:.1f}°")
        st.metric("Angular Vel", f"{t['ang_vel']:.1f}°/s")

    with col4:
        st.metric("Fuel Remaining", f"{t['propellant_frac']:.0%}")
        st.metric("Step", f"{t['step']}")

    # Leg status
    st.subheader("Landing Gear")
    leg_col1, leg_col2 = st.columns(2)
    with leg_col1:
        st.write("**Left Leg**")
        st.progress(min(t['leg_stroke_left'], 1.0), text=f"Stroke: {t['leg_stroke_left']:.2f}")
        st.write("✅ Contact" if t['leg_contact_left'] else "⭕ No Contact")
    with leg_col2:
        st.write("**Right Leg**")
        st.progress(min(t['leg_stroke_right'], 1.0), text=f"Stroke: {t['leg_stroke_right']:.2f}")
        st.write("✅ Contact" if t['leg_contact_right'] else "⭕ No Contact")

    # Episode reward
    st.metric("Episode Reward", f"{st.session_state.episode_reward:.1f}")

    # Outcome banner
    if st.session_state.outcome:
        outcome = st.session_state.outcome
        colors = {
            "SUCCESS": "success",
            "HARD_LANDING": "warning",
            "CRASH": "error",
            "TIP_OVER": "error",
            "ABORT_FUEL": "error",
            "ABORT_CONTROL": "error",
            "TIMEOUT": "warning",
        }
        color = colors.get(outcome, "info")
        getattr(st, color)(f"**Outcome: {outcome}**")


def render_evaluation_results():
    """Render evaluation results browser."""
    st.header("📊 Evaluation Results")

    exp_dir = Path("experiments")
    if not exp_dir.exists():
        st.info("No experiments found. Run evaluation first.")
        return

    # Find evaluation directories
    eval_dirs = [d for d in exp_dir.iterdir() if d.is_dir() and (d / "summary.json").exists()]

    if not eval_dirs:
        st.info("No evaluation results found.")
        return

    # Select experiment
    selected = st.selectbox(
        "Select Experiment",
        eval_dirs,
        format_func=lambda d: d.name
    )

    if selected:
        with open(selected / "summary.json") as f:
            summary = json.load(f)

        # Display summary
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Success Rate", f"{summary.get('success_rate', 0):.1%}")
            st.caption(f"95% CI: {summary.get('success_rate_95ci', [0,0])[0]:.1%} - {summary.get('success_rate_95ci', [0,0])[1]:.1%}")
        with col2:
            st.metric("Mean Reward", f"{summary.get('mean_reward', 0):.1f}")
        with col3:
            st.metric("Episodes", summary.get('n_episodes', 0))

        # Full metrics if available
        eval_file = selected / "evaluation.json"
        if eval_file.exists():
            with open(eval_file) as f:
                eval_data = json.load(f)

            agg = eval_data.get("aggregates", {})

            # Outcome breakdown
            st.subheader("Outcome Breakdown")
            outcomes = {
                "SUCCESS": agg.get("success_rate", 0),
                "HARD_LANDING": agg.get("hard_landing_rate", 0),
                "CRASH": agg.get("crash_rate", 0),
                "TIP_OVER": agg.get("tip_over_rate", 0),
                "ABORT_FUEL": agg.get("abort_fuel_rate", 0),
                "ABORT_CONTROL": agg.get("abort_control_rate", 0),
                "TIMEOUT": agg.get("timeout_rate", 0),
            }

            for outcome, rate in outcomes.items():
                if rate > 0:
                    st.progress(rate, text=f"{outcome}: {rate:.1%}")

            # Final state stats (successful only)
            if agg.get("success_rate", 0) > 0:
                st.subheader("Final State (Successful Landings)")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Final Vel Z", f"{agg.get('mean_final_vel_z', 0):.2f} ± {agg.get('std_final_vel_z', 0):.2f} m/s")
                with col2:
                    st.metric("Final Vel X", f"{agg.get('mean_final_vel_x', 0):.2f} ± {agg.get('std_final_vel_x', 0):.2f} m/s")
                with col3:
                    st.metric("Final Angle", f"{agg.get('mean_final_angle_deg', 0):.2f} ± {agg.get('std_final_angle_deg', 0):.2f}°")


def main():
    """Main dashboard entry point."""
    st.title("🚀 AeroPilot - Autonomous Rocket Landing Simulator")

    # Sidebar
    planet, vehicle, model_path, max_steps, deterministic = render_sidebar()

    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["🎮 Simulation", "📊 Evaluation Results", "ℹ️ Info"])

    with tab1:
        st.header("Simulation")

        if st.session_state.sim_running:
            # Run simulation step
            run_simulation_step()
            # Rerun to update UI
            time.sleep(1/60)  # 60 FPS target
            st.rerun()

        # Render simulation view
        render_simulation_view()

        # Render telemetry
        render_telemetry()

    with tab2:
        render_evaluation_results()

    with tab3:
        st.header("System Information")

        st.subheader("Available Planets")
        for p_name in ["earth", "moon", "mars"]:
            p = load_planet(p_name)
            st.write(f"**{p.name}**: g={p.gravity} m/s², "
                     f"atmosphere={'✅' if p.has_atmosphere else '❌'}, "
                     f"ρ₀={p.sea_level_density} kg/m³")

        st.subheader("Available Vehicles")
        for v_name in ["rocket_vtv", "lander"]:
            v = load_vehicle(v_name)
            st.write(f"**{v.vehicle_type.value}**: "
                     f"mass={v.dry_mass_kg:,} kg, "
                     f"thrust={v.total_max_thrust_N/1000:.0f} kN, "
                     f"legs={v.legs.count}")

        st.subheader("Commands")
        st.code("""
# Train a model
aeropilot train --config configs/train_ppo.yaml

# Evaluate a model
aeropilot eval --model experiments/.../model.zip --episodes 100

# Launch dashboard
aeropilot dashboard
        """)

        st.subheader("Version")
        try:
            import subprocess
            git_commit = subprocess.check_output(
                ["git", "rev-parse", "--short", "HEAD"], text=True
            ).strip()
        except Exception:
            git_commit = "unknown"
        st.write(f"Git: {git_commit}")
        st.write("AeroPilot v0.1.0")


if __name__ == "__main__":
    main()