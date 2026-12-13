# Known limitations

Written so a judge or coach knows exactly where to stop trusting the screen. The same list appears in the app under "What it can't see →".

## In the data

| Limitation | Effect | How Sightline handles it |
|---|---|---|
| Positions exist only at events (damage, kill, ability, pickup, plant, freeze-time snapshots) | No continuous movement path; quiet lurks are invisible | Called "engagement positions" everywhere; replay dims positions older than 4 s |
| Ability landing points are not in the feed | A smoke's landing spot cannot be drawn | Thrown utility, thrown traps included (Nanoswarm, Razorvine, Barrier Mesh), shows the throw spot plus the aim ray (labelled so); placeable devices are set at the caster, so their spot is close to the device |
| Sites and places are not named in the feed | Names must come from outside the match data | Letters and place names come from a published callout table (valorant-api.com, unofficial, fetched 2026-12-12): a plant cluster takes a letter only from a "Site" callout within 25 m, and a position is named after a callout only within 10 m of the callout's point, otherwise "N m from B site". Callout points are region centres, so a spot near a region edge can take the neighbouring name: NRG's Haven Toxic Screen is named after A Sewer (7.5 m) though it sits beside B site. When a site is within 25 m of a spot named after a non-site callout, the statement also gives that distance ("at A Sewer (14 m from B site)"); the short title does not |
| VCT Americas 2025 games (265 of 2,081) carry a lower supplement sample rate (about 1 Hz) | Cast positions there are interpolated between frames up to about 1 s apart. Plant and engagement positions come from the GRID events themselves and are as exact as in other games (measured: the share of same-player events 0.6–1 s apart with an unchanged position is 26% in both), so every league baseline counts these games. This is Cloud9's whole VCT circuit: all 45 Cloud9 games, all 49 NRG games and 63 of 72 G2 games | Flagged as `low_rate` in the store; included by default, excludable through the API (`exclude_low_rate`) |
| 98 games were rolled back or invalid in the feed | They would double-count rounds | Excluded using `meta/games.csv` session validity, or, when building from your own files, the final `seriesState` (same result on all 2,081 games) |
| 40 rounds in the build were incomplete (sides or winner missing) | Minor (0.1% of rounds) | Skipped and counted in `build_info.round_warnings` |
| 16 rounds were replayed after a match restore | None once handled: only the replay is kept | Counted in `build_info.rounds_replayed`; a parser test reproduces the event order |
| With your own GRID files there is no ability supplement | Casts keep GRID's 2D position at the cast event, with no height or aim direction; no aim lines are drawn | Marked `grid_only`; see [OWN_DATA](../OWN_DATA.md) |
| Team names are as the feed gives them (for example "MIBR (1)") | Cosmetic | Shown unchanged rather than guessed |

## In the method

- **Sample sizes are small per team and map.** A team has from 1 to 21 games on a map in the store (Cloud9 has 13 on Lotus, NRG 7 on Haven). Intervals are wide and shown; patterns under 6 rounds or from fewer than 3 games are never ranked.
- **The allowance for games is rough with few games.** Rounds of one game share a line-up and a plan, so a team's intervals are Wilson at an effective size n / deff, with deff measured from how the rate spreads over its games. With 3 to 5 games that spread is itself measured from a handful of values, so deff is a rough estimate: it can miss clustering that happened not to show, or overstate it from one odd game. deff is floored at 1, so the allowance only ever widens an interval, never narrows it, even when the games are more alike than chance. League baselines are not clustered (measured: deff about 1.02 on the duel-spot baselines). A habit seen in fewer than 3 games is still never ranked. The Operator position finding's median interval and the rate beside it still count rounds as independent.
- **The label next to a rate says how often, not how sure.** "Most rounds", "Often" and "Sometimes" come from the low end of the 95% interval (at least 50%, at least 25%, below that), so a precisely measured 24 of 76 reads "Sometimes". How sure the estimate is shows in the interval itself.
- **Associations, not causes.** Win-rate differences with and without a setup or an Operator reflect economy, opponent and map comfort as much as the setup.
- **Teams change.** Rosters, patches and agent pools move. Every finding lists its rounds with dates; the date range is in the top line.
- **League baseline covers this dataset only:** VCT Americas, Masters and Game Changers series in the hackathon release, not every VALORANT match.
- **DBSCAN radii are fixed per class** (3.2 m placeable, 2.6 m thrown, 4.5 m Operator, 9 m plant sites). They were chosen against the data, not tuned per map.
- **League references ignore the date window and the recency chips.** A team's rounds follow the chosen window or its last 10 / 20 games on the map (the app says so in the top line); the league's plant shares, setup baselines and Operator forwardness medians use every valid game on the map.
- **An opening-duel spot is a minority of rounds.** It is called a rare spot because it is: Cloud9's Lotus defense takes its first duel at A Top in 11 of 134 rounds. It is shown because it is well above the league (2.4% of other teams' rounds), after a Bonferroni correction over every area the team had a duel in on that map and side, which keeps the chance of any false spot per team-map-side at about 5% (4.9% in a null check on random league duels). Spots that are common for everyone are never shown, however often the team fights there.
- **The site-lean correction is conservative.** A lean is called only when its lower bound, Bonferroni-corrected for every economy-site cell tested for the team and map (up to 12), clears both chance and the league share. Bonferroni ignores that the cells of one economy are tied together (shares add to 1), so it is stricter than it needs to be and can miss a real lean on few plants: on the 194 team-maps with at least 60 attack rounds in valid games, 4 lean findings remain of 15 (counted on the store on 2026-12-13). The league share is used as a fixed reference, without its own interval.
- **The early Operator spot after 0:20 counts only living holders.** A holder killed before 0:20 cannot be counted later, so the later share says where the Operator fought, not whether it rotated.
- **Operator forwardness is a position on the spawn-to-spawn axis, not a path.** 0 is the team's own spawn and 1 the enemy spawn, using round-start positions (fixed in self-review issue 15; on Haven the spawns are 114 m apart and the sites sit at 0.31–0.43 from the defender spawn). It is a straight-line projection, so it ignores the map's walls and routes; the league percentile is the number to compare teams by. On Fracture, whose spawns are not at opposite ends, the recorded spawns are only 56 m apart and some attacker medians pass 1, so the axis means less there.
- **Counters are rule-based templates**, one per utility class. They are a starting point for the coaching staff, labelled as such.

## In the product

- Runs locally only. The data license forbids public hosting of derived data, so there is no public URL; judges run it from the README.
- The first analysis of a team and map takes about 3–8 s; `python -m sightline warm` precomputes the Cloud9-relevant ones.
- Desktop-first. The layout works down to 375 px, but the board is designed for a coach at a desk with a second screen.
- No authentication: it binds to 127.0.0.1 by default.
- An unknown team id or map name is answered with HTTP 404 and a plain message ("Unknown map: …"); a known team on a map it never played gets an empty result, which the board shows as no tendency.
- Match-sheet pins live in this browser's local storage only: they are not shared between machines or browsers. A pin keeps a copy of its finding; when the analysis version or the data build changes, the sheet re-fetches it on opening and prints only the current numbers (a finding no longer produced is listed as such, without numbers). Pins saved before the Games scope was recorded are read as all games and say so.
