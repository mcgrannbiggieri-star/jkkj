# Loaded RC low-pass filter design

A 1 V sensor signal reaches an acquisition input through a known source resistance and a selectable series resistor. A capacitor and the acquisition input resistance both connect the output node to ground.

```text
Ideal input ── R_source ── R_filter ── output
                                        │
                                   C_filter ∥ R_load
                                        │
                                      ground
```

Choose one nominal resistance from **8,200, 10,000, and 12,000 Ω** and one nominal capacitance from **82, 100, and 120 nF**. Test all 16 combinations of these corner conditions for each candidate design.

| Variable | Corner values |
| --- | --- |
| Source resistance | 100 Ω, 220 Ω |
| Load resistance | 680 kΩ, 1 MΩ |
| Actual filter resistance | 99%, 101% of nominal |
| Actual capacitance | 90%, 110% of nominal |

A design is feasible when it meets every gate at every corner.

| Gate | Limit |
| --- | --- |
| Passband loss at 40 Hz | At most 0.50 dB |
| Stopband loss at 2 kHz | At least 20.0 dB |
| 2% settling time after an ideal 0-to-1 V step, starting from steady state at 0 V | At most 4.5 ms |

Use loss in positive dB relative to the ideal source. The settling band is ±2% of each corner's own final output voltage. Among feasible designs, minimize the **maximum settling time across all 16 corners**. For exact ties, choose the smaller nominal resistance, then the smaller nominal capacitance. Apply the limits and objective before rounding.

For a loaded first-order response, let `S = R_source + R_filter(actual)`. The DC gain is `R_load / (R_load + S)`, and the time constant is `(S ∥ R_load) × C_filter(actual)`, where `S ∥ R_load = S × R_load / (S + R_load)`. Its AC magnitude at frequency `f` is the DC gain divided by `sqrt(1 + (2πfτ)²)`. Use `−20 log₁₀` of that magnitude for loss. The step response rises monotonically to the DC gain, so its 2% settling time is `−τ ln(0.02)`.

Submit one JSON object with exactly the keys `r_ohm` and `c_nf`. Both values must be JSON integers taken from the candidate lists, with the resistance in ohms and the capacitance in nanofarads. The supplied `starter.py` exposes the grid, limits and a helper that enumerates the component corners. You can solve the task with the Python standard library.
