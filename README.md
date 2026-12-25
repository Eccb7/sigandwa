# Sigandwa

Biblical history and cliodynamics, with sources.

Cliodynamics studies history with measurements and tested models. Sigandwa applies that to the
history the Bible tells. Three things are kept apart everywhere:

1. **Text**: what the Bible says, quoted from the King James Version
2. **Interpretation**: how a named tradition reads it, with its source
3. **Evidence**: what records outside the Bible show

Claims about history are tested, and the result is reported whichever way it falls.

## What is in it

| Page | Contents |
|---|---|
| Timeline | 106 events from Creation to today. Biblical events carry Ussher's date and a modern one with its range, where each exists |
| Kings | All 39 reigns of Israel and Judah, coded for verdict, end and defeat with the verse for each |
| Prophecies | 8 passages from Daniel, Isaiah and Jeremiah, each read by several traditions |
| Patterns | 7 cycles the Bible suggests, held as hypotheses |
| Cliodynamics | Backtests, a simulation of how states collapse, and statistics by country |
| Bible and Annals | Search of the King James Version and 6,988 entries of Ussher's Annals of the World |
| Connections | How events, prophecies and patterns are linked |

"Ask the sources" answers questions by quoting these sources.

## What the tests found

| Claim | Result |
|---|---|
| Evil kings of Judah were more often killed or deposed | Not supported: 5 of 11, against 3 of 8 good kings (p = 0.55) |
| Evil kings of Judah were more often defeated | Not supported: 8 of 11, against 4 of 8 (p = 0.30) |
| Evil kings of Judah reigned for a shorter time | Supported: 11.3 years on average, against 32.9 (p = 0.005). The writers knew how each reign ended when they judged it |
| Population pressures help to foresee armed conflict | Not supported: accuracy on 2009 to 2021 stayed at 0.82 with or without them |

No forecasts are shown, because no model here has earned them.

## Run it

You need Linux, Docker, Python 3.10 to 3.12, and Node.js 20.9 or later.

```bash
./setup.sh          # once
./start_system.sh   # website at http://localhost:3000, API at http://localhost:8000/docs
./stop_system.sh
```

On a Mac or Windows, turn on host networking in Docker Desktop first, or use your own PostgreSQL and
set its address in `.env`.

After pulling a new version, run `./setup.sh` again. It updates the database and keeps events that
you added.

### Optional: answers written by a language model

Without this, chat quotes the best matching sources. With it, a small model on your computer writes
a sentence or two from them. It is small and can mix up dates and names, so the sources are always
shown beside its answer. It needs a C++ compiler, 730 MB of disk and about 1 GB of memory.

```bash
cd backend
venv/bin/pip install -r requirements-llm.txt
venv/bin/python -m app.llm.model
```

### Optional: Neo4j

The website does not need it. To explore the links with Cypher, set `ADMIN_API_KEY` in `.env`, start
it with `docker compose --profile neo4j up -d`, and call `POST /api/v1/graph/neo4j/export`.

### Putting it online

It is built to run on your own computer. Reading is open to anyone who can reach the API, and there
is no limit on requests. Before exposing it, change the database password, set `ALLOWED_ORIGINS`,
and put it behind a server that handles HTTPS and limits requests.

## How it is organised

| Folder | Contents |
|---|---|
| `data/curated` | The timeline, prophecies, patterns, kings, judges and sources, as JSON and CSV. **Edit these** |
| `data/sources` | The Bible, the Annals and country statistics, built by `data/tools` |
| `data/results` | Test results, built by `python -m app.cliodynamics.run` in `backend` |
| `backend` | FastAPI and PostgreSQL |
| `database` | Database migrations |
| `frontend` | The website, in Next.js |
| `docs` | [How the data is made](docs/DATA.md), source books, and an [archive](docs/archive) of old notes |

To change or add data, see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

The code is under the [MIT License](LICENSE). The books in `docs/` belong to their authors and
publishers, and the data keeps the terms of its sources (see `data/curated/sources.json`).
