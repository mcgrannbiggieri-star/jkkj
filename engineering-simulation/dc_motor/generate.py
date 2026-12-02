"""Regenerate the DC motor sweep, time-step checks, and reference traces."""

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt

from .case import gain_sweep, reference, simulate, verify_step_size
from .starter import CONTROL_STEP_S, LIMITS, LOAD_STEP_S, TARGET_RAD_S, TARGET_RPM, scenarios


def _write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def _write_sweep(path):
    fields = ["kp", "ki", "feasible", *(name for name, _, _ in LIMITS)]
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields)
        writer.writeheader()
        for candidate in gain_sweep():
            writer.writerow({
                "kp": candidate.kp,
                "ki": candidate.ki,
                "feasible": candidate.feasible,
                **candidate.metrics,
            })


def _write_plots(output, result):
    parameters = result["parameters"]
    worst = max(result["scenarios"], key=lambda row: row["metrics"]["recovery_s"])
    peak = max(result["scenarios"], key=lambda row: row["metrics"]["peak_current_a"])
    labels = {"nominal": "Nominal (0.030 N·m)"}
    worst_name, peak_name = worst["name"], peak["name"]
    labels[worst_name] = "Longest recovery corner"
    if peak_name != worst_name:
        labels[peak_name] = "Highest current corner"

    plt.rcParams.update({"svg.hashsalt": "dc_motor", "font.family": "DejaVu Sans"})
    units_and_titles = {
        "speed": ("Speed (rpm)", "Motor speed under a load step"),
        "current": ("Armature current (A)", "Armature current under a load step"),
        "voltage": ("Drive voltage (V)", "Sampled PI controller output"),
    }
    figures = {
        kind: plt.subplots(figsize=(8.0, 4.3), layout="constrained")
        for kind in units_and_titles
    }
    for scenario in scenarios():
        if scenario.name not in labels:
            continue
        trace = simulate(parameters["kp"], parameters["ki"], scenario)
        label = labels[scenario.name]
        times = [sample * CONTROL_STEP_S for sample in range(len(trace.speed_rad_s))]
        rpm = [speed * TARGET_RPM / TARGET_RAD_S for speed in trace.speed_rad_s]
        figures["speed"][1].plot(times, rpm, label=label)
        current_times = [step * trace.plant_step_s for step in range(len(trace.current_a))]
        figures["current"][1].plot(current_times, trace.current_a, label=label)
        figures["voltage"][1].step(
            times, [*trace.voltage_v, trace.voltage_v[-1]], where="post", label=label
        )

    figures["speed"][1].axhspan(0.98 * TARGET_RPM, 1.02 * TARGET_RPM, color="#448833", alpha=0.16)
    figures["speed"][1].axhline(TARGET_RPM, color="#448833", linewidth=0.8, label="Target and ±2% band")
    figures["current"][1].axhline(6.0, color="#a44432", linestyle=":", label="6 A limit")
    figures["voltage"][1].axhline(12.0, color="#a44432", linestyle=":", label="12 V clamp")
    for kind, (fig, axis) in figures.items():
        units, title = units_and_titles[kind]
        axis.axvline(LOAD_STEP_S, color="#616975", linestyle="--", linewidth=1, label="Load step")
        axis.set(xlabel="Time (s)", ylabel=units, title=title)
        axis.grid(alpha=0.2)
        axis.legend(loc="best", fontsize=8)
        fig.savefig(output / f"{kind}.svg", metadata={"Date": None})
        plt.close(fig)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).parent / "results")
    args = parser.parse_args(argv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result = reference()
    verification = verify_step_size()
    _write_sweep(args.output_dir / "gain_sweep.csv")
    _write_json(args.output_dir / "step_verification.json", verification)
    _write_json(args.output_dir / "summary.json", {"reference": result})
    _write_plots(args.output_dir, result)


if __name__ == "__main__":
    main()
