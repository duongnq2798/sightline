## Start here

- 🎬 **Demo video (2:55):** [youtu.be/VdsZnRQ_pV8](https://youtu.be/VdsZnRQ_pV8)
- 💻 **Source code (MIT):** [github.com/duongnq2798/sightline](https://github.com/duongnq2798/sightline)
- ▶️ **Run it on your machine:** [four steps, about 20 minutes](https://github.com/duongnq2798/sightline#run-it-locally)
- 📘 **User guide:** [how a coach uses it](https://github.com/duongnq2798/sightline/blob/main/docs/USER_GUIDE.md)
- 🧭 **Architecture:** [diagrams, modules, decisions](https://github.com/duongnq2798/sightline/blob/main/docs/ARCHITECTURE.md) · [API](https://github.com/duongnq2798/sightline/blob/main/docs/API.md)
- 📐 **Method:** [the statistics](https://github.com/duongnq2798/sightline/blob/main/docs/judging/ANALYTICAL_METHODOLOGY.md) · [the data](https://github.com/duongnq2798/sightline/blob/main/docs/judging/DATA_METHODOLOGY.md) · [known limitations](https://github.com/duongnq2798/sightline/blob/main/docs/judging/KNOWN_LIMITATIONS.md)
- 🤖 **AI workflow story (bonus):** [AI_SHOWCASE.md](https://github.com/duongnq2798/sightline/blob/main/AI_SHOWCASE.md) · [JetBrains session log](https://github.com/duongnq2798/sightline/blob/main/docs/JETBRAINS.md) · [every Air prompt, word for word](https://github.com/duongnq2798/sightline/blob/main/docs/air/PROMPTS.md)

There is no hosted version on purpose: the GRID data licence does not allow publishing the data or anything derived from it. The video shows the real app on the official data, and the README builds the same thing on your computer.

![Sightline: what a VALORANT team repeats, counted, with the rounds to prove it](https://raw.githubusercontent.com/duongnq2798/sightline/main/docs/diagrams/png/hero.png)

**In one paragraph.** Sightline helps VALORANT coaches prepare for an opponent. Pick a team and a map, and it lists what that team repeats: the utility they place from the same spot, where their Operator (the sniper rifle) fights, which site they hit on each kind of buy. Every habit comes with its count, a 95% interval and the rounds it was counted from, which open as a replay. Most also say how often other teams do the same, and suggest an answer. Pin the ones that matter and print a short sheet for the players.

## Inspiration

Scouting an opponent means watching hours of VOD to answer a few questions:

- Where does their Viper wall from?
- Where does their Operator fight early?
- Which site do they hit on a full buy?

The answers are already in the match data, but nobody can count 40,000 rounds by hand. And a hunch from three VODs does not say whether a habit is *theirs* or simply how everyone plays the map. I wanted a tool that does the counting, shows its work, and never claims more than the data shows.

## Who it helps

- **The coach or analyst before a match.** They get the habits worth preparing for, in order, with the ones every team shares marked and moved down.
- **The players.** They get a short sheet: for each habit a small map, the call, and the count behind it.
- **The team's own review.** The same analysis turned on Cloud9 shows what an opponent could learn from its games.
- **Any team with GRID access.** Sightline builds from a folder of that team's own files, so it is not tied to this event's data. GRID's standard files have no aim direction, so without the ability supplement, repeated smokes, walls and flashes are listed but not ranked.

No professional coach has tested it yet. That is the first thing I want to do after the hackathon.

## Two insights for Cloud9

"Other teams" below means every other team in the data on the same map and side: VCT Americas 2025, Masters Toronto 2025, and Game Changers 2025 and 2026 (84% of the games). In this release Cloud9 and NRG have only 2025 games, so both insights describe 2025. With current GRID files, the same steps give current ones.

**1. Preparing for NRG**, the team Cloud9 met most often in this data (8 games).

![How to read a finding: NRG's Toxic Screen from A Sewer on Haven, 30 of 41 rounds against 12% for other teams](https://raw.githubusercontent.com/duongnq2798/sightline/main/docs/diagrams/png/finding-anatomy.png)

- On Haven defense, s0m's Viper sets Toxic Screen from the same spot, 14 m from B site (the nearest callout is A Sewer), with near-identical aim, in **30 of 41 rounds** on Viper. That is 73%, and plausibly anywhere from 44% to 90% with this few games (the 95% interval).
- The interval is wide because the habit comes and goes by game: newest first, 10/11, 11/12, 9/13 and 0/5 rounds. Viper was in 4 of NRG's 7 Haven games, 26 July to 29 August 2025; the latest was against Cloud9.
- Other teams' Vipers do that in **66 of 1,458** comparable rounds (4.5%) at that spot, and in 176 of 1,458 (12%) anywhere within 8 m.
- NRG won 19 of the 30 rounds with it and 9 of the 11 without. The interval of that difference, −44 to +20 points, includes zero, so the data does not show that the wall helps or hurts them.
- **What to do with it:** it is cast before the barriers drop, so nobody can contest it. Plan the opening for the sightline along that aim line to be cut. The data shows where the screen is cast from and the aim, not where it lands, and the app says so.
- **See it in the app:** [the finding at 0:32](https://youtu.be/VdsZnRQ_pV8?t=32) and [one of its rounds replayed at 1:02](https://youtu.be/VdsZnRQ_pV8?t=62).

**2. Self-scout: Cloud9 on Lotus attack.**

- Xeppaa sets Shear on Vyse by the attacker spawn in **50 of 79 rounds** on Vyse, across all 7 of those games (63%). Vyse was in 7 of Cloud9's 13 Lotus games, played January to August 2025.
- Other teams' Vyses set it within the same 3.2 m in **148 of 3,601** comparable rounds (4.1%), and anywhere within 8 m in **673 of 3,601** (18.7%). The area is used by others too; Cloud9's exact, repeated spot is what stands out, at 3.4 times the league's area rate.
- **Why it matters:** an opponent scouting Cloud9 would see it. NRG sets Shear around the same spawn too (47 of 117 rounds), but its casts spread over 13.5 m, where the league does the same in 45% of rounds, so NRG's card reads *map-standard*: little to learn from it.
- **See it in the app:** [self-scout at 1:47](https://youtu.be/VdsZnRQ_pV8?t=107).

## What it does

![User flow: pick a team, pick map and games, read what they repeat, open one habit, watch the round, pin it, print the match sheet](https://raw.githubusercontent.com/duongnq2798/sightline/main/docs/diagrams/png/user-flow.png)

**How the category's questions are answered**

| Category 1 asks for | In Sightline |
|---|---|
| Repeated utility placement | **Utility**: every spot an ability is cast from again and again, with timing, aim and counts |
| Operator behaviour | **Operator**: holders, buys, positions through the round, how far forward against other teams |
| Dynamic filtering | Team, map, side, utility type, and all games, the last 10 or the last 20 |
| Evidence and sample size | Count, 95% interval and a list of rounds on every finding; the league rate wherever other teams can be compared |
| Anti-strat suggestions | A counter on every utility, attack and duel finding, and on Operator use when it differs from the league; a printable match sheet |
| Self-scouting | Pick Cloud9: the same findings, worded as what an opponent could read |

**Each part**

- **Tendencies.** Ranked findings. Each one is a sentence filled with counted rounds, a 95% interval that allows for rounds of one game being alike, the rate other teams show in comparable rounds, and, where there is something to act on, a suggested counter. Beside the board, up to three lines name what most clearly differs from the league on that map.
- **Utility.** Repeated setups found by clustering every cast of an ability, with timing, how alike the aim is, and the round-win difference with and without the setup. That difference is stated as correlation, has a Newcombe interval, and is hidden below 10 rounds on either side.
- **Operator.** Who holds it, on which buys, and where it fights in the first 20 seconds. How often a team buys it is compared with other teams' rounds on the same map and side, and called more or less often only when the 95% interval of the difference excludes zero (Cloud9's Haven defense: 30 of 80 rounds against 24% of other teams'). Its median position is ranked against the medians of the other teams.
- **Attack.** Plant sites for each economy (pistol, eco, half buy, full buy). A site lean is called only when its lower bound, corrected for every economy-site cell tested, beats both chance and the league's share in that economy.
- **Opening duels.** Where a team's first duel of the round happens, shown only when an area is well above other teams' rate after a correction for every area tested (Cloud9's Lotus defense at A Top: 11 of 134 rounds against 2.4% of other teams', won 6 of the 11). It is labelled a minority of rounds, not a habit.
- **Round replay.** Any listed round replays from the recorded casts, kills, plants and positions.
- **Match sheet.** Pinned findings become a short printable sheet for the players. Each pin is refreshed when the analysis changes, so the sheet never prints numbers the current analysis no longer gives.
- **Self-scout.** Findings addressed to the team ("Your opening duel is at A Top … You won 6 of those 11"), each with a note on what an opponent would see. For utility setups the note also names a counted alternative, or says plainly that none clears the bar.

**Three labels carry the comparison**

- *Team-specific*: at least twice the league rate, both at the exact spot and within at least 8 m of it.
- *Spot, not area*: twice the league at the exact spot, but not in the area around it.
- *Map-standard*: other teams do it about as often. Ranked down.

## How I built it

![System architecture: official match files are read once into a local SQLite store; the analysis engine reads it and a local API serves the browser app](https://raw.githubusercontent.com/duongnq2798/sightline/main/docs/diagrams/png/system-architecture.png)

- **Ingest (Python 3.14).** A streaming parser reads the GRID series in parallel. It sets each round's clock to the end of the buy phase, attaches every cast's position and aim from the ability supplement by event ID (99.6% of casts have one), and writes a local SQLite store: 856 series, 2,081 games, 42,556 rounds, 1,403,552 ability casts, 297,572 kills, January 2025 to September 2026. The 98 games GRID marks as rolled back or invalid are stored but never analysed, so the app works on 817 series, 1,983 games and 40,595 rounds, and its top line says so.
- **Analysis (NumPy, SciPy, scikit-learn).** DBSCAN clusters casts, Operator positions and spike plants. A team's rates carry a Wilson interval at an *effective* number of rounds: the rounds divided by how much more the rate varies over games than independent rounds would. A habit that swings from game to game gets a wider interval. League baselines count other teams with exactly the same circle rule as the scouted team.
- **No language model in the analysis.** Findings are fixed templates filled by counts. If a sentence says 30 of 41, it was counted.
- **API (FastAPI).** Eleven read-only routes with checked inputs, and a result cache tied to the database build and the analysis version, so a changed method never serves an old answer.
- **App (React, TypeScript, Vite).** No UI kit or chart library. The floor plans are drawn from recorded positions rather than Riot artwork. Each repeated setup is drawn as its cast spot and aim ray, the "sightline" the product is named after.

![How a repeated setup becomes a ranked finding: grouped by spot, kept only when frequent and seen in at least three games, compared with other teams, labelled and weighted](https://raw.githubusercontent.com/duongnq2798/sightline/main/docs/diagrams/png/finding-rules.png)

**What happens to one recorded cast**

![Data flow: from a line in a GRID feed to a finding on the map](https://raw.githubusercontent.com/duongnq2798/sightline/main/docs/diagrams/png/data-flow.png)

**Tests**

- 433 pytest tests on synthetic feeds and stores. Line coverage of `sightline/` was 94% when last measured (14 December), 87–100% of each analysis module and 98% of the API.
- 142 Vitest tests on the frontend: number formatting, the rate bar, a check that every multiple on a card divides out of the rates the card prints, and the rules for pins and the match sheet.
- Nine invariants on the real database, such as at most ten players in a round and no cast stored twice.
- A check that fails if any licensed data file is tracked by Git.

## JetBrains tools and what each did

**PyCharm 2026.3**

- Interpreter and project set-up.
- Shared run configurations for serve, tests, check and cache warm-up, committed in `.idea/runConfigurations/`.
- The test runner with coverage, which first measured how thin the analysis tests were (10–22% on the analysis modules) and set the target for the test work that followed.
- The HTTP Client: `api.http` calls every API route and checks the answers.

**Claude Agent in JetBrains Air (inside PyCharm)** fixed forty-eight issues from the project's own skeptical reviews, each in its own commit or two made from Air. 55 commits carry the line "Made with Claude Agent in JetBrains Air (PyCharm)". By theme:

- **Statistics that claimed too much.** Site leans tested against zero instead of chance and the league; an early-Operator finding with a hidden denominator; a median ranked against single positions; intervals that treated rounds of one game as independent; a site-lean test with no correction for the many cells tested; a perfect rate whose upper bound printed below the rate.
- **Fair comparison with the league.** A comparison circle tighter than the clustering distance, which inflated the demo's own headline lift elevenfold; baselines that left out every VCT Americas game, Cloud9's and NRG's included; a team-specific label that depended on how tightly the team itself casts; Operator use with no league comparison at all.
- **Maps and positions.** Every map drawn mirrored against the game's minimap; sites numbered S1 and S2 instead of A, B and C; a spawn axis built from the wrong event; a floor plan that cut off both spawns on Ascent.
- **Words that said more than was counted.** A "confidence" label that measured frequency; a flank watch claimed for a flash; counters that placed a smoke's effect where the caster stood; self-scout notes that called a habit every team shares a tell; a 45% league share called rare.
- **What the coach sees.** No recency filter; finding cards so tall that the board showed one at a time (now four at 1440×900); a lift that did not divide out of the two rates on its own card; evidence lists capped without saying so; match-sheet pins that mixed up maps or kept old numbers.
- **Tests and the API.** Half of the API routes untested and no frontend tests; a malformed date answered 200 with an empty result, and a negative game count was accepted (both now 422); an unknown team or map answered as empty (now 404).

The prompts are in the repository word for word, and the session log has screenshots. Every Air commit was then reviewed outside the IDE against the real data store.

**What was not done in JetBrains tools:** most of the original pipeline, analysis and app was written earlier with Claude Code in the Claude desktop app. `docs/JETBRAINS.md` records which is which.

**How one round of this work went** (the bonus-prize story; the long version is in [AI_SHOWCASE.md](https://github.com/duongnq2798/sightline/blob/main/AI_SHOWCASE.md))

1. A fresh reviewer acts as a skeptical judge: it recounts numbers on the real data and looks for claims that say too much.
2. Each problem becomes a numbered issue in [the self-review log](https://github.com/duongnq2798/sightline/blob/main/docs/judging/SELF_REVIEW.md), with the evidence.
3. The Claude Agent in Air gets the issue as a prompt, fixes it, runs the Python tests, the web build and the project check, and commits from PyCharm.
4. The commit is reviewed outside the IDE: the diff, the tests, and the numbers counted again on the store.
5. If the fix, or the prompt, turns out to be wrong, that becomes the next issue. It happened: the prompt for the opening-duel finding asked for a rule that could never fire, and Air's own measurement showed it.

## Challenges I ran into

- **Honest statistics.** The first site-lean test compared a team's share with zero, so nearly every team "leaned" somewhere. Testing against chance and the league cut attack findings from 380 to 14 across the 159 team-maps measured at the time.
- **My own headline was wrong.** The shared comparison circle proved too tight for very tight clusters. NRG's Haven baseline went from 6 of 1,458 rounds to 66, and the lift from 178 to 16. A later review found the label still depended on how tightly a team casts, so a setup must now reach twice the league in an area of at least 8 m as well: 79 of the 143 team-specific setups on the review set lost that label.
- **A bug hiding in plain sight.** Operator "forwardness" was measured between spawn points taken at the end of the buy phase, when defenders have already walked to their sites, so the two "spawns" were 34 m apart instead of 114 m. The Air agent traced it to the raw feed, fixed the parser and rebuilt the store.
- **Maps nobody recognised.** The feed gives positions but no site names, and the floor plans looked oddly unfamiliar. Laying them over the published minimaps showed why: every map was drawn mirrored. They are now drawn as in the game, and spots carry callout names ("at A Lobby", "on B site").
- **The data licence.** GRID data cannot be redistributed, so Sightline builds its database on your machine from the official repository, the repo holds no match data and no database, only the few example counts quoted in its text and one diagram. A check fails if a data file is ever tracked. The licence is also why this page shows diagrams and the video instead of app screenshots.

## Accomplishments that I'm proud of

- Every finding lists the rounds where it happened (long lists show 40 or 60 and say how many there are), and every listed round opens as a replay.
- When a team has no habit that clears the bar, the board says so instead of filling the space.
- The mistakes are public. `AI_SHOWCASE.md` lists seventeen errors the AI made, how each was caught and what changed. The review log also has the three found while this page was being checked, one of them in the advice on its first finding; the video was recorded before that fix.
- It can outlive the hackathon. A team with its own GRID files runs `python -m sightline build --feeds <folder>`, sets its team ID, and self-scouts itself.

## What I learned

- Ranking by how *often* a team does something is not enough. The useful question is how often compared with everyone else in the same situation, and how sure we can be with the rounds we have.
- Tests I wrote with the code agreed with the code's mistakes. Checking the real data (is there one row per player per round? do the walls line up with the minimap?) found what they missed.
- An AI agent is most useful with a skeptic beside it. Fresh reviews whose only job was to prove the numbers wrong found the mistakes that mattered most, including two in this page's own headline.

## What's next for Sightline

- Putting it in front of a coach or analyst, and changing what they do not use.
- Limiting the analysis to one game patch.
- A match sheet that can be shared as a file and stays on the coach's machine.
