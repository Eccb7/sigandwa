"""
Load data/curated into the database.

The files are the source of truth: running this again brings the curated rows up to date with
them. Events, patterns and links that a user added are left alone. A failure raises instead of
being reported as success.
"""

from typing import Dict

from sqlalchemy.orm import Session

from app import curated
from app.models.chronology import ChronologyEra, ChronologyEvent, EventPattern, EventType, Pattern
from app.models.prophecy import FulfillmentType, ProphecyFulfillment, ProphecyText
from app.models.sources import EventDate, EventStatement, ProphecyInterpretation, Source

# Ussher ends in the early AD 70s. Up to here his dates are the main ones, so that events of
# the Bible are always dated within one chronology.
USSHER_ENDS = 70


def seed_sources(db: Session) -> int:
    rows = {source.key: source for source in db.query(Source)}
    data = curated.load_json("sources")
    for key, fields in data.items():
        source = rows.get(key) or Source(key=key)
        for field in ("title", "author", "year", "kind", "url", "license", "note"):
            setattr(source, field, fields.get(field))
        db.add(source)
    db.flush()
    return len(data)


def _source_ids(db: Session) -> Dict[str, int]:
    return {source.key: source.id for source in db.query(Source)}


def seed_events(db: Session) -> int:
    sources = _source_ids(db)
    by_slug = {e.slug: e for e in db.query(ChronologyEvent).filter(ChronologyEvent.slug.isnot(None))}
    # Rows from before events had slugs are recognised by name.
    unclaimed = {e.name: e for e in db.query(ChronologyEvent).filter(ChronologyEvent.slug.is_(None))}

    data = curated.load_json("timeline")
    for item in data:
        event = by_slug.get(item["slug"]) or unclaimed.get(item["name"]) or ChronologyEvent()
        dates = item["dates"]
        main = dates.get("ussher") or dates["modern"]
        event.slug = item["slug"]
        event.name = item["name"]
        event.description = item["description"]
        event.era = ChronologyEra(item["era"])
        event.event_type = EventType(item["event_type"])
        event.year_start = main["year"]
        event.year_end = main.get("year_end")
        event.year_start_min = main.get("year_min")
        event.year_start_max = main.get("year_max")
        event.year_end_min = event.year_end_max = None
        event.biblical_source = "; ".join(item["bible"]) or None
        event.historical_source = None
        event.extra_data = None

        # Update dates in place: replacing them would break the one-per-chronology rule.
        existing = {date.chronology: date for date in event.dates}
        for chronology, date in dates.items():
            row = existing.pop(chronology, None)
            if row is None:
                row = EventDate(chronology=chronology)
                event.dates.append(row)
            row.year_start = date["year"]
            row.year_end = date.get("year_end")
            row.year_min = date.get("year_min")
            row.year_max = date.get("year_max")
            row.basis = date.get("basis")
            row.annals_entry = date.get("annals_entry")
            row.source_id = sources[date["source"]]
        for stale in existing.values():
            event.dates.remove(stale)

        event.statements = [
            EventStatement(
                layer=layer,
                tradition=entry.get("tradition"),
                statement=entry["statement"],
                citation=entry.get("citation"),
                source_id=sources[entry["source"]] if entry.get("source") else None,
            )
            for layer, entries in (
                ("evidence", item["evidence"]),
                ("interpretation", item["interpretations"]),
            )
            for entry in entries
        ]
        db.add(event)
    db.flush()
    return len(data)


def seed_patterns(db: Session) -> int:
    """Add the patterns and link the events given as instances of them."""
    rows = {pattern.name: pattern for pattern in db.query(Pattern)}
    patterns = {}
    for item in curated.load_json("patterns"):
        pattern = rows.get(item["name"]) or Pattern(name=item["name"])
        pattern.description = item["description"]
        pattern.pattern_type = item["key"]
        pattern.typical_duration_years = None
        pattern.preconditions = item["preconditions"]
        pattern.indicators = None
        pattern.outcomes = item["outcomes"]
        pattern.biblical_basis = item["biblical_basis"]
        db.add(pattern)
        patterns[item["key"]] = pattern
    db.flush()

    events = {event.slug: event for event in db.query(ChronologyEvent)}
    for item in curated.load_json("timeline"):
        for key in item["patterns"]:
            link = (events[item["slug"]].id, patterns[key].id)
            if db.get(EventPattern, link) is None:
                db.add(EventPattern(event_id=link[0], pattern_id=link[1]))
    db.flush()
    return len(patterns)


def seed_prophecies(db: Session) -> int:
    sources = _source_ids(db)
    events = {event.slug: event.id for event in db.query(ChronologyEvent)}
    rows = {prophecy.reference: prophecy for prophecy in db.query(ProphecyText)}
    data = curated.load_json("prophecies")
    for item in data:
        prophecy = rows.get(item["reference"]) or ProphecyText(reference=item["reference"])
        for field in ("text", "prophet", "year_declared", "prophecy_type", "scope", "elements"):
            setattr(prophecy, field, item[field])
        db.add(prophecy)
        db.flush()

        readings = {reading.tradition: reading for reading in prophecy.interpretations}
        for entry in item["interpretations"]:
            reading = readings.get(entry["tradition"]) or ProphecyInterpretation(
                prophecy_id=prophecy.id, tradition=entry["tradition"]
            )
            reading.summary = entry["summary"]
            reading.spans = entry["spans"]
            reading.source_id = sources[entry["source"]]
            db.add(reading)
            db.flush()
            db.query(ProphecyFulfillment).filter_by(interpretation_id=reading.id).delete()
            names = {element["id"]: element["description"] for element in item["elements"]}
            for link in entry["links"]:
                db.add(
                    ProphecyFulfillment(
                        prophecy_id=prophecy.id,
                        event_id=events[link["event"]],
                        interpretation_id=reading.id,
                        fulfillment_type=FulfillmentType(link["status"]),
                        explanation=link.get("note") or names[link["element"]],
                        elements_fulfilled=[link["element"]],
                    )
                )
    db.flush()
    return len(data)


def seed_all(db: Session) -> Dict[str, int]:
    """Load everything in one transaction. Returns the number of curated rows of each kind."""
    counts = {
        "sources": seed_sources(db),
        "events": seed_events(db),
        "patterns": seed_patterns(db),
        "prophecies": seed_prophecies(db),
    }
    db.commit()
    return counts
