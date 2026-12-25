"""
The timeline: events, each dated in one or more chronologies.
"""

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session, selectinload

from app.chronology.years import add_years
from app.models.chronology import ChronologyEra, ChronologyEvent, EventType

CHRONOLOGIES = ("ussher", "modern")


class DatedEvent:
    """
    An event with its years taken from the chosen chronology. If that chronology has no date
    for it, the event keeps its main date and chronology says which one that is.
    """

    def __init__(self, event: ChronologyEvent, chronology: str):
        self.event = event
        dates = {date.chronology: date for date in event.dates}
        date = dates.get(chronology) or next(iter(dates.values()), None)
        if date:
            self.chronology = date.chronology
            self.year_start, self.year_end = date.year_start, date.year_end
            self.year_start_min, self.year_start_max = date.year_min, date.year_max
            self.year_end_min = self.year_end_max = None
        else:
            # Added by a user, with a single unattributed date
            self.chronology = None
            for field in ("year_start", "year_end", "year_start_min", "year_start_max",
                          "year_end_min", "year_end_max"):  # fmt: skip
                setattr(self, field, getattr(event, field))

    def __getattr__(self, name: str) -> Any:
        return getattr(self.event, name)

    def overlaps(self, first: int, last: int) -> bool:
        """True if any year the event may have fallen in lies in the range."""
        start = min(y for y in (self.year_start, self.year_start_min) if y is not None)
        ends = (self.year_start, self.year_end, self.year_start_max, self.year_end_max)
        return start <= last and max(y for y in ends if y is not None) >= first


class ChronologyEngine:
    def __init__(self, db: Session, chronology: str = "ussher"):
        if chronology not in CHRONOLOGIES:
            raise ValueError(f"Unknown chronology: {chronology}")
        self.db = db
        self.chronology = chronology

    def events(
        self,
        year_start: Optional[int] = None,
        year_end: Optional[int] = None,
        era: Optional[ChronologyEra] = None,
        event_type: Optional[EventType] = None,
    ) -> List[DatedEvent]:
        """Events in order of date. Filters combine, and either end of the range may be open."""
        query = self.db.query(ChronologyEvent).options(selectinload(ChronologyEvent.dates))
        if era:
            query = query.filter(ChronologyEvent.era == era)
        if event_type:
            query = query.filter(ChronologyEvent.event_type == event_type)
        first = year_start if year_start is not None else -10000
        last = year_end if year_end is not None else 10000
        dated = [DatedEvent(event, self.chronology) for event in query]
        return sorted(
            (event for event in dated if event.overlaps(first, last)),
            key=lambda event: (event.year_start, event.id),
        )

    def event(self, event_id: int) -> Optional[DatedEvent]:
        event = self.db.get(ChronologyEvent, event_id)
        return DatedEvent(event, self.chronology) if event else None

    def contemporaneous(self, event: DatedEvent, window_years: int = 10) -> List[DatedEvent]:
        """Events that began within window_years of this one, leaving it out."""
        first = add_years(event.year_start, -window_years)
        last = add_years(event.year_start, window_years)
        return [
            other
            for other in self.events(first, last)
            if other.id != event.id and first <= other.year_start <= last
        ]

    def add_event(self, **fields: Any) -> ChronologyEvent:
        event = ChronologyEvent(**fields)
        self.db.add(event)
        self.db.commit()
        return event

    def summary(self, year_start: Optional[int] = None, year_end: Optional[int] = None) -> Dict:
        """Counts by era and type, and the years covered."""
        events = self.events(year_start, year_end)
        eras: Dict[str, int] = {}
        types: Dict[str, int] = {}
        for event in events:
            eras[event.era.value] = eras.get(event.era.value, 0) + 1
            types[event.event_type.value] = types.get(event.event_type.value, 0) + 1
        years = [event.year_start for event in events]
        return {
            "total_events": len(events),
            "era_distribution": eras,
            "type_distribution": types,
            "year_range": {
                "start": year_start if year_start is not None else min(years, default=None),
                "end": year_end if year_end is not None else max(years, default=None),
            },
        }
