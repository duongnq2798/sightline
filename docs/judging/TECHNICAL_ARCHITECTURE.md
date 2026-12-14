# Technical architecture

```
stl-hackathon-2026-grid-starter/            (official data, cloned by the judge, never copied into this repo)
  val/<series>/*.jsonl.zst                   GRID event feed, one envelope per line
  val-ability-supplements/...                caster position, view vector and sample quality per ability event
  meta/{games,rosters,teams,players,characters}.csv

sightline/ingest      feed.py    stream-parse one series → typed records (rounds, casts, kills, positions, loadouts)
                      build.py   process pool over 857 series → temp SQLite → atomic rename
                      enrich.py  denormalise map onto hot tables + composite indexes + ANALYZE
                      discover.py  read any folder of GRID files (.zip/.zst/.gz/.jsonl); rebuild the game list from the feed
                      integrity.py store invariants, run by `python -m sightline check`
        │
        ▼
.cache/sightline.sqlite   (git-ignored, read-only at serve time)
        │
sightline/analysis    store.py   thread-local read-only connections (sqlite URI mode=ro)
                      scope.py   team × map × side × date → rounds in scope with side, result and opponent
                      maps.py    data-derived floor plan raster, spawns, plant-site clusters, forwardness
                      setups.py  DBSCAN utility setups + league baselines (lru-cached numpy arrays)
                      operator.py, attack.py, duels.py, findings.py, stats.py
        │
sightline/api         app.py     FastAPI, 11 read-only GET endpoints (with /api/health) + the built SPA
                      cache.py   result cache: memory + .cache/results/*.json, keyed by (endpoint, params,
                                 store build stamp, ANALYSIS_VERSION); concurrent identical requests share one computation
        │
web/                  React 19 + TypeScript, Vite build served by the same process at http://127.0.0.1:8765
```

## Ingest

- **Streaming.** Python 3.14's `compression.zstd` reads each `.jsonl.zst` line by line; nothing loads a whole series into memory.
- **Valid games only.** `(session, game_id)` pairs come from `meta/games.csv`; events from rolled-back sessions are dropped.
- **Time alignment.** Round time t = seconds since the end of freeze time. Casts that arrive during the buy phase are buffered and resolved when the round closes, so they get a negative t and the right agent.
- **Supplement join.** Each ability event is joined by its event ID to the ability supplement, which gives the caster's 3D position, view vector and sample quality (99.6% of casts, `precise = 1`). The rest fall back to the 2D position in the GRID event, without aim.
- **Build.** Full build: 857 series → 42,556 rounds, 1.40 M casts, 298 k kills, 5.0 M positions, in about 16 minutes on 8 workers, 0 series errors.

## Store schema (main tables)

| Table | Grain | Key columns |
|---|---|---|
| `series`, `games` | one row per series / game | event, stage, map, teams, `valid`, `low_rate` |
| `rounds` | game × round | attacking/defending team, winner, win type, loadout values, plant position/time/player |
| `round_players` | game × round × player | side, agent, primary weapon, loadout, spawn position, death time, Operator pickup time |
| `casts` | ability event | player, team, side, agent, ability, slot, t, x/y/z, view vector, quality |
| `kills` | kill event | killer/victim and teams, weapon, both positions, opening kill flag |
| `samples` | recorded position | player, side, t, x/y, source event type |

`map` is denormalised onto `casts`, `round_players`, `samples`, `kills` and `rounds`, with composite indexes such as `casts(map, side, ability)`, so league baselines are index scans.

## Serving

| Endpoint | Returns |
|---|---|
| `GET /api/meta` | build stamp, totals, maps, teams, Cloud9 team IDs and their opponents |
| `GET /api/teams/{id}` | maps played, roster with agents, recent games |
| `GET /api/map/{map}` | floor-plan raster (base64 uint8), spawns, plant sites |
| `GET /api/findings?team&map&self_scout&last_n` | ranked findings with evidence rounds |
| `GET /api/scope?team&map&last_n` | games in scope: count, total on the map and date range |
| `GET /api/setups?team&map&side&classes` | all utility setups with baselines |
| `GET /api/operator?team&map` | Operator profile per side |
| `GET /api/attack?team&map&last_n` | plant patterns by economy |
| `GET /api/round/{game}/{round}` | every event in one round, for the replay |
| `GET /api/catalog/abilities` | ability → agent, name, utility class |

Cold timings on a laptop: findings for one team and map 3–8 s, floor plan up to 8 s; cached responses about 50 ms. `python -m sightline warm` precomputes the Cloud9-relevant set.

## Frontend

- No UI framework or chart library: SVG and a canvas-encoded raster, so every mark is computed from API data.
- Typed API client (`web/src/api.ts`) mirrors the Python response shapes.
- One map component (`MapView`) with a projection from world centimetres to raster cells; all overlays share it.
- Self-hosted fonts (Barlow Condensed, Inter, JetBrains Mono) via Fontsource; no network calls other than `/api`.
- Production bundle: 86 kB of JavaScript, gzipped.
- Tests: Vitest (`cd web && npm test`, 122 tests) checks the formatting helpers in `web/src/format.ts` that print every number, and renders `RateBar` and `FindingCard` to static HTML with `react-dom/server` to check the printed fraction, counts label, 95% CI and league share. No browser is needed; the props are built by hand.

## Licensing guardrails in code

- `.gitignore` excludes the data repository, every data and store format (`*.zst`, `*.jsonl`, `*.sqlite`, `*.parquet`…), `.cache/` and build output.
- `python -m sightline check` fails if any such file is tracked by Git.
- Tests use synthetic inputs only: 420 pytest tests (94% line coverage of `sightline/`, 98% of the API module, coverage measured 2026-12-14) and 138 Vitest tests. Percentages are printed by one rule in Python (`findings._pct`) and the app (`pct`), checked on one case table (`web/src/pct_cases.json`).
