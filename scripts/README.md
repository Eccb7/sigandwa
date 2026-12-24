# Scripts Directory

All utility scripts for the Sigandwa system.

## 🚀 Setup Scripts

- `../setup.sh` - Main system setup (run first)
- `../data/seed/seed_db.py` - Load the core data set (run by `setup.sh`, safe to repeat)
- `setup_database.py` - Create tables without Alembic; `--reset` drops all data first
- `setup_llm.sh` - Install LLM components
- `setup_llm_cpu.sh` - CPU-only LLM setup
- `setup_llm_venv.sh` - Create LLM virtual environment

## ▶️ System Control

- `start_system.sh` - Start all services
- `stop_system.sh` - Stop all services

## 📊 Data Management

- `import_ussher_data.py` - Import Ussher Annals chronology
- `generate_training_data.py` - Generate LLM training datasets
- `parse_ussher_annals.py` - Parse Ussher source text
- `seed_indicators.py` - Seed indicator data
- `seed_prophecy_data.py` - Seed prophecy data

## 🔗 Links

- `link_patterns.py` - Link events to patterns
- `link_prophecies.py` - Link prophecies to events

## ⚠️ Do not run

- `seed_prophecies.py`, `seed_prophecies_direct.py` - Delete every prophecy and then fail, because
  they write to a column that does not exist

## 🧪 Testing

Automated tests are in `backend/tests`. `test_system.py` is out of date: it calls endpoints that
do not exist.


- `test_system.py` - System integration tests
- `test_system_status.py` - Quick health check
- `test_llm.sh` - Test LLM functionality
- `verify_integration.sh` - Verify biblical source integration

## 🎬 Demos

- `demo_phase4.sh` - Phase 4 demonstration
- `demo_phase5_graph.sh` - Phase 5 graph demonstration

## Usage

All scripts should be run from the project root:

```bash
# From project root
cd sigandwa

# Run any script
./scripts/verify_integration.sh
python3 scripts/generate_training_data.py
```
