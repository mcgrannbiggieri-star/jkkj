# DC motor speed control under a load step

Tune a sampled proportional-integral (PI) speed controller for a 12 V DC motor. The motor starts at rest with zero armature current and an empty controller integrator. The speed command is 1,200 rpm from time zero, and the simulation ends at 2.8 s.

| Symbol | Meaning | Value |
| --- | --- | --- |
| J | Rotor inertia | 0.0002 kg·m² nominal |
| b | Viscous friction coefficient | 0.0001 N·m·s/rad nominal |
| R | Armature resistance | 1 Ω |
| L | Armature inductance | 0.003 H |
| Kt | Torque constant | 0.04 N·m/A |
| Ke | Back-EMF constant | 0.04 V·s/rad |

Use angular velocity ω in rad/s internally, with `rpm = ω × 60 / (2π)`. The motor model is

```text
L di/dt = V − R i − Ke ω
J dω/dt = Kt i − b ω − τload
```

Test every combination of independently scaling J and b to 90% or 110% of nominal and stepping τload from zero to 0.030 or 0.045 N·m at 1.3 s. Also test the nominal J and b with a 0.030 N·m load step. Use the same gains in all nine scenarios.

Sample the controller every 0.001 s. At the start of the sample compute error `e = ωtarget − ω` and raw output `u = Kp × e + I` using the current integral contribution I in volts. Clamp u to [0, 12] V and hold that voltage until the next sample. After computing the held voltage, update I by `Ki × e × 0.001` if u is within [0, 12] V, or if u is above 12 V with negative error, or below 0 V with positive error. The updated I takes effect at the next sample.

Advance the motor using explicit midpoint RK2 with a fixed 0.0005 s plant step. Compute the derivative at the current state, use it to predict the half-step state, then advance the original state over the full step using the derivative at that half-step state. Keep the voltage and load constant within each plant step. The state at 1.3 s is reached under zero load, and the new torque applies starting with the following integration interval.

Measure speed at controller sample times, including 0 and 2.8 s. Calculate these five metrics separately for each scenario.

| Metric | Definition | Maximum |
| --- | --- | --- |
| Pre-load overshoot | Highest positive speed excess over the target for `0 ≤ t < 1.3 s`, as a percent of target | 5% |
| Startup settling | Earliest time after which every remaining pre-load sample stays within ±2% of target | 0.65 s |
| Load recovery | Elapsed time from 1.3 s to the first sample after which all remaining samples through 2.8 s stay within ±2% of target | 0.45 s |
| Final tracking error | Maximum absolute speed error from 2.6 s through 2.8 s, as a percent of target | 1% |
| Peak current | Maximum absolute current at the initial state and all completed plant substeps | 6 A |

If a phase ends outside its tolerance band, the corresponding time is undefined and fails the limit. Treat the band edges as in range. A candidate is feasible when all five limits hold in every scenario. Rank feasible candidates by lowest worst load recovery in seconds, then lowest worst peak current in amperes. Round each ranking metric to six decimal places before comparing. Break remaining ties by smaller Kp, then smaller Ki. Apply the feasibility limits to the unrounded metrics.

Choose Kp from **0.025, 0.030, 0.035, 0.040, 0.045, 0.050, 0.055, 0.060** in V·s/rad and Ki from **0.2, 0.3, 0.4, 0.5, 0.6, 0.7** in V/rad. Submit one JSON object containing exactly the keys `kp` and `ki`, with JSON number values taken from the gain grid. The supplied `starter.py` provides model constants, gains, limits, and the scenario list.
