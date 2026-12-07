# Telemetry Layout Specification

**Phase 4: UI/UX Design**  
**Based on:** FR-UI-03 (live telemetry), FR-UI-09 (environmental parameters), Observation Space §4.2  
**Maps to:** `src/aeropilot/dashboard/components/telemetry.py` (future)

---

## 1. Telemetry Data Model

### 1.1 Source: Environment Info Dict
```python
# From AeroPilotEnv._get_info() and physics.evaluate_landing()
telemetry = {
    # Position
    "pos_x": float,      # m, horizontal from pad center (+right)
    "pos_z": float,      # m, altitude above surface (+up)
    
    # Velocity
    "vel_x": float,      # m/s, horizontal (+right)
    "vel_z": float,      # m/s, vertical (+up)
    
    # Attitude
    "angle": float,      # rad, pitch from vertical (0=upright, +=pitched right)
    "ang_vel": float,    # rad/s, pitch rate
    
    # Propulsion
    "propellant_frac": float,   # 0.0-1.0, remaining propellant
    "prev_throttle": float,     # 0.0-1.0, last throttle command
    "prev_gimbal": float,       # rad, last gimbal command
    
    # Landing Gear
    "leg_contact_left": bool,
    "leg_contact_right": bool,
    "leg_stroke_left": float,   # m, compression (0=extended)
    "leg_stroke_right": float,
    
    # Environment
    "wind_x": float,       # m/s, body frame
    "wind_z": float,
    "atm_density": float,  # kg/m³
    "dynamic_pressure": float,  # Pa
    
    # Episode
    "step_count": int,
    "episode_reward": float,
}
```

### 1.2 Derived Telemetry (Computed in Dashboard)
```python
derived = {
    "altitude_km": pos_z / 1000,
    "vertical_speed_m_s": vel_z,
    "horizontal_speed_m_s": vel_x,
    "speed_m_s": sqrt(vel_x**2 + vel_z**2),
    "pitch_deg": rad2deg(angle),
    "pitch_rate_deg_s": rad2deg(ang_vel),
    "propellant_pct": propellant_frac * 100,
    "throttle_pct": prev_throttle * 100,
    "gimbal_deg": rad2deg(prev_gimbal),
    "leg_stroke_pct_left": leg_stroke_left / max_stroke * 100,
    "leg_stroke_pct_right": leg_stroke_right / max_stroke * 100,
    "max_leg_stroke_pct": max(stroke_left, stroke_right) / max_stroke * 100,
    "dynamic_pressure_kpa": dynamic_pressure / 1000,
    "time_remaining_s": propellant_mass / mdot if throttle > 0 else inf,
}
```

---

## 2. Telemetry Grid Layout (Desktop: 4×2 Grid)

```
┌─────────────────────────────────────────────────────────────┐
│                    LIVE TELEMETRY                           │
├──────────────────┬──────────────────┬──────────────────────┤
│ ALTITUDE         │ VERTICAL SPEED   │ HORIZONTAL POSITION  │
│ 1,234.5 m        │     -2.3 m/s     │        +12.3 m       │
│ ████████░░ 82%   │ ▼▼▼▼░░░░░░ 2.3   │ ◄─────┬─────►        │
├──────────────────┼──────────────────┼──────────────────────┤
│ VERTICAL VEL     │ HORIZONTAL VEL   │ HORIZONTAL SPEED     │
│     -2.3 m/s     │     +0.4 m/s     │       0.5 m/s        │
│ ▼▼▼▼░░░░░░ 2.3   │ ►►░░░░░░░░ 0.4   │ ►►►►░░░░░░ 0.5      │
├──────────────────┼──────────────────┼──────────────────────┤
│ PITCH ANGLE      │ PITCH RATE       │ FUEL REMAINING       │
│      +1.2°       │     -0.8°/s      │       67%            │
│ ███░░░░░░░░ 1.2° │ ◄◄░░░░░░░░ 0.8  │ ████████░░ 67%       │
├──────────────────┼──────────────────┼──────────────────────┤
│ THROTTLE         │ GIMBAL ANGLE     │ STEP / TIME          │
│      78%         │      -3.2°       │  142 / 2.3s          │
│ ████████░░ 78%   │ ◄◄►►░░░░░░ 3.2°  │ 142 / 1000 (2.3s)   │
└──────────────────┴──────────────────┴──────────────────────┘
```

---

## 3. Metric Card Specification

### 3.1 Card Structure
```python
@dataclass
class MetricCard:
    label: str                    # "ALTITUDE"
    value: float                  # 1234.5
    unit: str                     # "m"
    format: str                   # "{:.1f}" or "{:.0f}"
    bar_value: float              # 0.0-1.0 for progress bar
    bar_color: str                # "green" | "yellow" | "red" | "blue"
    trend: Optional[str]          # "up" | "down" | "stable"
    warning: bool                 # True if outside safe bounds
```

### 3.2 Color Coding Rules

| Metric | Green (Safe) | Yellow (Caution) | Red (Danger) |
|--------|--------------|------------------|--------------|
| Altitude | > 100m | 10-100m | < 10m |
| Vertical Speed | -1 to 0 m/s | -5 to -1 m/s | < -5 m/s |
| Horizontal Speed | < 0.5 m/s | 0.5-2 m/s | > 2 m/s |
| Pitch Angle | < 2° | 2-5° | > 5° |
| Pitch Rate | < 5°/s | 5-15°/s | > 15°/s |
| Fuel | > 20% | 5-20% | < 5% |
| Throttle | 30-80% | 10-30% or 80-95% | < 10% or > 95% |
| Leg Stroke | < 50% | 50-80% | > 80% |
| Dynamic Pressure | < 5 kPa | 5-20 kPa | > 20 kPa |

---

## 4. Landing Gear Status Component

```
┌─────────────────────────────────────────────────────────────┐
│ LANDING GEAR                                    [Status]    │
├─────────────────────────────────────────────────────────────┤
│ Left Leg                                                    │
│ ████████████░░ 82%    ████████████  (progress bar)          │
│ Stroke: 1.23m / 1.50m    ✅ CONTACT                          │
├─────────────────────────────────────────────────────────────┤
│ Right Leg                                                   │
│ ███████████░░░ 79%    ██████████░░                          │
│ Stroke: 1.19m / 1.50m    ✅ CONTACT                          │
├─────────────────────────────────────────────────────────────┤
│ Max Stroke: 82% (Safe)    All Legs: ✅ CONTACT              │
└─────────────────────────────────────────────────────────────┘
```

**States:**
- `CONTACT` (green) — leg on ground
- `EXTENDED` (blue) — leg deployed, no contact
- `RETRACTED` (gray) — leg stowed
- `COMPRESSED > 80%` (red warning) — bottoming out risk

---

## 5. Episode Outcome Banner

```
┌─────────────────────────────────────────────────────────────┐
│ ✅ OUTCOME: SUCCESS          Episode Reward: +1,000         │
│ Alt: 0.0m  Vel: (-0.1, -0.8)  Angle: 0.3°  Fuel: 34%       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ ⚠️ OUTCOME: HARD_LANDING    Episode Reward: +200           │
│ Alt: 0.0m  Vel: (-0.4, -3.2)  Angle: 3.1°  Fuel: 12%       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ ❌ OUTCOME: CRASH              Episode Reward: -1,000       │
│ Alt: 0.0m  Vel: (-1.2, -12.4)  Angle: 18.7°  Fuel: 3%      │
└─────────────────────────────────────────────────────────────┘
```

**Color mapping:**
- `SUCCESS` → `st.success` (green)
- `HARD_LANDING` → `st.warning` (yellow)
- `CRASH`, `TIP_OVER`, `ABORT_*` → `st.error` (red)
- `TIMEOUT` → `st.info` (blue)

---

## 6. Environmental Parameters Panel (Sidebar)

```
┌─────────────────────────────────────────────────────────────┐
│ Environment Parameters                    [Collapse ▼]       │
├─────────────────────────────────────────────────────────────┤
│ Planet: Earth                                                 │
│ ┌─────────────┬─────────────┬─────────────┐                 │
│ │ Gravity     │ 9.81 m/s²   │ (inverse²) │                 │
│ │ Atmosphere  │ Yes         │ ρ₀=1.225   │                 │
│ │ Scale H     │ 8.5 km      │ Exp model  │                 │
│ │ Wind        │ Dryden      │ turbulence │                 │
│ │ Surface μ   │ 0.7         │ σ=300 kPa  │                 │
│ │ Max slope   │ 5°          │            │                 │
│ └─────────────┴─────────────┴─────────────┘                 │
│                                                            │
│ Current Conditions:                                        │
│ ┌─────────────┬─────────────┐                             │
│ │ Altitude    │ 1,234.5 m   │                             │
│ │ Density     │ 1.12 kg/m³  │                             │
│ │ Wind (body) │ (+0.3, -1.2)│ m/s                         │
│ │ Dyn. Press. │ 2.34 kPa    │                             │
│ └─────────────┴─────────────┘                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 7. Data Refresh & Performance

| Component | Update Rate | Method |
|-----------|-------------|--------|
| Simulation frame | 60 Hz | Background thread → `st.session_state.frame` |
| Telemetry grid | 60 Hz | Same thread, dict update |
| Progress bars | 60 Hz | CSS animation (client-side) |
| Outcome banner | On termination | Event-driven |
| Env params panel | On config change | Reactive |

---

## 8. Accessibility

| Requirement | Implementation |
|-------------|----------------|
| Color blindness | Never color-only; always label + icon + bar |
| Screen readers | `st.metric` has implicit labels; add `help` tooltips |
| Keyboard nav | All buttons focusable; tab order logical |
| Reduced motion | `prefers-reduced-motion` disables bar animations |
| High contrast | Streamlit theme respects system preference |

---

## 9. Component API (Future Implementation)

```python
# src/aeropilot/dashboard/components/telemetry.py

def render_telemetry_grid(telemetry: dict, vehicle_config: VehicleConfig) -> None:
    """Render 4×3 telemetry grid with color-coded cards."""

def render_landing_gear(telemetry: dict, vehicle_config: VehicleConfig) -> None:
    """Render dual leg status with progress bars and contact state."""

def render_outcome_banner(outcome: str, info: dict, episode_reward: float) -> None:
    """Render color-coded outcome banner with key final state."""

def render_env_params_panel(planet: PlanetProfile, telemetry: dict) -> None:
    """Render collapsible sidebar panel with static + dynamic env params."""
```

---

*This specification maps to FR-UI-03, FR-UI-09, and the 21D observation space (§4.2). Implementation will live in `src/aeropilot/dashboard/components/telemetry.py` and be composed in `app.py`.*