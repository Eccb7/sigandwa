"""The core data set loads completely and its links make sense."""

import pytest

from app.models.chronology import ChronologyEvent, EventPattern
from app.models.prophecy import FulfillmentType, ProphecyFulfillment
from app.models.simulation import WorldIndicator
from app.patterns.library import PatternLibrary
from app.prophecy.library import ProphecyLibrary
from app.seeding import link_prophecies, seed_all
from app.simulation.indicator_map import PRECONDITION_INDICATORS


def test_seeding_is_complete_and_repeatable(db):
    added = seed_all(db)
    assert added == {
        "events": 96,
        "patterns": 6,
        "pattern_links": 13,
        "prophecies": 6,
        "prophecy_links": 12,
        "indicators": 25,
    }
    assert set(seed_all(db).values()) == {0}


def test_indicators_are_the_ones_the_engine_knows(seeded):
    names = {name for (name,) in seeded.query(WorldIndicator.indicator_name)}
    used = {name for names in PRECONDITION_INDICATORS.values() for name in names}
    assert used <= names
    preconditions = {c for p in PatternLibrary.CORE_PATTERNS.values() for c in p["preconditions"]}
    assert preconditions == set(PRECONDITION_INDICATORS)


def test_seeded_events_keep_their_extra_data(seeded):
    flood = seeded.query(ChronologyEvent).filter_by(name="The Flood").one()
    assert flood.extra_data["survivors"] == 8


def test_no_fulfillment_precedes_its_prophecy(seeded):
    links = seeded.query(ProphecyFulfillment).all()
    assert links
    for link in links:
        assert link.event.year_start >= link.prophecy.year_declared, link.explanation


def test_daniel_9_points_to_the_roman_destruction(seeded):
    daniel_9 = ProphecyLibrary(seeded).get_prophecy_by_reference("Daniel 9:24-27")
    destroyed = [f.event for f in daniel_9.fulfillments if "city_destroyed" in f.elements_fulfilled]
    assert [(e.name, e.year_start) for e in destroyed] == [("Destruction of Jerusalem by Rome", 70)]


def test_linking_an_earlier_event_is_refused(client, seeded):
    library = ProphecyLibrary(seeded)
    daniel_9 = library.get_prophecy_by_reference("Daniel 9:24-27")
    babylonian = seeded.query(ChronologyEvent).filter_by(name="Fall of Jerusalem").one()

    with pytest.raises(ValueError, match="earlier than"):
        library.link_fulfillment(daniel_9, babylonian, FulfillmentType.COMPLETE, 0.9, "wrong")

    response = client.post(
        f"/api/v1/prophecies/{daniel_9.id}/link/{babylonian.id}",
        params={"fulfillment_type": "complete", "confidence_score": 0.9, "explanation": "wrong"},
    )
    assert response.status_code == 400


def test_missing_event_is_an_error_not_a_silent_skip(seeded):
    seeded.query(ProphecyFulfillment).delete()
    seeded.query(ChronologyEvent).filter_by(name="Decree of Cyrus").one().name = "Renamed"
    seeded.commit()
    with pytest.raises(LookupError, match="Decree of Cyrus"):
        link_prophecies(seeded)


def test_graph_links_match_the_database(client, seeded):
    links = client.get("/api/v1/graph/links").json()
    assert len(links["pattern_links"]) == seeded.query(EventPattern).count() == 13
    assert len(links["prophecy_links"]) == 12


def test_prophecy_and_pattern_endpoints(client, seeded):
    for prophecy in client.get("/api/v1/prophecies/").json():
        for part in ("fulfillments", "timeline"):
            assert client.get(f"/api/v1/prophecies/{prophecy['id']}/{part}").status_code == 200
    for pattern in client.get("/api/v1/patterns/").json():
        assert client.get(f"/api/v1/patterns/{pattern['id']}/analysis").status_code == 200
