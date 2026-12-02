# DC motor PI controller reference

This simulation tunes a sampled PI speed controller for a 12 V DC motor. It checks all 48 gain pairs under eight combined inertia, damping and load corners and one nominal scenario. [TASK.md](TASK.md) and [starter.py](starter.py) contain the candidate materials.

## Selected gains

**Kp = 0.045 V·s/rad and Ki = 0.6 V/rad** give the shortest worst-case load recovery among the eight feasible gain pairs. The nominal motor settles in 0.437 s and recovers in 0.248 s. Each worst-case metric can come from a different scenario.

| Gate | Worst result | Limit | Inertia scale | Damping scale | Load step (N·m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pre-load overshoot | 4.98408% | ≤5% | 1.1 | 0.9 | 0.030 or 0.045 |
| Startup settling | 0.481 s | ≤0.65 s | 1.1 | 0.9 | 0.030 or 0.045 |
| Load recovery | 0.294 s | ≤0.45 s | 1.1 | 0.9 or 1.1 | 0.045 |
| Final tracking error | 0.0002324% | ≤1% | 1.1 | 1.1 | 0.045 |
| Peak absolute current | 5.67171 A | ≤6 A | 1.1 | 1.1 | 0.030 or 0.045 |

For example, Kp = 0.055 and Ki = 0.4 meets the four speed gates but peaks at 6.49133 A. Kp = 0.060 and Ki = 0.2 never settles before the load step in at least one corner. Unsettled or unrecovered phases appear as null in JSON and empty cells in the sweep CSV.

## Reproduce the reference

Run these commands from the `engineering-simulation` directory after installing the dependencies in `requirements.txt`.

```sh
python run.py reference motor
python run.py grade motor submission.json
python -m dc_motor.generate
python -m pytest dc_motor/test_case.py
```

The generator accepts `--output-dir PATH` for an alternate destination. The grade command runs on the Python standard library. Artifact generation uses Matplotlib.

[case.py](case.py) uses midpoint RK2 for the motor state, held PI voltage at the 1 ms control rate, and conditional integration during saturation. The speed gates use controller sample times. The peak-current limit uses every completed plant substep. Halving the plant step from 0.5 ms to 0.25 ms while keeping the controller at 1 ms changed neither startup nor recovery timing in any scenario. The maximum change in scenario peak current was 0.002006 A, below the 0.02 A tolerance. The gain pair met all constraints at both time steps.

- [Gain sweep](results/gain_sweep.csv) records the worst-case metrics and feasibility for every gain pair.
- [Run summary](results/summary.json) records the grade and the reference metrics for all nine scenarios.
- [Step-size verification](results/step_verification.json) compares each scenario at both plant steps.
- [Speed trace](results/speed.svg) shows the sampled speed against the command and tolerance band.
- [Current trace](results/current.svg) shows the armature current at the plant step rate.
- [Voltage trace](results/voltage.svg) shows the held drive voltage and its upper limit.
