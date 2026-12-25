"""The timeline."""

from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import corpus
from app.api.security import require_admin
from app.chronology.engine import ChronologyEngine, DatedEvent
from app.database import get_db
from app.models.chronology import ChronologyEra, EventType
from app.models.prophecy import ProphecyFulfillment
from app.models.sources import Source
from app.schemas.chronology import (
    DateResponse,
    EventCreate,
    EventDetailResponse,
    EventResponse,
    SourceResponse,
    TimelineSummaryResponse,
)

router = APIRouter()

VERSES_SHOWN = 40


def get_engine(
    chronology: Literal["ussher", "modern"] = Query(
        "ussher", description="Which dates to use. Events it does not date keep their main date"
    ),
    db: Session = Depends(get_db),
) -> ChronologyEngine:
    return ChronologyEngine(db, chronology)


def _find(engine: ChronologyEngine, event_id: int) -> DatedEvent:
    event = engine.event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.get("/events", response_model=List[EventResponse])
def get_events(
    year_start: Optional[int] = Query(None, description="Negative for BC"),
    year_end: Optional[int] = Query(None, description="Negative for BC"),
    era: Optional[ChronologyEra] = None,
    event_type: Optional[EventType] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    engine: ChronologyEngine = Depends(get_engine),
):
    """Events in order of date. An event of uncertain date matches any year it may fall in."""
    return engine.events(year_start, year_end, era, event_type)[offset : offset + limit]


@router.get("/events/{event_id}", response_model=EventDetailResponse)
def get_event(event_id: int, engine: ChronologyEngine = Depends(get_engine)):
    """One event: its date in each chronology, the Bible text, interpretations and evidence."""
    event = _find(engine, event_id)
    dates = []
    for row in sorted(event.dates, key=lambda d: d.chronology, reverse=True):
        date = DateResponse.model_validate(row)
        entry = corpus.annals_entry(row.annals_entry) if row.annals_entry else None
        date.annals_text = entry and entry["text"]
        dates.append(date)
    links = (
        engine.db.query(ProphecyFulfillment)
        .filter_by(event_id=event_id)
        .order_by(ProphecyFulfillment.id)
    )
    return EventDetailResponse(
        **EventResponse.model_validate(event).model_dump(),
        dates=dates,
        text=_passages(event.biblical_source),
        interpretations=[s for s in event.statements if s.layer == "interpretation"],
        evidence=[s for s in event.statements if s.layer == "evidence"],
        prophecies=[
            {
                "prophecy_id": link.prophecy_id,
                "reference": link.prophecy.reference,
                "tradition": link.interpretation.tradition if link.interpretation else None,
                "status": link.fulfillment_type.value,
                "explanation": link.explanation,
            }
            for link in links
        ],
    )


def _passages(references: Optional[str]) -> List[dict]:
    """Quote each reference. Users may type anything, so skip what is not a passage."""
    found = []
    for reference in (references or "").split(";"):
        try:
            found.append(corpus.passage(reference.strip(), limit=VERSES_SHOWN))
        except ValueError:
            continue
    return found


@router.post(
    "/events",
    response_model=EventResponse,
    status_code=201,
    dependencies=[Depends(require_admin)],
)
def create_event(event: EventCreate, db: Session = Depends(get_db)):
    """Add an event. Requires the X-Admin-Key header."""
    engine = ChronologyEngine(db)
    return engine.event(engine.add_event(**event.model_dump()).id)


@router.get("/events/{event_id}/contemporaneous", response_model=List[EventResponse])
def get_contemporaneous_events(
    event_id: int,
    window_years: int = Query(10, ge=0, le=1000),
    engine: ChronologyEngine = Depends(get_engine),
):
    """Events that began within window_years of this one."""
    return engine.contemporaneous(_find(engine, event_id), window_years)


@router.get("/summary", response_model=TimelineSummaryResponse)
def get_timeline_summary(
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    engine: ChronologyEngine = Depends(get_engine),
):
    """Counts by era and type."""
    return engine.summary(start_year, end_year)


@router.get("/sources", response_model=List[SourceResponse])
def get_sources(db: Session = Depends(get_db)):
    """Every source the timeline rests on."""
    return db.query(Source).order_by(Source.kind, Source.title).all()
