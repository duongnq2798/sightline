"""Capped evidence lists carry their total (SELF_REVIEW issue 14). Synthetic inputs only.

Caps are lowered with monkeypatch so a handful of synthetic rounds is enough to cut a list."""
from sightline.analysis import attack, findings, operator, setups, stats
from sightline.analysis.scope import Scope
from sightline.catalog import abilities as cat
from tests.synthstore import synth_store  # noqa: F401  (fixture)


def _plants(n, site="S1"):
    return [{"round_no": 2 + i + (1 if 2 + i >= 13 else 0), "att_loadout": 20000, "plant_t": 40.0, "won": True,
             "site": site, "game_id": "G1"} for i in range(n)]


def test_attack_evidence_is_capped_and_the_total_is_kept(monkeypatch):
    monkeypatch.setattr(attack, "MAX_EVIDENCE", 5)
    out = attack.summarise(_plants(9), ["S1", "S2"], lambda r: r["site"], {}, ref=lambda r: {"round_no": r["round_no"]})
    assert len(out["full"]["evidence"]["S1"]) == 5
    assert out["full"]["evidence_total"]["S1"] == 9


def test_attack_finding_reports_the_total():
    b = {"planted": 50, "rounds": 50, "no_plant": 0, "chance": 0.5, "leans": ["S1"], "predictability": 0.5,
         "sites": {"S1": stats.rate(45, 50).as_dict()}, "league": {"S1": stats.rate(50, 100).as_dict()},
         "plant_timing": {}, "evidence": {"S1": [{}] * 40}, "evidence_total": {"S1": 45}}
    (f,) = findings.attack_site_findings({"full": b}, self_scout=False)
    assert len(f["evidence"]) == 40 and f["evidence_total"] == 45


def test_early_operator_finding_reports_the_total():
    pr = {"split": 20.0, "op_rounds": 60, "before": stats.rate(50, 60).as_dict(), "after": stats.rate(5, 60).as_dict(),
          "before_evidence": [{}] * 40, "before_evidence_total": 50}
    c = {"x": 0.0, "y": 0.0, "radius": 300.0, "near_site": None, "site_distance_cm": None, "players": [], "presence": pr}
    f = findings.early_operator_finding("defender", {"time_buckets": [{"clusters": [c]}], "aggression": None}, False)
    assert f["evidence_total"] == 50


def _op_store(s, n_bought, n_picked=0):
    s.game("G1", "testmap", "T1", "OPP")
    for r in range(1, n_bought + n_picked + 1):
        s.round("G1", r, "OPP", "T1", "T1")
        bought = r <= n_bought
        s.player("G1", r, "p-op", "T1", "defender", weapon="operator" if bought else "vandal",
                 op_pickup_t=None if bought else 30.0, spawn=(0.0, 0.0))
        s.player("G1", r, "p-x", "OPP", "attacker", spawn=(1000.0, 0.0))
        s.sample("G1", r, "p-op", "T1", "defender", 35.0 if not bought else 5.0, 300.0, 0.0)
    s.finish()


def test_operator_usage_rounds_are_listed_with_their_total(synth_store, monkeypatch):
    monkeypatch.setattr(operator, "MAX_EVIDENCE", 4)
    monkeypatch.setattr(stats, "MIN_GAMES", 1)  # one-game fixture
    _op_store(synth_store, n_bought=6, n_picked=2)
    d = operator.profile(Scope(team_id="T1", map="testmap", side="defender"))["sides"]["defender"]
    assert d["op_rate"]["k"] == 6
    assert d["op_rate_evidence_total"] == 6 and len(d["op_rate_evidence"]) == 4
    assert d["possession_shifts_total"] == 2
    usage = [f for f in findings._operator_findings("T1", "testmap", None, False) if f["kind"] == "operator_usage"]
    (f,) = usage
    assert len(f["evidence"]) == 4 and f["evidence_total"] == 6
    assert all(e["round_no"] <= 6 for e in f["evidence"])  # only rounds where the Operator was bought


def test_operator_cluster_and_presence_totals(synth_store, monkeypatch):
    monkeypatch.setattr(operator, "MAX_EVIDENCE", 2)
    _op_store(synth_store, n_bought=5)
    d = operator.profile(Scope(team_id="T1", map="testmap", side="defender"))["sides"]["defender"]
    (c,) = d["time_buckets"][0]["clusters"]
    assert len(c["evidence"]) == 2 and c["evidence_total"] == 5
    assert c["presence"]["before_evidence_total"] == 5 and len(c["presence"]["before_evidence"]) == 2


def test_setup_evidence_total(synth_store, monkeypatch):
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, "test-placed": ("testagent", "Test Placed", "placeable")})
    monkeypatch.setattr(setups, "MAX_EVIDENCE", 3)
    s = synth_store
    s.game("G1", "testmap", "T1", "OPP")
    for r in range(1, 8):
        s.round("G1", r, "OPP", "T1", "T1")
        s.player("G1", r, "p1", "T1", "defender", agent="testagent")
        s.cast("G1", r, "p1", "T1", "defender", "test-placed", -10.0, 100.0 + r, 200.0)
    s.finish()
    (st,) = setups.detect_setups(Scope(team_id="T1", map="testmap", side="defender"))["sides"]["defender"]["setups"]
    assert len(st["evidence"]) == 3 and st["evidence_total"] == 7

