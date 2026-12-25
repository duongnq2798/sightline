# User guide

For coaches and analysts: how to go from an opponent's name to a printed sheet for the players. To install Sightline first, see [Run it locally](../README.md#run-it-locally). To see it in use, watch the [demo video (2:55)](https://youtu.be/QQXRTPBlXHw).

<img src="diagrams/user-flow.svg" width="100%" alt="User flow: pick a team, pick map and games, read what they repeat, open one habit, watch the round, pin what matters, print the match sheet.">

## 1. Choose what to look at

- **Scouting** (top left): the team. The list starts with Cloud9, then the teams Cloud9 has met, then everyone else. Type to search.
- **Map**: the maps that team has played, each with its number of games.
- **Games**: `All`, `Last 10` or `Last 20` games on that map. The line at the top of the page states the games and dates in use.

"The league" means every other team in the data on the same map and side: VCT Americas 2025, Masters Toronto 2025, and Game Changers 2025 and 2026 (84% of the games). League rates always use every valid game on the map, whichever recency you pick.

## 2. Read the tendency board

The **Tendencies** tab ranks what the team repeats. Filter by side (attack, defense) or by kind (utility, operator, attack, duels). Click a card to draw it on the map and list its rounds.

<img src="diagrams/finding-anatomy.svg" width="100%" alt="How to read a finding: the habit, the rate with its count and interval, the league rate, the label, the call, the count per game and the rounds.">

What the parts mean:

| You see | It means |
|---|---|
| `30/41` | 30 rounds out of the 41 it is counted over |
| `95% CI 44–90%` | The habit's true rate is plausibly anywhere in this range. A wide range means few rounds, or a habit that comes and goes between games |
| ● Most rounds, ◐ Often, ○ Sometimes | Read from the low end of that range: at least half, at least a quarter, or less. So 73% with a range of 44–90% reads *Often* |
| **Team-specific** | At least twice as often as other teams, both at that exact spot and in the area around it |
| **Spot, not area** | Twice as often at that exact spot, but other teams use the area around it too |
| **Map-standard** | Other teams do it about as often. Worth knowing, but it says little about this team |
| `1.5× league` | More often than other teams, but less than twice as often |
| **More**, **Less** or **About as often as league** | How often they buy an Operator. More or Less appears only when the 95% interval of the difference excludes zero |

**Differs from the league here**, beside the map, names up to three findings that stand out most from other teams.

If the board says *No tendency clears the evidence bar*, that is a real answer: the team has not repeated anything often enough on this map to call it a habit. Try more games or another map.

## 3. Check it yourself

Every finding lists the rounds where it happened, newest first for setups and duels. Long lists stop at 40 or 60 and say how many there are. Click one to open the replay: casts, kills, the plant and the recorded positions on a timeline. `Esc` closes it.

Positions are recorded only when something happens (damage, a kill, an ability, a plant), so players appear at those moments and do not move in between.

## 4. Look deeper

- **Utility** lists the repeated setups by type (placeable, thrown traps, recon, smokes, stall, flashes), including those too rare to rank. It shows when it is cast, how alike the aim is, and the round-win rate with and without it.
- **Operator** shows who holds it, on which buys, where it fights in each part of the round, and how far forward compared with other teams.
- **Attack** shows which site they plant on in pistol, eco, half-buy and full-buy rounds, and how predictable that is.

Win rates with and without a setup are a comparison, not a cause. Teams buy an Operator when they already have money, for example.

## 5. Make the match sheet

Pin the findings the players need, then open **Match sheet** and press **Print**. Each one gets its small map, the call, and the count behind it. Up to three findings fit on one page (A4 or Letter, portrait).

Pins are stored in this browser. If the analysis or the data has changed since you pinned something, the sheet fetches the current numbers, and tells you when a finding no longer holds.

## Scout your own team

Pick Cloud9 and the board becomes **Your tells**: the same findings, addressed to you, with what an opponent could read from each. Where other teams have a common alternative for the same job, it names it.

To make Sightline treat your team this way instead, set `SIGHTLINE_HOME_TEAMS`; see [OWN_DATA.md](OWN_DATA.md#make-it-about-your-team).

## What it cannot tell you

- Where a smoke or a flash landed. The data records where it was cast from and the aim.
- How a player moved between events, or a lurk that made no contact.
- Why a team does something, or whether they will do it next time.

The full list is under **What it can't see →** in the app and in [KNOWN_LIMITATIONS](judging/KNOWN_LIMITATIONS.md).

## If something goes wrong

| Symptom | What to do |
|---|---|
| `GRID data not found at …` | Clone the data repository next to Sightline, or set `STL_DATA_DIR` to its folder |
| `Analysis store not built yet` | Run `python -m sightline build` |
| `requires a different Python`, or `No module named 'zstandard'` | The Python in use is older than 3.14. Check `python --version`, then create `.venv` again with 3.14 |
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Run `Set-ExecutionPolicy -Scope Process RemoteSigned` in that window, then activate again |
| `PermissionError` at the end of a build | The app still has the database open. Stop `serve`, then build again |
| The browser shows `{"detail":"Not Found"}` | The web app is not built. Run `npm ci` and `npm run build` in `web/`, then restart `serve` |
| The first click on a team takes several seconds | Normal; the answer is stored afterwards. `python -m sightline warm` prepares the likely ones |
| Port 8765 is taken | `python -m sightline serve --port 8766` |
