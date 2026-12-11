# Handoff: where the work stands

Last updated 2026-12-12. Read this first when picking the project up in a new session or with a new account. Then read `AGENTS.md` (the rules) and `docs/judging/SELF_REVIEW.md` (the open issues).

## The project

- **Event:** Cloud9 × JetBrains "Sky's The Limit" Hackathon 2026. Solo entry in Category 1, VALORANT.
- **Deadline:** 2027-01-13 02:00 (GMT+7).
- **Product:** Sightline turns the official GRID VALORANT data into opponent tendencies with evidence.
  - Every rate comes with its count and a Wilson interval.
  - There is no language model in the analysis path.
- **The owner's goal:** win, and also have real users after the contest. The own-GRID-data path (`docs/OWN_DATA.md`) is what lets teams keep using it.
- **The owner's decision on how to work:** do whatever gives the best chance to win. The owner writes in Vietnamese; reply in Vietnamese.

## Done (all committed on `main`, nothing pushed)

| Commit | What |
|---|---|
| `f9188a3` | Sightline: ingest, analysis, API, React app, docs |
| `f5aeb05` | Feed-parser tests on synthetic feeds; fixes for replayed rounds and benched players |
| `bb7b887` | Build from your own GRID files (`build --feeds`); configurable home team |
| `2fb8a0d` | Independent judge self-review (`docs/judging/SELF_REVIEW.md`); 1024 px layout fix; doc corrections |
| `11ce243` | PyCharm run configurations (`.idea/runConfigurations/`), `AGENTS.md`, `docs/JETBRAINS.md` setup |

**State at the last check:**
- 63 tests passing.
- `python -m sightline check` reports OK.
- The UI was checked at 1440, 1280, 1024, 768 and 375 px.

## JetBrains (Stage 1 depends on this)

- The hackathon's JetBrains codes were redeemed on 2026-12-11 on the owner's JetBrains account: **All Products Pack** and **JetBrains AI Ultimate**, both active.
  - The first billing date shown is 2027-02-11. No payment method is on file, so nothing renews unless the owner adds one.
  - The codes themselves are never written in the repo or in memory.
- The Toolbox installer was downloaded, and its checksum and JetBrains signature were verified: `C:\Users\eric\Downloads\jetbrains-toolbox-3.10.0.90010.exe`.
- **Next, done by the owner:**
  1. Install Toolbox, then install PyCharm from it.
  2. Open this folder and set the interpreter to `.venv\Scripts\python.exe`.
  3. Run `Sightline: tests` (expect 63 passed).
  4. Install the Air plugin.
- `docs/JETBRAINS.md` still says **"not used yet"**. Change it only with real evidence: screenshots, commits made from the IDE, Air sessions. Never claim usage that did not happen.

## 2026-12-12 session

- The project is open in PyCharm 2026.3 with the `.venv` interpreter. `Sightline: check` (OK) and `Sightline: tests` (63 passed at the time) were run from the IDE's run configurations.
- The IDE is on the 29-day PyCharm Pro **trial**, which ends before the deadline. Activate it with the JetBrains account that holds the All Products Pack (*Activate PyCharm Pro → Log in*).
- Air is bundled. Claude Terminal shows "CLI available"; Claude Chat is not installed and needs the owner to accept its terms.
- Issues 2 and 6 were fixed and committed (`b119dab`). The code was written by Claude Code in the Claude desktop app, not in Air. 69 tests pass, the web build passes and `ANALYSIS_VERSION` is 4.
- PyCharm's test runner with coverage gave 69 passed. The analysis modules are 10–33% covered, which is the target of issue 8. The log and a screenshot are in `docs/JETBRAINS.md`.
- Air needs typed prompts, which computer use cannot do in an IDE (it is click-only there). The owner pastes the prompts from `docs/air/PROMPTS.md` into Agents → Claude → Terminal.

## Next work, in order

1. **Fix the statistical issues** in `docs/judging/SELF_REVIEW.md`, *inside PyCharm / Air*, so the JetBrains usage is real:
   - ~~Issue 2~~ done 2026-12-12 (one circle rule, `setups.in_circle`).
   - **Issue 3:** Razorvine, Nanoswarm and Barrier Mesh are thrown, not placed (`sightline/catalog/abilities.py`).
   - **Issue 4:** compare site preference with chance; time plants per economy; drop the "all" bucket (`findings.py`, `attack.py`).
   - **Issue 5:** state the denominator in the early-Operator finding; remove the rotation claim.
   - ~~Issue 6~~ done 2026-12-12 (Newcombe interval, hidden below 10 rounds).
   - **Issue 7:** compute the Operator forwardness percentile against per-team medians.
   - **Issue 8:** add tests for setups, attack, Operator and findings.
   - **Issue 9:** add a last-N-games filter. **Issue 14:** fix the cap on evidence lists.

   After the analysis changes, bump `ANALYSIS_VERSION` in `sightline/api/cache.py`.
2. Record the IDE work in `docs/JETBRAINS.md`, and add the statistical bugs as AI mistakes caught by review in `AI_SHOWCASE.md`.
3. Write the 3-minute demo video script. Lead with the evidence chain; the strongest example is Xeppaa's Shear on Lotus, 48/79 (61%) against 3.7% for the league, lift 16.5 under the fixed circle rule.
4. Devpost text. Push to GitHub and submit on Devpost **only when the owner asks**.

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
