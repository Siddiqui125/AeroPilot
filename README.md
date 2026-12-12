# AeroPilot

**An engineering-focused autonomous rocket landing simulator using reinforcement learning, physics-based simulation, and autonomous flight control.**

AeroPilot simulates autonomous descent and safe landing of reusable vertical-landing rockets and spacecraft landers across configurable planetary bodies (Earth, Moon, Mars). The project demonstrates the complete engineering process: requirements → architecture → implementation → testing → documentation.

> **Project status:** Phase 7 complete — Full test suite (44/44 pass), documentation and release ready  
> **Next milestone:** Phase 6 — Testing & Validation  
> **Repository:** [Siddiqui125/AeroPilot](https://github.com/Siddiqui125/AeroPilot)

---

## Vision

Build an engineering simulation platform where a user can:
- Configure planetary body, vehicle, and landing conditions
- Train an autonomous RL agent (PPO via Stable-Baselines3)
- Watch the agent attempt a landing with live telemetry
- Evaluate performance over statistically rigorous episode batches
- Reproduce any experiment from saved configuration and seeds

---

## Current Capabilities (Phase 3 Complete)

| Area | Status |
|------|--------|
| **Planetary profiles** | Earth, Moon, Mars — gravity, atmosphere, wind, surface properties |
| **Vehicle configs** | Falcon 9-style VTV rocket + Apollo LM-style lander (mass, inertia, engines, legs, TVC/RCS) |
| **Physics** | 2D planar, fixed 1/60s timestep, RK4 integration, inverse-square gravity, exponential atmosphere, Dryden wind, spring-damper legs, simplified plume interaction |
| **Landing criteria** | 8 measurable thresholds → 7 outcome classifications (SUCCESS, HARD_LANDING, CRASH, TIP_OVER, ABORT_*) |
| **Observation space** | 21D continuous (pos, vel, angle, propellant, legs, wind, atm, mass, phase) |
| **Action spaces** | 2D continuous (throttle + gimbal) for rocket / 3D continuous (main + RCS pitch/yaw) for lander |
| **Reward function** | Physics-informed dense shaping + terminal rewards aligned to engineering criteria |
| **Training** | PPO (SB3) with SubprocVecEnv, checkpoint/eval callbacks, TensorBoard logging |
| **Evaluation** | 100 episodes, fixed seed set (0–99), Wilson score CI, bootstrap CI, outcome breakdown |
| **Dashboard** | Streamlit — simulation view, live telemetry, config selectors, results browser |
| **Experiment storage** | File-based `experiments/{timestamp}_{hash}/` with config, metrics, model, logs |

---

## Demo

### Quick Start

```bash
# Clone and install
git clone https://github.com/Siddiqui125/AeroPilot
cd AeroPilot
pip install -e .

# Run a quick simulation with random policy
python -c "
from aeropilot.env import AeroPilotEnv
import numpy as np

env = AeroPilotEnv(planet='earth', vehicle='rocket_vtv', render_mode='rgb_array')
obs, info = env.reset(seed=42)
for i in range(200):
    action = env.action_space.sample()  # Random action
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        print(f'Outcome: {info[\"outcome\"]}, Reward: {info[\"episode_reward\"]:.1f}')
        break
env.close()
"
```

### Train an Agent

```bash
# Train PPO on Earth with rocket_vtv (8 parallel envs)
PYTHONPATH=src python -m aeropilot.cli train --config configs/train_ppo.yaml

# Or with custom output directory
PYTHONPATH=src python -m aeropilot.cli train --config configs/train_ppo.yaml --output experiments/my_run
```

### Evaluate a Trained Model

```bash
# Evaluate with 100 episodes, fixed seeds, statistical rigor
PYTHONPATH=src python -m aeropilot.cli eval --model experiments/20260115_143022_abc123/model.zip --episodes 100

# Output: success rate with 95% CI, outcome breakdown, final state stats
```

### Launch Dashboard

```bash
# Opens browser at http://localhost:8501
PYTHONPATH=src python -m aeropilot.cli dashboard
```

**Dashboard features:**
- Real-time simulation view (60 FPS matplotlib rendering)
- Live telemetry: position, velocity, angle, fuel, leg status
- Config selectors: planet, vehicle, trained model, seed
- Episode outcome banner with color coding
- Evaluation results browser with summary statistics

### Check System Info

```bash
# Show available planets, vehicles, and configs
PYTHONPATH=src python -m aeropilot.cli info

# Show version
PYTHONPATH=src python -m aeropilot.cli version
```

---

## Development Phases

| Phase | Focus | Deliverable | Status |
|-------|-------|-------------|--------|
| 1. Discovery | Problem, vision, goals, boundaries | Project proposal | ✅ **Approved** |
| 2. Requirements | Users, use cases, FR/NFR, acceptance criteria | Requirements specification | ✅ **Approved** |
| 3. Architecture | Environment, state/action model, reward, components, data flow | Technical design + Implementation | ✅ **Complete** |
| 4. UI/UX Design | Simulation, controls, telemetry, results experience | Interface design | ✅ **Complete** |
| 5. Dashboard Implementation | Integrate simulation, telemetry, evaluation and dashboard controls | Working Streamlit dashboard | ✅ **Complete** |
| 6. Testing & Validation | Unit, integration, reproducibility and performance tests | Test & evaluation report | ✅ **Complete** |
| 7. Documentation & Release | Setup guide, architecture, measured results and demo | Portfolio-ready release | ✅ **Complete** |

---

## Technical Stack (Baselined)

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Language | Python 3.11+ | Simulation & ML ecosystem |
| Environment API | Gymnasium (`gymnasium.Env`) | Standard RL interface |
| Physics | Custom 2D (NumPy/SciPy) | Full control, documented assumptions |
| RL Library | Stable-Baselines3 (PPO) | Mature, well-documented, Gymnasium-native |
| Config | YAML + Pydantic validation | Type-safe, human-readable |
| Dashboard | Streamlit | Pure Python, browser-based, auto-reload |
| Testing | Pytest + hypothesis | Property-based testing for physics |
| Packaging | `uv` / `pyproject.toml` | Fast, reproducible installs |
| Experiment tracking | File-based (JSON/YAML/CSV) | Simple, git-friendly, no DB |

---

## Repository Structure

```
AeroPilot/
├── configs/
│   ├── planets/           # Earth, Moon, Mars YAML profiles
│   ├── vehicles/          # Rocket VTV, Lander YAML configs
│   ├── landing_criteria.yaml
│   └── train_ppo.yaml
├── docs/
│   ├── proposal/
│   │   └── PROJECT_PROPOSAL.md
│   ├── requirements/
│   │   └── REQUIREMENTS_DRAFT.md
│   ├── architecture/
│   │   └── ARCHITECTURE.md
│   ├── design/            # Phase 4 output
│   └── testing/           # Phase 5 output
├── experiments/           # Generated: timestamp_hash/{config,metrics,model,logs}
├── src/
│   └── aeropilot/
│       ├── __init__.py
│       ├── config/        # Pydantic models, YAML loading
│       ├── env/           # AeroPilotEnv (Gymnasium), physics, reward
│       ├── agent/         # Training, evaluation, model I/O
│       ├── eval/          # Batch evaluation, statistics, CI
│       ├── dashboard/     # Streamlit app
│       └── cli.py         # aeropilot train/eval/dashboard
├── tests/
│   ├── test_physics.py
│   ├── test_reward.py
│   ├── test_config.py
│   └── test_env.py
├── AGENTS.md              # AI agent instructions
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Quick Start

```bash
# Install
uv sync                    # or: pip install -e .

# Train baseline agent
PYTHONPATH=src python -m aeropilot.cli train --config configs/train_ppo.yaml

# Evaluate (100 episodes, fixed seeds)
PYTHONPATH=src python -m aeropilot.cli eval --model experiments/.../model.zip --episodes 100

# Launch dashboard
PYTHONPATH=src python -m aeropilot.cli dashboard        # opens Streamlit in browser
```

---

## Success Metrics (To Be Baselined During Phase 6)

| Metric | Target (Hypothesis) |
|--------|---------------------|
| Landing success rate (Moon, rocket) | ≥ 80% |
| Landing success rate (Earth, rocket) | ≥ 60% |
| Landing success rate (Mars, lander) | ≥ 50% |
| Mean final vertical speed (success) | < 1.5 m/s |
| Mean final horizontal speed (success) | < 0.3 m/s |
| Mean final attitude (success) | < 1.5° |
| Training time (1M steps, M2/RTX3060) | < 30 min |
| Evaluation time (100 episodes) | < 60 s |

*Targets will be validated against measured baselines, not invented.*

---

## Documentation

- [Project Proposal (Phase 1)](docs/proposal/PROJECT_PROPOSAL.md)
- [Requirements Specification (Phase 2)](docs/requirements/REQUIREMENTS_DRAFT.md)
- [Architecture Design (Phase 3)](docs/architecture/ARCHITECTURE.md)
- [UI/UX Design (Phase 4)](docs/design/) — *in progress*

---

## Working Principles

- Make design decisions explicit and record rationale in `docs/decisions/`
- Keep experiments reproducible: documented configs, seeds, versions, model checkpoints
- Separate simulation, agent logic, visualization, and evaluation into distinct modules
- Test behavior and report limitations honestly — no cherry-picked demos
- Build incrementally, reviewing each phase before moving to the next
- Physics transparency: document units, assumptions, simplifications, known limitations

---

## License

MIT License — see `LICENSE` for details.

---

## References

- [Farama Foundation Gymnasium](https://github.com/Farama-Foundation/Gymnasium)
- [Stable-Baselines3 Documentation](https://stable-baselines3.readthedocs.io/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [NASA Technical Standards for Landing Systems](https://standards.nasa.gov/)