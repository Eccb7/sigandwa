"""The hand-coded files, checked against the texts they cite."""

import re

import pytest

from app import corpus, curated
from app.chronology.years import years_between
from app.cliodynamics.run import compute

KINGS = curated.load_kings()
JUDGES = curated.load_judges()
TIMELINE = curated.load_json("timeline")
PROPHECIES = curated.load_json("prophecies")
SOURCES = curated.load_json("sources")

UNITS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = {word: 10 * n for n, word in enumerate("twenty thirty forty fifty sixty seventy eighty".split(), 2)}
NUMBER = {word: n for n, word in enumerate(UNITS)} | TENS | {"threescore": 60, "full": 1}


def text(reference):
    return " ".join(verse["text"] for verse in corpus.passage(reference)["verses"])


def numbers_before(unit, passage):
    """Numbers written before a unit: "forty and one years" -> 41, "two and twenty" -> 22."""
    found = set()
    word = "|".join(NUMBER)
    for match in re.finditer(rf"\b((?:{word})(?: and (?:{word}))?) {unit}s?\b", passage.lower()):
        found.add(sum(NUMBER[part] for part in match[1].split(" and ")))
    return found


def name(entry):
    return f"{entry.get('kingdom', '')} {entry.get('name') or entry.get('judge')}".strip()


@pytest.mark.parametrize("king", KINGS, ids=name)
def test_length_of_reign_is_in_the_text(king):
    passage = text(king["reign_ref"])
    if king["name"] == "Athaliah":
        assert "hid in the house of the LORD six years" in passage
        return
    if king["name"] == "Azariah (Uzziah)":
        assert "two and fifty years" in passage
        return
    for unit in ("year", "month", "day"):
        value = king[f"reign_{unit}s"]
        if value:
            found = numbers_before(unit, passage)
            if re.search(rf"\ba {unit}\b|\bfull {unit}\b", passage):
                found.add(1)
            assert value in found, passage


@pytest.mark.parametrize("king", KINGS, ids=name)
def test_verdict_is_in_the_text(king):
    if king["verdict"] == "none":
        assert king["verdict_ref"] is None
        return
    passage = text(king["verdict_ref"])
    evil = re.search(r"did not that which was right|\bevil\b|\bsins?\b|walked in (?:all )?the way|departed not", passage)
    good = re.search(r"that which was right|\bright in the sight\b", passage)
    if king["verdict"] == "evil":
        assert evil
    elif king["verdict"] == "good":
        assert good and "did not that which" not in passage
    else:
        assert king["name"] == "Jehu"
        assert "right in mine eyes" in text("2 Kings 10:30") and evil


END_WORDS = {
    "natural": r"slept with his fathers|died",
    "killed": r"\bslay\b|\bslew\b|\bsmote\b|\bslain\b|\bdied\b|\bdead\b",
    "deposed": r"\bprison\b|\bbands\b|bound him|\btook him\b|went out to the king",
    "suicide": r"burnt the king’s house over him",
}


@pytest.mark.parametrize("king", KINGS, ids=name)
def test_end_of_reign_is_in_the_text(king):
    assert re.search(END_WORDS[king["end"]], text(king["end_ref"]))


@pytest.mark.parametrize("king", KINGS, ids=name)
def test_defeats_cite_a_passage(king):
    if king["defeat"]:
        assert king["defeat_ref"]
    if king["defeat_ref"]:
        assert text(king["defeat_ref"])


@pytest.mark.parametrize("judge", JUDGES, ids=name)
def test_years_of_the_judges_are_in_the_text(judge):
    for kind in ("oppression", "peace"):
        if judge[f"{kind}_years"]:
            passage = text(judge[f"{kind}_ref"])
            if judge["peace_years"] == 80 and kind == "peace":
                assert "fourscore years" in passage
            else:
                assert judge[f"{kind}_years"] in numbers_before("year", passage), passage


@pytest.mark.parametrize("king", [k for k in KINGS if k["annals_entry"]], ids=name)
def test_ussher_accessions_match_the_annals(king):
    assert corpus.annals_entry(king["annals_entry"])["year"] == king["ussher_start"]


@pytest.mark.parametrize("event", TIMELINE, ids=lambda e: e["slug"])
def test_events_are_dated_and_sourced(event):
    assert event["dates"]
    for chronology, date in event["dates"].items():
        assert date["source"] in SOURCES
        assert date["year"] != 0
        if "year_end" in date:
            assert date["year_end"] > date["year"]
        if "year_min" in date:
            assert date["year_min"] <= date["year"] <= date["year_max"]
        if chronology == "ussher":
            if "annals_entry" in date:
                assert corpus.annals_entry(date["annals_entry"])["year"] == date["year"]
            else:
                assert date["basis"]
    for statement in event["evidence"] + event["interpretations"]:
        assert statement.get("source") is None or statement["source"] in SOURCES
    for reference in event["bible"]:
        assert corpus.passage(reference)["verses"]


def test_slugs_are_unique():
    slugs = [event["slug"] for event in TIMELINE]
    assert len(slugs) == len(set(slugs))


@pytest.mark.parametrize("prophecy", PROPHECIES, ids=lambda p: p["reference"])
def test_readings_of_prophecy_are_consistent(prophecy):
    assert corpus.passage(prophecy["reference"])["verses"]
    events = {event["slug"] for event in TIMELINE}
    elements = {element["id"] for element in prophecy["elements"]}
    for reading in prophecy["interpretations"]:
        assert reading["source"] in SOURCES
        for link in reading["links"]:
            assert link["event"] in events and link["element"] in elements
        for span in reading["spans"]:
            assert years_between(span["start_year"], span["end_year"]) == span["years"]


def test_stored_results_are_up_to_date():
    """If this fails, the data or a test changed: run python -m app.cliodynamics.run."""
    import json

    for key, result in compute().items():
        path = curated.RESULTS_DIR / f"{key}.json"
        stored = json.loads(path.read_text(encoding="utf-8"))
        assert _close(stored, json.loads(json.dumps(result))), key


def _close(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_close(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(_close, a, b))
    if isinstance(a, float) or isinstance(b, float):
        return a == pytest.approx(b, abs=0.011)  # the last digit may differ between machines
    return a == b


def test_no_em_dashes_in_our_own_data():
    for path in curated.CURATED_DIR.iterdir():
        assert "\u2014" not in path.read_text(encoding="utf-8"), path.name
