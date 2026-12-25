# How the data is made

## Timeline (`data/curated/timeline.json`)

106 events. An event can have two dates:

- `ussher`: from the Annals of the World. `annals_entry` gives the numbered entry, and a test checks
  that the entry carries that year. A date worked out from other entries says how in `basis`.
- `modern`: from the named source. A debated date has a range (`year_min`, `year_max`).

BC years are negative and there is no year 0, so 457 BC to AD 27 is 483 years. Use
`app.chronology.years` for arithmetic.

`bible` lists the passages that report the event. `interpretations` and `evidence` each name a source.
Evidence has been entered for 29 events so far. An event without any has not been looked at yet; it
does not mean that nothing exists.

## Prophecies (`data/curated/prophecies.json`)

Each passage has several interpretations. Each interpretation names its tradition and source, says
which part of the passage it ties to which event, and lists any counts of years. Tests check the
arithmetic. No interpretation gets a score.

## Kings (`data/curated/kings.csv`)

39 reigns, one row each. Every judgement cites a verse, and tests compare them with the text.

| Column | Rule |
|---|---|
| `reign_*` | The length the Bible gives, not the length worked out from dates |
| `verdict` | `good` if the text says the ruler did right, even with reservations. `evil` if it says evil. `mixed` for Jehu, who is praised and faulted. `none` if no verdict is given |
| `end` | `killed` (murdered or died in battle), `deposed`, `suicide` or `natural`. Killed, deposed and suicide count as violent ends |
| `defeat` | `yes` if the text reports land, towns, tribute, treasure, captives or the ruler lost to an enemy, or a subject nation breaking away, during the reign |
| `modern_*` | Edwin Thiele's dates |
| `ussher_start` | From the Annals entry in `annals_entry` |

## Judges (`data/curated/judges.csv`)

Years of oppression and of peace or rule, as the book of Judges states them.

## Source texts (`data/sources`)

| File | Made from | Script |
|---|---|---|
| `annals.jsonl.gz` | The text file of the Annals in `docs/`. Each printed year is checked against the Julian Period year beside it | `data/tools/build_annals.py` |
| `kjv.tsv.gz` | eBible.org | `data/tools/fetch_sources.py` |
| `indicators.csv.gz` | World Bank, IMF and UCDP | `data/tools/fetch_sources.py` |

## Tests of claims (`data/results`)

`python -m app.cliodynamics.run`, in `backend`, writes these:

- **kings**: evil against good kings. Violent ends and defeats use Fisher's exact test. Reign length
  uses a permutation test. All are one-sided, because the claim has a direction.
- **judges**: whether the years in Judges can follow one another.
- **spans**: how many pairs of events lie 70, 490, 1,260 and so on years apart, compared with
  ordinary numbers of about the same size. It uses the modern dates.
- **instability**: whether population pressures improve forecasts of armed conflict. A logistic
  model learns from outcomes up to 2009 and is scored on later years. Ranges come from resampling
  whole countries.

Each result carries its own caveats, which the website shows beside it.
