"""Bible references, quotation and search."""

import pytest

from app import corpus


@pytest.mark.parametrize(
    "reference, first, count",
    [
        ("Genesis 1:1", "In the beginning God created", 1),
        ("Obadiah 1", "The vision of Obadiah", 21),
        ("Genesis 1-2", "In the beginning", 56),
        ("Isaiah 44:28-45:1", "That saith of Cyrus", 2),
        ("1 Kings 14:25-26", "And it came to pass in the fifth year", 2),
        ("psalm 23", "The LORD is my shepherd", 6),
    ],
)
def test_passages(reference, first, count):
    found = corpus.passage(reference)
    assert found["total_verses"] == count
    assert first in found["verses"][0]["text"]


@pytest.mark.parametrize("bad", ["", "Hezekiah 3:16", "Genesis", "Genesis 51", "John 3:99", "John 3:16-2"])
def test_wrong_references_are_refused(bad):
    with pytest.raises(ValueError):
        corpus.passage(bad)


def test_limit_says_that_verses_were_left_out():
    found = corpus.passage("Genesis 1", limit=3)
    assert len(found["verses"]) == 3 and found["truncated"] and found["total_verses"] == 31


def test_search_finds_the_verse():
    best = corpus.bible_index().search("valley of dry bones", 3)
    assert any(verse["reference"].startswith("Ezekiel 37:") for verse in best)


def test_annals_by_year_and_word():
    found = corpus.annals(-588, -588)
    assert found["total"] > 0 and all(entry["year"] == -588 for entry in found["entries"])
    assert corpus.annals(-4004, 73, "Gaugamela")["entries"][0]["year"] == -331
    assert corpus.annals(-4004, 73, "zzzz") == {"total": 0, "entries": []}
