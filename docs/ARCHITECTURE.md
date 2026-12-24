# Architecture

How Sightline is put together, and why. For the counting rules themselves see [ANALYTICAL_METHODOLOGY](judging/ANALYTICAL_METHODOLOGY.md); for the data, [DATA_METHODOLOGY](judging/DATA_METHODOLOGY.md).

- [The system](#the-system)
- [The modules](#the-modules)
- [Ingest: from feed to store](#ingest-from-feed-to-store)
- [The store](#the-store)
- [From casts to a finding](#from-casts-to-a-finding)
- [Serving a request](#serving-a-request)
- [The web app](#the-web-app)
- [Decisions and their cost](#decisions-and-their-cost)
- [Where it runs](#where-it-runs)

## The system

<img src="diagrams/system-architecture.svg" width="100%" alt="System architecture: GRID feeds, ability supplements and rosters are read by the ingest pipeline into a local SQLite store; the analysis engine reads it, and a local API serves findings to the browser app, with a result cache.">

There are two phases. `python -m sightline build` runs once per data release: it reads every series file and writes one SQLite file. `python -m sightline serve` then answers from that file. Nothing writes to the store while the app runs.

## The modules

<img src="diagrams/component-architecture.svg" width="100%" alt="Component architecture: web/src calls sightline/api, which calls sightline/analysis, which reads the SQLite store that sightline/ingest writes.">

| Package | Files | Job |
|---|---|---|
| `sightline/ingest` | `feed.py` | Reads one series as a stream and turns it into rounds, casts, kills, positions and loadouts |
| | `build.py` | Runs `feed.py` over all series in a process pool, writes a temporary SQLite file, then moves it into place once `enrich.py` is done |
| | `enrich.py` | Copies `map` onto the large tables, adds composite indexes, runs `ANALYZE` |
| | `discover.py` | Finds GRID files in any folder (`.zip`, `.jsonl.zst`, `.jsonl.gz`, `.jsonl`) and rebuilds the game list from the feed |
| | `integrity.py` | Nine rules the finished store must satisfy, run by `python -m sightline check` |
| `sightline/analysis` | `scope.py` | Team × map × side × date → the rounds that count |
| | `setups.py` | Repeated utility: DBSCAN clusters and their league baselines |
| | `operator.py`, `attack.py`, `duels.py` | Operator habits, plant sites by buy, opening duels |
| | `findings.py` | Decides what clears the bar, fills the sentence templates, ranks |
| | `maps.py` | Floor plan from recorded positions, spawns, plant sites, place names |
| | `stats.py` | Wilson and Newcombe intervals, effective sample size, median intervals |
| | `store.py` | One read-only SQLite connection per thread |
| `sightline/api` | `app.py`, `cache.py` | Eleven GET routes, input checks, the result cache, the built web app |
| `sightline/catalog` | | Ability names and classes, weapons, callouts |
| `web/src` | | The React app |

## Ingest: from feed to store

<img src="diagrams/data-flow.svg" width="100%" alt="Data flow: a feed event is filtered to games that count, put on the round clock, joined to position and aim, stored, scoped, counted, compared and shown as a finding.">

- **Streaming.** Python 3.14's `compression.zstd` reads each `.jsonl.zst` line by line, so no series is loaded into memory whole.
- **Only games that count.** `(session, game_id)` pairs come from `meta/games.csv`. A game that is not in the list is never stored. Games GRID marks invalid are stored with `valid = 0` and left out of every view and total.
- **Restored rounds.** When a match goes back to an earlier round, the feed plays that round again. The replay replaces the first attempt, so no round is counted twice (16 rounds in this data).
- **Round clock.** t is seconds since the end of the buy phase. Casts made during the buy phase are held until the round closes, so they get a negative t and the right agent.
- **Position and aim.** Each cast is joined to the ability supplement by its event ID, which gives the caster's 3D position, view vector and sample quality. That covers 99.6% of casts. The rest keep the 2D position from the feed and have no aim.
- **Temporary file first.** The build fills a temporary file, adds the map column and the indexes to it, and only then moves it into place. A build that is interrupted leaves the old store in use.

The full build reads 856 series into 42,556 rounds, 1,403,552 casts, 297,572 kills and 4,982,868 positions, with 0 series errors, in about 10 minutes on 8 cores.

## The store

| Table | One row per | Key columns |
|---|---|---|
| `series`, `games` | series, game | event, stage, map, teams, `valid`, `low_rate` |
| `rounds` | game × round | attacking and defending team, winner, win type, loadout values, plant position, time and player |
| `round_players` | game × round × player | side, agent, primary weapon, loadout, spawn position, death time, Operator pickup time |
| `casts` | ability event | player, team, side, agent, ability, slot, t, x/y/z, view vector, quality |
| `kills` | kill event | killer and victim, weapon, both positions, opening-kill flag |
| `samples` | recorded position | player, side, t, x/y, the event it came from |
| `teams`, `players`, `build_info` | team, player, key | names; build time, counts and errors |

`map` is repeated on the large tables, with composite indexes such as `casts(map, side, ability)`, so counting the whole league for a baseline is an index scan rather than a join.

## From casts to a finding

<img src="diagrams/finding-rules.svg" width="100%" alt="How a repeated setup becomes a ranked finding: casts are grouped by spot, kept only when frequent and seen in at least three games, compared with other teams, labelled and weighted.">

The same circle rule counts the scouted team and the league (`setups.in_circle`), so the two rates can be divided. Operator, attack and opening-duel findings have their own bars, listed in [ANALYTICAL_METHODOLOGY](judging/ANALYTICAL_METHODOLOGY.md). Every sentence is a template in `findings.py`; no language model is called anywhere in the product.

## Serving a request

<img src="diagrams/sequence-diagram.svg" width="100%" alt="Sequence: the app asks for findings, the API answers from the result cache or computes once, and a round replay is read straight from the store.">

- The cache key is a hash of the route, its parameters, the store's build time and `ANALYSIS_VERSION`. Rebuilding the store or changing the analysis therefore makes every old answer unreachable; nothing has to be cleared by hand.
- When two identical requests arrive together, one computes and the other waits for it.
- Findings for one team and map take 3–8 seconds the first time and about 50 ms from the cache. `python -m sightline warm` computes the likely ones ahead of time.

The routes are described in [API.md](API.md).

## The web app

- No UI kit and no chart library. Marks are SVG, computed from the API's numbers; the floor plan is a small raster built from recorded positions.
- One `MapView` turns world centimetres into map cells, and every overlay uses it.
- `web/src/api.ts` types every response by hand. Once a field is changed there, the type-check finds every place that used it.
- Team, map, tab, recency and pins live in the browser's local storage. Pins remember which analysis made them; when that changes, the match sheet fetches the current numbers before it prints.
- Fonts are bundled. The app makes no request except to its own server.
- The JavaScript bundle is 92 kB gzipped.

## Decisions and their cost

| Decision | Why | What it costs |
|---|---|---|
| Runs on the user's machine | The GRID data licence forbids publishing the data or anything derived from it | No public link to click; the first build takes about 10 minutes |
| SQLite, one file | Nothing to install or run; read-only is enforced by the connection | One machine at a time |
| Python 3.14 | Zstandard is in the standard library, so reading the feeds needs no extra package | A recent Python is required |
| DBSCAN with fixed radii | Finds spots without being told how many there are, and leaves stray casts out | The radii are the same on every map |
| Templates, not a language model | Every number in a sentence is one that was counted | The wording is plain and repeats |
| Wilson intervals at an effective sample size | Rounds of one game are alike; a habit that swings from game to game should look less certain | Intervals are wide on few games, and shown that way |
| Compare with every other team | "Often" means little when the whole league does it | A baseline needs at least 20 comparable rounds |

## Where it runs

There is no deployment diagram because there is no deployment: one Python process on `127.0.0.1:8765` serves both the API and the built app, and the only state on disk is the `.cache/` folder. The current selection and the pins are in the browser. The dashed box in the first diagram is the whole of it.

The diagrams are generated by [`docs/diagrams/build_diagrams.py`](diagrams/build_diagrams.py); see [DEVELOPMENT.md](DEVELOPMENT.md#diagrams).
