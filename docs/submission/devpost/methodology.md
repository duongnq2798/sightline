Each finding answers three questions: what does this team repeat, how sure are we, and is it theirs or just how the map is played? The method is counting with fixed rules. No language model takes part in the analysis; every sentence is a template filled with counted rounds.

Full write-ups:
- Statistics and rules: https://github.com/duongnq2798/sightline/blob/main/docs/judging/ANALYTICAL_METHODOLOGY.md
- Data: https://github.com/duongnq2798/sightline/blob/main/docs/judging/DATA_METHODOLOGY.md
- Limits: https://github.com/duongnq2798/sightline/blob/main/docs/judging/KNOWN_LIMITATIONS.md
- Diagrams: https://github.com/duongnq2798/sightline/blob/main/docs/ARCHITECTURE.md

1. DATA
A streaming parser reads each official GRID VALORANT series. A round replayed after a match restore is counted once. Time zero is the end of the buy phase. Each cast gets its caster's position and aim from the ability supplement, joined by event ID (99.6% of casts have one). The database holds 856 series, 2,081 games and 42,556 rounds; the 98 games GRID marks as rolled back or invalid are stored but never analysed, which leaves 817 series, 1,983 games, 40,595 rounds. Nine invariants are checked on the built database.

2. UTILITY SETUPS
Casts of one ability by one team, on one map and side, are clustered with DBSCAN (3.2 m for placed devices, 2.6 m for the rest). A setup is ranked only if the low end of its 95% interval is at least 25%, it was seen in at least 4 rounds and 3 games, and the aim is near-identical (placed devices are exempt from the aim rule). It reports when it is cast, how alike the aim is, and in how many games it appears.

3. INTERVALS
A team's rates have a Wilson 95% interval. Rounds of one game share a line-up and a plan, so they are not independent: the interval uses an effective number of rounds, smaller when the rate swings from game to game. It can only widen the interval, never narrow it.

4. LEAGUE BASELINE
The league is every other team in the data on the same map and side, in rounds with the same agent: VCT Americas 2025, Masters Toronto 2025, and Game Changers 2025 and 2026. Their rounds are counted with the same circle, and again in a circle of at least 8 m around the same centre, so a team that casts very precisely does not get a small circle and an inflated result. At least twice the league rate in both circles: team-specific. Twice at the exact spot only: spot, not area. Under 1.25 times in either: map-standard, and ranked down. The ranking is the low end of the interval times a weight for how unusual the habit is; placed and thrown devices get a small fixed bonus (0.05).

5. OPERATOR
Who holds it, on which buys, where it fights in each part of the round, and how far forward on the line from own spawn to enemy spawn. A team's median position is compared with other teams' medians and becomes a finding only when its 95% interval lies clear of the league median. How often a team buys it is called more or less than the league only when the 95% interval of the difference excludes zero.

6. ATTACK AND OPENING DUELS
Plant sites are counted for each economy (pistol, eco, half buy, full buy). A lean is called only when its lower bound, with a Bonferroni correction for every economy-site cell tested, beats both chance and the league's share. Opening-duel areas get the same kind of correction and are labelled as a minority of rounds.

7. OUTCOMES
The round-win difference with and without a setup has a Newcombe interval, is shown only with 10 or more rounds on each side, and is always called a correlation, not a cause.

HOW THIS SOLVES THE CATEGORY'S PROBLEM
- Anti-strat: findings suggest a counter wherever there is something to act on, and pinned findings print as a short sheet for the players.
- Self-scouting: picking Cloud9 words its habits as tells an opponent could read, with a counted alternative where the league has one.
- Evidence: every finding lists the rounds where it happened, and any listed round opens as a replay.

EXAMPLE
NRG on Haven, defense, July and August 2025: Toxic Screen from the same spot, 14 m from B site, in 30 of 41 rounds on Viper (73%, 95% CI 44-90%). Other teams: 66 of 1,458 rounds at that spot (4.5%), 176 of 1,458 within 8 m (12%). Label: team-specific, 6.1 times the league within 8 m. By game: 10/11, 11/12, 9/13, 0/5, which is why the interval is wide.
