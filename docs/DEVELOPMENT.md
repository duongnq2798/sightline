# Development

For anyone changing the code. Install Sightline first as in [Run it locally](../README.md#run-it-locally), and read [AGENTS.md](../AGENTS.md): its rules apply to people and to coding agents.

## Everyday commands

Run these from the repository folder with the virtual environment active.

| Command | What it does |
|---|---|
| `python -m sightline serve` | API and built app at `http://127.0.0.1:8765` |
| `python -m sightline serve --port 8766` | The same on another port |
| `python -m sightline check` | Finds the data, tests nine rules on the store, and fails if a data file is tracked by Git |
| `python -m sightline warm --opponents 8` | All floor plans, and findings on the three most-played maps of Cloud9, Cloud9 GC and their eight most frequent opponents |
| `python -m sightline build` | Builds the store from the official data. Stop `serve` first and start it again afterwards |
| `python -m sightline build --limit 5` | Builds from the first 5 series only, to try a parser change. **It replaces the store**, so set `SIGHTLINE_CACHE_DIR` to another folder first |
| `python -m sightline build --feeds <folder>` | Builds from your own GRID files ([OWN_DATA](OWN_DATA.md)) |
| `python -m pytest` | Python tests |

In `web/`:

| Command | What it does |
|---|---|
| `npm run dev` | Dev server with hot reload; sends `/api` to port 8765, so keep `serve` running |
| `npm run build` | Type-check, then the production build in `web/dist/` |
| `npm test` | Frontend tests (Vitest) |
| `npm run lint` | oxlint |

In PyCharm, serve, tests, check and warm are shared run configurations, and `api.http` calls the API.

## Settings

Environment variables; all optional.

| Variable | Default | Purpose |
|---|---|---|
| `STL_DATA_DIR` | `../stl-hackathon-2026-grid-starter` | Where the official data is |
| `SIGHTLINE_CACHE_DIR` | `.cache` | Where the store and stored results go |
| `SIGHTLINE_HOME_TEAMS` | `79=Cloud9,3429=Cloud9 GC` | The teams that get self-scout, as `id=name` pairs |
| `SIGHTLINE_HOME_LABEL` | `Cloud9`, or the first name in `SIGHTLINE_HOME_TEAMS` | Their short name in the menus |

For one terminal window, for example before a test build:

```powershell
$env:SIGHTLINE_CACHE_DIR = "D:\sightline-test"
```

```bash
export SIGHTLINE_CACHE_DIR=/tmp/sightline-test
```

There are no secrets and no API keys.

## Tests

433 pytest tests and 142 Vitest tests. They need no GRID data: `tests/feedkit.py` writes feeds in GRID's format with invented IDs, and `tests/synthstore.py` builds a small store. Line coverage of `sightline/` was 94% when last measured (2026-12-14):

```bash
coverage run --source=sightline -m pytest
coverage report
```

The Vitest suite tests number formatting, cards, pins and the match sheet without a browser. Percentages are printed by Python and by the app; both are tested against the same table, `web/src/pct_cases.json`.

## Changing the analysis

1. Write a test that fails without your change.
2. Change the code in `sightline/analysis/`.
3. Raise `ANALYSIS_VERSION` in `sightline/api/cache.py`, or the app will keep showing the old answers.
4. If a finding's wording or fields change, update `web/src/api.ts`.
5. Check the numbers on the real store, and open some of the rounds in the replay.
6. Update the documents that quote the numbers.

Rules that are not negotiable: every rate keeps its count and interval, a difference in win rate is never called a cause, and no language model takes part in the analysis.

## Before you commit

```bash
python -m pytest
python -m sightline check
cd web
npm run build
npm test
```

Never commit GRID data, exports of it, or screenshots of the app. The documents quote a few example counts, and that is all. `check` catches data files; it cannot catch a screenshot.

## Diagrams

The diagrams are drawn by a script, so they can be changed and reviewed like code:

```bash
pip install fonttools brotli
python docs/diagrams/build_diagrams.py          # writes the SVG files
```

For the PNG copies, also `pip install playwright`, run `playwright install chromium`, and add `--png`. The script reads the fonts from `web/node_modules`, so run `npm ci` in `web/` first. It stops if text leaves its box, if two things overlap, or if a line crosses a box it does not belong to. Look at the result anyway.

| File | Shows |
|---|---|
| `system-architecture.svg` | What runs and what is stored |
| `component-architecture.svg` | The modules and who uses whom |
| `data-flow.svg` | One cast's way from the feed to a finding |
| `finding-rules.svg` | How a setup is judged, labelled and ranked |
| `sequence-diagram.svg` | A request, with and without the cache |
| `user-flow.svg` | A coach's path through the app |
| `finding-anatomy.svg` | The parts of a finding |
| `hero.svg` | The banner in the README |

## Contributing

Bug reports and pull requests are welcome. Say what you did, what you saw and what you expected; for a wrong number, name the team, map, side and round. Please keep GRID data and app screenshots out of issues and pull requests.
