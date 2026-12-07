# Simulation View Design

**Phase 4: UI/UX Design**  
**Based on:** FR-UI-02 (simulation view, 60 FPS), FR-UI-04 (episode state), Physics §4.1.3  
**Maps to:** `src/aeropilot/dashboard/components/simulation_view.py` (future)  
**Current Implementation:** `src/aeropilot/env/rendering.py` (matplotlib)

---

## 1. Visual Specification

### 1.1 Canvas Specification

| Property | Value |
|----------|-------|
| Resolution | 800 × 600 px (4:3 aspect) |
| Target FPS | 60 Hz |
| Coordinate mapping | 1 m = 8 px (configurable zoom) |
| Viewport | Follows lander (X-centered, Z-range adaptive) |
| Background | Light gray ground, white sky |

### 1.2 World-to-Screen Transform

```python
def world_to_screen(x_m: float, z_m: float, viewport_center_x: float, zoom: float = 8.0) -> tuple[int, int]:
    """
    Convert world coordinates (meters) to screen pixels.
    
    Args:
        x_m: World X position (m), +right from pad center
        z_m: World Z position (m), +up from surface
        viewport_center_x: Camera center X (m), follows lander
        zoom: Pixels per meter (default 8.0)
    
    Returns:
        (screen_x, screen_y) in pixels, origin top-left
    """
    screen_x = int(400 + (x_m - viewport_center_x) * zoom)  # 400 = canvas_width/2
    screen_y = int(600 - z_m * zoom)  # 600 = canvas_height, flip Y
    return screen_x, screen_y
```

### 1.3 Viewport Behavior

| Mode | Behavior |
|------|----------|
| **Follow (default)** | Camera X = lander X; Z-range = [0, max(200, lander_Z + 50)] |
| **Fixed** | Camera fixed at pad center; full trajectory visible |
| **Zoom levels** | 4× (overview), 8× (default), 16× (close), 32× (touchdown) |

---

## 2. Visual Elements

### 2.1 Ground & Landing Pad

```
Ground (z=0):
────────────────────────────────────────────────────────────
████████████████████████████████████████████████████████████
      ▲                    ▲                    ▲
   -50m                0m (pad)                +50m

Landing Pad (green, centered at x=0):
    │  landing_zone_radius  │
    ├────────────┬──────────┤
    │            │          │  ← 2m radius default (configurable)
    └────────────┴──────────┘
```

**Visual properties:**
- Ground: `#CCCCCC` fill, `#999999` line, 3px thick
- Pad: `#2E7D32` fill (50% alpha), `#1B5E20` border 2px
- Pad markers: Tick marks at ±1m, ±2m intervals

### 2.2 Lander Body

```
Body Frame (rotated by pitch angle θ):

    Local coordinates (body frame, meters):
    
        CG (0, 0)
          │
    ┌─────┴─────┐
    │           │  ← body_width/2 = 1.0m
    │  ████████ │  ← body_height/2 = 3.0m
    │           │
    │           │
    └─────┬─────┘
          │
        Engines
    
    Screen coordinates (rotated by θ, translated to world pos):
    
    corners = rotate(body_corners, θ) + (pos_x, pos_z)
```

**Dimensions (rocket_vtv):**
- Width: 2.0m | Height: 6.0m
- CG at 48% from bottom (2.8m from bottom)

**Dimensions (lander):**
- Width: 2.0m | Height: 4.0m
- CG at 30% from bottom (1.2m from bottom)

**Visual properties:**
- Body: White fill `#FFFFFF`, black border `#000000` 2px
- CG marker: Red crosshair `+` at CG position
- Engine nozzle: Dark gray rectangle at bottom center

### 2.3 Landing Gear

```
Leg Configuration (4 legs, symmetric):

        Left Legs (x < 0)          Right Legs (x > 0)
              │                          │
         ┌────┴────┐              ┌────┴────┐
         │         │              │         │
         │  Body   │              │  Body   │
         │         │              │         │
         └────┬────┘              └────┬────┘
              │                        │
       Leg 0  │                        │  Leg 1
      (rear)  │                        │ (rear)
              │                        │
              ▼                        ▼
        Footpad 0                Footpad 1
       (radius 0.3m)           (radius 0.3m)

Front legs (Leg 2, 3) at same X positions, Y offset in 3D (not visible in 2D)
```

**Leg Visual States:**

| State | Visual |
|-------|--------|
| Retracted | Single line from body to footpad position |
| Extended | Two segments: body→knee, knee→footpad |
| Compressed | Shorter lower segment, spring coil graphic |
| Contact | Green circle at footpad |
| >80% stroke | Red footpad warning |

**Leg Geometry:**
```python
# Body attach points (body frame, meters)
leg_attach = [
    (-2.0, 0.0),   # Left rear
    (2.0, 0.0),    # Right rear
    (-2.0, 1.5),   # Left front (3D, same X in 2D)
    (2.0, 1.5),    # Right front
]

# Footpad positions (world frame)
footpad_x = body_x + cos(θ) * attach_x - sin(θ) * (leg_length - stroke)
footpad_z = body_z + sin(θ) * attach_x + cos(θ) * (leg_length - stroke)
```

### 2.4 Thrust Visualization

```
Main Engine Thrust:

    Thrust vector direction = body_angle + gimbal_angle
    Thrust length = throttle * max_visual_length (max 10m at 8× zoom)
    
    Visual:
    ███████████████████████████████  ← Gradient: orange → yellow → white
    ▲
    │
    Thrust vector from engine exit

RCS Thrusters (lander only):
    Small white puffs at RCS positions
    Duration: 2-3 frames per firing
```

**Color Gradient:**
```python
thrust_colors = [
    (1.0, 0.3, 0.0),   # Deep orange (core)
    (1.0, 0.6, 0.0),   # Orange
    (1.0, 0.9, 0.2),   # Yellow
    (1.0, 1.0, 0.6),   # Pale yellow
]
alpha = throttle * 0.8
```

### 2.5 Velocity Vector

```
Velocity Arrow:

    Origin: CG position
    Direction: velocity vector (vel_x, vel_z)
    Length: min(speed * scale, max_length)
    Scale: 2.0 m per m/s (capped at 20m visual)
    Color: Blue (#2196F3), 60% alpha
    Arrowhead: 15° angle, 0.5m size
```

### 2.6 Trajectory Trace

```
Flight Path (last 500 steps):

    Faded dots showing CG position history
    Color: Gray (#9E9E9E), 30% alpha
    Point size: 2px
    Fade: Older points more transparent
    
    Trail length: min(step_count, 500) points
    Update: Append new position each step, drop oldest
```

---

## 3. HUD Overlay

### 3.1 On-Canvas HUD (Top-Left)

```
┌─────────────────────────────────────────────────────────┐
│ AeroPilot  •  Earth / rocket_vtv  •  Step: 142         │
├─────────────────────────────────────────────────────────┤
│ Pos:    ( +12.3,  145.2 ) m                            │
│ Vel:    (  -0.4,  -2.1 ) m/s                           │
│ Angle:  +1.2°    Rate:  -0.8°/s                        │
│ Fuel:   67%      Throttle: 78%  Gimbal: -3.2°          │
│ Legs:   L✅ 0.82m  R✅ 0.79m   Phase: TERMINAL          │
└─────────────────────────────────────────────────────────┘
```

**Style:**
- Background: `rgba(255, 255, 255, 0.9)`
- Border: `1px solid #CCC`
- Font: Monospace, 11px
- Padding: 8px

### 3.2 Scale Bar (Bottom-Right)

```
    0m     10m     20m     30m     40m     50m
    │      │       │       │       │       │
    ├──────┼───────┼───────┼───────┼───────┤
    50m visual scale at current zoom
```

### 3.3 Compass / Orientation (Top-Right)

```
       N (Z+)
       ▲
       │
 W ◄───┼───► E (X+)
       │
       ▼
       S (Z-)

Small indicator showing lander heading (pitch angle)
```

---

## 4. Zoom & Camera Controls

### 4.1 Zoom Levels

| Level | Zoom (px/m) | Use Case |
|-------|-------------|----------|
| 1 | 2.0 | Full trajectory overview |
| 2 | 4.0 | Approach phase |
| 3 | 8.0 | **Default** (terminal descent) |
| 4 | 16.0 | Hover / final approach |
| 5 | 32.0 | Touchdown detail |

### 4.2 Camera Modes

| Mode | Behavior | Key |
|------|----------|-----|
| Follow | Center X on lander; Z auto-range | `F` |
| Fixed | Pad center; full altitude range | `G` |
| Free | Mouse drag to pan; scroll zoom | `H` |

---

## 5. Phase-Based Visual Changes

| Phase | Altitude | Visual Changes |
|-------|----------|----------------|
| **DESCENT** | > 50m | Full trajectory visible, wide zoom |
| **TERMINAL** | 10-50m | Zoom in, pad markers visible |
| **HOVER** | 2-10m | Close zoom, leg stroke bars visible |
| **LANDING** | 0-2m | Max zoom, contact indicators |
| **LANDED** | 0m | Outcome banner, final state freeze |

---

## 6. Rendering Pipeline (Streamlit)

### 6.1 Current Implementation (matplotlib)

```python
def render_frame(env, mode="rgb_array"):
    """Render to RGB array using matplotlib."""
    fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
    # ... drawing code ...
    buf = io.BytesIO()
    plt.savefig(buf, format="rgba", dpi=100)
    plt.close(fig)
    return img_array  # (600, 800, 3) uint8
```

### 6.2 Performance Optimization Targets

| Operation | Current | Target |
|-----------|---------|--------|
| Figure creation | ~8ms | < 5ms |
| Drawing | ~5ms | < 3ms |
| Save to buffer | ~3ms | < 2ms |
| **Total/frame** | **~16ms** | **< 10ms** (60 FPS headroom) |

### 6.3 Future: Pygame Backend (Optional)

```python
# For true 60 FPS human mode
import pygame
pygame.init()
screen = pygame.display.set_mode((800, 600))
# Draw primitives directly: pygame.draw.polygon, line, circle
# 60 FPS easily achievable
```

---

## 7. Accessibility

| Element | Requirement |
|---------|-------------|
| Lander | Shape + outline (not color-only) |
| Thrust | Gradient + length + direction |
| Velocity | Arrow + label "VEL" |
| Trajectory | Dots + "PATH" label |
| Scale bar | Always visible with numbers |
| Text labels | High contrast, 12px minimum |

---

## 8. Responsive Behavior

| Container Width | Simulation View | HUD |
|-----------------|-----------------|-----|
| > 1000px | 800×600 fixed | Top-left overlay |
| 768-1000px | Scaled to fit | Top-left, smaller font |
| < 768px | Full width, scaled | Collapsed (expand on tap) |

---

## 9. Testing Visual Regression

```python
# tests/test_rendering.py
def test_render_frame_shape():
    env = AeroPilotEnv(render_mode="rgb_array")
    env.reset()
    frame = env.render()
    assert frame.shape == (600, 800, 3)
    assert frame.dtype == np.uint8

def test_render_deterministic():
    env1 = AeroPilotEnv(render_mode="rgb_array")
    env2 = AeroPilotEnv(render_mode="rgb_array")
    env1.reset(seed=42)
    env2.reset(seed=42)
    env1.step(action)
    env2.step(action)
    f1 = env1.render()
    f2 = env2.render()
    np.testing.assert_array_equal(f1, f2)
```

---

*This specification maps to FR-UI-02, FR-UI-04, and the rendering module in `src/aeropilot/env/rendering.py`. Phase 5 implementation will extract components into `src/aeropilot/dashboard/components/simulation_view.py` with optional pygame backend for 60 FPS human mode.*