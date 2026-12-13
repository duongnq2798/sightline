"""Opening-duel findings (SELF_REVIEW issue 38), on synthetic stores only.

The team's duel position is its own player's in the round's first kill: the killer when it took the opening kill,
the victim when it gave it. Clusters use the setups' DBSCAN settings and minimums; the league is counted by the
same circle rule."""
import pytest

from sightline.analysis import duels, findings, stats
from sightline.analysis.scope import Scope
from tests.synthstore import synth_store  # noqa: F401  (fixture)

MAP = "testmap"
SPOT = (1000.0, 1000.0)


def _team_games(s, games, at_spot_per_game=3, rounds_per_game=5):
    """T1 attacks ``rounds_per_game`` rounds per game; in the first ``at_spot_per_game`` its opening duel is at SPOT:
    won (T1 killer) in the first two, lost (T1 victim) in the third. The other rounds' duels are 40 m away."""
    for i, g in enumerate(games):
        s.game(g, MAP, "T1", "OPP", started_at=f"2025-01-{i + 1:02d}T00:00:00Z")
        for r in range(1, rounds_per_game + 1):
            s.round(g, r, "T1", "OPP", "T1")
            near = (SPOT[0] + 20 * r, SPOT[1])
            far = (SPOT[0] + 4000.0 + 20 * r, SPOT[1])
            if r <= at_spot_per_game and r <= 2:
                s.kill(g, r, 15.0 + r, "t1-a", "T1", "opp-x", "OPP", killer_xy=near, victim_xy=(5000.0, 5000.0), opening=1)
            elif r <= at_spot_per_game:
                s.kill(g, r, 18.0, "opp-x", "OPP", "t1-b", "T1", killer_xy=(5000.0, 5000.0), victim_xy=near, opening=1)
            else:
                s.kill(g, r, 30.0, "t1-a", "T1", "opp-x", "OPP", killer_xy=far, victim_xy=(5000.0, 5000.0), opening=1)


def _league(s):
    """Two other teams attack 10 rounds each; L1's opening duel is inside T1's circle in 2 of them."""
    for i, team in enumerate(("L1", "L2")):
        g = f"H{i}"
        s.game(g, MAP, team, "OPP2")
        for r in range(1, 11):
            s.round(g, r, team, "OPP2", team)
            xy = (SPOT[0] + 30.0, SPOT[1]) if team == "L1" and r <= 2 else (9000.0, 9000.0)
            s.kill(g, r, 20.0, f"{team}-p", team, "opp2-x", "OPP2", killer_xy=xy, victim_xy=(5000.0, 5000.0), opening=1)


def test_a_repeated_opening_duel_spot_is_a_finding_with_its_won_share_and_league(synth_store):
    s = synth_store
    _team_games(s, ["G1", "G2", "G3", "G4"])
    _league(s)
    s.finish()
    (c,) = [c for c in duels.opening_duels(Scope(team_id="T1", map=MAP, side="attacker"))["sides"]["attacker"]["clusters"]
            if abs(c["x"] - SPOT[0]) < 200]
    assert (c["rate"]["k"], c["rate"]["n"], c["rate"]["games_k"]) == (12, 20, 4)
    assert (c["won"]["k"], c["won"]["n"]) == (8, 12)
    assert (c["baseline"]["k"], c["baseline"]["n"]) == (2, 20)  # other teams' rounds, same circle
    assert c["lift"] == pytest.approx(0.6 / 0.1)
    assert c["evidence_total"] == 12 and c["evidence"][0]["game_id"] == "G4"  # newest first

    (f,) = [f for f in findings.duel_findings("T1", MAP, None, False) if f["rate"]["k"] == 12]
    assert f["kind"] == "opening_duel" and f["title"].startswith("Opening duel ")
    assert "in 12/20 attack rounds across all 4 of their games (60%)" in f["statement"]
    w = stats.rate(8, 12)
    assert f"They won 8 of those 12 duels (67%, 95% CI {round(w.lo * 100)}%–{round(w.hi * 100)}%)" in f["statement"]
    assert "Most often taken by t1-a (8), t1-b (4)." in f["statement"]
    assert f["context"].startswith("Team-specific: other teams' opening duel is there in only 10% of comparable rounds (2/20).")
    assert "they do not say why" in f["context"]
    assert f["counter"].startswith("Expect first contact ") and f["counter"].endswith(
        "their opening duel was there in 12 of 20 attack rounds, and they won 8 of those 12.")
    assert f["score"] == pytest.approx(f["rate"]["lo"] * findings._distinctiveness(f["lift"], f["baseline"]))
    assert f["layer"]["type"] == "duel" and len(f["layer"]["duel"]["points"]) == 12
    assert any(x["id"] == f["id"] for x in findings.findings("T1", MAP))  # ranked with the other findings


def test_a_spot_from_fewer_than_three_games_is_not_a_finding(synth_store):
    s = synth_store
    _team_games(s, ["G1", "G2"])  # 6 of 10 rounds at the spot, but only 2 games
    _league(s)
    s.finish()
    clusters = duels.opening_duels(Scope(team_id="T1", map=MAP, side="attacker"))["sides"]["attacker"]["clusters"]
    assert any(c["rate"]["k"] == 6 and c["rate"]["games_k"] == 2 for c in clusters)  # counted …
    assert findings.duel_findings("T1", MAP, None, False) == []  # … but never ranked


def test_self_scout_note_is_a_tell_only_when_not_map_standard(synth_store):
    s = synth_store
    _team_games(s, ["G1", "G2", "G3", "G4"])
    _league(s)
    s.finish()
    (f,) = [f for f in findings.duel_findings("T1", MAP, None, True) if f["rate"]["k"] == 12]
    assert f["counter"] is None and f["self_scout_note"].startswith("This is a tell: an opponent scouting you would see your opening duel")
    assert findings.duel_context({"k": 18, "n": 20, "p": 0.9}, 1.03).startswith("Map-standard: other teams' opening duel is there in 90%")
