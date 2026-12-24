"""Shared fixtures: a fresh in-memory database for every test."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.seeding import seed_all


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(bind=engine)
    with sessionmaker(bind=engine, autoflush=False)() as session:
        yield session
    engine.dispose()


@pytest.fixture
def seeded(db):
    """Database holding the real core data set."""
    seed_all(db)
    return db


@pytest.fixture
def client(db, monkeypatch):
    """API client using the same database as the db and seeded fixtures."""
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: db)
    return TestClient(app)
