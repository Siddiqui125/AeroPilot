"""Configuration system for AeroPilot."""

from .planetary import PlanetProfile, AtmosphereModel, WindModel, DensityModel, GravityModel
from .vehicle import VehicleConfig, VehicleType, EngineConfig, LegConfig, RCSConfig
from .landing import LandingCriteria, LandingOutcome
from .training import TrainingConfig, PPOConfig
from .loader import merge_configs, ConfigError, load_planet, load_vehicle, load_landing_criteria, load_training_config

__all__ = [
    "PlanetProfile",
    "AtmosphereModel",
    "WindModel",
    "DensityModel",
    "GravityModel",
    "VehicleConfig",
    "VehicleType",
    "EngineConfig",
    "LegConfig",
    "RCSConfig",
    "LandingCriteria",
    "LandingOutcome",
    "TrainingConfig",
    "PPOConfig",
    "merge_configs",
    "ConfigError",
    "load_planet",
    "load_vehicle",
    "load_landing_criteria",
    "load_training_config",
]
