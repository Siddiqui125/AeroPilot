"""Evaluation results browser for saved AeroPilot experiments."""

import json
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from aeropilot.eval.storage import list_experiments


def load_experiment_payload(experiment_path: str | Path) -> dict[str, Any] | None:
    """Load the full evaluation payload written by save_evaluation()."""
    evaluation_file = Path(experiment_path) / "evaluation.json"
    if not evaluation_file.is_file():
        return None
    try:
        with evaluation_file.open(encoding="utf-8") as file:
            payload = json.load(file)
    except (OSError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def _value(record: dict[str, Any], key: str, default: Any = 0) -> Any:
    """Read a metric from a JSON record with a safe default."""
    value = record.get(key, default)
    return default if value is None else value


def render_evaluation_results() -> None:
    """Render summaries and charts from persisted evaluation results."""
    st.header("Evaluation results")
    experiments = list_experiments()
    if not experiments:
        st.info("No experiments found. Run an evaluation to populate this page.")
        return

    available = [item for item in experiments if item.get("path")]
    if not available:
        st.info("No readable experiment directories were found.")
        return

    selected = st.selectbox(
        "Select experiment",
        available,
        format_func=lambda item: item.get("dir", "Unnamed experiment"),
        key="evaluation_experiment",
    )
    payload = load_experiment_payload(selected["path"])
    if payload is None:
        st.warning(
            "This experiment does not contain evaluation.json. "
            "Run the evaluation command again to save detailed episode metrics."
        )
        summary = selected.get("summary") or {}
        if summary:
            st.metric("Success rate", f"{_value(summary, 'success_rate'):.1%}")
            st.metric("Episodes", int(_value(summary, "n_episodes")))
        return

    aggregates = payload.get("aggregates") or {}
    episodes = payload.get("per_episode") or []
    if not isinstance(aggregates, dict):
        st.error("The experiment aggregate metrics have an invalid format.")
        return

    st.caption(
        f"Planet/vehicle configuration hash: {payload.get('config_hash', 'unknown')} · "
        f"Git commit: {payload.get('git_commit', 'unknown')}"
    )
    st.subheader("Summary")
    metrics = [
        ("Success rate", "success_rate", ".1%"),
        ("Crash rate", "crash_rate", ".1%"),
        ("Mean reward", "mean_reward", ".2f"),
        ("Episodes", "n_episodes", "d"),
    ]
    columns = st.columns(4)
    for column, (label, key, fmt) in zip(columns, metrics):
        value = _value(aggregates, key)
        column.metric(label, format(value, fmt))

    st.subheader("Landing outcomes")
    outcome_keys = (
        "success_rate",
        "hard_landing_rate",
        "crash_rate",
        "tip_over_rate",
        "abort_fuel_rate",
        "abort_control_rate",
        "timeout_rate",
    )
    outcome_data = [
        {"Outcome": key.removesuffix("_rate").replace("_", " ").title(),
         "Rate": float(_value(aggregates, key))}
        for key in outcome_keys
    ]
    st.bar_chart(pd.DataFrame(outcome_data).set_index("Outcome"))

    st.subheader("Successful landing state")
    final_metrics = [
        ("Vertical velocity", "mean_final_vel_z", "std_final_vel_z", "m/s"),
        ("Horizontal velocity", "mean_final_vel_x", "std_final_vel_x", "m/s"),
        ("Attitude", "mean_final_angle_deg", "std_final_angle_deg", "deg"),
        ("Fuel consumed", "mean_fuel_consumed_frac", "std_fuel_consumed_frac", "%"),
        ("Maximum leg stroke", "mean_max_leg_stroke_frac", "std_max_leg_stroke_frac", "%"),
    ]
    table = []
    for label, mean_key, std_key, unit in final_metrics:
        mean = float(_value(aggregates, mean_key))
        std = float(_value(aggregates, std_key))
        if unit == "%":
            mean, std = mean * 100, std * 100
        table.append({"Metric": label, "Mean": mean, "Std. deviation": std, "Unit": unit})
    st.dataframe(pd.DataFrame(table), hide_index=True, width="stretch")

    st.subheader("Episode reward distribution")
    rewards = [
        float(item["episode_reward"])
        for item in episodes
        if isinstance(item, dict) and item.get("episode_reward") is not None
    ]
    if rewards:
        reward_frame = pd.DataFrame({"Episode reward": rewards})
        figure = px.histogram(reward_frame, x="Episode reward", nbins=30)
        figure.update_layout(height=320, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(figure, width="stretch")
    else:
        st.info("Per-episode reward data is not available for this experiment.")

    st.subheader("Episode details")
    if episodes:
        st.dataframe(pd.DataFrame(episodes), hide_index=True, width="stretch")
    else:
        st.info("No per-episode records were saved.")

    export_data = json.dumps(payload, indent=2)
    st.download_button(
        "Download evaluation JSON",
        data=export_data,
        file_name=f"{selected.get('dir', 'evaluation')}.json",
        mime="application/json",
        width="content",
    )
    if episodes:
        st.download_button(
            "Download episode metrics CSV",
            data=pd.DataFrame(episodes).to_csv(index=False),
            file_name=f"{selected.get('dir', 'evaluation')}_episodes.csv",
            mime="text/csv",
            width="content",
        )
