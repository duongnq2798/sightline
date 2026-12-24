Sightline was developed in PyCharm 2026.3 and with the Claude Agent in JetBrains Air, running inside PyCharm. The evidence is in the repository:
- Session log with dates, commits and screenshots: https://github.com/duongnq2798/sightline/blob/main/docs/JETBRAINS.md
- Every prompt given to Air, word for word: https://github.com/duongnq2798/sightline/blob/main/docs/air/PROMPTS.md
- 55 commits carry the line "Made with Claude Agent in JetBrains Air (PyCharm)".

PYCHARM 2026.3
- Interpreter and project set-up.
- Shared run configurations for serve, tests, check and cache warm-up, committed in .idea/runConfigurations/, so anyone who opens the project in PyCharm can run it with one click.
- The test runner with coverage. It first showed how thin the analysis tests were (10-22% on the analysis modules) and set the target for the test work Air then did. After it: 94% line coverage (measured 2026-12-14). Today there are 433 pytest tests and 139 Vitest tests on the frontend.
- The HTTP Client. api.http calls every API route and checks each answer's shape and rules, such as k never above n and the rate inside its interval.

JETBRAINS AIR (Claude Agent, inside PyCharm)
Air fixed forty-eight issues found by the project's own skeptical reviews, each in its own commit or two made from Air:
- Statistics: site leans tested against chance and the league instead of zero; intervals that allow for rounds of one game being alike; corrections for testing many sites and areas; exact interval ends printed by one rule in Python and the app.
- League comparison: one circle rule for the team and the league; baselines that count every valid game; a second, wider circle for the team-specific label; Operator use compared with other teams.
- Maps: the right orientation (every map had been drawn mirrored), site letters and place names, real spawn positions, floor plans that include both spawns.
- Findings: counters and self-scout notes that claim only what the data shows; a new opening-duel finding; a short summary of what differs from the league.
- App and API: last 10 and last 20 games in every view; finding cards compact enough to show four at once; match-sheet pins that refresh when the analysis changes; bad input answered 404 or 422 instead of an empty result.
- Tests for the API and the first frontend tests.

HOW WE WORKED
A reviewer looked for claims the data did not support. Each problem became a written issue. Air got the issue as a prompt, fixed it, ran the tests, the web build and the project check, and committed. Then the commit was reviewed outside the IDE and its numbers were counted again on the real database. Some reviews found that the fix, or the request itself, was wrong; those are written down too.

TO BE TRANSPARENT
Most of the original pipeline, analysis and app was written before that with Claude Code in the Claude desktop app. docs/JETBRAINS.md records which work was done where. Junie was not used.
