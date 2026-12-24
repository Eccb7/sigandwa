"""Year arithmetic, range queries and the event endpoints."""

import pytest

from app.chronology.engine import ChronologyEngine
from app.chronology.years import add_years, years_between
from app.models.chronology import ChronologyEra, EventType


@pytest.mark.parametrize(
    "start, end, expected",
    [(-457, 27, 483), (-457, 34, 490), (-1, 1, 1), (-586, -516, 70), (538, 1798, 1260), (27, -457, -483)],
)
def test_years_between_skips_year_zero(start, end, expected):
    assert years_between(start, end) == expected


def test_add_years_never_lands_on_zero():
    assert add_years(-1, 1) == 1
    assert add_years(1, -1) == -1
    assert add_years(-457, 483) == 27


def add(engine, name, start, **kwargs):
    return engine.add_event(
        name=name, year_start=start, era=ChronologyEra.MODERN, event_type=EventType.POLITICAL, **kwargs
    )


def test_range_returns_only_overlapping_events(db):
    engine = ChronologyEngine(db)
    add(engine, "long before", -4004)
    add(engine, "ends inside", 1895, year_end=1902)
    add(engine, "spans", 1800, year_end=2000)
    add(engine, "inside", 1917)
    add(engine, "after", 1991)

    names = [e.name for e in engine.get_events_in_range(1900, 1950)]
    assert names == ["spans", "ends inside", "inside"]


def test_uncertain_dates_widen_the_match(db):
    engine = ChronologyEngine(db)
    add(engine, "uncertain", 100, year_start_min=90, year_start_max=110)

    assert len(engine.get_events_in_range(105, 120)) == 1
    assert engine.get_events_in_range(105, 120, include_uncertain=False) == []


def test_event_by_year_respects_tolerance(db):
    engine = ChronologyEngine(db)
    add(engine, "target", 1000)
    add(engine, "later", 1500)

    assert [e.name for e in engine.get_event_by_year(1000)] == ["target"]
    assert [e.name for e in engine.get_event_by_year(1003, tolerance=5)] == ["target"]
    assert engine.get_event_by_year(1010, tolerance=5) == []


def test_created_event_keeps_all_fields(client):
    event = {
        "name": "Test",
        "year_start": -100,
        "year_end": -90,
        "year_end_min": -92,
        "year_end_max": -88,
        "era": "exile",
        "event_type": "religious",
        "extra_data": {"key": "value"},
    }
    created = client.post("/api/v1/chronology/events", json=event).json()
    assert event.items() <= created.items()


def test_year_zero_is_rejected(client):
    event = {"name": "x", "year_start": 0, "era": "exile", "event_type": "religious"}
    assert client.post("/api/v1/chronology/events", json=event).status_code == 422


def test_event_filters_combine_and_page(client, seeded):
    url = "/api/v1/chronology/events"
    events = client.get(url, params={"year_start": 1, "year_end": 100, "limit": 1000}).json()
    assert events and all(1 <= e["year_start"] <= 100 for e in events)

    military = client.get(url, params={"era": "EXILE", "event_type": "MILITARY"}).json()
    assert military and all((e["era"], e["event_type"]) == ("exile", "military") for e in military)

    everything = client.get(url, params={"limit": 1000}).json()
    assert everything[0]["name"] == "Creation"
    assert client.get(url, params={"limit": 10, "offset": 10}).json() == everything[10:20]
