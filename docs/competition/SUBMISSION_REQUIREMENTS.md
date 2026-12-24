# Submission Requirements (2026 edition). Checklist

Deadline: **2027-01-12 11:00 PT / 2027-01-13 02:00 Vietnam time**. Submitted on Devpost (https://devpost.com/software/sightline-qmj4f5); it can be edited until then.

| # | Requirement | Plan | Done |
|---|---|---|---|
| 1 | Public repo on GitHub, GitLab or Bitbucket with all source, assets and run instructions | github.com/duongnq2798/sightline, public since 2026-12-12; README install steps tested from a clean clone | ☑ |
| 2 | OSI license file at the repo root, detected in the GitHub "About" section | MIT `LICENSE`, detected by GitHub as MIT | ☑ |
| 3 | `.idea` / `.junie` / `.air` committed (encouraged) | Commit `.idea` (no workspace secrets). Done: `.idea/runConfigurations/` is tracked; no `.junie` folder exists, because Junie was not used | ☑ |
| 4 | Working project: a demo link if it is a website, otherwise a judge-accessible build | One-command local build against the official data repo (see COMPETITION_VERIFICATION, open point) | ☑ |
| 5 | Text description: features, functionality, **which JetBrains tools and what each did** | Devpost text (`docs/submission/devpost/`) + `docs/JETBRAINS.md` | ☑ |
| 6 | Methodology write-up: approach and how it solves the category problem | `docs/judging/ANALYTICAL_METHODOLOGY.md` and `docs/judging/DATA_METHODOLOGY.md` | ☑ |
| 7 | Demo video under 3 minutes, public on YouTube, showing the product working; no third-party music or trademarks without permission | https://youtu.be/VdsZnRQ_pV8 (2:55): the real app, English AI narration, generated music | ☑ |
| 8 | Choose one category | Category 1 (VAL/GC) | ☑ |
| 9 | English materials | All in English | ☑ |
| 10 | Bonus (optional): URL to an AI workflow story | `AI_SHOWCASE.md` in the repo | ☑ |
| 11 | No GRID data or derived extracts in the repo | `.gitignore` plus `python -m sightline check`, run by hand before every commit (no git hook) | ☑ |
| 12 | Riot IP: no Riot artwork or assets presented as our own | Maps are drawn from position data, not from Riot minimap images; disclaimer included | ☑ |

## Category 1 judge requirements

- Must show **at least one useful, data-backed tactical insight for Cloud9**, with supporting evidence
  (sample size, rounds analysed).
- Insights should be derived **visually**, not through a chatbot.
- Example forms: "Opponent A uses Sentinel utility at (X, Y) on Map B in 60% of rounds" and
  "Team C's Operator player holds aggressive angles at D 80% of the time between 0 and 20 s."
- Next level: **anti-strat suggestions** for Cloud9 and **self-scouting** of Cloud9.
