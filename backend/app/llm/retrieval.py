"""
Find the chronology events most relevant to a question.

Kept free of any model import so that it can be used and tested on its own.
"""

from typing import List, Tuple

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.chronology import ChronologyEvent
from app.textmatch import keywords, tokenize


def _forms(word: str) -> List[str]:
    """
    The word plus a shortened stem, so that "crucified" also finds "crucifixion".
    Crude, but predictable; short words are matched exactly.
    """
    return [word, word[:6]] if len(word) >= 7 else [word]


def find_relevant_events(db: Session, question: str, limit: int = 5) -> List[ChronologyEvent]:
    """Rank events by how many of the question's content words they mention."""
    words = keywords(question)
    if not words:
        return []

    columns = (ChronologyEvent.name, ChronologyEvent.description, ChronologyEvent.biblical_source)
    candidates = (
        db.query(ChronologyEvent)
        .filter(or_(*(func.lower(c).contains(_forms(w)[-1], autoescape=True) for w in words for c in columns)))
        .all()
    )

    def score(event: ChronologyEvent) -> Tuple[int, float]:
        """Number of question words mentioned, then how prominently."""
        name = tokenize(event.name)
        body = tokenize(f"{event.description or ''} {event.biblical_source or ''}")
        found, total = 0, 0.0
        for word in words:
            stem = _forms(word)[-1]
            exact_only = stem == word

            def quality(tokens: List[str]) -> float:
                if word in tokens:
                    return 1.0
                if not exact_only and any(t.startswith(stem) for t in tokens):
                    return 0.8
                return 0.0

            # A word in the title says more about the event than one in the body.
            weight = max(3 * quality(name), quality(body))
            found += weight > 0
            total += weight
        return found, total

    ranked = [(score(e), e) for e in candidates]
    ranked = [pair for pair in ranked if pair[0][0] > 0]
    ranked.sort(key=lambda pair: (-pair[0][0], -pair[0][1], pair[1].year_start, pair[1].id))
    return [event for _, event in ranked[:limit]]
