# Analytical methodology

Sightline answers one question per finding: *what does this team repeat, how sure are we, and is it theirs or just how the map is played?* Everything below is deterministic. The same store always gives the same findings, and every finding lists the rounds it was counted from. Lists are capped at 40–60 rounds; the total is always returned beside the list and the app says "showing 40 of 79 rounds" when a list is cut.

Code: `sightline/analysis/`. Statistics: `stats.py`. Tests: `tests/`.

## 1. Scope

A scope is one team, one map, optionally one side and a date window (`scope.py`). Only valid games count: games the GRID feed rolled back are excluded through `meta/games.csv` (`session_valid`). The denominator of every rate is a set of rounds in scope, never a count of events.

## 2. Repeated utility setups (`setups.py`)

1. Take every cast of one ability by the team on that map and side, with the caster's position at the cast.
2. Cluster positions with DBSCAN: `eps` = 3.2 m for placeable devices (they sit at the caster), 2.6 m otherwise, including thrown traps (Nanoswarm, Razorvine, Barrier Mesh), whose cast position is the throw spot; `min_samples` = 3. A cluster must cover at least 3 distinct rounds.
3. For each cluster, report:
   - **centre** (median) and **radius** (80th percentile of distance to centre, but never less than the class's clustering distance eps: 2.6 m, or 3.2 m for placeables, so a very tight team cluster cannot shrink the circle the league is counted in);
   - **rate per side-round** and **rate per agent-round** (rounds where that agent was fielded), each as a Wilson rate;
   - **timing**: median, 25th and 75th percentile of cast time, and the share cast in the buy phase (t < 0);
   - **aim**: mean view direction and its mean resultant length *R* (1 = identical aim every time, 0 = random). R separates a practised lineup from a loose habit;
   - **casters**, **games with the setup** out of games in scope;
   - **outcome association**: round win rate with the setup vs. rounds where the agent was fielded without it, as a difference with Newcombe's hybrid score 95% interval, built from the two win rates' game-allowing intervals (below), reported only with at least 10 rounds on each side. When reportable it is added to the finding's context as correlation: "Rounds with this setup were won X% of the time (k/n), against Y% without it (k/n); difference D points, 95% CI lo to hi. This is a correlation, not a cause."
4. **League baseline**: across *other* teams' rounds on the same map and side where the same agent was fielded, the share with the same ability cast inside the same circle. **Lift** = team rate / league rate.

## 3. Operator profile (`operator.py`)

- **Operator round**: a player's primary weapon at round start is the Operator, or they pick one up (the pickup time is recorded, so a mid-round possession change is shown separately).
- **Economy bucket** from the team's total loadout value at round start: pistol (rounds 1 and 13), eco < 6,000, half < 18,000, full otherwise.
- **Positions** of the Operator holder at recorded events, split by round time (0–20 s, 20–40 s, 40 s+), clustered with DBSCAN (`eps` = 4.5 m). A spot's rate is the number of Operator rounds with an engagement inside its circle in that window, over all of the side's Operator rounds (the "Rounds with an Operator" count), not over the rounds that happen to have a position in the window; the window's coverage is shown separately ("7 of 24 Operator rounds have a recorded position in 0–20 s"). In 0–20 s this is the same count as the early spot below.
- **Early spot**: for each 0–20 s cluster, the share of the side's Operator rounds (bought or picked up) with an engagement inside the cluster's circle before 0:20, and, over the same rounds, after 0:20. Both are counted directly, so a spot that is used later but forms no mid-round cluster is not reported as 0%.
- **Forwardness** of a position: its projection on the axis from the team's own spawn (0) to the enemy spawn (1). Spawns are the median round-start positions on that map: the player positions in the full state at `game-started-round`, before anyone moves (the freeze-end positions are not used, because defenders walk to their sites during the buy phase). The team's median forwardness is ranked against the median of every other team on the same map and side, each computed from the same event sources and holding rules over every valid game, low-rate ones included (their positions come from the GRID events themselves, not the 1 Hz ability supplement). Only teams with at least 20 positions are ranked, the percentile states how many teams it is over, and none is given when fewer than 10 other teams qualify. Values can fall slightly outside 0–1 for positions behind a spawn or off the axis; findings use only the rank, and the Operator view states a spot's value as a share of the spawn-to-spawn distance.
- **Operator position finding.** From the same ranking, a finding says their Operator "usually plays further forward (or further back) than N% of T teams" only when (1) the percentile exists, (2) a distribution-free 95% interval for the team's median lies entirely above or entirely below the league median of team medians, and (3) the Operator rounds come from at least 3 games. The interval is taken over one value per Operator round (the median of that round's held positions), so a round with many recorded fights does not count more than a quiet one, and comes from order statistics: [x(r), x(n−r+1)] with the largest r such that P(Binomial(n, ½) ≤ r−1) ≤ 2.5% (`stats.median_ci`; none below 6 rounds). Its rate is the rounds whose value was on that side of the league median, and it is ranked by that rate's lower bound × 0.8, the Operator-usage weight. The statement gives the rounds, games and number of teams compared; the counter follows from the position (bait or flash a forward Operator; take the space a deep one concedes). The early-Operator rule is unchanged.

## 4. Attack patterns (`attack.py`)

- **Sites** are DBSCAN clusters (`eps` = 9 m) of every spike plant recorded on the map, with stable internal ids S1…Sn by plant count. The feed does not name sites. For display, each cluster takes the letter of the nearest published "Site" callout (`sightline/catalog/callouts.json`, from valorant-api.com, unofficial) if one is within 25 m and no other cluster takes the same letter; otherwise it keeps its number. On all 13 maps every cluster matched, 0.6–19 m from its callout.
- **Place words** in findings name the nearest published callout when it is within 10 m ("at A Lobby", "on B site", "at attacker spawn"); callout points are region centres 11–19 m apart (median nearest neighbour per map), so beyond 10 m the text gives the distance to the nearest site instead ("53 m from C site"). Because the nearest callout point can belong to the region next to a site, a statement naming a non-site callout also gives the nearest site's distance when that site is within 25 m ("at A Sewer (14 m from B site)"); titles keep the callout alone. Only the place words come from the table; every count is from the GRID data.
- For each economy bucket: plant share by site (denominator: rounds with a plant), rounds without a plant, median and interquartile plant time, round win rate by site.
- **Lean**: a bucket leans to a site only when the team planted at least 6 times in that bucket and the Wilson 95% lower bound of its share is above both chance (1/k, k = number of sites) and the league's share for that site in the same bucket (other teams' plants in every valid game, low-rate ones included, at least 20). Findings state both references; when the lower bound and a reference print the same at whole percent, both are printed with one decimal. There is no pooled "all rounds" bucket.
- **Predictability** = 1 − H / log₂(k), where H is the Shannon entropy of site choice and k the number of sites. 0 = perfectly spread, 1 = always the same site.

## 4b. Opening duels (`duels.py`)

- For each of the team's rounds on a side, the **opening duel** is the round's first kill (`kills.opening`); the team's position in it is its own player's: the killer when it took the opening kill, the victim when it gave it. Positions are the GRID kill event's own.
- Each position is named by its **callout area** (the place words, "at A Top", "on B site"); positions with no callout within 10 m (the "N m from B site" fallback) are left out. For each area: k = the team's side rounds with its opening duel there, n = its side rounds; the league is other teams' opening duels in that area over their side rounds on that map and side, in every valid game.
- Opening duels are spread out (the busiest area holds about a tenth of a side's rounds), so a duel spot is never a habit in the setups' sense. It is reported as a **rare spot** when it is well above the league: at least 6 rounds from at least 3 games, and a Newcombe 95% difference interval (team share minus league share, the team's side from its game-allowing interval) whose lower bound is above 0 after a **Bonferroni correction** over every area the team had an opening duel in on that map and side (`stats.two_proportion_diff_corrected`: each component Wilson interval at z for 0.05 / (2 × areas)). The correction counts every area looked at, not only those that meet the minimums; correcting only for those let chance spots through.
- **Null check** (2026-12-13, 84 team-maps, 168 team-map-sides): each team's duels were replaced 200 times by an equal-sized random sample of other teams' duels on the same map and side, placed on the team's own rounds; the rule fired in 4.9% of the 33,600 trials (13% when correcting only for the areas that meet the minimums). On the real data it gives 24 spots on 21 of those team-maps, at lifts of 1.9 to 5.0.
- A finding states k of n side rounds with games, the league share and lift, and how many of those duels the team won (game-allowing Wilson interval); its context says it is a rare spot, not a habit, gives the corrected difference, the median time and the players, and that these are counts that do not say why. It is ranked by the same score as other findings (the rate's lower bound × distinctiveness), so it ranks low.

## 5. Uncertainty and the frequency label (`stats.py`)

Every rate is reported as *k of n* with a **Wilson score 95% interval**, which stays honest at small n and near 0 or 1. The uncertainty itself is the interval. A team rate whose rounds carry their game (setups, Operator rates, plant shares, opening-duel rates and their won shares) uses Wilson at an **effective size** that allows for rounds of one game being alike (`stats.game_rate`, see *Games, not only rounds*). Each rate also carries a **frequency label**: how often the habit happens *at worst*, read from the interval's lower bound rather than the point estimate. It is not a measure of certainty: a precise 24 of 76 (lower bound 22%) reads "Sometimes". The internal keys are `high`, `medium`, `low` and `insufficient`.

| Label shown | Key | Rule | Glyph |
|---|---|---|---|
| Too few rounds | insufficient | n < 6 | dashed circle; never ranked as a finding |
| Sometimes | low | lower bound < 0.25 | ○ |
| Often | medium | lower bound ≥ 0.25 | ◐ |
| Most rounds | high | lower bound ≥ 0.5 | ● |

## 6. From statistics to findings (`findings.py`)

Setup, early-Operator and attack findings are emitted only if they clear the evidence bar: at least 4 rounds, a frequency label of Often or Most rounds (lower bound at least 25%), and rounds from at least 3 distinct games. The Operator-usage summary is shown whenever the team held an Operator in at least 4 rounds of a side from at least 3 games, whatever its label, because it states a rate rather than a habit. A site lean also needs plants from at least 3 games. The Operator position finding has its own bar (above).

**Games, not only rounds.** Rounds of one game share a line-up and a plan, so they are not independent samples, and the Wilson interval, which treats them as independent, is too narrow when the rounds come from few games. So every team rate built from round keys is given a game-allowing interval (`stats.game_rate`, through `stats.with_games`). From the per-game counts (k_g, n_g), with G games, N = Σn_g and p = Σk_g / N, the **design effect** is deff = [G / (G − 1) · Σ(k_g − p n_g)² / N²] / [p (1 − p) / N], the ratio estimator's variance over games divided by the binomial variance, floored at 1; the interval is Wilson at p with n_eff = N / deff. A habit with the same rate in every game, one game, or k = 0 or k = n gives deff = 1 and exactly the plain Wilson interval; a habit that is every round of some games and none of others gets a much wider one. NRG's Haven Viper wall (30 of 41 rounds over 4 games, 10/11, 11/12, 9/13 and 0/5) has deff 3.7, and its interval goes from 58–84% to 44–90%; its Garden screen on attack, 39 of 43 with even games, keeps 78–96%. k, n, p and the game counts are unchanged; the frequency label, the evidence bar, the ranking score and every printed interval follow the new interval. Where a Newcombe difference is built from two Wilson intervals (setup outcomes, opening-duel spots) the team's sides use the game-allowing intervals too. League baselines are not clustered: they pool hundreds of games of many teams, and measured on the 21 opening-duel spots of the review team-maps (the only test where a league interval enters), clustering the league by game and team gives deff 1.02 at the median and 1.19 at most, moving its bounds by under 0.1 points; the lean and setup tests use only the league's point share. Every rate a finding states therefore carries the number of distinct games behind its k rounds and its n rounds (`stats.with_games`); the statement says "in 30/41 defense rounds on Viper across 3 of those 4 games" and the evidence panel shows both counts. A setup rate counted over the rounds one agent was played also says how often the team played that agent in its games on the map ("Viper was in 4 of their 7 games here"), and each setup finding carries its rounds game by game (k and n for every game behind n, newest first), shown in the evidence panel as a row of per-game fractions, so a habit that is every round of some games reads differently from some rounds of every game. A habit seen in fewer than 3 games (`stats.MIN_GAMES`) is still shown in the Utility, Operator and Attack views but is never ranked as a finding, the same way patterns under 6 rounds are treated. Its text is a fixed template filled with the numbers above; no language model writes or edits it. Counters are rule-based per utility class and are labelled "Rule-based suggestion. Validate in scrims." For smoke, stall and damage setups the position is the caster's, not where the ability lands, so their counters say only that it is cast from that spot, at that time, with that aim, and suggest what that supports (expect the sightline on that aim line to be cut, time the push around it, contest or punish the caster at that spot), worded for the side the scouted team plays.

**Ranking** rewards what a scout can act on:

```
score = lower bound of the 95% interval × distinctiveness
distinctiveness = 0.35  if lift < 1.25   (map-standard: the whole league does it)
                  0.8   if lift < 2
                  1.0 + 0.1·min(log₂ lift, 2)  if lift ≥ 2   (team-specific)
                  0.7   if the league baseline has fewer than 20 rounds
```

Using the lower bound rather than the point estimate means a 5/5 pattern does not outrank a 50/60 one.

## 7. Self-scout

When the scoped team is Cloud9 (team IDs in `config.CLOUD9_TEAMS`), findings carry a self-scout note: what an opponent could read from the same numbers, and a counted alternative. A setup note opens "This is a tell" only when the habit is not map-standard (lift at least 1.25, or no baseline of 20 rounds); for a map-standard habit it says that most teams do it, so it gives an opponent little to read. For a setup, the alternative is other teams' most-used spot for the same ability on that map and side (their casts clustered with the same eps, each spot counted by the same circle rule as a baseline), skipping spots that overlap the team's circle or share its place words. It must do the same job: a placeable that watches the flank is only replaced by another flank device, and every other spot by one whose nearest plant site is the same. It is named only if used in at least 20 other-team rounds by at least 3 teams and in at least 10% of comparable rounds (the baseline's denominator), with its count; otherwise the note says no counted alternative clears the bar. For thrown utility the spot is the throw position, so "the same nearest site" describes where it is thrown from, not where it lands.

A placeable set on attack is described as watching the flank only when it sits nearer the attackers' own spawn (median round-start position) than any plant site; otherwise it uses the neutral wording ("places Shear at …").

## What this is not

- Not a prediction model. It describes recorded past games.
- Not causal. Outcome differences are associations; teams buy the Operator when they are already rich, and run setups on maps they are comfortable on.
- Not a player rating. It does not score individuals.
