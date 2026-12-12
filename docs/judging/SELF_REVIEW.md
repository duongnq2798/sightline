# Self-review against the judging criteria

Written 2026-12-10, before submission, so the weak points are fixed rather than discovered by the judges.

**How it was done.** A separate AI reviewer (a fresh Claude agent, not the one that wrote the code) acted as a skeptical judge. It read the docs and code, ran the tests and queried the running app for NRG on Lotus, G2 on Ascent and Cloud9 on Lotus. Every claim below was then checked against the code or the store before being accepted. The layout was checked at 1280, 1024 and 768 px with the same overflow and clipping checks at each width.

## Scores as they stand (reviewer's, out of 10)

| Criterion | Score | Main reason |
|---|---|---|
| Stage 1: theme and JetBrains tools | **Fails today** | No JetBrains tool has been used yet. The docs say so honestly. |
| Technological implementation | 7 | Serious ingest and verification. The analysis modules have no tests, and several statistical issues reach the coach (below). |
| Design | 6.5 | Coherent board, map and evidence; good confidence marks. Floor plans are hard to recognise, and locations read "38 m from site S2", not callouts. |
| Potential impact | 6 | Answers the brief and has an own-data path. No recency or roster scope; all of Cloud9's VCT games are low-sample-rate. |
| Quality of the idea | 7 | The league baseline (team-specific vs map-standard) is the differentiator, but its lift is computed unevenly (issue 2). |
| Presentation | 6 | Clear, honest docs. No video or Devpost text yet; a few docs contradicted the code. |

## Verified issues and what happens to them

| # | Issue | Evidence | Status |
|---|---|---|---|
| 1 | JetBrains not used, so Stage 1 fails | `docs/JETBRAINS.md` | **In progress** 2026-12-12: PyCharm in use (run configurations, test runner with coverage); issues 3, 4, 5, 7, 8, 9, 10, 14, 15 and 16 fixed and committed by the Claude Agent in JetBrains Air, each reviewed afterwards; log in `docs/JETBRAINS.md` |
| 2 | "Team-specific" lift was inflated. The team's rate counted every round in a DBSCAN cluster, while the league baseline counted only casts inside the 80th-percentile radius. | `setups.py` | **Fixed** 2026-12-12: both rates now count rounds with a cast inside the same circle (`setups.in_circle`); tests in `tests/test_setups.py`. Lifts fell across the board, e.g. Xeppaa's Shear on Lotus went from 60/79 (lift 20.6) to 48/79 (lift 16.5) against the same 3.7% league rate |
| 3 | Razorvine, Nanoswarm and Barrier Mesh are thrown, but are classed as placeable devices "placed at the caster" | `catalog/abilities.py` | **Fixed** 2026-12-12: new `thrown` class (throw spot plus aim, not a device position), clustered by default with `placeable`; Shear and Arc Rose checked and kept placeable (set at a short-range aim point, like Spycam). Thrown-trap findings now need aim consistency of at least 0.85, like other thrown utility; tests in `tests/test_abilities.py` |
| 4 | Site-preference confidence is tested against 0, not against chance (1 / number of sites). Plant timing is pooled across economies. The "all" bucket repeats the others. | `findings.py`, `attack.py` | **Fixed** 2026-12-12: a lean now needs at least 6 plants and a Wilson lower bound above both chance (1/k) and the league's share for that site and economy, and the finding text states both; plant timing, win rates and evidence are per economy; the "all" bucket is gone from the API, findings and Attack view; tests in `tests/test_attack.py` |
| 5 | The early-Operator finding does not state its denominator, "drops to 0%" comes from a missing cluster, and "they usually rotate off" is not observable | `findings.py` | **Fixed** 2026-12-12: the finding states "k of the n rounds in which they held an Operator"; the after-0:20 share is measured as the Operator rounds with an engagement inside the early spot's radius after 0:20 (`operator.spot_presence`), over the same rounds; the rotation claim is gone, and "delay contact" advice appears only when the two intervals do not overlap; tests in `tests/test_operator_finding.py` |
| 6 | The win-rate difference used a Wald interval, which is meaningless with 1–5 rounds | `stats.two_proportion_diff` | **Fixed** 2026-12-12: Newcombe hybrid score interval (method 10), checked against Newcombe's 1998 example (a); not reported below 10 rounds on either side, and the Utility view says so |
| 7 | The Operator forwardness percentile compares a team median with individual samples, and the two use different sample sources | `operator.py` | **Fixed** 2026-12-12: the team median is ranked against other teams' medians (20+ positions each) built from the same sources and holding rules (`operator.is_held`); the percentile states the number of teams and is withheld below 10; tests in `tests/test_operator_forwardness.py` |
| 8 | No tests for setups, attack, Operator or findings | `tests/` | **Fixed** 2026-12-12: synthetic-store tests (`tests/synthstore.py`, `tests/test_analysis_store.py`) cover detect_setups, attack_patterns, operator.profile buckets and holding rules, and findings ranking and wording. Coverage measured with `coverage run --source=sightline -m pytest`: attack 82% → 100%, findings 92% → 97%, operator 98% → 98%, setups 93% → 94% (from 16%, 21%, 10%, 22% in PyCharm before fixes 3–14) |
| 9 | No recency or roster scope; one finding can span a roster change | `/api/findings` has no `last_n` | **Fixed** 2026-12-12: `last_n` reaches `findings()` and every analysis, every scoped endpoint keys its cache on it, and header chips (All games / Last 10 / Last 20) apply to every view, with the games count and date range in the top line and a note that league baselines use all games; tests in `tests/test_api_scope.py`. Roster changes are still not detected: the chips are the way to cut before one |
| 10 | Locations are not callouts ("38 m from site S2") | finding text | **Fixed** 2026-12-12: committed callout table `sightline/catalog/callouts.json` (names and x/y only, valorant-api.com /v1/maps fetched 2026-12-12, unofficial); each plant cluster takes the letter of the nearest "Site" callout within 25 m if unique (all 28 clusters on 13 maps matched, 0.6–18.8 m; next callout 40–125 m), internal ids stay S1…Sn; place words name the nearest callout within 10 m ("at A Lobby", "on B site", "at attacker spawn"), else "N m from B site"; tests in `tests/test_callouts.py`. Follow-up 2026-12-12: a statement naming a non-site callout also gives the nearest site's distance when it is within 25 m ("at A Sewer (14 m from B site)"), since a callout point can belong to the region next to a site; 57 of 450 setup findings for Cloud9 and its eight warmed opponents gained it; titles, counts and ranking unchanged |
| 11 | At 1024 px the evidence column dropped below the fold | layout check | **Fixed**: three columns from 1000 px, map sized to its real height |
| 12 | A stale `index.html` survived a rebuild in the browser | layout check | **Fixed**: `index.html` is served with `Cache-Control: no-cache` |
| 13 | Docs contradicted the code: a missing `scripts/check_no_data.py`, two "To verify" rows already done, a link to a missing `docs/METHODOLOGY.md`, low sample rate understated | docs | **Fixed** in this pass |
| 14 | "Every number opens its rounds" overstates: evidence lists are capped at 40–60 rounds, and Operator-usage findings list none | `setups.py`, `findings.py` | **Fixed** 2026-12-12: caps kept; every capped list now returns its total (`evidence_total`, `possession_shifts_total`, …) and the app says "showing 40 of 79 rounds" when a list is cut; Operator-usage findings list the rounds where the Operator was bought; the header, README and methodology now say "every finding lists its rounds"; tests in `tests/test_evidence_totals.py` |
| 15 | Forwardness is not on its documented 0–1 scale. The recorded spawn positions (the freeze-end snapshot) are 30–40 m apart, and the plant sites project beyond the defender spawn. On Haven, for example, the sites sit at −0.42 to −0.08 on the defender axis and 1.08 to 1.42 on the attacker axis. Defender team medians are mostly negative. The Operator view prints a spot's raw forwardness as a percentage | `maps.forwardness`, `maps.spawns`, `Operator.tsx` | **Fixed** 2026-12-12: the freeze-end position was where players stood when the buy phase ended (defenders already on their sites); the parser now takes the spawn from the round-start full state, and after a rebuild Haven's spawns are 114 m apart with sites at 0.31–0.43 (Lotus 100 m, 0.27–0.51); the Operator view states the scale ("32% of the way from their spawn to the enemy spawn"). Correction: an earlier version of this row said the league ranking was unaffected. It was not, because the axis direction changed: NRG's Operator on Lotus defense went from 77% to 61% |
| 16 | Every map was drawn mirrored. The app drew world +x to the right and +y up; the game minimap puts +y to the right and +x up (valorant-api.com /v1/maps transform, xMultiplier > 0 > yMultiplier on all 13 maps), a reflection across the diagonal | `maps.raster`, `MapView.tsx` | **Fixed** 2026-12-12: `maps.raster` and `makeProject` now share the minimap frame (screen-right = +world y, screen-down = −world x; `maps.to_cell` is the Python twin), and aim rays project two world points instead of reusing a screen angle. Checked on the store: Haven A top, B middle, C bottom, attacker spawn right; Ascent A top, B bottom. Test with a synthetic L in `tests/test_map_orientation.py` |
| 17 | On Ascent the floor plan misses the spawn areas the minimap shows: both median spawns fall just outside the frame (attacker at 1.17 of the width, defender at −0.05), so their markers are clipped | `maps.raster` (`_main_area`, percentile trim) | Open, noted 2026-12-12: out of scope for issue 16 |

## Layout check

| Width | Result |
|---|---|
| 1440 and 1280 | Three columns, no page scroll, nothing clipped or off-screen |
| 1024 × 768 | Was two columns with the evidence below the fold. Now three columns (280 / 474 / 270 px), with no page scroll |
| 768 | One column, map first, no horizontal overflow |
| 375 | One column (checked earlier) |

## What to lead with

1. **The evidence chain:** a finding opens its counted rounds, and a round opens a replay of the recorded events.
2. **Team-specific against map-standard.** With issue 2 fixed, several Cloud9 and G2 habits keep a large lift under the even rule, for example Xeppaa's Shear spot on Lotus: 48 of Cloud9's 79 attack rounds on Vyse (61%), against 3.7% of other teams' rounds (133 of 3,601), a lift of 16.5 (checked in the store on 2026-12-12).
3. **Data rigour:** a feed-only rebuild that matches the CSV build in every row, and store invariants that caught two real parser bugs.
4. **No language model in the analysis path,** intervals on every rate, and the in-app "What it can't see".
5. **A life after the hackathon:** teams can build from their own GRID files and self-scout their own team.
