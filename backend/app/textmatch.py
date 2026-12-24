"""Whole-word keyword matching shared by search, pattern and prophecy code."""

import re
from typing import List

# Words that say nothing about the subject of a question.
STOPWORDS = frozenset(
    """a about after all am an and any are as at be been before being between bible biblical but by
    can could did do does event events for from give had happen happened happens has have he her him
    his history how i in into is it its me my of on or our please she should so some tell than
    that the their them then there these they this those to was we were what when where which who
    whom whose why will with would year years you your""".split()
)


def tokenize(text: str) -> List[str]:
    """Lower-case words, with possessive endings removed."""
    words = re.findall(r"[a-z0-9]+(?:['\u2019][a-z]+)?", (text or "").lower().replace("_", " "))
    return [re.sub(r"['\u2019].*$", "", w) for w in words]


def contains_term(text: str, term: str) -> bool:
    """True if term occurs in text as whole words ("in" does not match "injustice")."""
    needle = tokenize(term)
    if not needle:
        return False
    return f" {' '.join(needle)} " in f" {' '.join(tokenize(text))} "


def keywords(text: str) -> List[str]:
    """Unique content words of a question, in order."""
    return list(dict.fromkeys(w for w in tokenize(text) if len(w) > 1 and w not in STOPWORDS))
