# Component Specifications

**Phase 4: UI/UX Design**  
**Maps to:** `src/aeropilot/dashboard/components/` (Phase 5 implementation)  
**Based on:** Dashboard Wireframes, Telemetry Layout, Simulation View, Results Viz, Style Guide

---

## 1. Component Architecture

```
src/aeropilot/dashboard/
├── __init__.py
├── app.py                 # Main entry, routing, state management
├── components/
│   ├── __init__.py
│   ├── simulation_view.py     # 60 FPS rendering, canvas, HUD
│   ├── telemetry.py           # 4×3 grid, landing gear, outcome banner
│   ├── results.py             # Summary cards, breakdown, tables, charts
│   ├── controls.py            # Sidebar config selectors
│   └── env_params.py          # Collapsible env params panel
├── state.py                 # Session state management
└── utils.py                 # Helpers: color coding, formatting, transforms
```

---

## 2. Component Specifications

### 2.1 `simulation_view.py`

**Purpose:** Render 60 FPS simulation view with HUD overlay

**Interface:**
```python
def render_simulation_view(
    frame: np.ndarray,           # (600, 800, 3) RGB from env.render()
    telemetry: dict,             # Live telemetry dict
    outcome: Optional[str],      # Current outcome string
    episode_reward: float,       # Cumulative reward
    sim_running: bool,           # True during active sim
) -> None:
    """Render simulation view with HUD overlay."""
```

**Sub-components:**
- `render_canvas(frame)` — `st.image(frame, use_container_width=True)`
- `render_hud(telemetry, episode_reward)` — Top-left overlay
- `render_scale_bar(zoom)` — Bottom-right
- `render_compass(pitch_deg)` — Top-right

**State reads:** `st.session_state.frame`, `.telemetry`, `.outcome`, `.episode_reward`, `.sim_running`

**Performance:** Must render < 16ms/frame for 60 FPS

---

### 2.2 `telemetry.py`

**Purpose:** Live telemetry grid, landing gear status, outcome banner

**Interface:**
```python
def render_telemetry_grid(
    telemetry: dict,
    vehicle_config: VehicleConfig,
    max_leg_stroke: float,
) -> None:
    """Render 4×3 telemetry grid with color-coded cards."""

def render_landing_gear(
    telemetry: dict,
    vehicle_config: VehicleConfig,
) -> None:
    """Render dual leg status with progress bars and contact state."""

def render_outcome_banner(
    outcome: Optional[str],
    info: dict,
    episode_reward: float,
) -> None:
    """Render color-coded outcome banner with key final state."""
```

**Telemetry Grid (4 rows × 3 cols):**

| Row | Col 1 | Col 2 | Col 3 |
|-----|-------|-------|-------|
| 1 | ALTITUDE (m) | VERTICAL SPEED (m/s) | HORIZONTAL POS (m) |
| 2 | VERTICAL VEL (m/s) | HORIZONTAL VEL (m/s) | HORIZ SPEED (m/s) |
| 3 | PITCH ANGLE (°) | PITCH RATE (°/s) | FUEL (%) |
| 4 | THROTTLE (%) | GIMBAL (°) | STEP / TIME |

**Color Coding:** Each metric card uses `get_metric_color(metric_name, value)` from `utils.py`

**Landing Gear:**
- Two vertical cards (Left/Right)
- Progress bar: `stroke / max_stroke`
- Contact badge: `✅ CONTACT` (green) / `⭕ NO CONTACT` (gray)
- Warning if stroke > 80%: red progress bar

**Outcome Banner:**
- Maps outcome → `st.success`/`st.warning`/`st.error`/`st.info`
- Shows key final state: alt, vel, angle, fuel

---

### 2.3 `controls.py`

**Purpose:** Sidebar configuration selectors

**Interface:**
```python
def render_sidebar() -> tuple[str, str, Optional[str], int, bool]:
    """Render sidebar config. Returns (planet, vehicle, model_path, seed, deterministic)."""
```

**Sections:**

1. **Configuration** (always visible)
   - `st.selectbox("Planet", ["earth", "moon", "mars"])`
   - `st.selectbox("Vehicle", ["rocket_vtv", "lander"])`
   - `st.selectbox("Model", model_files, format_func=lambda x: Path(x).parent.name)`
   - `st.number_input("Seed", min_value=0, value=42)`
   - `st.checkbox("Deterministic", value=True)`

2. **Environment Parameters** (collapsible)
   - Static params from `load_planet(planet)`
   - Live values from telemetry (density, wind, dyn pressure)

3. **Vehicle Parameters** (collapsible)
   - Static from `load_vehicle(vehicle)`

4. **Simulation** (always visible)
   - `st.number_input("Max Steps", min=100, max=5000, value=1000)`
   - `st.checkbox("Deterministic Policy", value=True)`

4. **Action Buttons**
   - `st.button("▶️ Run", type="primary", disabled=sim_running or not model)`
   - `st.button("⏹️ Stop", disabled=not sim_running)`

**Returns:** `(planet, vehicle, model_path, max_steps, deterministic)`

---

### 2.4 `env_params.py`

**Purpose:** Collapsible panel showing static + dynamic environmental parameters

**Interface:**
```python
def render_env_params_panel(
    planet: PlanetProfile,
    telemetry: dict,
) -> None:
    """Render collapsible sidebar panel with static + dynamic env params."""
```

**Static (from PlanetProfile):**
- Gravity, atmosphere, scale height, wind model
- Surface friction, bearing capacity, max slope

**Dynamic (from telemetry):**
- Current altitude, density, wind (body frame), dynamic pressure

**Layout:**
```python
with st.sidebar.expander("Environment Parameters", expanded=False):
    # Static table
    st.write(f"**Gravity:** {planet.gravity} m/s² ({planet.gravity_model.value})")
    st.write(f"**Atmosphere:** {'Yes' if planet.has_atmosphere else 'No'}")
    if planet.has_atmosphere:
        st.write(f"  Density: {planet.sea_level_density} kg/m³")
        st.write(f"  Scale Height: {planet.scale_height/1000:.1f} km")
    st.write(f"**Wind:** {planet.wind_model.value}")
    st.write(f"**Surface μ:** {planet.surface_friction}")
    st.write(f"**Max Slope:** {planet.max_slope_deg}°")
    
    st.divider()
    
    # Dynamic
    st.write("**Current Conditions:**")
    st.write(f"Altitude: {telemetry.get('pos_z', 0):.1f} m")
    st.write(f"Density: {telemetry.get('atm_density', 0):.3f} kg/m³")
    st.write(f"Wind: ({telemetry.get('wind_x', 0):.1f}, {telemetry.get('wind_z', 0):.1f}) m/s")
    st.write(f"Dyn. Press: {telemetry.get('dynamic_pressure', 0)/1000:.2f} kPa")
```

---

### 2.5 `results.py`

**Purpose:** Evaluation results browser with summary, breakdown, tables, charts

**Interface:**
```python
def render_evaluation_results() -> None:
    """Render evaluation results browser tab."""

def render_summary_cards(aggregates: AggregateMetrics) -> None:
    """Render 4 summary cards: success rate, mean reward, crash rate, episodes."""

def render_outcome_breakdown(aggregates: AggregateMetrics) -> None:
    """Render horizontal stacked bar with outcome rates."""

def render_final_state_table(aggregates: AggregateMetrics) -> None:
    """Render final state table (successful landings only)."""

def render_reward_histogram(per_episode: List[EpisodeMetrics]) -> None:
    """Render Plotly histogram with mean/median/CI lines."""

def render_experiment_selector() -> Optional[Path]:
    """Select experiment directory. Returns selected Path."""

def render_export_options(result: EvaluationResult) -> None:
    """Download JSON/CSV, shareable URL."""
```

**Data Flow:**
```python
# In app.py Evaluation tab:
selected_exp = render_experiment_selector()
if selected_exp:
    with open(selected_exp / "evaluation.json") as f:
        result = EvaluationResult(**json.load(f))
    render_summary_cards(result.aggregates)
    render_outcome_breakdown(result.aggregates)
    render_final_state_table(result.aggregates)
    render_reward_histogram(result.per_episode)
    render_export_options(result)
```

---

### 2.6 `state.py`

**Purpose:** Centralized session state management with type hints

**Interface:**
```python
# Session state keys (type hints for IDE)
class SessionState:
    sim_running: bool
    sim_thread: Optional[Thread]
    env: Optional[AeroPilotEnv]
    model: Optional[PPO]
    frame: Optional[np.ndarray]          # (600, 800, 3) RGB
    telemetry: dict
    outcome: Optional[str]
    episode_reward: float
    deterministic: bool
    max_steps: int
    current_planet: str
    current_vehicle: str
    current_model_path: Optional[str]
    current_seed: int

def init_session_state() -> None:
    """Initialize all session state keys with defaults."""
    
def reset_simulation_state() -> None:
    """Clean up env, thread, model on stop/reset."""
```

**Implementation:**
```python
def init_session_state():
    defaults = {
        "sim_running": False,
        "sim_thread": None,
        "env": None,
        "model": None,
        "frame": None,
        "telemetry": {},
        "outcome": None,
        "episode_reward": 0.0,
        "deterministic": True,
        "max_steps": 1000,
        "current_planet": "earth",
        "current_vehicle": "rocket_vtv",
        "current_model_path": None,
        "current_seed": 42,
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default
```

---

### 2.7 `utils.py`

**Purpose:** Shared helpers for formatting, colors, transforms

**Interface:**
```python
# Color coding
def get_metric_color(metric_name: str, value: float, vehicle_config: Optional[VehicleConfig] = None) -> str:
    """Return 'green'|'yellow'|'red'|'blue' based on metric thresholds."""

def get_outcome_color(outcome: str) -> str:
    """Map outcome → Streamlit color: 'success'|'warning'|'error'|'info'."""

def get_outcome_icon(outcome: str) -> str:
    """Return emoji icon for outcome."""

# Formatting
def format_metric(value: float, unit: str, precision: int = 1) -> str:
    """Format metric with unit: '123.4 m/s'"""

def format_percentage(frac: float) -> str:
    """Format fraction as percentage: '67%'"""

def format_time(seconds: float) -> str:
    """Format seconds as '2m 34s' or '1.2s'"""

# Transforms
def world_to_screen(x_m: float, z_m: float, center_x: float, zoom: float = 8.0) -> tuple[int, int]:
    """World meters → screen pixels."""

def rad2deg(rad: float) -> float:
    """Radians to degrees."""

def get_phase_label(phase: int) -> str:
    """Phase enum → label: 'DESCENT', 'TERMINAL', 'HOVER', 'LANDING', 'LANDED'."""

# Experiment helpers
def list_experiments() -> List[dict]:
    """Return list of experiment dirs with summary metadata."""

def get_experiment_summary(exp_dir: Path) -> Optional[dict]:
    """Load summary.json from experiment dir."""
```

---

## 3. Data Flow

### 3.1 Simulation Loop (Background Thread)

```
User clicks [Run]
    │
    ▼
start_simulation(planet, vehicle, model_path, max_steps, deterministic)
    │
    ├── Create AeroPilotEnv
    ├── Load PPO model
    ├── env.reset(seed=current_seed)
    ├── Store in session_state: env, model, obs
    ├── sim_running = True
    └── Start background thread: simulation_loop()

simulation_loop():
    while sim_running and not terminated/truncated:
        action, _ = model.predict(obs, deterministic=deterministic)
        obs, reward, terminated, truncated, info = env.step(action)
        
        # Update session state (thread-safe via atomic dict update)
        st.session_state.obs = obs
        st.session_state.telemetry = extract_telemetry(info)
        st.session_state.episode_reward += reward
        st.session_state.frame = env.render()  # RGB array
        
        if terminated or truncated:
            st.session_state.outcome = info["outcome"]
            st.session_state.sim_running = False
            env.close()
            break
        
        time.sleep(1/60)  # 60 FPS target
    
    st.rerun()  # Trigger UI update
```

### 3.2 UI Render Loop (Main Thread)

```
Main thread (Streamlit rerun every ~16ms):
    │
    ├── render_sidebar() → returns config
    ├── render tabs:
    │   ├── Simulation Tab:
    │   │   ├── if sim_running: run_simulation_step()
    │   │   ├── render_simulation_view(frame, telemetry, outcome, reward)
    │   │   └── render_telemetry_grid(telemetry, vehicle_config)
    │   ├── Evaluation Tab:
    │   │   └── render_evaluation_results()
    │   └── Info Tab:
    │       └── render_system_info()
    └── if sim_running: st.rerun() (via background thread)
```

---

## 4. Configuration

### 4.1 Streamlit Config (`.streamlit/config.toml`)

```toml
[theme]
primaryColor = "#1565C0"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F5F5F5"
textColor = "#212121"
font = "sans-serif"

[server]
port = 8501
address = "localhost"
headless = false
runOnSave = true

[browser]
gatherUsageStats = false

[runner]
magicEnabled = true
installTracer = false
fixMatplotlib = true
```

### 4.2 Component Defaults

```python
# In state.py or config
DEFAULT_PLANET = "earth"
DEFAULT_VEHICLE = "rocket_vtv"
DEFAULT_SEED = 42
DEFAULT_MAX_STEPS = 1000
DEFAULT_N_ENVS = 8
DEFAULT_DETERMINISTIC = True
ZOOM_DEFAULT = 8.0  # px/m
TARGET_FPS = 60
FRAME_SHAPE = (600, 800, 3)  # H, W, C
```

---

## 5. Implementation Checklist

| Component | Status | Priority |
|-----------|--------|----------|
| `state.py` | ✅ (in app.py) | High |
| `utils.py` | ⏳ | High |
| `controls.py` | ✅ (in app.py) | High |
| `env_params.py` | ✅ (in app.py) | Medium |
| `simulation_view.py` | ⏳ | High |
| `telemetry.py` | ⏳ | High |
| `results.py` | ⏳ | Medium |
| `app.py` refactor | ⏳ | High |
| CSS injection | ⏳ | Medium |
| Pygame backend (optional) | ⏳ | Low |

---

## 6. Testing

```python
# tests/test_dashboard.py

def test_telemetry_color_coding():
    """Test metric color thresholds."""
    assert get_metric_color("vertical_speed", -0.5) == "green"
    assert get_metric_color("vertical_speed", -2.0) == "yellow"
    assert get_metric_color("vertical_speed", -6.0) == "red"

def test_outcome_colors():
    assert get_outcome_color("SUCCESS") == "success"
    assert get_outcome_color("HARD_LANDING") == "warning"
    assert get_outcome_color("CRASH") == "error"

def test_world_to_screen():
    assert world_to_screen(0, 100, 0, 8.0) == (400, 200)  # center
    assert world_to_screen(10, 100, 0, 8.0) == (480, 200)  # right

def test_format_functions():
    assert format_metric(123.456, "m/s") == "123.5 m/s"
    assert format_percentage(0.67) == "67%"
    assert format_time(154.5) == "2m 34s"
```

---

*These specifications provide the contract for Phase 5 implementation. Each component is independently testable and follows the single-responsibility principle. The design maps directly to FR-UI-01 through FR-UI-11 and the current `src/aeropilot/dashboard/app.py` monolithic implementation.*