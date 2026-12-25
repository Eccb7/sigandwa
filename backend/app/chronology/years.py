"""
Calendar year arithmetic.

Years are stored as negative for BC and positive for AD. There is no year 0:
1 BC (-1) is followed directly by AD 1 (1). Plain subtraction is therefore one
year too long whenever an interval crosses that boundary.
"""


def to_linear(year: int) -> int:
    """Map a BC/AD year to a scale without the gap at zero (1 BC -> 0, 2 BC -> -1)."""
    return year + 1 if year < 0 else year


def from_linear(value: int) -> int:
    """Inverse of to_linear."""
    return value - 1 if value <= 0 else value


def years_between(start: int, end: int) -> int:
    """Years from start to end. 457 BC to AD 27 is 483, not 484."""
    return to_linear(end) - to_linear(start)


def add_years(year: int, delta: int) -> int:
    """Shift a year by delta, skipping the non-existent year 0."""
    return from_linear(to_linear(year) + delta)


def format_year(year: int) -> str:
    """-586 -> "586 BC", 70 -> "AD 70"."""
    return f"{-year} BC" if year < 0 else f"AD {year}"
