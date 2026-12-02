import importlib
import json
from pathlib import Path

import pytest


def test_loaded_filter_preserves_reproduced_baseline():
    case = importlib.import_module("rc_filter.case")
    assert [row["passed"] for row in case.baseline()] == [False, True, False]


def test_robust_sweep_selects_fastest_feasible_design():
    case = importlib.import_module("rc_filter.case")
    winner = case.reference()
    assert winner["parameters"] == {"r_ohm": 12000, "c_nf": 82}
    assert winner["feasible_count"] == 3
    assert winner["worst_settle_ms"] == pytest.approx(4.3013, abs=0.0001)
    assert winner["corner_count"] == 16


def test_valid_but_slow_or_underfiltered_design_fails_gates():
    case = importlib.import_module("rc_filter.case")
    slow = case.evaluate({"r_ohm": 12000, "c_nf": 120})
    weak = case.evaluate({"r_ohm": 8200, "c_nf": 82})
    assert not slow["passed"]
    assert not {check["name"]: check["passed"] for check in slow["checks"]}["settling"]
    assert not weak["passed"]
    assert not {check["name"]: check["passed"] for check in weak["checks"]}["stopband"]


def test_nominal_pass_fails_stopband_with_tolerance():
    case = importlib.import_module("rc_filter.case")
    nominal = case.corner_result(10000, 82, 100, 1000000, 1, 1)
    assert nominal["pass_loss_db"] <= case.MAX_PASS_LOSS_DB
    assert nominal["stop_loss_db"] >= case.MIN_STOP_LOSS_DB
    assert nominal["settle_ms"] <= case.MAX_SETTLE_MS

    result = case.evaluate({"r_ohm": 10000, "c_nf": 82})
    assert not result["all_constraints_met"]
    assert {check["name"] for check in result["checks"] if not check["passed"]} == {
        "stopband", "optimal_design",
    }


def test_feasible_design_must_still_minimize_settling():
    case = importlib.import_module("rc_filter.case")
    result = case.evaluate({"r_ohm": 10000, "c_nf": 100})
    assert result["all_constraints_met"]
    assert not result["optimal"]
    assert not result["passed"]


@pytest.mark.parametrize("parameters", [
    {"r_ohm": 10000},
    {"r_ohm": 10000, "c_nf": True},
    {"r_ohm": 10001, "c_nf": 100},
    {"r_ohm": 10000, "c_nf": 100, "comment": 0},
])
def test_out_of_grid_or_malformed_submissions_fail(parameters):
    case = importlib.import_module("rc_filter.case")
    result = case.evaluate(parameters)
    assert not result["passed"]
    assert not result["checks"][0]["passed"]


def test_simulation_artifacts_cover_every_corner():
    summary = json.loads((Path(__file__).parent / "results" / "summary.json").read_text())
    crosscheck = summary["ngspice"]
    assert crosscheck["ac_point_count"] == 288
    assert crosscheck["transient_count"] == 144
    assert crosscheck["max_ac_loss_error_db"] <= 1e-5
    assert crosscheck["max_settle_error_ms"] <= 0.02
    assert crosscheck["max_step_voltage_error_v"] <= 0.001
