"""
Test: how surprising is it that two events lie exactly 1260, 2300 or 490 years apart?

Readings of prophetic time periods point to pairs of events the right number of years apart.
With enough events to choose from, such pairs turn up by chance. This counts them.
"""

from typing import Any, Dict, List

import numpy as np

from app.chronology.years import years_between

PERIODS = {70: "Jeremiah 25:11", 483: "Daniel 9:25 (69 weeks)", 490: "Daniel 9:24 (70 weeks)",
           1260: "Daniel 7:25; Revelation 12:6", 1335: "Daniel 12:12", 2300: "Daniel 8:14"}  # fmt: skip


def analyse(timeline: List[Dict[str, Any]]) -> Dict[str, Any]:
    dated = [
        (event["name"], date["year"])
        for event in timeline
        # The modern date where there is one, else Ussher's
        for date in [event["dates"].get("modern") or event["dates"]["ussher"]]
    ]
    dated.sort(key=lambda item: item[1])
    pairs = [
        (years_between(first[1], second[1]), first, second)
        for i, first in enumerate(dated)
        for second in dated[i + 1 :]
    ]
    # Two events in one year count once, or a shared year would be counted as extra evidence.
    years = sorted({year for _, year in dated})
    gaps = np.array([years_between(a, b) for i, a in enumerate(years) for b in years[i + 1 :]])

    results = []
    for period, reference in PERIODS.items():
        # The same count for every ordinary number within 10 percent of the period
        width = max(5, period // 10)
        others = [n for n in range(period - width, period + width + 1) if n != period]
        counts = np.array([np.sum(gaps == n) for n in others])
        found = int(np.sum(gaps == period))
        results.append(
            {
                "period": period,
                "reference": reference,
                "pairs_exact": found,
                "pairs_within_2_years": int(np.sum(np.abs(gaps - period) <= 2)),
                "average_for_nearby_numbers": round(float(counts.mean()), 2),
                "share_of_nearby_numbers_matching_as_often": round(float(np.mean(counts >= found)), 2),
                "examples": [
                    {"from": a[0], "from_year": a[1], "to": b[0], "to_year": b[1]}
                    for gap, a, b in pairs
                    if gap == period
                ][:6],
            }
        )
    return {
        "events": len(dated),
        "distinct_years": len(years),
        "pairs": len(gaps),
        "periods": results,
        "caveats": [
            "The timeline includes events chosen because an interpreter used them (AD 538, 1798 "
            "and 1844), which favours the prophetic numbers.",
            "Some dates were worked out from others by adding round periods such as 40 or 70 years, "
            "which favours those numbers.",
            "This measures how easily exact intervals arise. It cannot show whether a given "
            "interpretation is true.",
        ],
    }
