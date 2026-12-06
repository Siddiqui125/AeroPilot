# Phase 2: Requirements Analysis

**Project:** AeroPilot  
**Phase:** 2 of 7, Requirements Analysis  
**Status:** Approved  
**Previous phase:** Phase 1, Discovery and Proposal (Approved)

## 1. Purpose

This document translates the approved project proposal into requirements that can be designed, implemented, and verified. Requirements are approved and baselined for Phase 3 architecture.

AeroPilot simulates autonomous rocket and spacecraft-lander descent and safe landing across configurable planetary bodies. The initial supported bodies are **Earth, the Moon, and Mars**, with an extensible path to additional planets and moons. The first simulation dimension is **2D** (planar vertical descent with lateral translation). Both **reusable vertical-landing rockets** and **spacecraft landers** are in scope, represented by configurable vehicle models. Python is the primary implementation language. Gymnasium is the reinforcement-learning environment interface; its LunarLander example serves as a learning benchmark, but AeroPilot develops its own configurable physics environment modeling each body's relevant conditions and each vehicle's landing dynamics.

## 2. Stakeholders and User Roles

| Role | Needs |
|------|-------|
| Project owner / developer | Configure experiments, train and evaluate agents, inspect results, maintain the codebase |
| Technical reviewer | Understand the architecture, verify engineering quality, reproduce results |
| Portfolio viewer | Run or observe a demonstration and understand the agent's performance |

The first release does not require user accounts or multiple permission levels.

## 3. Business Requirements (BR)

| ID | Requirement | Priority |
|----|-------------|----------|
| BR-01 | The system shall provide a repeatable, physics-based simulated landing task for configurable planetary bodies (Earth, Moon, Mars). | Must |
| BR-02 | The system shall support training an autonomous reinforcement-learning landing agent. | Must |
| BR-03 | The system shall allow a user to run an episode using an available trained model. | Must |
| BR-04 | The system shall make the lander's behavior and key telemetry observable through a dashboard. | Must |
| BR-05 | The system shall evaluate agent performance over a configurable batch of episodes with statistical rigor. | Must |
| BR-06 | The system shall preserve experiment settings and results so runs can be reviewed and reproduced. | Must |
| BR-07 | The project shall provide setup instructions and a clear technical explanation for reviewers. | Must |
| BR-08 | The architecture shall support adding planetary-body profiles and extending the landing physics without rewriting the agent, evaluation, or dashboard layers. | Must |

## 4. Functional Requirements (FR)

### 4.1 Environment and Simulation

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-ENV-01 | The application shall create and reset an AeroPilot Gymnasium-compatible landing environment (`gymnasium.Env`) using a selected planetary-body profile and vehicle configuration. | Must |
| FR-ENV-02 | The environment shall support deterministic reset through an explicitly supplied random seed (`reset(seed=...)`). | Must |
| FR-ENV-03 | The simulation runner shall execute environment steps at a fixed timestep (`dt = 1/60 s`) and capture observations, rewards, actions, termination, truncation, and `info`. | Must |
| FR-ENV-04 | The runner shall distinguish successful landing, crash, tip-over, abort, and other episode endings using documented environment signals. | Must |
| FR-ENV-05 | The application shall support human-observable rendering (`render_mode="human"`) and RGB array (`render_mode="rgb_array"`) for dashboard use. | Must |
| FR-ENV-06 | The environment shall load a planetary-body profile containing configurable physical parameters (see §4.1.1). | Must |
| FR-ENV-07 | The environment shall model the vehicle's relevant landing properties (see §4.1.2). | Must |
| FR-ENV-08 | The environment shall calculate vehicle motion and landing state from the configured body, vehicle, and control inputs using documented physics assumptions (see §4.1.3). | Must |
| FR-ENV-09 | The system shall allow supported planetary-body and vehicle parameters to be changed through YAML configuration rather than source-code edits. | Must |
| FR-ENV-10 | The system shall evaluate safe landing against explicit, measurable, configurable criteria (see §4.1.4). | Must |
| FR-ENV-11 | The environment design shall allow additional planetary profiles to be added without changing the agent interface (observation/action spaces). | Must |
| FR-ENV-12 | The first release shall implement a 2D landing simulation (planar x-z); a 3D simulation is outside first-release scope. | Must |
| FR-ENV-13 | The first release shall support both reusable vertical-landing rocket vehicles and spacecraft lander vehicles through configurable vehicle models. | Must |
| FR-ENV-14 | The initial planetary profiles shall include Earth, the Moon, and Mars with documented values and modeling assumptions for each (see §4.1.1). | Must |
| FR-ENV-15 | The environment shall model planetary gravity vector (magnitude and direction) as a function of altitude. | Must |
| FR-ENV-16 | The environment shall model atmospheric density vs. altitude (exponential or tabular) for Earth and Mars. | Must |
| FR-ENV-17 | The environment shall model wind profile (steady + gust) for Earth and Mars using a Dryden spectrum approximation. | Should |
| FR-ENV-18 | The environment shall model surface properties: slope, friction coefficient, bearing capacity. | Should |
| FR-ENV-19 | The environment shall compute simplified plume-surface interaction forces (radial force ∝ 1/r² from engine exit). | Should |
| FR-ENV-20 | The environment shall simulate propellant slosh effect on CG/momentum as a second-order mass-spring-damper (optional v1). | Could |

#### 4.1.1 Planetary-Body Profiles (Configuration-Driven)

Each planetary body is defined by a YAML file in `configs/planets/`. Required parameters:

| Parameter | Symbol | Unit | Earth | Moon | Mars |
|-----------|--------|------|-------|------|------|
| Surface gravity | `g₀` | m/s² | 9.80665 | 1.62 | 3.71 |
| Gravity model | `gravity_model` | enum | `inverse_square` | `inverse_square` | `inverse_square` |
| Reference radius | `R₀` | m | 6,371,000 | 1,737,400 | 3,389,500 |
| Atmosphere | `has_atmosphere` | bool | true | false | true |
| Sea-level density | `ρ₀` | kg/m³ | 1.225 | 0 | 0.020 |
| Scale height | `H` | m | 8,500 | — | 11,100 |
| Density model | `density_model` | enum | `exponential` | `none` | `exponential` |
| Wind model | `wind_model` | enum | `dryden` | `none` | `dryden` |
| Surface friction | `μ_surface` | — | 0.7 | 0.5 | 0.6 |
| Surface bearing capacity | `σ_bearing` | kPa | 300 | 100 | 150 |
| Max surface slope | `max_slope_deg` | deg | 5 | 10 | 5 |

#### 4.1.2 Vehicle Configurations (Configuration-Driven)

Each vehicle is defined by a YAML file in `configs/vehicles/`. Two baseline configs for v1:

**Vertical-Landing Rocket (Falcon 9-style):**
```yaml
vehicle_type: "rocket_vtv"
dry_mass_kg: 22000
propellant_mass_kg: 4000
cg_location_m: [0, 0, 2.8]           # x, y, z from reference point (body frame)
inertia_tensor_kgm2: 
  [[12000, 0, 0],
   [0, 12000, 0],
   [0, 0, 8000]]
max_thrust_N: 400000
min_thrust_N: 40000                   # 10% throttle floor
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
engine_count: 1
engine_positions_m: [[0, 0, -3.0]]    # relative to CG
```

**Spacecraft Lander (Apollo LM-style):**
```yaml
vehicle_type: "lander"
dry_mass_kg: 4500
propellant_mass_kg: 8200
cg_location_m: [0, 0, 1.2]
inertia_tensor_kgm2:
  [[2500, 0, 0],
   [0, 2500, 0],
   [0, 0, 1800]]
max_thrust_N: 45000
min_thrust_N: 4500                    # 10% throttle
tvc_gimbal_limit_deg: 6               # descent engine gimbal
tvc_rate_limit_deg_s: 10
isp_s: 311
leg_count: 4
leg_stroke_m: 0.9
leg_spring_k_Nm: 200000
leg_damper_c_Nsm: 20000
footpad_radius_m: 0.4
cross_section_m2: 4.5
drag_coeff: 1.2
engine_count: 1
engine_positions_m: [[0, 0, -1.5]]
rcs_thrusters: 16
rcs_thrust_N: 450
rcs_positions_m: [...]                # 16 thruster locations
```

#### 4.1.3 Physics Assumptions (Documented)

1. **Coordinate frame:** 2D planar (x horizontal, z vertical up). Origin at landing pad center, z=0 at surface.
2. **Integration:** Fixed timestep `dt = 1/60 s` (16.67 ms). RK4 integration for translational/rotational dynamics.
3. **Gravity:** `g(z) = g₀ * (R₀ / (R₀ + z))²` (inverse-square). Valid for altitude changes ≪ R₀.
4. **Atmosphere:** `ρ(z) = ρ₀ * exp(-z / H)` for exponential model. Zero for vacuum bodies.
5. **Aerodynamic forces:** `F_drag = 0.5 * ρ * v² * Cd * A` opposite velocity vector. No lift modeling in v1.
6. **Wind (Earth/Mars):** Dryden spectrum approximation. Steady component + gust turbulence. Applied as body-frame force/moment.
7. **Thrust:** `F_thrust = ṁ * Isp * g₀`. Mass flow `ṁ = throttle * ṁ_max`. TVC deflects thrust vector within gimbal limits.
8. **Leg contact:** Spring-damper model per leg. `F_leg = k * x + c * v` where `x` = compression, `v` = compression rate.
9. **Ground interaction:** Coulomb friction `F_friction = μ * F_normal` when leg in contact. No penetration (constraint).
10. **Plume-surface interaction (simplified):** Radial pressure `p(r) = p₀ * (r₀/r)²` under engine, scaled by throttle. Added as distributed load on surface.
11. **Propellant slosh (optional):** Pendulum model — slosh mass `m_s = 0.1 * propellant_mass`, spring `k_s`, damper `c_s`. Adds force/moment at CG.
12. **Mass properties:** Updated each step: `m(t) = m_dry + m_propellant(t)`. CG shift from slosh only (v1 assumes fixed dry CG).

#### 4.1.4 Landing Criteria (Configurable Thresholds)

Default values in `configs/landing_criteria.yaml`:

| Criterion | Parameter | Default | Unit | Pass Condition |
|-----------|-----------|---------|------|----------------|
| Vertical speed at contact | `max_vertical_speed` | 2.0 | m/s | `\|v_z\| < max_vertical_speed` |
| Horizontal speed at contact | `max_horizontal_speed` | 0.5 | m/s | `\|v_x\| < max_horizontal_speed` |
| Attitude at contact | `max_attitude_deg` | 2.0 | deg | `\|θ\| < max_attitude_deg` |
| Lateral position error | `landing_zone_radius` | 2.0 | m | `\|x\| < landing_zone_radius` |
| Leg compression | `max_leg_stroke_frac` | 0.8 | — | `stroke < max_leg_stroke_frac * max_stroke` |
| All legs contact | `require_all_legs` | true | bool | `all(leg_contact) == require_all_legs` |
| Tip-over detection | `tip_over_angle_deg` | 15.0 | deg | `\|θ\| < tip_over_angle_deg` |
| Fuel contingency | `min_fuel_fraction` | 0.02 | — | `propellant_frac > min_fuel_fraction` |

**Episode outcomes:**
- `SUCCESS`: All pass criteria met at first contact, no subsequent bounce > 0.5 m
- `HARD_LANDING`: Vertical speed 2–5 m/s OR leg stroke > 80% OR attitude 2–5°
- `CRASH`: Vertical speed > 5 m/s OR attitude > 10° OR tip-over
- `TIP_OVER`: CG outside support polygon after contact
- `ABORT_FUEL`: Propellant < contingency before landing
- `ABORT_CONTROL`: TVC saturated > 3 s with attitude error growing
- `ABORT_SENSOR`: Navigation covariance exceeds threshold (future)
- `TIMEOUT`: Episode exceeds `max_episode_steps` (default 1000)

---

### 4.2 Observation Space

The environment exposes a **21-dimensional continuous observation space** (`Box(-inf, inf, (21,), float32)`):

| Index | Name | Unit | Description |
|-------|------|------|-------------|
| 0 | `pos_x` | m | Horizontal position relative to pad center (+right) |
| 1 | `pos_z` | m | Vertical altitude above surface (+up) |
| 2 | `vel_x` | m/s | Horizontal velocity |
| 3 | `vel_z` | m/s | Vertical velocity (+up) |
| 4 | `angle` | rad | Pitch angle from vertical (0 = upright, + = pitched right) |
| 5 | `ang_vel` | rad/s | Pitch angular rate |
| 6 | `propellant_frac` | — | Remaining propellant fraction (0.0–1.0) |
| 7 | `leg_contact_left` | bool | Left leg ground contact (0 or 1) |
| 8 | `leg_contact_right` | bool | Right leg ground contact (0 or 1) |
| 9 | `leg_stroke_left` | m | Left leg compression (0 = extended, max_stroke = fully compressed) |
| 10 | `leg_stroke_right` | m | Right leg compression |
| 11 | `thrust_cmd` | — | Previous step throttle command (0–1) |
| 12 | `gimbal_cmd` | rad | Previous step gimbal angle command |
| 13 | `wind_x` | m/s | Current wind velocity at vehicle (body x-axis) |
| 14 | `wind_z` | m/s | Current wind velocity at vehicle (body z-axis) |
| 15 | `atm_density` | kg/m³ | Current atmospheric density at altitude |
| 16 | `dynamic_pressure` | Pa | `0.5 * ρ * v²` |
| 17 | `mass_total` | kg | Current total vehicle mass |
| 18 | `cg_z` | m | Current CG height (includes slosh offset if enabled) |
| 19 | `time_remaining` | s | Estimated hover time at current throttle (propellant / ṁ) |
| 20 | `phase` | enum | 0=descent, 1=terminal, 2=hover, 3=landing, 4=landed |

**Note:** For the spacecraft lander with RCS, indices 11–12 become `main_thrust_cmd`, `rcs_pitch_cmd`, `rcs_yaw_cmd` (3D action → 3D prev action).

---

### 4.3 Action Space

Two action space variants, selected by vehicle configuration:

#### 4.3.1 Vertical-Landing Rocket (Continuous, 2D)

`Box(low=[0.1, -0.209], high=[1.0, 0.209], shape=(2,), dtype=float32)`  
(throttle ∈ [min_thrust/max_thrust, 1.0], gimbal ∈ [-12°, +12°] in radians)

| Index | Name | Range | Description |
|-------|------|-------|-------------|
| 0 | `throttle` | [0.1, 1.0] | Normalized thrust command (maps to min/max thrust) |
| 1 | `gimbal_pitch` | [-0.209, 0.209] rad | TVC gimbal angle (+ = pitch right/nose right) |

#### 4.3.2 Spacecraft Lander (Continuous, 3D with RCS)

`Box(low=[0.1, -1.0, -1.0], high=[1.0, 1.0, 1.0], shape=(3,), dtype=float32)`

| Index | Name | Range | Description |
|-------|------|-------|-------------|
| 0 | `main_throttle` | [0.1, 1.0] | Descent engine throttle |
| 1 | `rcs_pitch` | [-1.0, 1.0] | RCS pitch torque command (normalized) |
| 2 | `rcs_yaw` | [-1.0, 1.0] | RCS yaw torque command (normalized) |

*Roll controlled passively by RCS coupling or omitted in 2D.*

---

### 4.4 Reward Function (Physics-Informed)

The reward is dense (per-step) with terminal bonuses/penalties. Designed to align with engineering landing criteria.

```python
def compute_reward(state, action, next_state, terminated, truncated, info):
    # Terminal rewards (only on terminated=True)
    if terminated:
        outcome = info.get("outcome", "UNKNOWN")
        terminal_rewards = {
            "SUCCESS": +1000.0,
            "HARD_LANDING": +200.0,
            "CRASH": -1000.0,
            "TIP_OVER": -800.0,
            "ABORT_FUEL": -500.0,
            "ABORT_CONTROL": -400.0,
            "TIMEOUT": -200.0,
        }
        return terminal_rewards.get(outcome, -100.0)
    
    # Dense shaped rewards (per step)
    reward = 0.0
    
    # 1. Position error (exponential penalty, scale 5m)
    pos_err = abs(next_state.pos_x)
    reward += -10.0 * (1.0 - np.exp(-pos_err / 5.0))
    
    # 2. Horizontal velocity error (scale 2 m/s)
    vel_err = abs(next_state.vel_x)
    reward += -5.0 * (1.0 - np.exp(-vel_err / 2.0))
    
    # 3. Vertical velocity (critical for soft landing)
    # Penalize descent rate > 1 m/s; reward near-zero at contact
    if next_state.vel_z < -1.0:
        reward += -20.0 * (abs(next_state.vel_z) - 1.0)
    elif next_state.pos_z < 5.0:  # near ground
        reward += +5.0 * np.exp(-abs(next_state.vel_z) / 0.5)
    
    # 4. Attitude stability (scale 0.1 rad ≈ 5.7°)
    attitude_err = abs(next_state.angle)
    reward += -15.0 * (1.0 - np.exp(-attitude_err / 0.1))
    
    # 5. Angular rate damping
    reward += -3.0 * abs(next_state.ang_vel)
    
    # 6. Control effort (fuel efficiency)
    reward += -0.1 * action[0]  # throttle
    reward += -0.05 * abs(action[1])  # gimbal/rcs
    
    # 7. Leg compression smoothing (near ground)
    if next_state.pos_z < 3.0:
        max_stroke = max(next_state.leg_stroke_left, next_state.leg_stroke_right)
        if max_stroke > 0.8 * vehicle.max_leg_stroke:
            reward += -50.0 * (max_stroke / vehicle.max_leg_stroke - 0.8)
    
    # 8. Fuel margin awareness
    if next_state.propellant_frac < 0.1:
        reward += -10.0 * (0.1 - next_state.propellant_frac) / 0.1
    
    return reward
```

**Reward components summary:**
| Component | Weight | Purpose |
|-----------|--------|---------|
| Terminal outcome | ±1000 | Dominant signal for success/failure |
| Position | -10 | Center on pad |
| Horizontal velocity | -5 | Zero lateral speed |
| Vertical velocity | -20 / +5 | Soft descent, zero at contact |
| Attitude | -15 | Stay upright |
| Angular rate | -3 | Damping |
| Control effort | -0.1 / -0.05 | Fuel efficiency |
| Leg stroke | -50 | Prevent bottoming out |
| Fuel margin | -10 | Preserve contingency |

---

### 4.5 Agent and Training

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-AG-01 | The application shall support training an initial RL agent using PPO (Stable-Baselines3) with a documented configuration. | Must |
| FR-AG-02 | Training shall accept a YAML configuration containing hyperparameters, total timesteps, random seed, and environment config. | Must |
| FR-AG-03 | The application shall save trained model checkpoints with metadata (config hash, seed, timesteps, git commit). | Must |
| FR-AG-04 | The application shall load a compatible saved model for inference and evaluation. | Must |
| FR-AG-05 | The application shall record training progress (episode reward, length, loss) to TensorBoard and CSV. | Should |
| FR-AG-06 | The design shall permit comparison with a baseline (random agent, heuristic controller) and alternative algorithms (SAC, TD3). | Should |
| FR-AG-07 | A random-agent baseline and a simple PID/heuristic baseline shall be run and documented before PPO training. | Must |

**PPO Baseline Configuration (starting point):**
```yaml
algorithm: "PPO"
policy: "MlpPolicy"
total_timesteps: 1_000_000
learning_rate: 3e-4
n_steps: 2048
batch_size: 64
n_epochs: 10
gamma: 0.99
gae_lambda: 0.95
clip_range: 0.2
ent_coef: 0.01
vf_coef: 0.5
max_grad_norm: 0.5
seed: 42
device: "auto"
```

---

### 4.6 Evaluation and Experiment Records

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-EVAL-01 | The user shall configure the number of evaluation episodes (default 100). | Must |
| FR-EVAL-02 | Evaluation shall use a fixed seed set (e.g., 100 seeds: 0–99) for reproducibility. | Must |
| FR-EVAL-03 | Per-episode recording: reward, length, outcome, final pos/vel/angle, fuel used, max leg stroke. | Must |
| FR-EVAL-04 | Aggregate statistics: success rate (with 95% CI), crash rate, hard landing rate, mean/std reward, mean final vertical/horizontal speed, mean final attitude. | Must |
| FR-EVAL-05 | Experiment record shall include: model identifier, environment config hash, seed set, software version (git commit), dependency versions, timestamp. | Must |
| FR-EVAL-06 | The user shall inspect prior experiment summaries via CLI and dashboard. | Should |
| FR-EVAL-07 | Evaluation shall not silently mix results from different models or configurations. | Must |
| FR-EVAL-08 | Statistical significance testing (bootstrap CI) for success rate comparisons. | Should |

**Experiment Storage Layout (file-based):**
```
experiments/
  20260115_143022_abc123/           # timestamp_confighash
    config.yaml                     # full resolved config
    metrics.json                    # aggregate + per-episode
    model.zip                       # SB3 model
    training_log.csv                # training curve
    eval_seeds.txt                  # seeds used
```

---

### 4.7 Dashboard

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-UI-01 | The dashboard shall provide a clear entry point to run a simulation with an available model. | Must |
| FR-UI-02 | The dashboard shall display the simulation view when rendering is enabled (60 FPS target). | Must |
| FR-UI-03 | The dashboard shall display key live telemetry: position, velocity, angle, propellant, leg status, thrust/gimbal commands. | Must |
| FR-UI-04 | The dashboard shall display current episode state and final outcome with classification. | Must |
| FR-UI-05 | The dashboard shall display evaluation summaries: success rate, crash rate, reward statistics with confidence intervals. | Must |
| FR-UI-06 | The dashboard shall communicate loading, running, completed, and error states clearly. | Must |
| FR-UI-07 | The dashboard shall allow selection among available model checkpoints and supported configurations. | Must |
| FR-UI-08 | The dashboard shall allow selection of planetary-body profile and vehicle configuration before simulation. | Must |
| FR-UI-09 | The dashboard shall display the selected world's environmental parameters and safe-landing criteria. | Must |
| FR-UI-10 | The dashboard shall allow selection between vertical-landing rocket and spacecraft-lander vehicle models. | Must |
| FR-UI-11 | The dashboard shall support running batch evaluation and displaying results in real-time. | Should |

**Technology decision (resolves Open Decision #2):** **Streamlit** — pure Python, browser-based, auto-reload, minimal dependencies, shares via URL.

---

### 4.8 Project Documentation and Developer Workflow

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-DOC-01 | The repository shall document installation, environment setup, and commands to run the application. | Must |
| FR-DOC-02 | The repository shall document how to train, evaluate, and load a model. | Must |
| FR-DOC-03 | The repository shall document the environment observation space, action space, reward interpretation, termination behavior, physics assumptions, planetary parameters, and safe-landing criteria. | Must |
| FR-DOC-04 | Important technical decisions shall be recorded with context and rationale in `docs/decisions/`. | Must |
| FR-DOC-05 | The repository shall maintain a current project status, completed work, open decisions, and next steps. | Must |

---

## 5. AI Development Agent and Project Memory Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-AI-01 | The repository shall provide `AGENTS.md` with instructions for AI coding assistants and pointers to authoritative project documents. | Must |
| FR-AI-02 | The project shall define reusable skills for lifecycle activities (requirements, architecture, implementation, code review, testing) in `.claude/skills/`. | Should |
| FR-AI-03 | Each skill shall state its purpose, when to use it, required inputs, expected outputs, and completion checks. | Must |
| FR-AI-04 | AI-assisted changes shall respect approved requirements and documented architecture decisions. | Must |
| FR-AI-05 | At the end of a substantial work session, the project status shall be updated with completed work, changed files, decisions, unresolved questions, and next steps. | Must |
| FR-AI-06 | The AI assistant shall not treat an unapproved proposal or assumption as an approved project decision. | Must |
| FR-AI-07 | Project memory shall be stored in version-controlled repository documents, not depend solely on chat history or a model's private memory. | Must |
| FR-AI-08 | The project shall retain a traceable link between requirements, implementation tasks, and tests where practical. | Should |

**Project Memory Layout:**
- `AGENTS.md`: AI agent instructions + document pointers
- `docs/project/PROJECT_STATUS.md`: current phase, progress, blockers, next actions
- `docs/project/DECISIONS.md`: decision log with date, status, rationale, consequences
- `docs/project/ROADMAP.md`: phases and milestone tracking
- `.claude/skills/<skill-name>/SKILL.md`: reusable skill instructions

---

## 6. Non-Functional Requirements (NFR)

| ID | Quality Area | Requirement | Priority |
|----|--------------|-------------|----------|
| NFR-01 | Compatibility | The project shall support a documented, reproducible Python environment (Python 3.11+, uv/poetry). | Must |
| NFR-02 | Maintainability | Environment, agent, evaluation, dashboard, and configuration shall have clear module boundaries. | Must |
| NFR-03 | Reproducibility | Runs shall record seeds, configuration, model identity, and relevant dependency versions. | Must |
| NFR-04 | Reliability | Invalid configuration and missing/incompatible model files shall produce clear errors. | Must |
| NFR-05 | Testability | Core logic (physics, reward, config loading) shall be testable without dashboard. | Must |
| NFR-06 | Performance | PPO 1M steps < 30 min on Apple M2 / RTX 3060; evaluation 100 episodes < 60 s. | Should |
| NFR-07 | Usability | A first-time reviewer shall follow documented setup and launch a demo without editing source. | Must |
| NFR-08 | Observability | Important simulation and training failures shall provide actionable logs/error messages. | Must |
| NFR-09 | Portability | The project shall avoid requiring paid cloud infrastructure for core workflow. | Must |
| NFR-10 | Safety & Scope | The application shall clearly state it is educational/research software, not for real vehicle control. | Must |
| NFR-11 | Physics Transparency | Planetary/vehicle models shall document units, assumptions, simplifications, known limitations. | Must |
| NFR-12 | Extensibility | Planetary profiles and vehicle configs shall be data-driven (YAML), separated from core logic. | Must |

---

## 7. Primary Use Cases

### UC-01: Run a Landing Simulation
**Actor:** Project owner, technical reviewer, portfolio viewer  
**Preconditions:** Application installed; trained model and supported config available.  
**Flow:**
1. User opens dashboard (`aeropilot dashboard` or `streamlit run dashboard/app.py`)
2. User selects planetary body, vehicle, model, simulation settings
3. User starts landing attempt
4. Application loads model, initializes environment with seed
5. Agent selects actions, environment advances at 60 Hz
6. Dashboard displays simulation view + live telemetry
7. Application reports final outcome + summary metrics

### UC-02: Train an Agent
**Actor:** Project owner / developer  
**Preconditions:** Dependencies installed; valid training config exists.  
**Flow:**
1. User runs `aeropilot train --config configs/train_ppo.yaml`
2. Application initializes environment and PPO agent
3. Training proceeds for configured timesteps
4. Progress logged to TensorBoard + CSV
5. Model checkpoint + metadata saved to `experiments/`

### UC-03: Evaluate a Trained Agent
**Actor:** Project owner / developer, technical reviewer  
**Preconditions:** Compatible trained model available.  
**Flow:**
1. User runs `aeropilot eval --model experiments/.../model.zip --episodes 100`
2. Application runs episodes with fixed seed set (0–99)
3. Per-episode outcomes and metrics recorded
4. Aggregate statistics calculated with 95% bootstrap CI
5. Experiment record saved to `experiments/`

### UC-04: Resume AI-Assisted Project Work
**Actor:** Project owner and AI development assistant  
**Preconditions:** Repository contains project context and current status documents.  
**Flow:**
1. AI reads `AGENTS.md` and linked project context
2. AI checks current phase, approved decisions, requirements, open tasks
3. AI confirms intended task against current project state
4. AI performs only work within approved scope
5. AI updates relevant documentation and project status after substantial changes

---

## 8. Acceptance Criteria for First Release

The first release is functionally complete when:

- [ ] Documented local setup (`uv sync` / `pip install -e .`) creates working environment
- [ ] 2D AeroPilot Gymnasium-compatible physics environment initializes and steps for Earth, Moon, Mars using documented planetary profiles
- [ ] Both vertical-landing rocket and spacecraft-lander vehicle models selectable and simulated via config
- [ ] Planetary-body and vehicle parameters selectable through YAML configuration
- [ ] Safe-landing criteria explicit, measurable, tested, and configurable
- [ ] Environment architecture supports adding planetary profiles without changing agent interface
- [ ] Fixed-timestep (1/60s) RK4 physics integration with documented assumptions
- [ ] Observation space (21D) and action spaces (2D/3D continuous) match specifications
- [ ] Reward function implemented per §4.4 with terminal and shaped components
- [ ] Agent trainable using documented PPO configuration (Stable-Baselines3)
- [ ] Saved model loadable and usable for inference
- [ ] Dashboard (Streamlit) displays simulation and relevant live telemetry
- [ ] Episode outcomes classified and reported per §4.1.4
- [ ] Batch evaluation produces per-episode and aggregate results with 95% CI
- [ ] Experiment metadata saved sufficiently to reproduce or explain a run
- [ ] Automated tests cover: physics integration, reward computation, config loading, environment reset/step, landing criteria evaluation, config validation
- [ ] Project documentation explains setup, training, evaluation, limitations, results
- [ ] Reviewer can follow documented workflow to run a demonstration
- [ ] `AGENTS.md` and project memory structure in place

**Numerical agent-performance targets** will be established after baseline experiments. A single successful episode is not sufficient evidence of reliable performance.

---

## 9. Traceability Approach

Requirements use stable identifiers (BR, FR-ENV, FR-AG, FR-EVAL, FR-UI, FR-DOC, FR-AI, NFR, UC). During implementation, tasks and tests reference these identifiers. This allows answering:
- Which requirement does this feature satisfy?
- Where is it implemented?
- Which test verifies it?
- What is still incomplete?

---

## 10. Resolved Decisions (Previously Open)

| Decision | Resolution | Rationale |
|----------|------------|-----------|
| Agent skill format | `.claude/skills/<name>/SKILL.md` with frontmatter | Works with Claude Code, portable, version-controlled |
| Dashboard access | **Streamlit** (local web app in browser) | Pure Python, no build, auto-reload, shares via URL |
| Training control | CLI (`aeropilot train`) for training; dashboard for eval/demo | Keeps dashboard simple; training is long-running |
| Experiment storage | File-based `experiments/{timestamp}_{hash}/` | Simple, git-friendly, no DB dependency |
| Performance target | **Measure baseline first**; hypothesis: ≥50% success on LunarLander-v3 after 500k steps | Data-driven, not invented |

---

## 11. Confirmed Project-Owner Decisions

1. **Initial planetary bodies:** Earth, Moon, Mars.
2. **Simulation dimension:** 2D for first release.
3. **Vehicle types:** Both reusable vertical-landing rockets and spacecraft landers.
4. **Physics timestep:** Fixed 1/60 s with RK4 integration.
5. **Observation space:** 21-dimensional continuous (specified in §4.2).
6. **Action spaces:** 2D continuous (rocket) / 3D continuous (lander) as specified in §4.3.
7. **Landing criteria:** Thresholds in §4.1.4 with configurable YAML.
8. **Reward function:** Physics-informed dense + terminal as specified in §4.4.

Detailed equations, parameter values, vehicle configurations, and model fidelity are specified in this document and will be validated during Phase 3 architecture and design.

---

## 12. Phase 2 Exit Criteria

- [x] Business requirements reviewed and approved.
- [x] Functional requirements reviewed and approved.
- [x] Non-functional requirements reviewed and approved.
- [x] Primary use cases reviewed and approved.
- [x] First-release acceptance criteria reviewed and approved.
- [x] AI agent skills and project-memory expectations agreed.
- [x] Open decisions resolved.

**Next phase:** Phase 3, Technical Architecture and Design.