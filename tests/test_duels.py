"""Opening-duel rare spots (SELF_REVIEW issues 38 and 39), on synthetic stores and hand-made callouts only.

The team's duel position is its own player's in the round's first kill: the killer when it took the opening kill,
the victim when it gave it. Positions are grouped by callout area; an area is a rare spot when the team's share of
side rounds is above other teams' share by Newcombe's interval, Bonferroni-corrected over every area the team had
a duel in, with at least 6 rounds from at least 3 games."""
import pytest

from sightline.analysis import duels, findings, stats
from sightline.analysis.scope import Scope
from sightline.catalog import callouts
from tests.synthstore import synth_store  # noqa: F401  (fixture)

MAP = "testmap"
AREAS = ["A Top", "B Main", "C Long", "Mid Top", "A Lobby", "B Lobby", "C Lobby", "Mid Bottom"]
XY = {a: (3000.0 * i, 0.0) for i, a in enumerate(AREAS)}  # callout points 30 m apart


@pytest.fixture
def calls(monkeypatch):
    table = [{"super_region": a.split()[0], "region": a.split()[1], "x": x, "y": y} for a, (x, y) in XY.items()]
    monkeypatch.setattr(callouts, "for_map", lambda m: table if m == MAP else [])


def _duel(s, g, r, team, area, won, t=20.0):
    x, y = XY[area]
    x += 37.0 * (r % 7)  # spread inside the area, well within the 10 m callout reach
    if won:
        s.kill(g, r, t, f"{team}-a", team, "opp-x", "OPP", killer_xy=(x, y), victim_xy=(x + 100, y), opening=1)
    else:
        s.kill(g, r, t, "opp-x", "OPP", f"{team}-b", team, killer_xy=(x + 100, y), victim_xy=(x, y), opening=1)


def _league(s):
    """Ten other teams attack 20 rounds each (200 rounds); 4 of their opening duels are at A Top, the rest at B Main."""
    for i in range(10):
        g, team = f"H{i}", f"L{i}"
        s.game(g, MAP, team, "OPP2")
        for r in range(1, 21):
            s.round(g, r, team, "OPP2", team)
            _duel(s, g, r, team, "A Top" if (i < 4 and r == 1) else "B Main", won=True)


def _team(s, games, at_top, others=("B Main",), rounds=15):
    """T1 attacks ``rounds`` rounds in each game; ``at_top[g]`` of them have the opening duel at A Top (the first two
    won, the third lost, and so on); the others cycle through ``others``."""
    for i, g in enumerate(games):
        s.game(g, MAP, "T1", "OPP", started_at=f"2025-01-{i + 1:02d}T00:00:00Z")
        for r in range(1, rounds + 1):
            s.round(g, r, "T1", "OPP", "T1")
            if r <= at_top[i]:
                _duel(s, g, r, "T1", "A Top", won=(r % 3 != 0), t=30.0 + r)
            else:
                _duel(s, g, r, "T1", others[r % len(others)], won=True)


def test_a_rare_spot_fires_with_its_won_share_and_league(synth_store, calls):
    s = synth_store
    _team(s, ["G1", "G2", "G3", "G4"], at_top=[3, 3, 3, 3])
    _league(s)
    s.finish()
    side = duels.opening_duels(Scope(team_id="T1", map=MAP, side="attacker"))["sides"]["attacker"]
    assert side["areas_tested"] == 2  # A Top and B Main
    (spot,) = [x for x in side["spots"] if x["area"] == "at A Top"]
    assert (spot["rate"]["k"], spot["rate"]["n"], spot["rate"]["games_k"]) == (12, 60, 4)
    assert (spot["won"]["k"], spot["won"]["n"]) == (8, 12)
    assert (spot["baseline"]["k"], spot["baseline"]["n"]) == (4, 200)
    assert spot["passes"] and spot["diff"]["tests"] == 2 and spot["diff"]["lo"] > 0

    (f,) = [f for f in findings.duel_findings("T1", MAP, None, False) if f["title"] == "Opening duels at A Top"]
    w = stats.rate(8, 12)
    assert f["statement"] == ("Their opening duel is at A Top in 12/60 attack rounds across all 4 of their games (20%), "
                              f"against 2% of other teams' attack rounds ({f['baseline']['k']}/{f['baseline']['n']}, lift 10.0). "
                              f"They won 8 of those 12 (95% CI {round(w.lo * 100)}%–{round(w.hi * 100)}%).")
    assert f["context"].startswith("A rare spot, not a habit: it is in a minority of their rounds, but well above the "
                                   "league, after allowing for the 2 areas tested (difference +18.0 points, corrected interval ")
    assert "they do not say why" in f["context"]
    assert f["counter"] == ("Expect first contact at A Top around 0:32 into the round in some of their attack rounds: it was "
                            f"there in 12 of 60, against 2% ({f['baseline']['k']}/{f['baseline']['n']}) for other teams, and they won 8 of those 12.")
    assert f["score"] == pytest.approx(f["rate"]["lo"] * findings._distinctiveness(f["lift"], f["baseline"]))
    assert f["layer"]["type"] == "duel" and sum(p["won"] for p in f["layer"]["duel"]["points"]) == 8
    assert f["rate_label"] == "attack rounds with their opening duel at A Top"
    assert f["rate_label_short"] == "rounds with opening duel here"
    assert f["evidence_total"] == 12 and f["evidence"][0]["game_id"] == "G4"  # newest first
    assert any(x["id"] == f["id"] for x in findings.findings("T1", MAP))  # ranked with the other findings
    (note,) = [x["self_scout_note"] for x in findings.duel_findings("T1", MAP, None, True) if x["id"] == f["id"]]
    lg = f["baseline"]
    assert lg["n"] > 0 and lg["k"] / lg["n"] == pytest.approx(lg["p"])
    assert note == (f"An opponent scouting you would see your opening duel at A Top in 12 of 60 attack rounds, against 2% "
                    f"of other teams' rounds ({lg['k']}/{lg['n']}); you won 8 of those 12.")  # the count since issue 51
    (kind,) = [x["self_scout_kind"] for x in findings.duel_findings("T1", MAP, None, True) if x["id"] == f["id"]]
    assert kind == "tell"  # no counted alternative spot is named (issue 48)


def test_a_spot_that_fails_only_because_of_the_correction(synth_store, calls):
    s = synth_store
    # 6 of 60 rounds at A Top in 3 games; the rest spread over the other 7 areas, so 8 areas are tested.
    _team(s, ["G1", "G2", "G3", "G4"], at_top=[2, 2, 2, 0], others=tuple(AREAS[1:]))
    _league(s)
    s.finish()
    side = duels.opening_duels(Scope(team_id="T1", map=MAP, side="attacker"))["sides"]["attacker"]
    assert side["areas_tested"] == 8
    (spot,) = [x for x in side["spots"] if x["area"] == "at A Top"]
    assert (spot["rate"]["k"], spot["rate"]["n"], spot["rate"]["games_k"]) == (6, 60, 3)
    assert stats.two_proportion_diff_corrected(6, 60, 4, 200, tests=1)["lo"] > 0  # would pass uncorrected …
    assert spot["diff"]["lo"] < 0 and not spot["passes"]  # … not after allowing for 8 areas
    assert not [f for f in findings.duel_findings("T1", MAP, None, False) if "A Top" in f["title"]]


def test_a_spot_lumped_into_one_game_fails_once_the_interval_allows_for_games(synth_store, calls):
    s = synth_store
    # 11 of 60 rounds at A Top in 3 games, but 9 of them in one game (issue 41); 8 areas tested.
    _team(s, ["G1", "G2", "G3", "G4"], at_top=[9, 1, 1, 0], others=tuple(AREAS[1:]))
    _league(s)
    s.finish()
    side = duels.opening_duels(Scope(team_id="T1", map=MAP, side="attacker"))["sides"]["attacker"]
    (spot,) = [x for x in side["spots"] if x["area"] == "at A Top"]
    assert (spot["rate"]["k"], spot["rate"]["n"], spot["rate"]["games_k"], side["areas_tested"]) == (11, 60, 3, 8)
    assert stats.two_proportion_diff_corrected(11, 60, 4, 200, tests=8)["lo"] > 0  # passes with rounds independent …
    assert spot["rate"]["deff"] > 5 and spot["diff"]["lo"] < 0 and not spot["passes"]  # … not with games allowed for
    assert spot["rate"]["lo"] < stats.wilson(11, 60)[0]


def test_a_spot_from_fewer_than_three_games_is_not_tested(synth_store, calls):
    s = synth_store
    _team(s, ["G1", "G2", "G3", "G4"], at_top=[6, 6, 0, 0])  # 12 rounds at A Top, but in 2 games
    _league(s)
    s.finish()
    side = duels.opening_duels(Scope(team_id="T1", map=MAP, side="attacker"))["sides"]["attacker"]
    assert side["areas_tested"] == 2  # still counted in the correction …
    assert not [x for x in side["spots"] if x["area"] == "at A Top"]  # … but never compared
    assert findings.duel_findings("T1", MAP, None, False) == []


def test_positions_without_a_callout_are_left_out(synth_store, calls):
    synth_store.finish()  # no plants: no site to fall back on either
    assert duels.area(MAP, *XY["A Top"]) == "at A Top"
    assert duels.area(MAP, 1500.0, 9000.0) is None  # 90 m from any callout: the distance fallback
