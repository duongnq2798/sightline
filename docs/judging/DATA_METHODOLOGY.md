# Data methodology

## Source

All match data comes from one source: the official GRID VALORANT release for the hackathon, `cloud9esports/stl-hackathon-2026-grid-starter` (folders `val`, `val-ability-supplements`, `meta`). No scraped match data, no third-party stats sites, no synthetic data.

Place names come from a small committed table, `sightline/catalog/callouts.json`: each map's published callouts (super-region, region, world x/y), built once from valorant-api.com `/v1/maps` as fetched on 2026-12-12. It is an unofficial community API, not Riot, and only names and coordinates are kept, no images. It contains no match data and no count depends on it.

| | Count |
|---|---|
| Series | 857 (856 with a feed processed) |
| Games | 2,081, of which 1,983 valid (98 rolled back or invalid) |
| Rounds | 42,556 |
| Ability casts | 1,403,552 (329,789 in the buy phase) |
| Kills | 297,572 |
| Recorded positions | 4,982,868 |
| Teams / players | 160 / 820 |
| Date range | January 2025 to September 2026 |
| Competitions | VCT Americas 2025 (Kickoff, Stages 1–2), Masters Toronto, Game Changers NA / LATAM / EMEA 2025–2026 |

Cloud9 appears as team `79` (VCT Americas 2025) and `3429` (Cloud9 GC, Game Changers NA 2026).

## What is derived, and how

| Derived value | From | Rule |
|---|---|---|
| Round time t | `round-ended-freezetime` event | seconds after it; buy-phase events are negative |
| Side per round | `seriesState` teams in the freeze-end snapshot | attacker/defender per team |
| Primary weapon, loadout value | full-state snapshot when freeze time ends | highest-ranked weapon in the inventory; GRID's `loadoutValue`, summed per team |
| Economy bucket | team loadout value | pistol: rounds 1 and 13; eco < 6,000; half < 18,000; full otherwise |
| Caster position and aim | ability supplement | joined by event ID; falls back to the event's 2D position (no aim) when missing |
| Spawn positions | player positions in the full state at `game-started-round` | median per map and side (the freeze-end positions are not used: defenders are already on their sites by then) |
| Plant sites | plant positions | DBSCAN; internal ids S1…Sn; display letter from the nearest published "Site" callout within 25 m, if unique |
| Place words | a position and the callout table | nearest callout within 10 m ("at A Lobby"), else "N m from B site"; statements add the nearest site's distance when a site is within 25 m of a non-site callout ("at A Sewer (14 m from B site)") |
| Floor plan | all recorded positions on the map: event positions, casts, and every player's round-start position (`round_players.spawn_x`, `spawn_y`, the source of the median spawns), so spawn rooms are drawn as floor | 2D histogram, outlier regions removed, blurred occupancy; no game artwork. The frame is the 0.05–99.95 percentile range of positions, widened to contain both median spawns and every plant-site circle with an 8 m margin (few positions are recorded in spawn rooms, so the trim alone cut off both Ascent spawns); on all 13 maps every spawn and site centre now lies 0.08–0.92 of the frame, and every spawn marker sits on drawn floor (an occupied cell within 2 m). Drawn in the game minimap's orientation (world +y to the right, world +x up), and every overlay uses the same projection |
| Utility class | ability ID | hand-written catalogue (`sightline/catalog/abilities.py`); unknown IDs fall back to "other" |

## Quality checks

- Rounds missing sides or a winner are skipped (40 of 42,596).
- A round replayed after a match restore (16 rounds in 11 series) is kept once: the replay replaces the abandoned attempt, including its casts, kills and positions.
- Benched roster entries (`participationStatus: inactive`, no agent, no position) are not counted as players; every stored round has exactly ten.
- `python -m sightline check` verifies these invariants on the built store.
- 99.6% of casts have a matching supplement record with 3D position and aim (`precise = 1`).
- VCT Americas 2025 games are flagged `low_rate` (supplement at about 1 Hz).
- Floor plans were inspected visually after outlier removal, on the 12 maps the store had then; it now has 13, and the frame check of issue 17 covers all 13 numerically (every spawn and site inside the frame).

## License compliance

See [DATA_STRATEGY](../strategy/DATA_STRATEGY.md). In short: the data and everything derived from it stay on the machine that built them; the repository holds code only; results are shown to judges, not published.

## Feed-only build

A team with its own GRID data has no `meta/*.csv` tables, so `python -m sightline build --feeds <folder>` reads the game list from the feeds themselves: the games of each feed session are those in the session's last full `seriesState` (see [OWN_DATA](../OWN_DATA.md)).

To check this, the 857 hackathon feed files were built a second time with `--feeds` and no CSVs, and every table was compared with the CSV-based build (2026-12-10):

| Table | Rows | Rows that differ |
|---|---|---|
| games: game number, map, patch, start time, winner, teams, session, valid flag | 2,081 | 0 |
| teams (names) / players (names) | 160 / 820 | 0 / 0 |
| rounds / round players | 42,556 / 425,560 | 0 / 0 |
| ability casts / kills / recorded positions | 1,403,552 / 297,572 / 4,982,868 | 0 / 0 / 0 |

Two descriptive series fields differ, and no analysis reads them. The feed has the series' actual start time, not its scheduled time. In the "A vs B" label, GRID's "(1)" name suffix sits on a different team in 258 series.
