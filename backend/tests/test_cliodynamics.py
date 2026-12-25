"""The statistics, the demographic-fiscal model and the backtest."""

import numpy as np
import pytest

from app.cliodynamics import instability, sdt, spans
from app.cliodynamics.stats import auc, fisher_one_sided, fit_logistic, permutation_difference


def test_fisher_matches_the_tea_tasting_example():
    assert fisher_one_sided(3, 1, 1, 3) == pytest.approx(17 / 70)
    assert fisher_one_sided(4, 0, 0, 4) == pytest.approx(1 / 70)


def test_permutation_separates_signal_from_noise():
    assert permutation_difference([1, 2, 3, 4, 5, 6], [11, 12, 13, 14, 15, 16]) < 0.01
    assert permutation_difference([1, 5, 3, 7], [2, 6, 4, 4]) > 0.5


def test_auc():
    outcome = np.array([0, 0, 1, 1])
    assert auc(outcome, np.array([0.1, 0.2, 0.3, 0.4])) == 1.0
    assert auc(outcome, np.array([0.4, 0.3, 0.2, 0.1])) == 0.0
    assert auc(outcome, np.array([1.0, 1.0, 1.0, 1.0])) == 0.5
    assert np.isnan(auc(np.zeros(3), np.arange(3)))


def test_logistic_regression_recovers_known_weights():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(20000, 2))
    chance = 1 / (1 + np.exp(-(-1 + 2 * x[:, 0] - 0.5 * x[:, 1])))
    weights = fit_logistic(x, (rng.random(len(x)) < chance).astype(float))
    assert weights == pytest.approx([-1, 2, -0.5], abs=0.1)


def test_state_rises_then_collapses():
    summary = sdt.summarise(sdt.simulate())
    assert summary["peak_population"] > 2
    assert summary["peak_year"] < summary["state_collapse_year"] < 400
    assert summary["final_population"] == pytest.approx(1, abs=0.05)


def test_without_state_benefit_population_only_fills_the_land():
    rows = sdt.simulate(sdt.Parameters(state_benefit=0))
    assert max(row["population"] for row in rows) == pytest.approx(1, abs=0.01)


def _rows(iso3, deaths):
    """A made-up country whose other measurements never change."""
    steady = {
        "gdp_per_capita": 1000, "population": 1e6, "infant_mortality": 50, "male_15_19_share": 10,
        "male_20_24_share": 9, "urban_share": 40, "tertiary_enrolment": 10,
    }  # fmt: skip
    years = range(1980, 2025)
    rows = [
        {"indicator": k, "iso3": iso3, "country": iso3, "year": y, "value": v}
        for k, v in steady.items()
        for y in years
    ]
    return rows + [
        {"indicator": "conflict_deaths", "iso3": iso3, "country": iso3, "year": y,
         "value": deaths.get(y, 0)}
        for y in range(1989, 2025)
    ]  # fmt: skip


def test_panel_looks_only_at_countries_at_peace_and_forward():
    panel = {row["year"]: row for row in instability.build_panel(_rows("AAA", {2010: 30, 2011: 30}))}
    assert 2010 not in panel and 2011 not in panel
    assert [panel[y]["outcome"] for y in (2006, 2007, 2008, 2009, 2012)] == [0, 1, 1, 1, 0]
    assert panel[2009]["recent_conflict"] == 0
    assert panel[2012]["recent_conflict"] == pytest.approx(0.4)
    # The outcome of the last years is not known yet
    assert panel[2021]["outcome"] == 0 and panel[2022]["outcome"] is None


def test_backtest_trains_only_on_finished_outcomes():
    rows = _rows("AAA", {1997: 30}) + _rows("BBB", {2015: 30})
    result = instability.backtest(instability.build_panel(rows), draws=5)
    assert result["training"]["to"] + instability.HORIZON <= result["test"]["from"]


def test_periods_count_pairs_of_years():
    events = [{"name": str(y), "dates": {"modern": {"year": y}}} for y in (-457, 27, 27, 100)]
    result = {row["period"]: row for row in spans.analyse(events)["periods"]}
    assert result[483]["pairs_exact"] == 1  # two events in AD 27 count once
    assert result[490]["pairs_exact"] == 0
