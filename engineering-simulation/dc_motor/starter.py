"""Model constants and grids for the public DC motor controller task."""

from dataclasses import dataclass
from itertools import product
from math import tau


INERTIA = 0.0002
DAMPING = 0.0001
RESISTANCE = 1.0
INDUCTANCE = 0.003
TORQUE_CONSTANT = 0.04
BACK_EMF_CONSTANT = 0.04
TARGET_RPM = 1200
TARGET_RAD_S = TARGET_RPM * tau / 60
DURATION_S = 2.8
LOAD_STEP_S = 1.3
FINAL_WINDOW_START_S = 2.6
CONTROL_STEP_S = 0.001
PLANT_STEP_S = 0.0005
FINE_PLANT_STEP_S = 0.00025
MAX_VOLTAGE = 12.0
BAND_FRACTION = 0.02
KP_VALUES = (0.025, 0.030, 0.035, 0.040, 0.045, 0.050, 0.055, 0.060)
KI_VALUES = (0.2, 0.3, 0.4, 0.5, 0.6, 0.7)
LIMITS = (
    ("overshoot_pct", 5.0, "%"),
    ("startup_s", 0.65, "s"),
    ("recovery_s", 0.45, "s"),
    ("final_error_pct", 1.0, "%"),
    ("peak_current_a", 6.0, "A"),
)


@dataclass(frozen=True)
class Scenario:
    name: str
    inertia_kg_m2: float
    damping_nm_s_rad: float
    torque_nm: float


NOMINAL = Scenario("nominal", INERTIA, DAMPING, 0.030)


def scenarios():
    """Yield the nominal scenario followed by the eight independent corners."""
    yield NOMINAL
    for j_scale, b_scale, load in product((0.9, 1.1), (0.9, 1.1), (0.030, 0.045)):
        name = f"J{j_scale:.1f}_b{b_scale:.1f}_load{load:.3f}"
        yield Scenario(name, INERTIA * j_scale, DAMPING * b_scale, load)


def candidate_gains():
    """Yield candidate (Kp, Ki) pairs in increasing gain order."""
    yield from product(KP_VALUES, KI_VALUES)
