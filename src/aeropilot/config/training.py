"""Training configuration models."""

from pydantic import BaseModel, Field


class PPOConfig(BaseModel):
    """PPO hyperparameters."""

    algorithm: str = Field(default="PPO", description="Algorithm name")
    policy: str = Field(default="MlpPolicy", description="Policy network type")
    total_timesteps: int = Field(default=1_000_000, gt=0, description="Total training timesteps")
    learning_rate: float = Field(default=3e-4, gt=0, description="Learning rate")
    n_steps: int = Field(default=2048, gt=0, description="Steps per rollout")
    batch_size: int = Field(default=64, gt=0, description="Minibatch size")
    n_epochs: int = Field(default=10, gt=0, description="Epochs per rollout")
    gamma: float = Field(default=0.99, ge=0, le=1, description="Discount factor")
    gae_lambda: float = Field(default=0.95, ge=0, le=1, description="GAE lambda")
    clip_range: float = Field(default=0.2, gt=0, le=1, description="PPO clip range")
    ent_coef: float = Field(default=0.01, ge=0, description="Entropy coefficient")
    vf_coef: float = Field(default=0.5, ge=0, description="Value function coefficient")
    max_grad_norm: float = Field(default=0.5, gt=0, description="Max gradient norm")
    seed: int = Field(default=42, ge=0, description="Random seed")
    device: str = Field(default="auto", description="Device (auto, cpu, cuda)")

    model_config = {"extra": "forbid"}


class TrainingConfig(BaseModel):
    """Complete training configuration."""

    ppo: PPOConfig = Field(default_factory=PPOConfig, description="PPO hyperparameters")

    # Environment config
    env_planet: str = Field(default="moon", description="Planet config name (moon, earth, mars)")
    env_vehicle: str = Field(default="rocket_vtv", description="Vehicle config name")
    env_landing_criteria: str = Field(default="landing_criteria", description="Landing criteria config name")
    env_render_mode: str | None = Field(default=None, description="Render mode (human, rgb_array, None)")
    env_max_episode_steps: int = Field(default=1000, gt=0, description="Max steps per episode")

    # Logging
    tensorboard_log: str = Field(default="experiments/tensorboard", description="TensorBoard log directory")
    checkpoint_freq: int = Field(default=100_000, gt=0, description="Checkpoint frequency [steps]")
    eval_freq: int = Field(default=50_000, gt=0, description="Evaluation frequency [steps]")
    eval_episodes: int = Field(default=10, gt=0, description="Episodes per evaluation")

    model_config = {"extra": "forbid"}