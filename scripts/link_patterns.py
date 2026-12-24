#!/usr/bin/env python3
"""Link events to the core patterns. Safe to run more than once."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import SessionLocal
from app.seeding import link_patterns

if __name__ == "__main__":
    with SessionLocal() as db:
        print(f"✓ Added {link_patterns(db)} pattern links")
