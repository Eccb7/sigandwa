"""
Load the core data set: events, patterns, prophecies, their links, and world indicators.

Every function can be run again safely: existing rows are left alone. A failure raises
instead of being reported as success.
"""

import importlib.util
from collections import Counter
from types import ModuleType
from typing import Dict

from sqlalchemy.orm import Session

from app.chronology.engine import ChronologyEngine
from app.config import PROJECT_ROOT
from app.models.chronology import ChronologyEra, ChronologyEvent, EventPattern, EventType
from app.models.prophecy import FulfillmentType, ProphecyFulfillment
from app.models.simulation import WorldIndicator
from app.patterns.library import PatternLibrary
from app.prophecy.library import ProphecyLibrary

SEED_DIR = PROJECT_ROOT / "data" / "seed"

# "pattern" tags in the event data that mean the same as one of the core patterns.
# Tags not listed here name ideas that no core pattern covers.
PATTERN_TAGS = {
    "moral_decay_judgment": "moral_decay_judgment",
    "covenant_unfaithfulness_exile": "moral_decay_judgment",
    "covenant_unfaithfulness_judgment": "moral_decay_judgment",
    "persistent_apostasy_exile": "moral_decay_judgment",
    "pride_fall": "pride_fall",
    "pride_humbling": "pride_fall",
    "pride_downfall": "pride_fall",
    "exile_restoration": "exile_restoration",
    "persecution_growth": "persecution_growth",
    "persecution_church_growth": "persecution_growth",
    "unity_fragmentation": "unity_fragmentation",
    "unity_to_fragmentation": "unity_fragmentation",
    "delayed_fulfillment": "delayed_fulfillment",
}
LINK_STRENGTH = 7


def _load(module_name: str) -> ModuleType:
    """Import a data file from data/seed, which is not a package."""
    spec = importlib.util.spec_from_file_location(module_name, SEED_DIR / f"{module_name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _find_event(db: Session, name: str, year: int):
    return (
        db.query(ChronologyEvent)
        .filter(ChronologyEvent.name == name, ChronologyEvent.year_start == year)
        .first()
    )


def seed_events(db: Session) -> int:
    """Add the core timeline. Returns the number of events added."""
    engine = ChronologyEngine(db)
    events = (
        _load("biblical_timeline").BIBLICAL_EVENTS
        + _load("historical_continuation").HISTORICAL_CONTINUATION
    )
    added = 0
    for data in events:
        if _find_event(db, data["name"], data["year_start"]):
            continue
        engine.add_event(
            **{
                **data,
                "era": ChronologyEra[data["era"]],
                "event_type": EventType[data["event_type"]],
            }
        )
        added += 1
    return added


def link_patterns(db: Session) -> int:
    """Link events to core patterns by their tag. Returns the number of links added."""
    library = PatternLibrary(db)
    added = 0
    for event in db.query(ChronologyEvent).all():
        key = PATTERN_TAGS.get((event.extra_data or {}).get("pattern"))
        if key is None:
            continue
        pattern = library.get_pattern_by_name(library.CORE_PATTERNS[key]["name"])
        if pattern is None:
            raise LookupError(f"Core pattern {key} is missing: seed the patterns first")
        if db.get(EventPattern, (event.id, pattern.id)) is None:
            library.match_pattern_to_event(event, pattern, strength=LINK_STRENGTH)
            added += 1
    return added


def link_prophecies(db: Session) -> int:
    """Link the core prophecies to events. Returns the number of links added."""
    library = ProphecyLibrary(db)
    added = 0
    for link in _load("prophecy_links").PROPHECY_LINKS:
        prophecy = library.get_prophecy_by_reference(link["reference"])
        event = _find_event(db, link["event_name"], link["event_year"])
        if prophecy is None or event is None:
            raise LookupError(
                f"Cannot link {link['reference']} to {link['event_name']} "
                f"({link['event_year']}): not in the database"
            )
        exists = (
            db.query(ProphecyFulfillment)
            .filter_by(prophecy_id=prophecy.id, event_id=event.id)
            .first()
        )
        if exists:
            continue
        library.link_fulfillment(
            prophecy=prophecy,
            event=event,
            fulfillment_type=FulfillmentType[link["fulfillment_type"]],
            confidence_score=link["confidence"],
            explanation=link["explanation"],
            elements_fulfilled=link["elements"],
        )
        added += 1
    return added


def seed_indicators(db: Session) -> int:
    """Add world indicators not yet present. Returns the number added."""
    known = {name for (name,) in db.query(WorldIndicator.indicator_name)}
    added = 0
    for data in _load("world_indicators").WORLD_INDICATORS:
        if data["indicator_name"] in known:
            continue
        fields = dict(data)
        scale = {key: fields.pop(key) for key in ("scale_min", "scale_max")}
        db.add(WorldIndicator(**fields, extra_data={**scale, "provenance": "manual_unverified"}))
        added += 1
    db.commit()
    return added


def unmapped_pattern_tags(db: Session) -> Counter:
    """Pattern tags on events that no core pattern covers."""
    tags = ((e.extra_data or {}).get("pattern") for e in db.query(ChronologyEvent))
    return Counter(tag for tag in tags if tag and tag not in PATTERN_TAGS)


def seed_all(db: Session) -> Dict[str, int]:
    """Run every step in order. Returns the number of rows each one added."""
    return {
        "events": seed_events(db),
        "patterns": len(PatternLibrary(db).seed_core_patterns()),
        "pattern_links": link_patterns(db),
        "prophecies": ProphecyLibrary(db).seed_core_prophecies()["seeded"],
        "prophecy_links": link_prophecies(db),
        "indicators": seed_indicators(db),
    }
