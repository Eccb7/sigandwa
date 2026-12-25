"""Loading the curated files into the database."""

from app.models.chronology import ChronologyEra, ChronologyEvent, EventType, Pattern
from app.models.prophecy import ProphecyFulfillment
from app.models.sources import EventDate, EventStatement, ProphecyInterpretation, Source
from app.seeding import seed_all

TABLES = (
    ChronologyEvent, EventDate, EventStatement, Source, Pattern, ProphecyInterpretation, ProphecyFulfillment,
)  # fmt: skip


def counts(db):
    return [db.query(table).count() for table in TABLES]


def test_seeding_twice_changes_nothing(db):
    seed_all(db)
    first = counts(db)
    assert min(first) > 0
    seed_all(db)
    assert counts(db) == first


def test_rows_from_older_versions_are_adopted_and_users_rows_kept(db):
    fields = {"era": ChronologyEra.EXILE, "event_type": EventType.MILITARY}
    old = ChronologyEvent(name="Fall of Jerusalem", year_start=-586, extra_data={"a": 1}, **fields)
    mine = ChronologyEvent(name="My own event", year_start=-500, **fields)
    db.add_all([old, mine])
    db.commit()
    seed_all(db)
    assert db.query(ChronologyEvent).filter_by(name="Fall of Jerusalem").one() is old
    assert old.slug == "fall-of-jerusalem" and old.year_start == -588
    assert mine.year_start == -500 and mine.slug is None


def test_edits_to_curated_rows_are_put_right(seeded):
    event = seeded.query(ChronologyEvent).filter_by(slug="the-exodus").one()
    event.dates[0].year_start = -1
    event.name = "Wrong"
    seeded.commit()
    seed_all(seeded)
    assert event.name == "The Exodus"
    assert {d.chronology: d.year_start for d in event.dates} == {"ussher": -1491, "modern": -1446}
