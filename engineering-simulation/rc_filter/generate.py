"""Generate the design sweep, ngspice validation data, and SVG plots."""

import argparse
import csv
import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import ScalarFormatter

from .case import baseline, corner_result, corners, dc_gain, loss_db, reference, sweep, time_constant_s
from .starter import (
    CAPACITORS_NF, C_SCALES, MAX_PASS_LOSS_DB, MAX_SETTLE_MS,
    MIN_STOP_LOSS_DB, PASS_HZ, R_SCALES, SETTLE_FRACTION, STOP_HZ,
)


AC_ERROR_LIMIT_DB = 1e-5
SETTLE_ERROR_LIMIT_MS = 0.02
STEP_ERROR_LIMIT_V = 0.001
STEP_START_S = 0.0001
STEP_RISE_S = 1e-9
STEP_CENTER_S = STEP_START_S + STEP_RISE_S / 2


def simulate(executable, scratch, corner):
    netlist = f"""Loaded single-pole RC filter
Vin in 0 DC 0 AC 1 PULSE(0 1 {STEP_START_S:.12g} {STEP_RISE_S:.12g} 1n 20m 40m)
Rsource in series {corner["source_ohm"]:.12g}
Rfilter series out {corner["actual_r_ohm"]:.12g}
Cfilter out 0 {corner["actual_c_nf"] * 1e-9:.12g}
Rload out 0 {corner["load_ohm"]:.12g}
.control
set numdgt=14
set wr_singlescale
ac lin 1 {PASS_HZ} {PASS_HZ}
wrdata pass.txt vdb(out)
ac lin 1 {STOP_HZ} {STOP_HZ}
wrdata stop.txt vdb(out)
tran 5u 12m 0 5u
wrdata step.txt v(out)
quit
.endc
.end
"""
    (scratch / "filter.cir").write_text(netlist, encoding="ascii")
    outputs = [scratch / filename for filename in ("pass.txt", "stop.txt", "step.txt")]
    for path in outputs:
        path.unlink(missing_ok=True)
    run = subprocess.run(
        [executable, "-n", "-b", "filter.cir"], cwd=scratch,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=20,
    )
    if run.returncode or not all(path.is_file() for path in outputs):
        raise RuntimeError(f"ngspice failed with corner {corner}:\n{run.stdout}")
    pass_data, stop_data, step_data = [
        [tuple(map(float, line.split())) for line in path.read_text().splitlines()]
        for path in outputs
    ]
    if len(pass_data) != 1 or len(stop_data) != 1 or not step_data:
        raise RuntimeError("Unexpected ngspice point count")
    (pass_frequency, pass_db), (stop_frequency, stop_db) = pass_data[0], stop_data[0]
    if not math.isclose(pass_frequency, PASS_HZ) or not math.isclose(stop_frequency, STOP_HZ):
        raise RuntimeError("Unexpected ngspice frequency")
    if not all(math.isfinite(x) for x in (pass_db, stop_db)):
        raise RuntimeError("ngspice AC data contains a nonfinite value")
    return -pass_db, -stop_db, step_data


def compare_step(corner, step_data):
    final_v = dc_gain(corner)
    tau = time_constant_s(corner)
    threshold_v = (1 - SETTLE_FRACTION) * final_v
    if not all(math.isfinite(t) and math.isfinite(v) for t, v in step_data):
        raise RuntimeError("ngspice transient data contains a nonfinite value")
    last_outside = max(
        index for index, (_, voltage) in enumerate(step_data)
        if abs(voltage - final_v) > SETTLE_FRACTION * final_v
    )
    if last_outside == len(step_data) - 1:
        raise RuntimeError("The simulated output did not settle in the captured time window")
    last_time, last_v = step_data[last_outside]
    next_time, next_v = step_data[last_outside + 1]
    crossing = last_time + (next_time - last_time) * (threshold_v - last_v) / (next_v - last_v)
    settle_ms = 1e3 * (crossing - STEP_CENTER_S)
    voltage_error = max(
        abs(voltage - final_v * -math.expm1(-max(0, time - STEP_CENTER_S) / tau))
        for time, voltage in step_data
    )
    return settle_ms, voltage_error


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def make_plots(output, best, step_data):
    plt.rcParams.update({
        "svg.hashsalt": "loaded-rc-filter",
        "svg.fonttype": "none",
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    design = best["parameters"]
    samples = corners(**design)
    label = f'{design["r_ohm"] / 1000:g} kΩ + {design["c_nf"]} nF'
    frequencies = sorted([PASS_HZ, STOP_HZ] + [10 ** (1 + 3 * i / 200) for i in range(201)])
    figure, axis = plt.subplots(figsize=(8.3, 4.3), layout="constrained")
    for sample in samples:
        axis.semilogx(frequencies, [loss_db(sample, f) for f in frequencies],
                      color="#24557b", alpha=0.36, linewidth=0.9)
    axis.scatter([PASS_HZ, STOP_HZ], [MAX_PASS_LOSS_DB, MIN_STOP_LOSS_DB],
                 marker="x", s=70, color="#ac5017", label="Gate limits", zorder=3)
    axis.set(title=f"AC loss across the 16 tolerance corners · {label}",
             xlabel="Frequency (Hz)", ylabel="Loss relative to ideal source (dB)")
    axis.xaxis.set_major_formatter(ScalarFormatter())
    axis.grid(True, color="#dce4ed", alpha=0.7)
    axis.legend(frameon=False)
    figure.savefig(output / "frequency_response.svg", metadata={"Date": None})
    plt.close(figure)

    sample = best["worst_corners"]["settling"]
    final_v = dc_gain(sample)
    tau = time_constant_s(sample)
    times = [i / 100 for i in range(701)]
    figure, axis = plt.subplots(figsize=(8.3, 4.3), layout="constrained")
    axis.axhspan(final_v * (1 - SETTLE_FRACTION), final_v * (1 + SETTLE_FRACTION),
                 color="#dfe9f1", label="±2% of final value")
    axis.plot(times, [final_v * -math.expm1(-t / (1e3 * tau)) for t in times],
              color="#24557b", linewidth=2, label="Analytical")
    plot_data = [(1e3 * (t - STEP_CENTER_S), v) for t, v in step_data][::25]
    axis.plot(*zip(*plot_data), linestyle="None", marker=".", markersize=3,
              color="#ac5017", label="ngspice samples")
    axis.axvline(MAX_SETTLE_MS, linestyle="--", color="#617587", linewidth=1,
                 label="4.5 ms limit")
    axis.set(xlim=(0, 7), ylim=(0, 1.045), xlabel="Time from input step (ms)",
             ylabel="Output voltage (V)", title=f"Slowest corner for the selected design · {label}")
    axis.grid(True, color="#dce4ed", alpha=0.7)
    axis.legend(frameon=False, loc="lower right")
    figure.savefig(output / "step_response.svg", metadata={"Date": None})
    plt.close(figure)


def generate(executable, output):
    version_info = subprocess.run(
        [executable, "--version"], capture_output=True, check=True, text=True, timeout=20,
    )
    version = next(
        line.strip().strip("*").strip()
        for line in (version_info.stdout + version_info.stderr).splitlines()
        if "ngspice-" in line.lower()
    )
    designs = sweep()
    best = reference()
    rows = []
    best_step = None
    baseline_errors = []
    with TemporaryDirectory() as temp_dir:
        scratch = Path(temp_dir)
        for row in designs:
            params = row["parameters"]
            for sample in corners(**params):
                pass_db, stop_db, step_data = simulate(executable, scratch, sample)
                settle_ms, voltage_error = compare_step(sample, step_data)
                rows.append({
                    **params, **sample,
                    "spice_pass_loss_db": pass_db,
                    "spice_stop_loss_db": stop_db,
                    "spice_settle_ms": settle_ms,
                    "pass_loss_error_db": abs(pass_db - sample["pass_loss_db"]),
                    "stop_loss_error_db": abs(stop_db - sample["stop_loss_db"]),
                    "settle_error_ms": abs(settle_ms - sample["settle_ms"]),
                    "max_step_voltage_error_v": voltage_error,
                })
                if params == best["parameters"] and sample == best["worst_corners"]["settling"]:
                    best_step = step_data
        for c_nf in CAPACITORS_NF:
            scales = [(1.0, 1.0)] + [(r, c) for r in R_SCALES for c in C_SCALES]
            for r_scale, c_scale in scales:
                sample = corner_result(10_000, c_nf, 100, 1_000_000, r_scale, c_scale)
                pass_db, stop_db, _ = simulate(executable, scratch, sample)
                baseline_errors.extend([
                    abs(pass_db - sample["pass_loss_db"]),
                    abs(stop_db - sample["stop_loss_db"]),
                ])

    max_ac = max(max(row["pass_loss_error_db"], row["stop_loss_error_db"]) for row in rows)
    max_settle = max(row["settle_error_ms"] for row in rows)
    max_voltage = max(row["max_step_voltage_error_v"] for row in rows)
    if (max(max_ac, max(baseline_errors)) > AC_ERROR_LIMIT_DB
            or max_settle > SETTLE_ERROR_LIMIT_MS or max_voltage > STEP_ERROR_LIMIT_V):
        raise RuntimeError("ngspice and the analytical model exceeded a comparison tolerance")
    summary = {
        "selected_design": best,
        "design_count": len(designs),
        "baseline": baseline(),
        "ngspice": {
            "version": version,
            "ac_point_count": 2 * len(rows),
            "transient_count": len(rows),
            "max_ac_loss_error_db": max_ac,
            "ac_loss_error_limit_db": AC_ERROR_LIMIT_DB,
            "max_settle_error_ms": max_settle,
            "settle_error_limit_ms": SETTLE_ERROR_LIMIT_MS,
            "max_step_voltage_error_v": max_voltage,
            "step_voltage_error_limit_v": STEP_ERROR_LIMIT_V,
            "baseline_ac_point_count": len(baseline_errors),
            "baseline_max_ac_loss_error_db": max(baseline_errors),
        },
    }
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "design_sweep.csv", [{
        **row["parameters"],
        "worst_pass_loss_db": row["worst_pass_loss_db"],
        "worst_stop_loss_db": row["worst_stop_loss_db"],
        "worst_settle_ms": row["worst_settle_ms"],
        "passband_passed": row["checks"][0]["passed"],
        "stopband_passed": row["checks"][1]["passed"],
        "settling_passed": row["checks"][2]["passed"],
        "all_constraints_met": row["all_constraints_met"],
        "selected": row["parameters"] == best["parameters"],
    } for row in designs])
    write_csv(output / "ngspice_corners.csv", rows)
    make_plots(output, best, best_step)
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ngspice", required=True, help="ngspice console executable")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).parent / "results")
    args = parser.parse_args()
    executable = shutil.which(args.ngspice)
    if not executable:
        parser.error(f"ngspice executable not found: {args.ngspice}")
    summary = generate(str(Path(executable).resolve()), args.output_dir)
    print(json.dumps(summary["ngspice"], indent=2))


if __name__ == "__main__":
    main()
