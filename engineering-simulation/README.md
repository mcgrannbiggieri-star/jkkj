# Engineering Simulation and Agent Evaluation

> **Agent pilot completed and published:** December 3, 2026.

Two worked cases turn engineering requirements into verifiable design decisions. Each case defines a finite design space, enumerates its operating conditions, checks every constraint, and explains why the selected parameters win. The portfolio uses a circuit simulator for the RC case and a numerical plant model for the PI control case.

| Case | Design decision | Technical evidence |
| --- | --- | --- |
| RC sensor filter · [Task](rc_filter/TASK.md) · [Reference](rc_filter/README.md) | Choose a resistor and capacitor that meet AC and settling limits across component tolerances and loading conditions. | [Design sweep](rc_filter/results/design_sweep.csv), [ngspice comparisons](rc_filter/results/ngspice_corners.csv), [frequency response](rc_filter/results/frequency_response.svg), [step response](rc_filter/results/step_response.svg). |
| 12 V DC motor speed control · [Task](dc_motor/TASK.md) · [Reference](dc_motor/README.md) | Tune a PI controller to recover from a load step while respecting startup, overshoot, and current limits. | [Gain sweep](dc_motor/results/gain_sweep.csv), [speed](dc_motor/results/speed.svg), [current](dc_motor/results/current.svg), [voltage](dc_motor/results/voltage.svg), [step-size verification](dc_motor/results/step_verification.json). |

## Run the cases

Use Python 3.12 and install the packages below. The RC simulator cross-check uses ngspice 47. On Windows, point to the console executable `ngspice_con.exe`. The grading commands recompute the governing models using Python.

```sh
cd engineering-simulation
python -m pip install -r requirements.txt
python -m pytest -q
python run.py reference rc
python run.py reference motor
python run.py grade rc /path/to/submission.json
python run.py grade motor /path/to/submission.json
python -m rc_filter.generate --ngspice /path/to/ngspice
python -m dc_motor.generate
```

Use `--out PATH` to write a grading report. Exit code 0 indicates a feasible and optimal submission. Exit code 1 indicates a failed grading check. Exit code 2 indicates an input error with a diagnostic. The report identifies individual failed checks and reports feasibility independently from optimality. Use `--output-dir PATH` with either generation command to save results separately.

## Agent evaluation · v1

On December 3, 2026, three fresh Codex Agent sessions per case ran with `gpt-6.2-sol` and medium reasoning effort. Each session was given its public task and starter code with the same instructions. In-memory JavaScript was allowed for calculations. Isolation relied on fresh conversation context and tool-use instructions on a shared host. The records include the exact final answers and SHA-256 fingerprints of the frozen inputs and graders.

| Case | Feasible | Optimal and passed |
| --- | ---: | ---: |
| RC sensor filter | 3 / 3 | 3 / 3 |
| DC motor speed control | 3 / 3 | 3 / 3 |

All six submissions met every gate and selected the reference parameters, so there were no observed submission failures in this pilot. The test suite separately checks nominal-only filtering, excess current, missed recovery deadlines, proportional-only control, and feasible but suboptimal parameters. The counts describe the six sessions run at this configuration.

Download the [raw submissions and configuration](trials/records.json) or the [per-attempt scores](trials/scores.json). Recompute the scores from the saved submissions with the following command.

```sh
python report_trials.py trials/records.json --out /path/to/scores.json
```

Results come from authored simulations, including an averaged electrical drive model. The circuit tests compare a reproducible numerical simulation to its analytical model. The motor tests evaluate a numerical control model under defined load and parameter changes. See the [motor modeling reference](https://ctms.engin.umich.edu/CTMS/index.php?example=MotorSpeed&section=SystemModeling) and [ngspice documentation](https://ngspice.sourceforge.io/docs.html).
