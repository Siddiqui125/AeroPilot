# Dashboard Wireframes

**Phase 4: UI/UX Design**  
**Based on:** FR-UI-01 through FR-UI-11 (Requirements §4.7)  
**Implementation:** `src/aeropilot/dashboard/app.py` (Streamlit)

---

## 1. Information Architecture

```
Dashboard (Single-Page Streamlit App)
├── Sidebar (Configuration Panel)
│   ├── Planet Selector (Earth/Moon/Mars)
│   ├── Vehicle Selector (rocket_vtv/lander)
│   ├── Model Selector (trained checkpoints)
│   ├── Seed Input
│   └── [Run] / [Stop] Buttons
├── Main Content (Tabbed)
│   ├── 🎮 Simulation Tab (Active during run)
│   │   ├── Simulation View (60 FPS, 800×600)
│   │   ├── Live Telemetry Grid (4×2 metrics)
│   │   ├── Landing Gear Status (visual)
│   │   └── Episode Outcome Banner
│   ├── 📊 Evaluation Tab
│   │   ├── Experiment Selector
│   │   ├── Summary Cards (success rate, mean reward, etc.)
│   │   ├── Outcome Breakdown (horizontal bar chart)
│   │   └── Final State Statistics (table)
│   └── ℹ️ Info Tab
│       ├── System Specs (planets, vehicles, configs)
│       ├── Version Info
│       └── Command Reference
```

---

## 2. Sidebar — Configuration Panel (320px width)

```
┌─────────────────────────────────────┐
│ 🚀 AeroPilot Controls               │
├─────────────────────────────────────┤
│ Configuration                    ▼  │
│ ┌─────────────────────────────────┐ │
│ │ Planet        [Earth      ▼]    │ │
│ │ Vehicle       [rocket_vtv ▼]    │ │
│ │ Model         [model.zip   ▼]   │ │
│ │ Seed                  [42    ]  │ │
│ └─────────────────────────────────┘ │
│                                     │
│ Environment Parameters          ▼  │
│ Gravity: 9.81 m/s²                 │
│ Atmosphere: Yes (ρ=1.225)          │
│ Wind: Dryden spectrum              │
│                                     │
│ Vehicle Parameters             ▼  │
│ Mass: 22,000 kg                    │
│ Thrust: 400 kN (10% min)           │
│ ISP: 350 s                         │
│ Legs: 4 × 1.5m stroke              │
│                                     │
│ ┌─────────────────────────────────┐ │
│ │ [▶️ Run]          [⏹️ Stop]     │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

**Interactions:**
- Planet/Vehicle/Model: `st.selectbox` with cached loading
- Seed: `st.number_input` (int, min=0)
- Run/Stop: `st.button` with `disabled` state management
- Expanders (`st.expander`) for Environment/Vehicle params (collapsed by default)

---

## 3. Simulation Tab — Live View

```
┌────────────────────────────────────────────────────────────┐
│ 🎮 Simulation                                    [▶️][⏹️]   │
├────────────────────────────────────────────────────────────┤
│ ┌──────────────────────────────┐ ┌──────────────────────┐  │
│ │        SIMULATION VIEW       │ │    LIVE TELEMETRY    │  │
│ │        (800×600, 60 FPS)     │ │ ┌─────┬─────┬─────┐  │  │
│ │                              │ │ │ ALT │ VVEL│ POS │  │  │
│ │   ████  ← Lander             │ │ │124.3│ -2.1│ 0.5 │  │  │
│ │   ████     ↑                  │ │ ├─────┼─────┼─────┤  │  │
│ │  ────────  Ground             │ │ │HVEL │ANGL │ FUEL│  │  │
│ │   ▲▲  ▼▼   Pad                │ │ │ 0.1 │ 1.2°│ 67% │  │  │
│ │                              │ │ ├─────┼─────┼─────┤  │  │
│ │   ← 50m →                     │ │ │STEP │  T  │ VZ  │  │  │
│ │                              │ │ │ 142 │ 2.3s│ -1.8│  │  │
│ └──────────────────────────────┘ └──────────────────────┘  │
│                                                            │
│ ┌────────────────────────────────────────────────────────┐ │
│ │ LANDING GEAR                                            │ │
│ │ Left Leg  ████████░░ 0.82m  ✅ Contact                  │ │
│ │ Right Leg ████████░░ 0.79m  ✅ Contact                  │ │
│ └────────────────────────────────────────────────────────┘ │
│                                                            │
│ ⚠️ OUTCOME: HARD_LANDING  (Reward: +200)                  │
└────────────────────────────────────────────────────────────┘
```

**Layout:**
- **Left (70%)**: Simulation view via `st.image(frame, use_container_width=True)`
- **Right (30%)**: Telemetry grid (4 rows × 2 cols) + Landing Gear status
- **Bottom**: Outcome banner (`st.success`/`st.warning`/`st.error`)

---

## 4. Evaluation Tab — Results Browser

```
┌────────────────────────────────────────────────────────────┐
│ 📊 Evaluation Results                                       │
├────────────────────────────────────────────────────────────┤
│ Experiment: [20260115_143022_abc123 ▼]  [Refresh]          │
├────────────────────────────────────────────────────────────┤
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌────────┐ │
│ │ SUCCESS RATE│ │ MEAN REWARD │ │  CRASH RATE │ │ EPISODES│ │
│ │   73.0%     │ │   +145.2    │ │   12.0%     │ │  100    │ │
│ │ CI: 63-81%  │ │ CI: 120-170 │ │             │ │         │ │
│ └─────────────┘ └─────────────┘ └─────────────┘ └────────┘ │
│                                                            │
│ ┌────────────────────────────────────────────────────────┐ │
│ │ OUTCOME BREAKDOWN                                       │ │
│ │ ████████████████████████████████████  73.0% SUCCESS    │ │
│ │ ████████████  12.0% HARD_LANDING                       │ │
│ │ ██████  6.0% CRASH                                     │ │
│ │ ███  3.0% TIP_OVER                                     │ │
│ │ ██  2.0% ABORT_FUEL                                    │ │
│ │ █  1.0% TIMEOUT                                        │ │
│ └────────────────────────────────────────────────────────┘ │
│                                                            │
│ ┌────────────────────────────────────────────────────────┐ │
│ │ FINAL STATE (SUCCESSFUL LANDINGS ONLY)                 │ │
│ │ ┌──────────┬──────────┬──────────┬──────────┐          │ │
│ │ │ METRIC   │ MEAN     │ STD      │ UNIT     │          │ │
│ │ ├──────────┼──────────┼──────────┼──────────┤          │ │
│ │ │ Vel Z    │ -1.23    │ 0.34     │ m/s      │          │ │
│ │ │ Vel X    │ 0.12     │ 0.08     │ m/s      │          │ │
│ │ │ Angle    │ 0.8°     │ 0.4°     │ deg      │          │ │
│ │ │ Fuel     │ 0.34     │ 0.05     │ frac     │          │ │
│ │ │ Leg Str  │ 0.45     │ 0.12     │ frac     │          │ │
│ │ └──────────┴──────────┴──────────┴──────────┘          │ │
│ └────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────┘
```

---

## 5. Info Tab — System Reference

```
┌────────────────────────────────────────────────────────────┐
│ ℹ️ System Information                                       │
├────────────────────────────────────────────────────────────┤
│ ┌────────────────────────────────────────────────────────┐ │
│ │ AVAILABLE PLANETS                                       │ │
│ │ ┌────────┬────────┬──────────┬─────────┬────────────┐  │ │
│ │ │ Name   │ Gravity │ Atmos    │ ρ₀      │ Wind       │  │ │
│ │ ├────────┼─────────┼──────────┼─────────┼────────────┤  │ │
│ │ │ Earth  │ 9.81    │ Yes      │ 1.225   │ Dryden     │  │ │
│ │ │ Moon   │ 1.62    │ No       │ 0       │ None       │  │ │
│ │ │ Mars   │ 3.71    │ Yes      │ 0.020   │ Dryden     │  │ │
│ │ └────────┴─────────┴──────────┴─────────┴────────────┘  │ │
│ └────────────────────────────────────────────────────────┘ │
│                                                            │
│ ┌────────────────────────────────────────────────────────┐ │
│ │ AVAILABLE VEHICLES                                      │ │
│ │ ┌───────────┬────────┬────────┬────────┬────────────┐  │ │
│ │ │ Name      │ Type    │ Mass   │ Thrust │ Legs       │  │ │
│ │ ├───────────┼─────────┼────────┼────────┼────────────┤  │ │
│ │ │ rocket_vtv│ VTV     │ 22,000 │ 400 kN │ 4 × 1.5m   │  │ │
│ │ │ lander    │ Lander  │ 4,500  │ 45 kN  │ 4 × 0.9m   │  │ │
│ │ └───────────┴─────────┴────────┴────────┴────────────┘  │ │
│ └────────────────────────────────────────────────────────┘ │
│                                                            │
│ ┌────────────────────────────────────────────────────────┐ │
│ │ COMMANDS                                                │ │
│ │ aeropilot train --config configs/train_ppo.yaml        │ │
│ │ aeropilot eval --model experiments/.../model.zip       │ │
│ │ aeropilot dashboard                                     │ │
│ │ aeropilot info --planet earth --vehicle rocket_vtv     │ │
│ └────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────┘
```

---

## 6. Responsive Behavior

| Viewport | Sidebar | Simulation View | Telemetry |
|----------|---------|-----------------|-----------|
| > 1200px | 320px fixed | 70% width | 30% width |
| 768-1200px | Collapsible drawer | 100% width | Below sim (stacked) |
| < 768px | Drawer | 100% width | Accordion sections |

**Streamlit notes:**
- Use `st.columns([7, 3])` for desktop layout
- Use `st.expander` for collapsible sections on mobile
- `st.image` with `use_container_width=True` for responsive sim view

---

## 7. State Management

```python
# Session state keys (st.session_state)
sim_running: bool          # True during active simulation
sim_thread: Thread         # Background simulation thread
env: AeroPilotEnv          # Active environment instance
model: PPO                 # Loaded PPO model
frame: np.ndarray          # Latest RGB frame (600×800×3)
telemetry: dict            # Latest telemetry dict
outcome: str               # Episode outcome string
episode_reward: float      # Cumulative episode reward
deterministic: bool        # Policy determinism
max_steps: int             # Episode step limit
```

---

## 8. Accessibility

| Element | Requirement |
|---------|-------------|
| Color coding | Never sole indicator; always with text/icon |
| Outcome banner | Text + icon + color (WCAG AA) |
| Metrics | High contrast (4.5:1 minimum) |
| Buttons | Focus visible, keyboard navigable |
| Charts | Text labels + patterns, not color-only |

---

## 9. Performance Targets

| Metric | Target |
|--------|--------|
| Frame render | < 16ms (60 FPS) |
| Telemetry update | < 5ms |
| Page load (initial) | < 2s |
| Model load | < 5s (cached) |
| Experiment list | < 500ms |

---

*These wireframes map directly to FR-UI-01 through FR-UI-11 and the current `src/aeropilot/dashboard/app.py` implementation. Phase 5 implementation will refine components into reusable modules under `src/aeropilot/dashboard/components/`.*