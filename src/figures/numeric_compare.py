"""Tolerance shared by the offline reproduction checks and the card builders."""
import math
from decimal import Decimal, InvalidOperation

REL_TOL = 2e-6
ABS_TOL = 2e-9


def same_number(first, second):
    if first is None or second is None or first == "" or second == "":
        return False
    try:
        x, y = float(Decimal(first)), float(Decimal(second))
    except (InvalidOperation, ValueError, OverflowError):
        return False
    return math.isfinite(x) and math.isfinite(y) and math.isclose(x, y, rel_tol=REL_TOL, abs_tol=ABS_TOL)
