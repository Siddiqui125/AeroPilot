"""Model I/O utilities for AeroPilot."""

from pathlib import Path
from typing import Any
import json
import zipfile

from stable_baselines3 import PPO
from stable_baselines3.common.save_util import load_from_zip_file


def save_model(
    model: PPO,
    path: Path,
    metadata: dict[str, Any],
) -> None:
    """
    Save model with metadata.

    Args:
        model: Trained PPO model
        path: Output path (should end in .zip)
        metadata: Dict with config_hash, git_commit, seed, etc.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Save model using SB3's built-in method
    model.save(path)

    # Save metadata alongside
    meta_path = path.with_suffix(".json")
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2, default=str)


def load_model(
    path: Path,
    env=None,
    device: str = "auto",
) -> tuple[PPO, dict[str, Any]]:
    """
    Load model and metadata.

    Args:
        path: Path to model.zip
        env: Optional environment for loading (for continued training)
        device: Device to load model on

    Returns:
        Tuple of (model, metadata)
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Model not found: {path}")

    # Load model
    model = PPO.load(path, env=env, device=device)

    # Load metadata if exists
    meta_path = path.with_suffix(".json")
    metadata = {}
    if meta_path.exists():
        with open(meta_path, "r") as f:
            metadata = json.load(f)

    return model, metadata


def load_model_raw(path: Path) -> dict[str, Any]:
    """Load raw data from model zip for inspection."""
    with zipfile.ZipFile(path, "r") as f:
        return {name: f.read(name) for name in f.namelist()}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--inspect", action="store_true")
    args = parser.parse_args()

    if args.inspect:
        data = load_model_raw(args.model)
        for name, content in data.items():
            print(f"{name}: {len(content)} bytes")
    else:
        model, meta = load_model(args.model)
        print(f"Model loaded: {model}")
        print(f"Metadata: {json.dumps(meta, indent=2)}")