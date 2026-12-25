#!/usr/bin/env python3
"""
Download the outside data sets and store compact copies in data/sources.

  kjv.tsv.gz           King James Version, public domain, from eBible.org
  indicators.csv.gz    country-year figures: World Bank (CC BY 4.0), IMF, and conflict deaths
                       from the Uppsala Conflict Data Program via Our World in Data (CC BY 4.0)

The stored copies are what the application uses, so this only needs running to refresh them.
Results in data/results depend on them: rerun `python -m app.cliodynamics.run` afterwards.
"""

import csv
import gzip
import io
import json
import re
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SOURCES = Path(__file__).resolve().parent.parent / "sources"

KJV_URL = "https://ebible.org/Scriptures/eng-kjv2006_vpl.zip"
WORLD_BANK_URL = (
    "https://api.worldbank.org/v2/country/all/indicator/{code}"
    "?format=json&per_page=20000&date=1960:2024"
)
WORLD_BANK_COUNTRIES = "https://api.worldbank.org/v2/country?format=json&per_page=400"
IMF_DEBT_URL = "https://www.imf.org/external/datamapper/api/v1/GGXWDG_NGDP"
CONFLICT_URL = (
    "https://ourworldindata.org/grapher/deaths-in-armed-conflicts-by-country.csv?csvType=full"
)
# UCDP marks figures after this year as preliminary.
LAST_CONFLICT_YEAR = 2024
LAST_IMF_ACTUAL_YEAR = 2024  # later IMF figures are forecasts

WORLD_BANK = {
    "SP.POP.TOTL": "population",
    "SP.URB.TOTL.IN.ZS": "urban_share",
    "NY.GDP.PCAP.KD": "gdp_per_capita",
    "SE.TER.ENRR": "tertiary_enrolment",
    "SP.POP.1519.MA.5Y": "male_15_19_share",
    "SP.POP.2024.MA.5Y": "male_20_24_share",
    "SP.DYN.IMRT.IN": "infant_mortality",
    "SI.POV.GINI": "gini",
    "MS.MIL.XPND.GD.ZS": "military_spending",
    "SN.ITK.DEFC.ZS": "undernourishment",
}

BOOKS = dict(
    zip(
        """GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SOL
        ISA JER LAM EZE DAN HOS JOE AMO OBA JON MIC NAH HAB ZEP HAG ZEC MAL MAT MAR LUK JOH ACT
        ROM 1CO 2CO GAL EPH PHI COL 1TH 2TH 1TI 2TI TIT PHM HEB JAM 1PE 2PE 1JO 2JO 3JO JUD
        REV""".split(),
        """Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|2 Samuel|
        1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|Psalms|Proverbs|
        Ecclesiastes|Song of Solomon|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|
        Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|
        John|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|Ephesians|Philippians|Colossians|
        1 Thessalonians|2 Thessalonians|1 Timothy|2 Timothy|Titus|Philemon|Hebrews|James|1 Peter|
        2 Peter|1 John|2 John|3 John|Jude|Revelation""".replace("\n", "").split("|"),
    )
)
BOOKS = {code: name.strip() for code, name in BOOKS.items()}


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "history-data-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def write_gz(name: str, text: str) -> None:
    with open(SOURCES / name, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
        out.write(text.encode())


def fetch_kjv() -> str:
    archive = zipfile.ZipFile(io.BytesIO(download(KJV_URL)))
    text = archive.read("eng-kjv2006_vpl.txt").decode("utf-8-sig")
    rows = []
    for line in text.splitlines():
        code, reference, verse = line.split(" ", 2)
        # Brackets mark words the translators supplied; the pilcrow marks a paragraph.
        verse = re.sub(r"[\[\]\u00b6]", "", verse).strip()
        rows.append("\t".join([BOOKS[code], *reference.split(":"), verse]))
    if len(rows) != 31102:
        sys.exit(f"Expected 31102 verses, got {len(rows)}")
    write_gz("kjv.tsv.gz", "\n".join(rows) + "\n")
    return f"kjv: {len(rows)} verses"


def fetch_indicators() -> str:
    with ThreadPoolExecutor(6) as pool:
        pages = dict(
            zip(
                WORLD_BANK.values(),
                pool.map(lambda c: json.loads(download(WORLD_BANK_URL.format(code=c))), WORLD_BANK),
            )
        )
        countries = json.loads(download(WORLD_BANK_COUNTRIES))[1]
        debt = json.loads(download(IMF_DEBT_URL))["values"]["GGXWDG_NGDP"]
        deaths = download(CONFLICT_URL).decode()

    # The World Bank lists regions and income groups as countries; keep only real ones and World.
    names = {c["id"]: c["name"] for c in countries if c["region"]["id"] != "NA"}
    names["WLD"] = "World"

    rows = []
    for indicator, (_, records) in pages.items():
        for record in records:
            if record["value"] is not None and record["countryiso3code"] in names:
                rows.append((indicator, record["countryiso3code"], int(record["date"]), record["value"]))
    for iso, series in debt.items():
        if iso in names:
            rows += [
                ("government_debt", iso, int(y), v)
                for y, v in series.items()
                if int(y) <= LAST_IMF_ACTUAL_YEAR and v is not None
            ]
    reader = csv.reader(io.StringIO(deaths))
    next(reader)
    for _, code, year, value in reader:
        code = {"OWID_WRL": "WLD", "OWID_KOS": "XKX"}.get(code, code)
        if code in names and int(year) <= LAST_CONFLICT_YEAR and value:
            rows.append(("conflict_deaths", code, int(year), float(value)))

    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["indicator", "iso3", "country", "year", "value"])
    for indicator, iso, year, value in sorted(rows):
        writer.writerow([indicator, iso, names[iso], year, f"{value:.6g}"])
    write_gz("indicators.csv.gz", out.getvalue())
    counts = {}
    for r in rows:
        counts[r[0]] = counts.get(r[0], 0) + 1
    return f"indicators: {counts}"


if __name__ == "__main__":
    SOURCES.mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        for result in pool.map(lambda job: job(), (fetch_kjv, fetch_indicators)):
            print(result)
