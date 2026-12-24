# HTTP API

`python -m sightline serve` starts the API and the web app at `http://127.0.0.1:8765`. All routes are `GET` and return JSON. Nothing can be changed through the API: the store is opened read-only.

While the server runs, FastAPI also lists the routes at [`/docs`](http://127.0.0.1:8765/docs) (that page loads its viewer from a CDN, so it needs internet) and the schema at `/openapi.json`. In PyCharm, [`api.http`](../api.http) calls every route and checks the answers.

**Access.** There is no login, and none is needed: by default the server accepts connections from this computer only. Do not start it with `--host 0.0.0.0` on a shared network; that would show licensed data to anyone who can reach it.

## Routes

| Route | Returns |
|---|---|
| `/api/health` | Whether the store exists, the version, the folders in use |
| `/api/meta` | Build time, totals, maps, teams, home teams and their opponents, `analysis_version` |
| `/api/teams/{team_id}` | Maps played, players with their agents, the last 20 games |
| `/api/map/{map}` | Floor plan (a grid of bytes, base64), spawns, plant sites with letters |
| `/api/scope` | How many games a selection covers, and from when to when |
| `/api/findings` | Ranked findings and the short summary of what differs from the league |
| `/api/setups` | Every repeated utility setup, ranked or not |
| `/api/operator` | Operator use, holders and positions for each side |
| `/api/attack` | Plant sites for each kind of buy |
| `/api/round/{game_id}/{round_no}` | Everything recorded in one round |
| `/api/catalog/abilities` | Each ability with its name, class and agents |

Map names are lower case: `haven`, `lotus`, `ascent`. Team IDs are GRID's and are listed by `/api/meta`; Cloud9 is `79`, NRG is `97`.

## Parameters

| Parameter | Used by | Values |
|---|---|---|
| `team` | scope, findings, setups, operator, attack | Team ID, required |
| `map` | the same | Map name, required |
| `last_n` | the same | 1 to 200: only the team's last n games on that map |
| `since` | the same | `YYYY-MM-DD`: only games from that day on |
| `self_scout` | findings | `true` addresses the findings to the team itself |
| `side` | setups, operator | `attacker` or `defender`; both when left out |
| `classes` | setups | Comma-separated: `placeable`, `thrown`, `recon`, `smoke`, `stall`, `flash`, `damage`, `mobility`, `support`, `ultimate`, `other`. Default `placeable,thrown` |
| `min_rounds` | setups | 2 to 20, default 3: the fewest rounds a setup must be seen in |
| `exclude_low_rate` | setups, operator | `true` leaves out the team's games recorded at the lower sampling rate |

## Example

```bash
curl "http://127.0.0.1:8765/api/findings?team=97&map=haven"
```

One finding, shortened (`…` marks what was cut):

```json
{
  "findings": [
    {
      "id": "setup:def-toxic-screen-2843--8358",
      "kind": "utility_setup",
      "class": "smoke",
      "side": "defender",
      "title": "Toxic Screen lineup at A Sewer",
      "statement": "s0m (Viper) uses Toxic Screen from the same spot at A Sewer (14 m from B site) in 30/41 defense rounds on Viper …",
      "rate": { "k": 30, "n": 41, "p": 0.7317, "lo": 0.4392, "hi": 0.9047, "confidence": "medium", "games_k": 3, "games_n": 4, "…": "…" },
      "baseline": { "k": 66, "n": 1458, "p": 0.0453, "…": "…" },
      "area_baseline": { "k": 176, "n": 1458, "p": 0.1207, "radius": 800.0, "…": "…" },
      "lift": 16.16,
      "area_lift": 6.06,
      "label": "team_specific",
      "counter": "…",
      "evidence": ["…"],
      "evidence_total": 30
    }
  ],
  "summary": { "lines": ["…"], "empty": null, "rule": "…" }
}
```

How to read the numbers:

- `k` of `n` rounds; `p` is the share, `lo` and `hi` the ends of its 95% interval.
- `baseline` is every other team in comparable rounds, in the same circle. `area_baseline` is the same in a circle of at least 8 m. `radius` is in centimetres.
- `lift` is this team's share divided by the league's. Operator position findings have no `baseline` or `lift`; they compare medians.
- `label`, on utility setups only, is `team_specific`, `spot_only`, `between`, `map_standard`, or `null` when there are fewer than 20 league rounds to compare with.
- `confidence` keeps its first name but says how often the habit happens, not how sure the count is: `high` when `lo` is at least 50%, `medium` from 25%, `low` below that, `insufficient` under 6 rounds.
- `counter` is `null` in self-scout and where there is nothing to act on.
- `evidence` lists the rounds, capped at 40 or 60 (newest first for setups and opening duels); `evidence_total` is the full number. Each entry has the `game_id` and `round_no` to pass to `/api/round`.

Times are in seconds from the end of the buy phase, so a cast before the barriers drop is negative. Positions are GRID's world coordinates in centimetres.

## Errors

Errors are JSON with a `detail` field: a sentence, or for 422 a list that names each bad parameter.

| Status | When | Example |
|---|---|---|
| 400 | A side that does not exist, or no valid class in `classes` (an unknown one among valid ones is ignored) | `side must be attacker or defender` |
| 404 | Unknown team, map, round or route | `Unknown map: no valid game on 'Haven' in the store` |
| 422 | A missing or malformed parameter | `last_n=0`, `since=2025-02-30` |
| 503 | The store has not been built | `Analysis store not built yet. Run: python -m sightline build` |

A known team on a map it never played is not an error: it gets an empty list.

## Speed and caching

The first request for a team and map computes for 3–8 seconds. The answer is then kept in memory and in `.cache/results/`, and later requests take about 50 ms. Rebuilding the store or raising `ANALYSIS_VERSION` in `sightline/api/cache.py` makes the old answers unused. Health, round replays and the ability list are read directly each time.
