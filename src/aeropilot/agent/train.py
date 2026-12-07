"""PPO Training Pipeline for AeroPilot.

Uses Stable-Baselines3 with SubprocVecEnv for parallel training.
Implements checkpointing, evaluation callbacks, and TensorBoard logging.
"""

from pathlib import Path
from typing import Optional
import json
import subprocess
import sys

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import (
    BaseCallback,
    CheckpointCallback,
    EvalCallback,
    CallbackList,
)
from stable_baselines3.common.vec_env import SubprocVecEnv, VecMonitor
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.utils import set_random_seed

from ..config import TrainingConfig, load_planet, load_vehicle, load_landing_criteria
from ..env import AeroPilotEnv


def make_env(planet_name: str, vehicle_name: str, landing_criteria_name: str,
             max_episode_steps: int, seed: int, rank: int = 0):
    """Factory function for creating vectorized environments."""
    def _init():
        env = AeroPilotEnv(
            planet=planet_name,
            vehicle=vehicle_name,
            landing_criteria=landing_criteria_name,
            render_mode=None,
            max_episode_steps=max_episode_steps,
        )
        env = Monitor(env)  # For episode statistics
        env.reset(seed=seed + rank)
        return env
    set_random_seed(seed + rank)
    return _init


class TensorboardCallback(BaseCallback):
    """Custom callback for logging additional metrics to TensorBoard."""

    def __init__(self, verbose: int = 0):
        super().__init__(verbose)
        self.episode_rewards = []
        self.episode_lengths = []
        self.outcomes = []

    def _on_step(self) -> bool:
        # Log episode info when episodes complete
        if len(self.locals.get("infos", [])) > 0:
            for info in self.locals["infos"]:
                if "episode" in info:
                    ep_info = info["episode"]
                    self.episode_rewards.append(ep_info["r"])
                    self.episode_lengths.append(ep_info["l"])

                    # Log to TensorBoard
                    self.logger.record("rollout/ep_rew_mean", np.mean(self.episode_rewards[-100:]))
                    self.logger.record("rollout/ep_len_mean", np.mean(self.episode_lengths[-100:]))

                    # Track outcomes if available
                    if "outcome" in info:
                        self.outcomes.append(info["outcome"])
                        if len(self.outcomes) >= 100:
                            recent = self.outcomes[-100:]
                            for outcome in ["SUCCESS", "HARD_LANDING", "CRASH", "TIP_OVER",
                                            "ABORT_FUEL", "ABORT_CONTROL", "TIMEOUT"]:
                                rate = recent.count(outcome) / len(recent)
                                self.logger.record(f"outcomes/{outcome.lower()}_rate", rate)
        return True


def train_ppo(
    config: TrainingConfig,
    output_dir: Path,
    n_envs: int = 8,
    device: str = "auto",
) -> Path:
    """
    Train PPO agent with AeroPilot environment.

    Args:
        config: TrainingConfig with all hyperparameters and environment settings
        output_dir: Directory to save checkpoints, logs, and final model
        n_envs: Number of parallel environments (SubprocVecEnv)
        device: Device for training ("auto", "cpu", "cuda")

    Returns:
        Path to final model.zip
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Resolve environment configs
    planet = load_planet(config.env_planet)
    vehicle = load_vehicle(config.env_vehicle)
    landing_criteria = load_landing_criteria(config.env_landing_criteria)

    # Save resolved config for reproducibility
    resolved_config = {
        "planet": planet.model_dump(),
        "vehicle": vehicle.model_dump(),
        "landing_criteria": landing_criteria.model_dump(),
        "training": config.model_dump(),
        "n_envs": n_envs,
    }
    with open(output_dir / "resolved_config.json", "w") as f:
        json.dump(resolved_config, f, indent=2, default=str)

    # Get git commit for traceability
    try:
        git_commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip()
        resolved_config["git_commit"] = git_commit
    except Exception:
        resolved_config["git_commit"] = "unknown"

    # Create vectorized environment
    env_fns = [
        make_env(
            planet_name=config.env_planet,
            vehicle_name=config.env_vehicle,
            landing_criteria_name=config.env_landing_criteria,
            max_episode_steps=config.env_max_episode_steps,
            seed=config.ppo.seed,
            rank=i,
        )
        for i in range(n_envs)
    ]
    vec_env = SubprocVecEnv(env_fns, start_method="spawn")
    vec_env = VecMonitor(vec_env)  # For episode statistics

    # Create evaluation environment (single, deterministic)
    eval_env = AeroPilotEnv(
        planet=config.env_planet,
        vehicle=config.env_vehicle,
        landing_criteria=config.env_landing_criteria,
        render_mode=None,
        max_episode_steps=config.env_max_episode_steps,
    )
    eval_env = Monitor(eval_env)

    # Initialize PPO model
    model = PPO(
        policy=config.ppo.policy,
        env=vec_env,
        learning_rate=config.ppo.learning_rate,
        n_steps=config.ppo.n_steps,
        batch_size=config.ppo.batch_size,
        n_epochs=config.ppo.n_epochs,
        gamma=config.ppo.gamma,
        gae_lambda=config.ppo.gae_lambda,
        clip_range=config.ppo.clip_range,
        ent_coef=config.ppo.ent_coef,
        vf_coef=config.ppo.vf_coef,
        max_grad_norm=config.ppo.max_grad_norm,
        seed=config.ppo.seed,
        device=device,
        tensorboard_log=str(output_dir / "tensorboard"),
        verbose=1,
    )

    # Callbacks
    checkpoint_callback = CheckpointCallback(
        save_freq=config.checkpoint_freq // n_envs,  # Adjust for vectorized env
        save_path=str(output_dir / "checkpoints"),
        name_prefix="ppo_aeropilot",
        save_replay_buffer=False,
        save_vecnormalize=False,
    )

    eval_callback = EvalCallback(
        eval_env,
        best_model_save_path=str(output_dir / "best_model"),
        log_path=str(output_dir / "eval_logs"),
        eval_freq=config.eval_freq // n_envs,
        n_eval_episodes=config.eval_episodes,
        deterministic=True,
        render=False,
    )

    tensorboard_callback = TensorboardCallback()

    callbacks = CallbackList([checkpoint_callback, eval_callback, tensorboard_callback])

    # Train
    print(f"Starting training: {config.ppo.total_timesteps} timesteps")
    print(f"Environments: {n_envs} parallel")
    print(f"Output: {output_dir}")

    model.learn(
        total_timesteps=config.ppo.total_timesteps,
        callback=callbacks,
        progress_bar=True,
    )

    # Save final model
    final_model_path = output_dir / "model.zip"
    model.save(final_model_path)

    # Save metadata
    metadata = {
        "total_timesteps": config.ppo.total_timesteps,
        "config_hash": _config_hash(resolved_config),
        "git_commit": resolved_config.get("git_commit", "unknown"),
        "seed": config.ppo.seed,
        "n_envs": n_envs,
        "final_model": str(final_model_path),
    }
    with open(output_dir / "metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    # Cleanup
    vec_env.close()
    eval_env.close()

    print(f"Training complete. Model saved to: {final_model_path}")
    return final_model_path


def _config_hash(config_dict: dict) -> str:
    """Generate short hash of config for experiment tracking."""
    import hashlib
    config_str = json.dumps(config_dict, sort_keys=True, default=str)
    return hashlib.sha256(config_str.encode()).hexdigest()[:12]


if __name__ == "__main__":
    import argparse
    from ..config.loader import load_training_config

    parser = argparse.ArgumentParser(description="Train PPO agent for AeroPilot")
    parser.add_argument("--config", type=Path, default="configs/train_ppo.yaml",
                        help="Path to training config YAML")
    parser.add_argument("--output", type=Path, default=None,
                        help="Output directory (default: experiments/{timestamp}_{hash})")
    parser.add_argument("--n-envs", type=int, default=8,
                        help="Number of parallel environments")
    parser.add_argument("--device", type=str, default="auto",
                        help="Device: auto, cpu, cuda")
    args = parser.parse_args()

    config = load_training_config(args.config.stem)

    if args.output is None:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        config_hash = _config_hash({"planet": config.env_planet, "vehicle": config.env_vehicle})
        args.output = Path(f"experiments/{timestamp}_{config_hash}")

    train_ppo(config, args.output, n_envs=args.n_envs, device=args.device)