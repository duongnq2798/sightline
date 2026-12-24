The full story, including seventeen mistakes the AI made and how each was caught: https://github.com/duongnq2798/sightline/blob/main/AI_SHOWCASE.md

- Claude Code (Anthropic), in the Claude desktop app: wrote most of the ingest pipeline, analysis, API, React app and tests under the owner's direction; ran independent skeptical reviews of the project; reviewed each Air commit against the real database; wrote the documentation, and the script that draws the diagrams.
- Claude Agent in JetBrains Air (inside PyCharm): fixed forty-eight issues from those reviews, each in its own commit or two. The prompts are in docs/air/PROMPTS.md, word for word.
- ElevenLabs: the AI voice (Eric, eleven_v3) and the Eleven Music instrumental in the demo video.

What the owner decided: the category, the trust rules (no invented data, an interval on every rate, limits shown in the app), and what to publish.

There is no AI in the product's analysis: every finding is a template filled with counted rounds, so a coach can open the rounds behind a finding and check them. The "Help improve Claude" setting was turned off, as the data licence requires for AI tools.
