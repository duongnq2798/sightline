"""HTTP API and static web app.

    python -m sightline serve      # http://127.0.0.1:8765
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import AfterValidator

from sightline import __version__, config
from sightline.analysis import attack, findings, maps, operator, setups, store
from sightline.analysis.scope import Scope, team_games
from sightline.api.cache import ANALYSIS_VERSION, cached
from sightline.catalog import abilities as cat

# Validation lives in Annotated so the defaults stay plain values: `sightline warm` calls these functions directly.
LastN = Annotated[int | None, Query(ge=1, le=200)]


def _calendar_date(v: str | None) -> str | None:
    """A real calendar day, YYYY-MM-DD (the scope compares it with game start times as text), or 422."""
    if v is not None:
        date.fromisoformat(v)  # ValueError for 2025-02-30 → 422
    return v


# Every route that takes a since uses this (SELF_REVIEW issue 49): a malformed date is 422, never an empty result
# that reads as "nothing clears the bar". No route takes an until.
Since = Annotated[str | None, Query(pattern=r"^\d{4}-\d{2}-\d{2}$"), AfterValidator(_calendar_date)]

app = FastAPI(title="Sightline API", version=__version__)

WEB_DIST = config.PROJECT_ROOT / "web" / "dist"


def _need_store():
    if not store.db_path().exists():
        raise HTTPException(503, "Analysis store not built yet. Run: python -m sightline build")


@app.get("/api/health")
def health():
    ok = store.db_path().exists()
    return {"ok": ok, "version": __version__, "data_dir": str(config.DATA_DIR), "store": str(store.db_path())}


@app.get("/api/meta")
def meta():
    _need_store()

    def compute():
        info = {r["key"]: r["value"] for r in store.rows("SELECT key, value FROM build_info")}
        map_rows = store.rows("""SELECT map, COUNT(*) games FROM games WHERE valid = 1 GROUP BY map ORDER BY games DESC""")
        teams = store.rows("""
            SELECT t.team_id, t.name, t.series_count, t.events,
                   (SELECT MAX(g.started_at) FROM games g WHERE g.team1_id = t.team_id OR g.team2_id = t.team_id) last_played,
                   (SELECT COUNT(*) FROM games g WHERE (g.team1_id = t.team_id OR g.team2_id = t.team_id) AND g.valid = 1) games
            FROM teams t ORDER BY last_played DESC""")
        for t in teams:
            t["is_cloud9"] = t["team_id"] in config.CLOUD9_TEAMS
            t["circuit"] = "Game Changers" if "Game Changers" in (t["events"] or "") else ("VCT" if t["events"] else "Other")
        dates = store.one("SELECT MIN(started_at) first, MAX(started_at) last FROM games WHERE valid = 1")
        # What the views analyse: valid games only (rolled-back games are in the store but never used).
        valid = "JOIN games g ON g.game_id = x.game_id AND g.valid = 1"
        analysed = {"series": store.scalar("SELECT COUNT(DISTINCT series_id) FROM games WHERE valid = 1"),
                    "games": store.scalar("SELECT COUNT(*) FROM games WHERE valid = 1"),
                    **{t: store.scalar(f"SELECT COUNT(*) FROM {t} x {valid}") for t in ("rounds", "casts", "kills")}}
        c9 = list(config.CLOUD9_TEAMS)
        ph = ",".join("?" * len(c9))
        opponents = store.rows(f"""
            SELECT CASE WHEN team1_id IN ({ph}) THEN team2_id ELSE team1_id END team_id,
                   CASE WHEN team1_id IN ({ph}) THEN team1_id ELSE team2_id END vs, COUNT(*) games, MAX(started_at) last
            FROM games WHERE valid = 1 AND (team1_id IN ({ph}) OR team2_id IN ({ph}))
            GROUP BY 1, 2 ORDER BY games DESC, last DESC""", tuple(c9) * 4)
        return {
            "build": {"built_at": info.get("built_at"), "series": int(info.get("series_processed") or 0),
                      "source": "own" if (info.get("source") or "").startswith("feed folder") else "starter"},
            "home": {"label": config.HOME_LABEL},
            "maps": map_rows,
            "teams": teams,
            "cloud9": [{"team_id": k, "name": v} for k, v in config.CLOUD9_TEAMS.items()],
            "cloud9_opponents": opponents,
            "date_range": dates,
            "analysed": analysed,
            # Everything the build wrote, rolled-back games included: label these as built, never as analysed.
            "built_totals": {t: store.scalar(f"SELECT COUNT(*) FROM {t}") for t in ("games", "rounds", "casts", "kills")},
            "utility_classes": cat.UTILITY_CLASSES,
        }
    # The analysis version is added outside the cached payload: it is the running code's, so it is never read back
    # from a cache file (whose key already carries the version) and adding it needed no recompute of any result.
    return {**cached("meta", {"home": sorted(config.HOME_TEAMS.items())}, compute), "analysis_version": ANALYSIS_VERSION}


@app.get("/api/teams/{team_id}")
def team_overview(team_id: str):
    _need_store()

    def compute():
        t = store.one("SELECT * FROM teams WHERE team_id = ?", (team_id,))
        if not t:
            raise HTTPException(404, "Unknown team")
        games = store.rows("""
            SELECT g.*, s.event, s.stage FROM games g JOIN series s ON s.series_id = g.series_id
            WHERE (g.team1_id = ? OR g.team2_id = ?) AND g.valid = 1 ORDER BY g.started_at DESC""", (team_id, team_id))
        by_map: dict[str, dict] = defaultdict(lambda: {"games": 0, "wins": 0, "last": None})
        for g in games:
            m = by_map[g["map"]]
            m["games"] += 1
            m["wins"] += 1 if g["winner_team_id"] == team_id else 0
            m["last"] = max(m["last"] or "", g["started_at"] or "")
        # Valid games only, like the team's own game count. A player's games are their distinct games for the
        # team, not the largest per-agent count (a player on eight agents played more games than any one of them).
        valid = "JOIN games g ON g.game_id = rp.game_id AND g.valid = 1"
        roster = store.rows(f"""
            SELECT rp.player_id, p.name, rp.agent, COUNT(DISTINCT rp.game_id) games
            FROM round_players rp {valid} LEFT JOIN players p ON p.player_id = rp.player_id
            WHERE rp.team_id = ? GROUP BY rp.player_id, rp.agent ORDER BY games DESC""", (team_id,))
        totals = {r["player_id"]: r["games"] for r in store.rows(f"""
            SELECT rp.player_id, COUNT(DISTINCT rp.game_id) games FROM round_players rp {valid}
            WHERE rp.team_id = ? GROUP BY rp.player_id""", (team_id,))}
        players: dict[str, dict] = {}
        for r in roster:
            p = players.setdefault(r["player_id"], {"player_id": r["player_id"], "name": r["name"],
                                                    "games": totals[r["player_id"]], "agents": []})
            p["agents"].append({"agent": r["agent"], "games": r["games"]})
        recent = [{"game_id": g["game_id"], "date": (g["started_at"] or "")[:10], "map": g["map"], "event": g["event"],
                   "opponent": g["team2_name"] if g["team1_id"] == team_id else g["team1_name"],
                   "won": g["winner_team_id"] == team_id} for g in games[:20]]
        return {
            "team": {**t, "is_cloud9": team_id in config.CLOUD9_TEAMS},
            "maps": sorted([{"map": k, **v} for k, v in by_map.items()], key=lambda m: -m["games"]),
            "players": sorted(players.values(), key=lambda p: -p["games"])[:12],
            "recent": recent,
            "games": len(games),
        }
    return cached("team", {"team": team_id}, compute)


@app.get("/api/map/{map_name}")
def map_geometry(map_name: str):
    _need_store()

    def compute():
        try:
            r = maps.raster(map_name)
        except LookupError as e:
            raise HTTPException(404, str(e))
        return {**r, "spawns": maps.spawns(map_name), "sites": maps.sites(map_name)}
    return cached("map", {"map": map_name}, compute)


def _need_team_map(team: str, map_name: str) -> None:
    """404 with a plain message for a team or map not in the store (SELF_REVIEW issue 43), so a typo is not read as
    "no tendency clears the bar". A known team on a known map it never played still gets an empty 200."""
    if not store.one("SELECT 1 FROM teams WHERE team_id = ?", (team,)):
        raise HTTPException(404, f"Unknown team: no team with id {team!r} in the store")
    if not store.one("SELECT 1 FROM games WHERE map = ? AND valid = 1 LIMIT 1", (map_name,)):
        raise HTTPException(404, f"Unknown map: no valid game on {map_name!r} in the store")


def _scope(team: str, map_name: str, side: str | None, since: str | None, last_n: int | None, exclude_low_rate: bool) -> Scope:
    if side not in (None, "", "attacker", "defender"):
        raise HTTPException(400, "side must be attacker or defender")
    return Scope(team_id=team, map=map_name, side=side or None, since=since or None,
                 last_n_games=last_n or None, include_low_rate=not exclude_low_rate)


@app.get("/api/findings")
def get_findings(team: str, map: str, since: Since = None, self_scout: bool = False,
                 last_n: LastN = None):
    _need_store()
    _need_team_map(team, map)
    return cached("findings", {"t": team, "m": map, "s": since, "self": self_scout, "n": last_n},
                  lambda: _findings_payload(team, map, since, self_scout, last_n))


def _findings_payload(team: str, map_name: str, since: str | None, self_scout: bool, last_n: int | None) -> dict:
    fs = findings.findings(team, map_name, since=since, self_scout=self_scout, last_n=last_n)
    # The board's short per-map summary of what differs from the league (issue 50), from these findings only.
    return {"findings": fs, "summary": findings.league_summary(fs)}


@app.get("/api/scope")
def get_scope(team: str, map: str, since: Since = None, last_n: LastN = None):
    """The games a scoped analysis uses: count and date range, for the header's top line."""
    _need_store()
    _need_team_map(team, map)
    sc = _scope(team, map, None, since, last_n, False)

    def compute():
        sd = team_games(sc)
        dates = sorted(g["date"] for g in sd.games if g["date"])
        total = len(team_games(Scope(team_id=team, map=map)).games)
        return {"games": len(sd.games), "games_all": total, "first": dates[0] if dates else None,
                "last": dates[-1] if dates else None, "last_n": last_n}
    return cached("scope", sc.__dict__, compute)


@app.get("/api/setups")
def get_setups(team: str, map: str, side: str | None = None, classes: str = ",".join(cat.DEVICE_CLASSES), since: Since = None,
               last_n: LastN = None, exclude_low_rate: bool = False, min_rounds: Annotated[int, Query(ge=2, le=20)] = 3):
    _need_store()
    _need_team_map(team, map)
    cls = tuple(sorted(c for c in classes.split(",") if c in cat.UTILITY_CLASSES))
    if not cls:
        raise HTTPException(400, "no valid utility class")
    sc = _scope(team, map, side, since, last_n, exclude_low_rate)
    return cached("setups", {**sc.__dict__, "c": cls, "mr": min_rounds},
                  lambda: setups.detect_setups(sc, classes=cls, min_rounds=min_rounds))


@app.get("/api/operator")
def get_operator(team: str, map: str, side: str | None = None, since: Since = None, last_n: LastN = None,
                 exclude_low_rate: bool = False):
    _need_store()
    _need_team_map(team, map)
    sc = _scope(team, map, side, since, last_n, exclude_low_rate)
    return cached("operator", sc.__dict__, lambda: operator.profile(sc))


@app.get("/api/attack")
def get_attack(team: str, map: str, since: Since = None, last_n: LastN = None):
    _need_store()
    _need_team_map(team, map)
    sc = _scope(team, map, None, since, last_n, False)
    return cached("attack", sc.__dict__, lambda: attack.attack_patterns(sc))


@app.get("/api/round/{game_id}/{round_no}")
def round_replay(game_id: str, round_no: int):
    """Everything recorded in one round, so any piece of evidence can be inspected at the source."""
    _need_store()
    r = store.one("SELECT * FROM rounds WHERE game_id = ? AND round_no = ?", (game_id, round_no))
    if not r:
        raise HTTPException(404, "Unknown round")
    g = store.one("SELECT g.*, s.event, s.stage FROM games g JOIN series s ON s.series_id = g.series_id WHERE g.game_id = ?", (game_id,))
    names = {p["player_id"]: p["name"] for p in store.rows(
        "SELECT p.player_id, p.name FROM players p WHERE p.player_id IN (SELECT player_id FROM round_players WHERE game_id = ? AND round_no = ?)",
        (game_id, round_no))}
    players = store.rows("SELECT * FROM round_players WHERE game_id = ? AND round_no = ?", (game_id, round_no))
    for p in players:
        p["name"] = names.get(p["player_id"], p["player_id"])
    casts = store.rows("""SELECT player_id, team_id, side, agent, ability, t, x, y, view_x, view_y, quality, precise
                          FROM casts WHERE game_id = ? AND round_no = ? ORDER BY t""", (game_id, round_no))
    for c in casts:
        c["ability_name"] = cat.display_name(c["ability"])
        c["class"] = cat.classify(c["ability"])
        c["player"] = names.get(c["player_id"], c["player_id"])
    kills = store.rows("SELECT * FROM kills WHERE game_id = ? AND round_no = ? ORDER BY t", (game_id, round_no))
    for k in kills:
        k["killer"] = names.get(k["killer_id"], k["killer_id"])
        k["victim"] = names.get(k["victim_id"], k["victim_id"])
    samples = store.rows("SELECT player_id, team_id, side, t, x, y, src FROM samples WHERE game_id = ? AND round_no = ? ORDER BY t",
                         (game_id, round_no))
    team_names = {g["team1_id"]: g["team1_name"], g["team2_id"]: g["team2_name"]}
    return {"game": {**g, "date": (g["started_at"] or "")[:10]}, "round": {**r, "att_name": team_names.get(r["att_team"]),
            "def_name": team_names.get(r["def_team"]), "winner_name": team_names.get(r["winner"])},
            "players": players, "casts": casts, "kills": kills, "samples": samples}


@app.get("/api/catalog/abilities")
def ability_catalog():
    _need_store()
    used = store.rows("SELECT ability, agent, COUNT(*) n FROM casts GROUP BY ability, agent ORDER BY n DESC")
    seen: dict[str, dict] = {}
    for u in used:
        a = seen.setdefault(u["ability"], {"ability": u["ability"], "name": cat.display_name(u["ability"]),
                                           "class": cat.classify(u["ability"]), "agents": Counter()})
        a["agents"][u["agent"]] += u["n"]
    return [{**a, "agents": dict(a["agents"])} for a in seen.values()]


# Any other /api/ path is an API error, never the app's HTML (issue 57). Registered after every API route and before
# the web app's catch-all, so known routes still match first.
@app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"],
               include_in_schema=False)
def api_not_found(path: str):
    return JSONResponse({"detail": f"No API route at /api/{path}"}, status_code=404)


# ---- static web app (built by `npm run build` in web/) ----
if WEB_DIST.exists():
    app.mount("/assets", StaticFiles(directory=WEB_DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        f = (WEB_DIST / path).resolve()
        if path and f.is_file() and WEB_DIST in f.parents:
            return FileResponse(f)
        # index.html names the hashed asset files of the current build: never serve a stale copy after a rebuild.
        return FileResponse(WEB_DIST / "index.html", headers={"Cache-Control": "no-cache"})
