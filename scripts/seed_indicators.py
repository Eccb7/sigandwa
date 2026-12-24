#!/usr/bin/env python3
"""Add the current world indicators. Safe to run more than once."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import SessionLocal
from app.seeding import seed_indicators

if __name__ == "__main__":
    with SessionLocal() as db:
        print(f"✓ Added {seed_indicators(db)} indicators")
