"""Year arithmetic and range queries."""

import pytest

from app.chronology.engine import ChronologyEngine
from app.chronology.years import add_years, format_year, years_between
from app.models.chronology import ChronologyEra, EventType


@pytest.mark.parametrize(
    "start, end, expected", [(-457, 27, 483), (-1, 1, 1), (-10, -5, 5), (10, 5, -5), (1, -1, -1)]
)
def test_years_between_skips_year_zero(start, end, expected):
    assert years_between(start, end) == expected


def test_add_years_never_lands_on_zero():
    assert add_years(-1, 1) == 1
    assert add_years(1, -1) == -1
    assert add_years(-457, 483) == 27


def test_format_year():
    assert (format_year(-586), format_year(70)) == ("586 BC", "AD 70")


def add(db, name, year, **fields):
    return ChronologyEngine(db).add_event(
        name=name, year_start=year, era=ChronologyEra.EXILE, event_type=EventType.MILITARY, **fields
    )


def names(events):
    return [event.name for event in events]


def test_ranges_match_overlapping_and_uncertain_events(db):
    add(db, "before", -700)
    add(db, "long", -650, year_end=-550)
    add(db, "inside", -600)
    add(db, "uncertain", -500, year_start_min=-610, year_start_max=-400)
    add(db, "after", -300)
    engine = ChronologyEngine(db)
    assert names(engine.events(-605, -595)) == ["long", "inside", "uncertain"]
    assert names(engine.events(year_end=-650)) == ["before", "long"]
    assert names(engine.events(-450)) == ["uncertain", "after"]


def test_contemporaneous_events_cross_the_year_boundary(db):
    event = add(db, "first", -2)
    add(db, "near", 2)
    add(db, "far", 9)
    engine = ChronologyEngine(db)
    assert names(engine.contemporaneous(engine.event(event.id), 3)) == ["near"]
    assert names(engine.contemporaneous(engine.event(event.id), 2)) == []
