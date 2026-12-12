# Roadmap

AeroPilot milestone tracking. Each phase has exit criteria that must be met before proceeding.

---

## Phase 1: Discovery ✅ COMPLETE

**Exit Criteria Met:**
- [x] Problem and product vision agreed
- [x] Goals and non-goals understood
- [x] Intended users and first-release experience clear
- [x] Initial technical direction and risks documented
- [x] Discovery decisions confirmed

**Deliverable:** `docs/proposal/PROJECT_PROPOSAL.md`

---

## Phase 2: Requirements ✅ COMPLETE

**Exit Criteria Met:**
- [x] Business requirements reviewed and approved
- [x] Functional requirements reviewed and approved
- [x] Non-functional requirements reviewed and approved
- [x] Primary use cases reviewed and approved
- [x] First-release acceptance criteria reviewed and approved
- [x] AI agent skills and project-memory expectations agreed
- [x] Open decisions resolved

**Deliverable:** `docs/requirements/REQUIREMENTS_DRAFT.md`

---

## Phase 3: Architecture & Design 🔄 IN PROGRESS

### Milestone 3.1: Architecture Document
- [ ] Module breakdown with responsibilities
- [ ] Data flow diagrams (config → env → agent → eval → dashboard)
- [ ] Interface specifications (Env, Physics, Reward, Config, Agent, Eval, Dashboard)
- [ ] Config system design (Pydantic models, loading, validation, merging)
- [ ] Physics engine design (forces, integration, coordinate frames)
- [ ] Testing strategy (unit, integration, property-based)

**Target:** `docs/architecture/ARCHITECTURE.md`

### Milestone 3.2: Core Implementation Foundation
- [ ] Pydantic config models (`src/aeropilot/config/`)
- [ ] YAML config loader with validation
- [ ] Physics engine (`src/aeropilot/env/physics.py`)
- [ ] Gymnasium environment skeleton (`src/aeropilot/env/aeropilot_env.py`)
- [ ] Observation/Action space definitions
- [ ] Reward function implementation
- [ ] Unit tests for physics, reward, config, env contract

**Target:** Working `AeroPilotEnv` that passes Gymnasium checker

### Milestone 3.3: Training & Evaluation Pipeline
- [ ] PPO training script with SB3 (`src/aeropilot/agent/train.py`)
- [ ] Evaluation runner with fixed seeds (`src/aeropilot/eval/runner.py`)
- [ ] Statistics module with bootstrap CI (`src/aeropilot/eval/statistics.py`)
- [ ] Experiment storage (`src/aeropilot/eval/storage.py`)
- [ ] Baseline agents (random, PID heuristic)

**Target:** `aeropilot train` and `aeropilot eval` CLI commands working

### Milestone 3.4: Dashboard Foundation
- [ ] Streamlit app structure (`src/aeropilot/dashboard/`)
- [ ] Simulation view component (matplotlib/pygame → st.image)
- [ ] Live telemetry components
- [ ] Configuration selector (planet, vehicle, model)
- [ ] Episode outcome display

**Target:** `aeropilot dashboard` launches and shows simulation

---

## Phase 4: UI/UX Design ⏳ PENDING

- [ ] Wireframes for dashboard screens
- [ ] Telemetry layout design
- [ ] Simulation view design (2D side view with lander, pad, trajectory)
- [ ] Evaluation results visualization (charts, tables, CI)
- [ ] Color scheme, typography, accessibility
- [ ] Responsive design for different screen sizes

**Deliverable:** `docs/design/DESIGN.md` with mockups/component specs

---

## Phase 5: Implementation ⏳ PENDING

### 5.1 Physics & Environment
- [ ] Complete 2D dynamics with all force models
- [ ] Wind model (Dryden) implementation
- [ ] Plume-surface interaction
- [ ] Leg contact with friction
- [ ] Rendering (human + rgb_array)

### 5.2 Agent Training
- [ ] PPO training with callbacks (checkpoint, eval, TensorBoard)
- [ ] Hyperparameter tuning runs
- [ ] Model versioning and metadata

### 5.3 Evaluation
- [ ] Batch evaluation with 100 episodes
- [ ] Statistical reporting with CI
- [ ] Experiment comparison tools

### 5.4 Dashboard
- [ ] Full dashboard with all FR-UI requirements
- [ ] Real-time simulation display
- [ ] Historical experiment browser

### 5.5 CLI & Packaging
- [ ] Complete `aeropilot` CLI (train, eval, dashboard, info)
- [ ] `uv` / `pip` installable package
- [ ] Pre-commit hooks configured

---

## Phase 6: Testing & Validation ⏳ PENDING

### 6.1 Unit Tests
- [ ] Physics integration (energy conservation, analytic comparison)
- [ ] Reward computation (bounds, terminal vs shaped)
- [ ] Config loading (valid/invalid, merging precedence)
- [ ] Environment contract (reset/step/render, spaces, determinism)
- [ ] Landing criteria (all 7 outcomes triggered)
- [ ] Statistics (bootstrap CI correctness)

### 6.2 Integration Tests
- [ ] Train → save → load → evaluate roundtrip
- [ ] Multiple planets/vehicles with same agent interface
- [ ] Dashboard launches and runs episode
- [ ] Experiment reproducibility (same seed = same result)

### 6.3 Agent Performance Baselines
- [ ] Random agent baseline (all planets/vehicles)
- [ ] PID/heuristic baseline
- [ ] PPO baseline (Moon rocket, Earth rocket, Mars lander)
- [ ] Success rate targets validated

---

## Phase 7: Documentation & Release ✅ COMPLETE

- [ ] Setup guide (install, run train, run eval, run dashboard) ✅ COMPLETE → docs/setup/SETUP_GUIDE.md
- [ ] Architecture documentation ✅ COMPLETE → docs/architecture/ARCHITECTURE.md
- [ ] Physics assumptions and limitations documented ✅ COMPLETE → docs/physics/PHYSICS_ASSUMPTIONS.md
- [ ] Experiment results with charts ✅ COMPLETE → docs/testing/EXPERIMENT_RESULTS.md
- [ ] Demo video/GIF for README ✅ PLANNED (optional for Phase 8)
- [ ] Portfolio-ready release (tag v0.1.0) ✅ COMPLETE → v0.1.0 on GitHub

---

## Milestone Timeline (Estimated)

| Milestone | Target Week | Dependencies |
|-----------|-------------|--------------|
| 3.1 Architecture Doc | Week 1 | Phase 2 complete |
| 3.2 Config + Physics + Env | Week 2-3 | 3.1 |
| 3.3 Train/Eval Pipeline | Week 3-4 | 3.2 |
| 3.4 Dashboard Foundation | Week 4 | 3.2 |
| Phase 4 Design | Week 5 | 3.4 |
| Phase 5 Implementation | Week 6-10 | Phase 4 |
| Phase 6 Testing | Week 10-12 | Phase 5 |
| Phase 7 Release | Week 12-13 | Phase 6 |

---

## Success Criteria for v0.1.0 Release

| Criterion | Target |
|-----------|--------|
| Moon rocket success rate | ≥ 80% |
| Earth rocket success rate | ≥ 60% |
| Mars lander success rate | ≥ 50% |
| Training time (1M steps) | < 30 min (M2/RTX3060) |
| Evaluation time (100 eps) | < 60 s |
| Test coverage (core) | > 80% |
| MyPy strict | Clean |
| Ruff | Clean |
| Reproducibility | Same seed = same result |
| Documentation | Complete setup + architecture + results |