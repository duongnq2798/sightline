# Prompts for the Air agent

Tasks to hand to the coding agent inside JetBrains Air (PyCharm), one per open issue in `docs/judging/SELF_REVIEW.md`. Paste one prompt per Air session, review the diff in PyCharm, run `Sightline: tests`, and commit from the IDE. Record in `docs/JETBRAINS.md` what actually happened in each session.

Issues 2 and 6 were fixed on 2026-12-12 by Claude Code in the Claude desktop app, outside Air.

---

## Issue 3: thrown utility classed as placed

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

## Issue 4: site preference against chance, plant timing per economy

```
Read AGENTS.md and docs/judging/SELF_REVIEW.md (issue 4) first.

Problem, in sightline/analysis/attack.py and findings.py:
1. Site-preference confidence is judged against 0, not against chance. With k sites, a team that
   splits evenly still looks like it "prefers" a site.
2. Plant timing is pooled across economies (pistol, eco, full buy), which mixes different plans.
3. The "all" economy bucket repeats the per-economy buckets.

Fix: compare each site share with 1/k (the number of sites on that map) and with the league's share
for that site, and only call it a preference when the Wilson lower bound is above both. Compute plant
timing per economy bucket. Drop the "all" bucket from the API output and the Attack view (web/src).
State the chance level in the finding text ("62% of full buys on B, where chance is 50% and the
league is 48%").

Tests: tests/test_attack.py with synthetic inputs only. Then bump ANALYSIS_VERSION in
sightline/api/cache.py, run python -m pytest and cd web && npm run build, and summarise the diff.
Do not commit.
```
