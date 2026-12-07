# Decision Log

All significant technical decisions for AeroPilot. Format: Date, Decision, Context, Options, Rationale, Consequences, Related Requirements.

---

## 2025-01-15: Project Structure and Configuration Format

**Decision:** Use `src/` layout with `pyproject.toml`, YAML configs with Pydantic validation, `uv` for package management.

**Context:** Need reproducible, professional Python project structure from the start.

**Options considered:**
- A) Flat structure with `requirements.txt` + `setup.py`
- B) `src/` layout + `pyproject.toml` + `uv` (chosen)
- C) Poetry instead of uv

**Rationale:** `src/` layout prevents import issues; `pyproject.toml` is modern standard; `uv` is fast and reliable; Pydantic v2 gives type-safe config.

**Consequences:** All config loading goes through Pydantic models; `uv.lock` committed for reproducibility.

**Related requirements:** NFR-01, NFR-12, FR-ENV-09

---

## 2025-01-15: Planetary Profiles — Earth, Moon, Mars

**Decision:** Three initial planetary bodies with YAML configs in `configs/planets/`. Parameters: gravity, atmosphere, wind, surface properties.

**Context:** Requirements specify Earth, Moon, Mars as initial bodies (FR-ENV-14, Confirmed Decision #1).

**Options considered:**
- A) Hardcoded in physics engine
- B) JSON config files
- C) YAML + Pydantic (chosen)

**Rationale:** YAML is human-readable; Pydantic validates types and units; extensible for future bodies.

**Consequences:** Physics engine receives `PlanetProfile` object; adding new body = new YAML file only.

**Related requirements:** FR-ENV-06, FR-ENV-09, FR-ENV-11, FR-ENV-14, NFR-12

---

## 2025-01-15: Vehicle Configurations — Rocket VTV + Lander

**Decision:** Two baseline vehicles (Falcon 9-style VTV rocket, Apollo LM-style lander) with full mass/inertia/engine/leg/TVC/RCS parameters in `configs/vehicles/`.

**Context:** Requirements specify both vehicle types (FR-ENV-13, Confirmed Decision #3).

**Options considered:**
- A) Single generic vehicle with many optional params
- B) Two distinct configs with type-specific fields (chosen)
- C) Inheritance hierarchy in code

**Rationale:** Distinct vehicle types have fundamentally different control (TVC vs RCS); separate configs keep each clean.

**Consequences:** Environment selects action space based on `vehicle_type`; reward function may have vehicle-specific tuning.

**Related requirements:** FR-ENV-07, FR-ENV-09, FR-ENV-13, §4.3

---

## 2025-01-15: Physics Timestep — Fixed 1/60s with RK4

**Decision:** Fixed timestep `dt = 1/60 s` (16.67 ms), RK4 integration for all dynamics.

**Context:** Requirements specify fixed timestep for reproducibility (FR-ENV-03, §4.1.3).

**Options considered:**
- A) Variable timestep with adaptive RK45
- B) Fixed Euler (simpler but less accurate)
- C) Fixed RK4 (chosen)

**Rationale:** RK4 is standard for game/simulation physics; fixed step ensures determinism with seed; 60 Hz matches rendering target.

**Consequences:** All force calculations per-step; episode step = 1 physics step; no sub-stepping in v1.

**Related requirements:** FR-ENV-03, FR-ENV-08, §4.1.3, NFR-03

---

## 2025-01-15: Observation Space — 21D Continuous

**Decision:** 21-dimensional `Box(-inf, inf, (21,), float32)` with specific semantic indices per §4.2.

**Context:** Requirements define exact observation vector (§4.2 table).

**Options considered:**
- A) Dict space with named keys
- B) Flat Box with documented indices (chosen)
- C) Include image/rendering in observation

**Rationale:** Flat Box is SB3-compatible; indices documented in requirements; Dict space adds complexity for no benefit in v1.

**Consequences:** Agent policy input = 21D vector; adding observations requires version bump and retraining.

**Related requirements:** FR-ENV-01, §4.2, FR-AG-01

---

## 2025-01-15: Action Spaces — 2D (Rocket) / 3D (Lander) Continuous

**Decision:** Rocket: `Box([0.1, -0.209], [1.0, 0.209], (2,))` = throttle + gimbal. Lander: `Box([0.1, -1, -1], [1.0, 1, 1], (3,))` = main + RCS pitch/yaw.

**Context:** Requirements define exact action spaces (§4.3.1, §4.3.2).

**Options considered:**
- A) Discrete actions (throttle up/down, gimbal left/right)
- B) Continuous normalized (chosen)
- C) Physical units (N, rad) directly

**Rationale:** Continuous normalized is standard for PPO; maps cleanly to physical limits via config; SB3 handles Box spaces natively.

**Consequences:** Vehicle config provides min/max thrust and gimbal limits for denormalization.

**Related requirements:** FR-ENV-01, §4.3, FR-AG-01

---

## 2025-01-15: Reward Function — Physics-Informed Dense + Terminal

**Decision:** Terminal rewards (±1000 for success/crash) + 8 shaped components per §4.4.

**Context:** Requirements specify reward structure (§4.4) aligned to engineering landing criteria.

**Options considered:**
- A) Sparse reward only (terminal)
- B) Dense reward only
- C) Hybrid terminal + dense (chosen)

**Rationale:** Sparse alone makes learning too hard; dense alone can lead to reward hacking; hybrid balances both.

**Consequences:** Reward weights tuned per vehicle/planet; terminal rewards dominate for clear success signal.

**Related requirements:** FR-ENV-03, §4.4, FR-AG-01

---

## 2025-01-15: Dashboard Framework — Streamlit

**Decision:** Streamlit for browser-based dashboard (resolves Open Decision #2).

**Context:** Requirements require dashboard (FR-UI-01 through FR-UI-11); delivery format was open.

**Options considered:**
- A) Custom React/Vue + FastAPI backend
- B) PyGame desktop window
- C) Streamlit (chosen)
- D) Jupyter/Voila

**Rationale:** Pure Python, no build step, auto-reload, shares via URL, integrates with existing Python stack, minimal deps.

**Consequences:** Dashboard runs as separate process; communicates with env via Python API; 60 FPS target via `st.image` + session state.

**Related requirements:** FR-UI-01 through FR-UI-11, Open Decision #2

---

## 2025-01-15: Training Interface — CLI Only

**Decision:** Training via `aeropilot train` CLI; dashboard for evaluation/demo only (resolves Open Decision #3).

**Context:** Training is long-running; dashboard should stay responsive.

**Options considered:**
- A) Train from dashboard (WebSocket + background task)
- B) CLI only for training (chosen)
- C) Both

**Rationale:** CLI is simpler, scriptable, logs to TensorBoard; dashboard focuses on visualization.

**Consequences:** `aeropilot.cli` with Typer; `train.py` handles SB3 training loop with callbacks.

**Related requirements:** FR-AG-01, FR-AG-02, FR-AG-03, Open Decision #3

---

## 2025-01-15: Experiment Storage — File-Based

**Decision:** `experiments/{timestamp}_{config_hash}/` with config.yaml, metrics.json, model.zip, logs (resolves Open Decision #4).

**Context:** Need reproducible experiment tracking without database.

**Options considered:**
- A) SQLite database
- B) MLflow / Weights & Biases
- C) File-based (chosen)
- D) TensorBoard only

**Rationale:** Zero dependencies, git-friendly (config/metrics), portable, simple to implement.

**Consequences:** No query UI in v1; `eval/storage.py` provides listing/filtering; model.zip gitignored.

**Related requirements:** FR-EVAL-04, FR-EVAL-05, FR-EVAL-06, Open Decision #4

---

## 2025-01-15: Landing Criteria — 8 Thresholds, 7 Outcomes

**Decision:** Configurable thresholds with explicit pass/fail per criterion; 7 outcome classifications.

**Context:** Requirements FR-ENV-10, §4.1.4 define measurable criteria.

**Options considered:**
- A) Single composite score
- B) Binary success/crash only
- C) Multi-criteria with classified outcomes (chosen)

**Rationale:** Engineering requires understanding *why* landing failed; multi-criteria enables targeted improvement.

**Consequences:** Environment `info` dict includes `outcome` string and per-criterion pass/fail; reward uses outcome for terminal.

**Related requirements:** FR-ENV-04, FR-ENV-10, §4.1.4, FR-EVAL-02

---

## 2025-01-15: Wind Model — Dryden Spectrum (Should)

**Decision:** Dryden spectrum approximation for Earth/Mars wind (steady + gust).

**Context:** FR-ENV-17 marks as Should; adds realism for atmospheric bodies.

**Options considered:**
- A) No wind in v1
- B) Constant wind vector
- C) Dryden spectrum (chosen)
- D) Full CFD-coupled

**Rationale:** Dryden is standard aerospace model; captures turbulence statistics; implementable with filtered noise.

**Consequences:** Adds `wind_x`, `wind_z` to observation; force applied in body frame; seed controls realization.

**Related requirements:** FR-ENV-17, §4.1.3

---

## 2025-01-15: Propellant Slosh — Deferred (Could)

**Decision:** Optional second-order pendulum model; not in v1 baseline.

**Context:** FR-ENV-20 marks as Could; adds CG shift dynamics.

**Options considered:**
- A) Include in v1
- B) Defer to post-v1 (chosen)
- C) Simplified as mass loss only

**Rationale:** Minor effect for short landing burns; adds state dimensions; can validate without first.

**Consequences:** `cg_z` in observation includes slosh offset if enabled; vehicle config may add slosh params later.

**Related requirements:** FR-ENV-20, §4.1.3

---

## 2025-01-15: Plume-Surface Interaction — Simplified (Should)

**Decision:** Radial pressure `p(r) ∝ 1/r²` under engine, scaled by throttle.

**Context:** FR-ENV-19 marks as Should; important for regolith erosion and vehicle loading.

**Options considered:**
- A) Omit in v1
- B) Simplified radial model (chosen)
- C) CFD lookup table

**Rationale:** Captures first-order effect (force increases near surface); simple to implement; parameters from vehicle config.

**Consequences:** Adds distributed load on surface; affects leg forces and surface erosion (visual only in v1).

**Related requirements:** FR-ENV-19, §4.1.3