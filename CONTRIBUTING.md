# Contributing

## Rules for data

1. Every date, interpretation and piece of evidence names a source from `data/curated/sources.json`.
2. Text, interpretation and evidence stay apart. An interpretation names the tradition that holds it.
3. An uncertain date has a range. Do not choose one side of a debate and hide the other.
4. Code cases by the written rule in [docs/DATA.md](docs/DATA.md), not by how you want a test to end.
5. No dates for the end of the world, and no forecast from a model that has not beaten a plain one on
   events it had not seen.

## Change the data

1. Edit the files in `data/curated`. Years are negative for BC, and there is no year 0.
2. Check and load them:

   ```bash
   cd backend
   venv/bin/pytest                           # checks verses, years and Annals entries against the texts
   venv/bin/python -m app.cliodynamics.run   # only if kings, judges or dates changed
   venv/bin/python ../data/seed_db.py
   ```

3. Commit `data/results` too if it changed.

## Change the code

```bash
cd backend && venv/bin/ruff check --config pyproject.toml app tests ../data && venv/bin/pytest
cd frontend && npm run lint && npm run build
```

A change to a table needs a migration: `alembic revision --autogenerate -m "what changed"` in
`backend`. The same checks run on GitHub for every push.
