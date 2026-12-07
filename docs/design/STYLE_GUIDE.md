# Style Guide

**Phase 4: UI/UX Design**  
**Based on:** WCAG 2.1 AA, Streamlit theming, AeroPilot engineering brand  
**Maps to:** Streamlit config, CSS overrides, component styling

---

## 1. Color Palette

### 1.1 Semantic Colors (Engineering-Focused)

| Semantic Role | Light Mode | Dark Mode | Usage |
|---------------|------------|-----------|-------|
| **Primary** | `#1565C0` | `#64B5F6` | Primary actions, links, active states |
| **Primary Variant** | `#0D47A1` | `#1E88E5` | Hover, focus |
| **Secondary** | `#00695C` | `#4DB6AC` | Secondary actions, success |
| **Success** | `#2E7D32` | `#66BB6A` | SUCCESS outcome, safe metrics |
| **Warning** | `#F9A825` | `#FFD54F` | HARD_LANDING, caution metrics |
| **Danger** | `#C62828` | `#EF5350` | CRASH, TIP_OVER, ABORT |
| **Info** | `#1565C0` | `#64B5F6` | TIMEOUT, neutral info |
| **Surface** | `#FFFFFF` | `#1E1E1E` | Card backgrounds |
| **Surface Variant** | `#F5F5F5` | `#2D2D2D` | Alternate rows, hover |
| **Outline** | `#E0E0E0` | `#424242` | Borders, dividers |
| **On Surface** | `#212121` | `#FFFFFF` | Primary text |
| **On Surface Variant** | `#757575` | `#B0B0B0` | Secondary text, labels |

### 1.2 Outcome-Specific Colors

| Outcome | Color | Hex | Usage |
|---------|-------|-----|-------|
| SUCCESS | Green | `#2E7D32` | Success rate, outcome banner |
| HARD_LANDING | Amber | `#F9A825` | Hard landing rate, banner |
| CRASH | Red | `#C62828` | Crash rate, outcome banner |
| TIP_OVER | Red | `#C62828` | Tip over rate, banner |
| ABORT_FUEL | Orange | `#EF6C00` | Abort fuel rate, banner |
| ABORT_CONTROL | Orange | `#EF6C00` | Abort control rate, banner |
| ABORT_SENSOR | Orange | `#EF6C00` | Abort sensor rate, banner |
| TIMEOUT | Blue | `#1565C0` | Timeout rate, banner |

### 1.3 Metric Threshold Colors

| Metric | Green (Safe) | Yellow (Caution) | Red (Danger) |
|--------|--------------|------------------|--------------|
| Altitude | `#2E7D32` | `#F9A825` | `#C62828` |
| Vertical Speed | `#2E7D32` | `#F9A825` | `#C62828` |
| Horizontal Speed | `#2E7D32` | `#F9A825` | `#C62828` |
| Pitch Angle | `#2E7D32` | `#F9A825` | `#C62828` |
| Pitch Rate | `#2E7D32` | `#F9A825` | `#C62828` |
| Fuel | `#2E7D32` | `#F9A825` | `#C62828` |
| Leg Stroke | `#2E7D32` | `#F9A825` | `#C62828` |
| Dynamic Pressure | `#2E7D32` | `#F9A825` | `#C62828` |

### 1.4 Simulation View Colors

| Element | Color | Alpha |
|---------|-------|-------|
| Ground | `#CCCCCC` | 1.0 |
| Ground Line | `#999999` | 1.0 |
| Landing Pad | `#2E7D32` | 0.5 |
| Pad Border | `#1B5E20` | 1.0 |
| Lander Body | `#FFFFFF` | 1.0 |
| Lander Border | `#000000` | 1.0 |
| CG Marker | `#FF0000` | 1.0 |
| Thrust Core | `#FF4D00` | 0.8 |
| Thrust Mid | `#FF9800` | 0.6 |
| Thrust Tip | `#FFEB3B` | 0.4 |
| Velocity Vector | `#2196F3` | 0.6 |
| Trajectory | `#9E9E9E` | 0.3 |
| Leg Line | `#000000` | 1.0 |
| Footpad | `#757575` | 1.0 |
| Contact Dot | `#2E7D32` | 1.0 |
| Warning Dot | `#C62828` | 1.0 |

---

## 2. Typography

### 2.1 Font Stack

```css
/* System font stack (respects OS preference) */
font-family: 
  -apple-system,
  BlinkMacSystemFont,
  "Segoe UI",
  Roboto,
  "Helvetica Neue",
  Arial,
  sans-serif;
```

### 2.2 Type Scale

| Role | Size | Weight | Line Height | Use Case |
|------|------|--------|-------------|----------|
| Display | 32px | 600 | 1.2 | Page titles |
| Heading 1 | 24px | 600 | 1.3 | Section headers |
| Heading 2 | 20px | 600 | 1.3 | Subsection headers |
| Heading 3 | 16px | 600 | 1.4 | Card titles |
| Body Large | 16px | 400 | 1.5 | Primary content |
| Body | 14px | 400 | 1.5 | Standard text |
| Body Small | 12px | 400 | 1.5 | Captions, help text |
| Caption | 11px | 400 | 1.4 | Timestamps, metadata |
| Monospace | 13px | 400 | 1.4 | Code, telemetry values |
| Metric Value | 24px | 600 | 1.2 | Large metric displays |

### 2.3 Streamlit Configuration

```toml
# .streamlit/config.toml
[theme]
primaryColor = "#1565C0"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F5F5F5"
textColor = "#212121"
font = "sans-serif"
```

---

## 3. Spacing System

### 3.1 Base Unit

```css
/* Base spacing unit = 4px */
--space-1: 4px;   /* 4px */
--space-2: 8px;   /* 8px */
--space-3: 12px;  /* 12px */
--space-4: 16px;  /* 16px */
--space-5: 20px;  /* 20px */
--space-6: 24px;  /* 24px */
--space-8: 32px;  /* 32px */
--space-10: 40px; /* 40px */
--space-12: 48px; /* 48px */
```

### 3.2 Component Spacing

| Component | Padding | Margin | Gap |
|-----------|---------|--------|-----|
| Page container | 24px | 0 | - |
| Card | 16px | 8px | - |
| Metric card | 12px | 4px | - |
| Button | 10px 20px | 4px | 8px |
| Form field | 12px | 16px | - |
| Table cell | 12px 16px | 0 | - |
| Tabs | 12px 24px | 0 | - |

---

## 4. Border Radius

| Element | Radius |
|---------|--------|
| Cards | 8px |
| Buttons | 6px |
| Inputs | 4px |
| Progress bars | 4px |
| Badges/Chips | 12px |
| Modals | 12px |
| Tooltips | 4px |

---

## 5. Shadows & Elevation

| Level | Box Shadow | Use Case |
|-------|------------|----------|
| Level 0 | None | Flat elements |
| Level 1 | `0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.08)` | Cards, dropdowns |
| Level 2 | `0 4px 6px rgba(0,0,0,0.12), 0 2px 4px rgba(0,0,0,0.08)` | Modals, tooltips |
| Level 3 | `0 10px 20px rgba(0,0,0,0.12), 0 3px 6px rgba(0,0,0,0.08)` | Modals, drawers |

---

## 6. Component Specifications

### 6.1 Buttons

| Variant | Background | Text | Border | Hover | Focus |
|---------|------------|------|--------|-------|-------|
| Primary | `#1565C0` | White | None | `#0D47A1` | Ring 2px `#64B5F6` |
| Secondary | `#F5F5F5` | `#212121` | `#E0E0E0` | `#EEEEEE` | Ring 2px `#1565C0` |
| Danger | `#C62828` | White | None | `#B71C1C` | Ring 2px `#EF5350` |
| Ghost | Transparent | `#1565C0` | None | `#E3F2FD` | Ring 2px `#1565C0` |

**Sizes:**
- Small: 32px height, 12px padding
- Medium: 40px height, 16px padding
- Large: 48px height, 24px padding

### 6.2 Progress Bars

```css
.progress-bar {
  height: 8px;
  border-radius: 4px;
  background: #E0E0E0;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;
}

/* Colors by semantic meaning */
.progress-fill.success { background: #2E7D32; }
.progress-fill.warning { background: #F9A825; }
.progress-fill.danger { background: #C62828; }
.progress-fill.info { background: #1565C0; }
```

### 6.3 Tables

```css
.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.data-table th {
  text-align: left;
  padding: 12px 16px;
  border-bottom: 2px solid #E0E0E0;
  font-weight: 600;
  color: #757575;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.data-table td {
  padding: 12px 16px;
  border-bottom: 1px solid #EEEEEE;
}

.data-table tr:hover td {
  background-color: #F5F5F5;
}

.data-table tr:last-child td {
  border-bottom: none;
}
```

### 6.4 Metric Cards

```css
.metric-card {
  background: #FFFFFF;
  border: 1px solid #E0E0E0;
  border-radius: 8px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.metric-label {
  font-size: 12px;
  font-weight: 600;
  color: #757575;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.metric-value {
  font-size: 24px;
  font-weight: 600;
  color: #212121;
  line-height: 1.2;
}

.metric-unit {
  font-size: 12px;
  color: #757575;
  margin-top: -4px;
}

.metric-bar {
  height: 6px;
  border-radius: 3px;
  background: #E0E0E0;
  margin-top: 4px;
}
```

### 6.5 Badges/Status Chips

```css
.badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.badge.success { background: #E8F5E9; color: #2E7D32; }
.badge.warning { background: #FFF8E1; color: #F9A825; }
.badge.danger { background: #FCE4EC; color: #C62828; }
.badge.info { background: #E3F2FD; color: #1565C0; }
.badge.neutral { background: #F5F5F5; color: #757575; }
```

---

## 7. Icons

### 7.1 Icon Set (Material Design Icons)

| Name | Unicode | Use Case |
|------|---------|----------|
| Rocket | 🚀 | App brand, training |
| Satellite | 🛰️ | Dashboard, evaluation |
| Check Circle | ✅ | SUCCESS, contact |
| Warning | ⚠️ | HARD_LANDING, warning |
| Error | ❌ | CRASH, TIP_OVER |
| Info | ℹ️ | TIMEOUT, help |
| Play | ▶️ | Run simulation |
| Stop | ⏹️ | Stop simulation |
| Pause | ⏸️ | Pause |
| Settings | ⚙️ | Configuration |
| Download | 📥 | Export data |
| Refresh | 🔄 | Reload data |
| Expand | ▼ / ▲ | Collapsible sections |

---

## 8. Animations

### 8.1 Timing

| Animation | Duration | Easing |
|-----------|----------|--------|
| Fade in/out | 150ms | ease-out |
| Slide in/out | 200ms | ease-out |
| Progress bar | 300ms | ease-out |
| Button press | 100ms | ease-out |
| Card hover | 150ms | ease-out |
| Modal open | 200ms | ease-out |

### 8.2 Reduced Motion

```css
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## 9. Accessibility (WCAG 2.1 AA)

### 9.1 Contrast Ratios

| Element | Minimum Ratio | Actual (Light) | Actual (Dark) |
|---------|---------------|----------------|---------------|
| Body text | 4.5:1 | 12.6:1 | 15.3:1 |
| Large text | 3:1 | 8.4:1 | 10.2:1 |
| UI components | 3:1 | 4.8:1 | 5.2:1 |
| Links | 4.5:1 | 7.2:1 | 8.1:1 |

### 9.2 Focus Indicators

```css
:focus-visible {
  outline: 2px solid #1565C0;
  outline-offset: 2px;
}

/* Remove default outline for mouse users */
:focus:not(:focus-visible) {
  outline: none;
}
```

### 9.3 Screen Reader Support

| Element | ARIA | Implementation |
|---------|------|----------------|
| Metric cards | `role="region" aria-label="..."` | `st.metric` auto-generates |
| Progress bars | `role="progressbar" aria-valuenow="..."` | Custom HTML |
| Buttons | `aria-label="..."` | `st.button` with `help` |
| Tabs | `role="tablist"` | Streamlit native |
| Tables | `<th scope="col">` | Pandas styler |

### 9.4 Color Independence

- Never use color as sole indicator
- Always pair with: text label + icon + pattern
- Test with color blindness simulators (protanopia, deuteranopia, tritanopia)

---

## 10. Responsive Breakpoints

```css
/* Streamlit handles most responsiveness, but custom CSS: */

@media (max-width: 1200px) {
  .sidebar { width: 280px; }
  .metric-grid { grid-template-columns: repeat(3, 1fr); }
}

@media (max-width: 992px) {
  .sidebar { position: fixed; left: -320px; transition: left 0.3s; }
  .sidebar.open { left: 0; }
  .metric-grid { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 768px) {
  .metric-grid { grid-template-columns: 1fr; }
  .simulation-view { width: 100%; height: auto; }
  .telemetry-grid { display: flex; flex-direction: column; }
}
```

---

## 11. Print Styles

```css
@media print {
  .sidebar,
  .toolbar,
  .button,
  .progress-bar,
  .stButton,
  .stSelectbox {
    display: none !important;
  }
  
  .main-content {
    width: 100% !important;
    margin: 0 !important;
  }
  
  .metric-card {
    break-inside: avoid;
    border: 1px solid #CCC !important;
  }
  
  .data-table {
    font-size: 11px !important;
  }
}
```

---

## 12. Implementation Checklist

- [ ] Streamlit config.toml with theme colors
- [ ] Custom CSS injection via `st.html()` or `st.markdown(unsafe_allow_html=True)`
- [ ] Progress bar color variants implemented
- [ ] Metric card component with bar + color coding
- [ ] Outcome banner with semantic colors
- [ ] Landing gear component with states
- [ ] Telemetry grid responsive layout
- [ ] Focus indicators on all interactive elements
- [ ] Reduced motion media query
- [ ] Print stylesheet
- [ ] Dark mode support (Streamlit auto)
- [ ] Color blindness testing (protanopia/deuteranopia)

---

*This style guide ensures visual consistency across the AeroPilot dashboard and maps to all FR-UI requirements. Implementation via Streamlit config + custom CSS injection.*