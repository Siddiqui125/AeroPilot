"""AeroPilot Streamlit Dashboard.

Run with: streamlit run src/aeropilot/dashboard/app.py
"""

import streamlit as st
import numpy as np
import time

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "src"))

from aeropilot.env import AeroPilotEnv
from aeropilot.config import load_planet, load_vehicle, load_landing_criteria
from stable_baselines3 import PPO

# Import dashboard components
from .components import utils, telemetry, simulation_view, results, controls, env_params, state

# Initialize session state
def init_session_state():
    """Initialize all session state keys with defaults."""
    defaults = {
        "sim_running": False,
        "sim_thread": None,
        "env": None,
        "model": None,
        "frame": None,
        "telemetry": {},
        "outcome": None,
        "episode_reward": 0.0,
        "deterministic": True,
        "max_steps": 1000,
        "current_planet": "earth",
        "current_vehicle": "rocket_vtv",
        "current_model_path": None,
        "current_seed": 42,
        "obs": None,
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default

# Initialize session state on import
init_session_state()

# Page config
st.set_page_config(
    page_title="AeroPilot - Rocket Landing Simulator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():
    """Main dashboard entry point."""
    # Render sidebar
    planet, vehicle, model_path, max_steps, deterministic = render_sidebar()

    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["🎮 Simulation", "📊 Evaluation Results", "ℹ️ Info"])

    with tab1:
        # Main layout: simulation (70%) + telemetry (30%)
        col_sim, col_tel = st.columns([7, 3], gap="medium")

        with col_sim:
            render_simulation_tab()

        with col_tel:
            render_telemetry_tab()

    with tab2:
        render_evaluation_tab()

    with tab3:
        render_info_tab()


# ... (rest of the app will use the components from components module)
# The full refactoring would move the sidebar, simulation, evaluation, and info
# rendering into the component modules, then compose them in app.py

if __name__ == "__main__":
    main()