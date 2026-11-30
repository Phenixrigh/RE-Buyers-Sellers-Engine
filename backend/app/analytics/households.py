"""Pure descriptive calculations; percentages and percentage points are distinct."""

import math


def growth_rate(current: float | None, previous: float | None) -> float | None:
    if current is None or previous is None or previous <= 0:
        return None
    if not math.isfinite(current) or not math.isfinite(previous):
        return None
    return (current - previous) / previous * 100


def demand_pressure(household_growth: float | None, unit_growth: float | None) -> float | None:
    if household_growth is None or unit_growth is None:
        return None
    return household_growth - unit_growth
