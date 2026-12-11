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
