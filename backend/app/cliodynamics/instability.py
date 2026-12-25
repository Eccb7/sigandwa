"""
Backtest: do the pressures named by structural-demographic theory help to foresee war?

For each country at peace, a model estimates the chance that organised violence kills 25 or
more people in a year within the next three years. It learns from earlier years and is scored
on later ones it has not seen, against a plain model that knows only wealth, size, infant
mortality and past conflict.
"""

from collections import defaultdict
from typing import Any, Dict, List, Tuple

import numpy as np

from app.cliodynamics.stats import auc, fit_logistic, predict_logistic

THRESHOLD = 25  # deaths in a year
HORIZON = 3  # years ahead
MEMORY = 5  # years of past conflict used
LAST_TRAINING_OUTCOME = 2009

BASELINE = ["log_gdp_per_capita", "log_population", "infant_mortality", "recent_conflict"]
PRESSURES = ["youth_bulge", "urban_share", "ten_year_growth", "graduates_for_income", "ten_year_urbanisation"]
MODELS = {"baseline": BASELINE, "pressures": PRESSURES, "combined": BASELINE + PRESSURES}


def build_panel(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """One row per country and year at peace, with features known that year and the outcome."""
    series: Dict[str, Dict[str, Dict[int, float]]] = defaultdict(lambda: defaultdict(dict))
    names = {}
    for row in rows:
        series[row["iso3"]][row["indicator"]][row["year"]] = row["value"]
        names[row["iso3"]] = row["country"]

    panel = []
    for iso3, data in series.items():
        deaths = data.get("conflict_deaths", {})
        if iso3 == "WLD" or not deaths:
            continue
        last = max(deaths)
        for year in range(min(deaths) + MEMORY, last + 1):
            if deaths.get(year, THRESHOLD) >= THRESHOLD:
                continue
            features = _features(data, deaths, year)
            if features is None:
                continue
            future = [deaths.get(year + k) for k in range(1, HORIZON + 1)]
            known = all(value is not None for value in future)
            panel.append(
                {
                    "iso3": iso3,
                    "country": names[iso3],
                    "year": year,
                    **features,
                    "outcome": int(any(v >= THRESHOLD for v in future)) if known else None,
                }
            )
    return panel


def _features(data, deaths, year):
    gdp, population = data["gdp_per_capita"], data["population"]
    needed = [
        gdp.get(year), gdp.get(year - 10), population.get(year), data["infant_mortality"].get(year),
        data["male_15_19_share"].get(year), data["male_20_24_share"].get(year),
        data["urban_share"].get(year), data["urban_share"].get(year - 10),
    ]  # fmt: skip
    # Few countries report enrolment every year, so take the latest within five years.
    enrolment = next(
        (data["tertiary_enrolment"][y] for y in range(year, year - 6, -1) if y in data["tertiary_enrolment"]),
        None,
    )
    if enrolment is None or any(value is None for value in needed):
        return None
    wealth, before, people, infants, teens, twenties, urban, urban_before = needed
    return {
        "log_gdp_per_capita": float(np.log(wealth)),
        "log_population": float(np.log(people)),
        "infant_mortality": infants,
        "recent_conflict": sum(deaths.get(year - k, 0) >= THRESHOLD for k in range(1, MEMORY + 1)) / MEMORY,
        "youth_bulge": teens + twenties,
        "urban_share": urban,
        "ten_year_growth": float(np.log(wealth / before)),
        # More graduates than income would suggest: a rough stand-in for elite overproduction
        "graduates_for_income": enrolment / float(np.log(wealth)),
        "ten_year_urbanisation": urban - urban_before,
    }


def _matrix(rows, columns) -> np.ndarray:
    return np.array([[row[c] for c in columns] for row in rows], dtype=float)


def backtest(panel: List[Dict[str, Any]], draws: int = 1000, seed: int = 1) -> Dict[str, Any]:
    known = [row for row in panel if row["outcome"] is not None]
    # Every outcome used for training is over before the first test forecast is made.
    train = [row for row in known if row["year"] + HORIZON <= LAST_TRAINING_OUTCOME]
    test = [row for row in known if row["year"] >= LAST_TRAINING_OUTCOME]
    y_train = np.array([row["outcome"] for row in train])
    y_test = np.array([row["outcome"] for row in test])

    scores, weights = {}, {}
    for name, columns in MODELS.items():
        x = _matrix(train, columns)
        mean, spread = x.mean(axis=0), x.std(axis=0)
        spread[spread == 0] = 1
        fitted = fit_logistic((x - mean) / spread, y_train)
        scores[name] = predict_logistic((_matrix(test, columns) - mean) / spread, fitted)
        weights[name] = {c: round(float(w), 2) for c, w in zip(columns, fitted[1:])}

    intervals, difference = _bootstrap(test, y_test, scores, draws, seed)
    base_rate = float(y_train.mean())
    results = {}
    for name, score in scores.items():
        results[name] = {
            "features": MODELS[name],
            "auc": round(auc(y_test, score), 3),
            "auc_interval": intervals[name],
            "brier": round(float(np.mean((score - y_test) ** 2)), 4),
            "weights": weights[name],
        }
    helped = difference[0] > 0
    return {
        "question": (
            f"Will a country at peace see {THRESHOLD} or more conflict deaths in a year "
            f"within {HORIZON} years?"
        ),
        "training": _describe(train, y_train),
        "test": _describe(test, y_test),
        "brier_of_base_rate": round(float(np.mean((base_rate - y_test) ** 2)), 4),
        "models": results,
        "gain_from_pressures": {
            "auc": round(results["combined"]["auc"] - results["baseline"]["auc"], 3),
            "interval": difference,
            "supported": bool(helped),
        },
        "calibration": _calibration(y_test, scores["combined"]),
        "caveats": [
            "Structural-demographic theory speaks of decades inside one state. This is a much "
            "shorter and cruder test, with stand-ins for its variables.",
            "Countries that do not report enrolment or income are left out, and war-torn states "
            "often do not report.",
            "World Bank figures are revised later, so the model sees slightly better data than a "
            "forecaster had at the time.",
        ],
    }


def _describe(rows, outcome) -> Dict[str, Any]:
    years = [row["year"] for row in rows]
    return {
        "from": min(years),
        "to": max(years),
        "rows": len(rows),
        "countries": len({row["iso3"] for row in rows}),
        "onsets": int(outcome.sum()),
        "rate": round(float(outcome.mean()), 3),
    }


def _bootstrap(test, y, scores, draws, seed) -> Tuple[Dict[str, List[float]], List[float]]:
    """95 percent intervals, resampling whole countries because their years are alike."""
    rng = np.random.default_rng(seed)
    groups = defaultdict(list)
    for index, row in enumerate(test):
        groups[row["iso3"]].append(index)
    members = [np.array(v) for v in groups.values()]
    samples = defaultdict(list)
    for _ in range(draws):
        index = np.concatenate([members[i] for i in rng.integers(0, len(members), len(members))])
        for name, score in scores.items():
            samples[name].append(auc(y[index], score[index]))
    interval = lambda v: [round(float(q), 3) for q in np.nanpercentile(v, [2.5, 97.5])]  # noqa: E731
    gain = np.array(samples["combined"]) - np.array(samples["baseline"])
    return {name: interval(samples[name]) for name in scores}, interval(gain)


def _calibration(y, score, bins: int = 5) -> List[Dict[str, float]]:
    """Forecast chance against what happened, in groups of equal size."""
    return [
        {
            "forecast": round(float(score[part].mean()), 3),
            "observed": round(float(y[part].mean()), 3),
            "rows": len(part),
        }
        for part in np.array_split(np.argsort(score), bins)
    ]
