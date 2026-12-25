"""Prophecies, and how different traditions read them."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import corpus
from app.database import get_db
from app.models.prophecy import ProphecyFulfillment, ProphecyText
from app.schemas.chronology import SourceResponse

router = APIRouter()


def _link(link: ProphecyFulfillment) -> dict:
    return {
        "elements": link.elements_fulfilled or [],
        "event_id": link.event_id,
        "event_name": link.event.name,
        "event_year": link.event.year_start,
        "status": link.fulfillment_type.value,
        "explanation": link.explanation,
    }


def _describe(prophecy: ProphecyText) -> dict:
    return {
        "id": prophecy.id,
        "reference": prophecy.reference,
        "summary": prophecy.text,
        "prophet": prophecy.prophet,
        "year_declared": prophecy.year_declared,
        "prophecy_type": prophecy.prophecy_type,
        "scope": prophecy.scope,
        "elements": prophecy.elements or [],
        "interpretations": [
            {
                "tradition": reading.tradition,
                "summary": reading.summary,
                "source": SourceResponse.model_validate(reading.source),
                "spans": reading.spans,
                "links": [_link(link) for link in sorted(reading.links, key=lambda x: x.id)],
            }
            for reading in sorted(prophecy.interpretations, key=lambda x: x.id)
        ],
    }


@router.get("/")
def list_prophecies(db: Session = Depends(get_db)):
    """Every prophecy with each tradition's reading of it."""
    return [_describe(p) for p in db.query(ProphecyText).order_by(ProphecyText.id)]


@router.get("/{prophecy_id}")
def get_prophecy(prophecy_id: int, db: Session = Depends(get_db)):
    """One prophecy, with the passage quoted."""
    prophecy = db.get(ProphecyText, prophecy_id)
    if not prophecy:
        raise HTTPException(status_code=404, detail="Prophecy not found")
    try:
        passage = corpus.passage(prophecy.reference)
    except ValueError:
        passage = None
    return {**_describe(prophecy), "passage": passage}
