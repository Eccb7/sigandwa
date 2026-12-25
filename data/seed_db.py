#!/usr/bin/env python3
"""
Load data/curated into the database. Safe to run again after the files change.

Create the tables first: cd backend && alembic upgrade head
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import SessionLocal  # noqa: E402
from app.seeding import seed_all  # noqa: E402


def main() -> None:
    with SessionLocal() as db:
        for kind, count in seed_all(db).items():
            print(f"✓ {kind}: {count}")


if __name__ == "__main__":
    main()
