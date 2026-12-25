"""Shared fixtures: an in-memory database for every test, and an API client on top of it."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  (registers the tables)
from app.config import settings
from app.database import Base, get_db
from app.llm.api import get_model
from app.llm.config import LLMConfig
from app.main import app as api
from app.seeding import seed_all

ADMIN = {"X-Admin-Key": "test-key"}


class NoModel:
    """Stands in for the language model, so that tests do not depend on what is installed."""

    available = False
    config = LLMConfig()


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
    monkeypatch.setitem(api.dependency_overrides, get_db, lambda: db)
    monkeypatch.setitem(api.dependency_overrides, get_model, NoModel)
    monkeypatch.setattr(settings, "ADMIN_API_KEY", "test-key")
    return TestClient(api)
