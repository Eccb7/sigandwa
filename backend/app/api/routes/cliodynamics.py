"""Tests of historical claims, the kings of Israel and Judah, measured indicators, a model."""

import json
from collections import defaultdict
from functools import lru_cache
from typing import Dict, List

from fastapi import APIRouter, HTTPException, Query

from app import curated
from app.cliodynamics import sdt

router = APIRouter()

# name -> (label, unit, publisher)
INDICATORS = {
    "population": ("Population", "people", "World Bank"),
    "gdp_per_capita": ("Income per person", "constant 2015 US$", "World Bank"),
    "urban_share": ("People living in towns", "% of population", "World Bank"),
    "male_15_19_share": ("Men aged 15 to 19", "% of men", "World Bank"),
    "male_20_24_share": ("Men aged 20 to 24", "% of men", "World Bank"),
    "tertiary_enrolment": ("Enrolment in higher education", "% of age group", "World Bank"),
    "infant_mortality": ("Infant deaths", "per 1,000 births", "World Bank"),
    "undernourishment": ("Undernourished", "% of population", "World Bank (FAO)"),
    "gini": ("Income inequality (Gini)", "0 to 100", "World Bank"),
    "military_spending": ("Military spending", "% of GDP", "World Bank (SIPRI)"),
    "government_debt": ("Government debt", "% of GDP", "IMF"),
    "conflict_deaths": ("Deaths in armed conflict", "deaths per year", "UCDP via Our World in Data"),
}
RESULTS = ("kings", "judges", "spans", "instability")


@lru_cache(maxsize=1)
def _series() -> Dict[str, Dict[str, List[dict]]]:
    series: Dict[str, Dict[str, List[dict]]] = defaultdict(lambda: defaultdict(list))
    for row in curated.indicator_rows():
        series[row["iso3"]][row["indicator"]].append({"year": row["year"], "value": row["value"]})
    return series


@router.get("/kings")
def get_kings():
    """Every reign of Israel and Judah, with the verse behind each judgement."""
    return curated.load_kings()


@router.get("/judges")
def get_judges():
    """Years of oppression and peace in the book of Judges."""
    return curated.load_judges()


@router.get("/results")
def get_results():
    """Results of every test, computed by python -m app.cliodynamics.run."""
    results = {}
    for name in RESULTS:
        path = curated.RESULTS_DIR / f"{name}.json"
        results[name] = json.loads(path.read_text(encoding="utf-8"))
    return results


@router.get("/countries")
def get_countries():
    names = {row["iso3"]: row["country"] for row in curated.indicator_rows()}
    return sorted(({"iso3": k, "name": v} for k, v in names.items()), key=lambda c: c["name"])


@router.get("/countries/{iso3}")
def get_country(iso3: str):
    """Published measurements for one country, year by year. WLD is the whole world."""
    series = _series().get(iso3.upper())
    if not series:
        raise HTTPException(status_code=404, detail="No data for this country")
    return [
        {"indicator": key, "label": label, "unit": unit, "publisher": publisher, "values": series[key]}
        for key, (label, unit, publisher) in INDICATORS.items()
        if key in series
    ]


@router.get("/model")
def run_model(
    growth_rate: float = Query(0.02, ge=0.005, le=0.04),
    tax_rate: float = Query(1.0, ge=0.1, le=3),
    state_cost: float = Query(0.25, ge=0.05, le=1),
    state_benefit: float = Query(3.0, ge=0, le=6),
    years: int = Query(500, ge=50, le=1000),
):
    """Run Turchin's demographic-fiscal model. Theory only: not fitted to any country."""
    parameters = sdt.Parameters(
        growth_rate=growth_rate,
        tax_rate=tax_rate,
        state_cost=state_cost,
        state_benefit=state_benefit,
    )
    rows = sdt.simulate(parameters, years)
    return {"source": sdt.SOURCE, "summary": sdt.summarise(rows), "rows": rows}
