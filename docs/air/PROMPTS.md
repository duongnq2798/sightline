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
