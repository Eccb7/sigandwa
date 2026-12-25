#!/usr/bin/env python3
"""
Extract Ussher's numbered entries from the plain-text Annals of the World.

Every entry keeps its full text and the date Ussher printed above it. That date is checked
against the Julian Period (JP) year beside it: JP 710 is 4004 BC, so BC = 4714 - JP and
AD = JP - 4713. Where the two disagree the JP year is used and the entry is flagged.

Writes data/sources/annals.jsonl.gz. Run it again only if this script or the text changes.
"""

import gzip
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SOURCE = ROOT / "docs" / "James-Usher-Annals-of-the-World.txt"
OUTPUT = ROOT / "data" / "sources" / "annals.jsonl.gz"

HEADING = re.compile(
    r"^(\d{1,4})([a-d]?) AM, (\d{3,4}) JP, (\d{1,4}) (BC|AD)"
    r"(?:,? ?([\d,]+?),? SK)?(?:, ?([\d,]+) NK)?\s*$"
)
AGE = re.compile(r"^The (First|Second|Third|Fourth|Fifth|Sixth|Seventh) Age of the World$")
ENTRY = re.compile(r"^(\d{1,4})\. ?(.*)$")
FURNITURE = re.compile(
    r"^(\[ Back \].*|●|HTML taken from.*|Converted to PDF.*|James Ussher - .*|James Ussher \"The.*)$"
)
# Ussher starts the year in autumn and marks its quarters a to d.
SEASONS = {"a": "autumn", "b": "winter", "c": "spring", "d": "summer"}

# The text file omits the heading "3960b AM, 4670 JP, 44 BC". Entry 5089, on Caesar's fifth
# consulship, opens that year, so entries from there to the next heading belong to 44 BC.
MISSING_HEADING_FROM, MISSING_HEADING = 5089, ("3960", "b", "4670", "44", "BC", None, None)

BOOKS = {
    "Ge": "Genesis", "Ex": "Exodus", "Le": "Leviticus", "Nu": "Numbers", "De": "Deuteronomy",
    "Jos": "Joshua", "Jud": "Judges", "Ru": "Ruth", "1Sa": "1 Samuel", "2Sa": "2 Samuel",
    "1Ki": "1 Kings", "2Ki": "2 Kings", "1Ch": "1 Chronicles", "2Ch": "2 Chronicles",
    "Ezr": "Ezra", "Ne": "Nehemiah", "Es": "Esther", "Job": "Job", "Ps": "Psalms",
    "Pr": "Proverbs", "Ec": "Ecclesiastes", "So": "Song of Solomon", "Isa": "Isaiah",
    "Jer": "Jeremiah", "La": "Lamentations", "Eze": "Ezekiel", "Da": "Daniel", "Ho": "Hosea",
    "Joe": "Joel", "Am": "Amos", "Ob": "Obadiah", "Jon": "Jonah", "Mic": "Micah", "Na": "Nahum",
    "Hab": "Habakkuk", "Zep": "Zephaniah", "Hag": "Haggai", "Zec": "Zechariah", "Mal": "Malachi",
    "Mt": "Matthew", "Mr": "Mark", "Lu": "Luke", "Joh": "John", "Ac": "Acts", "Ro": "Romans",
    "1Co": "1 Corinthians", "2Co": "2 Corinthians", "Ga": "Galatians", "Eph": "Ephesians",
    "Php": "Philippians", "Col": "Colossians", "1Th": "1 Thessalonians", "2Th": "2 Thessalonians",
    "1Ti": "1 Timothy", "2Ti": "2 Timothy", "Tit": "Titus", "Phm": "Philemon", "Heb": "Hebrews",
    "Jas": "James", "1Pe": "1 Peter", "2Pe": "2 Peter", "1Jo": "1 John", "2Jo": "2 John",
    "3Jo": "3 John", "Jude": "Jude", "Re": "Revelation",
}
REFERENCE = re.compile(
    r"\b(" + "|".join(sorted(BOOKS, key=len, reverse=True)) + r")\.? "
    r"(\d{1,3}(?::\d{1,3}(?:[-,]\d{1,3}(?!:))*)?(?: \d{1,3}:\d{1,3}(?:[-,]\d{1,3}(?!:))*)*)"
)


def references(text: str) -> list:
    """Bible references in Ussher's notation, one per chapter: "2Ch 14:8,9 15:1" gives two."""
    found = []
    for match in REFERENCE.finditer(text):
        for part in match.group(2).split(" "):
            found.append(f"{BOOKS[match.group(1)]} {part}")
    return list(dict.fromkeys(found))


def join_lines(lines: list) -> str:
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def parse(text: str) -> list:
    entries, date, age, expected = [], None, None, 1

    for raw in text.replace("\f", "\n").splitlines():
        line = raw.strip()
        if not line or FURNITURE.match(line):
            continue
        if AGE.match(line):
            age = AGE.match(line).group(1)
            continue
        heading = HEADING.match(line)
        if heading:
            date = heading.groups()
            continue
        entry = ENTRY.match(line)
        # Numbers also begin ordinary wrapped lines, so only accept the next few in sequence.
        if entry and date and expected <= int(entry.group(1)) <= expected + 3:
            number = int(entry.group(1))
            if number == MISSING_HEADING_FROM:
                date = MISSING_HEADING
            am, quarter, jp, year, era, south, north = date
            jp = int(jp)
            printed = -int(year) if era == "BC" else int(year)
            computed = jp - 4714 if jp <= 4713 else jp - 4713
            entries.append(
                {
                    "number": number,
                    "year": computed,
                    "printed_year": printed,
                    "date_conflict": printed != computed,
                    "am": int(am),
                    "jp": jp,
                    "season": SEASONS.get(quarter),
                    "age": age,
                    "judah_regnal_year": south,
                    "israel_regnal_year": north,
                    "lines": [entry.group(2)],
                }
            )
            expected = number + 1
        elif entries:
            entries[-1]["lines"].append(line)

    for item in entries:
        item["text"] = join_lines(item.pop("lines"))
        item["references"] = references(item["text"])
    return entries


def main() -> None:
    entries = parse(SOURCE.read_text(encoding="utf-8", errors="replace"))
    with open(OUTPUT, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
        for entry in entries:
            out.write((json.dumps(entry, ensure_ascii=False) + "\n").encode())

    numbers = [e["number"] for e in entries]
    missing = sorted(set(range(1, numbers[-1] + 1)) - set(numbers))
    print(f"{len(entries)} entries, {entries[0]['year']} to {entries[-1]['year']}")
    print(f"missing numbers ({len(missing)}): {missing[:60]}")
    conflicts = [e for e in entries if e["date_conflict"]]
    print(f"printed date disagrees with JP year: {len(conflicts)}")
    for e in conflicts[:12]:
        print("  ", e["number"], "printed", e["printed_year"], "JP gives", e["year"])
    back = [(a["number"], a["year"], b["number"], b["year"]) for a, b in zip(entries, entries[1:]) if b["year"] < a["year"]]
    print(f"steps back in time: {len(back)}", back[:20])
    unmatched = [
        line for line in SOURCE.read_text(errors="replace").splitlines()
        if re.search(r"\d AM, \d+", line) and not HEADING.match(line.strip())
    ]
    print(f"unread headings: {len(unmatched)}", unmatched[:20])


if __name__ == "__main__":
    main()
