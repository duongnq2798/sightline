# Rules for coding agents in this repository

Sightline turns official GRID VALORANT match data into opponent tendencies with evidence. These rules apply to any agent (JetBrains Air, Junie, Claude Agent, Codex) and to people.

## Never

- **Commit GRID data or anything derived from it**: `.zst`, `.jsonl`, `.sqlite`, `.parquet`, anything under `.cache/` or the sibling `stl-hackathon-2026-grid-starter/` folder. The data license forbids redistribution. Run `python -m sightline check` before every commit; it fails if a data file is tracked.
- **Invent or simulate data and present it as real.** Tests use synthetic feeds from `tests/feedkit.py` with made-up IDs; the app shows only counted rounds.
- **Claim a tool, test or result that did not happen**, in code comments, docs, commit messages or `AI_SHOWCASE.md` / `docs/JETBRAINS.md`.
- Put a language model in the analysis path. Findings are templates filled by counted rounds.

## Always

- Every rate carries its count and a Wilson 95% interval; small samples are labelled, not hidden.
- Correlation is called correlation ("rounds with this setup were won X% of the time"), never cause.
- After changing analysis code, bump `ANALYSIS_VERSION` in `sightline/api/cache.py` so cached results are recomputed.
- Run the tests (`python -m pytest`), the frontend type-check (`cd web && npm run build`) and the frontend tests (`cd web && npm test`) before calling work done.
- Docs state numbers read from the built store, not from memory.

## Layout

| Path | What |
|---|---|
| `sightline/ingest/` | feed parser, store build, feed-folder discovery, store invariants |
| `sightline/analysis/` | scope, setups (DBSCAN), Operator, attack patterns, findings, statistics |
| `sightline/api/` | FastAPI app and the versioned result cache |
| `web/src/` | React + TypeScript app |
| `tests/` | pytest suite, synthetic inputs only |
| `docs/judging/SELF_REVIEW.md` | verified open issues: the current work list |

## Run

```powershell
.venv\Scripts\python -m sightline serve     # http://127.0.0.1:8765
.venv\Scripts\python -m pytest
.venv\Scripts\python -m sightline check
```

In PyCharm the same commands are the shared run configurations `Sightline: serve`, `Sightline: tests`, `Sightline: check` and `Sightline: warm cache`.
