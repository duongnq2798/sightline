# Devpost submission text

Paste each section into the matching Devpost field. Numbers were read from the built store on 2026-12-12 (`ANALYSIS_VERSION` 25; on 2026-12-13, 26 changed only the team overview's fields, 27 made interval ends exact and rounds exact halves up, as the app does, 28 counted low-rate games in every league baseline, 29 reworded counters and self-scout notes, 30 corrected the team overview's player game counts, 31 added per-game counts to setups, 32 the analysed totals, 33 and 34 the opening-duel rare spots, 35 made every team rate's interval allow for rounds of one game being alike, 36 corrected the site-lean test for the economy-site cells tested, 37 required a team-specific setup to be rare in the area around its spot as well, 38 gave the Operator and Attack views' team rates the same game-allowing interval, 39 gave every finding a short count label for its card and took the rate out of Operator usage titles; on 2026-12-14, 40 reworded the setup labels with both shares and their counts, stopped printing a lift under 2 as 2.0×, and gave each self-scout note a kind; 41 took the lead-in's words out of the note text and added the missing league and team counts to opening-duel and forwardness notes; 42 gave Operator usage a league baseline and added a per-map summary of what differs from the league; 43 listed Operator forwardness in that summary under one stated rule, kept flank-watch wording for devices whose official description says they detect enemies, dropped timing the counters had not counted, addressed self-scout statements to the team, and made one map-standard rule for label, chip, score and note); re-read them if the store is rebuilt. Test and coverage figures were measured on 2026-12-14.

**Project name:** Sightline

**Tagline:** What a VALORANT team repeats, counted from official GRID data, with the rounds to prove it.

**Category:** Category 1: VALORANT

---

## Inspiration

Scouting an opponent means watching hours of VOD to answer a few questions:
- Where does their Viper wall from?
- Where does their Operator fight early?
- Which site do they hit on a full buy?

The answers are already in the match data, but nobody can count 42,000 rounds by hand. I wanted a tool that does the counting, shows its work, and never claims more than the data shows.

## What it does

Pick a team and a map. Sightline ranks what that team repeats, and draws each habit on a floor plan built from recorded player positions.

- **Tendencies.** Ranked findings. Each one is a sentence filled with counted rounds, a 95% interval that allows for rounds of one game being alike, the rate other teams show in comparable rounds, and a suggested counter. A habit the whole league shares is labelled *map-standard* and ranked down. A habit at twice the league rate or more, both at its exact spot and within at least 8 m of it, is labelled *team-specific*; one that reaches twice the league at its exact spot but not in the area is labelled *spot, not area*. Each label's sentence gives this team's share and every league share with its count, and a lift just under 2 is never printed as 2.0×. Beside the board, up to three lines name the findings on that map that most clearly differ from the league, each with its counts.
- **Utility.** Repeated setups found by clustering every cast of an ability, with timing, aim consistency and the round-win difference with and without the setup (stated as correlation, with a Newcombe interval, and hidden below 10 rounds on either side).
- **Operator.** Who holds it, on which buys, and where it fights in the first 20 seconds. How often a team buys it is compared with other teams' rounds on the same map and side, and called more or less often only when the 95% interval of the difference excludes zero (Cloud9's Haven defense: 30 of 80 rounds against 24% of other teams'). Its median position is ranked against the medians of the other teams on the same map and side, and becomes a finding only when a distribution-free 95% interval for it lies clear of the league median.
- **Attack.** Plant-site share for each economy (pistol, eco, half buy, full buy). A site lean is called only when its lower bound, Bonferroni-corrected for every economy-site cell tested for that team and map, beats both chance and the league's share in that economy.
- **Opening duels.** Where a team's first duel of the round happens, by callout area, shown only as a rare spot: an area well above other teams' rate after a Bonferroni correction over every area tested (Cloud9's Lotus defense at A Top: 11 of 134 rounds against 2.4% of other teams', won 6 of the 11). It is labelled a minority of rounds, not a habit.
- **Round replay.** Every finding lists its rounds, and any round replays from the recorded casts, kills, plants and positions.
- **Match sheet.** Pinned findings become one printable page for the players. Each pin is kept for its team, map and Games scope, and is refreshed when the analysis changes, so the sheet never prints numbers the current analysis no longer gives.
- **Self-scout.** Pick Cloud9 and the same findings are addressed to the team ("Your opening duel is at A Top … You won 6 of those 11"), as tells an opponent could read (or, for a habit most teams share, as one that gives an opponent little to read), each with a note naming a counted alternative, where other teams most often use the same ability for the same job, or saying plainly that none clears the bar.
- **Recency.** All games, the last 10 or the last 20, in every view. The top line states the games and dates in scope.

### Two insights from the data

1. **For Cloud9's prep against NRG**, the team Cloud9 met most often in this data (8 games).
   - On Haven defense, s0m's Viper puts up Toxic Screen from the same spot at A Sewer (14 m from B site), with near-identical aim, in **30 of 41 rounds** on Viper across 3 of those 4 games (73%, 95% CI 44–90%, wide because the wall is all-or-nothing by game). Viper was in 4 of NRG's 7 Haven games; game by game, newest first, the wall went up in 10/11, 11/12, 9/13 and 0/5 of its rounds.
   - Other teams' Vipers do that in **66 of 1,458** comparable rounds (4.5%).
   - Counter: the data shows where the screen is cast from, when and with what aim, not where it lands. So expect the sightline along that aim line to be cut during the buy phase, and time the push around it or contest the caster at A Sewer.
2. **Self-scout, Cloud9 on Lotus attack.**
   - Xeppaa sets Shear on Vyse by the attacker spawn in **50 of 79 rounds** on Vyse across all 7 of those games (63%); Vyse was in 7 of Cloud9's 13 Lotus games.
   - Other teams' Vyses set it within the same 3.2 m in **148 of 3,601** comparable rounds (4.1%), and anywhere within 8 m in **673 of 3,601** (18.7%). So the area is used by other teams too; Cloud9's exact, repeated spot is what stands out, at 3.4 times the league's area rate.
   - An opponent scouting Cloud9 would see it. NRG sets Shear around the same spawn too (47 of 117 rounds), but its casts spread over 13.5 m, where the league does the same in 45% of rounds, so NRG's card reads map-standard.

## How I built it

- **Ingest (Python).**
  - A streaming parser reads each GRID series in parallel and keeps only games the feed did not roll back.
  - It aligns events to round start and attaches each cast's position and aim from the ability supplement.
  - It writes a local SQLite store: 856 series, 2,081 games, 42,556 rounds, 1,403,552 ability casts, 297,572 kills, January 2025 to September 2026. The app analyses the valid games only: 817 series, 1,983 games, 40,595 rounds, 1,340,258 casts and 284,064 kills, and its top line says so.
- **Analysis (Python, NumPy, scikit-learn).**
  - DBSCAN clusters casts, Operator positions and spike plants.
  - Every rate carries a Wilson interval. A team's rates use Wilson at an effective number of rounds, the rounds divided by how much more the rate varies over games than independent rounds would (floored at 1), so a habit that swings from game to game gets a wider interval and a habit steady across games keeps the plain one.
  - League baselines count other teams with exactly the same circle rule as the scouted team.
  - Findings are fixed templates filled by counts. There is no language model anywhere in the analysis path.
- **API (FastAPI)** with a versioned result cache, so a changed method never serves a stale answer.
- **App (React + TypeScript, Vite).** The floor plans are drawn from position data rather than Riot artwork. Each repeated setup is drawn as its cast spot and aim ray, the "sightline" the product is named after.
- **Tests.**
  - 420 pytest tests on synthetic feeds and synthetic stores; 94% line coverage of `sightline/`, 87–100% of each analysis module and 98% of the API.
  - 138 Vitest tests on the frontend: the helpers that format every printed number, the rate bar's fraction, counts label and interval, the per-game row, the evidence panel's interval note, the map legend for each kind of layer, the league label and rows for both circles, a check that every setup card's lift multiple divides out of the rates the card prints, render tests that a compact card keeps every required number and its full statement, a check that every kind's card line (k/n, short count label, interval) fits on one line in the worst case, the match-sheet pin rules (keys, refresh, stored-pin checks) and render tests of the match sheet.
  - Invariant checks on the real store: one row per player per round, ten players per round, and others.
  - A check that fails if any licensed data file is tracked by Git.

## JetBrains tools and what each did

- **PyCharm 2026.3**
  - Interpreter and project set-up.
  - Shared run configurations for serve, tests, check and cache warm-up, committed in `.idea/runConfigurations/`.
  - The test runner with coverage, which first measured how thin the analysis tests were: 10–22% on the analysis modules.
- **Claude Agent in JetBrains Air (inside PyCharm)**
  - It fixed forty-eight issues from the project's skeptical self-reviews, each as its own commit made from Air:
    - thrown-trap utility classed as placed devices;
    - site leans tested against zero instead of chance and the league;
    - an early-Operator finding with a hidden denominator;
    - an Operator percentile that compared a median with single positions;
    - evidence lists capped without saying so;
    - missing tests;
    - a spawn axis built from the wrong event;
    - no recency filter;
    - every map drawn mirrored against the game's minimap;
    - sites numbered S1/S2 instead of named A/B/C, and no callouts;
    - a league baseline circle that could be tighter than the clustering distance, which inflated the demo's own headline lift elevenfold;
    - a "confidence" label that measured frequency;
    - template sentences that said more than was counted (a flank watch everywhere, "consider varying" with no alternative);
    - rates that never said how many games they came from;
    - self-scout alternatives that did a different job;
    - an Operator view whose position ranking never became a finding;
    - Operator map spots counted over fewer rounds than the card above them;
    - a floor-plan frame that cut off both spawns on Ascent, and spawn rooms not drawn as floor;
    - finding cards whose rate did not say what it counted;
    - half of the API routes untested, and no frontend tests;
    - a perfect rate's interval printed with an upper bound below the rate, and statements and cards rounding the same value differently;
    - league baselines for site leans and the Operator ranking that left out every VCT Americas game, Cloud9's and NRG's included;
    - counters that placed a smoke's effect where the caster stood, and self-scout notes that called a habit every team shares a tell;
    - setup rates that hid how often the agent was played and how the rounds spread over games;
    - a top line that counted games the feed had rolled back;
    - an opening-duel analysis that borrowed the utility bar and could never fire, rebuilt to judge spots against the league with a correction for the many areas tested;
    - a map legend that described casts and aim for layers that draw neither;
    - intervals that treated the rounds of one game as independent, and a site-lean test with no correction for the many sites and buys tested;
    - match-sheet pins that mixed up findings with the same id on different maps, kept printing numbers from an older analysis, and could blank the app when a stored pin was damaged;
    - a team-specific label that depended on how tightly the team itself casts; team rates printed without their count or interval, an empty-board note that set one bar for every kind of finding, a source note that said nothing was interpolated, and an unknown team or map answered as an empty result;
    - a setup card whose lift chip used the 8 m area circle while its rate bar printed only the league rate in the team's own circle, so the two numbers on one card did not divide;
    - finding cards so tall that the board showed one at a time, now compact enough to show four at 1440x900 and three at 1280x800;
    - card count lines long enough to wrap ("50/79 attack rounds on Vyse with this setup"), now a short label defined once per kind in the analysis ("rounds on Vyse"), and Operator usage titles that printed the rate the card already shows in large type;
    - setup labels that called a 45% league share rare and printed a 1.98 lift as 2.0×, now worded with this team's share and every league share with its count;
    - a match sheet that put "Vary it:" before self-scout notes saying there is nothing to vary, now led by words chosen from a note kind the analysis sets;
    - query checks on some routes only, so a negative game count or a malformed date answered 200 with an empty result; every route now answers 422;
    - self-scout notes that repeated their lead-in ("A tell: This is a tell: …"), and opening-duel and forwardness notes missing a count;
    - Operator usage with no league comparison, so "12% of defense rounds" could not be read as high or low; it now gives other teams' share on the same map and side with its count, and says more or less often only when the interval of the difference excludes zero; a short per-map list of the findings that most clearly differ from the league now sits beside the board;
    - a summary that said nothing differed from the league beside an Operator forwardness finding that had passed its league test, a flank-watch claim for Vyse's Arc Rose (a flash), counters that added "as their execute starts", self-scout statements still in the third person, and two rules for map-standard on one card.
  - The prompts are in the repository word for word (`docs/air/PROMPTS.md`), and the session log with screenshots is in `docs/JETBRAINS.md`.
  - Every Air commit was then reviewed outside the IDE against the real store.

What was not done in JetBrains tools: most of the original pipeline, analysis and app was written earlier with Claude Code in the Claude desktop app. `docs/JETBRAINS.md` records which is which.

## Challenges I ran into

- **Honest statistics.**
  - The first site-lean test compared a team's share with zero, so nearly every team "leaned" somewhere. Testing against chance and the league cut attack findings from 380 to 14 across the 159 team-maps measured at the time.
  - A team's setup rate and the league baseline were first counted by different rules, which inflated lift (Shear on Lotus went from a reported 60/79 to 48/79). Later the shared circle itself proved too tight for very tight clusters: NRG's Haven baseline went from 6 of 1,458 rounds to 66, and the lift from 178 to 16. Shear now reads 50/79 against 148/3,601. A re-score then showed the label still depended on how tightly the team itself casts (Shear's lift is 15.4 in its 3.2 m circle, 3.4 within 8 m), so a setup is now team-specific only when it is at twice the league in an area of at least 8 m as well: 79 of 143 team-specific setups on the 84 review team-maps moved to the exact-spot label (worded "rare at this exact spot" until a later review found it called a 45% league share rare; it now reads "spot, not area").
- **A bug hiding in plain sight.** Operator "forwardness" was measured between spawn points taken at the end of the buy phase, when defenders have already walked to their sites, so the two "spawns" were 34 m apart instead of 114 m. The Air agent traced it to the raw feed, fixed the parser and rebuilt the store.
- **Maps nobody recognised.** The feed gives positions but no site names, and the floor plans drawn from those positions looked oddly unfamiliar. Matching the plant clusters to published site positions showed that GRID uses the game's own world coordinates, and laying the floor plans over the published minimaps showed why they looked wrong: every map was drawn mirrored. The maps are now drawn as in the game, and sites and spots carry callout names ("at A Lobby", "on B site").
- **The data licence.** GRID data cannot be redistributed, so Sightline runs locally and builds its store from the official data repository. Nothing derived from the data is in the repo.

## Accomplishments that I'm proud of

- Every finding lists the rounds it was counted from, and every round opens as a replay of the recorded events.
- The mistakes are public. `AI_SHOWCASE.md` lists seventeen errors the AI made, how each was caught and what changed.
- A coach can bring their own GRID files (`python -m sightline build --feeds <folder>`) and self-scout their own team, so the tool keeps working after the hackathon.

## What I learned

Ranking by how *often* a team does something is not enough. The useful question is how often it does it compared with everyone else in the same situation, and how sure we can be with the rounds we have.

## What's next for Sightline

- Per-patch scoping.
- A shareable match sheet that stays on the coach's machine.

## Built with

python, fastapi, sqlite, numpy, scikit-learn, react, typescript, vite, pycharm, jetbrains-air, claude; demo video: remotion, playwright, elevenlabs (voice and music)

## Try it

The GRID licence does not allow hosting the data or anything derived from it, so judges run Sightline locally against the official data repository. The steps are in the README (about 10 minutes to build the store on 8 cores, 5 GB of disk).

- Repository: https://github.com/duongnq2798/sightline
- Demo video: https://youtu.be/fitLjOuJ5JU
- AI workflow story (bonus): `AI_SHOWCASE.md` in the repository
