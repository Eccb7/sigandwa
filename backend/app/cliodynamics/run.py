"""
Recompute every result from the data files: python -m app.cliodynamics.run
"""

import json

from app import curated
from app.cliodynamics import instability, kings, spans


def compute() -> dict:
    return {
        "kings": kings.analyse(curated.load_kings()),
        "judges": kings.analyse_judges(curated.load_judges()),
        "spans": spans.analyse(curated.load_json("timeline")),
        "instability": instability.backtest(instability.build_panel(curated.indicator_rows())),
    }


def main() -> None:
    curated.RESULTS_DIR.mkdir(exist_ok=True)
    for name, result in compute().items():
        path = curated.RESULTS_DIR / f"{name}.json"
        path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
