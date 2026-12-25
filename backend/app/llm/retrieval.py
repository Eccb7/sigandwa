"""
Find the passages that bear on a question: events, kings, verses and entries of the Annals.
"""

from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app import corpus, curated
from app.chronology.engine import ChronologyEngine
from app.chronology.years import format_year
from app.models.chronology import ChronologyEvent
from app.textmatch import keywords


def find_relevant_events(
    db: Session, question: str, limit: int = 5, min_words: int = 1
) -> List[ChronologyEvent]:
    """Events ranked by relevance, a match in the name counting most."""
    events = ChronologyEngine(db).events()
    documents = [
        {
            "text": " ".join([e.name] * 3 + [e.description or ""] + [s.statement for s in e.event.statements]),
            "event": e.event,
        }
        for e in events
    ]
    found = corpus.TextIndex(documents).search(question, limit, min_words)
    if not found:  # "Is there evidence for the Exodus?" shares only the name of the event
        names = [{"text": document["event"].name, "event": document["event"]} for document in documents]
        found = corpus.TextIndex(names).search(question, limit)
    return [document["event"] for document in found]


def _event_passage(event: ChronologyEvent) -> Dict[str, Any]:
    parts = [event.description] if event.description else []
    names = {"ussher": "Ussher dates it to", "modern": "Modern scholars date it to"}
    for date in sorted(event.dates, key=lambda d: d.chronology, reverse=True):
        text = f"{names[date.chronology]} {format_year(date.year_start)}"
        if date.year_min is not None and date.year_max is not None:
            text += f" (possible range {format_year(date.year_min)} to {format_year(date.year_max)})"
        parts.append(text)
    if not event.dates:
        parts.append(f"Date: {format_year(event.year_start)}")
    for statement in event.statements:
        label = "Evidence outside the Bible" if statement.layer == "evidence" else statement.tradition
        parts.append(f"{label}: {statement.statement}")
    return {
        "kind": "event",
        "id": event.id,
        "title": event.name,
        "text": ". ".join(part.rstrip(".") for part in parts) + ".",
    }


def _king_passages(question: str) -> List[Dict[str, Any]]:
    asked = set(keywords(question))
    found = []
    for king in curated.load_kings():
        names = {word for word in keywords(king["name"]) if len(word) > 2}
        if not names & asked:
            continue
        length = ", ".join(
            f"{king[f'reign_{unit}']} {unit}" for unit in ("years", "months", "days") if king[f"reign_{unit}"]
        )
        found.append(
            {
                "kind": "king",
                "id": None,
                "title": f"{king['name']} of {king['kingdom']}",
                "text": (
                    f"{king['name']} ruled {king['kingdom']} for {length} ({king['reign_ref']}). "
                    f"The Bible's verdict: {king['verdict']}. End: {king['end']} ({king['end_ref']}). "
                    f"Began {format_year(king['ussher_start'])} by Ussher; "
                    f"{format_year(king['modern_start'])} to {format_year(king['modern_end'])} "
                    f"by modern dates."
                ),
            }
        )
    return found[:3]


def find_passages(db: Session, question: str) -> List[Dict[str, Any]]:
    """Numbered passages to answer from, the most direct kinds first."""
    words = len(keywords(question))
    if words == 0:
        return []
    needed = 2 if words >= 3 else 1  # one shared word says little in a long question
    passages = [_event_passage(e) for e in find_relevant_events(db, question, 3, needed)]
    passages += _king_passages(question)
    passages += [
        {"kind": "verse", "id": None, "title": verse["reference"], "text": verse["text"]}
        for verse in corpus.bible_index().search(question, 3, needed)
    ]
    passages += [
        {
            "kind": "annals",
            "id": entry["number"],
            "title": f"Ussher's Annals, entry {entry['number']} ({format_year(entry['year'])})",
            "text": entry["text"][:600],
        }
        for entry in corpus.annals_index().search(question, 2, needed)
    ]
    return [{"number": number, **passage} for number, passage in enumerate(passages, 1)]
