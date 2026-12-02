"""Analytical oracle for the loaded RC low-pass design task."""

from itertools import product
from math import log, log10, pi

from .starter import (
    RESISTORS_OHM, CAPACITORS_NF, SOURCES_OHM, LOADS_OHM,
    R_SCALES, C_SCALES, PASS_HZ, STOP_HZ, MAX_PASS_LOSS_DB,
    MIN_STOP_LOSS_DB, MAX_SETTLE_MS, SETTLE_FRACTION,
)


def dc_gain(corner):
    series = corner["source_ohm"] + corner["actual_r_ohm"]
    return 1 / (1 + series / corner["load_ohm"])


def time_constant_s(corner):
    series = corner["source_ohm"] + corner["actual_r_ohm"]
    parallel = 1 / (1 / series + 1 / corner["load_ohm"])
    return parallel * corner["actual_c_nf"] * 1e-9


def loss_db(corner, frequency_hz):
    pole_ratio = 2 * pi * frequency_hz * time_constant_s(corner)
    return -20 * log10(dc_gain(corner)) + 10 * log10(1 + pole_ratio**2)


def corner_result(r_ohm, c_nf, source_ohm, load_ohm, r_scale, c_scale):
    corner = {
        "source_ohm": source_ohm,
        "load_ohm": load_ohm,
        "r_scale": r_scale,
        "c_scale": c_scale,
        "actual_r_ohm": r_ohm * r_scale,
        "actual_c_nf": c_nf * c_scale,
    }
    return {
        **corner,
        "pass_loss_db": loss_db(corner, PASS_HZ),
        "stop_loss_db": loss_db(corner, STOP_HZ),
        "settle_ms": -1000 * log(SETTLE_FRACTION) * time_constant_s(corner),
    }


def corners(r_ohm, c_nf):
    return [
        corner_result(r_ohm, c_nf, source, load, r_scale, c_scale)
        for source, load, r_scale, c_scale in product(
            SOURCES_OHM, LOADS_OHM, R_SCALES, C_SCALES
        )
    ]


def baseline():
    """Fixed-source, fixed-load capacitance sweep from the original check."""
    rows = []
    for c_nf in CAPACITORS_NF:
        samples = [
            corner_result(10_000, c_nf, 100, 1_000_000, r_scale, c_scale)
            for r_scale, c_scale in product(R_SCALES, C_SCALES)
        ]
        pass_loss = max(sample["pass_loss_db"] for sample in samples)
        stop_loss = min(sample["stop_loss_db"] for sample in samples)
        rows.append({
            "r_ohm": 10_000, "c_nf": c_nf, "worst_pass_loss_db": pass_loss,
            "worst_stop_loss_db": stop_loss,
            "passed": pass_loss <= MAX_PASS_LOSS_DB and stop_loss >= MIN_STOP_LOSS_DB,
        })
    return rows


def design(r_ohm, c_nf):
    samples = corners(r_ohm, c_nf)
    worst_pass = max(samples, key=lambda sample: sample["pass_loss_db"])
    worst_stop = min(samples, key=lambda sample: sample["stop_loss_db"])
    worst_settle = max(samples, key=lambda sample: sample["settle_ms"])
    pass_loss = worst_pass["pass_loss_db"]
    stop_loss = worst_stop["stop_loss_db"]
    settle = worst_settle["settle_ms"]
    checks = [
        {"name": "passband", "value": pass_loss, "limit": MAX_PASS_LOSS_DB,
         "unit": "dB", "operator": "<=", "passed": pass_loss <= MAX_PASS_LOSS_DB},
        {"name": "stopband", "value": stop_loss, "limit": MIN_STOP_LOSS_DB,
         "unit": "dB", "operator": ">=", "passed": stop_loss >= MIN_STOP_LOSS_DB},
        {"name": "settling", "value": settle, "limit": MAX_SETTLE_MS,
         "unit": "ms", "operator": "<=", "passed": settle <= MAX_SETTLE_MS},
    ]
    return {
        "parameters": {"r_ohm": r_ohm, "c_nf": c_nf},
        "corner_count": len(samples),
        "worst_pass_loss_db": pass_loss,
        "worst_stop_loss_db": stop_loss,
        "worst_settle_ms": settle,
        "worst_corners": {"passband": worst_pass, "stopband": worst_stop,
                          "settling": worst_settle},
        "all_constraints_met": all(check["passed"] for check in checks),
        "checks": checks,
    }


def sweep():
    return [design(r, c) for r, c in product(RESISTORS_OHM, CAPACITORS_NF)]


def reference():
    feasible = [row for row in sweep() if row["all_constraints_met"]]
    best = min(feasible, key=lambda row: (
        row["worst_settle_ms"], row["parameters"]["r_ohm"], row["parameters"]["c_nf"]
    ))
    return dict(best, feasible_count=len(feasible))


def evaluate(params):
    limits = {"r_ohm": RESISTORS_OHM, "c_nf": CAPACITORS_NF}
    valid = (
        isinstance(params, dict) and params.keys() == limits.keys()
        and all(type(params[key]) is int and params[key] in values
                for key, values in limits.items())
    )
    validation = {"name": "valid_parameters", "passed": valid}
    if not valid:
        validation["reason"] = (
            "Expected exactly r_ohm and c_nf, each a JSON integer from its stated grid."
        )
        return {"passed": False, "optimal": False, "all_constraints_met": False,
                "checks": [validation]}

    result = design(**params)
    optimal = params == reference()["parameters"]
    return {
        **result,
        "passed": result["all_constraints_met"] and optimal,
        "optimal": optimal,
        "checks": [validation, *result["checks"],
                   {"name": "optimal_design", "passed": optimal}],
    }
