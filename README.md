<p align="center">
  <img src="docs/diagrams/hero.svg" width="100%" alt="Sightline: what a VALORANT team repeats, counted, with the rounds to prove it. 817 series, 1,983 games, 40,595 rounds.">
</p>

<p align="center">
  <a href="https://youtu.be/VdsZnRQ_pV8"><b>Watch the demo (2:55)</b></a> ·
  <a href="#run-it-locally"><b>Run it</b></a> ·
  <a href="docs/USER_GUIDE.md">User guide</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture</a> ·
  <a href="docs/API.md">API</a> ·
  <a href="AI_SHOWCASE.md">How AI was used</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-c6f24a?labelColor=17171a" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/python-3.14%2B-2fb4be?labelColor=17171a" alt="Python 3.14 or newer">
  <img src="https://img.shields.io/badge/react-19-2fb4be?labelColor=17171a" alt="React 19">
  <img src="https://img.shields.io/badge/runs-on%20your%20machine-ec8b3c?labelColor=17171a" alt="Runs on your machine">
</p>

**Sightline helps VALORANT coaches prepare for an opponent.** Pick a team and a map, and it lists what that team repeats: the utility they place from the same spot, where their Operator (the sniper rifle) fights, which site they hit on each kind of buy. Every habit comes with its count, how it compares with other teams, and the rounds it was counted from, which you can replay.

Built on official GRID match data for the Cloud9 × JetBrains *Sky's The Limit* Hackathon 2026, Category 1 (VALORANT).

## The problem

Scouting an opponent means hours of video to answer a few questions. Where does their Viper wall from? Where does their Operator stand early? Which site do they hit on a full buy? The answers are in the match data, but nobody can count 40,000 rounds by hand, and a hunch from three videos does not say whether a habit is theirs or simply how everyone plays the map.

## What Sightline does about it

It counts. For each habit it says how often, out of how many rounds, how sure that is, and how often other teams do the same. Frequent habits that other teams do not share rank highest, most of them with a suggestion for what to do about it. Habits everyone shares are marked *Map-standard* and moved down.

"The league" here means every other team in the data on the same map and side: VCT Americas 2025, Masters Toronto 2025, and Game Changers 2025 and 2026, which is 84% of the games.

<img src="docs/diagrams/finding-anatomy.svg" width="100%" alt="One real finding explained: NRG's Toxic Screen from A Sewer on Haven, 73% (30 of 41 rounds), against 12% for other teams, with the label, the call, the count per game and the rounds.">

Two examples from the data:

- **Preparing for NRG on Haven** (7 games, February to August 2025). On defense, their Viper sets the same wall, Toxic Screen, from one spot 14 m from B site (the nearest callout is A Sewer) in 30 of 41 rounds on Viper. That is 73%, and plausibly anywhere from 44% to 90% with this few games (the 95% interval). Other teams do it from that spot in 66 of 1,458 comparable rounds (5%), and anywhere within 8 m in 176 (12%).
- **Cloud9 looking at itself on Lotus** (13 games, January to August 2025). On attack, their Vyse sets the trap Shear by the attacker spawn in 50 of 79 rounds on Vyse (63%). Other teams use that exact spot in 148 of 3,601 rounds (4%) and the area around it in 673 (19%), so an opponent could learn to expect it.

Cloud9 and NRG have no 2026 games in this release. The app prints the games and dates in use at the top of every page.

## What a coach gets

| | What it shows | Why it helps |
|---|---|---|
| **Tendencies** | Habits ranked by how often they happen, at worst, and how unusual they are | Start with what matters, not with a spreadsheet |
| **Utility** | Where each ability is cast from again and again, when, and how alike the aim is | Know the wall or trap before it goes up |
| **Operator** | Who holds it, on which buys, where it fights and how far forward compared with other teams | Avoid the angle, or be ready for it |
| **Attack** | Where they plant on pistol, eco, half-buy and full-buy rounds, and how predictable that is | Set up the defense for the buy you expect |
| **Round replay** | Casts, kills, plant and recorded positions of any listed round | Check a claim in seconds |
| **Match sheet** | The findings you pinned, each with its map and the call, ready to print | Something short the players will read |
| **Self-scout** | The same analysis of your own team, worded as what an opponent could read | Fix your tells first |

<img src="docs/diagrams/user-flow.svg" width="100%" alt="User flow: pick a team, pick map and games, read what they repeat, open one habit, watch the round, pin what matters, print the match sheet.">

The [user guide](docs/USER_GUIDE.md) walks through each step.

## How it works

You supply the official data files. Sightline reads them once into a local database, then answers every question from there. Everything runs on one computer.

<img src="docs/diagrams/system-architecture.svg" width="100%" alt="System architecture: GRID feeds, ability supplements and rosters are read by the ingest pipeline into a local SQLite store; the analysis engine reads it, and a local API serves findings to the browser app, with a result cache.">

A repeated setup has to pass fixed rules before it is ranked, and is then compared with every other team in comparable rounds:

<img src="docs/diagrams/finding-rules.svg" width="100%" alt="How a repeated setup becomes a ranked finding: casts are grouped by spot, kept only when frequent and seen in at least three games, compared with other teams, labelled and weighted.">

More diagrams, the modules, the database and the reasons behind each choice are in [ARCHITECTURE](docs/ARCHITECTURE.md). The statistics are in [ANALYTICAL_METHODOLOGY](docs/judging/ANALYTICAL_METHODOLOGY.md).

## Why you can trust a number

- **Nothing is made up.** Each sentence is a fixed template filled with counts. No language model takes part in the analysis.
- **Uncertainty is shown.** Every habit has a 95% interval (Wilson), widened when a habit swings from game to game. A habit seen in fewer than 3 games is never ranked.
- **"Often" is compared with the league.** *Team-specific* means at least twice as often as other teams, at the exact spot and in the area around it.
- **A correlation is called a correlation.** Win rates with and without a setup come with that note, and are hidden below 10 rounds on either side.
- **The limits are listed** in the app under *What it can't see →* and in [KNOWN_LIMITATIONS](docs/judging/KNOWN_LIMITATIONS.md). The mistakes made while building it, and how each was caught, are in [AI_SHOWCASE](AI_SHOWCASE.md).

## Run it locally

The GRID data licence does not allow publishing the data or anything derived from it. That is why the data is not in this repository and there is no hosted version. Setting it up takes about 20 minutes, most of it waiting.

**You need** Python 3.14 or newer, Node 22.12 or newer (24 was tested), Git, and about 5 GB of free disk (2 GB of data, 2.3 GB for the database, 0.4 GB of packages).

**1. Get Sightline and, next to it, the official data.** Both folders must have the same parent.

```bash
git clone https://github.com/duongnq2798/sightline.git
git clone --filter=blob:none --sparse https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git
cd stl-hackathon-2026-grid-starter
git sparse-checkout set val val-ability-supplements meta
cd ../sightline
```

**2. Install.**

```bash
python3.14 -m venv .venv           # Windows: py -3.14 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1   Git Bash: source .venv/Scripts/activate
pip install -e ".[dev]"
cd web
npm ci
npm run build
cd ..
python -m sightline check          # should print "data dir : ... OK"
```

**3. Build the database** (about 10 minutes on 8 cores).

```bash
python -m sightline build
python -m sightline warm           # optional, about 1 minute: prepares the pages you are likely to open first
```

**4. Start it** and open <http://127.0.0.1:8765>.

```bash
python -m sightline serve
```

This is the production build: one process serves the API and the app. If something does not work, see [the fixes](docs/USER_GUIDE.md#if-something-goes-wrong).

### Settings

All optional, as environment variables.

| Variable | Default | Purpose |
|---|---|---|
| `STL_DATA_DIR` | `../stl-hackathon-2026-grid-starter` | Where the official data is |
| `SIGHTLINE_CACHE_DIR` | `.cache` | Where the database and stored results go |
| `SIGHTLINE_HOME_TEAMS` | `79=Cloud9,3429=Cloud9 GC` | The teams that get self-scout |
| `SIGHTLINE_HOME_LABEL` | `Cloud9`, or the first name in `SIGHTLINE_HOME_TEAMS` | Their short name in the menus |

There are no API keys.

### With your own GRID data

The hackathon data may be used for the hackathon only. A team with its own GRID access can keep using Sightline: put the series files in a folder, run `python -m sightline build --feeds <folder>`, and set `SIGHTLINE_HOME_TEAMS`. Games, maps, teams and players are read from the files. GRID's standard files have no aim direction, so without its ability supplement, repeated smokes, walls, flashes and thrown traps are listed in Utility but not ranked on the board. Step by step: [OWN_DATA](docs/OWN_DATA.md).

## Built with

| | Used for | Why this one |
|---|---|---|
| Python 3.14 | Reading the feeds, analysis | Zstandard, the feeds' compression, is in its standard library |
| NumPy, SciPy, scikit-learn | Clustering and statistics | DBSCAN finds repeated spots without being told how many there are |
| SQLite | The local database | One file, nothing to install, opened read-only |
| FastAPI, Uvicorn, orjson | The local API | Checks inputs from type hints; writes NumPy values as JSON quickly |
| React 19, TypeScript, Vite | The app | Types on every API answer; the maps and marks are our own SVG, with no chart library |
| pytest, Vitest, oxlint | Checks | Fast, and need no GRID data |

Claude Agent in JetBrains Air, inside PyCharm, fixed 48 issues found by the project's own reviews; PyCharm ran the tests, the coverage and the API requests. What was done where, with screenshots and commits, is in [JETBRAINS](docs/JETBRAINS.md).

## Project structure

```
sightline/
  ingest/       read GRID files, build and check the database
  analysis/     setups, Operator, attack, duels, findings, statistics
  api/          the HTTP routes and the result cache
  catalog/      abilities, weapons, place names
web/src/        the React app: views/, components/, api.ts
tests/          Python tests, on synthetic matches only
docs/           guides, method, diagrams, the review log
video/          the source of the demo video
api.http        every API route, for PyCharm's HTTP Client
```

## API

Eleven read-only `GET` routes on `127.0.0.1`, without a login because only your computer can reach them.

```bash
curl "http://127.0.0.1:8765/api/findings?team=97&map=haven"
```

Wrong input gets a clear JSON error, never an empty result: an unknown team or map is a 404, a bad date a 422. Routes, parameters, an example answer and the errors: [API](docs/API.md).

## Tests

```bash
python -m pytest          # 433 tests
cd web
npm run build             # type-checks the app
npm test                  # 142 tests
```

They run on synthetic matches, so no GRID data is needed. Python line coverage was 94% when last measured (2026-12-14). `python -m sightline check` tests nine rules on the real database, such as at most ten players in a round and no cast stored twice.

## Security and reliability

- The server listens on `127.0.0.1` only, unless you change it. The app sends nothing anywhere: no trackers, no cookies, bundled fonts.
- The database is opened read-only while the app runs, and a build replaces it only once the new one is complete.
- Stored results are tied to the database build and the analysis version, so the app never shows an answer from older code.
- `python -m sightline check` fails if a data file is ever tracked by Git.

## Roadmap

- **Done:** utility, Operator, attack and opening-duel findings with league comparison; round replay; match sheet; self-scout; last 10 or 20 games; building from your own GRID files.
- **Next:** limiting the analysis to one game patch; sharing a match sheet as a file that stays on the coach's machine.

## Documentation

| For | Read |
|---|---|
| Coaches and analysts | [User guide](docs/USER_GUIDE.md) · [Known limitations](docs/judging/KNOWN_LIMITATIONS.md) · [Your own data](docs/OWN_DATA.md) |
| Developers | [Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Development](docs/DEVELOPMENT.md) |
| Judges | [Statistics](docs/judging/ANALYTICAL_METHODOLOGY.md) · [Data](docs/judging/DATA_METHODOLOGY.md) · [AI workflow](AI_SHOWCASE.md) · [JetBrains tools](docs/JETBRAINS.md) · [Self-review log](docs/judging/SELF_REVIEW.md) |

## Contributing

Issues and pull requests are welcome. [DEVELOPMENT](docs/DEVELOPMENT.md) has the commands and the few firm rules. Please never attach GRID data or screenshots of it.

## License and credits

- **Code:** [MIT](LICENSE).
- **Match data:** official GRID VALORANT data from the hackathon release, used under its licence and not included here. Credits and terms: [DATA_STRATEGY](docs/strategy/DATA_STRATEGY.md).
- **Place names** such as "A Lobby" come from [valorant-api.com](https://valorant-api.com), an unofficial community API (fetched 2026-12-12). No images from it are used.
- **Maps** are drawn from recorded player positions. No Riot Games artwork is used.

Sightline is an independent hackathon project. It is not endorsed by Riot Games, GRID, Cloud9 or JetBrains.
