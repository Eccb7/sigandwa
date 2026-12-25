"""
Turchin's demographic-fiscal model of a pre-industrial state.

Population N grows towards the carrying capacity k. A state with resources S keeps order and
raises k, but a crowded country produces no surplus, the state goes broke, order fails and k
falls. The result is a rise and collapse without any outside shock.

    dN/dt = r N (1 - N / k(S))
    dS/dt = rho N (1 - N / k(S)) - beta N,   S >= 0
    k(S)  = k0 (1 + c S / (s0 + S))

Source: P. Turchin, Historical Dynamics: Why States Rise and Fall (Princeton, 2003), chapter 7.
This is theory. Nothing here is fitted to a real country.
"""

from dataclasses import dataclass
from typing import Any, Dict, List

import numpy as np

SOURCE = "P. Turchin, Historical Dynamics: Why States Rise and Fall (2003), chapter 7"


@dataclass(frozen=True)
class Parameters:
    growth_rate: float = 0.02  # r, per year
    tax_rate: float = 1.0  # rho
    state_cost: float = 0.25  # beta, spending per head
    state_benefit: float = 3.0  # c, how far a strong state raises capacity
    half_effect: float = 10.0  # s0, resources giving half of that benefit
    base_capacity: float = 1.0  # k0
    start_population: float = 0.5


def simulate(p: Parameters = Parameters(), years: int = 500, step: float = 0.25) -> List[Dict[str, float]]:
    """Yearly population, state resources and capacity."""

    def capacity(s: float) -> float:
        return p.base_capacity * (1 + p.state_benefit * s / (p.half_effect + s))

    def slope(state: np.ndarray) -> np.ndarray:
        n, s = state[0], max(state[1], 0.0)
        surplus = n * (1 - n / capacity(s))
        ds = p.tax_rate * surplus - p.state_cost * n
        return np.array([p.growth_rate * surplus, max(ds, 0.0) if s <= 0 else ds])

    state = np.array([p.start_population, 0.0])
    per_year = round(1 / step)
    rows = []
    for tick in range(years * per_year + 1):
        if tick % per_year == 0:
            rows.append(
                {
                    "year": tick // per_year,
                    "population": round(float(state[0]), 4),
                    "state_resources": round(float(state[1]), 4),
                    "capacity": round(float(capacity(state[1])), 4),
                }
            )
        k1 = slope(state)
        k2 = slope(state + step / 2 * k1)
        k3 = slope(state + step / 2 * k2)
        k4 = slope(state + step * k3)
        state = state + step / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        state = np.maximum(state, 0.0)
    return rows


def summarise(rows: List[Dict[str, float]]) -> Dict[str, Any]:
    """Peak population, and the year the state runs out of resources."""
    peak = max(rows, key=lambda r: r["population"])
    collapse = next(
        (
            after["year"]
            for before, after in zip(rows, rows[1:])
            if before["state_resources"] > 0 and after["state_resources"] <= 0
        ),
        None,
    )
    return {
        "peak_population": peak["population"],
        "peak_year": peak["year"],
        "state_collapse_year": collapse,
        "final_population": rows[-1]["population"],
    }
