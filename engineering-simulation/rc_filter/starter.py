"""Public starter for the loaded RC filter design task."""

from itertools import product

RESISTORS_OHM = (8200, 10000, 12000)
CAPACITORS_NF = (82, 100, 120)
SOURCES_OHM = (100, 220)
LOADS_OHM = (680000, 1000000)
R_SCALES = (0.99, 1.01)
C_SCALES = (0.90, 1.10)

PASS_HZ = 40
STOP_HZ = 2000
MAX_PASS_LOSS_DB = 0.50
MIN_STOP_LOSS_DB = 20.0
MAX_SETTLE_MS = 4.5
SETTLE_FRACTION = 0.02


def candidate_designs():
    """Yield nominal (R in ohms, C in nF) pairs."""
    yield from product(RESISTORS_OHM, CAPACITORS_NF)


def component_corners(r_ohm, c_nf):
    """Yield (source ohms, load ohms, actual R ohms, actual C farads)."""
    for source, load, r_scale, c_scale in product(
        SOURCES_OHM, LOADS_OHM, R_SCALES, C_SCALES
    ):
        yield source, load, r_ohm * r_scale, c_nf * c_scale * 1e-9
