# Data Strategy

## Source

The only match data source is the **official GRID data published by Cloud9 for this hackathon**:
https://github.com/cloud9esports/stl-hackathon-2026-grid-starter. It contains:

- `val/events_{seriesId}_grid.jsonl.zst`: GRID series event feeds (857 VALORANT series, 2,081 maps, 2025 and 2026 seasons)
- `val-ability-supplements/{seriesId}.jsonl.zst`: caster 3D position, aim and velocity for each ability cast
- `meta/*.csv`: teams, players, tournaments, characters (agents), games (maps) and rosters

No synthetic match data is used anywhere in the product. The test suite uses small **hand-written** fixtures that
are clearly synthetic and contain no GRID content.

## License compliance (enforced in code and process)

| Rule (Data License §3–4) | How we comply |
|---|---|
| Never commit or redistribute the data or derived extracts | The data repo lives *next to* the project (`STL_DATA_DIR`). All derived caches go to `.cache/` (git-ignored). `python -m sightline check` fails if any data file (`.zst`, `.jsonl`, `.sqlite`, …) is tracked by Git; it is run before each commit. |
| Show results only to judges and organizers | Judges run the app locally against their own copy of the data repo. The demo video shows outputs. No public hosting of derived datasets. |
| AI tools: enable training opt-out | Claude "Help improve Claude" is off (confirmed by the entrant on 2026-12-10). |
| No commercial use, no use after the hackathon | Documented in the README. |
| No identifying or harming individuals | Only in-game nicknames are used, as provided. Analysis is tactical only. |

## Data availability matrix

| Feature | Required data | Status |
|---|---|---|
| Team, map, side and round context | GRID full states at round start and end | Confirmed available |
| Ability cast **origin** (who, what, where, when in round) | Supplement `interpolated.position` + GRID round clock | Confirmed available |
| Ability **landing** location | Not recorded by any feed | **Not available.** Estimated only for deployables (cast ≈ placement) and labelled as an estimate. Not reconstructed for thrown utility. |
| Aim direction at cast | Supplement `view` | Confirmed available |
| Operator possession per round | Player inventory at freeze-end + `player-pickedUp-item` | Confirmed; used for Operator rate and holders |
| Operator holder positions during the round | Positions on GRID events (kills, damage, casts) + supplement frames at casts | Confirmed (sparse; samples only at events) |
| Continuous player tracks (5 Hz) | Not shipped as a stream | Not available |
| Economy (credits, buys) | Team and player `loadoutValue` at freeze-end | Confirmed; used for economy buckets |
| Patch per map | `meta/games.csv` `patch` | Confirmed available |

## Known caveats handled by the pipeline

- Rolled-back games (`series-!started-game`) are dropped.
- Series with `session_valid = false` are excluded from rates by default.
- Two feed sessions in one file are processed as separate sessions.
- VCT Americas 2025 has 1 Hz movement data, so positions there are less precise. Each record is tagged
  `low_rate` and can be filtered out.
- Teams are followed by `team_id`, not by name, because names change.
