"""Experiment storage utilities."""

from pathlib import Path
from typing import Optional
import json
import shutil
from datetime import datetime


EXPERIMENTS_DIR = Path("experiments")


def create_experiment_dir(config_hash: str) -> Path:
    """Create timestamped experiment directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    exp_dir = EXPERIMENTS_DIR / f"{timestamp}_{config_hash}"
    exp_dir.mkdir(parents=True, exist_ok=True)
    return exp_dir


def save_config(config: dict, exp_dir: Path):
    """Save resolved config to experiment directory."""
    with open(exp_dir / "config.yaml", "w") as f:
        import yaml
        yaml.dump(config, f, sort_keys=False)


def save_metrics(metrics: dict, exp_dir: Path):
    """Save metrics to experiment directory."""
    with open(exp_dir / "metrics.json", "w") as f:
        json.dump(metrics, f, indent=2, default=str)


def save_model(model_path: Path, exp_dir: Path, copy: bool = True):
    """Save or link model to experiment directory."""
    if copy:
        shutil.copy2(model_path, exp_dir / "model.zip")
    else:
        # Create symlink (Windows compatible)
        try:
            (exp_dir / "model.zip").symlink_to(model_path.resolve())
        except OSError:
            shutil.copy2(model_path, exp_dir / "model.zip")


def list_experiments() -> list[dict]:
    """List all experiments with summary info."""
    if not EXPERIMENTS_DIR.exists():
        return []

    experiments = []
    for exp_dir in sorted(EXPERIMENTS_DIR.iterdir(), reverse=True):
        if not exp_dir.is_dir():
            continue

        summary = {}
        summary_file = exp_dir / "summary.json"
        if summary_file.exists():
            with open(summary_file) as f:
                summary = json.load(f)

        experiments.append({
            "dir": exp_dir.name,
            "path": str(exp_dir),
            "timestamp": exp_dir.name.split("_")[0] if "_" in exp_dir.name else "",
            "config_hash": exp_dir.name.split("_")[1] if "_" in exp_dir.name else "",
            "summary": summary,
        })

    return experiments


def get_experiment(exp_name: str) -> Optional[Path]:
    """Get experiment directory by name."""
    exp_dir = EXPERIMENTS_DIR / exp_name
    if exp_dir.exists():
        return exp_dir
    return None


def delete_experiment(exp_name: str) -> bool:
    """Delete an experiment directory."""
    exp_dir = get_experiment(exp_name)
    if exp_dir:
        shutil.rmtree(exp_dir)
        return True
    return False