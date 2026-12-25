# Devpost submission

The live page: https://devpost.com/software/sightline-qmj4f5. This file says what is in each field; the long texts are in [`devpost/`](devpost/), one file per field, exactly as pasted. Change the file first, then the form.

Numbers were read from the built store (`ANALYSIS_VERSION` 44, 2026-12-25). Coverage was measured on 2026-12-14; the test counts are from 2026-12-25. Read them again if the store is rebuilt.

## Project overview

| Field | Value |
|---|---|
| Project name | Sightline |
| Tagline | What a VALORANT team repeats, counted from official GRID data, with the rounds to prove it. |

## Project details

| Field | Value |
|---|---|
| About the project | [devpost/story.md](devpost/story.md): the important links come first |
| Built with | python, fastapi, uvicorn, pydantic, sqlite, numpy, scipy, scikit-learn, orjson, react, typescript, vite, svg, pytest, vitest, grid, valorant, pycharm, jetbrains-air, claude, claude-code, remotion, playwright, elevenlabs |
| Try it out | the repository and the demo video. Devpost labels every GitHub link "GitHub Repo", so the other links are in the first block of the story |
| Thumbnail | [devpost/cover.html](devpost/cover.html), rendered with `python docs/submission/devpost/cover.py <out.png>`. It names the video, so render it again when the video changes |
| Image gallery | the eight diagrams from [`docs/diagrams`](../diagrams), made with `build_diagrams.py --gallery <folder>` |
| Video | https://youtu.be/QQXRTPBlXHw (2:55) |

No app screenshots: the data licence does not allow publishing data derived from GRID's, so the page shows diagrams and the video.

## Additional info (for judges)

| Field | Value |
|---|---|
| Upload a file | the judge guide (PDF): story, user guide, architecture, API and method in one document, built with `python docs/submission/devpost/build_guide.py <out folder>` |
| Submitter type, category | Individual; Category 1 (VAL/GC) |
| New or existing | New |
| If it existed before | [devpost/existed-before.md](devpost/existed-before.md) |
| Code repository | https://github.com/duongnq2798/sightline |
| Working demo | https://github.com/duongnq2798/sightline#run-it-locally |
| Testing instructions | [devpost/testing.md](devpost/testing.md) |
| Main technology requirement | [devpost/jetbrains.md](devpost/jetbrains.md) |
| JetBrains tools | PyCharm, JetBrains Air. Junie: no |
| Methodology write-up | [devpost/methodology.md](devpost/methodology.md) |
| Bonus prize URL | https://github.com/duongnq2798/sightline/blob/main/AI_SHOWCASE.md |
| AI tools | [devpost/ai-tools.md](devpost/ai-tools.md) |

On the public page, "Describe your contribution": [devpost/contribution.md](devpost/contribution.md).
