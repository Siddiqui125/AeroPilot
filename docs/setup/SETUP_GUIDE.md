# AeroPilot Setup Guide

**Project:** AeroPilot — Autonomous Rocket Landing Simulator  
**Version:** 0.1.0  
**Python:** 3.11+  
**OS:** macOS, Linux, Windows

---

## 1. Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.11+ | Required by `pyproject.toml` (`requires-python = ">=3.11"`) |
| pip | 26+ | Comes with Python 3.11 |
| Git | 2.0+ | For cloning the repository |
| Disk space | ~2 GB | For dependencies (torch ~150 MB, scipy, streamlit, etc.) |

---

## 2. Clone the Repository

```bash
git clone https://github.com/Siddiqui125/AeroPilot.git
cd AeroPilot
```

---

## 3. Install Dependencies

### Option A: Using pip (recommended for most users)

```bash
# Install the package in editable mode with dev dependencies
pip install -e ".[dev]"

# Or install base dependencies only
pip install -e .
```

**Dev dependencies include:** pytest, pytest-cov, hypothesis, ruff, mypy, pre-commit

### Option B: Using uv (project standard)

```bash
# Install uv if not already installed
pip install uv

# Sync all dependencies including dev extras
uv sync --all-extras
```

> **Note:** `uv sync` was the project's preferred method but may fail on macOS x86_64 due to torch wheel compatibility. If you encounter this, use `pip install -e ".[dev]"` instead.

---

## 4. Verify Installation

```bash
# Check that the package is importable
PYTHONPATH=src python3 -c "import aeropilot; print(aeropilot.__version__)"

# Show available planets and vehicles
PYTHONPATH=src python3 -m aeropilot.cli info

# Show version
PYTHONPATH=src python3 -m aeropilot.cli version
```

Expected output:
```
AeroPilot v0.1.0
Git: <commit-hash>
Python: 3.11.x
```

---

## 5. Run a Quick Simulation

Test the environment with a random policy:

```bash
PYTHONPATH=src python3 -c "
from aeropilot.env import AeroPilotEnv
import numpy as np

env = AeroPilotEnv(planet='moon', vehicle='rocket_vtv', render_mode='rgb_array')
obs, info = env.reset(seed=42)

for i in range(200):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        print(f'Outcome: {info[\"outcome\"]}, Reward: {info[\"episode_reward\"]:.1f}')
        break

env.close()
"
```

Expected: The episode will terminate with an outcome (SUCCESS, HARD_LANDING, CRASH, TIP_OVER, ABORT_FUEL, or TIMEOUT).

---

## 6. Train an Agent

Train a PPO agent using Stable-Baselines3:

```bash
# Train PPO on Moon with rocket_vtv (default config)
PYTHONPATH=src python3 -m aeropilot.cli train --config configs/train_ppo.yaml

# Train with custom output directory
PYTHONPATH=src python3 -m aeropilot.cli train --config configs/train_ppo.yaml --output experiments/my_run

# Train on Earth with rocket
PYTHONPATH=src python3 -m aeropilot.cli train --config configs/train_ppo.yaml --output experiments/earth_run
```

> **Note:** Training 1M timesteps takes ~30 minutes on an M2 Mac or RTX 3060 GPU. The model is saved to `experiments/{timestamp}_{hash}/model.zip`.

---

## 7. Evaluate a Trained Model

Evaluate a trained model over 100 episodes with statistical rigor:

```bash
# Evaluate with default 100 episodes, fixed seeds 0-99
PYTHONPATH=src python3 -m aeropilot.cli eval \
    --model experiments/20260115_143022_abc123/model.zip \
    --episodes 100

# Evaluate on a specific planet/vehicle
PYTHONPATH=src python3 -m aeropilot.cli eval \
    --model experiments/.../model.zip \
    --planet earth \
    --vehicle rocket_vtv \
    --episodes 100
```

Output includes:
- Success rate with 95% confidence interval
- Crash rate, hard landing rate, tip-over rate, abort fuel rate
- Mean/std final velocity, attitude, and reward

---

## 8. Launch the Dashboard

Open the browser-based Streamlit dashboard:

```bash
PYTHONPATH=src python3 -m aeropilot.cli dashboard
```

The dashboard opens at `http://localhost:8501` and provides:
- Real-time simulation view with live telemetry
- Config selectors (planet, vehicle, model, seed)
- Episode outcome banner with color coding
- Evaluation results browser with summary statistics

Press `Ctrl+C` to stop the dashboard.

---

## 9. Run the Test Suite

```bash
# Run all tests
PYTHONPATH=src python3 -m pytest tests/ -v

# Run specific test files
PYTHONPATH=src python3 -m pytest tests/test_config.py tests/test_env.py -v

# Run dashboard tests
PYTHONPATH=src python3 -m pytest tests/test_dashboard.py -v
```

**Expected:** 44 tests passing (18 config + 23 env + 3 dashboard)

---

## 10. Linting and Type Checking

```bash
# Lint
ruff check src/

# Format check
ruff format --check src/

# Type check (strict mode)
mypy src/aeropilot
```

---

## 11. Directory Structure After Installation

```
AeroPilot/
├── configs/          # YAML configs (planets, vehicles, landing, training)
├── docs/             # Documentation (setup, architecture, physics, testing)
├── experiments/      # Generated output (gitignored: model.zip, logs)
├── src/aeropilot/    # Source code
├── tests/            # Test suite
├── pyproject.toml    # Package configuration
├── uv.lock           # Locked dependency versions
├── .gitignore        # Git ignore rules
├── LICENSE           # MIT License
└── README.md         # Project overview
```

---

## 12. Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'aeropilot'` | Run with `PYTHONPATH=src` prefix, or install with `pip install -e .` |
| `No space left on device` | Free disk space (clear `~/Library/Caches`, `pip cache purge`) |
| Torch NumPy warning | Torch 2.2.2 compiled against NumPy 1.x; warning is benign, functionality works |
| `uv sync` fails on macOS x86_64 | Use `pip install -e ".[dev]"` instead |
| Dashboard won't launch | Ensure `streamlit` is installed: `pip install streamlit` |

---

## 13. Support

- **Repository:** https://github.com/Siddiqui125/AeroPilot
- **Issues:** Use GitHub Issues for bugs and feature requests
- **License:** MIT License
