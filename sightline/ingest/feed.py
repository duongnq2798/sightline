"""Stream one GRID VALORANT series feed (+ its ability supplement) into normalized records.

The feed is replayed event by event. We keep only what the analysis needs:

* rounds          one row per played round (sides, winner, win type, plant, economy)
* round_players   one row per player per round (agent, primary weapon, loadout, spawn, death time)
* casts           one row per ability cast (GRID event joined with the precise supplement position/aim)
* kills           one row per kill (positions of both players, weapon, opening-kill flag)
* samples         player position samples taken from any event that carries a position

Round time ``t`` is seconds since the end of the buy phase (``round-ended-freezetime``);
casts during the buy phase therefore have negative ``t``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from sightline.catalog.weapons import primary_weapon
from sightline.ingest.discover import SeriesCatalog, catalog_from_states, iter_jsonl

iter_jsonl_zst = iter_jsonl  # reads .jsonl, .jsonl.zst, .jsonl.gz and .zip alike


def ts_ms(iso: str) -> int:
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp() * 1000)


@dataclass
class SeriesRecords:
    rounds: list[tuple] = field(default_factory=list)
    round_players: list[tuple] = field(default_factory=list)
    casts: list[tuple] = field(default_factory=list)
    kills: list[tuple] = field(default_factory=list)
    samples: list[tuple] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    catalog: SeriesCatalog | None = None  # filled when the game list is discovered from the feed


@dataclass
class _Round:
    no: int
    t0: int | None = None  # epoch ms when the buy phase ended
    sides: dict[str, str] = field(default_factory=dict)  # team_id -> attacker/defender
    loadout: dict[str, int] = field(default_factory=dict)  # team_id -> loadout value at t0
    players: dict[str, dict] = field(default_factory=dict)  # player_id -> info
    # player_id -> (x, y) in the full state at round start, before anyone moves: the spawn point. The
    # freeze-end position is not a spawn: defenders walk to their sites during the buy phase.
    start_pos: dict[str, tuple[float, float]] = field(default_factory=dict)
    winner: str | None = None
    win_type: str | None = None
    plant: tuple[float, float, float, str] | None = None  # x, y, t, planter
    first_kill_done: bool = False
    # Records are buffered with absolute timestamps and resolved when the round closes, because
    # buy-phase casts arrive before the round's time anchor (t0) is known.
    casts: list[list] = field(default_factory=list)
    kills: list[list] = field(default_factory=list)
    samples: list[list] = field(default_factory=list)


def _find_game(series_state: dict | None, game_id: str | None) -> dict | None:
    if not series_state:
        return None
    games = series_state.get("games") or []
    if game_id:
        for g in games:
            if g.get("id") == game_id:
                return g
    return games[-1] if games else None


def _pos(state: dict | None) -> tuple[float, float] | None:
    if not state:
        return None
    game = state.get("game") or {}
    p = game.get("position")
    if p and p.get("x") is not None:
        return float(p["x"]), float(p["y"])
    return None


def load_supplement(path: Path) -> dict[str, tuple]:
    """grid_event_id -> (x, y, z, vx, vy, vz, quality, sample_dt_ms, slot)."""
    out: dict[str, tuple] = {}
    if not path.exists():
        return out
    for r in iter_jsonl_zst(path):
        if not r.get("in_grid") or not r.get("grid_event_id"):
            continue
        q = r.get("quality")
        fb, fa = r.get("frame_before"), r.get("frame_after")
        dt = (fa["offset_ms"] - fb["offset_ms"]) if (fa and fb) else None
        if q == "gap_exceeded":
            # Use whichever frame is closest to the cast, as the supplement README instructs.
            frames = [fr for fr in (fb, fa) if fr]
            fr = min(frames, key=lambda f: abs(f["offset_ms"])) if frames else None
            pos, view = (fr["position"], fr["view"]) if fr else (None, None)
        else:
            ip = r.get("interpolated")
            pos, view = (ip["position"], ip["view"]) if ip else (None, None)
        if pos is None:
            continue
        out[r["grid_event_id"]] = (
            pos["x"], pos["y"], pos.get("z"), view["x"], view["y"], view["z"], q, dt, r.get("slot"),
        )
    return out


def parse_series(
    feed_path: Path,
    supplement_path: Path | None,
    series_id: str,
    valid_games: dict[tuple[int, str], int] | None,
) -> SeriesRecords:
    """valid_games maps (session, game_id) -> game_number for games listed in meta/games.csv.

    Restricting to those games drops rolled-back attempts and empty fragments automatically.
    With ``valid_games=None`` the list is discovered from the feed instead: every game is parsed, and at
    the end only games present in their session's last full seriesState are kept (``rec.catalog``).
    """
    rec = SeriesRecords()
    sup = load_supplement(supplement_path) if supplement_path else {}
    session = 0
    game_id: str | None = None
    rnd: _Round | None = None
    agents: dict[str, str] = {}  # player_id -> agent for the current game
    # (game_id, round_no) -> that round's output rows. A match restored to an earlier round replays it;
    # the replay overwrites the abandoned attempt, so no round is counted twice.
    closed: dict[tuple[int, str, int], tuple[tuple, list, list, list, list]] = {}
    discover = valid_games is None
    final_states: dict[int, dict] = {}  # session -> last full seriesState
    pending_warnings: list[tuple[int, str, str]] = []  # reported only for games that are kept
    tournament: str | None = None

    def in_scope() -> bool:
        if game_id is None:
            return False
        return discover or (session, game_id) in valid_games

    def add_sample(state: dict | None, ms: int, src: str):
        if rnd is None or not state:
            return
        p = _pos(state)
        if p is None:
            return
        rnd.samples.append([state.get("id"), state.get("teamId"), state.get("side"), ms, p[0], p[1], src])

    def snapshot_players(g: dict, ms: int, src: str):
        for team in g.get("teams") or []:
            for pl in team.get("players") or []:
                pos = pl.get("position")
                if not pos or pl.get("alive") is False or rnd is None:
                    continue
                rnd.samples.append([pl.get("id"), team.get("id"), team.get("side"), ms, float(pos["x"]), float(pos["y"]), src])

    def close_round():
        nonlocal rnd
        if rnd is None or not in_scope() or rnd.t0 is None:
            rnd = None
            return
        att = next((tid for tid, s in rnd.sides.items() if s == "attacker"), None)
        dfn = next((tid for tid, s in rnd.sides.items() if s == "defender"), None)
        if att is None or dfn is None or rnd.winner is None:
            pending_warnings.append((session, game_id, f"{series_id}/{game_id} round {rnd.no}: incomplete (sides or winner missing)"))
            rnd = None
            return
        t0 = rnd.t0

        def rel(ms: int) -> float:
            return round((ms - t0) / 1000.0, 3)

        casts: list[tuple] = []
        kills: list[tuple] = []
        samples: list[tuple] = []
        for c in rnd.casts:
            ms = c.pop()
            c[3] = c[3] or agents.get(c[1]) or rnd.players.get(c[1], {}).get("agent")
            # -> (event_id, series, game, round, player, team, side, agent, ability, slot, t,
            #     x, y, z, view_x, view_y, view_z, quality, sample_dt_ms, precise)
            casts.append((c[0], series_id, game_id, rnd.no, c[1], c[2], c[4], c[3], c[5], c[6], rel(ms), *c[8:17]))
        for k in rnd.kills:
            ms = k.pop()
            t = rel(ms)
            if k[2] in rnd.players:
                rnd.players[k[2]]["death_t"] = t
            kills.append((series_id, game_id, rnd.no, t, *k))
        for sm in rnd.samples:
            samples.append((series_id, game_id, rnd.no, sm[0], sm[1], sm[2], rel(sm[3]), sm[4], sm[5], sm[6]))
        for pid, p in rnd.players.items():
            if p.get("op_pickup_ms") is not None:
                p["op_pickup_t"] = rel(p["op_pickup_ms"])
        px, py, pt, planter = rnd.plant if rnd.plant else (None, None, None, None)
        if pt is not None:
            pt = rel(pt)
        round_row = (
            series_id, game_id, rnd.no, att, dfn, rnd.winner, rnd.win_type,
            rnd.loadout.get(att), rnd.loadout.get(dfn), px, py, pt, planter,
        )
        players = [
            (series_id, game_id, rnd.no, pid, p["team"], p["side"], p["agent"], p["weapon"],
             p["loadout"], p["spawn_x"], p["spawn_y"], p.get("death_t"), p.get("op_pickup_t"))
            for pid, p in rnd.players.items()
        ]
        key = (session, game_id, rnd.no)
        if key in closed:
            pending_warnings.append((session, game_id, f"{series_id}/{game_id} round {rnd.no}: replayed after a restore; kept the replay"))
        closed[key] = (round_row, players, casts, kills, samples)
        rnd = None

    for env in iter_jsonl_zst(feed_path):
        env_ms = ts_ms(env["occurredAt"])
        for e in env.get("events") or []:
            etype = e.get("type")
            if etype == "grid-started-feed":
                session += 1
                game_id, rnd = None, None
            elif session == 0:
                session = 1
            if e.get("includesFullState") and e.get("seriesState"):
                final_states[session] = e["seriesState"]
            if etype == "grid-started-feed":
                continue
            actor, target = e.get("actor") or {}, e.get("target") or {}
            if etype == "tournament-started-series":
                tournament = (actor.get("state") or {}).get("name") or tournament
                continue

            if etype == "series-started-game":
                close_round()
                game_id = target.get("id")
                agents = {}
                continue
            if etype in ("series-ended-game", "series-!started-game"):
                close_round()
                continue

            if etype == "game-started-round":
                close_round()
                st = target.get("state") or {}
                no = st.get("sequenceNumber")
                if no is None:
                    try:
                        no = int(str(target.get("id", "")).split("-")[-1])
                    except ValueError:
                        no = None
                rnd = _Round(no=no) if no is not None else None
                g = _find_game(e.get("seriesState"), game_id) if (rnd and e.get("includesFullState")) else None
                for team in (g or {}).get("teams") or []:
                    for pl in team.get("players") or []:
                        pos = pl.get("position") or {}
                        if pl.get("id") and pos.get("x") is not None and pos.get("y") is not None:
                            rnd.start_pos[pl["id"]] = (pos["x"], pos["y"])
                continue

            if not in_scope() or rnd is None:
                continue

            if etype == "round-ended-freezetime":
                rnd.t0 = env_ms
                g = _find_game(e.get("seriesState"), game_id) if e.get("includesFullState") else None
                if g:
                    for team in g.get("teams") or []:
                        tid = team.get("id")
                        rnd.sides[tid] = team.get("side")
                        total = 0
                        for pl in team.get("players") or []:
                            if pl.get("participationStatus") == "inactive":
                                continue  # benched roster entry: no agent, no position, not playing
                            pid = pl.get("id")
                            agent = (pl.get("character") or {}).get("id")
                            if agent:
                                agents[pid] = agent
                            items = [it.get("id") for it in ((pl.get("inventory") or {}).get("items") or [])]
                            lv = int(pl.get("loadoutValue") or 0)
                            total += lv
                            spawn = rnd.start_pos.get(pid, (None, None))
                            rnd.players[pid] = {
                                "team": tid, "side": team.get("side"), "agent": agents.get(pid),
                                "weapon": primary_weapon(items), "loadout": lv,
                                "spawn_x": spawn[0], "spawn_y": spawn[1],
                            }
                        rnd.loadout[tid] = total
                    snapshot_players(g, env_ms, "freeze_end")
                continue

            astate, tstate = actor.get("state") or {}, target.get("state") or {}

            if etype == "player-used-ability":
                pid = actor.get("id")
                g2d = _pos(astate)
                s = sup.get(e.get("id"))
                if s:
                    x, y, z, vx, vy, vz, q, dt, slot = s
                    precise = 1
                elif g2d:
                    (x, y), z, vx, vy, vz, q, dt, slot, precise = g2d, None, None, None, None, "grid_only", None, None, 0
                else:
                    continue
                # [event_id, player, team, agent, side, ability, slot, (t), x, y, z, vx, vy, vz, quality, dt, precise, ms]
                rnd.casts.append([
                    e.get("id"), pid, astate.get("teamId"), agents.get(pid), astate.get("side"),
                    target.get("id"), slot, None, x, y, z, vx, vy, vz, q, dt, precise, env_ms,
                ])
                add_sample(astate, env_ms, "ability")
            elif etype == "player-killed-player":
                kp, vp = _pos(astate), _pos(tstate)
                wk = ((actor.get("stateDelta") or {}).get("game") or {}).get("weaponKills") or {}
                weapon = next(iter(wk.keys()), None)
                first = 0 if rnd.first_kill_done else 1
                rnd.first_kill_done = True
                rnd.kills.append([
                    actor.get("id"), astate.get("teamId"), target.get("id"), tstate.get("teamId"), weapon,
                    kp[0] if kp else None, kp[1] if kp else None, vp[0] if vp else None, vp[1] if vp else None,
                    first, env_ms,
                ])
                add_sample(astate, env_ms, "kill")
                add_sample(tstate, env_ms, "death")
            elif etype == "player-damaged-player":
                add_sample(astate, env_ms, "damage_dealt")
                add_sample(tstate, env_ms, "damage_taken")
            elif etype == "player-pickedUp-item":
                if target.get("id") == "operator":
                    pl = rnd.players.get(actor.get("id"))
                    if pl is not None and pl.get("op_pickup_ms") is None:
                        pl["op_pickup_ms"] = env_ms
                add_sample(astate, env_ms, "pickup")
            elif etype == "player-completed-plantBomb":
                p = _pos(astate)
                if p:
                    rnd.plant = (p[0], p[1], env_ms, actor.get("id"))
                g = _find_game(e.get("seriesState"), game_id) if e.get("includesFullState") else None
                if g:
                    snapshot_players(g, env_ms, "plant_snapshot")
            elif etype == "team-won-round":
                rnd.winner = actor.get("id")
            elif etype == "game-ended-round":
                st = target.get("state") or {}
                for team in st.get("teams") or []:
                    if team.get("won"):
                        rnd.winner = team.get("id")
                        rnd.win_type = team.get("winType") or rnd.win_type
                close_round()
    close_round()
    keep: set[tuple[int, str]] | None = None
    if discover:
        rec.catalog = catalog_from_states(series_id, final_states, tournament)
        keep = {(g["session"], g["game_id"]) for g in rec.catalog.games}
    rec.warnings = [w for sess, gid, w in pending_warnings if keep is None or (sess, gid) in keep]
    for (sess, gid, _), (round_row, players, casts, kills, samples) in closed.items():
        if keep is not None and (sess, gid) not in keep:
            continue  # a game that was rolled back, or a fragment the final state does not list
        rec.rounds.append(round_row)
        rec.round_players.extend(players)
        rec.casts.extend(casts)
        rec.kills.extend(kills)
        rec.samples.extend(samples)
    return rec
