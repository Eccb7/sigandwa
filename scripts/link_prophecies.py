#!/usr/bin/env python3
"""Link the core prophecies to events. Safe to run more than once."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import SessionLocal
from app.seeding import link_prophecies

if __name__ == "__main__":
    with SessionLocal() as db:
        print(f"✓ Added {link_prophecies(db)} prophecy links")
