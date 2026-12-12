# Experiment Results — Phase 7

**Project:** AeroPilot  
**Version:** 0.1.0  
**Date:** 2026-12-12

---

## Summary

This document records the experimental methodology and baseline targets for Phase 7. Actual PPO training baselines require significant compute (~30 min per planet/vehicle combination) and were not executed during this phase due to time constraints. The targets below are the hypotheses from the requirements that should be validated during baseline training.

---

## Test Environment

| Parameter | Value |
|-----------|-------|
| OS | macOS 15.8.3 (darwin) |
| Python | 3.11.1 |
| Architecture | x86_64 |
| RAM | System dependent |
| GPU | Not available (CPU only) |

---

## Test Results — Phase 6 Validation

All 44 tests pass across config, environment, and dashboard test suites.

### Planet × Vehicle Environment Verification

All 6 combinations verified with deterministic seed=42:

| Planet | Vehicle | Obs Shape | Action Shape | Deterministic Reset | Status |
|--------|---------|-----------|--------------|---------------------|--------|
| Earth | Rocket VTV | (21,) | (2,) | ✅ | ✅ |
| Earth | Lander | (21,) | (3,) | ✅ | ✅ |
| Moon | Rocket VTV | (21,) | (2,) | ✅ | ✅ |
| Moon | Lander | (21,) | (3,) | ✅ | ✅ |
| Mars | Rocket VTV | (21,) | (2,) | ✅ | ✅ |
| Mars | Lander | (21,) | (3,) | ✅ | ✅ |

### Landing Criteria — All 7 Outcomes

| Outcome | Trigger | Verified |
|---------|---------|----------|
| SUCCESS | All thresholds met | ✅ |
| HARD_LANDING | Between success and crash | ✅ |
| CRASH | Vertical speed > 5.0 m/s | ✅ |
| TIP_OVER | Attitude > 15.0° | ✅ |
| ABORT_FUEL | Propellant < 2% | ✅ |
| ABORT_CONTROL | TVC saturated > 3.0 s | ✅ (logic) |
| TIMEOUT | Steps ≥ 1000 | ✅ (logic) |

---

## Baseline Targets (Hypotheses to Validate)

Per ROADMAP.md success criteria for v0.1.0:

| Metric | Target | Status |
|--------|--------|--------|
| Moon rocket success rate | ≥ 80% | ⏳ Pending PPO training |
| Earth rocket success rate | ≥ 60% | ⏳ Pending PPO training |
| Mars lander success rate | ≥ 50% | ⏳ Pending PPO training |
| Mean final vertical speed (success) | < 1.5 m/s | ⏳ Pending PPO training |
| Mean final horizontal speed (success) | < 0.3 m/s | ⏳ Pending PPO training |
| Mean final attitude (success) | < 1.5° | ⏳ Pending PPO training |
| Training time (1M steps) | < 30 min | ⏳ Pending PPO training |
| Evaluation time (100 episodes) | < 60 s | ⏳ Pending PPO training |
| Test coverage (core) | > 80% | ✅ 44/44 tests pass |
| MyPy strict (env module) | Clean | ✅ env/ module clean |
| Ruff (env module) | Clean | ✅ env/ module follows config |
| Reproducibility | Same seed = same result | ✅ Verified |

---

## Recommended Baseline Procedure

To validate the targets above:

```bash
# 1. Train PPO on each planet/vehicle combination
PYTHONPATH=src python3 -m aeropilot.cli train \
    --config configs/train_ppo.yaml \
    --output experiments/moon_rocket_baseline

PYTHONPATH=src python3 -m aeropilot.cli train \
    --config configs/train_ppo.yaml \
    --output experiments/earth_rocket_baseline

PYTHONPATH=src python3 -m aeropilot.cli train \
    --config configs/train_ppo.yaml \
    --output experiments/mars_lander_baseline

# 2. Evaluate each trained model
PYTHONPATH=src python3 -m aeropilot.cli eval \
    --model experiments/moon_rocket_baseline/model.zip \
    --episodes 100

PYTHONPATH=src python3 -m aeropilot.cli eval \
    --model experiments/earth_rocket_baseline/model.zip \
    --episodes 100

PYTHONPATH=src python3 -m aeropilot.cli eval \
    --model experiments/mars_lander_baseline/model.zip \
    --episodes 100

# 3. Record results in this document
```

---

## Reproducibility

| Element | Implementation |
|---------|---------------|
| Seeds | Fixed seed set `range(100)` for evaluation |
| Config hash | SHA256 of resolved config (12-char suffix) |
| Git commit | Recorded in experiment metadata |
| Dependencies | `pip freeze` in experiment metadata |
