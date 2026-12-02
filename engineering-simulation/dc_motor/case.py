"""Sampled PI control, midpoint motor integration, and robust gain selection."""

from dataclasses import asdict, dataclass
from functools import lru_cache
import math

from .starter import (
    BACK_EMF_CONSTANT,
    BAND_FRACTION,
    CONTROL_STEP_S,
    DURATION_S,
    FINAL_WINDOW_START_S,
    FINE_PLANT_STEP_S,
    INDUCTANCE,
    KI_VALUES,
    KP_VALUES,
    LIMITS,
    LOAD_STEP_S,
    MAX_VOLTAGE,
    PLANT_STEP_S,
    RESISTANCE,
    TARGET_RAD_S,
    TORQUE_CONSTANT,
    candidate_gains,
    scenarios,
)


@dataclass
class Trace:
    speed_rad_s: list[float]
    current_a: list[float]
    voltage_v: list[float]
    plant_step_s: float


@dataclass
class Candidate:
    kp: float
    ki: float
    results: list[dict]
    metrics: dict
    feasible: bool


def simulate(kp, ki, scenario, plant_step_s=PLANT_STEP_S):
    """Record speed at control samples, current at plant steps, and held voltage."""
    substeps = round(CONTROL_STEP_S / plant_step_s)
    if not math.isclose(substeps * plant_step_s, CONTROL_STEP_S):
        raise ValueError("The plant step must divide the control sample period.")
    sample_count = round(DURATION_S / CONTROL_STEP_S)
    step_sample = round(LOAD_STEP_S / CONTROL_STEP_S)

    current = speed = integral = 0.0
    speed_samples = [speed]
    current_samples = [current]
    voltage_samples = []
    for sample in range(sample_count):
        load = scenario.torque_nm if sample >= step_sample else 0.0
        error = TARGET_RAD_S - speed
        raw_voltage = kp * error + integral
        voltage = min(MAX_VOLTAGE, max(0.0, raw_voltage))
        can_integrate = (
            0 <= raw_voltage <= MAX_VOLTAGE
            or (raw_voltage > MAX_VOLTAGE and error < 0)
            or (raw_voltage < 0 and error > 0)
        )
        if can_integrate:
            integral += ki * error * CONTROL_STEP_S
        voltage_samples.append(voltage)

        for _ in range(substeps):
            di = (voltage - RESISTANCE * current - BACK_EMF_CONSTANT * speed) / INDUCTANCE
            dw = (
                TORQUE_CONSTANT * current - scenario.damping_nm_s_rad * speed - load
            ) / scenario.inertia_kg_m2
            current_mid = current + 0.5 * plant_step_s * di
            speed_mid = speed + 0.5 * plant_step_s * dw
            di_mid = (
                voltage - RESISTANCE * current_mid - BACK_EMF_CONSTANT * speed_mid
            ) / INDUCTANCE
            dw_mid = (
                TORQUE_CONSTANT * current_mid - scenario.damping_nm_s_rad * speed_mid - load
            ) / scenario.inertia_kg_m2
            current += plant_step_s * di_mid
            speed += plant_step_s * dw_mid
            current_samples.append(current)
        speed_samples.append(speed)

    return Trace(speed_samples, current_samples, voltage_samples, plant_step_s)


def _settling_time(errors):
    """Return the start of the final uninterrupted in-band run, relative to the phase."""
    if abs(errors[-1]) > BAND_FRACTION:
        return None
    for index in range(len(errors) - 2, -1, -1):
        if abs(errors[index]) > BAND_FRACTION:
            return (index + 1) * CONTROL_STEP_S
    return 0.0


def measure(trace):
    """Measure constraints for a single trace, including its plant-rate current peak."""
    step_sample = round(LOAD_STEP_S / CONTROL_STEP_S)
    final_sample = round(FINAL_WINDOW_START_S / CONTROL_STEP_S)
    errors = [(speed - TARGET_RAD_S) / TARGET_RAD_S for speed in trace.speed_rad_s]
    pre = errors[:step_sample]
    return {
        "overshoot_pct": 100 * max(0.0, max(pre)),
        "startup_s": _settling_time(pre),
        "recovery_s": _settling_time(errors[step_sample:]),
        "final_error_pct": 100 * max(map(abs, errors[final_sample:])),
        "peak_current_a": max(map(abs, trace.current_a)),
    }


def _assess(kp, ki, plant_step_s):
    results = [
        {**asdict(scenario), "metrics": measure(simulate(kp, ki, scenario, plant_step_s))}
        for scenario in scenarios()
    ]
    metrics = {}
    for name, _, _ in LIMITS:
        values = [result["metrics"][name] for result in results]
        metrics[name] = None if None in values else max(values)
    feasible = all(metrics[name] is not None and metrics[name] <= limit for name, limit, _ in LIMITS)
    return Candidate(kp, ki, results, metrics, feasible)


@lru_cache(maxsize=1)
def gain_sweep():
    """Evaluate every grid point with the specified plant step."""
    return tuple(_assess(kp, ki, PLANT_STEP_S) for kp, ki in candidate_gains())


def _rank(candidate):
    return (
        round(candidate.metrics["recovery_s"], 6),
        round(candidate.metrics["peak_current_a"], 6),
        candidate.kp,
        candidate.ki,
    )


def _winner():
    return min((candidate for candidate in gain_sweep() if candidate.feasible), key=_rank)


def evaluate(parameters):
    """Validate a JSON gain pair and recompute its grade against the full sweep."""
    if not isinstance(parameters, dict) or parameters.keys() != {"kp", "ki"}:
        raise ValueError("Expected exactly kp and ki.")
    for name, grid in (("kp", KP_VALUES), ("ki", KI_VALUES)):
        value = parameters[name]
        if type(value) not in (int, float) or value not in grid:
            raise ValueError(f"{name} must be a number from the stated gain grid.")
    sweep = gain_sweep()
    selected = next(
        candidate for candidate in sweep
        if (candidate.kp, candidate.ki) == (parameters["kp"], parameters["ki"])
    )
    optimal = selected == _winner()
    checks = [
        {
            "name": name,
            "passed": selected.metrics[name] is not None and selected.metrics[name] <= limit,
            "value": selected.metrics[name],
            "limit": limit,
            "unit": unit,
            "operator": "<=",
        }
        for name, limit, unit in LIMITS
    ]
    return {
        "parameters": {"kp": selected.kp, "ki": selected.ki},
        "passed": selected.feasible and optimal,
        "all_constraints_met": selected.feasible,
        "optimal": optimal,
        "checks": [*checks, {"name": "optimal_gains", "passed": optimal}],
        "candidate_count": len(sweep),
        "feasible_count": sum(candidate.feasible for candidate in sweep),
        "worst_metrics": dict(selected.metrics),
        "scenarios": [
            {**result, "metrics": dict(result["metrics"])} for result in selected.results
        ],
    }


def reference():
    """Return the same grade report as a submission of the winning gains."""
    winner = _winner()
    return evaluate({"kp": winner.kp, "ki": winner.ki})


def verify_step_size():
    """Compare the winner in all scenarios while keeping the control period fixed."""
    coarse = _winner()
    fine = _assess(coarse.kp, coarse.ki, FINE_PLANT_STEP_S)
    tolerances = {
        "startup_s": ("max_startup_change_s", 0.002),
        "recovery_s": ("max_recovery_change_s", 0.002),
        "peak_current_a": ("max_peak_current_change_a", 0.02),
    }
    comparisons = []
    for baseline, refined in zip(coarse.results, fine.results, strict=True):
        changes = {}
        for name in tolerances:
            left, right = baseline["metrics"][name], refined["metrics"][name]
            changes[name] = None if left is None or right is None else abs(left - right)
        comparisons.append({
            "name": baseline["name"],
            "baseline": dict(baseline["metrics"]),
            "refined": dict(refined["metrics"]),
            "absolute_changes": changes,
        })
    report = {
        "control_step_s": CONTROL_STEP_S,
        "baseline_plant_step_s": PLANT_STEP_S,
        "refined_plant_step_s": FINE_PLANT_STEP_S,
        "refined_constraints_met": fine.feasible,
        "scenarios": comparisons,
    }
    passed = fine.feasible
    for name, (field, limit) in tolerances.items():
        values = [result["absolute_changes"][name] for result in comparisons]
        maximum = None if None in values else max(values)
        report[field] = maximum
        passed = passed and maximum is not None and maximum <= limit
    return {**report, "passed": passed}
