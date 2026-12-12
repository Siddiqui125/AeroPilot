# Physics Assumptions and Limitations

**Project:** AeroPilot — Autonomous Rocket Landing Simulator  
**Version:** 0.1.0  
**Documentation for:** Phase 7 — Documentation & Release

---

## 1. Coordinate Frame

| Convention | Specification |
|------------|---------------|
| Frame | 2D planar (x-z plane) |
| x-axis | Horizontal, positive to the right |
| z-axis | Vertical, positive upward |
| Origin | Pad center at surface level (z=0) |
| Angle | Pitch from vertical: 0 = upright, + = pitched right |
| Units | SI throughout (m, kg, s, N, rad, kg·m²) |

---

## 2. Time and Integration

| Parameter | Value | Notes |
|-----------|-------|-------|
| Timestep (dt) | 1/60 s | Fixed, per requirements FR-ENV-03 |
| Integrator | RK4 | Fixed-step, deterministic with seed |
| Episode step | 1 physics step | No sub-stepping in v1 |
| Max episode steps | 1000 | ~16.7 seconds simulated time |

---

## 3. Gravity Model

| Model | Specification |
|-------|---------------|
| Type | Inverse-square (Newtonian) |
| Formula | g(h) = g₀ × (R / (R + h))² |
| Validity | All altitudes ≥ 0 |

| Planet | Gravity (m/s²) | Radius (m) | Atmosphere |
|--------|--------------|------------|-------------|
| Earth | 9.80665 | 6,371,000 | Yes |
| Moon | 1.62 | 1,737,000 | No |
| Mars | 3.71 | 3,390,000 | Yes |

---

## 4. Atmosphere Model

| Parameter | Earth | Mars | Moon |
|-----------|-------|------|------|
| Model | Exponential | Exponential | None |
| Sea-level density (kg/m³) | 1.225 | 0.020 | 0.0 |
| Scale height (m) | 8,500 | 11,100 | N/A |

**Formula:** ρ(h) = ρ₀ × e^(−h/H)

**Limitation:** Exponential atmosphere is a simplification. Real atmospheres have temperature gradients.

---

## 5. Aerodynamic Drag

| Parameter | Specification |
|-----------|---------------|
| Model | Quadratic: F_d = ½ × ρ × C_d × A × v² |
| Direction | Opposite to velocity vector |
| C_d | Configurable per vehicle (0.5 rocket, 1.2 lander) |
| Limitation | Constant C_d; no angle-of-attack dependency |

---

## 6. Thrust and TVC

| Parameter | Rocket VTV | Lander |
|-----------|------------|--------|
| Engines | 1 | 1 |
| Control | Throttle + gimbal | Main throttle + RCS pitch/yaw |
| Gimbal limit | ±12° | N/A |
| Max thrust | 400,000 N | 45,000 N |
| Isp | 350 s | 311 s |

**Fuel:** ṁ = F / (Isp × g₀), g₀ = 9.80665 m/s²  
**Limitation:** Instant thrust response; no engine spool-up dynamics.

---

## 7. Landing Legs

| Parameter | Rocket VTV | Lander |
|-----------|------------|--------|
| Count | 4 | 4 |
| Stroke | 1.5 m | 0.9 m |
| Spring k | 500,000 N/m | 200,000 N/m |
| Damper c | 50,000 N·s/m | 20,000 N·s/m |

**Limitation:** Aggregate spring-damper model; no individual leg forces or asymmetric loading.

---

## 8. Plume-Surface Interaction

| Parameter | Specification |
|-----------|---------------|
| Model | Radial pressure: p(r) ∝ 1/r² under engine |
| Scaling | Proportional to throttle |

**Limitation:** Simplified model; no regolith erosion or dust clouds.

---

## 9. Propellant Slosh

| Status | Deferred to post-v1 |
|--------|-------------------|
| Reason | Minor effect for short landing burns |

**Limitation:** Center of mass fixed at vehicle CG.

---

## 10. Wind Model

| Status | Placeholder in v1 |
|--------|-------------------|
| Planned | Dryden spectrum for Earth/Mars |

**Limitation:** No wind forces applied in v1.

---

## 11. Landing Criteria

| Criterion | Default Threshold |
|-----------|-------------------|
| Max vertical speed (success) | 2.0 m/s |
| Max horizontal speed (success) | 0.5 m/s |
| Max attitude (success) | 2.0° |
| Tip-over angle | 15.0° |
| Min fuel fraction | 0.02 |
| Max episode steps | 1000 |

**Outcomes:** SUCCESS, HARD_LANDING, CRASH, TIP_OVER, ABORT_FUEL, ABORT_CONTROL, TIMEOUT

---

## 12. Known Limitations (v0.1.0)

| # | Limitation | Impact |
|---|-----------|--------|
| 1 | 2D planar only | No roll/yaw coupling |
| 2 | No wind | Easier landing than real |
| 3 | No slosh | CG fixed; minor accuracy loss |
| 4 | Constant drag C_d | Slightly inaccurate aerodynamics |
| 5 | No engine dynamics | Instant thrust response |
| 6 | Aggregate leg model | No asymmetric loading |
| 7 | Simplified plume model | No regolith erosion |
| 8 | Not flight-certified | Engineering simulator only |

---

## 13. Determinism

| Element | Implementation |
|---------|---------------|
| Random seeds | `env.reset(seed=X)` → deterministic physics |
| Config hashing | SHA256 → 12-char experiment suffix |
| Physics integration | Fixed RK4 step; deterministic |

**Verified:** `env.reset(seed=42)` produces identical observations across runs.