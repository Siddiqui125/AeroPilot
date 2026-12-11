"""Tests for dashboard data helpers."""

import json

from aeropilot.dashboard.components.results import load_experiment_payload


def test_load_experiment_payload_reads_saved_evaluation(tmp_path):
    expected = {
        "config_hash": "abc123",
        "aggregates": {"success_rate": 0.75},
        "per_episode": [{"seed": 1, "episode_reward": 12.5}],
    }
    (tmp_path / "evaluation.json").write_text(json.dumps(expected), encoding="utf-8")

    assert load_experiment_payload(tmp_path) == expected


def test_load_experiment_payload_returns_none_when_missing(tmp_path):
    assert load_experiment_payload(tmp_path) is None


def test_load_experiment_payload_returns_none_for_invalid_json(tmp_path):
    (tmp_path / "evaluation.json").write_text("{invalid", encoding="utf-8")

    assert load_experiment_payload(tmp_path) is None
