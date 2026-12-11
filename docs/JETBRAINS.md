# JetBrains usage

**Status (2026-12-12): PyCharm in use; Air not used yet.** Before 2026-12-12 nothing in this repository was produced in a JetBrains tool. The shared run configurations in `.idea/runConfigurations/` and `AGENTS.md` were written outside the IDE, to prepare the project for it. This file records what actually happened, with evidence, and never claims usage that did not happen.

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
- Air is bundled with this PyCharm, and its agent list offers Claude (Terminal: "CLI available"), Junie, Codex and GitHub Copilot. No Air session has run yet.

## Setup

1. Install the **JetBrains Toolbox App** from jetbrains.com/toolbox-app, then install **PyCharm** from it. Since 2025.1 PyCharm is one product: the core features are free, and Pro features need a subscription (the hackathon's JetBrains codes arrive by email within 5 business days of registering).
2. Open `cloud9-hackathon/` as the project and choose *Trust Project*. Set the interpreter to the existing `.venv` (*Settings → Python → Interpreter → Add Interpreter → Add Local Interpreter → Select existing → `.venv\Scripts\python.exe`*).
3. The shared run configurations load with the project (`.idea/runConfigurations/`): `Sightline: serve`, `Sightline: tests`, `Sightline: check`, `Sightline: warm cache`.
4. Install **JetBrains Air**: from *Settings → Plugins → Marketplace* (search "Air"), or bundled in the 2026.3 EAP builds. Air runs coding agents (Junie, Codex, Claude Agent) inside the IDE. Per JetBrains' docs, Claude Agent's chat view needs a JetBrains AI subscription, while its terminal interface can use a Claude subscription. Agents read `AGENTS.md` at the repository root.

## Planned work in the IDE

The verified open issues in [docs/judging/SELF_REVIEW.md](judging/SELF_REVIEW.md), done as real IDE and Air work:

| Work | IDE feature it uses |
|---|---|
| Reclassify thrown utility (issue 3) | Find usages of `classify` across Python and TypeScript |
| Site preference against chance; timing per economy (issue 4) | Air agent task with tests |
| Tests for setups, attack, Operator and findings (issue 8) | Test runner, coverage |
| Last-N-games filter in the UI (issue 9) | Air agent task across `sightline/api` and `web/src` |
| Store inspection while verifying the fixes | Database tool window on `.cache/sightline.sqlite`, read-only |

## Evidence to keep

- Commits made from the IDE (author and message), linked here.
- Screenshots of the run configurations, the profiler result and the Air session.
- `.idea/` project files that are safe to share (run configurations), committed; personal files stay ignored (`workspace.xml` and others are in `.gitignore`).
