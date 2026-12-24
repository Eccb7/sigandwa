#!/usr/bin/env python3
"""
Load the core data set into the database. Safe to run more than once.

Create the tables first: cd backend && alembic upgrade head
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "backend"))

from app.database import SessionLocal
from app.seeding import seed_all, unmapped_pattern_tags


def main() -> None:
    with SessionLocal() as db:
        for step, added in seed_all(db).items():
            print(f"✓ {step}: {added} added")
        unmapped = unmapped_pattern_tags(db)
    if unmapped:
        print(f"Note: {len(unmapped)} event tags match none of the core patterns")


if __name__ == "__main__":
    main()
