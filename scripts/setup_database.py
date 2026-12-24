#!/usr/bin/env python3
"""
Create the tables without Alembic and load the core data set.

Existing data is kept. Pass --reset to DROP every table first.
Prefer `alembic upgrade head` followed by data/seed/seed_db.py: tables made here are not
known to Alembic.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import Base, SessionLocal, engine
from app.models import chronology, prophecy, simulation  # noqa: F401  (registers the tables)
from app.seeding import seed_all


def main() -> None:
    parser = argparse.ArgumentParser(description="Create tables and load the core data set")
    parser.add_argument("--reset", action="store_true", help="drop ALL tables and data first")
    args = parser.parse_args()

    if args.reset:
        Base.metadata.drop_all(bind=engine)
        print("✓ Tables dropped")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables ready")

    with SessionLocal() as db:
        for step, added in seed_all(db).items():
            print(f"✓ {step}: {added} added")


if __name__ == "__main__":
    main()
