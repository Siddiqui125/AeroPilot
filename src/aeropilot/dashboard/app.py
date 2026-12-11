"""AeroPilot Streamlit dashboard.

Launch with: PYTHONPATH=src streamlit run src/aeropilot/dashboard/app.py
"""

from pathlib import Path

import streamlit as st

from stable_baselines3 import PPO

from aeropilot.config import load_landing_criteria, load_vehicle
from aeropilot.env import AeroPilotEnv
from aeropilot.dashboard.components.results import render_evaluation_results
from aeropilot.dashboard.components.simulation_view import render_simulation_view_streamlit
from aeropilot.dashboard.components.telemetry import (
    render_landing_gear,
    render_outcome_banner,
    render_telemetry_grid,
)


PLANETS = ("earth", "moon", "mars")
VEHICLES = ("rocket_vtv", "lander")


def render_sidebar() -> dict:
    """Collect simulation settings from the sidebar."""
    with st.sidebar:
        st.title("🚀 AeroPilot")
        st.caption("Planetary landing simulation")
        planet = st.selectbox("Planetary body", PLANETS, key="selected_planet")
        vehicle = st.selectbox("Vehicle", VEHICLES, key="selected_vehicle")
        model_path = st.text_input(
            "Trained model path",
            placeholder="experiments/run/model.zip",
            help="Leave empty to run the random-policy baseline.",
            key="model_path",
        )
        seed = st.number_input("Random seed", min_value=0, value=42, step=1)
        max_steps = st.number_input(
            "Maximum simulation steps", min_value=1, max_value=10000, value=1000
        )
        run_simulation = st.button(
            "Run simulation", type="primary", use_container_width=True
        )
    return {
        "planet": planet,
        "vehicle": vehicle,
        "model_path": model_path.strip(),
        "seed": int(seed),
        "max_steps": int(max_steps),
        "run": run_simulation,
    }


def run_episode(settings: dict) -> dict:
    """Run one episode and return its final frame, telemetry, and outcome."""
    model = None
    model_path = settings["model_path"]
    if model_path:
        path = Path(model_path).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"Trained model was not found: {path}")
        model = PPO.load(str(path))

    env = AeroPilotEnv(
        planet=settings["planet"],
        vehicle=settings["vehicle"],
        render_mode="rgb_array",
        max_episode_steps=settings["max_steps"],
    )
    try:
        observation, info = env.reset(seed=settings["seed"])
        total_reward = 0.0
        outcome = None

        for _ in range(settings["max_steps"]):
            action = (
                model.predict(observation, deterministic=True)[0]
                if model is not None
                else env.action_space.sample()
            )
            observation, reward, terminated, truncated, info = env.step(action)
            total_reward += float(reward)
            if terminated or truncated:
                outcome = info.get("outcome", "TIMEOUT")
                break

        frame = env.render()
        return {
            "frame": frame,
            "info": info,
            "reward": total_reward,
            "outcome": outcome or info.get("outcome", "TIMEOUT"),
            "steps": info.get("step_count", 0),
            "policy": "PPO" if model is not None else "Random baseline",
        }
    finally:
        env.close()


def main() -> None:
    """Compose the dashboard from focused components."""
    st.set_page_config(
        page_title="AeroPilot | Rocket Landing Simulator",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    settings = render_sidebar()
    simulation_tab, evaluation_tab, info_tab = st.tabs(
        ["Simulation", "Evaluation results", "About AeroPilot"]
    )

    with simulation_tab:
        st.header("Simulation")
        st.caption(
            f"{settings['planet'].title()} · "
            f"{'Reusable rocket' if settings['vehicle'] == 'rocket_vtv' else 'Spacecraft lander'}"
        )
        if settings["run"]:
            try:
                with st.spinner("Running landing episode..."):
                    result = run_episode(settings)
                st.session_state["last_simulation"] = result
                st.session_state["last_simulation_settings"] = settings
            except (FileNotFoundError, ValueError, RuntimeError) as exc:
                st.error(str(exc))

        result = st.session_state.get("last_simulation")
        if result is None:
            st.info("Choose a planet and vehicle, then select Run simulation.")
        else:
            previous = st.session_state.get("last_simulation_settings", {})
            vehicle_config = load_vehicle(previous.get("vehicle", settings["vehicle"]))
            landing_criteria = load_landing_criteria("landing_criteria")
            st.caption(
                f"Policy: {result['policy']} · Steps: {result['steps']} · "
                f"Reward: {result['reward']:.2f}"
            )
            render_simulation_view_streamlit(
                result["frame"],
                result["info"],
                result["outcome"],
                result["reward"],
                False,
                vehicle_config,
                landing_criteria,
            )
            render_telemetry_grid(result["info"], vehicle_config)
            render_landing_gear(result["info"], vehicle_config)
            render_outcome_banner(result["outcome"], result["info"], result["reward"])

    with evaluation_tab:
        render_evaluation_results()

    with info_tab:
        st.header("About AeroPilot")
        st.write(
            "AeroPilot is a Python-based, 2D planetary landing simulator for "
            "reusable vertical-landing rockets and spacecraft landers."
        )
        st.markdown(
            "- **Planetary bodies:** Earth, Moon, and Mars\n"
            "- **Simulation:** Configurable 2D physics environment\n"
            "- **Control:** PPO agents through Stable-Baselines3\n"
            "- **Evaluation:** Reproducible episodes and landing metrics"
        )
        st.warning(
            "AeroPilot is an engineering research simulator. Its simplified "
            "physics are not validated for real-world flight control."
        )


if __name__ == "__main__":
    main()
