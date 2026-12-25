# Handoff: where the work stands

Last updated 2026-12-25. Read this first when picking the project up in a new session or with a new account. Then read `AGENTS.md` (the rules) and `docs/judging/SELF_REVIEW.md` (the open issues).

## Start here (state on 2026-12-25)

**Sightline is finished and submitted.** No change is in progress. The video, README, documents, diagrams, Devpost text, thumbnail and judge guide PDF agree with each other. Everything below this section is history and detail.

The owner has three entries in this hackathon, one repository each:

| Entry | Category | Folder | Repository | Devpost | Video |
|---|---|---|---|---|---|
| Sightline | 1, VALORANT | `E:\1Hackathon2026\cloud9-hackathon` | [sightline](https://github.com/duongnq2798/sightline) | [page](https://devpost.com/software/sightline-qmj4f5) | [2:55](https://youtu.be/QQXRTPBlXHw) |
| Burnlist | 2, League of Legends | `E:\1Hackathon2026\burnlist` | [burnlist](https://github.com/duongnq2798/burnlist) | [page](https://devpost.com/software/burnlist) | [2:33](https://youtu.be/Fcey_B5Mzmw) |
| Spotter | 3, event mini game | `E:\1Hackathon2026\spotter` | [spotter](https://github.com/duongnq2798/spotter) | [page](https://devpost.com/software/spotter-9ae5xi) | [2:36](https://youtu.be/2cW0z90VSvQ) |

**Burnlist and Spotter have had the same finish as Sightline** (2026-12-25, approved by the owner: push GitHub, update Devpost, keep both videos). Each has its own `HANDOFF.md`; read it before working there.

- Checked from here afterwards: all three public pages show the right video, no broken image and "Submitted to". All tests of the three repositories were run again: Sightline 433 pytest and 142 Vitest, Burnlist 49 and 258, Spotter 206 and 52 browser tests, all passing after the fix below.
- **An independent check of Burnlist and Spotter then found real errors** (same day). They are fixed and pushed, Spotter's fix is live, and both Devpost pages and judge guide PDFs are updated and read back; each repository's `HANDOFF.md` has the details:
  - Burnlist: a README step put the data in the wrong folder, and some claims said too much.
  - Spotter: pressing Space again and again saved "AAA" on the leaderboard, and some claims said too much.

**Later the same day**, after an assessment of the two entries against the five criteria:

- Burnlist has a hosted board without GRID data, <https://burnlist.maatonbase.workers.dev/example/>, so a judge can try it without installing. Its Devpost page, README and PDF link it.
- Spotter's live site (version `47334ff7`) names the goal, the Spotter's job and why a life went. A playtest kit for the owner is in its `docs/PLAYTEST_KIT_VI.md`.

**Waiting for the owner:**

1. Spotter: a playtest with two or three pairs of real people, filmed. Then follow `docs/AFTER_PLAYTEST.md` there.
2. Burnlist: one comment from a coach or a high-ranked League player would help most.
3. Burnlist and Spotter: read the public "contribution" text on each page. An agent wrote it in the owner's voice. On Spotter, "I chose the idea and the rules" needs the owner's word: the repository records only that the owner approved the design.

**Left for Sightline, all optional:**

1. The owner has not yet said how the new video sounds; 2:11 and 2:43 are the places to listen to.
2. No professional coach has tried the app.

**How to change the submission:**

- Text: edit `docs/submission/DEVPOST.md` or `docs/submission/devpost/` first, then the form. Form base: `https://devpost.com/submit-to/31571-cloud9-x-jetbrains-sky-s-the-limit-hackathon-2026/manage/submissions/`, then `1346562-sightline/`, `1350000-burnlist/` or `1346703-spotter/`, then `project-overview`, `project_details/edit` or `additional-info/edit`. Each step has its own "Save & continue".
- If Cloudflare asks "Verify you are human", the owner clicks it, never an agent.
- Thumbnail: `python docs/submission/devpost/cover.py <out.png>`. It names the video, so render it again if the video changes.
- Judge guide: `python docs/submission/devpost/build_guide.py <out folder>`. Upload it again if a document in it changes.
- Links: `python docs/submission/devpost/check_links.py`. Devpost answers scripts with 403 and GitHub may answer 429; open those by hand.
- These scripts need a Python with `playwright` (and `markdown` for the guide). The project's `.venv` has neither.

**Ask the owner first** before posting publicly (a new video, for example), spending money or ElevenLabs credits, deleting data, or force-pushing. This repository has no CI and no deployment.

## The project

- **Event:** Cloud9 × JetBrains "Sky's The Limit" Hackathon 2026. Solo entry in Category 1, VALORANT.
- **Deadline:** 2027-01-13 02:00 (GMT+7).
- **Product:** Sightline turns the official GRID VALORANT data into opponent tendencies with evidence.
  - Every rate comes with its count and a Wilson interval.
  - There is no language model in the analysis path.
- **The owner's goal:** win, and also have real users after the contest. The own-GRID-data path (`docs/OWN_DATA.md`) is what lets teams keep using it.
- **The owner's decision on how to work:** do whatever gives the best chance to win. The owner writes in Vietnamese; reply in Vietnamese.

## Done (all committed on `main`, pushed to github.com/duongnq2798/sightline, public since 2026-12-12)

| Commit | What |
|---|---|
| `f9188a3` | Sightline: ingest, analysis, API, React app, docs |
| `f5aeb05` | Feed-parser tests on synthetic feeds; fixes for replayed rounds and benched players |
| `bb7b887` | Build from your own GRID files (`build --feeds`); configurable home team |
| `2fb8a0d` | Independent judge self-review (`docs/judging/SELF_REVIEW.md`); 1024 px layout fix; doc corrections |
| `11ce243` | PyCharm run configurations (`.idea/runConfigurations/`), `AGENTS.md`, `docs/JETBRAINS.md` setup |

**State at the last check (2026-12-25):**
- 433 pytest and 142 Vitest tests pass; lint, web build and `sightline check` pass. Coverage was last measured on 2026-12-14 (94% of `sightline/`). `ANALYSIS_VERSION` 44.
- `python -m sightline check` reports OK.
- The UI was checked at 1440, 1280, 1024, 768 and 375 px.

## JetBrains (Stage 1 depends on this)

- The hackathon's JetBrains codes were redeemed on 2026-12-11 on the owner's JetBrains account: **All Products Pack** and **JetBrains AI Ultimate**, both active.
  - The first billing date shown is 2027-02-11. No payment method is on file, so nothing renews unless the owner adds one.
  - The codes themselves are never written in the repo or in memory.
- The Toolbox installer was downloaded, and its checksum and JetBrains signature were verified: `C:\Users\eric\Downloads\jetbrains-toolbox-3.10.0.90010.exe`.
- **First setup, done by the owner on 2026-12-12 (kept as history):**
  1. Install Toolbox, then install PyCharm from it.
  2. Open this folder and set the interpreter to `.venv\Scripts\python.exe`.
  3. Run `Sightline: tests` (expect 63 passed).
  4. Install the Air plugin.
- `docs/JETBRAINS.md` records only real usage, with evidence (screenshots, commits made from the IDE, Air sessions). Never claim usage that did not happen.

## 2026-12-12 session

- The project is open in PyCharm 2026.3 with the `.venv` interpreter. `Sightline: check` (OK) and `Sightline: tests` (63 passed at the time) were run from the IDE's run configurations.
- PyCharm is activated with the JetBrains account that holds the All Products Pack.
- Air is bundled. Claude Terminal shows "CLI available"; Claude Chat is not installed and needs the owner to accept its terms.
- Issues 2 and 6 were fixed and committed (`b119dab`). The code was written by Claude Code in the Claude desktop app, not in Air. 69 tests pass, the web build passes and `ANALYSIS_VERSION` is 4.
- PyCharm's test runner with coverage gave 69 passed. The analysis modules are 10–33% covered, which is the target of issue 8. The log and a screenshot are in `docs/JETBRAINS.md`.
- Air needs typed prompts, which computer use cannot do in an IDE (it is click-only there). Claude Code writes each prompt and puts it on the clipboard; the owner pastes it into Agents → Claude → Terminal. The prompts used are in `docs/air/PROMPTS.md`.
- The Air Claude Terminal first failed with "401 Invalid API key", because the User environment variables `ANTHROPIC_BASE_URL` (a third-party proxy) and `ANTHROPIC_API_KEY` overrode the login. With the owner's OK both were deleted; Air then ran on Opus 5.5.
- **Workflow that works:** the Air agent fixes one issue, runs pytest, the web build and `sightline check`, and commits (stating "Made with Claude Agent in JetBrains Air (PyCharm)."). Claude Code then reviews each commit: diff, tests, and numbers re-counted on the store.
- Issues 3, 4 and 5 were done this way: commits `2fde701`, `56ab9b7`, `6b95d9a`. After review, a survivorship caveat was added to the early-Operator finding. 100 tests pass and `ANALYSIS_VERSION` is 8.
- Second Air prompt: issues 7, 14 and 8 (`28a33fc`, `4f26ff0`, `881625d`), reviewed: 131 tests pass, coverage 79% overall and 94–100% per analysis module, `ANALYSIS_VERSION` 10. The agent reported a forwardness-scale bug, now issue 15 (open).
- Third Air prompt: issues 15 and 9 (`7a983c7`, `731ec8b`). The spawn now comes from the round-start state; the store was rebuilt (856 series, 42,556 rounds, all invariants OK). Recency chips cover every view. 142 tests pass and `ANALYSIS_VERSION` is 12.
- On the store, the stricter tests cut attack findings from 380 to 14 and early-Operator findings from 9 to 3, over the 159 team-maps with at least 60 attack rounds. Cloud9 keeps 2–16 findings per map.

## 2026-12-25 session (Claude Code, not in Air)

- **Submitted on Devpost:** https://devpost.com/software/sightline-qmj4f5, editable until the deadline. Every field and its text is in `docs/submission/DEVPOST.md` and `docs/submission/devpost/`. Change the file first, then the form.
- **Documents:** new README, `docs/ARCHITECTURE.md`, `USER_GUIDE.md`, `API.md`, `DEVELOPMENT.md`, and eight diagrams drawn by `docs/diagrams/build_diagrams.py` (SVG for GitHub, PNG for Devpost).
- **Checked** by five independent reviewers against the code and the store, and the install steps were run in a clean clone on Windows (build with `--limit 5`). Not run: macOS, Linux, Node 22.
- **Fixed from that check:** issues 58 (a pin was lost on reload), 59 (the build swapped files too early) and 60 (buy-phase counters told players to contest a caster nobody can reach).
- **Issue 61, found while re-recording the video:** the match sheet printed two pins on four pages, and landscape cut the sheet off. Fixed with its own print layout.
- **Video:** re-recorded for `ANALYSIS_VERSION` 44 and public since 2026-12-25: https://youtu.be/QQXRTPBlXHw (2:55). It replaces https://youtu.be/VdsZnRQ_pV8, which stays online. The repository, Devpost and the judge guide PDF link the new one.
- **Open:** no professional coach has tried it.
- **Devpost form filled on 2026-12-25:** story, 24 tags, 8 gallery images with captions, five judge texts, the contribution text and `Sightline-judge-guide.pdf`. The page was opened again afterwards and everything was there.

## Next work, in order

1. **Fix the statistical issues** in `docs/judging/SELF_REVIEW.md`, *inside PyCharm / Air*, so the JetBrains usage is real:
   - ~~Issue 2~~ done 2026-12-12 (one circle rule, `setups.in_circle`).
   - ~~Issue 3~~ done 2026-12-12 in Air (`2fde701`).
   - ~~Issue 4~~ done 2026-12-12 in Air (`56ab9b7`).
   - ~~Issue 5~~ done 2026-12-12 in Air (`6b95d9a`).
   - ~~Issue 6~~ done 2026-12-12 (Newcombe interval, hidden below 10 rounds).
   - ~~Issue 7~~, ~~Issue 8~~, ~~Issue 14~~ done 2026-12-12 in Air.
   - ~~Issue 15~~, ~~Issue 9~~ done 2026-12-12 in Air.
   - ~~Issue 10~~, ~~Issue 16~~ done 2026-12-12 in Air (`e37acdf` callouts from valorant-api.com; `0dab0e7` maps drawn in the minimap's orientation instead of mirrored).
   - ~~Issue 17~~ done 2026-12-12 in Air (`1f686e6`).
   - ~~A Sewer wording~~ done 2026-12-12 in Air (`d7ac512`): statements add "(N m from B site)" when a site is within 25 m; rankings checked unchanged on 548 findings.
   - Issues 18, 19, 20 (from the 2026-12-12 re-score) done in Air (`a728a81`, `0fcae89`, `ea9391b`), reviewed: Haven is now 30/41 against 66/1,458 (lift 16.2), Shear 50/79 against 148/3,601. The Haven context shows NRG won fewer rounds with the wall (63% vs 82%, CI includes zero); the narration does not mention it yet. Issue 21 (README screenshots) waits for the owner.
   - Issues 23, 24, 25 (second re-score) done in Air (`cf8f85a`, `0624603`, `8514845`, `1db09b2`), reviewed: 608 → 369 findings for the ten warmed teams (habits from fewer than 3 games are not ranked), 35 of 95 team-maps empty; new Operator-position finding on 3 team-maps; both demo findings keep rank 1.
   - Issues 27, 17 (`3be4aac`, `1f686e6`) and 29, 28 (`612f6d4`, `0a4a85a`) done in Air, reviewed; 464 findings unchanged by 29 and 28 apart from the new `rate_label`; 26 of 26 spawn markers on drawn floor.
   - Issues 30, 31 done in Air (`36862da`, `7dc18b8`), reviewed. Their new `pct` rule opened issue 32 (a perfect rate's upper bound prints ">99.9%"; card and statement disagree): open, for the next Air prompt.
   - Issue 32 done in Air (`4c0d1cd`), reviewed: exact Wilson ends, one percentage rule; 464 findings keep ids, k, n, p and order, 22 change text by an exact half rounded up; the 66/66 card reads "94%–100%".
   - Re-score of 2026-12-13 (Stage 1 pass; 8, 7, 6, 7, 8) opened issues 33 (league baselines leave out low-rate games), 34 (counters placed at the caster's spot; "tell" for map-standard habits) and 35 (player game counts); sent to Air as the thirteenth prompt.
   - Issues 33, 34, 35 done in Air (`3701fa1`, `88cca12`, `061693e`), reviewed: 464 → 462 findings (NRG Lotus pistol lean and one Operator-forwardness finding gone), 151 counters and 7 self-scout notes reworded, NRG player games 49.
   - Issues 36 (agent pick and per-game counts on setup findings), 37 (top line counts rolled-back games) and 38 (no opening-duel finding), the rest of the 2026-12-13 re-score, sent to Air as the fourteenth prompt.
   - Issues 36, 37 done in Air (`ff5d251`, `b99378b`), reviewed: per-game counts add up for all 381 setups; top line shows analysed counts. Issue 38 built (`fbd6648`) but no opening-duel cluster clears the bar; opened issue 39, which needs a decision (rare team-specific spot rule, a view layer, or removal).
   - Owner chose the rare team-specific spot rule for issue 39 (per callout area, Newcombe against the league with a Bonferroni correction; 28 spots on 24 of the 83 review team-maps when measured); sent to Air as the fifteenth prompt.
   - Issue 39 done in Air (`3a04959`), reviewed: 28 rare duel spots on 24 of 83 team-maps, existing findings unchanged, null check 5.0%. Opened issue 40 (map legend does not follow the duel layer).
   - Issue 40 sent to Air as the sixteenth prompt: the legend is fixed text for all five layer kinds (setup, duel, Operator disc, plant ring, none); build it from the drawn layer, with Vitest tests.
   - Issue 40 done in Air (`e14144f`), reviewed: the legend follows each layer kind in the browser; 57 Vitest tests. Rows still open in SELF_REVIEW: 1 (in progress) and 21 (README screenshots, the owner's decision).
   - Opened issue 41 from the re-score (game-allowing intervals; a correction for the site-lean test). Owner chose both; sent to Air as the seventeenth prompt. Measured first: 64 of 381 setups fall below the bar; NRG Haven's Viper lower bound 58% -> 44%; 1 of 5 leans dropped.
   - Issue 41 reviewed by Claude Code on the 83 team-maps: 490 -> 417 findings (setups 381 -> 315, duels 28 -> 23, leans 5 -> 3), every predicted setup drop happened; coverage re-measured at 93%. Devpost live form updated the same day (description, Checks, JetBrains, Methodology and AI tools fields).
   - Issue 41 done in Air in two commits (game-allowing intervals; Bonferroni-corrected site leans). On the 84 review team-maps: setups 402 → 332, 29 high → medium, duel spots 24 → 21, lean findings 4 → 2. NRG Haven Viper 95% CI 44–90% (was 58–84%), Cloud9 Lotus Shear 49–75% (was 52–73%); both still rank 1. Waiting for Claude Code's review.
   - Issue 42 done in Air (match-sheet pins keyed by team, map, self-scout, scope and id; refreshed when `analysis_version` or the data build changes; stored pins shape-checked; an error boundary per sheet item; `web/src/pins.ts`). 77 Vitest tests, the first view tests. Checked in a browser on a second server (port 8799). Reviewed by Claude Code: 293 pytest and 77 Vitest pass; in a browser the pins key, refresh, migrate and drop as described. Devpost live form updated the same day (description, Checks, JetBrains and AI tools fields).
   - New outside re-score after issue 42 (scores in SELF_REVIEW, column 2026-12-13 (b)). Opened issue 43: the team-specific label depends on the team's own circle (Cloud9 Lotus Shear lift 15.4 at 3.2 m, 3.4 at 8 m); owner chose the two-circle rule (lift 2 at the team's circle and at max(radius, 8 m): 56 of 123 stay), plus smaller fixes in a second commit. Sent to Air as the nineteenth prompt.
   - Issue 43 part 1 done in Air (two-circle rule, `ANALYSIS_VERSION` 37): on the 84 review team-maps team-specific setups 143 → 65 (79 now "rare at this exact spot"); Cloud9 Lotus Shear stays team-specific at 3.4× within 8 m, NRG Haven Viper at 6.1×. DEVPOST's second insight rewritten with both circles.
   - Issue 43 part 2 done in Air (`ANALYSIS_VERSION` 38): the board's empty state names each kind's bar; the source note says cast positions are interpolated; every team rate on the Operator, Attack and Utility views prints its count and 95% CI; Operator by-economy, holder, opening-kill and round-win rates and Attack site-win rates use the game-allowing interval; an unknown team or map is 404. No finding's numbers or rank changed. 306 pytest, 86 Vitest.
   - Issue 43 reviewed by Claude Code: 306 pytest, 86 Vitest, build and check pass; on the 83 review team-maps 56 of 123 team-specific setups stay, 67 become rare spots, 1 is promoted, no rate changed; the 404s and the new CI lines checked on the server and in a browser. Found issue 44 (open): a setup card's lift chip can use the 8 m circle while its rate bar prints the team-circle league (137 of 315 cards). Sent to Air as the twentieth prompt.
   - Opened issue 45 (design, the owner's choice of compact cards): at 1440x900 one finding card is fully visible at a time (cards 257-313 px in a 556 px list; 11 findings take 3,246 px), at 1280x800 also one. Sent to Air as the twenty-first prompt.
   - Pushed `ef66d2b..370e3f9` and updated the Devpost form on 2026-12-13 (still SUBMITTED): the description takes DEVPOST.md's changes for issues 43 and 44 (the two-circle label, the rewritten second insight, 306 pytest, 93 Vitest, thirty-five issues); additional info: JetBrains thirty-five issues, 41 commits, 306 pytest and 93 Vitest; Methodology step 3 now describes the area circle of at least 8 m, the rare-spot label and ranking by the smaller lift; AI tools thirty-five issues. Checked by refetching both edit pages: no stale count left.
   - Issue 44 reviewed by Claude Code: 306 pytest, 93 Vitest, build and check pass; in a browser all 79 Tendencies cards of Cloud9 and NRG checked, 53 with a multiple, none breaking the rule.
   - Issue 44 done in Air (frontend only, `ANALYSIS_VERSION` stays 38): on a setup card with two circles the rate bar prints both league rates with their radii ("league 4% within 3.2 m, 19% within 8 m"), its two ticks and aria-label say the same, and the lift chip names its circle ("Team-specific · 3.4× league within 8 m"). Checked on all 332 setup cards of the 84 review team-maps: every chip's multiple divides out of the card's rate and the printed league of the circle it names. 306 pytest, 93 Vitest.
   - Issue 45 reviewed by Claude Code: 306 pytest, 99 Vitest, build and check pass; 3 cards fully visible at 1280x800; at 1440x900 NRG 4 on every map, Cloud9 4 on Pearl and Corrode but 3 on Lotus, Haven and Icebox (64-71 character ledger lines wrap); 768 and 375 px clean. Opened issue 46 (that wrap, and Operator usage titles that repeat the big rate). Sent to Air as the twenty-second prompt.
   - Issue 45 done in Air (frontend only, `ANALYSIS_VERSION` stays 38): compact finding cards. Kicker with the confidence glyph; title with the big rate right-aligned; the bar beside the league text; one ledger line for k/n, what n counts and the 95% CI; the chip. The statement is visually hidden on the card (in the DOM and the button's name; in full in the Finding panel). From 1200 px the findings column is wider (37vw, 300-480 px), taking width the height-limited map left unused; a narrow map column leaves 40 px more for its wrapped legend and caption. Measured in Chrome on a local server: cards 134 px (148 when the ledger line wraps); Cloud9 Lotus and NRG Haven show 4 cards fully at 1440x900 and 3 at 1280x800; no horizontal overflow at 768 and 375 px. The floor plan at 1280x800 is 417x394 px, down from 460x434 with the old column widths (unchanged at 1440x900, 566x534). 306 pytest, 99 Vitest.
   - Outside re-score 2026-12-14 (scores in SELF_REVIEW): Stage 1 pass; Tech 8.5, Design 7, Impact 6.5, Idea 7, Presentation 8. Opened issues 47 ("rare"/"only" wording at 30-45% league shares, a 1.98 lift printed as 2.0×, counts missing on the map-standard sentence and the match sheet), 48 ("Vary it:" before notes that say there is little to vary), 49 (`last_n` and `since` not validated on every route) and 50 (Operator usage without a league comparison; owner's decision). Issues 47-49 sent to Air as the twenty-third prompt.
   - Issues 47-49 reviewed by Claude Code: 380 pytest, 113 Vitest, build and check pass; no rate, score or order changed on the 83 review team-maps; every setup league share carries its count and no setup text says rare or only; note kinds match their text; bad `last_n`/`since` are 422 on every route; match sheet checked in the browser. Opened issue 51 (the self-scout lead-in repeats the note's opening). Sent to Air as the twenty-fourth prompt, with the opening-duel league share and the forwardness percentile that print without counts.
   - The owner left issues 21 and 50 to Claude Code (2026-12-14). Issue 21 decided: no app screenshots in the public repository (data licence 3(a); the video and a judge-run local build cover it), and the video thumbnail is not embedded because it shows the pre-issue-47 "only 5%" wording. Issue 50 in scope: an Operator usage league baseline, difference test and counter, and a short per-map summary of what differs, without losing the four cards at 1440x900; sent to Air as the twenty-fifth prompt. Measured first: league defense Operator share runs from 14.0% (Sunset) to 33.9% (Breeze).
   - Issue 51 reviewed by Claude Code: 381 pytest, 116 Vitest, build and check pass; all 70 Cloud9 and NRG self-scout notes start with what an opponent would see; duel league shares carry k/n; match sheet and Finding panel checked in the browser.
   - Issue 50 part 2 done in Air (same version 42): `/api/findings` adds `summary`, up to three findings that differ from the league by a per-kind rule, with counts, or one empty line; shown at the top of the Evidence column so the board keeps its cards. Measured in Chrome: Cloud9 Lotus and NRG Haven 4 cards at 1440x900, 3 at 1280x800; no overflow at 768 and 375 px. 391 pytest, 122 Vitest.
   - Issue 50 part 1 done in Air (`ANALYSIS_VERSION` 42): Operator usage has a league baseline (same rule, other teams, same map and side), lift and a Newcombe difference; more/less/about as often, counter and self-scout kind follow that interval; the chip too. Score unchanged. Cloud9, Cloud9 GC and NRG: 11 findings, 1 more often, 10 about as often (Claude Code's recount; Air wrote 12). 387 pytest, 120 Vitest.
   - Issues 52 to 57 done in Air (twenty-sixth prompt, `ANALYSIS_VERSION` 43 once, one commit each): 52 one definition of "differs from the league", forwardness listed in the summary and drawn as the spawn-to-spawn axis (2 summaries change on 84 review team-maps, NRG Ascent's among them); 53 flank wording and the "will be detected" counter only for Trapwire, Trademark and Sonic Sensor, whose playvalorant.com descriptions say they reveal or detect (110 scouting findings reworded; Spycam and Turret unconfirmed, so neutral); 54 attack counters without "as their execute starts" (72 counters); 55 self-scout statements and the Attack and Operator views in the second person; 56 one map-standard rule (76 labels change to map-standard; no score or order change); 57 equal Attack site circles, singular Utility caption, 404 JSON for unknown `/api/` paths, a "+N maps" button on the chip row. Chrome on a local server: 4 cards at 1440x900 and 3 at 1280x800 on Cloud9 Lotus and Haven and NRG Ascent; no page overflow at 768 and 375 px. 420 pytest, 138 Vitest.
   - Issues 52 to 57 reviewed by Claude Code: 420 pytest, 138 Vitest, build and check pass. On the 83 review team-maps the same 417 findings have 0 rate, score or top-3 order changes (direct computation, and the API agrees). Wording recount: 69 labels to map-standard on 41 team-maps; 64 smoke and stall counters on 42; 55 flank counters; 34 flank statements; all 40 Cloud9 self-scout statements. Air counted 76 labels and 72 counters on 84 team-maps. Browser (Playwright): forwardness axis drawn, "Where you hit" with equal circles, the map chips' "+1 map" control, 4 cards at 1440x900 and 3 at 1280x800, no overflow at 768 and 375.
   - New outside re-score after issue 50 (column 2026-12-14 (b) in SELF_REVIEW: Tech 8.5, Design 7, Impact 6.5, Idea 7, Presentation 6.5). Opened issues 52 to 57 (summary against forwardness and its missing map layer; Arc Rose worded as a flank watch; uncounted timing in attack counters; self-scout still third person; two map-standard rules; Attack circle size, a plural, 404s for unknown API paths, chip overflow); sent to Air as the twenty-sixth prompt. Fixed stale counts in TECHNICAL_ARCHITECTURE. The demo video is being rebuilt from new Playwright captures once these land (narration and scene beats updated in `video/`, uncommitted; the ElevenLabs key file must be saved again first).
   - Issue 50 reviewed by Claude Code: 391 pytest, 122 Vitest, build and check pass; hand-counted league shares match the API; 0 rate, score or order changes on the 83 review team-maps (72 Operator usage findings: 59 about as often, 10 more, 3 less); 4 cards at 1440x900 and 3 at 1280x800 on eleven Cloud9 and NRG maps with the summary shown; match sheet and Evidence panel checked in the browser.
   - Issue 51 done in Air (`ANALYSIS_VERSION` 41): notes no longer open with "This is a tell:" / "Most teams do this:" (the kind's lead-in says it); they start "An opponent scouting you would see …". Opening-duel statement, counter and note give the league share's k/n; the forwardness note names how many teams its percentile is over. Cloud9 and NRG, all maps: 84 notes, none repeating its lead-in. 381 pytest, 116 Vitest.
   - Issue 49 done in Air (no analysis change): every route taking `last_n` uses `LastN` (1-200) and every route taking `since` uses `Since` (a real YYYY-MM-DD day), else 422; six new requests in `api.http`, checked with curl on the local server (not run in PyCharm's HTTP Client). 380 pytest, 113 Vitest.
   - Issue 48 done in Air (same `ANALYSIS_VERSION` 40): each finding has `self_scout_kind` (`tell_alternative`, `tell`, `map_standard`); the match sheet says "Vary it:" only for `tell_alternative` ("A tell:", "Little to read:" otherwise) and the Finding panel uses the same words. Cloud9 and NRG, all maps: 84 notes, 7/43/34. 329 pytest, 113 Vitest.
   - Issue 47 done in Air (`ANALYSIS_VERSION` 40): setup label sentences give this team's share and every league share with its count and never say rare/only; `spot_only` is worded "Spot, not area"; a lift under 2 that would print 2.0 prints two decimals rounded down (1.979 → 1.97×); the match sheet prints league shares with counts and the label chip. 325 pytest, 110 Vitest.
   - Issue 46 done in Air (`ANALYSIS_VERSION` 39): each finding has a short count label for the card (`rate_label_short`, one per kind in `findings.SHORT_LABEL`; the full `rate_label` stays in the aria-label, evidence panel and match sheet), and Operator usage titles no longer carry the rate ("Operator on defense"). Worst case "999/999 <label> · 95% CI 99.5%–>99.9%" is at most 62 characters for every kind (tested); on the local store's 2,580 findings (542 team-maps) no card line is over 62 characters (769 were), the longest 54. 315 pytest, 103 Vitest. Reviewed by Claude Code in the browser: 4 cards at 1440x900 and 3 at 1280x800 on every Cloud9 and NRG map with 4 or more findings, no ledger line wraps, 768 and 375 px clean; no rate, score or order changed on the 83 review team-maps.
   - Opened issue 42 (match sheet): pins keyed by a finding id that 16 ids share across team-maps, so pinning one map's Operator finding unpins another's; pins are frozen copies that keep printing pre-issue-41 numbers; no error boundary. Checked in a browser first. Sent to Air as the eighteenth prompt.

   After the analysis changes, bump `ANALYSIS_VERSION` in `sightline/api/cache.py`.
2. Keep recording each Air session in `docs/JETBRAINS.md` and `docs/air/PROMPTS.md`, and each statistical bug caught by review in `AI_SHOWCASE.md`.
3. ~~Demo video script and Devpost text~~ drafted 2026-12-12 in `docs/submission/`. The video itself was built on 2026-12-12 from [`video/`](video/): captures of the real app, ElevenLabs voice (Eric, `eleven_v3`) and Eleven Music, composed in Remotion, 2:40. The captures, audio and MP4 are git-ignored because they show GRID-derived numbers or are generated media; rebuild them with `npm run capture`, `python scripts/tts.py <key file>`, `python scripts/music.py <key file>`, `node scripts/timeline.mjs` and `npm run render` in `video/` (the store must be built and `sightline serve` running). The owner published it on YouTube on 2026-12-12: https://youtu.be/fitLjOuJ5JU. It was re-recorded on 2026-12-14 after issues 52 to 57 (2:55, `ANALYSIS_VERSION` 43) and published again: https://youtu.be/VdsZnRQ_pV8. The 2026-12-25 recording (https://youtu.be/QQXRTPBlXHw) replaced it in the README and `DEVPOST.md`.
4. ~~Publish the repository and submit~~ done: public since 2026-12-12 (GitHub detects the MIT licence), submitted on 2026-12-25.
5. ~~Re-score the table at the top of `docs/judging/SELF_REVIEW.md`~~ done, last on 2026-12-14.

**Clean-install test, 2026-12-12.** A fresh clone from GitHub, installed by the README on Windows (Python 3.14.0, Node 24, 8 cores), with `STL_DATA_DIR` pointing at the official data checkout (made with the README's sparse command):
- pip, `npm ci` and the web build passed; 143 tests passed in the clone.
- `sightline build`: 856 series in 566 s, 2.3 GB, every store invariant OK; the app showed the same numbers as the main store (NRG Haven Toxic Screen 30/41, league 6/1458).
- Found and fixed in `3af04e2`: `sightline warm` crashed on the `Query(...)` defaults; the README had no step to clone Sightline and named the folder `cloud9-hackathon`; build time and disk figures were stale.
- Not tested: macOS or Linux, and the data download itself (the existing checkout was used).

## Rules that must not be broken

- Never commit GRID data or anything derived from it (`.zst`, `.jsonl`, `.sqlite`, `.cache/`). Run `python -m sightline check` before every commit.
- Never invent data, and never present synthetic data as real.
- Never claim a tool, test or result that did not happen.
- The hackathon data is for the hackathon only: no commercial use, no public hosting of derived data.

## Machine notes

- The local store is `.cache/sightline.sqlite`, built from the sibling folder `../stl-hackathon-2026-grid-starter/`.
  - It holds 856 series and 42,556 rounds.
  - Rebuild with `python -m sightline build`.
- Serve with `.venv\Scripts\python -m sightline serve`, then open http://127.0.0.1:8765. The port is free now.
- Frontend: `cd web && npm run build`, which produces `web/dist`, served by the API.
- `curl` to 127.0.0.1 needs `--noproxy '*'` on this machine.
