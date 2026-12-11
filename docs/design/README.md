# Phase 4: UI/UX Design Documentation

This directory contains all design specifications for the AeroPilot dashboard and user interface.

---

## Design Documents

| Document | Description | Maps To |
|----------|-------------|---------|
| [DASHBOARD_WIREFRAMES.md](DASHBOARD_WIREFRAMES.md) | Full-page wireframes for all tabs (Simulation, Evaluation, Info), sidebar, responsive behavior | FR-UI-01 through FR-UI-11 |
| [TELEMETRY_LAYOUT.md](TELEMETRY_LAYOUT.md) | Telemetry grid (4×3), landing gear component, outcome banner, color coding rules | FR-UI-03, FR-UI-09, §4.2 |
| [SIMULATION_VIEW.md](SIMULATION_VIEW.md) | 60 FPS rendering spec: canvas, lander, legs, thrust, velocity, trajectory, HUD, zoom | FR-UI-02, FR-UI-04 |
| [RESULTS_VIZ.md](RESULTS_VIZ.md) | Evaluation results: summary cards, outcome breakdown, final state tables, histograms, comparison | FR-UI-05, FR-EVAL-04, FR-EVAL-06 |
| [STYLE_GUIDE.md](STYLE_GUIDE.md) | Color palette, typography, spacing, components, accessibility (WCAG 2.1 AA) | All FR-UI |
| [COMPONENT_SPECS.md](COMPONENT_SPECS.md) | Component architecture, interfaces, data flow, testing specs for Phase 5 implementation | `src/aeropilot/dashboard/components/` |

---

## Requirements Traceability

| FR-UI Requirement | Covered By |
|-------------------|------------|
| FR-UI-01: Entry point to run simulation | Dashboard Wireframes (Sidebar → Run button) |
| FR-UI-02: Simulation view (60 FPS) | Simulation View (canvas, 60 FPS, rendering pipeline) |
| FR-UI-03: Live telemetry | Telemetry Layout (4×3 grid, color coding) |
| FR-UI-04: Episode state & outcome | Simulation View (HUD), Telemetry (Outcome banner) |
| FR-UI-05: Evaluation summaries | Results Viz (summary cards, breakdown, tables) |
| FR-UI-06: State communication | Simulation View (HUD), Telemetry (banner), Wireframes (states) |
| FR-UI-07: Model/config selection | Dashboard Wireframes (Sidebar selectors) |
| FR-UI-08: Planet/vehicle selection | Dashboard Wireframes (Sidebar) |
| FR-UI-09: Environmental parameters | Telemetry Layout (Env params panel), Wireframes (Sidebar) |
| FR-UI-10: Vehicle model selection | Dashboard Wireframes (Vehicle selector) |
| FR-UI-11: Batch evaluation | Results Viz (Evaluation tab, real-time progress) |

---

## Implementation Status (updated 2026-12-11)

| Component | Status | Location |
|-----------|--------|----------|
| `simulation_view.py` | ✅ Phase 5 | `src/aeropilot/dashboard/components/` |
| `telemetry.py` | ✅ Phase 5 | `src/aeropilot/dashboard/components/` |
| `results.py` | ✅ Phase 5 | `src/aeropilot/dashboard/components/` |
| `controls.py` | ✅ In `app.py` | `src/aeropilot/dashboard/app.py` |
| `env_params.py` | ✅ In `app.py` | `src/aeropilot/dashboard/app.py` |
| `results.py` | ✅ Phase 5 | `src/aeropilot/dashboard/components/` |
| `state.py` | ✅ In `app.py` | `src/aeropilot/dashboard/app.py` |
| `utils.py` | ✅ Phase 5 | `src/aeropilot/dashboard/components/` |
| CSS/Theme | ✅ Phase 5 | `.streamlit/config.toml` + custom CSS |

---

## Next Steps (Phase 6: Testing & Validation)

1. Add Streamlit AppTest coverage for the integrated dashboard entry point
2. Validate dashboard controls and simulation configuration for Earth, Moon, Mars and both vehicles
3. Validate telemetry values against environment state
4. Test evaluation result loading and JSON/CSV exports using saved experiment fixtures
5. Measure dashboard responsiveness and rendering performance
6. Record test outcomes and known limitations in docs/testing/
6. Add custom CSS injection for Style Guide compliance
7. Add pytest tests for components
8. Verify 60 FPS rendering performance

---

*All designs are derived from Phase 2 Requirements (FR-UI-01 through FR-UI-11) and Phase 3 Architecture.*