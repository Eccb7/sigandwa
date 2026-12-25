"""
The two reference texts, the King James Version and Ussher's Annals: lookup and search.

They never change while the program runs, so they are read once from data/sources and kept in
memory.
"""

import math
import re
from array import array
from collections import Counter, defaultdict
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

from app import curated
from app.textmatch import keywords, tokenize


def _stem(word: str) -> str:
    """Treat "kings" and "king", or "Babylonian" and "Babylon", as one word."""
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    for ending in ("ian", "ia"):
        if word.endswith(ending) and len(word) - len(ending) >= 4:
            return word[: -len(ending)]
    return word


class TextIndex:
    """Full-text search ranked by BM25, which favours rare words and short passages."""

    def __init__(self, documents: List[Dict[str, Any]]):
        self.documents = documents
        self._ids: Dict[str, array] = defaultdict(lambda: array("I"))
        self._counts: Dict[str, array] = defaultdict(lambda: array("H"))
        self._lengths = array("I")
        for number, document in enumerate(documents):
            words = Counter(map(_stem, tokenize(document["text"])))
            self._lengths.append(sum(words.values()))
            for word, count in words.items():
                self._ids[word].append(number)
                self._counts[word].append(count)
        self._average = sum(self._lengths) / max(1, len(documents))

    def search(self, query: str, limit: int = 20, min_words: int = 1) -> List[Dict[str, Any]]:
        """
        Best matches first. min_words sets how many different query words must appear. A passage
        with more of them beats one that repeats a single word.
        """
        scores: Dict[int, float] = defaultdict(float)
        found: Counter = Counter()
        words = list(dict.fromkeys(map(_stem, keywords(query))))
        for word in words:
            ids = self._ids.get(word)
            if not ids:
                continue
            rarity = math.log(1 + (len(self.documents) - len(ids) + 0.5) / (len(ids) + 0.5))
            for number, count in zip(ids, self._counts[word]):
                length = 1.2 * (0.25 + 0.75 * self._lengths[number] / self._average)
                scores[number] += rarity * count * 2.2 / (count + length)
                found[number] += 1
        ranked = sorted(
            (n for n in scores if found[n] >= min_words), key=lambda n: (-scores[n] * found[n] / len(words), n)
        )
        return [self.documents[n] for n in ranked[:limit]]


@lru_cache(maxsize=1)
def _verses() -> Tuple[List[Dict[str, Any]], Dict[Tuple[str, int], List[Dict[str, Any]]]]:
    verses, chapters = [], defaultdict(list)
    for verse in curated.iter_verses():
        verse["reference"] = f"{verse['book']} {verse['chapter']}:{verse['verse']}"
        verses.append(verse)
        chapters[verse["book"], verse["chapter"]].append(verse)
    return verses, dict(chapters)


@lru_cache(maxsize=1)
def _annals() -> List[Dict[str, Any]]:
    return list(curated.iter_annals())


@lru_cache(maxsize=1)
def _annals_by_number() -> Dict[int, Dict[str, Any]]:
    return {entry["number"]: entry for entry in _annals()}


@lru_cache(maxsize=1)
def bible_index() -> TextIndex:
    return TextIndex(_verses()[0])


@lru_cache(maxsize=1)
def annals_index() -> TextIndex:
    return TextIndex(_annals())


REFERENCE = re.compile(
    r"^\s*(?P<book>(?:[123] )?[A-Za-z][A-Za-z ]*?) (?P<chapter>\d+)(?::(?P<verse>\d+))?"
    r"(?:-(?:(?P<end_chapter>\d+):)?(?P<end>\d+))?\s*$"
)
BOOK_NAMES = {"psalm": "Psalms", "song of songs": "Song of Solomon", "revelations": "Revelation"}


def parse_reference(reference: str) -> Tuple[str, Tuple[int, int], Tuple[int, int]]:
    """
    "Isaiah 44:28-45:1" -> ("Isaiah", (44, 28), (45, 1)). Handles "Genesis 3", "Genesis 6-9",
    "Genesis 12:1-3" and ranges across chapters. Raises ValueError if it is not a passage.
    """
    match = REFERENCE.match(reference)
    books = {book.lower(): book for book, _ in _verses()[1]}
    name = match and match["book"].lower()
    book = match and books.get(BOOK_NAMES.get(name, name).lower())
    if not book:
        raise ValueError(f"Not a Bible reference: {reference}")
    chapter, verse = int(match["chapter"]), match["verse"]
    start = (chapter, int(verse or 1))
    if match["end"] is None:
        end = (chapter, int(verse) if verse else 999)
    elif match["end_chapter"]:
        end = (int(match["end_chapter"]), int(match["end"]))
    elif verse:
        end = (chapter, int(match["end"]))
    else:
        end = (int(match["end"]), 999)
    if (book, chapter) not in _verses()[1] or end < start:
        raise ValueError(f"No such passage: {reference}")
    return book, start, end


def passage(reference: str, limit: Optional[int] = None) -> Dict[str, Any]:
    """The verses of a passage. With a limit, truncated says whether some were left out."""
    book, start, end = parse_reference(reference)
    verses = [
        {"chapter": v["chapter"], "verse": v["verse"], "text": v["text"]}
        for chapter in range(start[0], end[0] + 1)
        for v in _verses()[1].get((book, chapter), [])
        if start <= (v["chapter"], v["verse"]) <= end
    ]
    if not verses:
        raise ValueError(f"No such passage: {reference}")
    return {
        "reference": reference,
        "total_verses": len(verses),
        "verses": verses[:limit],
        "truncated": limit is not None and len(verses) > limit,
    }


def annals_entry(number: int) -> Optional[Dict[str, Any]]:
    return _annals_by_number().get(number)


def annals(year_from: int, year_to: int, query: str = "", limit: int = 50, offset: int = 0) -> Dict[str, Any]:
    """Annals entries in a range of years: in order, or best match first with a query."""
    entries = annals_index().search(query, limit=len(_annals())) if query else _annals()
    matches = [entry for entry in entries if year_from <= entry["year"] <= year_to]
    return {"total": len(matches), "entries": matches[offset : offset + limit]}
