# Sigandwa: Biblical Cliodynamic Analysis System

A platform for analyzing civilizational patterns through Biblical chronology and historical continuation, enabling conditional trajectory simulation based on millennia of precedent.

## System Purpose

- Uses Biblical historical record and prophetic texts as primary dataset
- Treats Biblical chronology as continuous, authoritative timeline (Creation → Present)
- Identifies recurring civilizational, geopolitical, and institutional patterns
- Compares current indicators with those patterns, without forecasting

## Core Principles

- Prophecy treated as conditional historical projection
- Explicit cause-effect modeling
- No hard predictions; only scenario trajectories and risk convergence
- No theology, belief enforcement, or modern ideology injection

## Architecture

### Backend (`backend/`)
- **Language**: Python 3.11 or 3.12
- **Framework**: FastAPI
- **Data Validation**: Pydantic

### Databases
- **PostgreSQL**: Chronological timeline, events, patterns
- **Neo4j**: Empire relationships, prophecy-fulfillment graphs

### Frontend (`frontend/`)
- **Framework**: Next.js
- **Visualization**: D3.js

## Modules

1. **Chronology Engine** — Unified timeline with uncertainty ranges
2. **Event Ontology** — Normalized Biblical and historical events
3. **Pattern Library** — Rise, decline, collapse, recapitulation templates
4. **Prophecy-Fulfillment Mapper** — Links prophetic texts to historical outcomes
5. **Simulation Engine** — Conditional trajectory modeling
6. **Insight Layer** — Explanations grounded in historical precedent

## Quick Start

### Prerequisites
- Python 3.11 or 3.12
- Docker & Docker Compose
- Node.js 18+ (for frontend)

### Setup

```bash
# Clone repository
git clone git@github.com:Eccb7/sigandwa.git
cd sigandwa

# Start databases
cp .env.example .env
docker compose up -d

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create the tables and load the core data
alembic upgrade head
python ../data/seed/seed_db.py

# Start API server
uvicorn app.main:app --reload

# Setup frontend (in separate terminal)
cd frontend
npm install
npm run dev
```

### API Documentation

Once running, visit:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Frontend: http://localhost:3000

## Project Status

Sigandwa is an early prototype. It stores and displays a timeline, patterns and prophecy links.
It does **not** forecast anything, and none of its patterns has been tested against history.

| Part | State |
|---|---|
| Timeline | Works. 96 core events; `scripts/import_ussher_data.py` adds 7,302 more from Ussher (up to AD 73), extracted automatically and not proofread |
| Patterns | 6 templates, 13 linked events. Links are editorial judgements |
| Prophecies | 6 prophecies, 12 links. Confidence figures are an editor's ratings, not calculations |
| Simulation | Shows how far current indicators match each template, and what is unmeasured. Gives no risk score, likelihood or confidence |
| World indicators | 25 readings entered by hand, not checked against the sources they name |
| Graph (Neo4j) | Works from the PostgreSQL data. Not covered by automated tests |
| Chat | Runs a small local model with timeline search. Answers can be wrong |
| Access control | None, except the raw graph query and graph reset, which need `ADMIN_API_KEY`. Do not expose the API to the internet |

The `docs/PHASE_*` files are development logs from earlier versions and claim more than this.

### Dates

Years are negative for BC. There is no year 0, so use `app.chronology.years` for arithmetic
(457 BC to AD 27 is 483 years, not 484). The core timeline mixes Ussher's dates with modern ones:
for example it puts the fall of Jerusalem in 586 BC, where Ussher has 588 BC.

### Tests

```bash
cd backend && pytest
cd frontend && npm run build
```

## Data Summary

### Timeline Coverage
- **Biblical Era**: -4004 (Creation) → 2025 (Present)
- **Total Events**: 96 chronological events
- **Eras Covered**: 18 distinct chronological periods

### Key Datasets
1. **Creation → Flood** (-4004 to -2348) — Foundational events
2. **Patriarchs** (-1921 to -1706) — Abraham through Jacob's migration
3. **Exodus & Conquest** (-1491 to -1426) — Deliverance and settlement
4. **United Monarchy** (-1095 to -975) — Saul, David, Solomon
5. **Divided Kingdom** (-975 to -586) — Israel and Judah
6. **Exile & Restoration** (-605 to -445) — Babylon, return, rebuilding
7. **New Testament** (4 BC - 70 AD) — Christ, early church, diaspora
8. **Modern Era** (1948-2025) — Israel restoration, contemporary events

## Documentation

- **[API Reference](docs/API.md)** — Endpoint documentation with examples
- **[Architecture](docs/ARCHITECTURE.md)** — System design and data flow
- **[Deployment Guide](docs/DEPLOYMENT.md)** — Setup, troubleshooting, production
- **[Contributing](CONTRIBUTING.md)** — Guidelines for contributions

## Technology Stack

**Backend**
- Python 3.11 or 3.12 with FastAPI
- Pydantic for validation
- SQLAlchemy ORM
- Alembic migrations

**Databases**
- PostgreSQL 15 (timeline, events, patterns)
- Neo4j 5.15 (graph relationships)

**Testing**
- pytest with coverage
- SQLite for test database

**DevOps**
- Docker Compose
- Automated setup script

## Use Cases

1. **Historical Research** — Query events by era, type, or actor
2. **Pattern Analysis** — Identify recurring civilizational cycles
3. **Analog Discovery** — Find historical parallels to current events
4. **Timeline Visualization** — Generate interactive chronologies
5. **Prophecy Study** — Track fulfillment across eras
6. **Scenario Notes** — Record which patterns a set of indicators matches

## API Examples

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Get all events in the Exile period
response = requests.get(f"{BASE_URL}/chronology/events", params={"era": "EXILE"})
events = response.json()

# Find contemporaneous events (within 10 years)
response = requests.get(f"{BASE_URL}/chronology/events/42/contemporaneous")
related = response.json()

# Get timeline summary
response = requests.get(f"{BASE_URL}/chronology/summary")
summary = response.json()
print(f"Total events: {summary['total_events']}")
```

## Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Code standards
- Data quality guidelines
- Pull request process
- Community guidelines

Focus areas:
- Historical accuracy
- Pattern identification
- Code quality
- Documentation

## Roadmap

1. Attach a source, a date range and a named chronology to every event
2. Separate what the text says, how a tradition interprets it, and outside evidence
3. Add measurable variables over time, starting with structural-demographic theory
4. Build and test a dataset of the kings of Israel and Judah
5. Test every model on past outcomes before showing any forecast

## Acknowledgments

- **James Ussher** — Chronology framework (Annals of the World, 1650)
- **Peter Turchin** — Cliodynamics methodology
- **Daniel's Prophecy** — Empire succession framework
- Open source community

## License

MIT — See [LICENSE](LICENSE) for details

## Contact

- **GitHub**: https://github.com/Eccb7/sigandwa
- **Issues**: https://github.com/Eccb7/sigandwa/issues
- **Discussions**: https://github.com/Eccb7/sigandwa/discussions

---

**Note**: This is an analytical platform, not a theological system. It models historical patterns without date-setting predictions or ideological interpretation.
