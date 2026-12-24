# Running Sightline on your own GRID data

Sightline was built for the Cloud9 × JetBrains hackathon on the GRID data released for it. That release may be used only for the hackathon. A team that wants to keep scouting after the event needs its own GRID data. This guide shows how to build Sightline from it.

## What you need

- **GRID series event files for VALORANT**, one per series. GRID's File Download API delivers them as `events_<seriesId>_grid.jsonl.zip` (see GRID's help center). File Download is not part of GRID's free Open Access tier, so you need a GRID agreement that includes it. Check your agreement's terms for how you may use and store the data.
- **Aim is not in the standard files.** Without GRID's ability supplement, repeated smokes, walls, flashes and thrown traps are listed in the Utility tab but not ranked on the board, because the ranking asks for near-identical aim. Placed devices, Operator, attack and opening-duel findings work as usual.
- Python 3.14 and Node 22.12+, as in the [README](../README.md#run-it-locally).

Sightline reads the files on your machine and sends nothing anywhere.

## Build

Put the files in one folder, in any layout and under any names, then:

```powershell
python -m sightline build --feeds D:\grid-downloads
python -m sightline check
python -m sightline serve
```

Accepted files: `.zip` with one `.jsonl` inside (GRID's download format), `.jsonl.zst`, `.jsonl.gz` and plain `.jsonl`. Sightline identifies each file by its first line, not its name. A file that is not a GRID series feed is skipped and listed in `build_info.files_skipped`. A second copy of the same series is skipped too. A series of another game title is refused, and the refusal is listed in `build_info.errors`.

## What is read from the feeds

The hackathon release came with `meta/*.csv` tables. Your own files do not, so Sightline rebuilds that information from the feed itself, using the rule the starter repository documents: **the games of a feed session are the games in that session's last full `seriesState`.**

| Field | Taken from |
|---|---|
| Games played, game number | the last full `seriesState` of each feed session. A map that was started, abandoned and rolled back is not in it, so it is not counted. |
| Map, patch, start time, finished | that state's `games[]` (`map.name`, `titleVersion.name`, `startedAt`, `finished`) |
| Teams, score, winner | `games[].teams[]` (`name`, `side`, `score`, `won`) |
| GRID's `valid` flag | `seriesState.valid` at the end of the session. Games of invalid series are kept but not analysed, as with the hackathon data. |
| Event and stage | the `tournament-started-series` event: "VCT Americas - Kickoff 2025 (Knockouts: Knockouts)" gives event "VCT Americas - Kickoff 2025", stage "Knockouts" |
| Team and player names | the latest name seen. Earlier team names are kept as other names. |

Everything after that (rounds, casts, kills, positions, the analysis) is the same code path as the hackathon build.

**Checked on the hackathon data.** Building from the 857 hackathon feed files alone, without the CSVs, gives the same tables as building with them. The comparison is in [docs/judging/DATA_METHODOLOGY.md](judging/DATA_METHODOLOGY.md#feed-only-build).

## Make it about your team

By default Sightline self-scouts Cloud9 and lists Cloud9's opponents first. To make it your team, set your GRID team IDs before `serve`:

```powershell
$env:SIGHTLINE_HOME_TEAMS = "12345=Your Team,67890=Your Team Academy"
$env:SIGHTLINE_HOME_LABEL = "Your Team"   # optional short name for the menus
python -m sightline serve
```

Your team IDs are in the `teams` table of the store, or in any game's `seriesState.teams[].id`.

## What is different from the hackathon build

- **No ability supplement.** The hackathon release added a precise position and aim direction for every ability cast. GRID's standard feed has the caster's 2D position at the cast event, without height or aim. Sightline uses that, marks those casts as `grid_only`, and the Utility view draws no aim lines for them. Setup clusters still work. If you have supplement files in the hackathon's format, put them in the same folder: they are matched to their series by content.
- **The low-sampling flag** (1 Hz movement, VCT Americas 2025) comes from the hackathon's supplement notes. It is applied by event name only. For other events, check your own data's sampling rate.
- **Store invariants.** `python -m sightline check` verifies the built store: one row per player per round, at most ten players, no ability cast stored twice, and so on. Run it after every build.
