"""
Read the data files under data/. The files are the source of truth: the database is loaded
from them, and the tests in app/cliodynamics read them directly.
"""

import csv
import gzip
import json
from functools import lru_cache
from typing import Any, Dict, Iterator, List, Optional

from app.config import PROJECT_ROOT

DATA_DIR = PROJECT_ROOT / "data"
CURATED_DIR = DATA_DIR / "curated"
SOURCES_DIR = DATA_DIR / "sources"
RESULTS_DIR = DATA_DIR / "results"


def load_json(name: str) -> Any:
    return json.loads((CURATED_DIR / f"{name}.json").read_text(encoding="utf-8"))


def _number(value: str) -> Optional[int]:
    return int(value) if value else None


def load_kings() -> List[Dict[str, Any]]:
    """Reigns of Israel and Judah as coded in data/curated/kings.csv."""
    numbers = (
        "order", "reign_years", "reign_months", "reign_days",
        "ussher_start", "annals_entry", "modern_start", "modern_end",
    )  # fmt: skip
    with open(CURATED_DIR / "kings.csv", encoding="utf-8", newline="") as file:
        rows = [dict(row) for row in csv.DictReader(file)]
    for row in rows:
        for field in numbers:
            row[field] = _number(row[field])
        for field in ("verdict_ref", "defeat_ref", "attested_by", "note"):
            row[field] = row[field] or None
        row["defeat"] = row["defeat"] == "yes"
    return rows


def load_judges() -> List[Dict[str, Any]]:
    """Years of oppression and peace in the book of Judges."""
    with open(CURATED_DIR / "judges.csv", encoding="utf-8", newline="") as file:
        rows = [{key: value or None for key, value in row.items()} for row in csv.DictReader(file)]
    for row in rows:
        for field in ("order", "oppression_years", "peace_years"):
            row[field] = _number(row[field])
    return rows


def iter_verses() -> Iterator[Dict[str, Any]]:
    """The King James Version, verse by verse."""
    with gzip.open(SOURCES_DIR / "kjv.tsv.gz", "rt", encoding="utf-8") as file:
        for line in file:
            book, chapter, verse, text = line.rstrip("\n").split("\t", 3)
            yield {"book": book, "chapter": int(chapter), "verse": int(verse), "text": text}


def iter_annals() -> Iterator[Dict[str, Any]]:
    """Ussher's Annals, entry by entry, as parsed by data/tools/build_annals.py."""
    with gzip.open(SOURCES_DIR / "annals.jsonl.gz", "rt", encoding="utf-8") as file:
        for line in file:
            yield json.loads(line)


@lru_cache(maxsize=1)
def indicator_rows() -> List[Dict[str, Any]]:
    """Country-year measurements downloaded by data/tools/fetch_sources.py."""
    with gzip.open(SOURCES_DIR / "indicators.csv.gz", "rt", encoding="utf-8", newline="") as file:
        return [
            {**row, "year": int(row["year"]), "value": float(row["value"])}
            for row in csv.DictReader(file)
        ]
