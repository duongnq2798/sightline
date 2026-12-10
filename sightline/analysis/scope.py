"""Scope = which games and rounds an analysis is allowed to look at.

Every analysis takes a Scope, so that filters (team, map, side, date window, data quality) apply the same way
everywhere and the denominators shown to coaches are always explicit."""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property

from sightline.analysis import store


@dataclass(frozen=True)
class Scope:
    team_id: str
    map: str
    side: str | None = None  # "attacker" | "defender" | None for both
    since: str | None = None  # ISO date, inclusive
    until: str | None = None
    include_invalid: bool = False
    include_low_rate: bool = True  # VCT Americas 2025: 1 Hz movement, less precise cast positions
    last_n_games: int | None = None

    def key(self) -> tuple:
        return (self.team_id, self.map, self.side, self.since, self.until, self.include_invalid,
                self.include_low_rate, self.last_n_games)


@dataclass
class ScopeData:
    scope: Scope
    games: list[dict] = field(default_factory=list)

    @cached_property
    def game_ids(self) -> list[str]:
        return [g["game_id"] for g in self.games]

    @cached_property
    def game_by_id(self) -> dict[str, dict]:
        return {g["game_id"]: g for g in self.games}

    @cached_property
    def rounds(self) -> list[dict]:
        """Rounds this team played in scope, with the team's side and whether it won."""
        if not self.game_ids:
            return []
        q = ",".join("?" * len(self.game_ids))
        rs = store.rows(f"SELECT * FROM rounds WHERE game_id IN ({q}) ORDER BY game_id, round_no", self.game_ids)
        t = self.scope.team_id
        out = []
        for r in rs:
            side = "attacker" if r["att_team"] == t else ("defender" if r["def_team"] == t else None)
            if side is None:
                continue
            if self.scope.side and side != self.scope.side:
                continue
            r["side"] = side
            r["won"] = r["winner"] == t
            r["opp_team"] = r["def_team"] if side == "attacker" else r["att_team"]
            out.append(r)
        return out

    @cached_property
    def round_keys(self) -> set[tuple[str, int]]:
        return {(r["game_id"], r["round_no"]) for r in self.rounds}

    @cached_property
    def round_by_key(self) -> dict[tuple[str, int], dict]:
        return {(r["game_id"], r["round_no"]): r for r in self.rounds}


def team_games(scope: Scope) -> ScopeData:
    where = ["g.map = ?", "(g.team1_id = ? OR g.team2_id = ?)"]
    params: list = [scope.map, scope.team_id, scope.team_id]
    if not scope.include_invalid:
        where.append("g.valid = 1")
    if not scope.include_low_rate:
        where.append("g.low_rate = 0")
    if scope.since:
        where.append("g.started_at >= ?")
        params.append(scope.since)
    if scope.until:
        where.append("g.started_at <= ?")
        params.append(scope.until + "T23:59:59Z" if len(scope.until) == 10 else scope.until)
    sql = f"""
        SELECT g.*, s.event, s.stage FROM games g JOIN series s ON s.series_id = g.series_id
        WHERE {' AND '.join(where)} ORDER BY g.started_at DESC"""
    games = store.rows(sql, params)
    if scope.last_n_games:
        games = games[: scope.last_n_games]
    for g in games:
        g["opponent_id"] = g["team2_id"] if g["team1_id"] == scope.team_id else g["team1_id"]
        g["opponent"] = g["team2_name"] if g["team1_id"] == scope.team_id else g["team1_name"]
        g["date"] = (g["started_at"] or "")[:10]
    return ScopeData(scope=scope, games=games)


def round_ref(sd: ScopeData, game_id: str, round_no: int) -> dict:
    g = sd.game_by_id.get(game_id, {})
    r = sd.round_by_key.get((game_id, round_no), {})
    return {"game_id": game_id, "round_no": round_no, "date": g.get("date"), "opponent": g.get("opponent"),
            "event": g.get("event"), "won": r.get("won"), "side": r.get("side")}
