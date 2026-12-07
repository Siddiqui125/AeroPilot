"""Model evaluation utilities."""

from pathlib import Path
from typing import Optional
import gymnasium as gym

from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor

from ..env import AeroPilotEnv


def evaluate_model(
    model_path: Path,
    planet: str = "earth",
    vehicle: str = "rocket_vtv",
    landing_criteria: str = "landing_criteria",
    n_episodes: int = 10,
    deterministic: bool = True,
    render: bool = False,
) -> dict:
    """
    Evaluate a trained model for a small number of episodes.

    Args:
        model_path: Path to model.zip
        planet: Planet name
        vehicle: Vehicle name
        landing_criteria: Landing criteria config name
        n_episodes: Number of episodes to run
        deterministic: Use deterministic policy
        render: Render episodes

    Returns:
        Dict with episode rewards, lengths, outcomes
    """
    model = PPO.load(model_path)

    env = AeroPilotEnv(
        planet=planet,
        vehicle=vehicle,
        landing_criteria=landing_criteria,
        render_mode="human" if render else None,
    )
    env = Monitor(env)

    rewards = []
    lengths = []
    outcomes = []

    for episode in range(n_episodes):
        obs, _ = env.reset()
        episode_reward = 0.0
        episode_length = 0
        done = False

        while not done:
            action, _ = model.predict(obs, deterministic=deterministic)
            obs, reward, terminated, truncated, info = env.step(action)
            episode_reward += reward
            episode_length += 1
            done = terminated or truncated

        rewards.append(episode_reward)
        lengths.append(episode_length)
        outcomes.append(info.get("outcome", "UNKNOWN"))

    env.close()

    return {
        "rewards": rewards,
        "lengths": lengths,
        "outcomes": outcomes,
        "mean_reward": sum(rewards) / len(rewards),
        "mean_length": sum(lengths) / len(lengths),
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--planet", type=str, default="earth")
    parser.add_argument("--vehicle", type=str, default="rocket_vtv")
    parser.add_argument("--episodes", type=int, default=10)
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()

    result = evaluate_model(
        model_path=args.model,
        planet=args.planet,
        vehicle=args.vehicle,
        n_episodes=args.episodes,
        render=args.render,
    )

    print(f"Mean reward: {result['mean_reward']:.2f}")
    print(f"Mean length: {result['mean_length']:.1f}")
    print(f"Outcomes: {result['outcomes']}")