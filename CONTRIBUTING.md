# Contributing

Thanks for helping. Lockframe is early (pre-alpha), so the roadmap in the README is the best guide to what's useful right now.

## Setup

```bash
# Python package (needs uv: https://docs.astral.sh/uv/)
uv sync
uv run pytest

# Report viewer (needs Node 22)
cd viewer
npm ci
npm test
npm run dev
```

## Before you open a pull request

```bash
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run pytest
uv run python scripts/export_schema.py --check
cd viewer && npm run check:types && npm run typecheck && npm test
```

## Ground rules

- **Scores decide, AI notes explain.** Nothing an LLM returns may create, remove or change a flag. See `docs/adr/0001-scores-decide-not-llm.md`.
- **Scoring stays pure.** Code in `src/lockframe/score/` takes arrays and returns results. No file, network or model access.
- **Every model is pinned.** New models go in `src/lockframe/models/models.toml` with a SHA-256 hash and license. Models that don't allow commercial use aren't accepted.
- **The report schema is a contract.** Change `src/lockframe/report/schema.py`, then run `scripts/export_schema.py` and `npm run gen:types` in `viewer/`. Breaking changes bump `schema_version`.
- **No real people in test data.** Lockframe Bench uses only original, fictional characters.
