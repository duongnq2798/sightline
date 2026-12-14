# Sightline

**VALORANT opponent scouting built on official GRID match data.** Pick an opponent and a map, and Sightline lists what that team repeats: the utility they place from the same spot round after round, where their Operator fights and when, and which site they hit on each kind of buy. Every finding lists the rounds it was counted from (long lists show the first 40–60 and say "showing 40 of 79 rounds"), and every round opens as a replay of the recorded events.

Built for the Cloud9 × JetBrains *Sky's The Limit* Hackathon 2026, Category 1 (VALORANT).

> Analyses 817 official GRID series · 1,983 games · 40,595 rounds · every finding lists its rounds

**Demo video (2:55):** https://youtu.be/VdsZnRQ_pV8: the real app on the official data, from match prep to the printed match sheet.

## What a coach gets

| View | Question it answers | How it's computed |
|---|---|---|
| **Tendencies** | "What does this team do every time, and how do we punish it?" | Ranked findings. Each one is a templated sentence filled with counted rounds, a Wilson 95% interval, the league rate in comparable rounds, and a suggested counter. Beside the board, up to three lines name what most clearly differs from the league on this map, with counts. |
| **Utility** | "Where does their Viper wall from, and does it matter?" | DBSCAN on every cast position for an ability (per team, map, side), with timing, aim consistency (mean resultant length), and round-win difference with and without the setup. |
| **Operator** | "Who holds the OP, on which buys, how far forward, and when do they fight?" | Operator rounds by economy, holders, positions clustered per time window, forwardness percentile against every other team on the same map and side. |
| **Attack** | "Which site do they hit on pistol, eco, full buy?" | Plant sites from clusters of every spike plant on the map, site share by economy, entropy-based predictability, plant timing. |
| **Match sheet** | "What do I hand the players?" | Pinned findings as a printable one-page brief, each with its map, the call, and the evidence line. |
| **Round replay** | "Show me." | Every cast, kill, plant and recorded position in one round, on a scrubber. |

Scouting Cloud9 itself switches to **self-scout** mode: the same findings addressed to the team ("Your opening duel is at A Top … You won 6 of those 11"; the Attack view reads "Where you hit"), each with a note on what an opponent could read and a counted alternative where the league has one.

## Trust model

- **No invented data.** Every statement is a fixed template filled with counts from the GRID feed. There is no language model in the analysis path.
- **Uncertainty is always shown.** Rates carry Wilson 95% intervals, widened when a team's rate swings from game to game, and a frequency glyph read from the interval's low end (● most rounds, ◐ often, ○ sometimes). Patterns from fewer than 6 rounds are never ranked.
- **Habit vs. map standard.** Each utility finding is compared to what other teams do in comparable rounds. Habits the whole league shares are labelled *Map-standard* and ranked down; habits that are 2× the league or more, both in the team's own circle and in an area of at least 8 m around it, are labelled *Team-specific*; a habit at twice the league at its exact spot but not in the area around it is labelled *Spot, not area*. Every label states this team's share and the league shares with their counts.
- **Correlation is labelled as correlation.** Win-rate differences come with their interval and a note.
- **Limits are one click away.** "What it can't see →" in the top line lists them; see also [KNOWN_LIMITATIONS](docs/judging/KNOWN_LIMITATIONS.md).

## Run it locally

The GRID data license does not allow redistributing the data or anything derived from it, so the data is not in this repository and the app is not hosted publicly. You build the analysis store on your own machine from the official data repository.

**Requirements:** Python 3.14+ (uses the standard-library `compression.zstd`), Node 20+, Git, about 5 GB of free disk (2 GB of data, 2.3 GB of analysis store, 0.4 GB of packages).

Clone both repositories into the same parent folder; Sightline looks for the data in a sibling folder named `stl-hackathon-2026-grid-starter`.

```bash
# 1. Get Sightline and, next to it, the official data (sparse checkout keeps the data to ~2 GB)
git clone https://github.com/duongnq2798/sightline.git
git clone --filter=blob:none --sparse https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git
cd stl-hackathon-2026-grid-starter
git sparse-checkout set val val-ability-supplements meta
cd ..

# 2. Install
cd sightline
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1   Git Bash: source .venv/Scripts/activate
pip install -e ".[dev]"
cd web
npm ci
npm run build
cd ..
python -m sightline check          # should print "data dir : ... OK"

# 3. Build the analysis store (about 10 minutes on 8 cores, 2.3 GB in .cache/)
python -m sightline build
python -m sightline warm     # optional: precomputes floor plans and Cloud9-relevant findings (about 1 minute)

# 4. Open http://127.0.0.1:8765
python -m sightline serve
```

If the data repository lives somewhere else, set `STL_DATA_DIR` to its path. `python -m sightline check` verifies the setup and that no data file is tracked by Git.

For frontend work, run `npm run dev` in `web/` while `python -m sightline serve` runs; Vite proxies `/api` to it.

In PyCharm, [`api.http`](api.http) calls every `/api` route with the HTTP Client (environment `local` in `http-client.env.json`) and checks each response's shape and invariants, such as k ≤ n and lo ≤ p ≤ hi, and that a bad `last_n` or `since` is answered 422.

### With your own GRID data

The hackathon data may be used only for the hackathon. A team with its own GRID access can keep using Sightline: download your series files from GRID's File Download API into a folder and run `python -m sightline build --feeds <folder>`. Set `SIGHTLINE_HOME_TEAMS` to make Sightline self-scout your team instead of Cloud9. The game list, maps, teams and players are read from the feeds themselves. Step by step: [docs/OWN_DATA.md](docs/OWN_DATA.md).

## How it works

```
GRID feed (.jsonl.zst/.zip/.gz) + optional ability supplement + meta CSVs (or the game list read from the feeds)
        │  sightline/ingest: stream-parse each series in parallel, keep only valid (non-rolled-back) games,
        │  time-align events to round start, resolve buy-phase casts, attach caster position and aim
        ▼
SQLite analysis store (.cache/sightline.sqlite, git-ignored): rounds, casts, kills, positions, loadouts
        │  sightline/analysis: scope → clustering (DBSCAN) → rates with Wilson CIs → league baselines → findings
        ▼
FastAPI (sightline/api) with a versioned result cache  ──►  React + TypeScript app (web/)
```

More detail: [TECHNICAL_ARCHITECTURE](docs/judging/TECHNICAL_ARCHITECTURE.md), [ANALYTICAL_METHODOLOGY](docs/judging/ANALYTICAL_METHODOLOGY.md), [DATA_METHODOLOGY](docs/judging/DATA_METHODOLOGY.md).

## Tests

```bash
python -m pytest          # parser, build, own-data import, statistics, analysis (synthetic feeds only, no GRID data needed)
cd web && npm run build   # type-checks the whole frontend
cd web && npm test        # Vitest: number formatting, the rate bar, the pin rules and the match sheet
```

## Data and license

- Source code: MIT ([LICENSE](LICENSE)).
- Data: official GRID VALORANT data from the hackathon release, used under its license (no redistribution, no public hosting of derived data, hackathon use only). Credits and the compliance table are in [DATA_STRATEGY](docs/strategy/DATA_STRATEGY.md).
- Maps are drawn from recorded player positions. No Riot Games artwork is used.
- Site letters and place names ("A Lobby") come from callout names and coordinates published by [valorant-api.com](https://valorant-api.com) (`/v1/maps`, fetched 2026-12-12), an unofficial community API, kept in `sightline/catalog/callouts.json`. No images from it are used.

Sightline is an independent hackathon project. It is not endorsed by Riot Games, GRID, Cloud9 or JetBrains.

## License

The Sightline source code is released under the [MIT License](LICENSE). The license covers the code only. The GRID VALORANT data is not in this repository and is used under the hackathon data license; see [DATA_STRATEGY](docs/strategy/DATA_STRATEGY.md).
