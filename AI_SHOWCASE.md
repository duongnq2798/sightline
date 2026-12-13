# How AI was used to build Sightline

This is a factual log of how AI coding tools took part in building this project, what was checked by hand, and what the AI got wrong. It is kept up to date as work continues.

## Tools

| Tool | Used for | Status |
|---|---|---|
| Claude Code (Claude Opus model) in the Claude desktop app | Research of the rules and the data, data pipeline, analytics, API, frontend, docs, browser testing | Used from the start |
| PyCharm 2026.3 (JetBrains IDE) | Interpreter set-up, the shared run configurations, the test runner with coverage; see [docs/JETBRAINS.md](docs/JETBRAINS.md) | Used from 2026-12-12 |
| Claude Agent in JetBrains Air (inside PyCharm) | Self-review issues 3, 4, 5, 7, 14, 8, 15, 9, 16, 10, 18, 19, 20, 24, 25, 23, 27, 17, 29, 28, 30, 31 and 32, the place wording and the HTTP Client request file `api.http`: code, tests and commits `2fde701`, `56ab9b7`, `6b95d9a`, `28a33fc`, `4f26ff0`, `881625d`, `7a983c7`, `731ec8b`, `0dab0e7`, `e37acdf`, `d7ac512`, `a728a81`, `0fcae89`, `ea9391b`, `cf8f85a`, `0624603`, `8514845`, `1db09b2`, `3be4aac`, `1f686e6`, `2d422da`, `bf727a8`, `612f6d4`, `0a4a85a`, `36862da`, `7dc18b8`, `4c0d1cd`; prompts in [docs/air/PROMPTS.md](docs/air/PROMPTS.md), log in [docs/JETBRAINS.md](docs/JETBRAINS.md) | Used from 2026-12-12; each commit reviewed afterwards by Claude Code |

Claude's "Help improve Claude" setting (use of chats for model training) was turned off (confirmed on 2026-12-10), as the data license requires for AI tools.

## The product contains no language model

Sightline's findings are counted, not generated. Every sentence is a fixed template filled with numbers from the analysis store. This was a deliberate choice: a coach must be able to trust that "71 of 74 rounds" really is 71 of 74.

## What the AI did, and what was decided by the human

| Step | AI contribution | Human decision or check |
|---|---|---|
| Rules and eligibility | Read the Devpost pages, rules and data license; wrote the verification docs | Registered for the hackathon; confirmed the training opt-out |
| Category | Scored the three categories against the data actually available | Chose Category 1 (VALORANT) |
| Data exploration | Profiled the feed: event types, which fields carry positions, the supplement's sample rates | Approved "data before AI": build the analytics engine first |
| Pipeline and analytics | Wrote the streaming parser, store, clustering, statistics and findings | Set the trust rules: no invented data, intervals on every rate, limits shown in the UI |
| Frontend | Wrote the React app and the design system; drove a real browser to test it at 1440 px and 375 px | Delegated design choices within the brief ("whatever gives the best chance to win") |

## Mistakes the AI made and caught by verification

Recorded because they show where AI output needs checking.

1. **Floor plans skewed by stray positions.** The first map rasters included a small cluster of out-of-map positions, which squeezed Haven into one corner of the frame. Caught by looking at the rendered screen; fixed by removing small disconnected regions before framing (`maps._main_area`), then checking all 12 maps on one contact sheet. A unit test now covers it.
2. **Ranking favoured habits the whole league shares.** The first ranking put a Viper wall that 91% of teams also run at the top of the board. Fixed by scoring with the interval's lower bound times a distinctiveness factor from the league lift (`findings._distinctiveness`), with a test.
3. **Awkward generated English.** Templates produced "around the buy phase" and "during the start of the round", and one counter used "he" for a player. Fixed by making time phrases carry their own preposition and by using "they"; a test pins the phrases.
4. **Wrong claim in the docs.** A first draft of the architecture doc said casts were joined to the supplement "by closest frame in time". The code joins by event ID. Caught by re-reading the code before publishing; corrected.
5. **Wrong scale in the UI.** The Operator forwardness percentile is 0–100 from the API, but the first UI version treated it as 0–1. Caught on review of the API code; fixed.
6. **Slow first version.** Findings first took 70–100 s per team and map. Profiling showed one baseline query running 148 times; caching the league arrays and adding indexes brought it to 3–8 s cold and about 50 ms cached.
7. **Parser bugs that synthetic tests alone missed.** The first parser tests, built on hand-made feeds, all passed. Checking invariants on the real store afterwards ("one row per player per round", "ten players per round") found two bugs: a round replayed after a match restore was counted twice (16 rounds in 11 series), and benched roster entries (`participationStatus: inactive`) were counted as players (1,167 rounds). Both now have a failing-first test that reproduces the real event order, and the store was rebuilt.
8. **Setup lift counted by two different rules.** The AI computed a team's setup rate from DBSCAN cluster membership but the league baseline from a fixed circle, so the "team-specific" lift was inflated. Caught by an independent AI reviewer acting as a skeptical judge (`docs/judging/SELF_REVIEW.md`, issue 2) and confirmed by reading the code. Fixed by counting both rates with one circle rule (`setups.in_circle`), with tests. Re-read from the store afterwards: the headline example, Xeppaa's Shear on Lotus, went from 60/79 (lift 20.6) to 48/79 (lift 16.5); lifts fell across the board, and the docs were updated to the new numbers.
9. **The wrong interval for small samples.** The AI used a Wald interval for the difference in win rate with and without a setup, which gives meaningless bounds with a handful of rounds. Caught by the same review (issue 6). Replaced with Newcombe's hybrid score interval, checked against the worked example in Newcombe (1998); differences are no longer stated below 10 rounds on either side.
10. **Site leans tested against zero.** The first attack findings called a site lean when its interval was above 0, so nearly every team "leaned" somewhere, and a pooled "all rounds" bucket repeated the others. The early-Operator finding hid its denominator, read "drops to 0%" from a missing cluster and claimed the Operator "usually rotates off", which the data cannot show. Caught by the same review (issues 4 and 5) and fixed by the Claude Agent in JetBrains Air. A lean now needs its 95% lower bound above both chance (1/k sites) and the league's share in the same economy. The share after 0:20 is now counted over the same Operator rounds. Effect, re-counted on the store over the 159 team-maps with at least 60 attack rounds: attack findings fell from 380 to 14 and early-Operator findings from 9 to 3.
11. **A median ranked against single positions.** The Operator forwardness percentile compared a team's median position with individual positions of other players, and the league query used different event sources from the team's. Caught by the review (issue 7) and fixed by the Claude Agent in Air: a team's median is now ranked against other teams' medians, using one source list and one holding rule. No percentile is given below 10 qualifying teams.
12. **A scale that was never checked.** Forwardness was documented as 0 at a team's own spawn and 1 at the enemy spawn. It was not checked against the data until the Claude Agent in Air noticed that defender medians come out negative (about −0.3). The cause, found by the Claude Agent in Air on the store and in the raw feeds: the "spawn" was the position at the end of the buy phase, when defenders have already walked to their sites (96–99% within 25 m of a site on Haven and Lotus). The full state at round start holds the real spawns (each side within 2–3 m, 99–116 m apart). The parser now takes the spawn from there; after a rebuild, Haven's spawns are 114 m apart (was 34 m) and its sites sit at 0.31–0.43 (was −0.42 to −0.08). Self-review issue 15. A second error sat on top of the first. While the issue was open, the docs said the league ranking was unaffected because every team was measured on the same axis. That was wrong: the old axis pointed in a different direction, so ranks moved. NRG's Operator on Lotus defense went from further forward than 77% of 79 teams to 61%.
13. **Every map drawn mirrored.** The AI wrote the floor-plan code with world x to the right and y up, and nobody compared the result with the game. Coaches found the maps hard to recognise, which the self-review had noted as a design weakness without finding the cause. Caught by Claude Code when it laid the floor plans over the published minimaps using the published world-to-minimap formula: walls and sites lined up only after a reflection across the diagonal. Fixed by the Claude Agent in JetBrains Air (issue 16), with a test that pins the orientation.
14. **The demo's headline lift inflated elevenfold.** The AI floored a setup's comparison circle at 1.5 m, below the 2.6–3.2 m distance that formed the cluster, so a very tight team cluster shrank the circle the league was counted in. Other teams' casts 2 m away, doing the same job, were missed: NRG's Haven Toxic Screen read 6 of 1,458 league rounds (lift 177.8). Caught by a fresh Claude reviewer acting as a skeptical judge, which recounted the baseline at 3 m and 5 m; Claude Code confirmed 6, 70 and 120 rounds. Fixed by the Claude Agent in JetBrains Air (issue 18): the circle is floored at the clustering distance, and the finding now reads 66 of 1,458 (lift 16.2).

15. **A display rule tested only on round numbers.** Asked for frontend tests, the Claude Agent in Air changed `pct` so that a rate just short of 1 never prints as 100%, and tested it with an upper bound of exactly 1. On the store, the Wilson upper bound for a perfect rate (k = n) comes out as 0.9999999999999999, so a 66/66 setup's card would print "100%" over the interval "94%–>99.9%", an upper bound below the rate (issue 32). Caught by Claude Code in review, by checking the new rule against the values the live API returns. Fixed by the Claude Agent in Air (issue 32): the interval ends are exact, and Python and the app print percentages from one case table.

## How results were verified

- Unit tests for the statistics and analysis helpers, the feed parser and the store build (synthetic inputs only; `tests/feedkit.py` builds feeds in the GRID event format with invented IDs).
- Mutation checks: new tests that pass on the first run are checked by breaking the rule they guard and watching them fail (done for the league exclusion and the holding-until-death rule).
- Coverage measured with `coverage run --source=sightline -m pytest`: `sightline/` 93%, each analysis module 87–100%, the API 97% (re-measured 2026-12-13; the API was 46% before issue 30).
- Invariant checks on the real store after each build (one row per player per round, ten players per round, no duplicate events).
- Type-checked production build of the frontend on every change.
- Every screen was opened in a real browser against the full store; findings were cross-checked by opening their rounds in the replay.
- Numbers in the docs were read from the built store, not typed from memory.
