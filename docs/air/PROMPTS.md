# Prompts for the Air agent

The prompts actually pasted into the Claude Agent in JetBrains Air (PyCharm), word for word, for the open issues in `docs/judging/SELF_REVIEW.md`. What happened in each session is recorded in `docs/JETBRAINS.md`.

Issues 2 and 6 were fixed on 2026-12-12 by Claude Code in the Claude desktop app, outside Air.

---

## Issue 3: thrown utility classed as placed (first prompt, sent 2026-12-12)

```
Read AGENTS.md and docs/judging/SELF_REVIEW.md (issue 3) first.

Problem: sightline/catalog/abilities.py classes Vyse's Razorvine, Killjoy's Nanoswarm and Deadlock's
Barrier Mesh as "placeable", which is_local_placement() treats as "the device sits where the caster
stood". All three are thrown, so the cast position is the throw spot, not where the device lands.

Fix: give them a thrown class, so the UI and the finding text say "thrown from here, aimed this way"
instead of "placed here". Check what else uses classify() and is_local_placement(), in Python
(setups.py, findings.py, the API) and in web/src, and make sure each of those callers still behaves
correctly. Setup detection must still cluster these abilities: detect_setups() is called with
classes=("placeable",) by default, so either add the new class to the default or explain why not.
Shear and Arc Rose need the same check.

Tests: extend the tests for the new classes (synthetic ability ids only, no data).
Then bump ANALYSIS_VERSION in sightline/api/cache.py, run python -m pytest and
cd web && npm run build, and summarise the diff. Do not commit.
```

---

## Issues 3 (commit), 4 and 5: the second prompt, sent 2026-12-12

This replaced the planned issue 4 prompt once issue 3 had been reviewed. The agent made commits `2fde701`, `56ab9b7` and `6b95d9a` from it.

```
Your issue 3 change was reviewed outside the IDE: 80 tests pass, the web build passes, and on the
real store the thrown-trap setups are still detected. Now do three things in order, committing after each.

Commit rules for every commit:
- Run python -m pytest, cd web && npm run build, and python -m sightline check first. All must pass.
- Stage only the files you changed by name (plus .idea/sightline.iml, which PyCharm rewrote). Never
  git add -A. Never stage .cache/, .venv/, web/dist/, *.sqlite, *.zst, *.jsonl.
- The commit message gets a one-line subject, a short body, and the line
  "Made with Claude Agent in JetBrains Air (PyCharm)." before the trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py once per analysis change.
- Mark the issue Fixed in docs/judging/SELF_REVIEW.md with today's date and one line on what changed.

1. Commit the issue 3 change now.

2. Issue 4 (docs/judging/SELF_REVIEW.md), in sightline/analysis/attack.py, findings.py and the Attack view:
   - Judge site preference against chance (1/k, k = number of sites on the map) and against the league's
     share for that site and economy, not against 0. Only call it a lean when the Wilson lower bound is
     above both. Put both reference numbers in the finding text, e.g. "62% of full-buy plants on S2,
     where chance is 50% and the league plants S2 in 48%".
   - Compute plant timing per economy bucket, not pooled.
   - Drop the "all" economy bucket from the API output, the findings and web/src.
   - Add tests/test_attack.py with synthetic inputs only.
   Commit.

3. Issue 5, the early-Operator finding in findings.py (_operator_findings):
   - State the denominator explicitly: of how many Operator rounds on that side.
   - "after 0:20 that spot drops to X%" currently comes from the nearest mid-round cluster, and reads
     0% when there is no cluster. Measure it directly instead: the share of those Operator rounds with
     an engagement position inside the early cluster's radius after 0:20.
   - Remove "when they usually rotate off": rotation is not observable in the data.
   - Add tests with synthetic inputs only.
   Commit.

Finish with a short summary of the three commits (hashes and one line each) and anything you could not
verify. Do not push.
```

---

## Issues 7, 14 and 8: the third prompt, sent 2026-12-12

The agent made commits `28a33fc`, `4f26ff0` and `881625d` from it.

```
Your commits 2fde701, 56ab9b7 and 6b95d9a were reviewed outside the IDE: 100 tests pass, the build and
sightline check pass, and the store re-count is recorded in AI_SHOWCASE.md (mistake 10). One follow-up was
committed in 140230d (a survivorship caveat in the early-Operator context; ANALYSIS_VERSION is now 8).
Read AGENTS.md again, then do three things in order, committing after each. Same commit rules as before:
- Run python -m pytest, cd web && npm run build, and python -m sightline check first. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  *.sqlite, *.zst, *.jsonl.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py once per analysis change.
- Mark the issue Fixed in docs/judging/SELF_REVIEW.md with today's date and one line on what changed.

1. Issue 7 (sightline/analysis/operator.py, "aggression"): the forwardness percentile compares the team's
   median forwardness with individual league samples, and the league samples come from different sources
   than the team's. Rank the team's median against the per-team medians of every other team on the same map
   and side, computed from the same sample sources and the same holding rules as the team's own samples.
   Report how many league teams the percentile is over, and do not report a percentile when fewer than 10
   other teams have at least 20 samples. Update the finding text and the Operator view if they depend on it.
   Add tests with synthetic inputs only. Commit.

2. Issue 14: "every number opens its rounds" overstates, because evidence lists are capped (40-60 rounds)
   and Operator-usage findings list none. Wherever a list is capped, return the total count next to the list
   (e.g. evidence_total) and make the UI say "showing 40 of 79 rounds" when it is cut. Give Operator-usage
   findings their rounds as evidence. Do not remove the caps. Tests with synthetic inputs. Commit.

3. Issue 8: tests for setups, attack, Operator and findings. Coverage was measured in PyCharm at operator.py
   10%, attack.py 16% (before your test_attack.py), findings.py 21%, setups.py 22%. Add focused tests with
   synthetic inputs only (tests/feedkit.py or small in-memory stores; never the real .cache store) for the
   paths a judge would question: detect_setups on a tiny synthetic store, operator.profile buckets and
   presence, and findings() ranking and wording. Measure with python -m coverage run --source=sightline -m pytest
   then python -m coverage report (coverage is installed; pytest-cov is not) and put the before and after
   per-module figures in the commit body, as measured, not estimated. Mark issue 8 Fixed only if each of the
   four modules is at least 60%; otherwise mark it In progress with the figures. Commit.

Finish with a short summary of the commits (hashes and one line each), the coverage figures, and anything you
could not verify. Do not push.
```

---

## Issues 15 and 9: the fourth prompt, sent 2026-12-12

The agent made commits `7a983c7` and `731ec8b` from it.

```
Your commits 28a33fc, 4f26ff0 and 881625d were reviewed outside the IDE: 131 tests pass, the build and
sightline check pass, and coverage re-measured to your figures. The views were opened in a browser on the real
store: the "How far forward" card reads "further forward than 77% of 79 other teams", and capped evidence
shows its total (e.g. 60 of 70). Your defender-forwardness report is now issue 15 in
docs/judging/SELF_REVIEW.md, confirmed on the store: on Haven the median freeze-end positions of attackers and
defenders are only 34 m apart and the plant sites lie beyond the defender spawn. The Operator view's spot panel
prints the raw value as a percentage, e.g. "Forwardness -4%".

Read AGENTS.md again, then do two things in order, committing after each. Same commit rules as before:
- Run python -m pytest, cd web && npm run build, and python -m sightline check first. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  *.sqlite, *.zst, *.jsonl, .claude/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py once per analysis change.
- Mark the issue Fixed in docs/judging/SELF_REVIEW.md with today's date and one line on what changed.

1. Issue 15. First find out, read-only, what the recorded spawn position is: sightline/ingest/feed.py takes it
   from the player position in the state at the freeze_end event. Check on the real store (read-only queries,
   nothing written to the repo) whether those positions sit at the spawn or somewhere else, for example by
   comparing them with each side's earliest engagement positions, per map. Then fix the axis so that
   forwardness means what the docs say, or, if no reliable spawn point exists in the data, change the measure
   to something defensible (for example distance toward the enemy side's median early positions) and document
   it. Either way: the Operator view must not print a raw value that has no stated scale; the league rank stays.
   Report before and after numbers for two maps in the commit body, as measured. Tests with synthetic inputs.
   Update ANALYTICAL_METHODOLOGY.md, KNOWN_LIMITATIONS.md (the line about forwardness being a rank) and
   AI_SHOWCASE.md mistake 12 only with what you verified. Commit.

2. Issue 9: no recency or roster scope. Scope already has last_n_games, and /api/setups, /api/operator and
   /api/attack already accept last_n; /api/findings and findings.findings() do not (they take only since). Thread
   last_n through findings and check that every endpoint includes it in the cache key; add chips in the header for "All games", "Last 10" and "Last 20" that apply to
   every view, and show the resulting games count and date range in the top line. League baselines stay on all
   games; say so once in the UI. Tests with synthetic inputs (API with FastAPI's TestClient on a synthetic store,
   if practical). Commit.

Finish with a short summary of the commits (hashes and one line each) and anything you could not verify. Do
not push.
```

## Issues 16 and 10: the fifth prompt, sent 2026-12-12

The agent made commits `0dab0e7` and `e37acdf` from it.

```
Your commits 7a983c7 (issue 15) and 731ec8b (issue 9) were reviewed outside the IDE: tests, build and
sightline check pass; the Operator view reads "38% of the way from their spawn to the enemy spawn" and Last 10
works (NRG on Lotus: 10 of 11 games). A clean install from GitHub then found that `python -m sightline warm`
crashed on the Query(...) defaults from issue 9; that is fixed in 3af04e2 (validation moved to Annotated).

Since then, two facts were checked against public reference data. The file is already on this machine:
  C:\Users\eric\AppData\Local\Temp\claude\s\728095338927\scratchpad\vapi\maps.json
It is https://valorant-api.com/v1/maps as fetched on 2026-12-12 (a community API, not Riot's; the owner
approved using it). Read it from that path; do not fetch anything, and do not download or commit any image.

Fact 1: GRID positions are in the game's world coordinates. Every plant cluster from maps.sites() lies 0.6-19 m
from exactly one published site location (callouts with regionName "Site") and 40-125 m from the next.
Expected matches (cluster id = letter):
  haven S1=C S2=A S3=B | lotus S1=A S2=C S3=B | abyss, corrode, fracture, sunset: S1=B S2=A |
  ascent, bind, breeze, icebox, pearl, split, summit: S1=A S2=B

Fact 2: the app draws every map mirrored. The game's minimap places a world point at
  u = y * xMultiplier + xScalarToAdd,   v = x * yMultiplier + yScalarToAdd   (0..1, v pointing down)
and for all 13 maps xMultiplier > 0, yMultiplier < 0, same magnitude. So on the minimap screen-right is +y
and screen-up is +x. The app draws screen-right = +x and screen-up = +y (maps.raster: row 0 = max y;
web/src/components/MapView.tsx makeProject). That is a reflection across the diagonal. Laying the floor plan
on the minimap with the formula above matches walls and sites almost exactly on all 13 maps.

Read AGENTS.md again, then do two things in order, committing after each. Same commit rules as before:
- Run python -m pytest, cd web && npm run build, and python -m sightline check first. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  *.sqlite, *.zst, *.jsonl, .claude/, or anything under the scratchpad path above.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py once per analysis change.
- Record each issue in docs/judging/SELF_REVIEW.md with today's date and one line on what changed.

1. New issue 16: maps are drawn mirrored. Add it to SELF_REVIEW.md, then draw every map in the minimap's
   orientation: screen-right = +world y, screen-down = -world x. Change maps.raster and makeProject together so
   the raster and every overlay share one frame, and make sure every overlay (cast spots, aim rays, sightlines,
   Operator spots, site circles, spawns, kills and positions in the round replay) goes through the one
   projection. Anything drawn from an angle or direction vector must be converted by projecting two world
   points, not by reusing a screen angle. Check by computation on the real store: on Haven, A site must be at
   the top, B in the middle, C at the bottom, the attacker spawn on the right; on Ascent, A at the top and B
   at the bottom. Add a pytest that pins the orientation with a synthetic L-shaped set of positions. Open each
   view in a browser if you can and say which ones you looked at. Commit.

2. Issue 10: callouts. Add a small committed table, e.g. sightline/catalog/callouts.json, built once from the
   file above: per map, each callout's superRegionName, regionName and location x/y, plus a "source" note
   (valorant-api.com /v1/maps, fetched 2026-12-12, unofficial) — names and coordinates only. Then:
   - Give each plant cluster its letter by matching to the nearest published "Site" callout. Accept a match
     only within 25 m and only if the letters come out unique; otherwise keep the S-number. Keep the internal
     id stable if changing it would break the API or cached evidence; expose the letter for display.
   - Replace wording like "42 m from site S3" with the nearest callout when one is within a sensible distance
     you choose and state (e.g. "from A Lobby", "on B Site"), falling back to "N m from B site". Write
     "Attacker Side Spawn" as "attacker spawn". Keep the finding templates count-based; only the place words
     change.
   - Update every place that says the data does not name sites or that sites are numbered: App.tsx limits
     list, Attack.tsx and Tendencies.tsx captions, ANALYTICAL_METHODOLOGY.md, DATA_METHODOLOGY.md,
     KNOWN_LIMITATIONS.md, and docs/submission/DEMO_SCRIPT.md and DEVPOST.md (the demo examples become
     "Toxic Screen ... B site" on Haven and the Lotus Shear finding with its new place words; read them from
     the store). Credit the callout source in README next to the Riot note.
   - Tests with synthetic inputs for the letter matching (unique, too far, clash) and the place wording.
   Report the new titles of the top three NRG findings on Haven and Lotus as measured. Commit.

Out of scope, just note it in SELF_REVIEW.md as an open item: on Ascent the floor plan misses part of the
attacker spawn area that the minimap shows.

Finish with a short summary of the commits (hashes and one line each) and anything you could not verify. Do
not push.
```

## Place wording: the sixth prompt, sent 2026-12-12

The agent made commit `d7ac512` from it.

```
Your commits 0dab0e7 (issue 16) and e37acdf (issue 10) were reviewed outside the IDE: 162 tests, the build and
sightline check pass; callouts.json matches the fetched source entry for entry on all 13 maps; all 28 plant
clusters take the expected letter; counts are unchanged (NRG Haven Toxic Screen 30/41, Cloud9 Lotus Shear
48/79, which sits 12 m from the measured attacker spawn). In a browser Haven now reads as on the minimap.

One thing from your own report is worth fixing before the demo is recorded. NRG's top Haven finding reads
"Toxic Screen lineup at A Sewer", but on the map the spot sits right beside the SITE B label: the A Sewer
callout point is 7.5 m away and B site's is 13 m. A coach reading the text and looking at the map sees two
different places. Callout points are region centres, so the nearest one can belong to the next region.

Read AGENTS.md again, then do this and commit. Same commit rules as before:
- Run python -m pytest, cd web && npm run build, and python -m sightline check first. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  *.sqlite, *.zst, *.jsonl, .claude/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py.

Make the place words say how the spot relates to the nearest site whenever the callout name alone could
mislead. Keep the callout in the title (it stays short), and in the statement add the distance to the nearest
plant cluster when the spot is named after a non-site callout and a site is close, for example
"from the same spot at A Sewer (14 m from B site)". Choose the "close" threshold, state it next to
CALLOUT_RADIUS_CM with one line on why, and keep the "on B site" and "N m from B site" cases as they are.
Do not change any count, rate or ranking; only the place words.

Then:
- Tests with synthetic inputs for the new wording (callout plus nearby site, callout with no site nearby,
  on a site, far from any callout).
- Update docs/submission/DEMO_SCRIPT.md and DEVPOST.md if the Haven example's wording changes; read the new
  text from the store. Keep KNOWN_LIMITATIONS.md's line on callout names accurate.
- Report, as measured, the new statement of the top NRG finding on Haven and on Lotus, and of the Cloud9 Lotus
  Shear finding, and how many setup findings gained a site distance across Cloud9 and the eight opponents that
  `sightline warm` covers, on every map they played.

Finish with the commit hash and one line, and anything you could not verify. Do not push.
```

## Issues 18, 19 and 20: the seventh prompt, sent 2026-12-12

The agent made commits `a728a81`, `0fcae89` and `ea9391b` from it.

```
Your commit d7ac512 (place wording) was reviewed outside the IDE: 167 tests, the build and sightline check pass.
A before/after dump of 548 findings (Cloud9, Cloud9 GC and the eight opponents warm covers, 95 team-maps) shows
identical order, scores, counts and titles; the 57 changed statements differ only by the added site distance.
In a browser the Haven finding reads "at A Sewer (14 m from B site)" and the Operator spot panel reads correctly.

A fresh reviewer then re-scored the project as a skeptical judge. Three of its findings are now open issues 18, 19
and 20 in docs/judging/SELF_REVIEW.md; read those rows first. The first one touches the demo's headline number,
so it matters most.

Read AGENTS.md again, then fix the three issues as three separate commits, in this order. Same commit rules:
- Before each commit run python -m pytest, cd web && npm run build, and python -m sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  *.sqlite, *.zst, *.jsonl, .claude/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py in each commit that changes analysis output.
- Mark the issue's row in SELF_REVIEW.md as fixed, with the commit's date and what changed.

Issue 18: the league baseline circle can be tighter than the clustering distance.
detect_setups gives a setup radius = max(1.5 m, 80th percentile of member distances), and both the team's rate
and the league baseline are counted inside that circle. The team's own cluster is found with DBSCAN eps 2.6 m
(3.2 m for placeables), so a tight cluster gets a 1.5 m circle, and other teams' casts 2 m away, which do the
same job, are not counted. Measured in the store for NRG's Haven Toxic Screen (defense, Viper, denominator
1,458 other-team rounds): 6 rounds at 1.5 m, 70 at 3 m, 120 at 5 m.
- Floor the comparison radius at the eps of the setup's class, so the circle is never tighter than the distance
  that formed the cluster. Keep counting the team and the league by the same circle, so the lift stays fair.
  If you think a different floor is more defensible, choose it and say why in a comment.
- This changes counts, lifts and rankings. That is expected. Report, as measured, before and after: the NRG
  Haven Toxic Screen finding (team k/n, league k/n, lift, rank), Cloud9's Lotus Shear finding, and how many
  top-3 findings changed across Cloud9, Cloud9 GC and the eight opponents warm covers, on every map they played.
- Update every number that changed in docs/submission/DEMO_SCRIPT.md, DEVPOST.md, README.md and docs/judging/
  (search for 6/1458, 6 of 1,458, 0.4%, 177, 48/79, 133/3601, 3.7%, 16.5). Read each new number from the store.
  If the Haven example is no longer the strongest team-specific finding, say so in your report; do not change
  which example the demo uses.

Issue 19: "confidence" names a frequency, not a certainty.
stats.confidence_label sets high/medium/low from the Wilson lower bound (at least 50% / at least 25%), so a
precise 24 of 76 reads "Low confidence". Keep the rule and the internal keys (they gate which findings appear,
so nothing should appear or disappear in this commit), but make every word a user reads say what it measures:
how often the habit happens, at worst, given the sample. For example "Most rounds", "Often", "Sometimes" and
"Too few rounds", or your own better words. Change the label text, the legend, the "Confidence" heading in the
evidence panel, the map legend's line about medium confidence, and the docs that describe the scale
(ANALYTICAL_METHODOLOGY.md, KNOWN_LIMITATIONS.md, README.md, DEMO_SCRIPT.md if it says "high confidence").
Report a before/after dump showing that no finding was added or removed.

Issue 20: three template sentences say more than the data does.
- "covers the flank": every placeable set on attack is called a flank watch. Use the neutral placeable wording
  unless you can define a measurable rule for a flank (for example, the device sits nearer the team's own
  spawn than the site it attacks). If you add a rule, state it in a comment and test it.
- Self-scout notes end "Consider varying the setup" without saying how. Replace that with something counted.
  One option: where other teams on the same map and side most often use the same ability, with its count, as
  the alternative. If no alternative clears the evidence bar, say so plainly instead of naming one.
- Each setup already carries "outcome", the win rate with and without it (two_proportion_diff). Show it in the
  finding's context when it is reportable, worded as correlation ("rounds with this setup were won X% of the
  time (k/n), against Y% without (k/n); difference D points, 95% CI lo to hi"), never as cause. When it is not
  reportable, leave it out.
- Tests with synthetic inputs for each change. Do not touch the counters' advice beyond these three points.

Finish with the three commit hashes, one line each, the measured numbers asked for above, and anything you could
not verify. Do not push.
```

## Issues 23, 24 and 25: the eighth prompt, sent 2026-12-12

The agent made commits `cf8f85a`, `0624603`, `8514845` and `1db09b2` from it.

```
Your commits a728a81, 0fcae89 and ea9391b (issues 18, 19, 20) were reviewed outside the IDE: 177 tests, the build
and sightline check pass; a dump of 608 findings matches your figures (548 -> 608, top 3 changed on 55 of 95
team-maps, 71 flank statements); NRG Haven 30/41 against 66/1458 and Cloud9 Shear 50/79 against 148/3601 read
from the store; the new labels, the correlation sentence and the self-scout alternative render in a browser.

A second fresh reviewer then re-scored the project. Its findings are open issues 23, 24 and 25 in
docs/judging/SELF_REVIEW.md; read those rows first. Claude Code confirmed each in the store.

Read AGENTS.md again, then fix the three issues as three separate commits, in the order 24, 25, 23. Same rules:
- Before each commit run python -m pytest, cd web && npm run build, and python -m sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  *.sqlite, *.zst, *.jsonl, .claude/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py in each commit that changes analysis output.
- Mark the issue's row in SELF_REVIEW.md as fixed, with the date and what changed.
- Tests use synthetic inputs only (tests/feedkit.py, tests/synthstore.py).

Issue 24: say how many games a habit was seen in.
Rounds of one game share a line-up and a plan, so 30 rounds from 3 games are fewer independent samples than the
interval suggests. NRG's top Haven finding takes its 30 rounds from 3 games (9, 10 and 11).
- Count the distinct games behind every rate a finding states (the k rounds, and the n rounds), and show it:
  in the statement ("in 30/41 defense rounds across 3 games"), and in the evidence panel.
- A habit seen in fewer than 3 distinct games is shown but never ranked as a tendency, the same way patterns
  under 6 rounds are treated now. State the rule next to the existing evidence bar and in
  ANALYTICAL_METHODOLOGY.md, and keep KNOWN_LIMITATIONS.md's line on independent rounds accurate.
- Report how many findings this removes from the ranking across Cloud9, Cloud9 GC and the eight opponents warm
  covers, on every map they played, and whether NRG's Haven and Cloud9's Lotus Shear findings keep their rank.

Issue 25: a self-scout alternative must do the same job.
alternative_spot takes other teams' most-used spot for the ability whatever it is for: Cloud9's flank-watch
Shear by the attacker spawn is offered B Pillars, a site spot, used in 3% of comparable rounds.
- Only name an alternative that has the same role as the team's spot: for a placeable, the same flank-watch
  status (is_flank_watch); for every other class, the same nearest plant site. Define the rule in a comment.
- Require a minimum league share as well as the 20 rounds by 3 teams, so a 3% spot is not offered as "what
  other teams do"; choose the share, state it next to ALT_MIN_ROUNDS with one line on why.
- When nothing qualifies, keep the existing plain "no counted alternative" sentence.
- Report how many self-scout notes still name an alternative, and Cloud9's Lotus Shear note as it now reads.

Issue 23: the Operator half of the category produces almost no findings.
Of 608 findings for the ten warmed teams, 92 are one-line Operator-usage summaries and none is an early-Operator
finding: early_operator_finding needs the spot in at least 25% of Operator rounds at the interval's low end, which
almost never happens. The Operator view already ranks a team's median Operator position against other teams'
medians (aggression: percentile, league_teams, samples).
- Add an Operator-style finding from that ranking when the team plays the Operator clearly further forward or
  further back than the league. Do not use the percentile alone: require that a distribution-free 95% interval
  for the team's median forwardness (for example from order statistics, over one value per Operator round so
  rounds are not double-counted) lies entirely on one side of the league median, and that the Operator rounds
  come from at least 3 games. State the sample (rounds, games, teams compared) in the statement, and keep the
  wording descriptive ("their Operator usually plays further forward than N% of teams"), never causal.
- Give it a counter that follows from the position (an aggressive Operator can be baited or flashed early; a
  passive one concedes space), labelled like the other rule-based counters, and a self-scout note.
- Rank it with the others by the same kind of score; it must not jump above a strong setup finding by default.
  Do not loosen the early-Operator rule to make findings appear.
- Report how many teams and maps get the new finding across the ten warmed teams, and the NRG Haven defense
  statement as it reads (Claude Code measured 24 of 76 rounds with an Operator, mada 92%, median further forward
  than 65% of 106 teams, so it may well not qualify; say so if it does not).

Then update docs/submission/DEMO_SCRIPT.md and DEVPOST.md where a shown number or note changes; read every number
from the store. Keep the demo's timing: no shot above about 150 words a minute, ending at 2:55. Do not change
which examples the demo uses.

Finish with the three commit hashes, one line each, the measured numbers asked for above, and anything you could
not verify. Do not push.
```

## Issues 27 and 17, HTTP Client and inspections: the ninth prompt, sent 2026-12-12

```
Your commits cf8f85a, 0624603, 8514845 and 1db09b2 (issues 24, 25, 23) were reviewed outside the IDE: 195 tests,
the build and sightline check pass; NRG Haven 30/41 across 3 of 4 games and Cloud9's Lotus Shear across 7 of 7
read from the store; the Operator position finding renders on NRG Ascent defense. The project has since been
submitted on Devpost; it can still be edited until the deadline, so this work still counts.

Two open issues remain in docs/judging/SELF_REVIEW.md: 27 (new) and 17. Read those rows first. Claude Code
confirmed both in the store. Then this session also uses two PyCharm features the project has not used yet.

Read AGENTS.md again, then make four separate commits, in the order 27, 17, HTTP client, inspections. Same rules:
- Before each commit run python -m pytest, cd web && npm run build, and python -m sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py in each commit that changes analysis output.
- Mark the issue's row in SELF_REVIEW.md as fixed, with the date and what changed.
- Tests use synthetic inputs only (tests/feedkit.py, tests/synthstore.py).
- Never claim a tool ran when it did not. If something below needs the IDE window and you cannot drive it, say so.

Issue 27: the Operator map's spot percentages use a different denominator from the card above them.
NRG Haven defense has 24 Operator rounds (the "Rounds with an Operator" card). In the 0-20 s tab only 7 of them
have a recorded Operator position, and each spot's rate is counted over those 7 (operator.py, the time-bucket
clusters: stats.rate(len(mr), len(b_rounds))). The map prints "29%" for 2 of 7, the legend says
"Repeated spot (% of OP rounds)", and the spot panel says "held the Operator here in 2 of 7 Operator rounds",
next to a card that says 24. The early-Operator finding counts the same kind of spot over all Operator rounds
(spot_presence over op_keys), so the view and the finding disagree.
- Count each spot's rate over the side's Operator rounds (24 here), the question a coach asks, and show the time
  tab's coverage separately ("7 of 24 Operator rounds have a recorded position in 0-20 s").
- Make the legend, the aria-labels, the map label and the spot panel sentence state the denominator, and make
  them agree with the early-Operator finding's wording.
- If you decide the per-window denominator is the right one instead, keep it but say so in every label and in
  ANALYTICAL_METHODOLOGY.md, with one line on why. Either way no label may read "% of OP rounds" for a rate whose
  denominator is not all Operator rounds.
- Report NRG Haven defense's 0-20 s top spot before and after, and whether any finding's text or rank changed
  across Cloud9, Cloud9 GC and the eight opponents warm covers.

Issue 17: the Ascent floor plan cuts off both spawns.
maps.raster trims the position cloud by percentile (_main_area), so on Ascent the median attacker spawn projects
to 1.17 of the frame width and the defender spawn to -0.05 (frame 233 x 320 cells); their markers are clipped.
- Make the frame always contain both median spawns and every plant site, with a margin, on every map, while
  keeping the percentile trim for stray points elsewhere. Keep the minimap orientation (test_map_orientation.py)
  unchanged.
- Add a test with a synthetic store whose spawn sits outside the trimmed cloud.
- Report, for all 13 maps, the frame size before and after and the position of both spawns and every site in
  frame units, and confirm none falls outside [0, 1].

PyCharm HTTP Client: a checked request file for the API.
- Add api.http (with http-client.env.json, environment "local", host http://127.0.0.1:8765) covering every
  /api route in sightline/api/app.py, with NRG (97) on Haven defense as the example scope, and a response
  handler on each request (client.test) that checks the status and the fields the web app relies on. The
  handlers must check shape and invariants (for example k <= n, lo <= p <= hi, evidence_total >= len(evidence)),
  never a GRID-derived number, so the file contains no licensed data.
- Mention the file in README.md's "Run it locally" section and in docs/JETBRAINS.md, one line each.
- You cannot run these from the agent unless you can drive the IDE's HTTP Client; say whether you ran them. The
  owner will run them in PyCharm and record the result.

PyCharm inspections.
- If your tools include the IDE's own inspections (for example a get_file_problems or inspect-code tool from
  the JetBrains integration), run them on sightline/ and web/src/, fix the real problems in one commit, and list
  what you fixed and what you left with one line of why. Analysis output must not change: dump the findings for
  Cloud9 and NRG on every map before and after and confirm they are identical.
- If you do not have the IDE's inspections, say so and skip this commit. Do not substitute another linter and
  call it a PyCharm inspection.

Then update docs/submission/DEVPOST.md, docs/submission/DEMO_SCRIPT.md and AI_SHOWCASE.md only where a shown
number or claim changes; read every number from the store.

Finish with the commit hashes, one line each, the measured numbers asked for above, and anything you could not
verify. Do not push.
```

## Issues 29 and 28: the tenth prompt, sent 2026-12-12

```
Your commits 3be4aac, 1f686e6, 2d422da and bf727a8 (issue 27, issue 17, api.http) were reviewed outside the IDE:
198 tests, the build and sightline check pass; NRG Haven defense spots read 2/24 and 1/24 on the store and in a
browser; every spawn and site centre on all 13 maps lies within 0.08-0.92 of the frame (Bind is 0.085, so the
"0.09" in your row was corrected to 0.08). The fields api.http asserts exist in the live API. That review opened
issue 28, and an earlier review noted a card label that is now issue 29. Read both rows in
docs/judging/SELF_REVIEW.md first; Claude Code confirmed each in the store.

Read AGENTS.md again, then fix them as two separate commits, in the order 29, 28. Same rules:
- Before each commit run python -m pytest, cd web && npm run build, and python -m sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py in each commit that changes analysis output.
- Mark the issue's row in SELF_REVIEW.md as fixed, with the date and what changed.
- Tests use synthetic inputs only (tests/feedkit.py, tests/synthstore.py).
- Never claim a tool ran when it did not.

Issue 29: a finding card's rate bar does not say what it counts.
The card (web/src/components/FindingViews.tsx, FindingCard) shows every finding's rate as "88% · 14/16" with
no label, and the evidence panel says "Observed 14 of 16 rounds". For a utility setup the title makes that
clear, but for the Operator position finding the 88% is the share of Operator rounds whose position was on the
far side of the league median: NRG Ascent defense reads "Operator plays further forward on defense" with
"88% · 14/16" under a statement that opens "further forward than 97% of 67 other teams". A reader sees two
unrelated percentages and has to reach the statement's last clause to learn what 88% is.
- Give the rate bar and the evidence panel's "Observed" row a short label that says what k and n count, per
  finding kind: for example "Operator rounds further forward than the league median" for the position finding,
  "defense rounds with the setup" for a utility setup, "plants on this site" for a site lean. Derive it from
  data the API already returns, or add one field to the finding; do not change any number or the ranking.
- Apply the same label on the match sheet (web/src/views/MatchSheet.tsx), which prints "14/16 rounds".
- Report the label each finding kind now shows, and confirm a dump of findings for Cloud9 and NRG on every map
  has the same ids, numbers and order before and after.

Issue 28: on Ascent both spawn markers sit on blank space.
Since issue 17 the frame contains both median spawns, but the floor plan is drawn only from event positions and
casts (maps._points), and almost none are recorded in spawn rooms, so the spawn markers float outside the drawn
floor. Every player's round-start position is already in the store (round_players.spawn_x, spawn_y), the same
source as maps.spawns.
- Add the round-start positions to the points the floor plan is drawn from, so spawn rooms appear as floor.
  Keep the percentile trim and the anchors from issue 17. The floor plan carries no game artwork; this stays
  true.
- Check that the frame size and orientation change only where the new points make them, and report for all 13
  maps the frame size before and after and whether each spawn marker now sits on drawn floor (an occupied cell
  within 2 m of it).
- Add a test with a synthetic store where spawn positions are the only points in a region.

Then update DATA_METHODOLOGY.md (floor plan row) and DEVPOST.md only where a stated fact changes.

Finish with the two commit hashes, one line each, the measured numbers asked for above, and anything you could
not verify. Do not push.
```

## Issues 30 and 31: the eleventh prompt, sent 2026-12-12

```
Your commits 612f6d4 and 0a4a85a (issues 29 and 28) were reviewed outside the IDE: 201 tests, the build and
sightline check pass, coverage 88%. A findings dump on the store with the code before and after (83 team-maps,
464 findings) is identical apart from the new rate_label, and every finding has one; 26 of 26 spawn markers sit
on drawn floor (15 of 26 before). In a browser, NRG Ascent's card, Observed row and match sheet all read
"14/16 defense Operator rounds further forward than the league median". Note: sightline check now also refuses
tracked files under .cache/, .idea/httpRequests/ and video output (commit 8a10990, tests/test_check.py).

The self-review's remaining technical weak point is testing outside the analysis: the API module is 46% covered
and the frontend has no tests at all. That is now issues 30 and 31. Read both rows in
docs/judging/SELF_REVIEW.md first; Claude Code confirmed each against the code and the running server.

Read AGENTS.md again, then fix them as two separate commits, in the order 30, 31. Same rules:
- Before each commit run python -m pytest, cd web && npm run build, and python -m sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py only if a cached response changes.
- Mark the issue's row in SELF_REVIEW.md as fixed, with the date and what changed.
- Tests use synthetic inputs only (tests/feedkit.py, tests/synthstore.py). No GRID data in any test or fixture.
- Never claim a tool ran when it did not.

Issue 30: half of sightline/api/app.py is never run by a test, and two of its routes are wrong.
Only /api/scope and the analysis routes are exercised (tests/test_api_scope.py, tests/test_api_defaults.py).
/api/meta, /api/teams/{team_id}, /api/map/{map_name}, /api/round/{game_id}/{round_no} and
/api/catalog/abilities have no test. Found while checking them:
- /api/teams/{team_id}: each "recent" game carries "score", built from g['team1_score'], but the games table
  has no score column, so the field is always the empty string. The web app never reads it (web/src/api.ts
  has no score in TeamOverview.recent). Remove the field; do not invent a score.
- /api/catalog/abilities does not call _need_store(), so without a built store it fails with a 500 instead of
  the 503 "Analysis store not built yet" every other data route returns.
Do this:
- Fix both.
- Add API tests with FastAPI's TestClient against a synthetic store (the client fixture in test_api_scope.py
  shows the pattern, with the result cache redirected to tmp_path), covering for each untested route: the
  shape of a normal response with values computed from the synthetic rows (team overview's per-map games and
  wins, the round replay's players, casts and kills, the catalog's class for a known ability), the 404 for an
  unknown team, map and round, and the 503 for every data route when the store is missing.
- Report the coverage of sightline/api/app.py before and after, measured with coverage run --source=sightline
  -m pytest (or PyCharm's coverage runner; say which).

Issue 31: the frontend has no tests.
web/ has a type-check (npm run build) and oxlint, but nothing checks what is printed. The formatting helpers in
web/src/format.ts (pct, ci, frac, clock, clockRange, roundsShown, spawnAxis, metres) decide every number a
reader sees, and RateBar in web/src/components/bits.tsx is where issue 29's label is printed.
- Add Vitest as a dev dependency and an npm "test" script. Use a version that supports the installed Vite;
  report the version.
- Test the helpers in format.ts, including null and undefined inputs, rounding at the edges (0, 1, 0.005,
  0.995) and an en dash in ranges.
- Test that RateBar prints the fraction followed by its counts label, the 95% CI and the league baseline only
  when there is one, using react-dom/server's renderToStaticMarkup (no browser environment needed); and that
  FindingCard passes the finding's rate_label to it. Build the props by hand; no API call.
- Add "cd web && npm test" to the checks in AGENTS.md and README.md next to npm run build.

Then update DEVPOST.md, HANDOFF.md and docs/judging/TECHNICAL_ARCHITECTURE.md only where a stated fact changes
(test counts, coverage, "no frontend tests").

Finish with the two commit hashes, one line each, the measured numbers asked for above (pytest count, frontend
test count, app.py coverage before and after, total coverage), and anything you could not verify. Do not push.
```

## Issue 32: the twelfth prompt, sent 2026-12-13

```
Your commits 36862da and 7dc18b8 (issues 30 and 31) were reviewed outside the IDE: 223 pytest tests and 24
Vitest tests pass, the build and sightline check pass, and coverage reads as you reported (93% of sightline/,
97% of sightline/api/app.py, 87-100% per analysis module). The review found one fault introduced by the new
pct rule, now issue 32. Read its row in docs/judging/SELF_REVIEW.md first; Claude Code confirmed it on the live
API and in the store.

Read AGENTS.md again, then fix it in one commit. Same rules:
- Before committing run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py (the cached intervals change).
- Mark the issue's row in SELF_REVIEW.md as fixed, with the date and what changed.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.

Issue 32: a perfect rate's interval prints its upper bound as ">99.9%", below the rate itself.
stats.wilson computes the bounds in floating point, so the upper bound for k = n is often 0.9999999999999999
(for n from 1 to 2,999 it misses 1 for 943 values of n) and the lower bound for k = 0 is often about 5.6e-17
(544 values of n). Your new pct in web/src/format.ts prints those as ">99.9%" and "<0.1%", so a 66/66 setup's
card reads "100%" over "95% CI 94%->99.9%", an upper bound below the rate (GET
/api/findings?team=53550&map=lotus shows hi = 0.9999999999999999). Before issue 31 it read "100%". Statement
text is printed by findings._pct in Python, which still follows the old rule, so the two printers no longer
agree on values such as 199/200. Your Vitest cases pass exactly 1 and 0, so they never met the floating-point
values.
- Make the Wilson bounds exact at the ends: the lower bound is exactly 0.0 when k = 0 and the upper bound is
  exactly 1.0 when k = n (true of the formula, lost only to rounding). Check stats.py for any other interval
  with the same problem (the Newcombe difference interval, median_ci) and say what you found.
- Print percentages by one rule in both places: make findings._pct in Python follow the same rule as pct in
  format.ts (dash for None, "<0.1%", one decimal below 1%, "99.5%" for 199/200, ">99.9%", whole percent
  otherwise), so no statement and card can print the same value differently.
- Tests: in pytest, wilson(0, n)[0] == 0.0 and wilson(n, n)[1] == 1.0 for every n from 1 to 3,000, and the
  Python _pct on the same case table as format.test.ts. In Vitest, a RateBar for a 6/6 rate whose interval
  comes from the fixed formula prints "100%". Keep the existing cases.
- Report how many findings in a dump for Cloud9 (79, 3429) and NRG (97) on every map change their printed
  text, and confirm their ids, k, n, p and order are unchanged.

Then update DEVPOST.md, HANDOFF.md and docs/judging/TECHNICAL_ARCHITECTURE.md only where a stated fact changes
(test counts).

Finish with the commit hash, the measured numbers asked for above (pytest count, Vitest count, findings whose
text changed), what you found in the other intervals, and anything you could not verify. Do not push.
```

## Issues 33, 34 and 35: the thirteenth prompt, sent 2026-12-13

```
Your commit 4c0d1cd (issue 32) was reviewed outside the IDE: 247 pytest tests and 47 Vitest tests pass, the
build and sightline check pass. In a dump of 464 findings on 83 team-maps, ids, k, n, p, labels and order are
unchanged, the 7 upper bounds of 0.9999999999999999 are now 1.0, and 22 findings change text, each an exact
half now rounded up as the card prints it. The 66/66 card reads "95% CI 94%-100%". One note: your commit
message calls the 2 Cloud9 Lotus changes statements; they are context lines.

A fresh skeptical reviewer then re-scored the project. Claude Code checked its claims on the store and the
code and recorded three as issues 33, 34 and 35. Read their rows in docs/judging/SELF_REVIEW.md first.

Read AGENTS.md again, then fix each issue in its own commit, in this order. Same rules:
- Before each commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m
  sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py in each commit that changes analysis output.
- Mark each issue's row in SELF_REVIEW.md as fixed, with the date and what changed.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.

Issue 33: the attack-lean and Operator-forwardness league baselines leave out all 265 low-rate games
(VCT Americas 2025, every Cloud9 and NRG game). attack._league_rounds and operator.league_team_medians filter
g.low_rate = 0; the scouted team's rounds and the setup baselines do not. The docs say every valid game.
- First check the reason. low_rate describes the 1 Hz position supplement. Confirm from the parser
  (sightline/ingest/feed.py) where plant positions and the Operator sample positions (SAMPLE_SOURCES) come
  from in a low-rate game. If they come from the event's own player state, drop both filters, so all three
  baselines use the same games. If you find a real reason a low-rate position is less exact, keep the filter
  and instead make the docs, the docstrings and the finding text say which games the league is.
- Fix _league_rounds' docstring, which calls full-rate games "the default scope".
- When a lean's printed lower bound and the printed league share are equal at whole percent (NRG Lotus:
  "the 95% lower bound (35%) is above ... the league share" with the league printed as 35%), print both with
  one decimal, so the sentence never contradicts itself.
- Test with a synthetic store that has a low-rate game: the league counts its plants and Operator positions.
- Report, for the 83 team-maps (the six teams with most rounds plus Cloud9 79 and NRG 97, each map with at
  least 40 of their rounds), how many attack-lean and Operator-forwardness findings appear, disappear or
  change k, n or baseline. NRG's Lotus pistol C lean should disappear (173/488 = 35.45% against a lower bound
  of 35.42%); say if it does not.

Issue 34: counters and self-scout notes say more than the data shows.
- For setups whose position is the caster (position_is_device false), {where} is where the caster stood,
  not where the smoke, slow or damage lands. Rewrite the smoke, stall and damage counters so they say the
  ability is cast from that spot, at that time, with that aim, and suggest only what that supports: expect
  that sightline cut on that line, contest or punish the caster at that spot, or time the push around it.
  Keep "placeable" (device positions) as it is. Keep the counters short, and side-aware where the advice
  differs for attack and defense.
- In self-scout, open the note with "This is a tell" only when the habit is not map-standard (lift 1.25 or
  more, or no baseline). For a map-standard habit say plainly that most teams do it, so it tells an opponent
  little, and keep the counted alternative part as it is.
- Tests: one per rewritten counter template, a caster-position smoke setup whose counter never says vision
  is denied at the caster's spot, and a self-scout note with lift 1.03 that does not say "tell".
- Report how many counters and self-scout notes change in the 83-team-map dump, and quote the new NRG Haven
  Toxic Screen counter and the new Cloud9 Lotus Toxic Screen self-scout note.

Issue 35: the team overview's player game counts are per-agent maxima. app.py sets each player's games to
the largest per-agent count (NRG's s0m reads 22, but played 49 games for NRG on eight agents). Count each
player's distinct games for the team. Extend tests/test_api_routes.py with a player on two agents in
different games. No ANALYSIS_VERSION bump is needed if no analysis output changes; say what you did.

Then update DEVPOST.md, HANDOFF.md, KNOWN_LIMITATIONS.md, ANALYTICAL_METHODOLOGY.md and
TECHNICAL_ARCHITECTURE.md only where a stated fact changes (test counts, which games the league uses, the
demo counter if quoted). Re-read any number you change from the store.

Finish with the three commit hashes, the measured numbers asked for above (pytest and Vitest counts, the
finding changes per issue), what you found about low-rate positions and how, the quoted new texts, and
anything you could not verify. Do not push.
```

## Issues 36, 37 and 38: the fourteenth prompt, sent 2026-12-13

```
Your commits 3701fa1, 88cca12 and 061693e (issues 33, 34 and 35) were reviewed outside the IDE: 264 pytest
tests and 47 Vitest tests pass, the build and sightline check pass, coverage is still 93%. Low-rate event
positions were re-measured another way (damage, kill and death positions only: 24.0% unchanged 0.6-1 s apart
in full-rate games, 24.4% in low-rate games), so your conclusion holds. In the 83-team-map dump, 464 findings
became 462 (NRG's Lotus pistol lean and Team Liquid Visa's Sunset Operator finding gone), 151 counters and 7
self-scout notes changed text, and nothing else changed. NRG's players now read 49 games.

The re-score left three more points, now issues 36, 37 and 38. Read their rows in
docs/judging/SELF_REVIEW.md first; Claude Code confirmed each on the store.

Read AGENTS.md again, then fix each issue in its own commit, in this order. Same rules:
- Before each commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m
  sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py in each commit that changes analysis output.
- Mark each issue's row in SELF_REVIEW.md as fixed, with the date and what changed.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.

Issue 36: a setup rate hides how often the agent is played and how its rounds spread over games.
- Setup statements whose denominator is rounds on one agent should also say how often the team played that
  agent on this map and side's games, for example "Viper was in 4 of their 7 games here", and "across 3
  games" should say "across 3 of those 4 games".
- Give each setup finding its per-game counts (k and n for every game behind n, newest first) in the API, and
  show them in the evidence panel as a compact row of per-game fractions, so a reader sees each game's
  rounds rather than one pooled rate (for NRG's Haven wall the 30 rounds are 11, 10 and 9 from three games
  and none from the fourth Viper game). Keep it readable at 1024 px and 375 px.
- Do not change k, n, p, ranking or the interval. Tests: synthetic setup with one agent played in only some
  games; a Vitest test for the per-game row.
- Report the new NRG Haven Toxic Screen statement and per-game counts, verbatim.

Issue 37: the top line counts rolled-back games. Make it state what is analysed: valid series, valid games
and their rounds (817, 1,983 and 40,595 on the current store), from /api/meta, not hard-coded. If you keep
the built totals anywhere, label them as built, not analysed. Test the meta counts on a synthetic store with
a rolled-back game.

Issue 38: no finding is about how a team takes fights. Add an opening-duel finding per map and side:
- For each of the team's rounds on that side, take the position of the team's player in the round's opening
  duel (the killer if the team got the opening kill, the victim if it lost it; kills.opening). Cluster those
  positions with the same DBSCAN settings and minimums the setups use (at least 3 games, the same minimum
  rounds), and for a cluster state: in k of n side rounds their opening duel was there (Wilson interval and
  games), the median time, which players took it most, and the share of those duels they won (with its
  interval and counts). Compare with the league by the same circle rule as setup baselines (other teams'
  opening duels on that map and side in every valid game), with lift and the map-standard label.
- Template wording only, correlation not cause. A counter that claims only what is counted (expect first
  contact there around that time; it is won X of Y times). A self-scout note in the same style as issue 34.
- Rank it with the other findings by the same score rule. Draw it on the floor plan like other clusters, with
  its rounds in the evidence list.
- Tests on synthetic feeds: a cluster that fires, one below the game minimum that does not, a won-share with
  its counts, the league comparison.
- Report, for the 83 team-maps (the six teams with most rounds plus Cloud9 79 and NRG 97, each map with at
  least 40 of their rounds), how many opening-duel findings appear, how many rank in a team-map's top 3,
  and quote the highest-ranked one for Cloud9 and for NRG verbatim, or say plainly if none appears.

Then update README.md, DEVPOST.md, HANDOFF.md, ANALYTICAL_METHODOLOGY.md, KNOWN_LIMITATIONS.md and
TECHNICAL_ARCHITECTURE.md only where a stated fact changes (test counts, finding types, the top line).
Re-read any number you change from the store.

Finish with the three commit hashes, the measured numbers asked for above, the quoted texts, a screenshot
check of the new evidence row and the new finding at 1440 px and 375 px if you can take one, and anything you
could not verify. Do not push.
```

## Issue 39: the fifteenth prompt, sent 2026-12-13

```
Your commits ff5d251, b99378b and fbd6648 (issues 36, 37 and 38) were reviewed outside the IDE: 269 pytest
tests and 49 Vitest tests pass, the build and sightline check pass. In the 83-team-map dump only the 381 setup
statements and the new per_game field changed; for every setup the per-game counts add up to k, n and the game
counts, newest first, and NRG Haven's 10/11, 11/12, 9/13, 0/5 match its evidence list. The top line and the
per-game row look right at 1440 px and fit at 375 px. Thank you for reporting plainly that no opening-duel
cluster clears the bar.

That result is issue 39: read its row in docs/judging/SELF_REVIEW.md first. The fault was in the last prompt,
which told you to reuse the setups' clustering and their 25% lower-bound bar; opening duels are spread out
(the busiest 2.6 m cluster holds at most 14% of a side's rounds). The owner chose this fix: judge a duel spot
by how far it is above the league, by callout area, and label it a rare spot, not a habit.

Claude Code measured this rule on the store before writing this prompt (a sketch, not production code):
- Group the team's opening-duel positions on a side by callout area (maps.place; skip positions that get the
  "N m from site" fallback). For each area: k = side rounds with the team's opening duel there, n = side
  rounds; league k and n = other teams' opening duels in that area over their side rounds, every valid game.
- On the 83 team-maps (166 team-map-sides), 545 areas have k >= 6 in at least 3 games. Without a correction,
  88 of them have a Newcombe 95% difference lower bound above 0, where about 14 would by chance alone.
- With a Bonferroni correction over the areas tested in each team-map and side (z for 0.05 / (2 x areas)),
  28 spots on 24 team-maps pass, at lifts of 1.9 to 5.0. The correction keeps the chance of any false spot
  per team-map-side at 5% or less, which matters because a coach reads one team-map at a time. Cloud9 has 5 (for example Lotus defense at A Top:
  11 of 134 rounds, 9 games, against 2.4% of other teams' rounds, won 6 of 11); NRG has none.

Read AGENTS.md again, then fix issue 39 in one commit. Same rules:
- Before committing run python -m pytest, cd web && npm test, cd web && npm run build, and python -m
  sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py.
- Mark issues 38 and 39 in SELF_REVIEW.md as fixed, with the date and what changed.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.

What to build:
- Replace the DBSCAN clusters in duels.py with the per-area counts above, and the setups' bar with: at least
  6 rounds, at least 3 games, and a Newcombe 95% difference interval against the league whose lower bound is
  above 0 after a Bonferroni correction over the areas tested for that team, map and side. Put the corrected
  interval in stats.py as a reusable function with its own tests (z from the corrected level; the uncorrected
  case must equal two_proportion_diff).
- Before relying on it, run a null check and report it: replace one team's duels with an equal-sized random
  sample of other teams' duels on the same map and side, many times, and count how often the rule fires. It
  should fire in about 5% of team-map-sides or fewer.
- Finding wording, template only: title "Opening duels at {area}"; statement "Their opening duel is {area} in
  k/n {side} rounds across g games (p), against {league p} of other teams' {side} rounds (lift x). They won
  w of those k (interval)." Context: "A rare spot, not a habit: it is in a minority of their rounds, but well
  above the league, after allowing for the {m} areas tested." plus the median time and players. Counter and
  self-scout note in the style of issue 34, claiming only what is counted. Correlation, not cause.
- Rank with the same score rule as other findings; they will rank low, which is right. Add a "Duels" kind
  filter on the board next to Utility, Operator and Attack. Draw the area's duel points on the floor plan,
  filled for won and hollow for lost, with its rounds as evidence.
- Remove the KNOWN_LIMITATIONS line that says the finding never fires, and say instead what the correction
  is and that a rare spot is a minority of rounds.
- Tests on synthetic feeds: a spot that fires, one that fails only because of the correction, one below the
  game minimum, a won share with its counts.

Report: for the 83 team-maps (the six teams with most rounds plus Cloud9 79 and NRG 97, each map with at
least 40 of their rounds) how many duel findings appear and on how many team-maps, the null-check rate, and
the Cloud9 Lotus A Top finding verbatim (or why it differs from the numbers above). Update DEVPOST.md,
HANDOFF.md, ANALYTICAL_METHODOLOGY.md and TECHNICAL_ARCHITECTURE.md only where a stated fact changes.

Finish with the commit hash, the measured numbers, the quoted text, a screenshot check of the finding and the
Duels filter at 1440 px and 375 px if you can take one, and anything you could not verify. Do not push.
```

## Issue 40: the sixteenth prompt, sent 2026-12-13

```
Your commit 3a04959 (issues 38 and 39) was reviewed outside the IDE: 276 pytest tests and 49 Vitest tests pass,
the build and sightline check pass. In the 83-team-map dump every existing finding is unchanged and 28
opening-duel findings were added on 24 team-maps, the same 28 spots measured before the prompt (your 24 on 21
counts a different set of team-maps). An independent null check through duels.rare_spots fired in 333 of 6,640
random draws (5.0%), matching your 4.9%. Thank you for finding that correcting only over the areas that already
meet the minimums lets 13% through.

The review found issue 40: read its row in docs/judging/SELF_REVIEW.md first. Claude Code then read the code
and the fault is wider than the duel layer. The legend under the floor plan (web/src/views/Tendencies.tsx, the
div with class map-legend) is fixed text: "Attack casts · Defense casts · Mean aim (sightline) · Dashed ring:
not in most rounds". It is right only for a utility setup. FindingLayer in web/src/components/FindingViews.tsx
draws five different things by f.layer.type:
- setup: cast dots in the side's colour, a ring (dashed unless the rate's confidence is high), a mean-aim line,
  a centre dot. The current legend fits this one.
- duel: the team's opening duels in the area, filled when won and hollow when lost, a ring (dashed unless
  high) and a centre dot. There are no casts and no aim line.
- operator_cluster: a soft accent disc with an accent outline where the Operator was held, and a centre dot.
- plants: a ring around the plant site in the attack colour.
- operator (operator_usage and operator_forwardness findings): nothing is drawn.
With no finding selected nothing is drawn either, yet the legend still lists casts and an aim line.

Read AGENTS.md again, then fix issue 40 in one commit. Same rules:
- Before committing run python -m pytest, cd web && npm test, cd web && npm run build, and python -m
  sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- This is a frontend change: no analysis code changes, so ANALYSIS_VERSION stays at 34.
- Mark issue 40 in SELF_REVIEW.md as fixed, with the date and what changed.
- Never claim a tool ran when it did not.

What to build:
- A pure function, for example legendItems(layer | null), that returns the legend entries for what is drawn,
  and render the legend from it. Each entry's swatch must look like the mark it explains (same colour, fill or
  outline, dash), built from the same CSS variables FindingLayer uses, so the two cannot drift apart.
- Entries, in words a coach reads:
  - setup: "Attack casts" or "Defense casts" (only the side the finding is about), "Mean aim (sightline)" only
    when the aim line is drawn (same consistency test as FindingLayer), and the ring entry.
  - duel: "Opening duel won" (filled dot) and "Opening duel lost" (hollow dot) in the side's colour, and the
    ring entry.
  - operator_cluster: "Where the Operator was held" (the soft disc).
  - plants: "Plant site" (the ring).
  - operator, or no finding selected: no mark entries; one plain line instead, "No map layer for this
    finding" or "Pick a finding to draw it on the floor plan".
  - The ring is solid only when the rate's confidence is "high" (stats.confidence_label: the 95% lower bound
    is at least 50%). Its entry reads "Solid ring: in most rounds, even at the low end of the interval" when
    solid and "Dashed ring: not in most rounds" when dashed, matching what is drawn for that finding.
- Vitest tests for legendItems: one per layer type, the aim line present and absent, the solid and dashed
  ring, and null. Keep the existing tests passing.
- Check the legend wraps without sideways scroll at 375 px.

Report: the commit hash, the test counts, and the legend text you see for Cloud9 Lotus with (1) the "Opening
duels at A Top" finding, (2) a utility setup finding, (3) an Operator finding, and (4) nothing selected, with a
screenshot at 1440 px and 375 px if you can take one. Update HANDOFF.md only where a stated fact changes (test
counts). Say anything you could not verify. Do not push.
```

## Issue 41: the seventeenth prompt, sent 2026-12-13

```
Your commit e14144f (issue 40) was reviewed outside the IDE: 276 pytest tests and 57 Vitest tests pass, the build
and sightline check pass. The drawn marks are unchanged, and in a browser the legend reads right for a setup with
a solid and a dashed ring, an opening duel, the plant ring, the Operator disc and an Operator finding with no
layer; at 375 px it wraps with no sideways scroll.

This prompt is issue 41, from the last outside re-score (docs/judging/SELF_REVIEW.md, the 2026-12-13 column,
Technological implementation: "intervals over rounds clustered in a few games; a lean test with no
multiple-testing correction"). Read issue 41's row in SELF_REVIEW.md first. The owner chose to fix both parts.

Part 1, intervals that allow for games. Every rate's Wilson interval treats its rounds as independent, but
rounds of one game are alike: the same five players, the same plan, the same opponent. Claude Code measured this
on the 381 utility-setup findings of the 83 review team-maps (the six teams with most rounds plus Cloud9 79 and
NRG 97, each map with at least 40 of their rounds), using each finding's per_game counts:
- Design effect deff = (ratio-estimator variance over games, with the G/(G-1) small-sample factor) divided by
  the binomial variance p(1-p)/n, floored at 1. Effective size n_eff = n / deff; the interval is Wilson at
  p with n_eff (k_eff = p x n_eff).
- Median deff 1.6, maximum 16.0; 199 of 381 above 1.5.
- 64 of 381 setups fall below the finding bar (a lower bound of 25%), and 30 of 126 "high" ones drop below 50%.
- NRG Haven, s0m's Viper Toxic Screen at A Sewer, 30 of 41 rounds over 4 games (10/11, 11/12, 9/13, 0/5):
  deff 3.7, lower bound 58% -> 44%. Cloud9 Lotus, Shear at attacker spawn, 50 of 79 over 7 games: 52% -> 49%.
  Toxic Screen at A Garden for NRG, 39 of 43 with even games, keeps 78%: the method does not punish a habit
  that is steady across games.
That was a sketch over the dump, not production code. Build it properly:
- In stats.py, a function that takes per-game (k, n) pairs and returns the rate with the game-allowing Wilson
  interval and its deff, with tests: equal rates in every game give exactly the plain Wilson interval;
  all-or-nothing games give a much wider one; one game falls back to plain Wilson; k = 0 and k = n stay valid.
- Use it wherever a rate is built from round keys that carry their game (stats.with_games already receives
  the k keys and the n keys, so it can compute the per-game counts): setups, Operator rates, plant shares,
  opening-duel rates and won shares. Confidence labels, finding bars, ranking scores and every printed
  interval then follow the new interval. Keep k, n, p and the game counts as they are.
- League baselines pool many teams; say in your report whether you cluster them too (by game) and why.
- Where a Newcombe difference is built from two Wilson intervals (outcomes, duel spots), build it from the
  game-allowing intervals, so the difference allows for games as well.
- Keep "95% CI" in the text, and say once in the evidence panel's interval label or tooltip that it allows
  for rounds of the same game being alike. Python _pct and TS pct are unchanged.

Part 2, the site-lean test. attack.py calls a lean when the 95% lower bound beats both chance (1/3) and the
league share, for each economy and site, with no correction. Claude Code measured a Bonferroni correction over
12 tests (4 economies x 3 sites) on the 5 lean findings: 4 keep their lean, and the 53638 Split pistol lean
(10 of 12 plants, corrected lower bound 43% against a league share of 50%) is dropped. Build it with
stats.two_proportion_diff_corrected's z helper (stats.bonferroni_z), correcting over the economy-site cells
actually tested for that team, map and side, on top of the Part 1 interval. Report how many leans remain.

Read AGENTS.md again, then fix issue 41 in two commits (Part 1, then Part 2). Same rules:
- Before each commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m
  sightline check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Bump ANALYSIS_VERSION in sightline/api/cache.py in each commit.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark issue 41 in SELF_REVIEW.md as fixed, with the date and what changed.

Report, measured on the 83 team-maps before and after: findings by kind, how many setups drop and how many
change confidence, the leans that remain, the NRG Haven Viper statement and the Cloud9 Lotus Shear statement
verbatim. Update DEVPOST.md (insight 1 quotes the NRG Haven interval "95% CI 58–84%"), ANALYTICAL_METHODOLOGY.md,
KNOWN_LIMITATIONS.md (deff from 3 to 5 games is itself rough; the floor at 1 never narrows an interval), HANDOFF.md
and the README only where a stated fact changes, with the numbers you read from the store. Say anything you
could not verify. Do not push.
```

## Issue 42: the eighteenth prompt, sent 2026-12-13

```
Your commits 5151054 and 6f455db (issue 41) were reviewed outside the IDE: 293 pytest tests and 59 Vitest tests
pass, the build and sightline check pass, coverage is 93%. On the 83 review team-maps every setup the sketch
predicted to drop did drop (plus two at a lower bound of 0.2496 and 0.2495); NRG Haven's Viper wall reads deff 3.7,
95% CI 44-90%, and the browser shows it.

This prompt is issue 42, found by Claude Code while reading the views (the 2026-12-13 re-score also noted "no tests
of the views"). Read issue 42's row in docs/judging/SELF_REVIEW.md first. The match sheet, the page a coach prints
for the players, has three faults:

1. Pins are keyed by the finding id alone, and ids are not unique across teams and maps. In the current 417-finding
   dump of the 83 review team-maps, 16 ids appear on more than one team-map, carried by 107 findings on 62 of the
   73 team-maps with findings: op:defender:usage is on 58 of them (NRG on Ascent, Bind, Corrode, Haven, Icebox and
   Lotus), and setup:def-toxic-screen-10268--4042 is on Bind for five teams. App.tsx togglePin, Tendencies'
   `pinned` list and MatchSheet's unpin and React keys all use f.id. Checked in the browser: after pinning NRG
   Ascent's "Operator on defense: 44% of rounds", NRG Bind's "Operator on defense: 24% of rounds" shows as pinned
   (aria-pressed true, "Remove ... from the match sheet") though it never was, and clicking it removed the Ascent
   pin. A sheet for a best-of-three against NRG can hold only one of the three maps' Operator findings.
2. A pin is a frozen copy of the finding in localStorage (sl.pins). After an analysis change the sheet keeps
   printing the old numbers. Checked in the browser with the NRG Haven Viper finding as it was before issue 41
   (its rate taken from the pre-issue-41 dump): the sheet prints "Most rounds 30/41 ... 95% CI 58%-84%", while
   the board shows 44-90% at medium. A pinned finding that no longer exists (issue 41 removed 73, for example
   NRG Lotus "Arc Rose on C site", 39/117) stays on the sheet as if current. The footer says
   "analysis built 2026-12-12", but that date is the store's build_at, not the analysis that made the numbers.
   The pin also does not record the Games scope (All, Last 10, Last 20), so a finding pinned from the last 10
   games prints with nothing saying so.
3. A stored pin that no longer fits the Finding type blanks the whole app: there is no error boundary, and an
   old or damaged sl.pins entry throws inside MatchSheet's MiniMap (FindingLayer reads f.layer.type). Claude Code
   triggered this with a hand-made pin whose layer was null; real pins have a layer, but pins outlive app versions.

Fix it in one commit:
- Key every pin by team, map, self-scout and scope together with the finding id, in the board's pinned check, the
  toggle, the sheet's unpin and its React keys. Two team-maps with the same finding id must pin independently.
- Record with each pin its scope (lastN) and the analysis version. Add analysis_version to /api/meta (from
  ANALYSIS_VERSION in sightline/api/cache.py). When the sheet opens and a pin's version differs from the current
  one, re-fetch that team, map, self-scout and scope's findings and replace the pin's copy with the current
  finding of that id. A pin whose finding is no longer produced stays listed with its title and a plain note that
  it is no longer a finding in the current analysis (and the date it was pinned), with no numbers printed as if
  current, and it can be removed. Print the scope on each item when it is not All. Fix the footer so the date it
  prints is called what it is (the data build), and give the analysis version.
- Read stored pins defensively: one that fails a shape check is dropped (or shown as unreadable and removable),
  and a pin that fails to render cannot blank the app; put the boundary around the sheet item, not the whole app.
- Put the pin logic (key, toggle, refresh and merge, shape check) in a pure module, for example web/src/pins.ts,
  and test it with Vitest: two team-maps with the same id both pin and unpin independently; the same finding
  under two scopes pins separately; a refresh replaces a stale copy with the current finding and marks a missing
  one; a malformed stored pin is dropped. Add render tests for MatchSheet (renderToStaticMarkup, as in
  bits.test.tsx): it prints the current interval, the scope when not All, the no-longer-a-finding note without
  numbers, and the corrected footer. These are the first tests of a view. Synthetic findings only.
- No analysis output changes. Say in your report whether you bumped ANALYSIS_VERSION and why (the /api/meta
  response and the result cache are separate; check whether /api/meta is cached before deciding).

Read AGENTS.md again. Same rules:
- Before committing run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark issue 42 in SELF_REVIEW.md as fixed, with the date and what changed.

Report: the new pin key and stored shape, what the sheet shows for a refreshed pin, a missing pin and a scoped pin,
what happens to pins already stored in the old shape (they must keep working or be migrated, not be lost silently),
the test counts, and anything you checked in a browser. Update KNOWN_LIMITATIONS.md, HANDOFF.md, DEVPOST.md and the
README only where a stated fact changes (test counts do). Say anything you could not verify. Do not push.
```

## Issue 43: the nineteenth prompt, sent 2026-12-13

```
Your commit af3094e (issue 42) was reviewed outside the IDE: 293 pytest tests and 77 Vitest tests pass, the build
and sightline check pass. In a browser on the restarted server, NRG's Ascent and Bind Operator findings pin
independently and again under Last 10; an old-shape pin of NRG Haven's Viper wall was refreshed to 95% CI 44-90%;
a pin under an id no longer produced showed the note without numbers; a pin with layer null was dropped with a
notice.

This prompt is issue 43, from a new outside re-score (a fresh Claude agent acting as a skeptical judge, read-only,
not shown earlier scores). Claude Code checked every point below against the store and the running app. Read
issue 43's row in docs/judging/SELF_REVIEW.md first. The owner chose the two-circle rule for part 1 and to fix
the smaller points in a second commit.

Part 1, "Team-specific" depends on how tightly the team itself casts. A setup's league baseline counts other
teams' casts inside the team's own circle (setups.py: radius = max(eps, 80th percentile of the team's distances),
then _league_baseline at that radius). A precise team gets a small circle, a small league share and a large lift;
a loose team gets a large circle and is called map-standard. Measured by Claude Code with
setups._league_baseline at wider circles around the same centre:
- Cloud9 Lotus attack, "Shear at attacker spawn", 50/79: league 148/3,601 = 4.1% at its 3.2 m circle (lift 15.4,
  "Team-specific", and DEVPOST.md's second insight); 318 (8.8%) at 5 m, 673 (18.7%, lift 3.4) at 8 m, 921 (25.6%)
  at 10 m, 1,637 (45.5%, lift 1.4) at 13.5 m.
- NRG Lotus attack has a card with the same title, "Shear at attacker spawn", 47/117, circle 13.5 m, league
  1,592/3,563 (45%), lift 0.9, "Map-standard". A coach comparing the two cards sees a contradiction.
- NRG Haven, Toxic Screen at A Sewer, 30/41: 66/1,458 = 4.5% at 2.6 m, 176/1,458 = 12.1% at 8 m (lift 6.1). It
  holds.
- Across the 315 setup findings of the 83 review team-maps (the current dump): 123 are "Team-specific" (lift 2 or
  more at the team's circle). With lift 2 or more required both at the team's circle and at a circle of
  max(team radius, 8 m) around the same centre, 56 stay team-specific and 67 are specific only at the exact spot.
  98 map-standard and 93 in between are unchanged by this rule.
Build the two-circle rule:
- Keep the setup's own rate and circle as they are. Compute the league baseline at the team's circle (as now) and
  at an area circle of radius max(team radius, 8 m) around the same centre, with the same denominator. Put the
  area constant in one place with a comment saying why 8 m (about three times the smoke clustering distance).
- "Team-specific" only when the lift is 2 or more at both circles. When it is 2 or more at the team's circle but
  not at the area circle, say so in plain words: the exact spot is rare among other teams, the area is not, with
  both league shares and both radii in metres. "Map-standard" stays as now.
- Wherever lift decides something (the label, the distinctiveness bonus in the score, the self-scout opening
  "This is a tell"), use the smaller of the two lifts.
- Each setup finding carries the area baseline (k, n, p and its interval, the radius) and its lift next to the
  existing ones; the evidence panel shows both rows. League baselines stay plain Wilson, as issue 41 decided.
- Bump ANALYSIS_VERSION.
- Tests with synthetic casts: a tight team inside a ring of other teams' casts a few metres out is not
  team-specific; a spot no other team uses within 8 m stays team-specific; the score and self-scout opening use
  the smaller lift.
Report, on the 83 team-maps before and after: setup labels by kind, how many top findings change, the Cloud9 Lotus
Shear and NRG Haven Viper context sentences verbatim, and NRG Lotus "Shear at attacker spawn". Rewrite DEVPOST.md's
second insight with the numbers you read; if the Cloud9 Shear is no longer a strong example, say so and propose a
better one from the store rather than keeping the old claim.

Part 2, smaller points, all checked by Claude Code:
- The empty state on the board (Tendencies.tsx:50) says every pattern has "at least 4 rounds from at least 3
  games and, even at the low end of the 95% interval, in at least a quarter of them". Operator usage and opening-
  duel findings have no such floor: NRG Ascent "Operator on defense: 44% of rounds" has a lower bound of 16%;
  Cloud9 Lotus's opening-duel spots are minority-of-rounds by design. Make the text say what each kind needs.
- "What it can't see" (App.tsx, the source paragraph) says "Nothing is invented, interpolated or generated by a
  language model", but feed.py takes cast positions from the supplement's interpolated field, and
  KNOWN_LIMITATIONS.md says VCT Americas cast positions are interpolated between frames up to about 1 s apart.
  Make the sentence true.
- Rates printed without their count or interval, against AGENTS.md: the Operator usage statement ("64% of
  full-buy rounds", "Main holder: mada (100% of Operator rounds)", for NRG Ascent defense, with no k/n); the
  "Them" column in the Attack table (a share only); Utility's per-agent and per-side rates (count, no interval);
  the Operator view's HBar (share and k/n, the interval only as a band); the opening-kill rate (k/n, no
  interval). Print the count and the 95% interval wherever a team rate is printed, in a form that fits the place
  (a table cell can carry k/n with the interval in a title or second line).
- Team rates on the Operator and Attack views still use plain Wilson: Operator by_economy, opening_kill_rate and
  round_win (with and without), and Attack site_win. Build them with stats.with_games like the others, so every
  team rate allows for rounds of one game being alike, as the evidence panel says. League rates stay plain.
- An unknown team or map returns HTTP 200 with empty results (/api/findings?team=97&map=nomap and team=99999 give
  {"findings":[]}; /api/attack?team=97&map=nomap gives rounds 0), so the board says "No tendency clears the
  evidence bar" for a typo. Return 404 with a plain message for a team or map not in the store, and test it.
- Bump ANALYSIS_VERSION if any analysis output changes.

Read AGENTS.md again, then fix issue 43 in two commits (Part 1, then Part 2). Same rules:
- Before each commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark issue 43 in SELF_REVIEW.md as fixed, with the date and what changed.

Update DEVPOST.md, ANALYTICAL_METHODOLOGY.md, KNOWN_LIMITATIONS.md, HANDOFF.md and the README only where a stated
fact changes, with the numbers you read from the store. Say anything you could not verify. Do not push.
```

## Issue 44: the twentieth prompt, sent 2026-12-13

```
Your commits 7b8e804 and 92be87f (issue 43) were reviewed outside the IDE: 306 pytest tests and 86 Vitest tests
pass, the build and sightline check pass. On the 83 review team-maps, 56 of 123 team-specific setups stay, 67
become rare spots, 1 is promoted (no other team's cast within its 2.6 m), and no finding's k, n or interval
changed. The five endpoints return 404 for an unknown team or map; the Operator bars and the Attack table print
their intervals in a browser.

This prompt is issue 44, found in that review. Read issue 44's row in docs/judging/SELF_REVIEW.md first.

The problem. A setup card prints two league numbers that can come from different circles:
- The rate bar (RateBar in web/src/components/bits.tsx, used by FindingCard in FindingViews.tsx and by the setup
  list in views/Utility.tsx) prints "league X%" and draws its grey tick from f.baseline, the team's own circle.
- The chip (Lift in bits.tsx) prints the smaller of the two lifts, which is often the area circle's.
Cloud9 Lotus, "Shear at attacker spawn", 50/79 (63%): the bar says "league 4%" (148/3601 within 3.2 m), the chip
says "Team-specific · 3.4× league" (673/3601 within 8 m). A coach dividing 63% by 4% gets about 15×, not 3.4×.
Claude Code counted 137 of the 315 setup cards on the 83 review team-maps where the chip's number is the area
lift while the bar prints the team-circle league. "Between" cards are affected too: Cloud9 Lotus, Toxic Screen
lineup at A Lobby, 65/79 (82%): bar "league 47%", chip "1.0× league". The "Rare spot" chip already names its
circle ("Rare spot · 1.0× league within 8 m") and is the model to follow.
A further case: team 3416 on Split, Razorvine lineup at B Tower: no other team's cast within its 2.6 m (0/447),
21% (92/447) within 8 m. The bar says "league 0%" and the chip "Team-specific · 2.6× league".

What to build:
- On a setup card that has two circles (area radius wider than its own), every league number names its circle:
  the bar's league text and its tick's title say "within 3.2 m" (or its radius), and the chip says which circle
  its multiple comes from (for example "Team-specific · 3.4× league within 8 m"). Use metres1, as the rare-spot
  chip and LeagueRows do. Pick wording that stays short on the card; the full numbers stay in the evidence panel.
- The rule to hold on every card: the multiple on the chip equals the card's rate divided by a league rate the
  card itself prints for the circle the chip names (up to rounding). If the card prints only the team-circle
  league, either the chip uses that circle or the card also shows the area league; choose one and say why.
- RateBar's aria-label carries the same circle wording as its visible text.
- A card with one circle (its own radius is already 8 m or wider, or a non-setup finding) reads as it does now.
- No change to the analysis: labels, ranks, scores and numbers stay as they are. No ANALYSIS_VERSION bump if
  nothing in the API output changes.

Tests (Vitest, synthetic numbers only):
- The Shear-like case (63%, team circle 4% at 3.2 m, area 18.7% at 8 m): the chip names 8 m and the bar's league
  text names 3.2 m (or whatever your rule above prints), and the printed numbers divide.
- The "between" case where the area lift is the smaller, the null-lift case (0 other-team casts in the team's
  circle), a one-circle card, and a non-setup finding.
- One test that renders cards from a small table of synthetic setups and checks the rule above for each.
Then check the rule on the real store as well: for the setup findings of a few team-maps from the running app or
from findings.findings(), confirm the chip's multiple matches the printed rate over the printed league of the
circle it names, and report how many cards you checked. Do not commit any store output.

Read AGENTS.md again, then fix issue 44 in one commit. Same rules:
- Before the commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark issue 44 in SELF_REVIEW.md as fixed, with the date and what changed.

Update DEVPOST.md, HANDOFF.md and the README only where a stated fact changes (for example the Vitest count),
with the numbers you measured. Say anything you could not verify. Do not push.
```

## Issue 45: the twenty-first prompt, sent 2026-12-13

```
Your commit 0d6e6f3 (issue 44) was reviewed outside the IDE: 306 pytest tests and 93 Vitest tests pass, the build
and sightline check pass. In a browser, all 79 Tendencies cards of Cloud9 and NRG on every map they played were
read from the page and checked: 53 carry a multiple on the chip, 46 name a circle, and none breaks the rule that
the multiple is the card's rate over a league rate the card prints.

This prompt is issue 45, a design issue. The 2026-12-13 (b) re-score gave Design 6, its lowest score, and called
the cards "walls of statistics". Claude Code measured the Tendencies board in a browser (Cloud9 on Lotus, 11
findings), before writing this. Read issue 45's row in docs/judging/SELF_REVIEW.md first.
- At 1440x900 the findings list starts at y=288 and is 556 px tall; cards are 257-313 px tall at a 338 px column,
  so one card is fully visible at a time and the 11 findings take 3,246 px of scrolling.
- At 1280x800 the list is 439 px tall and the cards 296-352 px: again one card fully visible.
- Inside a card at 1280x800: kicker 17 px, title 20 px, statement 137 px, rate row 71 px (the sub line wraps to
  three lines: "50/79 attack rounds on Vyse with this setup · 95% CI 49%–75% · league 4% within 3.2 m, 19% within
  8 m"), chip row 43 px.
- The statement on a card is 175-234 characters, and the selected card's statement is repeated word for word in
  the Finding panel on the right.
The list is where a coach scans and compares; at one card per screen it cannot do that job.

The owner chose compact cards. Build them:
- Goal: at least 4 cards fully visible in the findings list at 1440x900 and at least 3 at 1280x800, on Cloud9 Lotus
  and NRG Haven. That is a typical card height of about 130-150 px at the current column width. Do not get there
  by shrinking type below 12 px or by removing information the rules require.
- Every card keeps: the side tag and kind, the title, the big rate, k/n with what n counts and the 95% CI (AGENTS.md:
  every rate carries its count and interval), the league rate(s) the chip divides by (the issue 44 rule, checked by
  web/src/components/leagueCircles.test.tsx, must still hold), the confidence glyph, the league chip, and the pin
  button with its accessible name.
- The statement: on the card it may be shortened visually (for example clamped to two lines), because the full
  sentence is in the Finding panel when the card is selected. The full sentence must stay in the DOM and in the
  card's accessible name, so a screen reader still hears it. Do not rewrite or shorten the statement text in the
  analysis; this is a frontend change only, and no API output changes (no ANALYSIS_VERSION bump).
- Reorganise the number rows so they stop wrapping into three lines at a 338 px column: decide what sits on one line
  with the big rate and what moves to a second line, and keep the k/n, CI and league numbers readable in the ledger
  voice. Keep the visual language that exists (tokens in styles.css, the ledger font for numbers, the accent only for
  the team-specific chip and the selection mark); add no new colours.
- Apply the same density to the Utility view's setup list (SetupRow in views/Utility.tsx), which shares the card
  styles, so the two lists look like one system.
- Check the narrow layouts still work: 768 px (one column) and 375 px, with no horizontal overflow and nothing
  clipped. Focus stays visible on the card and the pin button; nothing new moves when prefers-reduced-motion is set.
- The match sheet and its print view are not part of this change; leave them as they are unless a shared style
  forces a change, and then say which.

Tests (Vitest, synthetic findings only):
- A render test of FindingCard that checks the card still contains the title, the big rate, k/n with its count
  label, the 95% CI, the league text, the chip and the pin button's accessible name, and that the full statement is
  present in the markup (whatever the visual clamp).
- Keep leagueCircles.test.tsx passing; update its selectors only if the markup it reads moved, and say so.
- If you add a CSS rule the layout depends on (for example a line clamp), test that the class is applied.
You cannot measure layout in a browser from the IDE; say which of the goals above you could not check, and Claude
Code will measure them in a browser at 1440x900, 1280x800, 768 and 375 px in the review.

Read AGENTS.md again, then fix issue 45 in one commit. Same rules:
- Before the commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark issue 45 in SELF_REVIEW.md as fixed, with the date and what changed.

Update DEVPOST.md, HANDOFF.md and the README only where a stated fact changes (for example the Vitest count), with
the numbers you measured. Say anything you could not verify. Do not push.
```

## Issue 46: the twenty-second prompt, sent 2026-12-13

```
Your commit 10c95f0 (issue 45) was reviewed outside the IDE: 306 pytest tests and 99 Vitest tests pass, the build
and sightline check pass. Claude Code measured the compact cards in a browser with emulated viewports: 3 cards
fully visible at 1280x800 on Cloud9 Lotus and NRG Haven; at 1440x900, 4 for NRG on every map with 4 or more
findings, but 3 for Cloud9 on Lotus, Haven and Icebox. At 768 and 375 px nothing overflows. The issue 44 rule still
holds on every NRG map. Your record said 4 cards at 1440x900 for both teams; that did not reproduce, so the review
noted it in issue 45's row and DEVPOST.md now says "three or four".

This prompt is issue 46, found in that review. Read issue 46's row in docs/judging/SELF_REVIEW.md first.

Part 1, the card's ledger line wraps. The line under the bar is k/n, the full rate_label and the interval:
"50/79 attack rounds on Vyse with this setup · 95% CI 49%–75%". Measured in the browser: the ledger font (JetBrains
Mono, 11 px) advances 6.6 px per character; the line's box is 409.6 px wide at 1280x800 and 416 px at 1440x900, so
62 and 63 characters fit. Longer lines wrap at a word and the card grows from 134 to 148 px; on Cloud9 Lotus 5 of
the 11 cards wrap, which is why only 3 fit at 1440x900. On the 83 review team-maps (417 findings), the line built
from k/n, the rate_label and the interval is 60 characters or more on 402 findings; by kind the longest are 65
(utility setups), 62 (Operator usage), 79 (opening duels), 83 (Operator position) and 85 (Operator forwardness).
The rate_label patterns, by count: "attack/defense rounds on <agent> with this setup" (313), "defense/attack rounds with
an Operator bought" (72), "<side> rounds with their opening duel at/on <place>" (23), "full-buy plants on <site>"
(3), "<side> Operator rounds fighting at <place> before 0:20" (2), "<side> Operator rounds further forward than the
league median" (2).
Fix it:
- Give every finding a short count label for the card, defined once per kind in the analysis (for example a
  rate_label_short field next to rate_label) rather than cut down by string matching in the frontend. The card
  repeats neither the side (the side tag shows it) nor the setup or place (the title names it), so for example
  "rounds on Vyse", "rounds with an Operator bought", "rounds with their opening duel here". It must still say what
  n counts. The full rate_label stays where it is now: the rate bar's aria-label, the evidence panel and the match
  sheet.
- The rule to hold: k/n, the short label and the interval fit on one line at the 1280x800 card (62 characters) for
  every finding, including the worst case of a 3-digit k and n and an interval printed with decimals at both ends
  (for example "999/999 … · 95% CI 99.7%–99.9%"). Test it for every kind with the longest agent, place and site
  names the catalog can produce, not only today's findings.
- The Utility view's setup list already prints "23/34 rounds"; keep it consistent with whatever the cards print.

Part 2, Operator usage titles repeat the big rate. Their title is "Operator on defense: 32% of rounds", and the
compact card now prints "32%" again beside it in large type. 72 of the 417 findings are Operator usage findings.
Give them a title without the rate (for example "Operator on defense"), so the number appears once on the card. No
other kind's title carries a rate (checked on the 83 team-maps); confirm that in the code and say so. Match-sheet
pins are keyed by id, so a title change does not break them; check that a pinned Operator usage finding refreshes to
the new title.

Both parts change API output, so bump ANALYSIS_VERSION once. Tests (pytest and Vitest, synthetic only): the short
label for every kind, the one-line rule above, the new Operator usage title, and a compact card render that prints
the short label while the aria-label keeps the full one. Keep compactCard.test.tsx and leagueCircles.test.tsx
passing. Claude Code will measure the cards again in a browser at 1440x900, 1280x800, 768 and 375 px; say which goals
you could not measure yourself, and do not write a browser measurement into the docs that you did not take.

Read AGENTS.md again, then fix issue 46 in one commit. Same rules:
- Before the commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark issue 46 in SELF_REVIEW.md as fixed, with the date and what changed.

Update DEVPOST.md, HANDOFF.md and the README only where a stated fact changes, with the numbers you measured. Say
anything you could not verify. Do not push.
```

## Issues 47, 48 and 49: the twenty-third prompt, sent 2026-12-14

```
Your commit e21492a (issue 46) was reviewed outside the IDE: 315 pytest tests and 103 Vitest tests pass, the build
and sightline check pass. On the 83 review team-maps all 417 findings carry the short label, no rate, score or order
changed against the issue 43 dump, no title contains "%", and the longest card line is 54 characters. Claude Code
measured in a browser with emulated viewports: 4 cards fully visible at 1440x900 and 3 at 1280x800 on every Cloud9
and NRG map with 4 or more findings, no ledger line wraps, nothing overflows at 768 and 375 px. Issue 46 is closed.

Then a new outside re-score (a fresh, read-only Claude agent, 2026-12-14) gave Stage 1 pass; Tech 8.5, Design 7,
Impact 6.5, Idea 7, Presentation 8. This prompt is issues 47, 48 and 49 from it, each checked by Claude Code on the
running app. Read their rows in docs/judging/SELF_REVIEW.md first. Issue 50 is the owner's decision; do not touch it.

Issue 47, the setup league sentence and chip call a common habit rare, and round a lift up to the bar.
- Sentinels (team 1079) on Split, Toxic Screen at Mid Vent, 114/118, label spot_only: "Rare at this exact spot, not
  in the area: other teams do this in only 45% of comparable rounds (1635/3619) within 2.6 m of this spot, but in 49%
  (1767/3619) within 8 m." Its chip reads "Rare spot · 2.0× league within 8 m" for an area lift of 1.979. Poison Cloud
  at Mid Top (103/118) reads "Team-specific: other teams do this in only 32%". The lift clears 2 because this team
  does it in 87-97% of its rounds, not because other teams seldom do.
- Measured on the 83 review team-maps (417 findings, 315 setups: 57 team-specific, 67 spot_only, 98 map-standard, 93
  between): the league share in the team's own circle is 20% or more on 41 of the 67 spot_only setups (11 at 30% or
  more, the largest 44%) and on 8 of the 57 team-specific ones (the largest 29%). One setup has a smaller lift in
  [1.95, 2) that prints as "2.0×" (team 53005, Split, Toxic Screen at Mid Vent, 1.953).
Fix it:
- No sentence, chip or tooltip calls a league share "rare", "rarely" or "only" on its own. Say what the label means:
  this team does it much more often than other teams in comparable rounds, with both shares and their counts, for
  example "this team 97% (114/118); other teams 45% (1635/3619) within 2.6 m and 49% (1767/3619) within 8 m". Rename
  the spot_only label's visible words ("Rare spot", "Rare at this exact spot") to something true at a 45% league
  share; keep the label keys unchanged so pins and tests keep working, and say what you chose.
- A lift is never printed so that it reads as reaching a bar it does not reach: a value below 2 must not print as
  "2.0×" (floor to one decimal, or print two decimals near the bar; pick one rule and use it on cards, the Finding
  panel and the match sheet).
- Every league share carries its count, per AGENTS.md: the map-standard sentence ("Map-standard: the league does the
  same in 81% of comparable rounds within 2.6 m of this spot.", 98 setups on the review set) and the match sheet's
  "league X%" line (web/src/views/MatchSheet.tsx line 87). The match sheet also shows the setup's label.
- Correlation stays correlation; keep the existing won/lost sentence as it is.

Issue 48, the match sheet puts "Vary it:" before every self-scout note (MatchSheet.tsx line 82), but many notes say
there is nothing to vary. On Cloud9's and NRG's maps (self-scout, 70 notes): 32 begin "Most teams do this: … so it
gives them little to read", and 53 end "No other <ability> spot … clears the bar …, so there is no counted alternative
to name"; only 12 are a tell that names another teams' spot. Fix it in the analysis, not by matching strings in the
frontend: give each note a kind (for example tell with an alternative, tell without one, map-standard), and let the
match sheet and the Finding panel pick a lead-in that is true for that kind ("Vary it:" only when an alternative is
named). The full note text stays as it is unless a sentence in it is wrong.

Issue 49, query inputs are checked on some routes only. last_n is a plain int on /api/setups, /api/operator and
/api/attack (sightline/api/app.py lines 188, 200, 209): /api/operator?team=79&map=lotus&last_n=-3 answers 200 with
last_n_games -3 and /api/attack?team=79&map=lotus&last_n=0 answers 200, while /api/findings answers 422 for -3. A
malformed since (/api/findings?team=79&map=lotus&since=garbage) answers 200 {"findings":[]}, which reads as "nothing
clears the bar". Give every route that takes last_n the same LastN type, and reject a since (and until, if any route
takes it) that is not a valid date with 422 on every route. Check what the frontend sends so nothing it sends is
rejected. Add HTTP Client requests for the new 422s to the committed api.http.

Issues 47 and 48 change API output, so bump ANALYSIS_VERSION once. Tests (pytest and Vitest, synthetic inputs only):
no visible text calls a share rare or only; a 1.979 and a 1.953 lift never print as "2.0×"; the map-standard sentence
and the match-sheet league carry k/n; each note kind gets a true lead-in; the 422s on every route. Keep the existing
tests passing (compactCard, leagueCircles, pins). Claude Code will check the cards and match sheet in a browser and
re-run the findings on the review team-maps; say what you could not check yourself, and do not write a browser
measurement into the docs that you did not take.

Read AGENTS.md again, then fix issues 47, 48 and 49, one commit per issue. Same rules:
- Before each commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark each issue in SELF_REVIEW.md as fixed, with the date and what changed.

Update DEVPOST.md, HANDOFF.md, the README and docs/judging/*.md only where a stated fact or quoted sentence changes
(the methodology docs may quote the old "Rare at this exact spot" wording), with numbers you measured. Say anything
you could not verify. Do not push.
```

## Issue 51: the twenty-fourth prompt, sent 2026-12-14

```
Your commits b905214, 2397b77 and 9ed320c (issues 47, 48, 49) were reviewed outside the IDE: 380 pytest tests and
113 Vitest tests pass, the build and sightline check pass. On the 83 review team-maps, 417 findings, no k, n,
interval, score or order changed against the issue 46 dump; every league share in a setup sentence carries its count
and no setup sentence, chip or tooltip says rare, rarely or only. Self-scout note kinds match their text on every
Cloud9 and NRG map. Bad last_n and since answer 422 on every route. In the browser, the Cloud9 Lotus match sheet
(11 pins) leads with "A tell:" and "Little to read:" and prints league shares with counts. Issues 47-49 are closed.

This prompt is issue 51, found in that review, plus two counts the review found missing in the same notes. Read
issue 51's row in docs/judging/SELF_REVIEW.md first.

Part 1, the lead-in repeats the note's opening. The match sheet prints "A tell: This is a tell: an opponent scouting
you would see …" and "Little to read: Most teams do this: … so it gives them little to read", and the Finding panel
heads the same note "Self-scout · A tell" above "This is a tell: …". On Cloud9's and NRG's maps (self-scout, 70 notes)
the openings are, by kind:
- map_standard, 32 setup notes: "Most teams do this: an opponent scouting you would see <ability> <where> in X% of
  rounds, but other teams do the same in Y% of comparable rounds (k/n) within 8 m, so it gives them little to read."
- tell, 25 setup notes, 5 opening-duel notes, 1 forwardness note: "This is a tell: an opponent scouting you would
  see …"; 1 site-lean note: "Your full-buy site choice is 62% C site; an opponent can stack it."
- tell_alternative, 6 setup notes: "This is a tell: …", then "Other teams' most-used <ability> spot for the same job
  … is 15 m from B site: 645 of 948 comparable rounds (68%), by 44 teams."
Fix it so the words said by the lead-in are not said again by the note, in both places that show a note (the match
sheet and the Finding panel): for example, the analysis drops "This is a tell:" and "Most teams do this:" from the
note text, since self_scout_kind now carries that, and each note starts with what an opponent would see. The rest of
each sentence stays as it is; "so it gives them little to read" may go if the lead-in says it. A pin stored before
this change keeps its old text and the neutral "Self-scout" lead-in; check that a refreshed pin shows the new text.

Part 2, the opening-duel league share and the forwardness percentile print without their counts (AGENTS.md: every
rate carries its count):
- the opening-duel note: "… your opening duel on A site in 6 of 35 attack rounds, against 4% of other teams' rounds;
  you won 2 of those 6." The duel statement has the same gap: "against {pct} of other teams' {side} rounds (lift …)"
  in duel_findings (findings.py around line 600). The finding's baseline holds k and n; print them in both.
- the forwardness note: "… your Operator further forward than 97% of teams …": say how many teams that percentile is
  taken over, as the forwardness statement already does ("… than 97% of N other teams' Operator players …").

Change the API output, so bump ANALYSIS_VERSION once. Tests (pytest and Vitest, synthetic inputs only): no note
starts with the words its kind's lead-in says; every kind still gets its lead-in; the duel note's and duel statement's league share
and the forwardness percentile carry their counts; an old pin keeps "Self-scout". Keep the selfScoutLead, leagueWords,
compactCard, leagueCircles and pins tests passing. Claude Code will check the match sheet and the Finding panel in a
browser and re-run the findings on the review team-maps; do not write a browser measurement into the docs that you
did not take.

Read AGENTS.md again, then fix issue 51 in one commit. Same rules:
- Before the commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark issue 51 in SELF_REVIEW.md as fixed, with the date and what changed.

Update DEVPOST.md, HANDOFF.md, the README and docs/judging/*.md only where a stated fact or quoted sentence changes
(a doc may quote "This is a tell:" or "Most teams do this:"), with numbers you measured. Say anything you could not
verify. Do not push.
```

## Issue 50: the twenty-fifth prompt, sent 2026-12-14

```
Your commit 37994ae (issue 51) was reviewed outside the IDE: 381 pytest tests and 116 Vitest tests pass, the build
and sightline check pass. On Cloud9's and NRG's maps all 70 self-scout notes start with what an opponent would see,
none repeats its lead-in, every opening-duel statement, counter and note prints the league share with k/n, and the
forwardness note names its 78 teams. In the browser the Cloud9 Lotus match sheet reads "A tell: An opponent scouting
you would see …". Issue 51 is closed.

This prompt is issue 50, from the 2026-12-14 outside re-score (Impact 6.5). The owner has decided it is in scope.
Read issue 50's row in docs/judging/SELF_REVIEW.md first.

Part 1, Operator usage has no league comparison. The finding says "They field an Operator in 14/117 defense rounds
(12%)", and a coach cannot tell whether that is high or low. Claude Code measured a rough league share straight from
the store (other teams' rounds with an Operator in the inventory at the end of the buy phase, all games, no scope
filters, so only a guide): defense ranges from 14.0% (Sunset, 397/2843) and 15.6% (Lotus, 1093/6997) to 31.1%
(Ascent, 1179/3797) and 33.9% (Breeze, 548/1615); attack from 2.6% (Sunset) to 12.8% (Abyss). So the same team rate
means different things on different maps, and Cloud9's 12% on Lotus defense is near the league's 15.6%, not low.
Fix it:
- Give each Operator usage finding a league baseline: other teams' rounds on the same map and side, counted by the
  same rule as the team's own rate (an Operator held at the end of the buy phase), with the same game filters the
  other league baselines use (valid games, low-rate games included as in issue 33). Exclude the scouted team. Put it
  in the finding's baseline field with k, n and its interval, and compute the lift, so the card's rate bar, league
  text and chip work as they do for other kinds.
- Test the difference the way the project already tests team-against-league differences (a Newcombe interval on the
  difference, allowing for rounds of one game being alike as the team rate does). The statement gives the league
  share with its count and says whether the team buys it more often, less often or about as often as other teams,
  only when the interval says so; correlation stays correlation, and nothing claims why.
- A counter only when the team clearly buys it more or less often than the league (for example: more often, expect
  an Operator on that side and plan utility for its angle; less often, a dry peek is less likely to meet one), marked
  rule-based like the other counters; otherwise no counter. In self-scout, a note and a self_scout_kind by the same
  rule ("tell" when it differs from the league, "map_standard" when it does not).
- Ranking: if you change the Operator usage score to use the lift as other kinds do, say so and report how the order
  changes on Cloud9's and NRG's maps.

Part 2, there is no short per-map summary of what differs from the league. Add one to the Tendencies board: up to
three lines naming the findings that most clearly differ from the league on this map (each with its rate and the
league share, with counts), chosen in the analysis by a stated rule per kind (for example a setup whose smaller lift
is 2 or more, an opening duel or site lean that passed its corrected test, Operator usage whose difference interval
excludes zero), ranked by the existing score. When none qualifies, say so in one line ("Nothing on this map is at
twice the league in comparable rounds", or your true wording). No new statistics: only findings already on the board.
Hard constraint from issue 45: the board must still show 4 cards fully at 1440x900 and 3 at 1280x800 on maps with
enough findings, and nothing may overflow at 768 and 375 px. If the summary cannot fit without breaking that, put it
where it fits (for example the match sheet header, or collapsed by default) and say what you chose and why.

Both parts change API output, so bump ANALYSIS_VERSION once. Tests (pytest and Vitest, synthetic inputs only): the
Operator baseline excludes the scouted team and uses the same counting rule; the more/less/about-as-often wording
and the counter follow the interval; the summary rule per kind and its empty state; every rate in the new text
carries its count. Keep all existing tests passing. Claude Code will re-run the findings on the 83 review team-maps,
check the board in a browser at 1440x900, 1280x800, 768 and 375 px, and check the match sheet; say what you could not
check yourself, and do not write a browser measurement into the docs that you did not take.

Read AGENTS.md again, then fix issue 50, one commit per part. Same rules:
- Before each commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark issue 50 in SELF_REVIEW.md as fixed, with the date and what changed.

Update DEVPOST.md, HANDOFF.md, the README and docs/judging/*.md only where a stated fact changes (KNOWN_LIMITATIONS or
the methodology may say Operator usage has no baseline), with numbers you measured on the real store. Say anything
you could not verify. Do not push.
```

## Issues 52 to 57: the twenty-sixth prompt, sent 2026-12-14

```
Your commits ace0cba and f687437 (issue 50) were reviewed outside the IDE: 391 pytest tests and 122 Vitest tests
pass, the build and sightline check pass. League Operator shares counted by hand from the store match the API (NRG
Haven defense 1966/8061, NRG Lotus 1059/6725); on the 83 review team-maps no rate, score or order changed, and of 72
Operator usage findings 59 read about as often, 10 more often and 3 less often. In the browser the board keeps 4
cards at 1440x900 and 3 at 1280x800 on eleven Cloud9 and NRG maps with the summary shown. One correction: your docs
counted 12 Operator usage findings and 17 team-maps for Cloud9 and NRG; the recount (Cloud9 79, Cloud9 GC 3429, NRG 97,
all 12 maps) gives 11 and 16, and the docs now say so. Issue 50 is closed.

This prompt is issues 52 to 57, from the 2026-12-14 (b) outside re-score. Read their rows in
docs/judging/SELF_REVIEW.md first. Each was checked by Claude Code on the running API or in the code. The demo video
will be re-recorded from the app after this, and it shows NRG Ascent's Operator finding and Cloud9 Lotus self-scout,
so issues 52 and 53 matter most.

Issue 52, the summary contradicts the board, and the Operator forwardness finding has no map layer.
- /api/findings?team=97&map=ascent: the summary says "Nothing on this map clears its league test: … no Operator rate
  clearly above or below other teams'", beside the top finding "Their Operator usually plays further forward than 97%
  of 78 other teams' … (95% interval 28%–51%), against a league median of 25%", which passed a league test. Either
  list forwardness (and Operator position, if it has a league test) in the summary by a stated rule, with its numbers
  and counts, or make the empty sentence say only what was checked. Choose, say why, and keep one definition of
  "differs from the league" used by the summary, its rule text and the docs.
- The same finding's map says "No map layer for this finding" (web/src/components/marks.ts:65). Draw what the
  finding claims: for example the team's median position band and the league median on the axis from spawn to spawn,
  or the per-round positions it counted. Use only data the finding already has or the API can give; the legend must
  name what is drawn.

Issue 53, Arc Rose is described as a flank watch that "spots" lurks. Cloud9 Lotus: "Xeppaa (Vyse) covers the flank
with Arc Rose 42 m from B site, nearer their spawn than any site"; in scouting mode the counter says "A retake or lurk
through that path will be spotted"; in self-scout it is a tell. Arc Rose is Vyse's flash; it does not detect anyone.
Cause: sightline/catalog/abilities.py:49 classes it "placeable", and findings.py:351 applies the flank wording and
COUNTERS_FLANK (findings.py:123) to every placeable. Use the flank-watch wording and the "will be spotted" counter
only for abilities that reveal or alarm on enemies, by a per-ability property in the catalog checked against each
ability's official description (do not guess: if you cannot confirm what an ability does, give it neutral wording).
Check Shear and every other placeable the same way. Other placeables get neutral wording about where and when they are
set, without a claim of what they detect. Report which abilities changed wording and how many findings on the 83
review team-maps change.

Issue 54, an attack smoke counter infers timing it did not count. NRG Haven attack, Toxic Screen at A Garden: "cast
… during the buy phase … Expect the sightline along that aim line to be cut then, as their execute starts"
(COUNTERS_CAST smoke attacker, findings.py:110, and the stall attacker line). "As their execute starts" is not
counted. Say only the timing the finding counted.

Issue 55, self-scout statements are still in the third person. README.md:22 says self-scout gives "the same findings,
phrased as habits an opponent could read", but in self-scout the statements read "Their opening duel is at A Top …
They won 6 of those 11" under "Your tells", and the Attack view heads "Where they hit" for Cloud9. Make the
self-scout statements and view headers address the team ("Your opening duel …", "Where you hit"), or make the README
say exactly what changes. Prefer the first if the templates allow it without duplicating every sentence by hand.

Issue 56, two rules for map-standard. Cloud9 Lotus "Toxic Screen lineup at A Lobby": label "between", chip "1.0×
league within 8 m" with no map-standard tag, but its score uses the map-standard factor (0.226) and its self-scout kind
is map_standard; ANALYTICAL_METHODOLOGY.md:23 says map-standard is decided by the team's circle. Use one rule for the
label, the chip, the score and the self-scout kind, state it in the methodology, and report how many labels and which
top-3 orders change on the 83 review team-maps.

Issue 57, smaller faults found in the same review:
- Attack view: a site's circle size follows the cluster's spread, not its plant share, so on Cloud9 Haven full buy
  site A (22%) is drawn larger than C (62%). Make size (or no size) honest: either scale by share with the share
  printed, or one size for all.
- Utility view: "1 MOST CONSISTENT SETUPS" (web/src/views/Utility.tsx:48): singular for one.
- Unknown /api/* paths return 200 with the app's HTML (GET /api/teams returns text/html), from the catch-all at
  sightline/api/app.py:284. Answer 404 JSON for any unknown /api/ path.
- The map chips overflow at 1440x900 for teams with many maps (Cloud9: Split is cut at the right edge). If the row
  scrolls, make that visible; otherwise let it wrap or fit, without pushing the board below 4 cards at 1440x900.

Bump ANALYSIS_VERSION once for the analysis changes. Tests (pytest and Vitest, synthetic inputs only) for: the summary
rule and its empty text against forwardness; the forwardness layer's legend; flank wording only for revealing
abilities; counters without uncounted timing; self-scout second-person statements and headers (or the README line);
one map-standard rule across label, chip, score and kind; site circle size; the singular label; 404 for unknown API
paths. Keep all existing tests passing. Claude Code will re-run the findings on the 83 review team-maps and check the
board, Attack and Utility views and the match sheet in a browser at 1440x900, 1280x800, 768 and 375 px; say what you
could not check yourself, and do not write a browser measurement into the docs that you did not take.

Read AGENTS.md again, then fix issues 52 to 57, one commit per issue (57 may be one commit). Same rules:
- Before each commit run python -m pytest, cd web && npm test, cd web && npm run build, and python -m sightline
  check. All must pass.
- Stage only the files you changed, by name. Never git add -A. Never stage .cache/, .venv/, web/dist/,
  web/node_modules/, video/, *.sqlite, *.zst, *.jsonl, .claude/, .impeccable/, .idea/httpRequests/, social/.
- One-line subject, short body, then "Made with Claude Agent in JetBrains Air (PyCharm)." before trailers.
- Tests use synthetic inputs only. Never claim a tool ran when it did not.
- Mark each issue in SELF_REVIEW.md as fixed, with the date and what changed.

Update DEVPOST.md, HANDOFF.md, the README and docs/judging/*.md only where a stated fact changes, with numbers you
measured on the real store; count findings over every team id that has them. Say anything you could not verify. Do
not push. Do not touch video/ (Claude Code has uncommitted changes there).
```
