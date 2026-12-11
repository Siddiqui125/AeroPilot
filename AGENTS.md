# AGENTS.md — AI Agent Instructions for AeroPilot

This document provides authoritative context for AI coding assistants working on AeroPilot. **Read this first before making any changes.**

---

## Project Context

**AeroPilot** is an engineering-focused autonomous rocket landing simulator. It simulates descent and landing of reusable vertical-landing rockets and spacecraft landers on Earth, Moon, and Mars using a custom 2D physics environment and reinforcement learning (PPO via Stable-Baselines3).

**Current Phase:** Phase 6 — Testing & Validation (next)  
**Completed Phases:** Phase 1 (Discovery), Phase 2 (Requirements), Phase 3 (Architecture & core implementation), Phase 4 (UI/UX Design), Phase 5 (Dashboard implementation).

---

## Authoritative Documents (Read These First)

| Document | Purpose |
|----------|---------|
| `README.md` | Project overview, status, stack, quick start, demo |
| `docs/proposal/PROJECT_PROPOSAL.md` | Phase 1: Vision, goals, constraints, risks |
| `docs/requirements/REQUIREMENTS_DRAFT.md` | **Phase 2: Complete approved requirements** — all FRs, NFRs, UC, acceptance criteria |
| `docs/architecture/ARCHITECTURE.md` | **Phase 3: Technical architecture** — module breakdown, data flows, interfaces |
| `docs/design/README.md` | **Phase 4: Design index** — wireframes, telemetry, simulation, results, style guide, components |
| `docs/project/PROJECT_STATUS.md` | Current phase, progress, blockers, next actions |
| `docs/project/DECISIONS.md` | Decision log with rationale |
| `docs/project/ROADMAP.md` | Phases and milestone tracking |

---

## Key Technical Decisions (Baselined)

| Decision | Resolution | Reference |
|----------|------------|-----------|
| Planetary bodies | Earth, Moon, Mars | REQ §4.1.1 |
| Simulation dimension | 2D planar (x-z) | REQ FR-ENV-12 |
| Vehicle types | Rocket VTV + Spacecraft lander | REQ FR-ENV-13 |
| Physics timestep | Fixed 1/60s, RK4 | REQ §4.1.3 |
| Gravity model | Inverse-square | REQ §4.1.3 |
| Atmosphere | Exponential (Earth, Mars) | REQ §4.1.3 |
| Wind model | Dryden spectrum | REQ FR-ENV-17 |
| Observation space | 21D continuous | REQ §4.2 |
| Rocket action space | 2D continuous (throttle, gimbal) | REQ §4.3.1 |
| Lander action space | 3D continuous (main, RCS pitch, yaw) | REQ §4.3.2 |
| Reward function | Physics-informed dense + terminal | REQ §4.4 |
| RL Algorithm | PPO (Stable-Baselines3) | REQ FR-AG-01 |
| Dashboard | Streamlit | REQ FR-UI (Decision #2) |
| Training interface | CLI (`aeropilot train`) | REQ (Decision #3) |
| Experiment storage | File-based `experiments/{ts}_{hash}/` | REQ (Decision #4) |
| Config format | YAML + Pydantic validation | REQ FR-ENV-09, NFR-12 |

---

## Module Structure (Implemented ✅)

```
src/aeropilot/
├── __init__.py
├── config/              # Pydantic models, YAML loading, validation ✅
│   ├── __init__.py
│   ├── planetary.py     # PlanetProfile, AtmosphereModel, WindModel
│   ├── vehicle.py       # VehicleConfig, EngineConfig, LegConfig
│   ├── landing.py       # LandingCriteria, OutcomeClassification
│   ├── training.py      # TrainingConfig, PPO hyperparameters
│   └── loader.py        # load_config(), validate(), merge()
├── env/                 # Gymnasium environment, physics, reward ✅
│   ├── __init__.py
│   ├── aeropilot_env.py # AeroPilotEnv (gymnasium.Env)
│   ├── physics.py       # 2D dynamics, RK4 integration, forces
│   ├── reward.py        # compute_reward(), terminal/dense components
│   ├── rendering.py     # human/rgb_array render modes
│   └── spaces.py        # ObservationSpace, ActionSpace definitions
├── agent/               # Training, evaluation, model I/O ✅
│   ├── __init__.py
│   ├── train.py         # train_ppo(), callbacks, logging
│   ├── evaluate.py      # evaluate_model(), batch episodes
│   ├── model_io.py      # save/load with metadata
│   └── baselines.py     # Random agent, PID heuristic baselines (stub)
├── eval/                # Batch evaluation, statistics ✅
│   ├── __init__.py
│   ├── runner.py        # EvaluationRunner, fixed seed sets
│   ├── statistics.py    # Aggregates, bootstrap CI, significance
│   └── storage.py       # Experiment persistence (file-based)
├── dashboard/           # Streamlit dashboard with modular components ✅
│   ├── __init__.py
│   ├── app.py           # Main Streamlit entry
│   ├── components/      # Phase 5: extract components here
│   └── state.py         # Session state management (in app.py)
└── cli.py               # Typer CLI: train, eval, dashboard ✅
```

---

## Development Rules

### DO
- Follow the **approved requirements** in `docs/requirements/REQUIREMENTS_DRAFT.md` exactly
- Reference requirement IDs (FR-ENV-01, NFR-03, etc.) in code comments and PR descriptions
- Write **type-annotated** Python (mypy strict mode)
- Use **Pydantic v2** for all configuration models
- Write **unit tests** for physics, reward, config loading, environment step/reset
- Keep modules **decoupled**: physics knows nothing about RL; env knows nothing about dashboard
- Document **physics assumptions** in docstrings (units, coordinate frame, simplifications)
- Update `docs/project/PROJECT_STATUS.md` after substantial work

### DON'T
- Change requirement IDs or semantics without explicit approval
- Hardcode planetary/vehicle parameters — use config system
- Mix simulation logic with RL/training code
- Use `gymnasium.make("LunarLander*")` — AeroPilot has its own env
- Invent new reward components without traceability to requirements
- Commit large artifacts (model.zip, training logs) — use `.gitignore`
- Treat chat history as authoritative — only version-controlled docs count

---

## Common Tasks & Entry Points

| Task | Command / Entry Point |
|------|----------------------|
| Install dev env | `uv sync --all-extras` or `pip install -e ".[dev]"` |
| Run tests | `PYTHONPATH=src pytest` or `uv run pytest` |
| Dashboard tests | `PYTHONPATH=src pytest tests/test_dashboard.py -v` |
| Type check | `mypy src/aeropilot` or `uv run mypy src/aeropilot` |
| Lint/format | `ruff check src/` / `ruff format src/` |
| Train agent | `PYTHONPATH=src python -m aeropilot.cli train --config configs/train_ppo.yaml` |
| Evaluate model | `PYTHONPATH=src python -m aeropilot.cli eval --model experiments/.../model.zip --episodes 100` |
| Launch dashboard | `PYTHONPATH=src python -m aeropilot.cli dashboard` |
| System info | `PYTHONPATH=src python -m aeropilot.cli info` |

---

## Physics Conventions (Critical)

| Convention | Specification |
|------------|---------------|
| Coordinate frame | 2D planar: x horizontal (+right), z vertical (+up). Origin at pad center, z=0 at surface. |
| Angle convention | Pitch angle from vertical: 0 = upright, + = pitched right (nose right) |
| Angular velocity | + = pitching right (nose moving right) |
| Force sign | Thrust +z (up), gravity -z (down), drag opposite velocity |
| Gimbal sign | + = pitch right (thrust vector rotates right) |
| Time | Fixed dt = 1/60 s. Episode step = 1 physics step. |
| Units | SI throughout: m, kg, s, N, rad, kg·m² |

---

## Configuration Schemas (Reference)

### PlanetProfile (`configs/planets/*.yaml`)
```yaml
name: "Earth"
gravity: 9.80665
gravity_model: "inverse_square"
reference_radius: 6371000
has_atmosphere: true
sea_level_density: 1.225
scale_height: 8500
density_model: "exponential"
wind_model: "dryden"
surface_friction: 0.7
surface_bearing_capacity_kpa: 300
max_slope_deg: 5
```

### VehicleConfig (`configs/vehicles/*.yaml`)
```yaml
vehicle_type: "rocket_vtv"
dry_mass_kg: 22000
propellant_mass_kg: 4000
cg_location_m: [0, 0, 2.8]
inertia_tensor_kgm2: [[12000,0,0],[0,12000,0],[0,0,8000]]
engines:
  - position_m: [0, 0, -3.0]
    max_thrust_N: 400000
    min_thrust_N: 40000
    isp_s: 350
    gimbal_limit_deg: 12
    gimbal_rate_limit_deg_s: 20
legs:
  count: 4
  stroke_m: 1.5
  spring_k_Nm: 500000
  damper_c_Nsm: 50000
  footpad_radius_m: 0.3
cross_section_m2: 10.2
drag_coeff: 0.5
```

---

## Key Implementation Files (Reference)

### Config System (`src/aeropilot/config/`)
- **planetary.py** — `PlanetProfile` with gravity/density/wind models, validators
- **vehicle.py** — `VehicleConfig`, `EngineConfig`, `LegConfig`, `RCSConfig` with cross-field validators
- **landing.py** — `LandingCriteria` with 8 thresholds, 7 outcome classifications
- **training.py** — `TrainingConfig`, `PPOConfig` with SB3 hyperparameters
- **loader.py** — `load_planet()`, `load_vehicle()`, `merge_configs()`, config dir resolution

### Physics Engine (`src/aeropilot/env/physics.py`)
- **PhysicsEngine** — RK4 integration, 6 composable force models
- **VehicleState** — 16-field dataclass (pos, vel, angle, propellant, legs, wind, slosh)
- **PhysicsConstants** — precomputed from config for performance
- **Force models**: gravity, thrust, drag, leg contact, wind, plume-surface
- **RK4 integration** at fixed `dt = 1/60 s`
- **get_observation()** → 21D numpy array per §4.2
- **evaluate_landing()** → outcome classification per §4.1.4

### Reward Function (`src/aeropilot/env/reward.py`)
- **compute_reward()** — terminal + 10 dense shaped components
- **TERMINAL_REWARDS** — matches §4.4 outcome values (±1000 for SUCCESS/CRASH)
- **Shaped components**: position, horizontal/vertical velocity, attitude, angular rate, control effort, leg stroke, fuel margin, descent smoothness, centering
- **compute_reward_components()** — for logging/analysis

### Gymnasium Environment (`src/aeropilot/env/aeropilot_env.py`)
- **AeroPilotEnv** — implements `gymnasium.Env` interface
- **Spaces**: 21D observation `Box`, 2D (rocket) / 3D (lander) action `Box`
- **reset(seed)** — deterministic initialization
- **step(action)** — physics step + reward + termination + info
- **render()** — matplotlib → RGB array (60 FPS target)

### Training Pipeline (`src/aeropilot/agent/train.py`)
- **train_ppo()** — SubprocVecEnv (8 parallel), PPO with callbacks
- **Callbacks**: CheckpointCallback, EvalCallback, TensorboardCallback (outcome rates)
- **Output**: `experiments/{ts}_{hash}/` with model.zip, metadata.json, resolved_config.json

### Evaluation Pipeline (`src/aeropilot/eval/runner.py`)
- **EvaluationRunner** — fixed seed set (0-99), deterministic policy
- **AggregateMetrics** — Wilson score CI for rates, bootstrap CI for rewards
- **save_evaluation()** → `experiments/{ts}_{hash}/` with evaluation.json, summary.json

### CLI (`src/aeropilot/cli.py`)
- `train`, `eval`, `dashboard`, `info`, `version` commands
- Uses Typer + Rich for formatting

### Dashboard (`src/aeropilot/dashboard/app.py`)
- Streamlit single-page app with sidebar config
- Background thread for 60 FPS simulation
- `st.image` for matplotlib rendering, live telemetry panels

---

## Testing

| Command | Scope |
|---------|-------|
| `PYTHONPATH=src pytest tests/test_config.py -v` | Config (20 tests) |
| `PYTHONPATH=src pytest tests/test_env.py -v` | Environment (21 tests) |
| `PYTHONPATH=src pytest tests/ -v` | All (41 tests) |

**Last recorded core-suite status**: 41/41 tests passing before dashboard stabilization. Re-run the complete suite after every dashboard change; do not assume this historical result verifies current code.

---

## Physics Conventions (Critical)

| Convention | Specification |
|------------|---------------|
| Coordinate frame | 2D planar: x horizontal (+right), z vertical (+up). Origin at pad center, z=0 at surface. |
| Angle convention | Pitch angle from vertical: 0 = upright, + = pitched right (nose right) |
| Angular velocity | + = pitching right (nose moving right) |
| Force sign | Thrust +z (up), gravity -z (down), drag opposite velocity |
| Gimbal sign | + = pitch right (thrust vector rotates right) |
| Time | Fixed dt = 1/60 s. Episode step = 1 physics step. |
| Units | SI throughout: m, kg, s, N, rad, kg·m² |

---

## Configuration Schemas (Reference)

### PlanetProfile (`configs/planets/*.yaml`)
```yaml
name: "Earth"
gravity: 9.80665
gravity_model: "inverse_square"
reference_radius: 6371000
has_atmosphere: true
sea_level_density: 1.225
scale_height: 8500
density_model: "exponential"
wind_model: "dryden"
surface_friction: 0.7
surface_bearing_capacity_kpa: 300
max_slope_deg: 5
```

### VehicleConfig (`configs/vehicles/*.yaml`)
```yaml
vehicle_type: "rocket_vtv"
dry_mass_kg: 22000
propellant_mass_kg: 4000
cg_location_m: [0, 0, 2.8]
inertia_tensor_kgm2: [[12000,0,0],[0,12000,0],[0,0,8000]]
engines:
  - position_m: [0, 0, -3.0]
    max_thrust_N: 400000
    min_thrust_N: 40000
    isp_s: 350
    gimbal_limit_deg: 12
    gimbal_rate_limit_deg_s: 20
legs:
  count: 4
  stroke_m: 1.5
  spring_k_Nm: 500000
  damper_c_Nsm: 50000
  footpad_radius_m: 0.3
cross_section_m2: 10.2
drag_coeff: 0.5
```

---

## Reproducibility

| Element | Implementation |
|---------|----------------|
| Random seeds | `env.reset(seed=X)` → deterministic physics; `model.learn(seed=X)` → deterministic training |
| Config hashing | SHA256 of resolved config dict → 12-char suffix in experiment dir |
| Git commit | Recorded in experiment metadata |
| Dependency versions | `uv.lock` / `pip freeze` in experiment metadata |
| Fixed seeds for eval | `seed_set = range(100)` by default |

---

## Key Technical Decisions (from `docs/project/DECISIONS.md`)

| Decision | Resolution |
|----------|------------|
| Vectorized env | `SubprocVecEnv` (parallel) |
| Wind model | Dryden spectrum (placeholder) |
| Rendering | Matplotlib (current) |
| Slosh model | Deferred to post-v1 |
| Config merging | Earth-only for now |

---

## Common Tasks & Entry Points

| Task | Command |
|------|---------|
| Install dev env | `uv sync --all-extras` or `pip install -e ".[dev]"` |
| Run tests | `PYTHONPATH=src pytest` |
| Type check | `mypy src/aeropilot` |
| Lint/format | `ruff check src/` / `ruff format src/` |
| Train agent | `PYTHONPATH=src python -m aeropilot.cli train --config configs/train_ppo.yaml` |
| Evaluate model | `PYTHONPATH=src python -m aeropilot.cli eval --model experiments/.../model.zip --episodes 100` |
| Launch dashboard | `PYTHONPATH=src python -m aeropilot.cli dashboard` |
| System info | `PYTHONPATH=src python -m aeropilot.cli info` |

---

## Quick Demo

```bash
# Quick simulation with random policy
python -c "
from aeropilot.env import AeroPilotEnv
import numpy as np
env = AeroPilotEnv(planet='earth', vehicle='rocket_vtv', render_mode='rgb_array')
obs, info = env.reset(seed=42)
for i in range(200):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        print(f'Outcome: {info[\"outcome\"]}, Reward: {info[\"episode_reward\"]:.1f}')
        break
env.close()
"
# Output: Outcome: HARD_LANDING, Reward: 200.0

# System info
PYTHONPATH=src python -m aeropilot.cli info
```

---

## Project Memory Layout

- `AGENTS.md` — This file (AI agent instructions + document pointers)
- `docs/project/PROJECT_STATUS.md` — Current phase, progress, blockers, next actions
- `docs/project/DECISIONS.md` — Decision log with date, status, rationale, consequences
- `docs/project/ROADMAP.md` — Phases and milestone tracking
- `.claude/skills/<skill-name>/SKILL.md` — Reusable skill instructions (future)

---

## Getting Started for New Agents

1. Read this file (`AGENTS.md`)
2. Read `README.md`
3. Read `docs/requirements/REQUIREMENTS_DRAFT.md` (focus on §4.1–§4.4)
4. Read `docs/architecture/ARCHITECTURE.md` for module interfaces
5. Read `docs/design/README.md` for UI/UX design specs
6. Check `docs/project/PROJECT_STATUS.md` for current phase and blockers
6. Run `PYTHONPATH=src pytest` to verify test suite passes
7. Ask the project owner for the specific task and its requirement IDs

---

## Decision Log Format

When making a technical decision, append to `docs/project/DECISIONS.md`:

```markdown
## YYYY-MM-DD: <Short Title>

**Decision:** <What was decided>
**Context:** <Why it was needed>
**Options considered:** <A, B, C with pros/cons>
**Rationale:** <Why this option>
**Consequences:** <Impact on other modules, future work>
**Related requirements:** <FR-XXX, NFR-YYY>
```

---

**Remember:** You are an engineering assistant. Prioritize correctness, reproducibility, and traceability over speed. When in doubt, ask — don't assume.