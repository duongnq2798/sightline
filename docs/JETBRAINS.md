# JetBrains usage

**Status (2026-12-10): not used yet.** Nothing in this repository was produced in a JetBrains tool so far. The shared run configurations in `.idea/runConfigurations/` and `AGENTS.md` were written outside the IDE, to prepare the project for it. This file records the plan, and will record what actually happens, with evidence. It must never claim usage that did not happen.

## Setup

1. Install the **JetBrains Toolbox App** from jetbrains.com/toolbox-app, then install **PyCharm** from it. Since 2025.1 PyCharm is one product: the core features are free, and Pro features need a subscription (the hackathon's JetBrains codes arrive by email within 5 business days of registering).
2. Open `cloud9-hackathon/` as the project and choose *Trust Project*. Set the interpreter to the existing `.venv` (*Settings → Python → Interpreter → Add Interpreter → Add Local Interpreter → Select existing → `.venv\Scripts\python.exe`*).
3. The shared run configurations load with the project (`.idea/runConfigurations/`): `Sightline: serve`, `Sightline: tests`, `Sightline: check`, `Sightline: warm cache`.
4. Install **JetBrains Air**: from *Settings → Plugins → Marketplace* (search "Air"), or bundled in the 2026.3 EAP builds. Air runs coding agents (Junie, Codex, Claude Agent) inside the IDE. Per JetBrains' docs, Claude Agent's chat view needs a JetBrains AI subscription, while its terminal interface can use a Claude subscription. Agents read `AGENTS.md` at the repository root.

## Planned work in the IDE

The verified open issues in [docs/judging/SELF_REVIEW.md](judging/SELF_REVIEW.md), done as real IDE and Air work:

| Work | IDE feature it uses |
|---|---|
| One circle rule for team and league in setup lift (issue 2) | Air agent task, reviewed in the diff viewer; debugger on `detect_setups` |
| Reclassify thrown utility (issue 3) | Find usages of `classify` across Python and TypeScript |
| Site preference against chance; timing per economy (issue 4) | Air agent task with tests |
| Newcombe interval for the win-rate difference (issue 6) | Test runner with coverage on `stats.py` |
| Tests for setups, attack, Operator and findings (issue 8) | Test runner, coverage |
| Last-N-games filter in the UI (issue 9) | Air agent task across `sightline/api` and `web/src` |
| Store inspection while verifying the fixes | Database tool window on `.cache/sightline.sqlite`, read-only |

## Evidence to keep

- Commits made from the IDE (author and message), linked here.
- Screenshots of the run configurations, the profiler result and the Air session.
- `.idea/` project files that are safe to share (run configurations), committed; personal files stay ignored (`workspace.xml` and others are in `.gitignore`).
