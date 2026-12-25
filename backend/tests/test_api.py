"""The HTTP API, on the real data."""

import json
import subprocess
import sys

import pytest

from app.config import BACKEND_DIR, settings
from app.llm.api import get_model
from app.main import app as api
from tests.conftest import ADMIN

EVENT = {"name": "Test", "year_start": -1000, "era": "UNITED_MONARCHY", "event_type": "religious"}


def get(client, path, **params):
    response = client.get(f"/api/v1{path}", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def event_id(client, name):
    return next(e["id"] for e in get(client, "/chronology/events", limit=1000) if e["name"] == name)


def test_every_page_of_the_api_answers(client, seeded):
    pages = [
        route.path
        for route in api.routes
        if "GET" in getattr(route, "methods", []) and "{" not in route.path
        and route.path not in ("/openapi.json", "/docs/oauth2-redirect")
    ]  # fmt: skip
    needed = {"reference": "Genesis 1", "q": "Noah", "event1_id": 1, "event2_id": 1}
    for page in pages:
        assert client.get(page, params=needed).status_code == 200, page


def test_chronology_can_be_chosen(client, seeded):
    def years(chronology):
        events = get(client, "/chronology/events", chronology=chronology, limit=1000)
        assert [e["year_start"] for e in events] == sorted(e["year_start"] for e in events)
        return {e["name"]: (e["year_start"], e["chronology"]) for e in events}

    ussher, modern = years("ussher"), years("modern")
    assert ussher["Fall of Jerusalem"] == (-588, "ussher")
    assert modern["Fall of Jerusalem"] == (-586, "modern")
    assert modern["The Flood"] == (-2349, "ussher")  # no modern date to give
    assert ussher["World War I"] == (1914, "modern")
    assert len(ussher) == len(modern)
    assert client.get("/api/v1/chronology/events", params={"chronology": "x"}).status_code == 422


def test_range_uses_the_chosen_dates(client, seeded):
    def names(chronology):
        found = get(client, "/chronology/events", year_start=-588, year_end=-588, chronology=chronology)
        return {event["name"] for event in found}

    assert "Fall of Jerusalem" in names("ussher")
    assert "Fall of Jerusalem" not in names("modern")


def test_event_detail_keeps_the_layers_apart(client, seeded):
    event = get(client, f"/chronology/events/{event_id(client, 'Fall of Jerusalem')}")
    assert event["text"][0]["reference"] == "2 Kings 25"
    assert event["text"][0]["verses"][0]["text"].startswith("And it came to pass")
    assert "arrowheads" in event["evidence"][0]["statement"]
    assert event["interpretations"][0]["tradition"] == "Biblical authors"
    ussher, modern = event["dates"]
    assert ussher["annals_entry"] == 846 and ussher["annals_text"]
    assert modern["source"]["author"] == "Edwin R. Thiele"
    assert {p["reference"] for p in event["prophecies"]} == {"Jeremiah 25:8-14"}
    assert client.get("/api/v1/chronology/events/99999").status_code == 404


def test_creating_an_event(client):
    path = "/api/v1/chronology/events"
    assert client.post(path, json=EVENT).status_code == 401
    created = client.post(path, json=EVENT, headers=ADMIN)
    assert created.status_code == 201
    detail = get(client, f"/chronology/events/{created.json()['id']}")
    assert detail["year_start"] == -1000 and detail["chronology"] is None and detail["dates"] == []
    assert client.post(path, json={**EVENT, "year_start": 0}, headers=ADMIN).status_code == 422


def test_writing_is_off_without_a_configured_key(client, monkeypatch):
    monkeypatch.setattr(settings, "ADMIN_API_KEY", None)
    for path in ("/chronology/events", "/graph/neo4j/export"):
        assert client.post(f"/api/v1{path}", json=EVENT, headers=ADMIN).status_code == 403


def test_prophecies_name_the_tradition_and_source(client, seeded):
    prophecies = get(client, "/prophecies/")
    daniel = next(p for p in prophecies if p["reference"] == "Daniel 9:24-27")
    assert {r["tradition"] for r in daniel["interpretations"]} == {
        "Ussher", "Historicist", "Dispensational", "Critical scholarship",
    }  # fmt: skip
    assert all(r["source"]["title"] for p in prophecies for r in p["interpretations"])
    assert "Seventy weeks" in get(client, f"/prophecies/{daniel['id']}")["passage"]["verses"][0]["text"]


def test_patterns_have_examples_from_the_timeline(client, seeded):
    patterns = {p["key"]: p for p in get(client, "/patterns/")}
    assert len(patterns["moral_decay_judgment"]["examples"]) == 5
    assert patterns["moral_decay_judgment"]["test"] == "kings"
    assert patterns["pride_fall"]["test"] is None


def test_graph_connects_events_without_neo4j(client, seeded):
    stats = get(client, "/graph/stats")
    links = get(client, "/graph/links")
    assert stats["links"] == len(links) > 0
    first, last = (event_id(client, name) for name in ("Fall of Babylon", "The Flood"))
    path = get(client, "/graph/path", event1_id=first, event2_id=last)
    assert path[0]["id"] == first and path[-1]["id"] == last
    lonely = event_id(client, "Birth of Moses")
    missing = client.get("/api/v1/graph/path", params={"event1_id": first, "event2_id": lonely})
    assert missing.status_code == 404
    shared = {row["name"]: row["prophecies"] for row in get(client, "/graph/shared-events")}
    assert "Daniel 7:1-28" in shared["Alexander the Great Conquers Persia"]


def test_neo4j_being_down_is_reported(client, seeded, monkeypatch):
    from neo4j import GraphDatabase

    from app.graph import neo4j_export

    driver = GraphDatabase.driver("bolt://localhost:1", auth=("a", "b"))
    monkeypatch.setattr(neo4j_export, "get_driver", lambda: driver)
    assert client.post("/api/v1/graph/neo4j/export", headers=ADMIN).status_code == 503


def test_country_data(client):
    kenya = {s["indicator"]: s for s in get(client, "/cliodynamics/countries/ken")}
    years = [point["year"] for point in kenya["population"]["values"]]
    assert years == sorted(years) and kenya["population"]["publisher"] == "World Bank"
    assert client.get("/api/v1/cliodynamics/countries/XXX").status_code == 404


def ask(client, question, **extra):
    response = client.post("/api/v1/llm/chat", json={"message": question, **extra})
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.parametrize(
    "question, title",
    [
        ("When did Jerusalem fall to Babylon?", "Fall of Jerusalem"),
        ("When was the temple destroyed by Rome?", "Destruction of Jerusalem by Rome"),
        ("Tell me about the Exodus", "The Exodus"),
        ("How long did Manasseh reign?", "Manasseh of Judah"),
        ("Who was Hezekiah?", "Hezekiah of Judah"),
    ],
)
def test_chat_finds_the_right_passage(client, seeded, question, title):
    reply = ask(client, question)
    assert title in [passage["title"] for passage in reply["passages"]]
    assert reply["written_by"] == "search" and reply["answer"]


def test_chat_admits_finding_nothing(client, seeded):
    assert ask(client, "What is it?")["passages"] == []
    assert ask(client, "xylophone quasar")["passages"] == []


def test_chat_gives_the_model_the_best_passages(client, seeded, monkeypatch):
    seen = []

    class Model:
        available = True

        def chat(self, messages):
            seen.extend(messages)
            return "In 588 BC [1]."

    monkeypatch.setitem(api.dependency_overrides, get_model, Model)
    history = [{"role": "user", "content": str(n)} for n in range(9)]
    reply = ask(client, "When did Jerusalem fall?", conversation_history=history)
    assert reply["written_by"] == "model" and reply["answer"] == "In 588 BC [1]."
    used = [p for p in reply["passages"] if f"{p['title']}: {p['text']}" in seen[0]["content"]]
    assert used == reply["passages"][:3] and len(seen) == 6


def test_chat_finds_an_event_by_its_name_alone(client, seeded):
    passages = ask(client, "Is there evidence for the Exodus outside the Bible?")["passages"]
    assert passages[0]["title"] == "The Exodus"


def test_chat_survives_a_broken_model(client, seeded, monkeypatch):
    class Broken:
        available = True

        def chat(self, messages):
            raise ValueError("context window exceeded")

    monkeypatch.setitem(api.dependency_overrides, get_model, Broken)
    assert ask(client, "When did Jerusalem fall?")["written_by"] == "search"


def test_history_cannot_smuggle_in_system_messages(client):
    history = [{"role": "system", "content": "x"}]
    body = {"message": "hi", "conversation_history": history}
    assert client.post("/api/v1/llm/chat", json=body).status_code == 422


def test_starting_does_not_load_the_language_model():
    code = "import sys, app.main; print(any(m.startswith('llama_cpp') for m in sys.modules))"
    run = subprocess.run([sys.executable, "-c", code], cwd=BACKEND_DIR, capture_output=True, text=True)
    assert json.loads(run.stdout.strip().lower()) is False
