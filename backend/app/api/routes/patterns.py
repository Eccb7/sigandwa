"""Recurring patterns proposed from the Bible, held as hypotheses."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import curated
from app.database import get_db
from app.models.chronology import Pattern

router = APIRouter()


def _describe(pattern: Pattern) -> dict:
    tests = {item["key"]: item["test"] for item in curated.load_json("patterns")}
    return {
        "id": pattern.id,
        "key": pattern.pattern_type,
        "name": pattern.name,
        "description": pattern.description,
        "preconditions": pattern.preconditions or [],
        "outcomes": pattern.outcomes or [],
        "biblical_basis": pattern.biblical_basis,
        # Which result of /cliodynamics/results tests this pattern, if any
        "test": tests.get(pattern.pattern_type),
        "examples": [
            {"event_id": e.id, "name": e.name, "year_start": e.year_start, "year_end": e.year_end}
            for e in sorted(pattern.events, key=lambda e: e.year_start)
        ],
    }


@router.get("/")
def get_patterns(db: Session = Depends(get_db)):
    """
    Every pattern with its examples. The examples were chosen because they fit, so they
    illustrate a pattern and do not prove it.
    """
    return [_describe(pattern) for pattern in db.query(Pattern).order_by(Pattern.id)]


@router.get("/{pattern_id}")
def get_pattern(pattern_id: int, db: Session = Depends(get_db)):
    pattern = db.get(Pattern, pattern_id)
    if not pattern:
        raise HTTPException(status_code=404, detail="Pattern not found")
    return _describe(pattern)
