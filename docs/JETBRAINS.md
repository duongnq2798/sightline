# JetBrains usage

**Status (2026-12-10): not used yet.** Nothing in this repository was produced in a JetBrains tool so far. This file records the plan, and will record what actually happens, with evidence. It must never claim usage that did not happen.

## Setup

1. Install **PyCharm** (or IntelliJ IDEA Ultimate with the Python plugin) through the JetBrains Toolbox App. The hackathon's JetBrains codes arrive by email within 5 business days of registering.
2. In the IDE, install **JetBrains Air** from *Settings → Plugins → Marketplace* (or open it from the AI tool window if it is bundled). Air can run Junie, Codex or Claude Agent inside the IDE.
3. Open `cloud9-hackathon/` as the project. Set the interpreter to `.venv` (*Settings → Python Interpreter → Add → Existing*).
4. Add run configurations: `sightline serve` (module `sightline`, parameters `serve`), `pytest` (target `tests`), and an npm configuration for `web/` (`build`).

## Planned work in the IDE

Each item is real remaining work, chosen so the IDE's strengths show:

| Work | Why in the IDE |
|---|---|
| Feed-parser tests with hand-written synthetic fixtures | Test runner with coverage; debugger on the parser state machine |
| Profiling the cold findings path (3–8 s) | Built-in profiler on `get_findings` |
| Database inspection of the store | Database tool window on `.cache/sightline.sqlite` (read-only) |
| Refactors across `sightline/analysis` | Safe rename and find-usages across Python and TypeScript |
| An Air agent task: add a "last N games" filter to the UI | Shows the agent working inside the project, reviewed in the IDE diff viewer |

## Evidence to keep

- Commits made from the IDE (author and message), linked here.
- Screenshots of the run configurations, the profiler result and the Air session.
- `.idea/` project files that are safe to share (run configurations), committed; personal files stay ignored (`workspace.xml` and others are in `.gitignore`).
