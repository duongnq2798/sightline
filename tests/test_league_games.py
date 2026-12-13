"""Every league baseline counts the same games as the scouted team: low-rate games included (SELF_REVIEW issue 33).

``low_rate`` marks the 1 Hz ability supplement; plant and engagement positions come from the GRID events
themselves. Synthetic store only."""
import pytest

from sightline.analysis import attack, findings, operator
from tests.synthstore import synth_store  # noqa: F401  (fixture)


def _op_round(s, game, rnd, team, x):
    s.round(game, rnd, "OPP", team, team)
    s.player(game, rnd, f"{team}-op", team, "defender", weapon="operator", spawn=(0.0, 0.0))
    s.player(game, rnd, "OPP-x", "OPP", "attacker", spawn=(1000.0, 0.0))
    s.sample(game, rnd, f"{team}-op", team, "defender", 5.0, x, 0.0)


def test_league_plants_include_low_rate_games(synth_store):
    s = synth_store
    s.game("G1", "testmap", "T1", "T2")
    s.game("G2", "testmap", "T3", "T2", low_rate=1)
    s.round("G1", 2, "T1", "T2", "T1", plant=(0.0, 0.0, 40.0))
    s.round("G2", 2, "T3", "T2", "T3", plant=(6000.0, 0.0, 40.0))
    s.round("G2", 3, "T3", "T2", "T3", plant=(6000.0, 0.0, 41.0))
    s.finish()
    teams = sorted(r["att_team"] for r in attack._league_rounds("testmap"))
    assert teams == ["T1", "T3", "T3"]  # the low-rate game's two plants are in the league


def test_league_operator_medians_include_low_rate_games(synth_store):
    s = synth_store
    s.game("G1", "testmap", "OPP", "T1")
    s.game("G2", "testmap", "OPP", "T9", low_rate=1)
    for r in range(1, 21):  # 20 positions each: the minimum for a team to be ranked
        _op_round(s, "G1", r, "T1", 200.0)
        _op_round(s, "G2", r, "T9", 700.0)
    s.finish()
    med = operator.league_team_medians("testmap", "defender")
    assert set(med) == {"T1", "T9"}
    assert med["T9"] == (pytest.approx(0.7), 20)


# --- a lean's lower bound and the league share never print as equal -------------------------------------------

def _economy(lo, league_p, chance=1 / 3):
    r = {"k": 6, "n": 9, "p": 6 / 9, "lo": lo, "hi": 0.9, "confidence": "medium", "games_k": 3, "games_n": 4}
    lg = {"k": 147, "n": 419, "p": league_p, "lo": 0.3, "hi": 0.4, "confidence": "medium"}
    return {"pistol": {"rounds": 12, "planted": 9, "no_plant": 3, "sites": {"S3": r}, "chance": chance,
                       "league": {"S3": lg}, "leans": ["S3"], "tests": 12, "lean_bound": {"S3": lo},
                       "predictability": 0.3, "plant_timing": {},
                       "site_win": {}, "evidence": {}, "evidence_total": {}}}


def test_a_lower_bound_and_league_share_equal_at_whole_percent_get_one_decimal():
    (f,) = findings.attack_site_findings(_economy(lo=0.3542, league_p=0.3508), self_scout=False, site_names={"S3": "C site"})
    assert "lower bound (35.4%), corrected for the 12 economy-site cells tested" in f["context"]
    assert "the league plants C site in 35.1% of pistol plants" in f["statement"]
    assert "chance is 33.3%" in f["statement"]


def test_distinct_whole_percents_are_printed_as_before():
    (f,) = findings.attack_site_findings(_economy(lo=0.41, league_p=0.30), self_scout=False, site_names={"S3": "C site"})
    assert "lower bound (41%)" in f["context"] and "in 30% of pistol plants" in f["statement"] and "chance is 33%" in f["statement"]
