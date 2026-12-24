"""The simulation must depend on its data and must not claim more than it measured."""

import pytest

from app.models.chronology import Pattern
from app.models.simulation import WorldIndicator
from app.simulation.engine import SimulationEngine


@pytest.fixture
def moral_decay(seeded):
    return seeded.query(Pattern).filter(Pattern.name.like("Moral Decay%")).one()


def set_scaled_indicators(db, to_max):
    for indicator in db.query(WorldIndicator):
        if indicator.extra_data["scale_max"] is not None:
            indicator.value = indicator.extra_data["scale_max" if to_max else "scale_min"]
    db.commit()


def test_match_depends_on_indicator_values(seeded, moral_decay):
    engine = SimulationEngine(seeded)

    set_scaled_indicators(seeded, to_max=False)
    low = engine.detect_pattern_preconditions(moral_decay.id)
    set_scaled_indicators(seeded, to_max=True)
    high = engine.detect_pattern_preconditions(moral_decay.id)

    assert (low["match_score"], low["matched_preconditions"]) == (0.0, [])
    assert high["match_score"] == 1.0
    assert high["matched_preconditions"] == moral_decay.preconditions


def test_unrelated_text_matches_nothing(seeded, moral_decay):
    seeded.query(WorldIndicator).delete()
    seeded.add(
        WorldIndicator(
            indicator_name="Picnic",
            category="social",
            value=10,
            description="A lovely day in the park, i ate cake",
            extra_data={"scale_min": 0, "scale_max": 10},
        )
    )
    seeded.commit()
    result = SimulationEngine(seeded).detect_pattern_preconditions(moral_decay.id)
    assert result["match_score"] is None
    assert result["matched_preconditions"] == []
    assert result["unmeasured_preconditions"] == moral_decay.preconditions


def test_counts_without_a_scale_are_not_scored(seeded):
    persecution = seeded.query(Pattern).filter(Pattern.name.like("Persecution%")).one()
    result = SimulationEngine(seeded).detect_pattern_preconditions(persecution.id)
    assert "state_hostility" in result["unmeasured_preconditions"]


def test_no_overall_risk_score_is_claimed(client, seeded):
    body = client.get("/api/v1/simulation/risk-assessment").json()
    assert body["overall_risk_score"] is None
    assert body["risk_level"] == "not_assessed"
    assert len(body["patterns_not_measurable"]) == 4


def test_every_pattern_endpoint_answers(client, seeded):
    for pattern in seeded.query(Pattern):
        base = f"/api/v1/simulation/patterns/{pattern.id}"
        assert client.get(f"{base}/preconditions").status_code == 200
        response = client.get(f"{base}/trajectory")
        assert response.status_code in (200, 400)
        if response.status_code == 400:
            assert "Insufficient historical data" in response.json()["detail"]


def test_trajectory_describes_spacing(client, moral_decay):
    body = client.get(f"/api/v1/simulation/patterns/{moral_decay.id}/trajectory").json()
    # Flood 2348 BC, Sodom, Samaria, Jerusalem 586 BC, Jerusalem AD 70: 2417 years, 4 gaps
    assert body["historical_instances"] == 5
    assert body["average_interval_years"] == 2417 / 4
    assert body["average_interval_already_passed"] is True


def test_scenario_uses_only_the_chosen_indicators(client, seeded, moral_decay):
    set_scaled_indicators(seeded, to_max=True)
    ids = {i.indicator_name: i.id for i in seeded.query(WorldIndicator)}

    def create(name):
        request = {
            "name": "s",
            "description": "d",
            "indicator_ids": [ids[name]],
            "pattern_ids": [moral_decay.id],
        }
        return client.post("/api/v1/simulation/scenarios", json=request).json()

    assert create("Cyber Warfare")["matched_patterns"] == []
    matched = create("Moral Relativism")
    assert matched["matched_patterns"][0]["matched_preconditions"] == ["moral_relativism"]
    assert matched["confidence_score"] is None


def test_indicators_endpoint_works_when_empty(client):
    assert client.get("/api/v1/simulation/indicators").json()["total_indicators"] == 0


def test_prophetic_timeline_counts_unlinked_elements(client, seeded):
    body = client.get("/api/v1/simulation/prophetic-timeline").json()
    # Daniel 2 (feet, stone), Daniel 9 (final week) and Jeremiah 25 (desolation) are not fully linked
    assert (body["complete"], body["partial"], body["pending"]) == (2, 3, 1)


def test_analogs_match_whole_words(seeded):
    engine = SimulationEngine(seeded)
    assert engine.find_historical_analogs({"keywords": ["emple"]}) == []
    military = engine.find_historical_analogs({"keywords": ["Jerusalem"], "categories": ["military"]})
    assert "Fall of Jerusalem" in [a["name"] for a in military]
    assert "Jerusalem Council" not in [a["name"] for a in military]
