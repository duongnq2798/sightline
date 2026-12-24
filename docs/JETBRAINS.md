# JetBrains usage

**Status (2026-12-14): PyCharm and JetBrains Air in use since 2026-12-12.** Self-review issues 3, 4, 5, 7, 8, 9, 10, 14, 15, 16, 17, 18, 19, 20, 23, 24, 25, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56 and 57, and the place wording, were fixed by the Claude Agent inside Air and committed from there (55 commits, including an HTTP Client request file). Before 2026-12-12 nothing in this repository was produced in a JetBrains tool. The shared run configurations in `.idea/runConfigurations/` and `AGENTS.md` were written outside the IDE, to prepare the project for it. This file records what actually happened, with evidence, and never claims usage that did not happen.

## Log

### 2026-12-12

- PyCharm 2026.3 opened the project. It detected the existing `.venv` (Python 3.14.0) as the interpreter and wrote the project files `.idea/modules.xml`, `.idea/sightline.iml`, `.idea/misc.xml` and `.idea/vcs.xml`. It also filled in defaults in the four shared run configurations. These were committed in `b119dab`.
- The run configuration `Sightline: check` ran from the IDE and reported OK: no licensed data tracked.
- The run configuration `Sightline: tests` ran in PyCharm's test runner: 63 passed.
- After the fixes for self-review issues 2 and 6, `Sightline: tests` ran again **with coverage**: 69 passed. Screenshot: [jetbrains/2026-12-12-pycharm-tests-with-coverage.jpg](jetbrains/2026-12-12-pycharm-tests-with-coverage.jpg).
  - Coverage measured: `sightline/` 60% of lines; `ingest` 94%; `stats.py` 92%; the analysis modules low (`operator.py` 10%, `attack.py` 16%, `findings.py` 21%, `setups.py` 22%); the API 0%.
  - These figures confirm self-review issue 8 (tests for setups, attack, Operator and findings) and set its target.
  - `coverage` was added to the dev dependencies for this.
- **How the IDE was driven.** The IDE steps above were clicks in PyCharm made by Claude through computer use, at the owner's request. Typing into the IDE is not possible this way.
- **What was not done in the IDE.** The code for issues 2 and 6, and commit `b119dab` itself, were written and made by Claude Code in the Claude desktop app, not in PyCharm or Air.
- Air is bundled with this PyCharm, and its agent list offers Claude (Terminal: "CLI available"), Junie, Codex and GitHub Copilot.
- PyCharm was activated with the JetBrains account that holds the hackathon's All Products Pack.

### 2026-12-12: first Air session (issues 3, 4, 5)

- **Agent:** Claude Agent in JetBrains Air (Agents → Claude → Terminal), model Opus 5.5, signed in with the owner's Claude account. It read `AGENTS.md` from the repository root.
- **Prompts:** the owner pasted them into Air; they are recorded word for word in [air/PROMPTS.md](air/PROMPTS.md). The first asked for issue 3 without committing. The second asked the agent to commit issue 3, then fix and commit issues 4 and 5, running the tests, the web build and `sightline check` before each commit.
- **Commits made by the agent in Air** (each message ends "Made with Claude Agent in JetBrains Air (PyCharm)."):
  - `2fde701`: thrown class for Nanoswarm, Razorvine and Barrier Mesh (issue 3).
  - `56ab9b7`: site leans judged against chance and the league, per economy; no pooled bucket (issue 4).
  - `6b95d9a`: early-Operator finding over Operator rounds; after-0:20 share measured directly; rotation claim removed (issue 5).
- **Screenshot** of the agent's summary of the three commits in the Air tab of PyCharm, taken by the owner: [jetbrains/2026-12-12-air-session-issues-3-5.png](jetbrains/2026-12-12-air-session-issues-3-5.png). In it the agent lists the choices it made unasked and what it could not verify, including that it cannot tell from inside a session which host it runs in; the screenshot itself shows the session open in the Air tab. The demo video shows the upper part of this screenshot.
- **Review outside the IDE**, by Claude Code in the Claude desktop app, after each step:
  - It read each diff.
  - It ran the suite (80 passed after issue 3; 100 passed after issue 5), `npm run build` and `sightline check`.
  - It re-counted the findings on the real store, comparing the code before and after (figures in `AI_SHOWCASE.md`, mistake 10).
  - It found one gap: a holder killed before 0:20 cannot be counted after it, so the later share is not a rotation measure. That caveat was added to the finding's context and to `KNOWN_LIMITATIONS.md` by Claude Code, not by the Air agent.

### 2026-12-12: second Air session (issues 7, 14, 8)

- **Same agent and set-up.** The third prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for issues 7, 14 and 8 in that order, committing after each.
- **Commits made by the agent in Air:**
  - `28a33fc`: Operator forwardness ranked against other teams' medians, using the same sources and holding rule (`operator.is_held`). No percentile is given below 10 teams (issue 7).
  - `4f26ff0`: each capped evidence list now carries its total, and the app says "showing 40 of 79 rounds". Operator-usage findings now list their rounds (issue 14).
  - `881625d`: end-to-end tests on small synthetic stores (`tests/synthstore.py`, `tests/test_analysis_store.py`) (issue 8).
- **Checking that the tests can fail.** The new tests all passed on their first run, so the agent broke two rules on purpose and saw three tests fail:
  - the league baseline no longer excluded the scouted team;
  - positions were counted after the holder died.

  It then restored both files.
- **A new bug it reported.** The agent also reported a bug it had not been asked about: defender forwardness comes out negative. That is now self-review issue 15, confirmed on the store.
- **Screenshot** of the agent's summary: [jetbrains/2026-12-12-air-session-issues-7-14-8.png](jetbrains/2026-12-12-air-session-issues-7-14-8.png).
- **Review outside the IDE**, by Claude Code in the Claude desktop app:
  - It read each diff and ran the suite: 131 passed.
  - `npm run build` and `sightline check` passed.
  - It re-ran coverage and got the same figures the agent reported: attack 100%, findings 97%, operator 98%, setups 94%, `sightline/` 79%.
  - On the store it counted 11–106 qualifying league teams per map and side, except Summit (2 per side) and Sunset attack (8), which correctly get no percentile.
  - The spawn bug was traced to the spawn axis: on Haven the two recorded spawns are 34 m apart and the sites lie beyond the defender spawn.

### 2026-12-12: third Air session (issues 15 and 9)

- **Prompt.** The fourth prompt in [air/PROMPTS.md](air/PROMPTS.md) asked the agent to first find out, read-only, what the recorded spawn was, then fix forwardness and add a recency scope.
- **What the agent found.** The "spawn" was the position at the end of the buy phase, when defenders have already walked to their sites. The round-start full state holds the real spawns.
- **What it did.** It changed the parser and rebuilt the store locally: 856 series, 0 errors; the store is not in the repo. Then it committed:
  - `7a983c7`: spawns taken from the round-start state; the Operator view states the scale (issue 15).
  - `731ec8b`: "All games / Last 10 / Last 20" chips across every view; `last_n` is in the findings cache key; a new `/api/scope` endpoint; API tests with FastAPI's TestClient (issue 9).
- **Review outside the IDE**, by Claude Code:
  - 142 tests passed; `npm run build` passed.
  - `sightline check` passed every store invariant on the rebuilt store: 42,556 rounds, no player without a spawn.
  - On the new store, spawns are 99–140 m apart on ten maps (Fracture 56 m). Every team median is now non-negative. The demo example is unchanged: Shear 48/79 against 133/3,601, lift 16.5.
  - In a browser on the real store, the spot panel reads "38% of the way from their spawn to the enemy spawn". "Last 10" narrows NRG on Lotus to 10 of 11 games, and the top line says league baselines use all games.
  - The review also caught an error of its own: the docs had said the league ranking was unaffected by the bad axis. It was not (NRG's Lotus defense went from 77% to 61%); corrected in `AI_SHOWCASE.md` and `SELF_REVIEW.md`.

### 2026-12-12: fourth Air session (issues 16 and 10)

- **Prompt.** The fifth prompt in [air/PROMPTS.md](air/PROMPTS.md). Before it, Claude Code had matched every plant cluster to a published site position (valorant-api.com, an unofficial community API) and laid the floor plans over the published minimaps with the published world-to-minimap formula. Walls and sites lined up, which showed two things: GRID positions are in the game's world coordinates, and the app drew every map mirrored across the diagonal.
- **What it did.** It committed:
  - `0dab0e7`: every map drawn in the minimap's orientation (issue 16). The raster, the shared projection and every overlay changed together; aim rays now project two world points instead of reusing a screen angle; a test pins the orientation.
  - `e37acdf`: site letters and place names from a committed callout table, `sightline/catalog/callouts.json` (names and coordinates only) (issue 10). A cluster takes a letter only from a "Site" callout within 25 m and only if the letters are unique; a spot is named after a callout within 10 m, otherwise "N m from B site".
  - It logged issue 17: on Ascent the floor plan cuts off both spawns.
- **Review outside the IDE**, by Claude Code:
  - 162 tests passed; `npm run build` and `sightline check` passed.
  - The 13 maps in `callouts.json` match the fetched source entry for entry.
  - All 28 clusters on the store take the expected letter. Counts are unchanged (NRG Haven Toxic Screen 30/41, Cloud9 Lotus Shear 48/79); only place words changed, e.g. "Shear at attacker spawn", 12 m from the measured attacker spawn.
  - In a browser, Haven now reads as on the minimap: A at the top, B in the middle, C at the bottom, the attacker spawn on the right.
  - One wording to watch: the top NRG Haven finding reads "at A Sewer". The A Sewer callout point is 7.5 m away and B site's is 13 m, so the spot sits by the B site label on the map.

### 2026-12-12: fifth Air session (place wording)

- **Prompt.** The sixth prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for the A Sewer wording to be fixed without changing any count, rate or ranking.
- **What it did.** `d7ac512`: a statement that names a non-site callout now adds the nearest site's distance when a site is within 25 m, e.g. "from the same spot at A Sewer (14 m from B site)". Titles keep the callout alone. Tests for four cases; the demo script and Devpost text use the new wording.
- **Review outside the IDE**, by Claude Code:
  - 167 tests passed; `npm run build` and `sightline check` passed.
  - The agent had not checked that rankings were unchanged. Claude Code dumped every finding for Cloud9, Cloud9 GC and the eight opponents `warm` covers (95 team-maps, 548 findings) at the commit before and after: order, scores, counts and titles are identical; 57 statements changed, all setup findings, and the only change in each is the added "(N m from X site)". That matches the agent's 57 of 450.
  - In a browser, the Haven finding and its counter read "at A Sewer (14 m from B site)", and the Operator spot panel reads "Where: on B site".

### 2026-12-12: sixth Air session (issues 18, 19 and 20 from the re-score)

- **Prompt.** The seventh prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for three separate commits. The issues came from a fresh reviewer's re-score.
- **What it did.**
  - `a728a81` (issue 18): the setup circle is never tighter than the clustering distance, so the league baseline counts other teams' casts that do the same job. NRG's Haven Toxic Screen went from 6 of 1,458 league rounds (lift 177.8) to 66 of 1,458 (lift 16.2) and is still NRG's top Haven finding.
  - `0fcae89` (issue 19): the "confidence" words now say what the rule measures: "Most rounds", "Often", "Sometimes", "Too few rounds".
  - `ea9391b` (issue 20): "covers the flank" only when the device is nearer the attackers' spawn than any site; self-scout notes name a counted alternative spot; the win rate with and without a setup is shown as correlation.
- **Review outside the IDE**, by Claude Code:
  - 177 tests passed; `npm run build` and `sightline check` passed.
  - A dump of every finding for Cloud9, Cloud9 GC and the eight warmed opponents, compared with the one taken before the session, matches the agent's figures: 548 → 608 findings, top 3 changed on 55 of 95 team-maps (membership on 41), 71 flank statements, no "Consider varying" left.
  - Read from the store: NRG Haven 30/41 against 66/1,458; Cloud9 Lotus Shear 50/79 against 148/3,601, self-scout alternative "B Pillars: 100 of 3601 comparable rounds (3%), by 22 teams".
  - In a browser at 1440 px: the new frequency labels, the "How often, at worst" heading, the correlation sentence and the self-scout alternative render on NRG Haven and Cloud9 Lotus.
  - Worth knowing: the Haven context now shows NRG won fewer rounds with the wall, 63% (19/30) against 82% (9/11), an interval of −41 to +15 points that includes zero.

### 2026-12-12: seventh Air session (issues 23, 24 and 25 from the second re-score)

- **Prompt.** The eighth prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for three commits, in the order 24, 25, 23.
- **What it did.**
  - `cf8f85a` (issue 24): every finding states how many games its rounds came from, and a habit seen in fewer than 3 games is never ranked. This took 242 of 608 findings off the board for the ten warmed teams; 35 of 95 team-maps now show none. Both demo findings keep rank 1.
  - `0624603` (issue 25): a self-scout alternative must do the same job (a flank device for a flank device, otherwise the same site) and reach 10% of comparable rounds. 11 of 52 Cloud9 notes still name one; Cloud9's Lotus Shear now says none clears the bar.
  - `8514845` (issue 23): a new Operator-position finding, emitted only when a distribution-free 95% interval for the team's median position lies clear of the league median and the rounds come from 3 or more games. It fires on 3 team-maps (NRG Ascent forward; G2 Sunset and Evil Geniuses Corrode back). NRG Haven does not qualify.
  - `1db09b2`: the demo's game count corrected to "3 of 4 games".
- **Review outside the IDE**, by Claude Code:
  - 195 tests passed; `npm run build` and `sightline check` passed.
  - `stats.median_ci` gives the same order-statistic ranks as the textbook interval computed with scipy for n = 6, 10, 16, 30 and 76.
  - A dump of every finding for the ten warmed teams matches the agent's figures: 608 → 369 findings (307 setups, 54 Operator-usage, 5 attack, 3 Operator-position), 35 empty team-maps, 11 of 52 Cloud9 alternatives.
  - In a browser at 1440 px: the "Games: seen in 7 of the 7 games" row on Cloud9 Lotus, the new self-scout note, and NRG Ascent's "Operator plays further forward on defense" with its counter.
  - Worth knowing: the Operator-position card's big number (88%) is the share of rounds further forward than the league median, which the statement explains but the card does not.

### 2026-12-12: eighth Air session (issues 27 and 17, HTTP Client)

- **Prompt.** The ninth prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for four commits: issues 27 and 17, an HTTP Client request file, and the IDE's inspections.
- **What it did.**
  - `3be4aac` (issue 27): each Operator map spot is counted over all of the side's Operator rounds, the same count as the early-Operator finding, and every label states the denominator. NRG Haven defense's top 0–20 s spot reads 2 of 24 (it read 29%, 2 of 7).
  - `1f686e6` (issue 17): the floor-plan frame always contains both median spawns and every plant site, with an 8 m margin. Ascent went from 233 × 320 to 314 × 320 cells.
  - `2d422da`: [`api.http`](../api.http) calls every `/api` route with a response handler that checks shape and invariants only, so it holds no data. The agent had no HTTP Client tool; it ran the same handler code through a Node script against a test server instead (13 of 13 passed, by its report).
  - `bf727a8`: the Devpost text and AI showcase updated (198 tests, eighteen issues).
  - No inspections commit: the prompt allowed it only with the IDE's own inspections, and none was made.
- **Review outside the IDE**, by Claude Code:
  - 198 tests passed; `npm run build` and `sightline check` passed.
  - On the store, every spawn and site centre on all 13 maps lies within 0.08–0.92 of the frame (Bind 0.085; the commit said 0.09, corrected in `DATA_METHODOLOGY.md` and `SELF_REVIEW.md`). NRG Haven defense 0–20 s: 7 of 24 Operator rounds have a position in the window; spots 2/24 on B site and 1/24, equal to the early-spot counts.
  - The early-Operator finding picks its spot by the "before" count, which did not change, so the agent's "no finding changed" is consistent with the code.
  - The fields `api.http` asserts exist in the live API (meta, team, findings, operator), and `side=middle` returns 400 as the file expects.
  - Run in PyCharm's HTTP Client the same day, environment `local`, against the restarted server: all 13 requests green, and the run reads "All in api [passed: 52 of 52 tests]" (the progress line says "39 / 52 tests"). Claude Code clicked Run all through computer use at the owner's request. Screenshot: [jetbrains/2026-12-12-pycharm-http-client-api.jpg](jetbrains/2026-12-12-pycharm-http-client-api.jpg).
  - In a browser: Haven's map shows "2/24" and "1/24" next to the "24 Operator rounds" card; Ascent shows both spawn markers inside the frame.
  - Still open: on Ascent both spawn markers sit on blank space, because the floor plan is drawn from event positions and casts, and few are recorded in spawn rooms (issue 28).

### 2026-12-12: ninth Air session (issues 29 and 28)

- **Prompt.** The tenth prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for issue 29 (a finding's rate does not say what it counts) and issue 28 (spawn rooms not drawn as floor).
- **What it did.**
  - `612f6d4` (issue 29): every finding carries `rate_label`, what its k and n count, printed after the fraction on the card, in the evidence panel's Observed row and on the match sheet. `ANALYSIS_VERSION` 24.
  - `0a4a85a` (issue 28): the floor plan also draws every player's round-start position (`round_players.spawn_x`, `spawn_y`), the source of the median spawns; a synthetic-store test in `tests/test_map_frame.py`; the Devpost text updated (201 tests, twenty issues). `ANALYSIS_VERSION` 25.
- **Review outside the IDE**, by Claude Code:
  - 201 tests passed, 88% line coverage of `sightline/`; `npm run build` and `sightline check` passed.
  - Findings dumped on the store with the code before (`8a10990`, in a separate worktree) and after, for the six teams with the most rounds plus NRG and Cloud9 (self-scout), on every map with at least 40 of their rounds: 83 team-maps, 464 findings. Apart from the new `rate_label` they are identical, and every finding has a label (381 setups, 77 Operator, 6 attack-site).
  - Spawn markers on drawn floor, measured on the store: 26 of 26 on the 13 maps, against 15 of 26 with the code before. The cell under each marker and every cell of the 7 × 7 block around it are occupied.
  - In a browser on NRG Ascent: the card reads "14/16 defense Operator rounds further forward than the league median · 95% CI 64%–97%", the Observed row "14 of 16 defense Operator rounds further forward than the league median", and the pinned match-sheet line the same with "88%". Both spawn markers sit on a small drawn island; the corridors out of the spawn rooms are still not drawn, as the commit says.

### 2026-12-13: tenth Air session (issues 30 and 31)

- **Prompt.** The eleventh prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for API tests with two route fixes (issue 30) and the first frontend tests (issue 31). The first two times the owner reported it done, Air had not received the prompt; it ran on the third paste.
- **What it did.**
  - `36862da` (issue 30): `tests/test_api_routes.py` runs meta, team overview, map, round replay and catalog on a synthetic store, with 404, 400 and 503 cases. The team overview's always-empty `score` field is removed, and the catalog route returns 503 without a store. `ANALYSIS_VERSION` 26.
  - `7dc18b8` (issue 31): Vitest 5.1.2 and `npm test`, 24 tests of `format.ts`, `RateBar` and `FindingCard` (rendered with `react-dom/server`). The tests led it to change `pct`: 199/200 now prints "99.5%" instead of "100%", above 99.9% ">99.9%", below 0.1% "<0.1%".
- **Review outside the IDE**, by Claude Code:
  - 223 pytest tests and 24 Vitest tests passed; `npm run build` and `sightline check` passed. Coverage re-measured with `coverage run --source=sightline -m pytest`: 93% of `sightline/`, 97% of `sightline/api/app.py`, 87–100% per analysis module, as the commits say.
  - Found a fault the new `pct` rule introduced (issue 32). The Wilson upper bound for k = n comes out of floating point as 0.9999999999999999, not 1, so the card now prints a 66/66 setup as "100%" over "95% CI 94%–>99.9%", an upper bound below the rate. The live API returns that value. In the 464-finding dump, 7 setups have k = n. The Python `_pct` used for statement text was not changed, so the two printers no longer agree on values such as 199/200. The Vitest cases pass 1 exactly and never meet the floating-point value.

### 2026-12-13: eleventh Air session (issue 32)

- **Prompt.** The twelfth prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for exact Wilson interval ends, one percentage rule in Python and the app, tests for every n from 1 to 3,000 and for a perfect rate's rate bar, and a count of the findings whose text changes.
- **What it did.** `4c0d1cd`: `stats.wilson` returns exactly 0 at k = 0 and exactly 1 at k = n. `findings._pct` follows the app's `pct` rule and arithmetic, rounding halves up as `Math.round` does (Python's `round()` rounds them to the even number); the holder share, percentiles, spawn-axis share and outcome difference in statements round the same way. One case table, `web/src/pct_cases.json`, is read by both the pytest and the Vitest tests. It also checked the Newcombe interval (208 of 649,636 intervals ended a few 1e-16 outside [−1, 1] before the fix, none after, with the Newcombe code unchanged) and `median_ci` (it returns two input values and does no arithmetic). `ANALYSIS_VERSION` 27.
- **Review outside the IDE**, by Claude Code:
  - 247 pytest tests and 47 Vitest tests passed; `npm run build` and `sightline check` passed.
  - The 83 team-maps (464 findings) dumped before and after the commit: ids, order, k, n, p and `rate_label` unchanged. The 7 upper bounds of 0.9999999999999999 (one 0.9999999999999998) are now 1.0. Text changed in 6 statements and 16 context lines, 22 findings in all, and every change is an exact half rounded up (52% → 53%, 62% → 63%, 12% → 13%, +12 → +13 points), which is how the card already printed them. For Cloud9 and NRG the change is the 2 Cloud9 Lotus context lines the commit names; its message calls them statements.
  - In a browser on MYVRA Lotus, the 66/66 Toxic Screen card reads "66/66 defense rounds on Viper with this setup · 95% CI 94%–100%".
  - Distances in statements ("50 m from B site") still use Python's `round()` while the app's `metres` uses `Math.round`. They can differ only at an exact half metre, which a measured float distance practically never is, so it was not filed.

### 2026-12-13: twelfth Air session (issues 33, 34 and 35)

- **Prompt.** A fresh reviewer re-scored the project after issue 32; Claude Code confirmed three of its points on the store and recorded them as issues 33–35. The thirteenth prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for one commit each, and for issue 33 asked Air to check in the parser whether low-rate positions are less exact before dropping the filter.
- **What it did.**
  - `3701fa1` (issue 33): it traced plant and Operator positions in `feed.py` to the GRID events' own player state, measured that same-player event positions 0.6–1 s apart are unchanged in 26.0% of pairs in full-rate games and 26.1% in low-rate games, and then dropped the `low_rate = 0` filter from both league baselines. A lean whose lower bound and league share print the same at whole percent now prints them with one decimal. `ANALYSIS_VERSION` 28.
  - `88cca12` (issue 34): smoke, stall and damage counters, one per class and side, say the ability is cast from that spot with that aim and that where it lands is not in the data. A self-scout note says "This is a tell" only for a habit that is not map-standard. `ANALYSIS_VERSION` 29.
  - `061693e` (issue 35): each player's games are their distinct valid games for the team. `ANALYSIS_VERSION` 30, because the overview is served from the same cache.
- **Review outside the IDE**, by Claude Code:
  - 264 pytest tests and 47 Vitest tests passed; `npm run build` and `sightline check` passed.
  - Low-rate positions measured a second way, on damage, kill and death positions only: unchanged positions 0.6–1 s apart in 24.0% of 20,229 full-rate pairs (a sample of games) and 24.4% of 7,335 low-rate pairs. The conclusion holds.
  - The 83 team-maps dumped before and after: 464 → 462 findings. NRG's Lotus pistol C lean is gone, as predicted, and one Operator-forwardness finding (Team Liquid Visa on Sunset, 6/6) is gone. 5 other leans keep their rate with a larger league count (Fusion, Lotus full-buy C: 1,263/3,121 → 1,468/3,669), and 4 Operator percentiles are now ranked over more teams and move by up to 3 points (Leviatan Bind 97% of 38 → 94% of 47; NRG Ascent stays at 97%, now of 78 teams). 151 setup counters and 7 self-scout notes change text (the commit counts 161 on 84 team-maps, a different selection of team-maps); no other field changes.
  - New texts: NRG's Haven counter reads "Their Toxic Screen is cast from the same spot at A Sewer (14 m from B site) during the buy phase, with the same aim (consistency 0.98); where it lands is not in the data. Expect the sightline along that aim line to be cut then: time your push around it, or contest the caster at that spot." Cloud9's Haven Toxic Screen at A Garden (66/68, league 93%) now reads "Most teams do this … so it gives them little to read."
  - `/api/teams/97`: s0m, mada and Ethan 49 games each, brawk 41, of NRG's 49; each player's games now equal the sum over agents. In a browser on NRG Haven the evidence panel shows the new counter.
  - One slip in the docs, fixed in review: the `DEVPOST.md` note on analysis versions lacked a comma.

### 2026-12-13: thirteenth Air session (issues 36, 37 and 38)

- **Prompt.** The fourteenth prompt in [air/PROMPTS.md](air/PROMPTS.md) asked for the rest of the 2026-12-13 re-score: how often a setup's agent is played and its rounds game by game (36), analysed counts in the top line (37), and an opening-duel finding (38). For 38 the prompt told Air to use the setups' DBSCAN settings and minimums; Claude Code wrote that without first checking whether opening duels concentrate the way utility does.
- **What it did.**
  - `ff5d251` (issue 36): setup statements say "across 3 of those 4 games" and "Viper was in 4 of their 7 games here"; each setup finding carries `per_game`, shown in the evidence panel as a row of fractions with a date and opponent label on each. `ANALYSIS_VERSION` 31.
  - `b99378b` (issue 37): `/api/meta` returns analysed counts over valid games and labels the full counts `built_totals`; the top line reads "Analyses 817 official GRID series · 1,983 games · 40,595 rounds". `ANALYSIS_VERSION` 32.
  - `fbd6648` (issue 38): `sightline/analysis/duels.py` and `findings.duel_findings`, with tests. It reported that no cluster on the store clears the bar (largest 28 of 228 rounds, lower bound 9%), so no finding appears, and said so in the commit, `SELF_REVIEW.md` and `KNOWN_LIMITATIONS.md`. `ANALYSIS_VERSION` 33.
- **Review outside the IDE**, by Claude Code:
  - 269 pytest tests and 49 Vitest tests passed; `npm run build` and `sightline check` passed.
  - The 83 team-maps dumped before and after: 462 findings, ids, order and every rate unchanged; only the 381 setup statements and their new `per_game` field differ. For every setup finding the per-game counts add up to its k, n and game counts, and run newest first. NRG Haven: 10/11, 11/12, 9/13 and 0/5, and the evidence list holds 10, 11, 9 and 0 rounds from the same games.
  - In a browser: the top line reads as the commit says (375 px: "817 GRID series · 40,595 rounds"), the per-game row sits in the evidence panel at 1440 px, and at 375 px it fits with no sideways scroll.
  - Opening duels re-measured on the 83 team-maps: 869 clusters, the largest holding 14% of a side's rounds and the median 3%; best lower bound 8.6% (Team Liquid Visa, Haven attack, 28/228). Grouped by callout area instead, the busiest area still holds only 7–11% of a side's rounds for Cloud9 on Lotus and NRG on Haven and Lotus. Opening duels are spread out; a 25% lower bound cannot be met at any grouping tried. Recorded as issue 39.

### 2026-12-13: fourteenth Air session (issue 39)

- **Prompt.** The fifteenth prompt in [air/PROMPTS.md](air/PROMPTS.md) carried the owner's choice for issue 39 and Claude Code's measurement of the rule before any code: per callout area, a Newcombe difference against the league, Bonferroni-corrected, at least 6 rounds in 3 games; 28 spots on 24 of the 83 review team-maps. The first paste did not reach Air (its input box showed only its own suggested reply, unsent); the second did.
- **What it did.** `3a04959`: `duels.py` counts opening duels per callout area and keeps an area as a rare spot only when the corrected lower bound is above zero; `stats.two_proportion_diff_corrected` and `stats.bonferroni_z`, with `two_proportion_diff` now its one-test case. It found that correcting only over the areas that already meet the minimums lets 13% of team-map-sides fire on random league duels, so it corrects over every area with a duel (4.9%). Findings read "A rare spot, not a habit"; a Duels filter on the board; duel points on the floor plan, filled when won. `ANALYSIS_VERSION` 34.
- **Review outside the IDE**, by Claude Code:
  - 276 pytest tests and 49 Vitest tests passed; `npm run build` and `sightline check` passed.
  - The 83 team-maps dumped before and after: every existing finding unchanged, and 28 opening-duel findings added on 24 team-maps, the same 28 spots Claude Code measured before the prompt (the commit's 24 on 21 counts a different selection of team-maps). They rank low on their boards, mostly last, as intended.
  - Null check run separately: on each of the 166 team-map-sides, 40 random draws of other teams' duels (as many as the team had, on its own rounds), through `duels.rare_spots`: 333 of 6,640 draws fire, 5.0%.
  - Cloud9 Lotus, verbatim: "Their opening duel is at A Top in 11/134 defense rounds across 9 of their 13 games (8%), against 2% of other teams' defense rounds (lift 3.4). They won 6 of those 11 (95% CI 28%–79%)." Context: "A rare spot, not a habit … after allowing for the 21 areas tested (difference +5.8 points, corrected interval +0.9 to +15.9)."
  - In a browser at 1440 px: the Duels filter shows Cloud9's two Lotus spots, and the floor plan draws the 11 duels at A Top, 6 filled. At 375 px nothing scrolls sideways. One fault: the map legend still reads "Attack casts · Defense casts · Mean aim (sightline) · Dashed ring" for a duel layer, which has no casts or aim and does not explain filled and hollow (issue 40).

### 2026-12-13: fifteenth Air session (issue 40)

- **Prompt.** The sixteenth prompt in [air/PROMPTS.md](air/PROMPTS.md). Claude Code read `FindingLayer` first and found the fixed legend was wrong for four of the five things the floor plan draws (opening duels, the Operator disc, the plant ring, and layers that draw nothing), not only for duels. The first paste again did not reach Air; the second did.
- **What it did.** `e14144f`: `web/src/components/marks.ts` holds the mark values (`MARK`, `ringDash`, `drawsAim`) and `legendItems(layer, confidence)`; `FindingLayer` draws from the same values and `MapLegend` renders the entries, so a mark and its swatch cannot drift apart. 8 Vitest tests for the legend. Frontend only; `ANALYSIS_VERSION` stays 34.
- **Review outside the IDE**, by Claude Code:
  - 276 pytest tests and 57 Vitest tests passed; `npm run build` and `sightline check` passed.
  - The diff only replaces literal colours, dashes and the aim threshold in `FindingLayer` with the shared values, which are equal, so the drawn marks are unchanged.
  - In a browser, the legend for each layer: Cloud9 Lotus "Shear at attacker spawn" reads "Attack casts · Mean aim (sightline) · Solid ring: in most rounds, even at the low end of the interval"; two setups with a dashed ring read "Dashed ring: not in most rounds"; "Opening duels at A Top" reads "Opening duel won · Opening duel lost · Dashed ring: not in most rounds"; Cloud9 Haven "Full-buy attacks lean to C site" reads "Plant site"; Leviatan Bind "Early Operator angle 17 m from A site" reads "Where the Operator was held"; "Operator on defense" findings read "No map layer for this finding". The board always selects a finding, so the no-selection line was checked only by its unit test.
  - At 375 px the longest legend wraps to two lines inside the frame, with no sideways scroll.

### 2026-12-13: sixteenth Air session (issue 41)

- **Prompt.** The seventeenth prompt in [air/PROMPTS.md](air/PROMPTS.md), from the re-score's technical points, with the owner's choice to fix both parts and Claude Code's measurement first: with a game-allowing Wilson interval 64 of 381 setup findings fall below the bar and NRG's Haven Viper lower bound goes from 58% to 44%; a Bonferroni correction drops 1 of 5 site leans. The first paste did not reach Air: its session had compacted after the previous task and showed no new message, which Claude Code confirmed from the session file and the IDE log, not the screen.
- **What it did.** `5151054`: `stats.design_effect`, `stats.game_rate` and `stats.per_game_counts`; `with_games` rebuilds every team rate's interval and confidence label from them (setups, Operator rates, plant shares, opening-duel rates and won shares), and setup outcomes and duel spots build their Newcombe differences from the game-allowing intervals. League baselines stay plain (it measured a design effect of about 1.02 on them). The evidence panel says the interval "allows for rounds of the same game being alike". `ANALYSIS_VERSION` 35. `6f455db`: site leans corrected with `stats.bonferroni_z` over the economy-site cells actually tested for the team and map. `ANALYSIS_VERSION` 36.
- **Review outside the IDE**, by Claude Code:
  - 293 pytest tests and 59 Vitest tests passed; `npm run build` and `sightline check` passed; line coverage of `sightline/` re-measured with coverage.py: 93% (stats.py 98%, attack.py 100%, duels.py 99%).
  - The 83 team-maps dumped before and after: 490 findings to 417. Setups 381 to 315: all 64 that the pre-prompt sketch predicted, plus 2 whose game-allowing lower bound lands just under 25% (24.96% and 24.95%). 30 setups drop from high to medium, as predicted. Opening duels 28 to 23; site leans 5 to 3 (4313 Pearl full buy and 53638 Split pistol go; Cloud9's Haven full-buy C lean stays, corrected over its 9 tested cells). 6 Operator usage findings move from medium to low and stay. No other kind changes and no finding was added.
  - NRG Haven Viper wall: 30 of 41, design effect 3.71, 95% CI 44%–90%, now "Often" rather than "Most rounds". Cloud9 Lotus Shear: design effect 1.63, 49%–75%. NRG's Toxic Screen at A Garden, steady across its 4 games: design effect 1.0, unchanged at 78%–96%.
  - In a browser, the NRG Haven card reads "95% CI 44%–90%", and the evidence panel's Rate row adds "the interval allows for rounds of the same game being alike". Cloud9's Haven Attack view says the lean is "corrected for the 9 economy-site cells tested".

### 2026-12-13: seventeenth Air session (issue 42)

- **Prompt.** The eighteenth prompt in [air/PROMPTS.md](air/PROMPTS.md). Claude Code found the faults by reading the views and reproduced them in a browser before writing it: match-sheet pins were keyed by the finding id, which 16 ids share across team-maps (`op:defender:usage` on 58), so pinning NRG Bind's Operator finding removed Ascent's; a pin copied before issue 41 still printed NRG Haven's Viper wall at 95% CI 58%–84%; a malformed stored pin blanked the app.
- **What it did.** `af3094e`: the pin rules in a pure module, `web/src/pins.ts` (key by team, map, self-scout, Games scope and id; toggle; refresh and merge; a shape check that migrates old pins and drops unreadable ones). Pins record their scope, the analysis version and the data build; `/api/meta` gives `analysis_version`, outside the cached payload, so no `ANALYSIS_VERSION` bump. The sheet re-fetches stale pins when it opens, lists a finding no longer produced without numbers, prints the scope when it is not All, calls the footer date the data build, and wraps each item in an error boundary. First view tests: `pins.test.ts` and `MatchSheet.test.tsx`.
- **Review outside the IDE**, by Claude Code:
  - 293 pytest tests and 77 Vitest tests passed (59 before); `npm run build` and `sightline check` passed.
  - In a browser on the restarted server: NRG Ascent's and Bind's "Operator on defense" pin independently, and Bind's again under Last 10, which the sheet labels "LAST 10 GAMES". Old-shape pins written by hand into local storage: NRG Haven's Viper wall with its pre-issue-41 rate was refreshed and printed "Often … 95% CI 44%–90%" with the note that it was pinned before the scope was recorded; a pin under an id Lotus no longer produces read "No longer a finding in the current analysis (pinned 2026-12-12)" with no numbers; a pin with `layer: null` was dropped and the sheet said "1 stored pin could not be read". The footer reads "data built 2026-12-12 · analysis version 36". The owner's stored pins were saved first and restored afterwards.
  - Not checked in a browser: the error boundary's fallback, because the shape check drops a malformed pin before it renders; it is covered by a unit test that renders the fallback directly.

### 2026-12-13: eighteenth Air session (issue 43)

- **Prompt.** The nineteenth prompt in [air/PROMPTS.md](air/PROMPTS.md), from the 2026-12-13 (b) re-score, with the owner's two choices: team-specific needs a lift of 2 in the team's own circle and in a circle of max(radius, 8 m); the small fixes go in a second commit. Claude Code measured the rule before writing it: on the 83 review team-maps, 56 of 123 team-specific setups would stay.
- **What it did.** `7b8e804`: a second league baseline per setup in the area circle (`setups.AREA_RADIUS_CM` = 800), `findings.smaller_lift`, `setup_label` and `setup_context`; the label, the score's distinctiveness and the self-scout tell use the smaller lift; a spot rare only at its own circle reads "Rare at this exact spot, not in the area"; the card and the evidence panel show both league rows; DEVPOST's second insight rewritten with both circles; `ANALYSIS_VERSION` 37. `92be87f`: `stats.keyed_rate` for the Operator and Attack views' team rates; count and 95% CI on the Operator usage statement, bars, holder shares, spot and opening-kill rates, the Attack "Them" column and the Utility rates; the board's empty state names each kind's bar; the source note says cast positions are interpolated; 404 for an unknown team or map; `ANALYSIS_VERSION` 38.
- **Review outside the IDE**, by Claude Code:
  - 306 pytest tests and 86 Vitest tests passed (293 and 77 before); `npm run build` and `sightline check` passed.
  - The 83 review team-maps dumped again and compared with the dump after issue 42: 417 findings before and after, no finding's k, n or interval changed. Setup labels: 56 of 123 team-specific stay, 67 become "rare spot", 1 "between" becomes team-specific (team 3416 on Split, Razorvine at B Tower: no other team's cast within its 2.6 m, 21% within 8 m, lift 2.6); map-standard 98 and between 93 unchanged. The top finding changed on 20 of the 73 team-maps with findings. Air's own count, on its 84 team-maps, is 143 to 65; Claude Code's set is chosen differently and gives 123 to 57, the figure predicted before the prompt.
  - Cloud9 Lotus Shear at attacker spawn: team-specific, 148/3601 within 3.2 m and 673/3601 within 8 m (3.4×), still rank 1. NRG Haven Viper wall: team-specific, 66/1458 within 2.6 m and 176/1458 within 8 m, rank 1. NRG Lotus Shear at attacker spawn: map-standard, 45% within 13.5 m. DEVPOST's rewritten second insight matches these numbers.
  - On the restarted server: `findings`, `scope`, `setups`, `operator` and `attack` return 404 with "Unknown team: …" or "Unknown map: …"; NRG on Breeze, a map it never played, still gets an empty 200. `/api/meta` reports analysis version 38.
  - In a browser: the source note reads as specified; the Operator view's bars print the CI on a second line ("Full buy 2% · 2/87, 95% CI 0.6%–8%" for Cloud9 Lotus); the Attack table prints "48% (42/88)" with "95% CI 38%–58%" under it. Ability samples, used by the Operator view, take the GRID event's own position, so the note's "Operator positions come from the events themselves" holds. The owner's local storage was saved first and restored afterwards.
  - Found: a setup card's lift chip can name a different circle from the rate bar beside it. Cloud9's Shear card prints "league 4%" on the bar (the 3.2 m circle) and "Team-specific · 3.4× league" on the chip (the 8 m circle), where 63% over 4% reads as about 15×. The same holds on 137 of the 315 setup cards on the 83 team-maps, every card whose smaller lift is the area's, including "between" cards such as Cloud9's Toxic Screen at A Lobby ("league 47%", "1.0× league"). Opened as issue 44.

### 2026-12-13: nineteenth Air session (issue 44)

- **Prompt.** The twentieth prompt in [air/PROMPTS.md](air/PROMPTS.md), from Claude Code's review of issue 43: a setup card's lift chip could use the 8 m area circle while its rate bar printed only the team-circle league, so Cloud9's Lotus Shear card read "league 4%" beside "3.4× league" (137 of 315 cards on the 83 review team-maps). It asked for every league number on a two-circle card to name its circle, with the chip's multiple dividing out of numbers the card prints.
- **What it did.** `0d6e6f3`, frontend only: on a setup card whose area circle is wider than its own, the rate bar prints both league rates with their radii ("league 4% within 3.2 m, 19% within 8 m"), draws a second, fainter tick for the area rate and says the same in its aria-label; the chip names the circle of its multiple ("Team-specific · 3.4× league within 8 m"); an own circle that would round to "8 m" prints "7.9 m". Cards with one circle and non-setup findings read as before. New `web/src/components/leagueCircles.test.tsx`, with a rule check run over a table of synthetic setups. `ANALYSIS_VERSION` stays 38.
- **Review outside the IDE**, by Claude Code:
  - 306 pytest tests and 93 Vitest tests passed (86 before); `npm run build` and `sightline check` passed.
  - In a browser, every Tendencies card of Cloud9 and NRG on every map they played was read from the page and checked against the rule, allowing for the rounding of each printed number: 79 cards (40 for Cloud9, 39 for NRG), 53 with a multiple on the chip, 46 of them naming a circle, none broken. Cloud9's Shear card reads "63% · 50/79 … league 4% within 3.2 m, 19% within 8 m" and "Team-specific · 3.4× league within 8 m". The owner's local storage was saved first and restored afterwards.
  - On the 83 review team-maps, 5 setups have an own circle between 7.5 m and 8 m; their league sentences print the own radius to one decimal (7.5 m to 7.9 m), as the card does.
  - Nit, not opened as an issue: the two ticks differ only in opacity, so the bar alone does not say which is which; the text beside it and each tick's tooltip do.

### 2026-12-13: twentieth Air session (issue 45)

- **Prompt.** The twenty-first prompt in [air/PROMPTS.md](air/PROMPTS.md), the owner's choice after the (b) re-score gave Design 6: compact finding cards. Claude Code measured first: at 1440x900 one card was fully visible at a time (cards 257-313 px in a 556 px list; Cloud9 Lotus's 11 findings took 3,246 px of scrolling), at 1280x800 also one. Goal: four cards at 1440x900 and three at 1280x800.
- **What it did.** `10c95f0`, frontend only: the kicker carries the confidence glyph; the title line carries the big rate, right-aligned; the bar shares a line with the league text; one ledger line holds k/n, what n counts and the 95% CI; the chip sits below. The statement is hidden visually on the card and stays in the DOM and the button's accessible name; the Finding panel prints it in full (Air reports that a two-line clamp left three cards at 1440x900). From 1200 px the findings column is 37vw (300-480 px). The Utility setup list uses the same card. New `compactCard.test.tsx`; `leagueCircles.test.tsx` reads the league from its own span. `ANALYSIS_VERSION` stays 38.
- **Review outside the IDE**, by Claude Code:
  - 306 pytest tests and 99 Vitest tests passed (93 before); `npm run build` and `sightline check` passed.
  - Measured in the built-in browser with emulated viewports. At 1280x800: 3 cards fully visible on Cloud9 Lotus and on NRG Haven (list 456 px; cards 134 px, 148 px when the ledger line wraps, 101 px without a league). At 1440x900: NRG shows 4 on every map with 4 or more findings; Cloud9 shows 4 on Pearl and Corrode but 3 on Lotus, Haven and Icebox, because cards whose ledger line runs to 64-71 characters wrap to 148 px at the 444 px column (5 of Lotus's 11). Air's record says 4 on both teams at 1440x900; that did not reproduce here. At 768 and 375 px: no horizontal overflow and no element outside its card (cards 134 and 159 px). Smallest type on a card 11 px. The floor plan at 1440x900 is 581x474 px on Cloud9 Lotus.
  - The issue 44 rule still holds with the new markup: on every NRG map at 1440x900, 27 cards carry a multiple and none breaks it. The Utility list: 14 cards of 134 px, nothing outside a card.
  - Opened issue 46: the ledger-line wrap above, and Operator usage titles that already carry the rate ("Operator on defense: 32% of rounds"), now printed again beside it in large type (72 of 417 findings). DEVPOST's line was corrected to "three or four at 1440x900". The owner's local storage was saved first and restored afterwards.

### 2026-12-13: twenty-first Air session (issue 46)

- **Prompt.** The twenty-second prompt in [air/PROMPTS.md](air/PROMPTS.md), from the issue 45 review. Claude Code measured first: the card's ledger font advances 6.6 px per character and its line is 409.6 px wide at 1280x800 and 416 px at 1440x900, so 62 and 63 characters fit; on the 83 review team-maps 402 of 417 findings had a ledger line of 60 characters or more, the longest 85.
- **What it did.** `e21492a`: every finding carries `rate_label_short`, defined once per kind in `findings.SHORT_LABEL` ("rounds on Vyse", "rounds with an Operator bought", "Operator rounds here before 0:20", "full-buy plants", "rounds with opening duel here"), and the card's ledger line prints it; the full `rate_label` stays in the aria-label, the evidence panel and the match sheet. The Utility list prints the same short label. Operator usage titles became "Operator on defense" / "Operator on attack". `tests/test_card_label.py` checks the worst case ("999/999 <label> · 95% CI 99.5%–>99.9%") against 62 characters for every agent in the catalog; Vitest checks the card and the pin refresh to the new title. `ANALYSIS_VERSION` 39. Air wrote that it had not measured cards in a browser.
- **Review outside the IDE**, by Claude Code:
  - 315 pytest tests and 103 Vitest tests passed; `npm run build` and `sightline check` passed.
  - Re-ran the findings on the 83 review team-maps and compared them with the issue 43 dump: 417 findings, every one with a short label; no k, n, interval, score or order changed; no title contains "%" (57 "Operator on defense", 15 "Operator on attack"); the longest card line is 54 characters.
  - Measured in the built-in browser with emulated viewports. At 1440x900: 4 cards fully visible on every Cloud9 and NRG map with 4 or more findings (Cloud9 was 3 on Lotus, Haven and Icebox before). At 1280x800: 3 on each of those maps. No ledger line wraps; cards are 134 px, 101 px without a league. At 768 and 375 px: no horizontal overflow and nothing outside a card. The issue 44 rule holds on every card measured. On Cloud9 Lotus the Operator card reads "Operator on defense", big rate 12%, ledger "14/117 rounds with an Operator bought", while the aria-label keeps "14/117 defense rounds with an Operator bought".
  - Small things left as they are: the opening-duel label drops "their" ("rounds with opening duel here"), and `count_label_short` sits between two constants in `setups.py`. DEVPOST's line now says "four at 1440x900 and three at 1280x800". The owner's local storage was saved first and restored afterwards.

### 2026-12-14: twenty-second Air session (issues 47, 48, 49)

- **Prompt.** The twenty-third prompt in [air/PROMPTS.md](air/PROMPTS.md), from the 2026-12-14 outside re-score. Claude Code measured first on the 83 review team-maps: 41 of 67 "rare spot" setups and 8 of 57 team-specific ones had a league share of 20% or more that the sentence called "only"; one lift of 1.953 printed as "2.0×"; 98 map-standard sentences had no count. On Cloud9's and NRG's self-scout maps, 32 of 70 notes said "little to read" and 53 named no alternative, yet all were led by "Vary it:".
- **What it did.** Three commits. `b905214` (issue 47): label sentences give this team's share and every league share with its count and never call a share rare or only; `spot_only` is worded "Spot, not area" (key kept); a lift under 2 that would round to 2.0 prints two decimals rounded down; the match sheet prints league shares with counts and the label chip. `2397b77` (issue 48): every finding carries `self_scout_kind` (`tell_alternative`, `tell`, `map_standard`), and the match sheet and Finding panel lead with "Vary it", "A tell" or "Little to read" from it. `9ed320c` (issue 49): every route uses the same `LastN` and a new `Since` type, so a bad `last_n` or `since` is 422; six requests added to `api.http` (Air says PyCharm's HTTP Client was not run). `ANALYSIS_VERSION` 40.
- **Review outside the IDE**, by Claude Code:
  - 380 pytest tests and 113 Vitest tests passed; `npm run build` and `sightline check` passed.
  - Re-ran the findings on the 83 review team-maps: 417 findings, no k, n, interval, score or order changed against the issue 46 dump; every league share in a setup sentence carries its count; no setup sentence, chip or tooltip says rare, rarely or only. The 23 opening-duel contexts still open "A rare spot, not a habit: it is in a minority of their rounds", which is about the team's own share and was left.
  - On the running API: Sentinels Split reads "Twice the league at this spot, not in the area: … this team 97% (114/118); other teams 45% (1635/3619) …"; bad `last_n` on operator, attack and setups and bad `since` answer 422, valid values 200. Self-scout notes on Cloud9's and NRG's maps: 32 map_standard, 25 tell, 6 tell_alternative among setups, every kind matching its text.
  - In the built-in browser, Cloud9 Lotus with all 11 findings pinned: the match sheet's lead-ins are "A tell:" and "Little to read:", the league line carries counts ("league 4% (148/3601) within 3.2 m, 19% (673/3601) within 8 m") and the label chip; the Finding panel heads the note "Self-scout · Little to read"; no visible text says rare or only. The lead-in repeats the note's own opening ("A tell: This is a tell: …"), opened as issue 51. The owner's local storage was saved first and restored afterwards.

### 2026-12-14: twenty-third Air session (issue 51)

- **Prompt.** The twenty-fourth prompt in [air/PROMPTS.md](air/PROMPTS.md), from the issues 47-49 review: the self-scout lead-in repeated the note's opening ("A tell: This is a tell: …"), and while writing it Claude Code found the opening-duel league share and the forwardness percentile printed without counts.
- **What it did.** `37994ae`: notes start with what an opponent would see ("An opponent scouting you would see …"); "This is a tell:", "Most teams do this:" and "so it gives them little to read" are gone, since `self_scout_kind` picks the lead-in. The opening-duel statement, counter and note print the league share's k/n, and the forwardness note says over how many teams its percentile is taken. `ANALYSIS_VERSION` 41.
- **Review outside the IDE**, by Claude Code:
  - 381 pytest tests and 116 Vitest tests passed; `npm run build` and `sightline check` passed.
  - On the running API, Cloud9's and NRG's maps: all 70 self-scout notes start "An opponent scouting you would see …" or "Your full-buy site choice …"; none repeats a lead-in. Every opening-duel statement, counter and note prints the league share with its count ("against 4% of other teams' attack rounds (71/1612, lift 3.9)"); the forwardness note reads "further forward than 97% of 78 other teams' Operator players (team medians)".
  - In the built-in browser, Cloud9 Lotus with all 11 findings pinned: the match sheet reads "A tell: An opponent scouting you would see …" and "Little to read: An opponent …"; the Finding panel heads the note "Self-scout · A tell". The owner's local storage was saved first and restored afterwards.

### 2026-12-14: twenty-fourth Air session (issue 50)

- **Prompt.** The twenty-fifth prompt in [air/PROMPTS.md](air/PROMPTS.md), after the owner left issues 21 and 50 to Claude Code: give Operator usage a league baseline and difference test, and add a short per-map summary of what differs from the league without losing the four cards at 1440x900. The prompt's example has an error: it calls the 14/117 Lotus defense rate Cloud9's; it is NRG's (league 1059/6725, 15.7%).
- **What it did.** `ace0cba`: each Operator usage finding has other teams' share on the same map and side by the same counting rule, its lift and a Newcombe interval on the difference; "more often", "less often" or "about as often", the counter, the self-scout kind and the card's chip follow that interval. `ANALYSIS_VERSION` 42. `f687437`: `/api/findings` returns a `summary` of up to three findings that clear their league test, with counts, or one line saying none does; it sits at the top of the Evidence column, because anything above the board would push the fourth card out.
- **Review outside the IDE**, by Claude Code:
  - 391 pytest tests and 122 Vitest tests passed; `npm run build` and `sightline check` passed.
  - League shares counted by hand from the store match the API: NRG Haven defense 1966/8061, NRG Lotus defense 1059/6725.
  - Findings dump on the 83 review team-maps: 0 rate, score or order changes across 417 findings. Of 72 Operator usage findings, 59 read about as often, 10 more often and 3 less often.
  - Air's docs counted 12 Operator usage findings for Cloud9 and NRG (11 about as often) and 17 team-maps with findings. The recount on the running API, Cloud9 (79), Cloud9 GC (3429) and NRG (97) on all 12 maps, gives 11 (10 about as often) and 16; the docs now give the recount, and the extra one was not traced.
  - In the built-in browser: 4 cards fully visible at 1440x900 and 3 at 1280x800 on Cloud9 Lotus, Haven, Pearl, Icebox and Corrode and NRG Lotus, Haven, Bind, Icebox, Fracture and Corrode, with the summary panel 92 to 236 px tall; no horizontal overflow at 768 and 375 px. A summary line selects its finding. On Cloud9 Haven the Evidence panel reads "Against league: +13.2 points (95% CI +2.7 to +25.0) · more often than other teams", and the match sheet shows the chip "More often than league · 1.5×" and the tell note. The owner's local storage was saved first and restored afterwards.

### 2026-12-14: twenty-fifth Air session (issues 52 to 57)

- **Prompt.** The twenty-sixth prompt in [air/PROMPTS.md](air/PROMPTS.md): the six issues from the 2026-12-14 (b) outside re-score.
- **What it did.** One commit per issue, `ANALYSIS_VERSION` 43 once:
  - `e1fc2ba` (52): one definition of "differs from the league". Operator forwardness is listed in the per-map summary, and its map draws the spawn-to-spawn axis with the team median, its interval and the league median.
  - `3777d51` (53): flank-watch wording and the "will be detected" counter only for Trapwire, Trademark and Sonic Sensor, whose official descriptions say they reveal or scan for enemies. Other placeables are worded neutrally.
  - `bad21d4` (54): attack smoke and stall counters state only the cast time they counted.
  - `1fb6f42` (55): self-scout statements and view headers address the team.
  - `79ef251` (56): one map-standard rule for the label, the chip, the score and the self-scout kind.
  - `57812a1` (57): equal Attack site circles, the singular Utility caption, 404 JSON for unknown API paths, and a visible "+N maps" control when the map chips overflow.
- **Review outside the IDE**, by Claude Code:
  - Tests and checks:
    - 420 pytest tests and 138 Vitest tests passed; `npm run build` and `sightline check` passed.
    - coverage.py: 94% of `sightline/`, 87–100% of each analysis module, 98% of the API module.
  - Findings on the 83 review team-maps, computed directly without the result cache and compared with the issue 50 dump:
    - The same 417 findings, with 0 rate, score or top-3 order changes.
    - The API returns the same findings on all 83, so the cache entries written during the session match.
  - What changed is wording:
    - 69 labels became map-standard (47 from between, 22 from rare at this exact spot) on 41 team-maps.
    - 64 smoke and stall counters lost "as their execute starts", on 42 team-maps.
    - 55 flank counters now say "detected" instead of "spotted".
    - 32 device counters are neutral.
    - 34 statements no longer say "covers the flank" (27 opponents', 7 Cloud9's).
    - All 40 Cloud9 self-scout statements are in the second person; the only "their" left is in "other teams … their defense rounds".
  - Air's docs give 76 labels and 72 counters on 84 team-maps. The recount above is on the 83 of the review dump; the extra team-map was not traced.
  - NRG Ascent's summary now lists the forwardness finding (38%, interval 28%–51%, league median 25%, 78 teams). On the 83 team-maps every team-specific setup and forwardness finding is in its summary, except where the summary's three lines are already full (2 cases).
  - `GET /api/teams` answers 404 with JSON; app routes still answer the page.
  - In a headless Edge driven by Playwright:
    - NRG Ascent's forwardness finding draws the axis, median, interval and league median, with a legend.
    - Cloud9 Haven Attack reads "Where you hit", with six site circles of one radius and the share printed.
    - The Cloud9 map chips scroll, with a "+1 map" control, at 1440x900 and 1280x800.
    - Cloud9 Lotus keeps 4 cards at 1440x900 and 3 at 1280x800.
    - No page-level sideways overflow at 768 and 375 px.
    - The singular Utility caption was seen only in its Vitest test: no reviewed map had a single setup.

## Setup

1. Install the **JetBrains Toolbox App** from jetbrains.com/toolbox-app, then install **PyCharm** from it. Since 2025.1 PyCharm is one product: the core features are free, and Pro features need a subscription (the hackathon's JetBrains codes arrive by email within 5 business days of registering).
2. Open the cloned `sightline/` folder as the project and choose *Trust Project*. Set the interpreter to the existing `.venv` (*Settings → Python → Interpreter → Add Interpreter → Add Local Interpreter → Select existing → `.venv\Scripts\python.exe`*).
3. The shared run configurations load with the project (`.idea/runConfigurations/`): `Sightline: serve`, `Sightline: tests`, `Sightline: check`, `Sightline: warm cache`.
4. Install **JetBrains Air**: from *Settings → Plugins → Marketplace* (search "Air"), or bundled in the 2026.3 EAP builds. Air runs coding agents (Junie, Codex, Claude Agent) inside the IDE. Per JetBrains' docs, Claude Agent's chat view needs a JetBrains AI subscription, while its terminal interface can use a Claude subscription. Agents read `AGENTS.md` at the repository root.

## Planned work in the IDE

The verified open issues in [docs/judging/SELF_REVIEW.md](judging/SELF_REVIEW.md), done as real IDE and Air work:

| Work | IDE feature it uses |
|---|---|
| ~~Reclassify thrown utility (issue 3)~~ | Done in Air, `2fde701` |
| ~~Site preference against chance; timing per economy (issue 4)~~ | Done in Air, `56ab9b7` |
| ~~Early-Operator denominator and rotation claim (issue 5)~~ | Done in Air, `6b95d9a` |
| ~~Tests for setups, attack, Operator and findings (issue 8)~~ | Done in Air, `881625d`; coverage measured |
| ~~Operator percentile against team medians (issue 7)~~ | Done in Air, `28a33fc` |
| ~~Totals next to capped evidence lists (issue 14)~~ | Done in Air, `4f26ff0` |
| ~~Last-N-games filter in the UI (issue 9)~~ | Done in Air, `731ec8b` |
| ~~Forwardness spawn axis (issue 15)~~ | Done in Air, `7a983c7`; store rebuilt |
| Checked requests for every `/api` route, shape and invariants only, no data ([`api.http`](../api.http)) | HTTP Client; written by the agent in Air; run in PyCharm 2026-12-12, all 13 requests passed ([screenshot](jetbrains/2026-12-12-pycharm-http-client-api.jpg)) |
| Store inspection while verifying the fixes | Database tool window on `.cache/sightline.sqlite`, read-only |

## Evidence to keep

- Commits made from the IDE (author and message), linked here.
- Screenshots of the run configurations, the profiler result and the Air session.
- `.idea/` project files that are safe to share (run configurations), committed; personal files stay ignored (`workspace.xml` and others are in `.gitignore`).
