# Phase 3: Technical Architecture and Design

**Project:** AeroPilot  
**Phase:** 3 of 7  
**Status:** Draft for Review  
**Based on:** Phase 2 Requirements (Approved)

---

## 1. Architecture Overview

AeroPilot follows a **modular, layered architecture** separating concerns across the simulation lifecycle:

```
┌─────────────────────────────────────────────────────────────────┐
│                        APPLICATION LAYER                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │    CLI       │  │  Dashboard   │  │   Experiment API     │  │
│  │  (Typer)     │  │  (Streamlit) │  │   (Python/REST)      │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬───────────┘  │
└─────────┼─────────────────┼─────────────────────┼──────────────┘
          │                 │                     │
┌─────────▼─────────────────▼─────────────────────▼──────────────┐
│                      ORCHESTRATION LAYER                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Training   │  │  Evaluation  │  │   Experiment Store   │  │
│  │  Pipeline    │  │  Pipeline    │  │   (File-based)       │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬───────────┘  │
└─────────┼─────────────────┼─────────────────────┼──────────────┘
          │                 │                     │
┌─────────▼─────────────────▼─────────────────────▼──────────────┐
│                       CORE LAYER                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  Physics     │  │  Reward      │  │   Environment        │  │
│  │  Engine      │  │  Function    │  │   (Gymnasium)        │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
          │                 │
┌─────────▼─────────────────▼─────────────────────┐
│                   CONFIG LAYER                   │
│  ┌──────────────┐  ┌──────────────┐  ┌────────┐ │
│  │  Planetary   │  │  Vehicle     │  │ Landing│ │
│  │  Profiles    │  │  Configs     │  │ Criteria│ │
│  └──────────────┘  └──────────────┘  └────────┘ │
│  (Pydantic v2 + YAML)                            │
└───────────────────────────────────────────────────┘
```

**Design Principles (from AeroSandbox):**
- **Composable physics modules** — each force model independent
- **SI units throughout** — meters, kg, seconds, Newtons
- **Configuration-driven** — YAML + Pydantic v2 validation
- **Clean interfaces** — Gymnasium `Env` contract for RL integration

---

## 2. Module Breakdown

### 2.1 Config Layer (`src/aeropilot/config/`)

| Module | Responsibility | Key Classes |
|--------|----------------|-------------|
| `planetary.py` | Planetary body physics parameters | `PlanetProfile`, `GravityModel`, `DensityModel`, `WindModel` |
| `vehicle.py` | Vehicle mass, inertia, engines, legs, RCS | `VehicleConfig`, `EngineConfig`, `LegConfig`, `RCSConfig` |
| `landing.py` | Landing success/failure thresholds | `LandingCriteria`, `LandingOutcome` |
| `training.py` | RL hyperparameters + env selection | `TrainingConfig`, `PPOConfig` |
| `loader.py` | YAML loading, validation, merging | `load_planet()`, `load_vehicle()`, `merge_configs()` |

**Interface Contract:**
```python
# All configs are Pydantic BaseModels with:
# - Field validation (units, ranges, cross-field)
# - `model_dump()` for serialization
# - `model_validate()` for deserialization
# - Extra fields forbidden (strict schema)
```

### 2.2 Core Physics Layer (`src/aeropilot/env/physics.py`)

**Class:** `PhysicsEngine`

**State:** `VehicleState` (dataclass, 16 fields: pos, vel, angle, propellant, legs, wind, slosh)

**Constants:** `PhysicsConstants` (precomputed from config for performance)

**Methods:**
| Method | Purpose |
|--------|---------|
| `reset(initial_state, seed)` | Deterministic initialization |
| `step(action)` | RK4 integration, returns next state |
| `get_observation()` | 21D numpy array per §4.2 |
| `evaluate_landing(criteria)` | Returns `(outcome, details)` |

**Force Models (composable, called from `_derivatives`):**
| Force | Method | Inputs | Output |
|-------|--------|--------|--------|
| Gravity | `_gravity_at_altitude(z)` | altitude | [0, -mg] |
| Thrust | (in `_derivatives`) | throttle, gimbal, orientation | world-frame force + torque |
| Aerodynamic drag | `_drag_force(state, mass)` | vel, altitude, wind | world-frame force |
| Leg contact | `_leg_forces(state, mass)` | stroke, contact, orientation | force + torque |
| Wind | `_wind_force(state)` | wind velocity | world-frame force |
| Plume-surface | `_plume_force(state, throttle)` | altitude, throttle | upward force |

**Integration:** RK4 fixed step `dt = 1/60 s` (16.67 ms)

**Coordinate Frame:** 2D planar (x horizontal +right, z vertical +up), origin at pad center

### 2.3 Environment Layer (`src/aeropilot/env/`)

| File | Responsibility |
|------|----------------|
| `aeropilot_env.py` | `AeroPilotEnv` — Gymnasium `Env` implementation |
| `spaces.py` | Observation/action space factories, denormalization |
| `reward.py` | `compute_reward()`, `compute_reward_components()` |
| `rendering.py` | `render()` — matplotlib (human/rgb_array) |

**`AeroPilotEnv` Interface:**
```python
class AeroPilotEnv(gym.Env):
    def __init__(self, planet, vehicle, landing_criteria, render_mode, max_episode_steps, seed)
    def reset(seed=None, options=None) -> (obs, info)
    def step(action) -> (obs, reward, terminated, truncated, info)
    def render() -> rgb_array | None
    def close()
    def get_config_hash() -> str  # for reproducibility
```

**Spaces (per requirements §4.2, §4.3):**
- Observation: `Box(-inf, inf, (21,), float32)` — 21D continuous
- Action (rocket): `Box([min_throttle, -gimbal], [1.0, +gimbal], (2,), float32)`
- Action (lander): `Box([0.1, -1, -1], [1.0, 1, 1], (3,), float32)`

**Action Denormalization:** `spaces.denormalize_action(action, vehicle_config)` → physical commands

### 2.4 Agent Layer (`src/aeropilot/agent/`)

| File | Responsibility |
|------|----------------|
| `train.py` | `train_ppo()` — SB3 training loop with callbacks |
| `evaluate.py` | `evaluate_model()` — single model, multiple episodes |
| `model_io.py` | `save_model()`, `load_model()` with metadata |
| `baselines.py` | Random agent, PID/heuristic controller |

**Training Pipeline:**
```python
def train_ppo(config: TrainingConfig, output_dir: Path) -> Path:
    # 1. Resolve env configs (planet, vehicle, landing)
    # 2. Create vectorized env (SubprocVecEnv for parallel)
    # 3. Initialize PPO with config.ppo hyperparams
    # 4. Add callbacks:
    #    - CheckpointCallback (every config.checkpoint_freq)
    #    - EvalCallback (every config.eval_freq, config.eval_episodes)
    #    - TensorBoard logging
    # 5. model.learn(total_timesteps=config.ppo.total_timesteps)
    # 6. Save final model + metadata (config hash, git commit, seed)
    # 7. Return model path
```

### 2.5 Evaluation Layer (`src/aeropilot/eval/`)

| File | Responsibility |
|------|----------------|
| `runner.py` | `EvaluationRunner` — batch episodes with fixed seeds |
| `statistics.py` | Aggregates, bootstrap CI, significance testing |
| `storage.py` | Experiment persistence (`experiments/{ts}_{hash}/`) |

**Evaluation Contract:**
```python
class EvaluationRunner:
    def __init__(self, model_path, env_config, n_episodes=100, seed_set=range(100))
    def run() -> EvaluationResult:
        # For each seed in seed_set:
        #   env.reset(seed=seed)
        #   episode_loop until terminated/truncated
        #   record per-episode metrics
        # Return EvaluationResult with:
        #   - per_episode: List[EpisodeMetrics]
        #   - aggregates: AggregateMetrics (mean, std, 95% CI)
        #   - config_hash, model_hash, git_commit, timestamp
```

**Aggregate Metrics (per requirements §4.6):**
- Success rate (with 95% bootstrap CI)
- Crash rate, hard landing rate
- Mean/std episode reward
- Mean final vertical/horizontal speed, attitude
- Fuel consumption statistics

### 2.6 Dashboard Layer (`src/aeropilot/dashboard/`)

| File | Responsibility |
|------|----------------|
| `app.py` | Streamlit main entry, page routing |
| `components/simulation_view.py` | Real-time matplotlib animation → `st.image` |
| `components/telemetry.py` | Live metrics panels (position, velocity, fuel, etc.) |
| `components/controls.py` | Config selectors (planet, vehicle, model, seed) |
| `components/results.py` | Evaluation summary tables, charts |
| `state.py` | Session state management |

**Streamlit Architecture:**
- Single-page app with sidebar for configuration
- Simulation runs in background thread, updates session state
- `st.image` for 60 FPS rendering (matplotlib → RGBA buffer)
- `st.cache_data` for experiment loading

### 2.7 CLI Layer (`src/aeropilot/cli.py`)

```python
@app.command()
def train(config: Path = "configs/train_ppo.yaml", output: Path = None):
    """Train PPO agent."""

@app.command()
def eval(model: Path, episodes: int = 100, planet: str = None, vehicle: str = None):
    """Evaluate trained model."""

@app.command()
def dashboard():
    """Launch Streamlit dashboard."""

@app.command()
def info(planet: str = None, vehicle: str = None):
    """Print config summaries."""
```

---

## 3. Data Flow

### 3.1 Training Flow
```
configs/train_ppo.yaml
       │
       ▼
TrainingConfig (Pydantic)
       │
       ├─► load_planet("moon")     ──► PlanetProfile
       ├─► load_vehicle("rocket")  ──► VehicleConfig
       ├─► load_landing_criteria() ──► LandingCriteria
       │
       ▼
AeroPilotEnv (vectorized)
       │
       ▼
PPO (SB3) ──► model.learn()
       │
       ▼
experiments/{ts}_{hash}/
  ├─ config.yaml      (full resolved config)
  ├─ model.zip        (SB3 model)
  ├─ metrics.json     (training curve)
  └─ eval_seeds.txt   (evaluation seeds used)
```

### 3.2 Evaluation Flow
```
model.zip + env config
       │
       ▼
EvaluationRunner (fixed seeds 0-99)
       │
       ▼
Episode loop × 100
       │
       ▼
per_episode_metrics → AggregateMetrics (with bootstrap CI)
       │
       ▼
experiments/{ts}_{hash}/
  ├─ config.yaml
  ├─ model.zip (symlink or copy)
  ├─ metrics.json
  └─ eval_seeds.txt
```

### 3.3 Dashboard Flow
```
User selects: planet, vehicle, model, seed
       │
       ▼
AeroPilotEnv(planet, vehicle, render_mode="rgb_array")
       │
       ▼
Background thread: env.step(action) at 60 Hz
       │
       ├─► session_state.frame (rgb_array) ──► st.image()
       ├─► session_state.telemetry (dict) ──► metric panels
       └─► session_state.outcome ──► result banner
```

---

## 4. Configuration System Design

### 4.1 File Layout
```
configs/
├── planets/
│   ├── earth.yaml
│   ├── moon.yaml
│   └── mars.yaml
├── vehicles/
│   ├── rocket_vtv.yaml
│   └── lander.yaml
├── landing_criteria.yaml
└── train_ppo.yaml
```

### 4.2 Merging Precedence (for CLI overrides)
```
1. Default values (Pydantic field defaults)
2. YAML config file
3. CLI arguments (highest priority)
```
Implemented via `merge_configs(base, override)` with deep dict merge.

### 4.3 Validation Rules
- Cross-field: `has_atmosphere=true` → `sea_level_density > 0`, `scale_height > 0`
- Vehicle-type specific: `lander` requires `rcs`, `rocket_vtv` forbids `rcs`
- Inertia tensor: 3×3 symmetric
- Engine list: `rocket_vtv` requires exactly 1 engine

---

## 5. Reproducibility Strategy

| Element | Implementation |
|---------|----------------|
| Random seeds | `env.reset(seed=X)` → deterministic physics; `model.learn(seed=X)` → deterministic training |
| Config hashing | SHA256 of resolved config dict → 12-char suffix in experiment dir |
| Git commit | Recorded in experiment metadata |
| Dependency versions | `uv.lock` / `pip freeze` in experiment metadata |
| Fixed seeds for eval | `seed_set = range(100)` by default |

---

## 6. Testing Strategy

| Layer | Tests | Tools |
|-------|-------|-------|
| Config | Valid/invalid YAML, merging, validation | pytest, Pydantic |
| Physics | Energy conservation (no thrust), analytic free-fall, RK4 accuracy | pytest, hypothesis |
| Reward | Terminal rewards match outcomes, shaped components bounded | pytest |
| Env Contract | `reset(seed)` deterministic, `step()` tuple, spaces match spec | pytest, `gymnasium.utils.env_checker` |
| Landing Criteria | All 7 outcomes triggered correctly | pytest |
| Integration | Train → save → load → eval roundtrip | pytest (slow, marked) |

---

## 7. Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| `gymnasium` | RL environment interface | ≥0.29 |
| `stable-baselines3` | PPO implementation | ≥2.0 |
| `numpy` | Numerics | ≥1.26 |
| `scipy` | RK4, signal processing (wind) | ≥1.11 |
| `pydantic` | Config validation | ≥2.7 |
| `pyyaml` | YAML parsing | ≥6.0 |
| `streamlit` | Dashboard | ≥1.32 |
| `tensorboard` | Training logs | ≥2.15 |
| `pandas` | Metrics handling | ≥2.1 |
| `matplotlib` | Rendering | ≥3.7 |
| `pytest` | Testing | ≥8.0 |
| `hypothesis` | Property-based testing | ≥6.98 |

---

## 8. Directory Structure (Final)

```
AeroPilot/
├── configs/
│   ├── planets/earth.yaml, moon.yaml, mars.yaml
│   ├── vehicles/rocket_vtv.yaml, lander.yaml
│   ├── landing_criteria.yaml
│   └── train_ppo.yaml
├── docs/
│   ├── proposal/PROJECT_PROPOSAL.md
│   ├── requirements/REQUIREMENTS_DRAFT.md
│   ├── architecture/ARCHITECTURE.md
│   ├── design/          # Phase 4
│   └── project/PROJECT_STATUS.md, DECISIONS.md, ROADMAP.md
├── experiments/         # Generated (gitignored: model.zip, logs)
├── src/aeropilot/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── planetary.py
│   │   ├── vehicle.py
│   │   ├── landing.py
│   │   ├── training.py
│   │   └── loader.py
│   ├── env/
│   │   ├── __init__.py
│   │   ├── aeropilot_env.py
│   │   ├── physics.py
│   │   ├── reward.py
│   │   ├── spaces.py
│   │   └── rendering.py
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── train.py
│   │   ├── evaluate.py
│   │   ├── model_io.py
│   │   └── baselines.py
│   ├── eval/
│   │   ├── __init__.py
│   │   ├── runner.py
│   │   ├── statistics.py
│   │   └── storage.py
│   ├── dashboard/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   ├── components/
│   │   └── state.py
│   └── cli.py
├── tests/
│   ├── test_config.py
│   ├── test_physics.py
│   ├── test_reward.py
│   ├── test_env.py
│   └── test_integration.py
├── AGENTS.md
├── pyproject.toml
├── uv.lock
├── .gitignore
├── LICENSE
└── README.md
```

---

## 9. Open Questions for Review

1. **Vectorized env**: Use `SubprocVecEnv` (parallel) or `DummyVecEnv` (sequential) for training?
2. **Wind model**: Full Dryden spectrum (adds `scipy.signal` dependency) or simplified OU process for v1?
3. **Rendering backend**: Matplotlib (current) or switch to `pygame` for 60 FPS human mode?
4. **Slosh model**: Include in v1 or defer? (Currently: `Could` in requirements)
5. **Config merging**: CLI override strategy — flat keys (`--planet mars`) or structured (`--env.planet mars`)?

---

## 10. Next Steps (Phase 3 Implementation)

| Milestone | Target | Dependencies |
|-----------|--------|--------------|
| 3.1 Config + Physics + Env complete | Done | — |
| 3.2 Training pipeline (`agent/train.py`) | Week 1 | Env, Config |
| 3.3 Evaluation pipeline (`eval/runner.py`) | Week 1 | Env, Agent |
| 3.4 Dashboard foundation (`dashboard/app.py`) | Week 2 | Env, Eval |
| 3.5 CLI wiring (`cli.py`) | Week 2 | All |
| 3.6 Integration tests | Week 2 | 3.2-3.5 |

---

*This architecture document implements Phase 2 requirements and adopts patterns from AeroSandbox (modular physics, SI units, composable models) and satellite-image-deep-learning (ML lifecycle phase separation).*