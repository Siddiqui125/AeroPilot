"""Evaluation Pipeline for AeroPilot.

Runs batch episodes with fixed seeds, computes statistics with bootstrap CI.
"""

from pathlib import Path
from typing import Optional, List
from dataclasses import dataclass, asdict
import json
import numpy as np
from scipy import stats

import gymnasium as gym
from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor

from ..config import load_planet, load_vehicle, load_landing_criteria
from ..env import AeroPilotEnv


@dataclass
class EpisodeMetrics:
    """Metrics for a single evaluation episode."""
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
    """Aggregate statistics across evaluation episodes."""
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

    # Final state statistics (successful episodes only)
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
    """Complete evaluation result."""
    config_hash: str
    model_path: str
    git_commit: str
    timestamp: str
    per_episode: List[EpisodeMetrics]
    aggregates: AggregateMetrics


class EvaluationRunner:
    """Runs batch evaluation of a trained model."""

    def __init__(
        self,
        model_path: Path,
        planet: str = "earth",
        vehicle: str = "rocket_vtv",
        landing_criteria: str = "landing_criteria",
        max_episode_steps: int = 1000,
        n_episodes: int = 100,
        seed_set: Optional[List[int]] = None,
        deterministic: bool = True,
    ):
        self.model_path = Path(model_path)
        self.planet_name = planet
        self.vehicle_name = vehicle
        self.landing_criteria_name = landing_criteria
        self.max_episode_steps = max_episode_steps
        self.n_episodes = n_episodes
        self.seed_set = seed_set or list(range(n_episodes))
        self.deterministic = deterministic

        # Load configs for reproducibility
        self.planet = load_planet(planet)
        self.vehicle = load_vehicle(vehicle)
        self.landing_criteria = load_landing_criteria(landing_criteria)

        # Load model
        self.model = PPO.load(model_path)

    def run(self) -> EvaluationResult:
        """Run evaluation across all seeds."""
        print(f"Evaluating {self.model_path}")
        print(f"Planet: {self.planet_name}, Vehicle: {self.vehicle_name}")
        print(f"Episodes: {self.n_episodes}, Seeds: {self.seed_set[:5]}...")

        per_episode = []

        for i, seed in enumerate(self.seed_set[:self.n_episodes]):
            env = AeroPilotEnv(
                planet=self.planet_name,
                vehicle=self.vehicle_name,
                landing_criteria=self.landing_criteria_name,
                render_mode=None,
                max_episode_steps=self.max_episode_steps,
            )
            env = Monitor(env)

            obs, _ = env.reset(seed=seed)
            episode_reward = 0.0
            episode_length = 0
            done = False

            # Track final state
            final_info = {}

            while not done:
                action, _ = self.model.predict(obs, deterministic=self.deterministic)
                obs, reward, terminated, truncated, info = env.step(action)
                episode_reward += reward
                episode_length += 1
                done = terminated or truncated
                final_info = info

            # Extract final state
            metrics = EpisodeMetrics(
                seed=seed,
                episode_reward=episode_reward,
                episode_length=episode_length,
                outcome=final_info.get("outcome", "UNKNOWN"),
                final_pos_x=final_info.get("pos_x", 0.0),
                final_pos_z=final_info.get("pos_z", 0.0),
                final_vel_x=final_info.get("vel_x", 0.0),
                final_vel_z=final_info.get("vel_z", 0.0),
                final_angle_deg=np.rad2deg(final_info.get("angle", 0.0)),
                fuel_consumed_frac=1.0 - final_info.get("propellant_frac", 1.0),
                max_leg_stroke_frac=max(
                    final_info.get("leg_stroke_left", 0.0),
                    final_info.get("leg_stroke_right", 0.0)
                ),
                all_legs_contact=final_info.get("leg_contact_left", False) and
                                final_info.get("leg_contact_right", False),
            )
            per_episode.append(metrics)

            if (i + 1) % 20 == 0:
                print(f"  Completed {i + 1}/{self.n_episodes} episodes")

            env.close()

        aggregates = self._compute_aggregates(per_episode)
        return EvaluationResult(
            config_hash=self._compute_config_hash(),
            model_path=str(self.model_path),
            git_commit=self._get_git_commit(),
            timestamp=self._get_timestamp(),
            per_episode=per_episode,
            aggregates=aggregates,
        )

    def _compute_aggregates(self, episodes: List[EpisodeMetrics]) -> AggregateMetrics:
        """Compute aggregate statistics with bootstrap confidence intervals."""
        n = len(episodes)
        outcomes = [e.outcome for e in episodes]

        # Outcome rates with Wilson score interval (better for proportions)
        def wilson_ci(count: int, total: int, confidence: float = 0.95):
            if total == 0:
                return 0.0, 0.0, 0.0
            from statsmodels.stats.proportion import proportion_confint
            low, high = proportion_confint(count, total, alpha=1-confidence, method="wilson")
            return count / total, low, high

        success_count = outcomes.count("SUCCESS")
        hard_landing_count = outcomes.count("HARD_LANDING")
        crash_count = outcomes.count("CRASH")
        tip_over_count = outcomes.count("TIP_OVER")
        abort_fuel_count = outcomes.count("ABORT_FUEL")
        abort_control_count = outcomes.count("ABORT_CONTROL")
        timeout_count = outcomes.count("TIMEOUT")

        success_rate, success_ci_low, success_ci_high = wilson_ci(success_count, n)

        # Reward statistics
        rewards = [e.episode_reward for e in episodes]
        mean_reward = np.mean(rewards)
        std_reward = np.std(rewards, ddof=1)
        median_reward = np.median(rewards)

        # Bootstrap CI for mean reward
        reward_ci_low, reward_ci_high = self._bootstrap_ci(rewards, np.mean)

        # Final state statistics (successful episodes only)
        success_episodes = [e for e in episodes if e.outcome == "SUCCESS"]
        if success_episodes:
            mean_final_vel_z = np.mean([e.final_vel_z for e in success_episodes])
            std_final_vel_z = np.std([e.final_vel_z for e in success_episodes], ddof=1)
            mean_final_vel_x = np.mean([abs(e.final_vel_x) for e in success_episodes])
            std_final_vel_x = np.std([abs(e.final_vel_x) for e in success_episodes], ddof=1)
            mean_final_angle_deg = np.mean([abs(e.final_angle_deg) for e in success_episodes])
            std_final_angle_deg = np.std([abs(e.final_angle_deg) for e in success_episodes], ddof=1)
        else:
            mean_final_vel_z = std_final_vel_z = 0.0
            mean_final_vel_x = std_final_vel_x = 0.0
            mean_final_angle_deg = std_final_angle_deg = 0.0

        # Fuel statistics
        fuel_consumed = [e.fuel_consumed_frac for e in episodes]
        mean_fuel = np.mean(fuel_consumed)
        std_fuel = np.std(fuel_consumed, ddof=1)

        # Leg statistics
        leg_strokes = [e.max_leg_stroke_frac for e in episodes]
        mean_leg = np.mean(leg_strokes)
        std_leg = np.std(leg_strokes, ddof=1)

        return AggregateMetrics(
            n_episodes=n,
            n_seeds=len(set(e.seed for e in episodes)),
            success_rate=success_rate,
            success_rate_ci_low=success_ci_low,
            success_rate_ci_high=success_ci_high,
            hard_landing_rate=hard_landing_count / n,
            crash_rate=crash_count / n,
            tip_over_rate=tip_over_count / n,
            abort_fuel_rate=abort_fuel_count / n,
            abort_control_rate=abort_control_count / n,
            timeout_rate=timeout_count / n,
            mean_reward=mean_reward,
            std_reward=std_reward,
            median_reward=median_reward,
            reward_ci_low=reward_ci_low,
            reward_ci_high=reward_ci_high,
            mean_final_vel_z=mean_final_vel_z,
            std_final_vel_z=std_final_vel_z,
            mean_final_vel_x=mean_final_vel_x,
            std_final_vel_x=std_final_vel_x,
            mean_final_angle_deg=mean_final_angle_deg,
            std_final_angle_deg=std_final_angle_deg,
            mean_fuel_consumed_frac=mean_fuel,
            std_fuel_consumed_frac=std_fuel,
            mean_max_leg_stroke_frac=mean_leg,
            std_max_leg_stroke_frac=std_leg,
        )

    def _bootstrap_ci(self, data: List[float], statistic, confidence: float = 0.95, n_bootstrap: int = 10000):
        """Compute bootstrap confidence interval."""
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

    def _compute_config_hash(self) -> str:
        """Hash of environment configuration."""
        import hashlib
        config_str = json.dumps({
            "planet": self.planet.model_dump(),
            "vehicle": self.vehicle.model_dump(),
            "landing_criteria": self.landing_criteria.model_dump(),
        }, sort_keys=True, default=str)
        return hashlib.sha256(config_str.encode()).hexdigest()[:12]

    def _get_git_commit(self) -> str:
        """Get current git commit."""
        try:
            import subprocess
            return subprocess.check_output(
                ["git", "rev-parse", "HEAD"], text=True
            ).strip()
        except Exception:
            return "unknown"

    def _get_timestamp(self) -> str:
        """ISO timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()


def save_evaluation(result: EvaluationResult, output_dir: Path):
    """Save evaluation result to experiment directory."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save full result
    with open(output_dir / "evaluation.json", "w") as f:
        json.dump(asdict(result), f, indent=2, default=str)

    # Save summary for quick reading
    summary = {
        "config_hash": result.config_hash,
        "model_path": result.model_path,
        "git_commit": result.git_commit,
        "timestamp": result.timestamp,
        "n_episodes": result.aggregates.n_episodes,
        "success_rate": result.aggregates.success_rate,
        "success_rate_95ci": [result.aggregates.success_rate_ci_low,
                              result.aggregates.success_rate_ci_high],
        "mean_reward": result.aggregates.mean_reward,
        "reward_95ci": [result.aggregates.reward_ci_low,
                        result.aggregates.reward_ci_high],
    }
    with open(output_dir / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Evaluate AeroPilot model")
    parser.add_argument("--model", type=Path, required=True, help="Path to model.zip")
    parser.add_argument("--planet", type=str, default="earth", help="Planet name")
    parser.add_argument("--vehicle", type=str, default="rocket_vtv", help="Vehicle name")
    parser.add_argument("--landing-criteria", type=str, default="landing_criteria")
    parser.add_argument("--episodes", type=int, default=100, help="Number of episodes")
    parser.add_argument("--output", type=Path, default=None, help="Output directory")
    parser.add_argument("--deterministic", action="store_true", default=True)
    args = parser.parse_args()

    if args.output is None:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        args.output = Path(f"experiments/eval_{timestamp}")

    runner = EvaluationRunner(
        model_path=args.model,
        planet=args.planet,
        vehicle=args.vehicle,
        landing_criteria=args.landing_criteria,
        n_episodes=args.episodes,
        deterministic=args.deterministic,
    )

    result = runner.run()
    save_evaluation(result, args.output)

    # Print summary
    agg = result.aggregates
    print(f"\n{'='*50}")
    print(f"EVALUATION SUMMARY")
    print(f"{'='*50}")
    print(f"Episodes:     {agg.n_episodes}")
    print(f"Success Rate: {agg.success_rate:.1%} (95% CI: {agg.success_rate_ci_low:.1%} - {agg.success_rate_ci_high:.1%})")
    print(f"Crash Rate:   {agg.crash_rate:.1%}")
    print(f"Hard Landing: {agg.hard_landing_rate:.1%}")
    print(f"Tip Over:     {agg.tip_over_rate:.1%}")
    print(f"Abort Fuel:   {agg.abort_fuel_rate:.1%}")
    print(f"Mean Reward:  {agg.mean_reward:.2f} (95% CI: {agg.reward_ci_low:.2f} - {agg.reward_ci_high:.2f})")
    if agg.n_episodes > 0 and agg.success_rate > 0:
        print(f"Final Vel Z:  {agg.mean_final_vel_z:.2f} ± {agg.std_final_vel_z:.2f} m/s")
        print(f"Final Vel X:  {agg.mean_final_vel_x:.2f} ± {agg.std_final_vel_x:.2f} m/s")
        print(f"Final Angle:  {agg.mean_final_angle_deg:.2f} ± {agg.std_final_angle_deg:.2f} deg")
    print(f"Results saved to: {args.output}")