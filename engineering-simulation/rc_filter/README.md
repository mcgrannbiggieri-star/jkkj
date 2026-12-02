# Loaded RC filter reference

This authored simulation case expands a fixed-impedance sensor front-end check into a discrete design task. [TASK.md](TASK.md) and [starter.py](starter.py) are the candidate materials. The reference and generated results contain the solution.

## Selected design

**12 kΩ and 82 nF** minimizes worst-case settling time among the three feasible designs. Each design is evaluated at all 16 combinations of source resistance, load resistance, and independent resistor and capacitor tolerances.

| Gate | Worst result | Limit | Source | Load | R scale | C scale |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 40 Hz loss | 0.47228 dB | ≤0.50 dB | 220 Ω | 680 kΩ | 1.01 | 1.10 |
| 2 kHz loss | 20.95034 dB | ≥20.0 dB | 100 Ω | 1 MΩ | 0.99 | 0.90 |
| 2% settling | 4.30127 ms | ≤4.5 ms | 220 Ω | 1 MΩ | 1.01 | 1.10 |

The other feasible pairs are 8.2 kΩ / 120 nF and 10 kΩ / 100 nF, with worst settling times of 4.35331 ms and 4.39557 ms. The original AC-only check fixed nominal filter resistance at 10 kΩ, source at 100 Ω, and load at 1 MΩ. Across the resistor and capacitor tolerances, 82 nF misses the 2 kHz gate, 100 nF meets both gates, and 120 nF misses the 40 Hz gate.

The 10 kΩ / 82 nF pair passes all three expanded-task gates at nominal component values with a 100 Ω source and 1 MΩ load. Its 2 kHz loss drops from 20.38762 dB at that nominal point to 19.39653 dB at its worst corner, so the robust grader rejects it.

## Reproduce the reference

From the `engineering-simulation` directory:

```sh
python run.py reference rc
python run.py grade rc submission.json
python -m rc_filter.generate --ngspice ngspice
python -m pytest rc_filter/test_rc_filter.py
```

Pass the executable path to `--ngspice` when it is outside `PATH`. Use the console executable `ngspice_con.exe` on Windows. The grade command uses the Python standard library. Artifact generation also requires the repository's Matplotlib dependency. Add `--output-dir PATH` to write artifacts to a new location.

[case.py](case.py) computes loaded gain and the one-pole transient analytically. The simulator builds a separate circuit netlist for each corner and measures gain twice. It samples a 0-to-1 V pulse with a 1 ns rise time, treating the input's midpoint as time zero for comparison to the ideal step. Settling time is interpolated from the last out-of-band sample and the next sample, using the loaded DC final voltage to set the threshold. The transient runs for 12 ms with a maximum integration step of 5 µs. The model assumes linear ideal components and the specified independent corners.

The checked-in run used ngspice 47. It compared 288 AC points and 144 transients for the expanded task and 30 additional AC points for the original baseline.

| Comparison | Maximum absolute error | Allowed error |
| --- | ---: | ---: |
| AC loss across the expanded task | 5.33 × 10⁻¹⁴ dB | 10⁻⁵ dB |
| Settling time | 1.12 × 10⁻⁵ ms | 0.02 ms |
| Output voltage across sampled transients | 2.10 × 10⁻⁶ V | 0.001 V |

- [Design sweep](results/design_sweep.csv) lists the nine candidates, worst measurements, and gate outcomes.
- [Per-corner comparisons](results/ngspice_corners.csv) record analytical and simulated measurements for every resistance and capacitance pair.
- [Run summary](results/summary.json) records the chosen design, worst corners, baseline, simulator version and maximum errors.
- [Frequency response](results/frequency_response.svg) shows analytical loss curves for the selected design's 16 corners.
- [Step response](results/step_response.svg) overlays the analytical trace and ngspice samples for the selected design's slowest corner.
