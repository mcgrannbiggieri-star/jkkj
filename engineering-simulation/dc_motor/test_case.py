"""Behavioral checks for the sampled controller and reference artifacts."""

import csv
import json

import pytest

from dc_motor import case, generate
from dc_motor.starter import NOMINAL, scenarios


def test_reference_is_unique_grid_optimum():
    result = case.reference()
    assert result["parameters"] == {"kp": 0.045, "ki": 0.6}
    assert result["passed"]
    assert result["all_constraints_met"]
    assert result["optimal"]
    assert result["candidate_count"] == 48
    assert result["feasible_count"] == 8
    assert len(result["scenarios"]) == 9
    assert result["worst_metrics"]["recovery_s"] == pytest.approx(0.294)
    assert result["worst_metrics"]["startup_s"] == pytest.approx(0.481)
    assert result["worst_metrics"]["peak_current_a"] == pytest.approx(5.6717, abs=0.0001)


def test_current_gate_rejects_a_grid_pair():
    result = case.evaluate({"kp": 0.055, "ki": 0.4})
    gate = next(check for check in result["checks"] if check["name"] == "peak_current_a")
    assert not gate["passed"]
    assert gate["value"] == pytest.approx(6.49133, abs=0.00001)
    assert not result["passed"]


def test_proportional_only_cannot_recover_from_load():
    trace = case.simulate(0.045, 0, NOMINAL)
    metrics = case.measure(trace)
    assert metrics["final_error_pct"] > 1
    assert metrics["recovery_s"] is None
    with pytest.raises(ValueError, match="ki"):
        case.evaluate({"kp": 0.045, "ki": 0})


def test_grid_candidate_with_unsettled_startup_produces_strict_json():
    result = case.evaluate({"kp": 0.060, "ki": 0.2})
    assert not result["passed"]
    assert result["worst_metrics"]["startup_s"] is None
    json.dumps(result, allow_nan=False)


def test_grid_candidate_fails_recovery_deadline():
    result = case.evaluate({"kp": 0.025, "ki": 0.2})
    gate = next(check for check in result["checks"] if check["name"] == "recovery_s")
    assert not gate["passed"]
    assert gate["value"] > gate["limit"]
    assert not result["passed"]


def test_feasible_suboptimal_candidate_fails_overall_grade():
    result = case.evaluate({"kp": 0.045, "ki": 0.5})
    assert result["all_constraints_met"]
    assert not result["optimal"]
    gate = next(check for check in result["checks"] if check["name"] == "optimal_gains")
    assert not gate["passed"]
    assert not result["passed"]


def test_reference_stability_under_halved_plant_step():
    comparison = case.verify_step_size()
    assert len(comparison["scenarios"]) == len(tuple(scenarios())) == 9
    assert comparison["max_startup_change_s"] <= 0.002
    assert comparison["max_recovery_change_s"] <= 0.002
    assert comparison["max_peak_current_change_a"] <= 0.02
    assert comparison["passed"]


def test_generate_creates_measured_artifacts(tmp_path):
    generate.main(["--output-dir", str(tmp_path)])
    result = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert result["reference"]["passed"]
    assert json.loads((tmp_path / "step_verification.json").read_text())["passed"]
    with (tmp_path / "gain_sweep.csv").open(newline="", encoding="utf-8") as data:
        assert len(list(csv.DictReader(data))) == 48
    for filename in ("speed.svg", "current.svg", "voltage.svg"):
        assert "<svg" in (tmp_path / filename).read_text(encoding="utf-8")
