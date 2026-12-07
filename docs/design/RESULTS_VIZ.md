# Evaluation Results Visualization

**Phase 4: UI/UX Design**  
**Based on:** FR-UI-05 (evaluation summaries), FR-EVAL-04 (aggregate statistics), FR-EVAL-06 (inspect prior experiments)  
**Maps to:** `src/aeropilot/dashboard/components/results.py` (future)  
**Data Source:** `src/aeropilot/eval/runner.py` → `EvaluationResult`, `AggregateMetrics`

---

## 1. Data Model

### 1.1 AggregateMetrics (from `eval/runner.py`)

```python
@dataclass
class AggregateMetrics:
    n_episodes: int
    n_seeds: int
    
    # Outcome rates
    success_rate: float
    success_rate_ci_low: float
    success_rate_ci_high: float
    hard_landing_rate: float
    crash_rate: float
    tip_over_rate: float
    abort_fuel_rate: float
    abort_control_rate: float
    timeout_rate: float
    
    # Reward statistics
    mean_reward: float
    std_reward: float
    median_reward: float
    reward_ci_low: float
    reward_ci_high: float
    
    # Final state (successful episodes only)
    mean_final_vel_z: float
    std_final_vel_z: float
    mean_final_vel_x: float
    std_final_vel_x: float
    mean_final_angle_deg: float
    std_final_angle_deg: float
    
    # Fuel statistics
    mean_fuel_consumed_frac: float
    std_fuel_consumed_frac: float
    
    # Leg statistics
    mean_max_leg_stroke_frac: float
    std_max_leg_stroke_frac: float
```

### 1.2 Per-Episode Data

```python
@dataclass
class EpisodeMetrics:
    seed: int
    episode_reward: float
    episode_length: int
    outcome: str
    final_pos_x: float
    final_pos_z: float
    final_vel_x: float
    final_vel_z: float
    final_angle_deg: float
    fuel_consumed_frac: float
    max_leg_stroke_frac: float
    all_legs_contact: bool
```

---

## 2. Evaluation Summary Cards (Top Row)

```
┌──────────────────┬──────────────────┬──────────────────┬──────────────────┐
│   SUCCESS RATE   │   MEAN REWARD    │   CRASH RATE     │    EPISODES      │
│     73.0%        │    +145.2        │     12.0%        │      100         │
│ CI: [63.2, 81.4] │ CI: [120, 171]   │                  │                  │
└──────────────────┴──────────────────┴──────────────────┴──────────────────┘
```

**Card Specification:**
```python
@dataclass
class SummaryCard:
    label: str                    # "SUCCESS RATE"
    value: float                  # 0.73
    format: str                   # "{:.1%}" or "{:.1f}"
    ci_low: Optional[float]       # Lower CI bound
    ci_high: Optional[float]      # Upper CI bound
    color: str                    # "green" | "yellow" | "red" | "blue"
    help_text: str                # Tooltip explanation
```

**Color Rules:**
- Success Rate → Green
- Mean Reward → Blue
- Crash Rate → Red
- Episodes → Gray

---

## 3. Outcome Breakdown Visualization

### 3.1 Horizontal Stacked Bar

```
OUTCOME BREAKDOWN (100 episodes)
┌─────────────────────────────────────────────────────────────────────────────┐
│ ████████████████████████████████████████████████████  73.0%  SUCCESS       │
│ ██████████████  12.0%  HARD_LANDING                                          │
│ ████████████  12.0%  CRASH                                                   │
│ ██████  2.0%  TIP_OVER                                                      │
│ ██  1.0%  ABORT_FUEL                                                         │
│ █  0.0%  ABORT_CONTROL                                                       │
│ ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  0.0%  ABORT_SENSOR │
│ ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  0.0%  ABORT_CONTROL │
│ ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  0.0%  TIMEOUT     │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Implementation:**
```python
def render_outcome_breakdown(aggregates: AggregateMetrics):
    outcomes = [
        ("SUCCESS", aggregates.success_rate, "green"),
        ("HARD_LANDING", aggregates.hard_landing_rate, "yellow"),
        ("CRASH", aggregates.crash_rate, "red"),
        ("TIP_OVER", aggregates.tip_over_rate, "red"),
        ("ABORT_FUEL", aggregates.abort_fuel_rate, "orange"),
        ("ABORT_CONTROL", aggregates.abort_control_rate, "orange"),
        ("ABORT_SENSOR", 0, "orange"),  # Future
        ("TIMEOUT", aggregates.timeout_rate, "blue"),
    ]
    
    for name, rate, color in outcomes:
        if rate > 0:
            st.progress(rate, text=f"{name}: {rate:.1%}")
            # Or custom HTML/CSS for colored bars
```

### 3.2 Color Mapping

| Outcome | Color | Hex |
|---------|-------|-----|
| SUCCESS | Green | `#2E7D32` |
| HARD_LANDING | Yellow | `#F9A825` |
| CRASH | Red | `#C62828` |
| TIP_OVER | Red | `#C62828` |
| ABORT_FUEL | Orange | `#EF6C00` |
| ABORT_CONTROL | Orange | `#EF6C00` |
| ABORT_SENSOR | Orange | `#EF6C00` |
| TIMEOUT | Blue | `#1565C0` |

---

## 4. Final State Statistics (Success Only)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ FINAL STATE STATISTICS (SUCCESSFUL LANDINGS ONLY)                          │
├──────────────────┬──────────────┬──────────────┬──────────────┬────────────┤
│ METRIC           │ MEAN         │ STD          │ MEDIAN       │ UNIT       │
├──────────────────┼──────────────┼──────────────┼──────────────┼────────────┤
│ Final Vel Z      │ -1.23        │ 0.34         │ -1.18        │ m/s        │
│ Final Vel X      │ 0.12         │ 0.08         │ 0.10         │ m/s        │
│ Final Angle      │ 0.8°         │ 0.4°         │ 0.7°         │ deg        │
│ Fuel Consumed    │ 34.2%        │ 5.1%         │ 33.8%        │ %          │
│ Max Leg Stroke   │ 45.2%        │ 12.3%        │ 42.1%        │ %          │
└──────────────────┴──────────────┴──────────────┴──────────────┴────────────┘
```

**Implementation:**
```python
def render_final_state_table(aggregates: AggregateMetrics):
    if aggregates.success_rate == 0:
        st.info("No successful landings to analyze")
        return
    
    data = [
        ["Final Vel Z", aggregates.mean_final_vel_z, aggregates.std_final_vel_z, "m/s"],
        ["Final Vel X", aggregates.mean_final_vel_x, aggregates.std_final_vel_x, "m/s"],
        ["Final Angle", aggregates.mean_final_angle_deg, aggregates.std_final_angle_deg, "deg"],
        ["Fuel Consumed", aggregates.mean_fuel_consumed_frac * 100, aggregates.std_fuel_consumed_frac * 100, "%"],
        ["Max Leg Stroke", aggregates.mean_max_leg_stroke_frac * 100, aggregates.std_max_leg_stroke_frac * 100, "%"],
    ]
    
    df = pd.DataFrame(data, columns=["METRIC", "MEAN", "STD", "UNIT"])
    st.dataframe(df, use_container_width=True, hide_index=True)
```

---

## 5. Reward Distribution

### 5.1 Histogram with Statistics

```
REWARD DISTRIBUTION (100 episodes)
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│    █                                                                         │
│    █                    █                                                    │
│    █                    █          █                                        │
│    █                    █          █                                        │
│    █                    █          █                                        │
│    █                    █          █          █                            │
│    █                    █          █          █                            │
│    █                    █          █          █                            │
│    █                    █          █          █          █                │
│    █                    █          █          █          █                │
│    █                    █          █          █          █                │
│    █                    █          █          █          █          █     │
│    █                    █          █          █          █          █     │
│    █                    █          █          █          █          █     │
│    █                    █          █          █          █          █     │
│    █                    █          █          █          █          █     │
│    █                    █          █          █          █          █     │
│    █                    █          █          █          █          █     │
│    █                    █          █          █          █          █     │
│ └────┴────┴────┴────┴────┴────┴────┴────┴────┴────┴────┴────┴────┴────┘ │
│  -1000  -800  -600  -400  -200    0   200   400   600   800  1000          │
│                                                                             │
│ Mean: +145.2  |  Median: +85.0  |  Std: 387.4  |  95% CI: [+110, +180]   │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Implementation:**
```python
import plotly.graph_objects as go

def render_reward_histogram(per_episode: List[EpisodeMetrics]):
    rewards = [e.episode_reward for e in per_episode]
    
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=rewards,
        nbinsx=30,
        marker_color='#2196F3',
        opacity=0.7,
        name='Episode Reward'
    ))
    
    # Add vertical lines for mean, median, CI
    mean_r = np.mean(rewards)
    median_r = np.median(rewards)
    ci_low, ci_high = bootstrap_ci(rewards, np.mean)
    
    for x, label, color in [
        (mean_r, f"Mean: {mean_r:.1f}", '#2196F3'),
        (median_r, f"Median: {median_r:.1f}", '#4CAF50'),
        (ci_low, "95% CI", '#FF9800'),
        (ci_high, "", '#FF9800'),
    ]:
        fig.add_vline(x=x, line_dash="dash", line_color=color, 
                      annotation_text=label, annotation_position="top")
    
    fig.update_layout(
        title="Episode Reward Distribution",
        xaxis_title="Reward",
        yaxis_title="Count",
        showlegend=False,
        height=300,
    )
    
    st.plotly_chart(fig, use_container_width=True)
```

---

## 6. Experiment Comparison (Multi-Run)

### 6.1 Comparison Table

```
┌──────────────────┬────────────┬────────────┬────────────┬────────────┐
│ EXPERIMENT       │ SUCCESS %  │ MEAN REW   │ CRASH %    │ TIMESTAMP  │
├──────────────────┼────────────┼────────────┼────────────┼────────────┤
│ 20260115_abc123  │ 73.0%      │ +145.2     │ 12.0%      │ 01/15 14:30│
│ 20260114_xyz789  │ 68.0%      │ +98.4      │ 15.0%      │ 01/14 09:15│
│ 20260113_def456  │ 71.0%      │ +112.7     │ 14.0%      │ 01/13 16:42│
└──────────────────┴────────────┴────────────┴────────────┴────────────┘
```

### 6.2 Comparison Chart

```
SUCCESS RATE COMPARISON
┌─────────────────────────────────────────────────────────────────────────────┐
│ ████████████████████████████████████████████████████████ 73.0%  abc123    │
│ ██████████████████████████████████████████████████████████████ 71.0%  def456│
│ ████████████████████████████████████████████████████ 68.0%  xyz789      │
│                                                                             │
│  0%              20%             40%             60%             80%       │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 7. Per-Episode Detail View

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ EPISODE DETAIL: Seed 42                                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│ Outcome: SUCCESS          Reward: +1,000     Length: 312 steps             │
├─────────────────────────────────────────────────────────────────────────────┤
│ ┌─────────────┬───────────┬─────────────┬───────────┬───────────────────┐  │
│ │ Metric      │ Value     │ Safe Range  │ Status    │ Notes             │  │
│ ├─────────────┼───────────┼─────────────┼───────────┼───────────────────┤  │
│ │ Final Vel Z │ -0.8 m/s  │ < 2.0 m/s   │ ✅ PASS   │ Soft touchdown    │  │
│ │ Final Vel X │ 0.1 m/s   │ < 0.5 m/s   │ ✅ PASS   │ Centered          │  │
│ │ Final Angle │ 0.3°      │ < 2.0°      │ ✅ PASS   │ Upright           │  │
│ │ Position    │ 0.4 m     │ < 2.0 m     │ ✅ PASS   │ On pad center     │  │
│ │ Leg Stroke  │ 32%       │ < 80%       │ ✅ PASS   │ No bottoming      │  │
│ │ Fuel Used   │ 68%       │ > 2% margin │ ✅ PASS   │ 32% remaining     │  │
│ └─────────────┴───────────┴─────────────┴───────────┴───────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 8. Export & Sharing

| Format | Method | Use Case |
|--------|--------|----------|
| **JSON** | `st.download_button` | Programmatic analysis |
| **CSV** | `st.download_button` | Spreadsheet import |
| **PNG** | `st.pyplot` save | Reports, presentations |
| **HTML** | `st.write` + download | Interactive sharing |
| **Link** | `st.experimental_get_query_params` | Shareable URL with params |

```python
def render_export_options(result: EvaluationResult):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        json_str = json.dumps(asdict(result), indent=2, default=str)
        st.download_button(
            "📥 Download JSON",
            json_str,
            f"evaluation_{result.timestamp}.json",
            "application/json"
        )
    
    with col2:
        df = pd.DataFrame([asdict(e) for e in result.per_episode])
        csv = df.to_csv(index=False)
        st.download_button(
            "📥 Download CSV",
            csv,
            f"episodes_{result.timestamp}.csv",
            "text/csv"
        )
    
    with col3:
        # Generate shareable URL with experiment ID
        share_url = f"?exp={result.config_hash}"
        st.code(share_url)
```

---

## 9. Real-Time Evaluation Progress

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ EVALUATION IN PROGRESS...                                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│ Progress: ████████████████░░░░░░  67/100 episodes                         │
│ Elapsed: 2m 34s    ETA: 1m 18s    Rate: 0.43 eps/s                        │
├─────────────────────────────────────────────────────────────────────────────┤
│ Live Outcomes (so far):                                                     │
│ ███████████████████████████████████████████████████████████████████████████ 45% SUCCESS
│ ████████████  7%  HARD_LANDING                                             │
│ ██████████████  15%  CRASH                                                 │
│ █████  3%  TIP_OVER                                                        │
│ ██  1%  ABORT_FUEL                                                         │
│                                                                             │
│ Live Reward: Mean +132.4  |  CI: [+98, +167]                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 10. Accessibility

| Requirement | Implementation |
|-------------|----------------|
| Color blindness | Patterns + labels on bars; never color-only |
| Screen readers | Tables with headers; alt text for charts |
| Keyboard | All interactive elements focusable |
| Reduced motion | Disable bar animations via CSS media query |
| High contrast | Respects system preference |

---

*Maps to FR-UI-05, FR-EVAL-04, FR-EVAL-06. Implementation in `src/aeropilot/dashboard/components/results.py`.*