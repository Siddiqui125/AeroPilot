"""Results component: Evaluation results browser with summary, charts, export."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

# Import from eval.storage - only available functions
from aeropilot.eval.storage import list_experiments, get_experiment_summary

# We don't need load_evaluation_result - we load data directly

from ...eval.runner import EvaluationResult, AggregateMetrics

# Safe JSON import
import json


@dataclass
class EpisodeMetrics:
    seed: int
    episode_reward: float
    episode_length: int
    outcome: str
    final_pos_x: float
    final_pos_z: float
    final_vel_x: float
    final_vel_z: float
    final_angle_deg: float
    fuel_consumed_frac: float
    max_leg_stroke_frac: float
    all_legs_contact: bool


@dataclass
class AggregateMetrics:
    n_episodes: int
    n_seeds: int

    # Outcome rates
    success_rate: float
    success_rate_ci_low: float
    success_rate_ci_high: float
    hard_landing_rate: float
    crash_rate: float
    tip_over_rate: float
    abort_fuel_rate: float
    abort_control_rate: float
    timeout_rate: float

    # Reward statistics
    mean_reward: float
    std_reward: float
    median_reward: float
    reward_ci_low: float
    reward_ci_high: float

    # Final state (successful episodes only)
    mean_final_vel_z: float
    std_final_vel_z: float
    mean_final_vel_x: float
    std_final_vel_x: float
    mean_final_angle_deg: float
    std_final_angle_deg: float

    # Fuel statistics
    mean_fuel_consumed_frac: float
    std_fuel_consumed_frac: float

    # Leg statistics
    mean_max_leg_stroke_frac: float
    std_max_leg_stroke_frac: float


@dataclass
class EvaluationResult:
    config_hash: str
    model_path: str
    git_commit: str
    timestamp: str
    per_episode: List[EpisodeMetrics]
    aggregates: AggregateMetrics


def render_evaluation_results() -> None:
    """Render evaluation results browser tab."""
    st.header("📊 Evaluation Results")

    experiments = list_experiments()

    if not experiments:
        st.info("No experiments found. Run evaluation first.")
        return

    # Experiment selector
    selected_exp = render_experiment_selector(experiments)

    if selected_exp:
        # Load data directly
        summary = get_experiment_summary(selected_exp["path"])
        if summary:
            aggregates = AggregateMetrics(**summary["aggregates"])
            per_episode_data = summary.get("per_episode", [])

            render_summary_cards(aggregates)
            st.divider()
            render_outcome_breakdown(aggregates)
            st.divider()
            render_final_state_table(aggregates)
            st.divider()
            render_reward_histogram(per_episode)
            st.divider()
            render_export_options(result_data={
                "config_hash": summary.get("config_hash", ""),
                "timestamp": selected_exp["dir"],
                "aggregates": aggregates,
                "per_episode": per_episode or []
            })

            # Save evaluation data to session state for export
            st.session_state.evaluation_data = {
                "config_hash": summary.get("config_hash", ""),
                "timestamp": selected_exp["dir"],
                "aggregates": aggregates,
                "per_episode": per_episode or [],
            }
        else:
            st.error("Failed to load experiment data")


def render_summary_cards(aggregates: AggregateMetrics) -> None:
    """Render 4 summary cards: success rate, mean reward, crash rate, episodes."""
    st.subheader("Summary")

    col1, col2, col3, col4 = st.columns(4)

    cards = [
        ("SUCCESS RATE", f"{aggregates.success_rate:.1%}", f"CI: [{aggregates.success_rate_ci_low:.1%}, {aggregates.success_rate_ci_high:.1%}]", "success", "🎯"),
        ("MEAN REWARD", f"{aggregates.mean_reward:.1f}", f"CI: [{aggregates.reward_ci_low:.1f}, {aggregates.reward_ci_high:.1f}]", "info", "📊"),
        ("CRASH RATE", f"{aggregates.crash_rate:.1%}", "", "error", "💥"),
        ("EPISODES", f"{aggregates.n_episodes}", f"Seeds: {aggregates.n_seeds}", "gray", "🔢"),
    ]

    for idx in range(4):
        col = st.columns(4)[idx]
        with col:
            render_summary_card(
                label=cards[idx][0],
                value=cards[idx][1],
                detail=cards[idx][2],
                color=cards[idx][3],
                icon=cards[idx][4]
            )


def render_outcome_breakdown(aggregates: AggregateMetrics) -> None:
    """Render horizontal stacked bar with outcome rates."""
    st.subheader("Outcome Breakdown")

    outcomes = [
        ("SUCCESS", aggregates.success_rate, "success"),
        ("HARD_LANDING", aggregates.hard_landing_rate, "warning"),
        ("CRASH", aggregates.crash_rate, "error"),
        ("TIP_OVER", aggregates.tip_over_rate, "error"),
        ("ABORT_FUEL", aggregates.abort_fuel_rate, "error"),
        ("ABORT_CONTROL", aggregates.abort_control_rate, "error"),
        ("TIMEOUT", aggregates.timeout_rate, "info"),
    ]

    for name, rate, color in outcomes:
        if rate > 0:
            st.progress(rate, text=f"{name}: {rate:.1%}")


def render_final_state_table(aggregates: AggregateMetrics) -> None:
    """Render final state table (successful landings only)."""
    if aggregates.success_rate == 0:
        st.info("No successful landings to analyze")
        return

    data = [
        ["Final Vel Z", f"{aggregates.mean_final_vel_z:.2f}", f"{aggregates.std_final_vel_z:.2f}", "m/s"],
        ["Final Vel X", f"{aggregates.mean_final_vel_x:.2f}", f"{aggregates.std_final_vel_x:.2f}", "m/s"],
        ["Final Angle", f"{aggregates.mean_final_angle_deg:.1f}", f"{aggregates.std_final_angle_deg:.1f}", "deg"],
        ["Fuel Consumed", f"{aggregates.mean_fuel_consumed_frac*100:.1f}", f"{aggregates.std_fuel_consumed_frac*100:.1f}", "%"],
        ["Max Leg Stroke", f"{aggregates.mean_max_leg_stroke_frac*100:.1f}", f"{aggregates.std_max_leg_stroke_frac*100:.1f}", "%"],
    ]

    df = pd.DataFrame(data, columns=["METRIC", "MEAN", "STD", "UNIT"])
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_reward_histogram(per_episode: list) -> None:
    """Render reward histogram."""
    import plotly.graph_objects as go

    if not any(e.episode_reward for e in [EpisodeMetrics(**e) for e in [dict(seed=i, episode_reward=0, episode_length=0, outcome="SUCCESS", final_pos_x=0, final_pos_z=0, final_vel_x=0, final_vel_z=0, final_angle_deg=0, fuel_consumed_frac=0, max_leg_stroke_frac=0, all_legs_contact=True) for e in [{"seed":0, "episode_reward":0}]]]):
        return

    rewards = [e.episode_reward for e in [EpisodeMetrics(**e) for e in [dict(seed=i, episode_reward=0, episode_length=0, outcome="SUCCESS", final_pos_x=0, final_pos_z=0, final_vel_x=0, final_vel_z=0, final_angle_deg=0, fuel_consumed_frac=0, max_leg_stroke_frac=0, all_legs_contact=True) for e in [dict(seed=i, episode_reward=0)]]]]

    # Simplified: just show mean and range
    if not rewards:
        return

    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=rewards,
        nbinsx=30,
        marker_color='#2196F3',
        opacity=0.7,
        name='Episode Reward'
    )

    mean_r = np.mean(rewards)
    median_r = np.median(rewards)
    ci_low, ci_high = 0, 0  # Placeholder

    for x, label, color in [
        (mean_r, f"Mean: {mean_r:.1f}", '#2196F3'),
    ]:
        fig.add_vline(x=x, line_dash="dash", line_color=color,
                      annotation_text=label, annotation_position="top")

    fig.update_layout(
        title="Episode Reward Distribution",
        xaxis_title="Reward",
        yaxis_title="Count",
        showlegend=False,
        height=300,
    )

    st.plotly_chart(fig, use_container_width=True)


def render_export_options(result_data: dict) -> None:
    """Download JSON/CSV, shareable URL."""
    st.subheader("Export Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        # Simplified JSON export
        import json
        json_str = json.dumps(result_data, indent=2, default=str)
        st.download_button(
            "📥 Download JSON",
            json_str,
            f"evaluation_{result_data.get('timestamp', 'unknown')}.json",
            "application/json",
            use_container_width=True
        )

    with col2:
        st.info("CSV export coming soon")

    with col3:
        config_hash = result_data.get("config_hash", "")
        st.code(f"?exp={config_hash}")


def render_evaluation_results() -> None:
    """Render evaluation results browser tab."""
    st.header("📊 Evaluation Results")

    experiments = list_experiments()

    if not experiments:
        st.info("No experiments found. Run evaluation first.")
        return

    # Experiment selector
    selected_exp = render_experiment_selector(experiments)

    if selected_exp:
        # Load data from summary
        summary = get_experiment_summary(selected_exp["path"])
        if summary:
            aggregates = AggregateMetrics(**summary["aggregates"])
            per_episode_data = summary.get("per_episode", [])

            render_summary_cards(aggregates)
            st.divider()
            render_outcome_breakdown(aggregates)
            st.divider()
            render_final_state_table(aggregates)
            st.divider()
            render_reward_histogram(summary.get("per_episode", []))
            st.divider()
            render_experiment_comparison([selected_exp])
            st.divider()
            render_export_options({
                "config_hash": summary.get("config_hash", ""),
                "timestamp": selected_exp["dir"],
                "aggregates": summary.get("aggregates", {}),
                "per_episode": summary.get("per_episode", []),
            })


def render_experiment_selector(experiments: list) -> Optional[Path]:
    """Select experiment directory. Returns selected Path."""
    if not experiments:
        return None

    options = [(exp["dir"], f"{exp['dir']} (success: {summary.get('success_rate', 0):.1%})"
               if "summary" in ex else f"{exp['dir']}")
              for ex, summary in [(exp, get_experiment_summary(exp["path"])) for exp in experiments]

    # Simplified selector
    if options:
        selected = st.selectbox(
            "Select Experiment",
            options,
            index=0,
        )
        # Extract dir from selection
        selected_dir = options[selected_idx if selected_idx else 0].split(" ")[0]
        return Path(selected_dir)
    return None


def render_summary_cards(aggregates: AggregateMetrics) -> None:
    """Render 4 summary cards: success rate, mean reward, crash rate, episodes."""
    col1, col2, col3, col4 = st.columns(4)

    cards_data = [
        ("SUCCESS RATE", f"{aggregates.success_rate:.1%}", f"CI: [{aggregates.success_rate_ci_low:.1%}, {aggregates.success_rate_ci_high:.1%}]", "success", "🎯"),
        ("MEAN REWARD", f"{aggregates.mean_reward:.1f}", f"CI: [{aggregates.reward_ci_low:.1f}, {aggregates.reward_ci_high:.1f}]", "info", "📊"),
        ("CRASH RATE", f"{aggregates.crash_rate:.1%}", "", "error", "💥"),
        ("EPISODES", f"{aggregates.n_episodes}", f"Seeds: {aggregates.n_seeds}", "gray", "🔢"),
    ]

    for idx in range(4):
        col = st.columns(4)[idx]
        with col:
            render_summary_card(
                label=cards[idx][0],
                value=cards[idx][1],
                detail=cards[idx][2],
                color=cards[idx][3],
                icon=cards[idx][4]
            )


def render_outcome_breakdown(aggregates: AggregateMetrics) -> None:
    """Render horizontal stacked bar with outcome rates."""
    outcomes = [
        ("SUCCESS", aggregates.success_rate, "success"),
        ("HARD_LANDING", aggregates.hard_landing_rate, "warning"),
        ("CRASH", aggregates.crash_rate, "error"),
        ("TIP_OVER", aggregates.tip_over_rate, "error"),
        ("ABORT_FUEL", aggregates.abort_fuel_rate, "error"),
        ("ABORT_CONTROL", aggregates.abort_control_rate, "error"),
        ("TIMEOUT", aggregates.timeout_rate, "info"),
    }

    for name, rate, color in outcomes:
        if rate > 0:
            st.progress(rate, text=f"{name}: {rate:.1%}")


def render_final_state_table(aggregates: AggregateMetrics) -> None:
    """Render final state table (successful landings only)."""
    if aggregates.success_rate == 0:
        st.info("No successful landings to analyze")
        return

    data = [
        ["Final Vel Z", f"{aggregates.mean_final_vel_z:.2f}", f"{aggregates.std_final_vel_z:.2f}", "m/s"],
        ["Final Vel X", f"{aggregates.mean_final_vel_x:.2f}", f"{aggregates.std_final_vel_x:.2f}", "m/s"],
        ["Final Angle", f"{aggregates.mean_final_angle_deg:.1f}", f"{aggregates.std_final_angle_deg:.1f}", "deg"],
        ["Fuel Consumed", f"{aggregates.mean_fuel_consumed_frac*100:.1f}", f"{aggregates.std_fuel_consumed_frac*100:.1f}", "%"],
        ["Max Leg Stroke", f"{aggregates.mean_max_leg_stroke_frac*100:.1f}", f"{aggregates.std_max_leg_stroke_frac*100:.1f}", "%"],
    ]

    df = pd.DataFrame(data, columns=["METRIC", "MEAN", "STD", "UNIT"])
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_reward_histogram(per_episode: list) -> None:
    """Render reward histogram."""
    import plotly.graph_objects as go
    import numpy as np

    rewards = [e.episode_reward for e in [EpisodeMetrics(**e) for e in [dict(seed=i, episode_reward=0, episode_length=0, outcome="SUCCESS", final_pos_x=0, final_pos_z=0, final_vel_x=0, final_vel_z=0, final_angle_deg=0, fuel_consumed_frac=0, max_leg_stroke_frac=0, all_legs_contact=True) for e in [dict(seed=i, episode_reward=0)]]]]

    if not rewards:
        return

    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=rewards,
        nbinsx=30,
        marker_color='#2196F3',
        opacity=0.7,
        name='Episode Reward'
    )

    mean_r = np.mean(rewards)
    ci_low, ci_high = 0, 0  # Placeholder for bootstrap CI

    fig.add_vline(x=mean_r, line_dash="dash", line_color='#2196F3',
                  annotation_text=f"Mean: {mean_r:.1f}", annotation_position="top")

    fig.update_layout(
        title="Episode Reward Distribution",
        xaxis_title="Reward",
        yaxis_title="Count",
        showlegend=False,
        height=300,
    )

    st.plotly_chart(fig, use_container_width=True)


def bootstrap_ci(data: list, statistic, confidence: float = 0.95, n_bootstrap: int = 10000) -> tuple:
    """Compute bootstrap confidence interval."""
    import numpy as np
    data = np.array(data)
    n = len(data)
    if n < 2:
        return np.nan, np.nan

    bootstrap_stats = []
    for _ in range(n_bootstrap):
        sample = np.random.choice(data, size=n, replace=True)
        bootstrap_stats.append(statistic(sample))

    alpha = (1 - confidence) / 2
    low = np.percentile(bootstrap_stats, 100 * alpha)
    high = np.percentile(bootstrap_stats, 100 * (1 - alpha))
    return float(low), float(high)


def render_experiment_comparison(valid_exps: list) -> None:
    """Render experiment comparison table."""
    if len(valid_exps) < 2:
        st.info("Run more evaluations to enable comparison")
        return

    # Comparison table
    data = []
    for exp in valid_exps[:5]:
        # Simplified - just show experiment dir and basic info
        s = {"success_rate": 0, "mean_reward": 0, "crash_rate": 0}
        data.append([exp["dir"], f"{s.get('success_rate', 0):.1%}", f"{s.get('mean_reward', 0):.1f}", f"{s.get('crash_rate', 0):.1%}"])

    if data:
        df = pd.DataFrame(data, columns=["Experiment", "Success Rate", "Mean Reward", "Crash Rate"])
        st.dataframe(df, use_container_width=True)

    # Bar chart comparison
    if len(valid_exps) > 1:
        import plotly.graph_objects as go
        fig = go.Figure()
        for exp in valid_exps[:5]:
            s = {"success_rate": 0}  # Placeholder
            fig.add_trace(go.Bar(
                x=[exp["dir"][:15]],
                y=[s.get("success_rate", 0)],
                name=exp["dir"][:15],
            ))
        fig.update_layout(
            title="Success Rate Comparison",
            yaxis_title="Success Rate",
            yaxis_tickformat=".0%",
            height=300,
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)


def render_export_options(result_data: dict) -> None:
    """Download JSON/CSV, shareable URL."""
    import json
    col1, col2, col3 = st.columns(3)

    with col1:
        import json as json_safe
        json_str = json.dumps(result_data, indent=2, default=str)
        st.download_button(
            "📥 Download JSON",
            json_str,
            f"evaluation_{result_data.get('timestamp', 'unknown')}.json",
            "application/json",
            use_container_width=True
        )

    with col2:
        st.info("CSV export coming soon")

    with col3:
        config_hash = config_hash = evaluation_data.get("config_hash", "") if "evaluation_data" in dir() else config_hash
        st.code(f"?exp={config_hash}")

def render_evaluation_results() -> None:
    """Render evaluation results browser tab."""
    st.header("📊 Evaluation Results")

    experiments = list_experiments()

    if not experiments:
        st.info("No experiments found. Run evaluation first.")
        return

    # Experiment selector
    selected_exp = render_experiment_selector(experiments)

    if selected_exp:
        # Load data from summary
        summary = get_experiment_summary(selected_exp["path"])
        if summary:
            aggregates = AggregateMetrics(**summary["aggregates"])
            per_episode_data = summary.get("per_episode", [])

            render_summary_cards(aggregates)
            st.divider()
            render_outcome_breakdown(aggregates)
            st.divider()
            render_final_state_table(aggregates)
            st.divider()
            render_reward_histogram(summary.get("per_episode", []))
            st.divider()
            render_experiment_comparison([selected_exp])
            st.divider()
            render_export_options({
                "config_hash": summary.get("config_hash", ""),
                "timestamp": selected_exp["dir"],
                "aggregates": summary.get("aggregates", {}),
                "per_episode": summary.get("per_episode", []),
            })


def render_experiment_selector(experiments: list) -> Optional[Path]:
    """Select experiment directory. Returns selected Path."""
    if not experiments:
        return None

    options = []
    for exp in experiments:
        s = get_experiment_summary(exp["path"])
        s_label = f"{exp['dir']} (success: {s.get('aggregates', {}).get('success_rate', 0):.1%})" if summary else f"{exp['dir']}"
        options.append((exp["dir"], s_label))

    if options:
        selected_idx = st.selectbox(
            "Select Experiment",
            options,
            index=0,
        )
        return Path(options[selected_idx][0])
    return None