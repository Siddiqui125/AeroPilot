# AGENTS.md — AI Agent Instructions for AeroPilot

This document provides authoritative context for AI coding assistants working on AeroPilot. Read this first before making any changes.

---

## Project Context

**AeroPilot** is an engineering-focused autonomous rocket landing simulator. It simulates descent and landing of reusable vertical-landing rockets and spacecraft landers on Earth, Moon, and Mars using a custom 2D physics environment and reinforcement learning (PPO via Stable-Baselines3).

**Current Phase:** Phase 4 — UI/UX Design (in progress)  
**Previous Phases:** Phase 1 (Discovery) ✅, Phase 2 (Requirements) ✅, Phase 3 (Architecture & Implementation) ✅

---

## Authoritative Documents (Read These First)

| Document | Purpose |
|----------|---------|
| `README.md` | Project overview, status, stack, quick start, demo |
| `docs/proposal/PROJECT_PROPOSAL.md` | Phase 1: Vision, goals, constraints, risks |
| `docs/requirements/REQUIREMENTS_DRAFT.md` | **Phase 2: Complete approved requirements** — all FRs, NFRs, UC, acceptance criteria |
| `docs/architecture/ARCHITECTURE.md` | **Phase 3: Technical architecture** — module breakdown, data flows, interfaces |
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
├── dashboard/           # Streamlit app ✅
│   ├── __init__.py
│   ├── app.py           # Main Streamlit entry
│   ├── components/      # Telemetry, simulation view, controls (stub)
│   └── state.py         # Session state management (stub)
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
| Run tests | `pytest` or `uv run pytest` |
| Type check | `mypy src/aeropilot` or `uv run mypy src/aeropilot` |
| Lint/format | `ruff check src/` / `ruff format src/` |
| Train agent | `aeropilot train --config configs/train_ppo.yaml` |
| Evaluate model | `aeropilot eval --model experiments/.../model.zip --episodes 100` |
| Launch dashboard | `aeropilot dashboard` |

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
max_thrust_N: 400000
min_thrust_N: 40000
tvc_gimbal_limit_deg: 12
tvc_rate_limit_deg_s: 20
isp_s: 350
leg_count: 4
leg_stroke_m: 1.5
leg_spring_k_Nm: 500000
leg_damper_c_Nsm: 50000
footpad_radius_m: 0.3
cross_section_m2: 10.2
drag_coeff: 0.5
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
```

---

## Testing Priorities

1. **Physics integration** — RK4 step conserves energy (no thrust), matches analytic free-fall
2. **Reward computation** — Terminal rewards match outcome classification; shaped components bounded
3. **Config loading** — Valid YAML → Pydantic model; invalid → clear ValidationError
4. **Environment contract** — `reset(seed)` deterministic; `step()` returns correct tuple; spaces match spec
5. **Landing criteria** — All 7 outcomes triggered correctly in unit tests
6. **Observation/action spaces** — Shapes, dtypes, bounds match §4.2/§4.3 exactly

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

## Getting Started for New Agents

1. Read this file (`AGENTS.md`)
2. Read `README.md`
3. Read `docs/requirements/REQUIREMENTS_DRAFT.md` (focus on §4.1–§4.4)
4. Check `docs/project/PROJECT_STATUS.md` for current phase and blockers
5. Run `pytest` to verify test suite passes
6. Ask the project owner for the specific task and its requirement IDs

---

**Remember:** You are an engineering assistant. Prioritize correctness, reproducibility, and traceability over speed. When in doubt, ask — don't assume.