"""Chat retrieval, and access control on the raw graph endpoints."""

import subprocess
import sys

import pytest

from app.api.routes import graph
from app.config import settings
from app.graph import Neo4jConnection
from app.llm.retrieval import find_relevant_events
from app.textmatch import contains_term, keywords


@pytest.mark.parametrize(
    "question, expected",
    [
        ("When did the Exodus happen?", "The Exodus"),
        ("When was Jesus crucified?", "Crucifixion and Resurrection"),
        ("What happened at Babel?", "Tower of Babel"),
        ("Who destroyed Solomon's temple?", "Fall of Jerusalem"),
        ("exodus", "The Exodus"),
    ],
)
def test_questions_find_their_event(seeded, question, expected):
    assert expected in [e.name for e in find_relevant_events(seeded, question, limit=2)]


def test_questions_without_content_find_nothing(seeded):
    assert find_relevant_events(seeded, "When did it happen?") == []
    assert find_relevant_events(seeded, "100% _") == []


def test_matching_uses_whole_words():
    assert not contains_term("injustice", "in")
    assert contains_term("A military defeat followed", "military_defeat")
    assert keywords("Who was King David's son?") == ["king", "david", "son"]


def test_raw_graph_access_needs_the_admin_key(client, monkeypatch):
    def statuses(headers):
        return (
            client.post("/api/v1/graph/query", params={"query": "RETURN 1"}, headers=headers).status_code,
            client.delete("/api/v1/graph/reset", headers=headers).status_code,
        )

    monkeypatch.setattr(settings, "ADMIN_API_KEY", None)
    assert statuses({"X-Admin-Key": "anything"}) == (403, 403)
    monkeypatch.setattr(settings, "ADMIN_API_KEY", "secret")
    assert statuses({}) == (401, 401)
    assert statuses({"X-Admin-Key": "wrong"}) == (401, 401)


def test_api_starts_without_the_llm_packages():
    code = "import sys; sys.modules['llama_cpp'] = None; sys.modules['huggingface_hub'] = None; import app.main"
    subprocess.run([sys.executable, "-c", code], check=True)


def test_graph_reports_neo4j_being_down(client, monkeypatch):
    unreachable = Neo4jConnection("bolt://localhost:1", "neo4j", "x")
    monkeypatch.setattr(graph, "get_neo4j", lambda: unreachable)
    response = client.get("/api/v1/graph/stats")
    unreachable.close()
    assert (response.status_code, "Neo4j is not running" in response.json()["detail"]) == (503, True)
