"""
Test: did kings judged evil by the Bible fare worse?

The claim "moral decay leads to judgment" is tested on the 39 reigns of Israel and Judah,
using what the text itself reports about each one.
"""

from typing import Any, Dict, List

from app.cliodynamics.stats import fisher_one_sided, permutation_difference

SIGNIFICANT = 0.05
VIOLENT_ENDS = {"killed", "deposed", "suicide"}

CAVEATS = [
    "The authors of Kings and Chronicles knew how each reign ended when they judged it, so a "
    "link can come from the way the history was written as well as from what happened.",
    "Every king of Israel is judged evil or mixed, or gets no verdict, so only Judah can "
    "compare good kings with evil ones. The two kingdoms together also differ in stability, "
    "which is a separate cause.",
    "Several reigns ended the same way at the hands of one empire: the last four kings of Judah "
    "are all judged evil and all ruled under Egypt or Babylon, so they are not independent cases. "
    "The figures without them are given too.",
    "The numbers are small. Judah has 8 good and 11 evil kings.",
]


def reign_length(king: Dict[str, Any]) -> float:
    """Length of reign in years."""
    return (
        (king["reign_years"] or 0)
        + (king["reign_months"] or 0) / 12
        + (king["reign_days"] or 0) / 365
    )


def _compare(kings: List[Dict[str, Any]], outcome) -> Dict[str, Any]:
    evil = [k for k in kings if k["verdict"] == "evil"]
    good = [k for k in kings if k["verdict"] == "good"]
    a, c = sum(map(outcome, evil)), sum(map(outcome, good))
    return {
        "evil": {"count": a, "total": len(evil)},
        "good": {"count": c, "total": len(good)},
        "p_value": round(fisher_one_sided(a, len(evil) - a, c, len(good) - c), 3),
    }


def _lengths(kings: List[Dict[str, Any]]) -> Dict[str, Any]:
    evil = [reign_length(k) for k in kings if k["verdict"] == "evil"]
    good = [reign_length(k) for k in kings if k["verdict"] == "good"]
    return {
        "evil_mean": round(sum(evil) / len(evil), 1),
        "good_mean": round(sum(good) / len(good), 1),
        "p_value": round(permutation_difference(evil, good), 4),
    }


def _summary(kings: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {
        "violent_end": _compare(kings, lambda k: k["end"] in VIOLENT_ENDS),
        "defeat": _compare(kings, lambda k: k["defeat"]),
        "reign_length": _lengths(kings),
    }


def _conclusions(judah: Dict[str, Any]) -> List[Dict[str, Any]]:
    """State each result in words, from the figures for Judah alone."""
    ends, defeats, length = judah["violent_end"], judah["defeat"], judah["reign_length"]

    def share(part: Dict[str, Any]) -> str:
        return f"{part['count']} of {part['total']}"

    return [
        {
            "claim": "Evil kings of Judah were more often killed or deposed",
            "supported": ends["p_value"] < SIGNIFICANT,
            "result": f"{share(ends['evil'])} evil kings against {share(ends['good'])} good ones",
            "p_value": ends["p_value"],
        },
        {
            "claim": "Evil kings of Judah were more often defeated",
            "supported": defeats["p_value"] < SIGNIFICANT,
            "result": f"{share(defeats['evil'])} evil kings against {share(defeats['good'])} good ones",
            "p_value": defeats["p_value"],
        },
        {
            "claim": "Evil kings of Judah reigned for a shorter time",
            "supported": length["p_value"] < SIGNIFICANT
            and length["evil_mean"] < length["good_mean"],
            "result": (
                f"{length['evil_mean']} years on average against {length['good_mean']} for good ones"
            ),
            "p_value": length["p_value"],
        },
    ]


def analyse(kings: List[Dict[str, Any]]) -> Dict[str, Any]:
    judah = [k for k in kings if k["kingdom"] == "Judah"]
    israel = [k for k in kings if k["kingdom"] == "Israel"]
    judah_result = _summary(judah)
    return {
        "conclusions": _conclusions(judah_result),
        "judah": judah_result,
        # Longest reign on each side removed: does the result rest on one king?
        "judah_without_manasseh": _summary([k for k in judah if k["name"] != "Manasseh"]),
        "judah_without_last_four": _summary([k for k in judah if k["order"] <= 16]),
        "both_kingdoms": _summary(kings),
        "stability": {
            name: {
                "kings": len(group),
                "violent_ends": sum(k["end"] in VIOLENT_ENDS for k in group),
                "houses": len({k["house"] for k in group}),
                "mean_reign": round(sum(map(reign_length, group)) / len(group), 1),
            }
            for name, group in (("Judah", judah), ("Israel", israel))
        },
        "caveats": CAVEATS,
    }


def analyse_judges(judges: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compare the years given in Judges with the totals given elsewhere in the Bible."""
    oppression = sum(j["oppression_years"] or 0 for j in judges)
    peace = sum(j["peace_years"] or 0 for j in judges)
    # Samson's 20 years fall inside the 40 of the Philistines (Judges 15:20).
    overlap = 20
    total = oppression + peace - overlap
    others = {
        "Wilderness (Numbers 14:33)": 40,
        "Eli (1 Samuel 4:18)": 40,
        "Saul (Acts 13:21)": 40,
        "David (1 Kings 2:11)": 40,
        "Solomon to the temple (1 Kings 6:1)": 4,
    }
    peaces = [j["peace_years"] for j in judges if j["oppression_years"] and j["peace_years"]]
    return {
        "oppression_years": oppression,
        "peace_years": peace,
        "total_years": total,
        "other_periods": others,
        "exodus_to_temple_if_consecutive": total + sum(others.values()),
        "exodus_to_temple_stated": 480,
        "stated_reference": "1 Kings 6:1",
        "deliverers_with_multiples_of_twenty": sum(p % 20 == 0 for p in peaces),
        "deliverers": len(peaces),
        "conclusion": (
            "Added end to end, the years come to more than the 480 of 1 Kings 6:1, even before "
            "counting Joshua and Samuel, whose years are not given. Some judges must have "
            "overlapped, or the figures are round. Most periods of peace are 20, 40 or 80 "
            "years, so they cannot be used to measure the length of a cycle."
        ),
    }
