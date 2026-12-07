"""Configuration loading and validation utilities."""

from pathlib import Path
from typing import Any, Type, TypeVar
import yaml
from pydantic import BaseModel, ValidationError

from .planetary import PlanetProfile
from .vehicle import VehicleConfig
from .landing import LandingCriteria
from .training import TrainingConfig

T = TypeVar("T", bound=BaseModel)


class ConfigError(Exception):
    """Configuration loading error."""
    pass


def get_config_dir() -> Path:
    """Get config directory, works from both package and test contexts."""
    # Try package-relative first
    pkg_config = Path(__file__).parent.parent.parent.parent / "configs"
    if pkg_config.exists():
        return pkg_config
    # Fallback: try current working directory
    cwd_config = Path.cwd() / "configs"
    if cwd_config.exists():
        return cwd_config
    # Fallback: try parent of cwd (when running from tests/)
    parent_config = Path.cwd().parent / "configs"
    if parent_config.exists():
        return parent_config
    return pkg_config  # Default, will raise appropriate error


CONFIG_DIR = get_config_dir()


def load_yaml(path: Path) -> dict[str, Any]:
    """Load YAML file as dict."""
    try:
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        if data is None:
            return {}
        return data
    except FileNotFoundError:
        raise ConfigError(f"Config file not found: {path}")
    except yaml.YAMLError as e:
        raise ConfigError(f"Invalid YAML in {path}: {e}")


def load_model(model_class: Type[T], path: Path) -> T:
    """Load and validate YAML config as Pydantic model."""
    data = load_yaml(path)
    try:
        return model_class(**data)
    except ValidationError as e:
        errors = []
        for err in e.errors():
            loc = " -> ".join(str(x) for x in err["loc"])
            errors.append(f"  {loc}: {err['msg']}")
        raise ConfigError(f"Validation failed for {path}:\n" + "\n".join(errors))


def load_planet(name: str) -> PlanetProfile:
    """Load planetary profile by name (e.g., 'earth', 'moon', 'mars')."""
    path = CONFIG_DIR / "planets" / f"{name.lower()}.yaml"
    return load_model(PlanetProfile, path)


def load_vehicle(name: str) -> VehicleConfig:
    """Load vehicle config by name (e.g., 'rocket_vtv', 'lander')."""
    path = CONFIG_DIR / "vehicles" / f"{name.lower()}.yaml"
    return load_model(VehicleConfig, path)


def load_landing_criteria(name: str = "landing_criteria") -> LandingCriteria:
    """Load landing criteria config."""
    path = CONFIG_DIR / f"{name}.yaml"
    return load_model(LandingCriteria, path)


def load_training_config(name: str = "train_ppo") -> TrainingConfig:
    """Load training config."""
    path = CONFIG_DIR / f"{name}.yaml"
    return load_model(TrainingConfig, path)


def merge_configs(base: BaseModel, override: dict[str, Any]) -> BaseModel:
    """Merge override dict into base model, returning new instance."""
    base_dict = base.model_dump()
    _deep_merge(base_dict, override)
    return type(base)(**base_dict)


def _deep_merge(base: dict, override: dict) -> None:
    """Recursively merge override into base."""
    for key, value in override.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value


def resolve_training_config(config: TrainingConfig) -> tuple[PlanetProfile, VehicleConfig, LandingCriteria]:
    """Resolve all environment configs from training config."""
    planet = load_planet(config.env_planet)
    vehicle = load_vehicle(config.env_vehicle)
    landing = load_landing_criteria(config.env_landing_criteria)
    return planet, vehicle, landing