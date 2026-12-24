"""End-to-end analysis on tiny synthetic stores (SELF_REVIEW issue 8).

Each test builds a handful of invented games with ``tests/synthstore.py`` and checks the numbers a judge would
question: denominators, the league baseline, the circle rule, time buckets, holding rules, ranking and
wording. No GRID data is read or embedded, and the real store is never opened."""
import pytest

from sightline.analysis import attack, findings, operator, setups, stats
from sightline.analysis.scope import Scope
from sightline.catalog import abilities as cat
from tests.synthstore import synth_store  # noqa: F401  (fixture)

MAP = "testmap"
ABILITY = "test-placed"


@pytest.fixture
def fake_ability(monkeypatch):
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, ABILITY: ("testagent", "Test Placed", "placeable")})


# ---------------------------------------------------------------- setups

def _setup_store(s):
    """T1 defends 10 rounds with the agent; casts the device at one spot in 7 of them and once far away.
    Three league teams defend 10 rounds each with the agent; one casts inside T1's circle twice."""
    with_setup = {("G1", 1), ("G1", 2), ("G1", 3), ("G1", 4), ("G2", 1), ("G2", 2), ("G2", 3)}
    wins = {("G1", 1), ("G1", 2), ("G1", 3), ("G1", 4), ("G2", 1), ("G2", 5)}  # 5 of 7 with, 1 of 3 without
    for g, day in (("G1", "2025-01-01"), ("G2", "2025-01-02")):
        s.game(g, MAP, "T1", "OPP", started_at=f"{day}T00:00:00Z")
        for r in range(1, 6):
            s.round(g, r, "OPP", "T1", "T1" if (g, r) in wins else "OPP")
            s.player(g, r, "p1", "T1", "defender")
            s.player(g, r, "o1", "OPP", "attacker", agent="otheragent")
            if (g, r) in with_setup:
                s.cast(g, r, "p1", "T1", "defender", ABILITY, -12.0 + r, 1000.0 + 10 * r, 1000.0)
    s.cast("G2", 4, "p1", "T1", "defender", ABILITY, -5.0, 6000.0, 6000.0)  # outside the circle
    # The same team casting on attack is out of a defense scope.
    s.game("G3", MAP, "OPP", "T1", started_at="2025-01-03T00:00:00Z")
    s.round("G3", 1, "T1", "OPP", "T1")
    s.player("G3", 1, "p1", "T1", "attacker")
    s.cast("G3", 1, "p1", "T1", "attacker", ABILITY, -10.0, 1000.0, 1000.0)
    for i in range(3):
        g = f"H{i}"
        s.game(g, MAP, f"L{i}", "OPP2")
        for r in range(1, 11):
            s.round(g, r, "OPP2", f"L{i}", f"L{i}")
            s.player(g, r, f"l{i}", f"L{i}", "defender")
            s.player(g, r, f"m{i}", "OPP2", "attacker", agent="otheragent")
            if i == 0 and r <= 2:
                s.cast(g, r, f"l{i}", f"L{i}", "defender", ABILITY, -10.0, 1040.0, 1000.0)
            elif i == 1:
                s.cast(g, r, f"l{i}", f"L{i}", "defender", ABILITY, -10.0, 8000.0, 1000.0)
    s.finish()


def test_detect_setups_counts_rounds_baseline_lift_and_outcome(synth_store, fake_ability):
    _setup_store(synth_store)
    res = setups.detect_setups(Scope(team_id="T1", map=MAP, side="defender"))
    side = res["sides"]["defender"]
    assert side["rounds"] == 10
    (st,) = side["setups"]
    assert st["class"] == "placeable" and st["position_is_device"] is True
    assert (st["rate_agent"]["k"], st["rate_agent"]["n"]) == (7, 10)
    assert (st["rate_side"]["k"], st["rate_side"]["n"]) == (7, 10)
    assert st["games_with"] == 2 and st["games_total"] == 2
    # League: 30 rounds where other teams fielded the agent on this side; 2 had a cast inside the circle.
    assert (st["baseline"]["k"], st["baseline"]["n"]) == (2, 30)
    assert st["lift"] == pytest.approx(0.7 / (2 / 30))
    o = st["outcome"]
    assert (o["n_with"], o["n_without"]) == (7, 3)
    assert o["win_with"] == pytest.approx(5 / 7) and o["win_without"] == pytest.approx(1 / 3)
    assert o["reportable"] is False  # fewer than 10 rounds without the setup: no difference reported
    assert st["evidence_total"] == 7
    assert st["evidence"][0]["date"] == "2025-01-02"  # most recent first
    assert st["timing"]["buy_phase_share"] == 1.0


def test_the_outcome_difference_is_built_from_per_game_win_counts(synth_store, fake_ability, monkeypatch):
    _setup_store(synth_store)
    seen, real = {}, stats.two_proportion_diff
    monkeypatch.setattr(stats, "two_proportion_diff", lambda *a, **kw: seen.update(kw) or real(*a, **kw))
    setups.detect_setups(Scope(team_id="T1", map=MAP, side="defender"))
    # With the setup: G1 rounds 1-4 (4 won), G2 rounds 1-3 (1 won); without: G1 round 5 (lost), G2 rounds 4-5 (1 won).
    assert sorted(seen["games1"]) == [(1, 3), (4, 4)] and sorted(seen["games2"]) == [(0, 1), (1, 2)]


def test_a_habit_from_fewer_than_three_games_is_shown_but_not_ranked(synth_store, fake_ability):
    _setup_store(synth_store)
    (st,) = setups.detect_setups(Scope(team_id="T1", map=MAP, side="defender"))["sides"]["defender"]["setups"]
    assert (st["rate_agent"]["games_k"], st["rate_agent"]["games_n"]) == (2, 2)  # still in the Utility view
    assert findings._setup_findings("T1", MAP, cat.DEVICE_CLASSES, None, False) == []


def test_detect_setups_ignores_classes_not_asked_for(synth_store, fake_ability):
    _setup_store(synth_store)
    res = setups.detect_setups(Scope(team_id="T1", map=MAP, side="defender"), classes=("smoke",))
    assert res["sides"]["defender"]["setups"] == []


def test_setup_finding_from_the_store_is_worded_with_counts_and_league(synth_store, fake_ability, monkeypatch):
    monkeypatch.setattr(stats, "MIN_GAMES", 2)  # the fixture's habit spans 2 games; the rule has its own test
    _setup_store(synth_store)
    fs = findings._setup_findings("T1", MAP, cat.DEVICE_CLASSES, None, False)
    (f,) = fs
    assert "p1 name (Testagent) places Test Placed" in f["statement"]
    assert "in 7/10 defense rounds on Testagent across both of those games (70%)" in f["statement"]
    assert f["games"] == {"k": 2, "n": 2}
    assert f["context"] == ("Team-specific: at least twice as often as other teams in comparable rounds, at this spot and in the area "
                            "around it: this team 70% (7/10); other teams 7% (2/30) within 3.2 m of this spot and 7% (2/30) within 8 m.")
    assert f["evidence_total"] == 7


# ---------------------------------------------------------------- attack

def _attack_store(s):
    """Two plant clusters, A near (0, 0) and B near (6000, 0). Four league teams plant A 6 and B 4 times each
    on full buys; T1 plants B 9 times and has one full-buy round without a plant."""
    for i in range(4):
        g = f"H{i}"
        s.game(g, MAP, f"L{i}", "OPP")
        for r in range(2, 12):
            x = 0.0 if r < 8 else 6000.0
            s.round(g, r, f"L{i}", "OPP", f"L{i}", plant=(x + 10 * r, 5.0 * i, 50.0))
    s.game("G1", MAP, "T1", "OPP")
    for r in range(2, 12):
        plant = (6000.0 + 7 * r, 20.0, 30.0 + r) if r < 11 else None
        s.round("G1", r, "T1", "OPP", "T1" if r % 2 else "OPP", plant=plant)
    s.finish()


def test_attack_patterns_end_to_end(synth_store, monkeypatch):
    monkeypatch.setattr(stats, "MIN_GAMES", 1)  # the fixture's plants are from one game; the rule has its own test
    _attack_store(synth_store)
    ap = attack.attack_patterns(Scope(team_id="T1", map=MAP))
    ids = {round(st["x"] / 1000): st["id"] for st in ap["sites"]}
    a, b = ids[0], ids[6]
    full = ap["by_economy"]["full"]
    assert set(ap["by_economy"]) == {"full"}
    assert (full["rounds"], full["planted"], full["no_plant"]) == (10, 9, 1)
    assert full["sites"][b]["k"] == 9 and full["sites"][a]["k"] == 0
    assert (full["league"][b]["k"], full["league"][b]["n"]) == (16, 40)  # T1 excluded
    assert full["chance"] == 0.5
    assert full["leans"] == [b]
    assert full["plant_timing"][b]["n"] == 9 and full["plant_timing"][b]["median"] == 36.0
    assert full["evidence_total"] == {b: 9, "no_plant": 1}


def test_attack_finding_from_the_store(synth_store, monkeypatch):
    monkeypatch.setattr(stats, "MIN_GAMES", 1)
    _attack_store(synth_store)
    (f,) = findings._attack_findings("T1", MAP, None, False)
    b = f["layer"]["site"]
    assert f"100% of their full-buy plants are on site {b} (9/9 across 1 game), where chance is 50%" in f["statement"]
    assert f"the league plants site {b} in 40% of full-buy plants (16/40)" in f["statement"]
    assert "1 of 10 full-buy rounds had no plant" in f["context"]


# ---------------------------------------------------------------- operator

def _operator_store(s):
    """T1 defends 6 rounds. Rounds 1-4: p-op bought the Operator; round 4 they die at 30 s.
    Round 5: p-sub picks it up at 25 s. Round 6: no Operator."""
    s.game("G1", MAP, "T1", "OPP")
    for r in range(1, 7):
        s.round("G1", r, "OPP", "T1", "T1" if r in (1, 2, 3, 6) else "OPP")
        s.player("G1", r, "o1", "OPP", "attacker", spawn=(1000.0, 0.0))
        s.player("G1", r, "p-op", "T1", "defender", weapon="operator" if r <= 4 else "vandal",
                 death_t=30.0 if r == 4 else None, spawn=(0.0, 0.0))
        s.player("G1", r, "p-sub", "T1", "defender", op_pickup_t=25.0 if r == 5 else None, spawn=(0.0, 0.0))
        if r <= 4:
            s.sample("G1", r, "p-op", "T1", "defender", 5.0, 300.0, 0.0)    # 0-20 s, at the spot
            s.sample("G1", r, "p-op", "T1", "defender", 25.0, 300.0, 0.0)   # 20-40 s, same spot
            s.sample("G1", r, "p-op", "T1", "defender", 50.0, 700.0, 0.0, src="kill")  # 40 s+
    s.sample("G1", 5, "p-sub", "T1", "defender", 10.0, 300.0, 0.0)   # before the pickup: not held
    s.sample("G1", 5, "p-sub", "T1", "defender", 28.0, 300.0, 0.0)   # after the pickup: held
    s.sample("G1", 6, "p-op", "T1", "defender", 5.0, 300.0, 0.0)     # no Operator this round
    s.sample("G1", 1, "p-op", "T1", "defender", 8.0, 300.0, 0.0, src="footstep")  # not a recorded source
    s.kill("G1", 1, 6.0, "p-op", "T1", "o1", "OPP", weapon="operator", killer_xy=(300.0, 0.0), opening=1)
    s.finish()


def test_operator_profile_rates_buckets_and_holding_rules(synth_store):
    _operator_store(synth_store)
    d = operator.profile(Scope(team_id="T1", map=MAP, side="defender"))["sides"]["defender"]
    assert d["rounds"] == 6 and d["op_rounds"] == 5
    assert (d["op_rate"]["k"], d["op_rate"]["n"]) == (4, 6)  # bought at the end of the buy phase
    assert d["possession_shifts_total"] == 1
    early, mid, late = d["time_buckets"]
    # Round 5's 10 s sample is before the pickup, round 6 had no Operator, the footstep is not a source.
    assert (early["samples"], early["rounds"]) == (4, 4)
    assert (mid["samples"], mid["rounds"]) == (5, 5)  # four at 25 s plus round 5 after the pickup
    assert late["samples"] == 3  # round 4's holder died at 30 s, so their 50 s sample is gone
    (c,) = early["clusters"]
    pr = c["presence"]
    assert pr["op_rounds"] == 5
    assert (pr["before"]["k"], pr["after"]["k"]) == (4, 5)
    # Issue 27: a spot's rate is over all 5 Operator rounds, not the 4 with a position in the window, and in
    # 0-20 s it is the early finding's "before" count.
    assert (early["op_rounds"], early["rounds"]) == (5, 4)
    assert (c["rate"]["k"], c["rate"]["n"]) == (4, 5) == (pr["before"]["k"], pr["before"]["n"])
    assert all(cl["rate"]["n"] == 5 for b in d["time_buckets"] for cl in b["clusters"])
    assert (d["opening_kills"], d["opening_kill_rate"]["n"]) == (1, 5)
    assert (d["round_win"]["with_op"]["k"], d["round_win"]["with_op"]["n"]) == (3, 5)
    assert (d["round_win"]["without_op"]["k"], d["round_win"]["without_op"]["n"]) == (1, 1)


def test_operator_usage_finding_from_the_store(synth_store, monkeypatch):
    monkeypatch.setattr(stats, "MIN_GAMES", 1)  # one-game fixture
    _operator_store(synth_store)
    fs = findings._operator_findings("T1", MAP, None, False)
    usage = next(f for f in fs if f["kind"] == "operator_usage")
    assert usage["statement"].startswith("They field an Operator in 4/6 defense rounds across 1 game (67%)")
    assert "Main holder: p-op name, in 4 of the 5 Operator rounds (80%, 95% CI " in usage["statement"]
    assert usage["evidence_total"] == 4
    assert usage["rate_label"] == "defense rounds with an Operator bought"
    assert usage["rate_label_short"] == "rounds with an Operator bought"
    assert usage["title"] == "Operator on defense"  # the rate is the card's big number, not in the title (issue 46)


# ---------------------------------------------------------------- findings ranking and wording

def test_findings_are_ranked_by_score_across_kinds(monkeypatch):
    mk = lambda i, sc: {"id": i, "score": sc}  # noqa: E731
    monkeypatch.setattr(findings, "_setup_findings", lambda t, m, classes, *a: [mk(f"setup:{classes[0]}", 0.3)])
    monkeypatch.setattr(findings, "_operator_findings", lambda *a: [mk("op", 0.9), mk("op2", 0.1)])
    monkeypatch.setattr(findings, "_attack_findings", lambda *a: [mk("attack", 0.5)])
    ids = [f["id"] for f in findings.findings("T1", MAP)]
    assert ids[0] == "op" and ids[-1] == "op2"
    assert ids.index("attack") < ids.index("setup:placeable")


def _fake_setup(lift, base_k, base_n, k=8, n=10, side="defender", cls="placeable"):
    from sightline.analysis import stats
    r = stats.rate(k, n).as_dict()
    return {"id": "x", "ability": ABILITY, "ability_name": "Test Placed", "class": cls, "position_is_device": True,
            "agent": "testagent", "side": side, "x": 0.0, "y": 0.0, "radius": 150.0, "rate_side": r, "rate_agent": r,
            "timing": {"median": -10.0}, "aim": {"x": 1.0, "y": 0.0, "consistency": 0.9},
            "players": [{"name": "TestPlayer", "casts": k}], "near_site": None, "site_distance_cm": None,
            "points": [], "evidence": [], "evidence_total": k, "lift": lift,
            "baseline": stats.rate(base_k, base_n).as_dict() if base_n else None}


def _setup_finding(monkeypatch, s, self_scout=False):
    monkeypatch.setattr(setups, "detect_setups", lambda scope, classes=None, **_: {"sides": {s["side"]: {"setups": [s]}}})
    return findings._setup_findings("T1", MAP, cat.DEVICE_CLASSES, None, self_scout)


@pytest.mark.parametrize("lift,bk,bn,expected", [
    (8.0, 3, 30, "Team-specific: at least twice as often as other teams in comparable rounds: this team 80% (8/10); other teams 10% (3/30)."),
    (1.1, 22, 30, "Map-standard: other teams do the same about as often in comparable rounds: this team 80% (8/10); other teams 73% (22/30)."),
    (1.5, 16, 30, "League rate in comparable rounds: this team 80% (8/10); other teams 53% (16/30)."),
    (8.0, 1, 10, "Not enough comparable league rounds for a baseline."),
])
def test_setup_context_wording(monkeypatch, lift, bk, bn, expected):
    (f,) = _setup_finding(monkeypatch, _fake_setup(lift, bk, bn))
    assert f["context"] == expected


def test_team_specific_outranks_map_standard_at_the_same_rate(monkeypatch):
    (specific,) = _setup_finding(monkeypatch, _fake_setup(8.0, 3, 30))
    (standard,) = _setup_finding(monkeypatch, _fake_setup(1.1, 22, 30))
    assert specific["score"] > standard["score"]


def test_low_confidence_setups_are_not_findings(monkeypatch):
    assert _setup_finding(monkeypatch, _fake_setup(8.0, 3, 30, k=2, n=10)) == []


def test_self_scout_replaces_the_counter_with_a_note(monkeypatch):
    (f,) = _setup_finding(monkeypatch, _fake_setup(8.0, 3, 30), self_scout=True)
    assert f["counter"] is None and f["self_scout_note"].startswith("An opponent scouting you would see")
    assert f["self_scout_kind"] == "tell"
    assert "unlabelled area" in f["title"]


def test_operator_usage_from_one_game_is_not_ranked(synth_store):
    _operator_store(synth_store)
    d = operator.profile(Scope(team_id="T1", map=MAP, side="defender"))["sides"]["defender"]
    assert (d["op_rate"]["games_k"], d["op_rate"]["games_n"]) == (1, 1)
    assert findings._operator_findings("T1", MAP, None, False) == []


# --- issue 34: counters claim only what a caster position shows; a tell only when it is not map-standard -----

CAST_COUNTER_ENDINGS = {
    ("smoke", "defender"): "Expect the sightline along that aim line to be cut then: time your push around it, or contest the caster at that spot.",
    ("smoke", "attacker"): "Expect the sightline along that aim line to be cut then: be ready to reposition when it lands, or punish the caster at that spot.",
    ("stall", "defender"): "Time your push around it, or contest the caster at that spot.",
    ("stall", "attacker"): "Expect it then: play off that aim line until it ends, or punish the caster at that spot.",
    ("damage", "defender"): "Do not stand on that aim line then, and contest the caster at that spot.",
    ("damage", "attacker"): "Do not hold on that aim line then, and punish the caster at that spot.",
}


def _cast_setup(cls, side, t=12.0):
    s = _fake_setup(8.0, 3, 30, side=side, cls=cls)
    return {**s, "position_is_device": False, "ability_name": "Test Cast", "timing": {"median": t}}


@pytest.mark.parametrize("cls,side", sorted(CAST_COUNTER_ENDINGS))
def test_caster_position_counters_say_where_it_is_cast_from(monkeypatch, cls, side):
    (f,) = _setup_finding(monkeypatch, _cast_setup(cls, side))
    assert f["counter"].startswith("Their Test Cast is cast from the same spot ")
    assert "around 0:12 into the round, with the same aim (consistency 0.90); where it lands is not in the data. " in f["counter"]
    assert f["counter"].endswith(CAST_COUNTER_ENDINGS[(cls, side)])


@pytest.mark.parametrize("cls,side", sorted(CAST_COUNTER_ENDINGS))
def test_a_caster_counter_states_only_the_timing_it_counted(monkeypatch, cls, side):
    """Issue 54: the counted timing is the cast time ("during the buy phase", "around 0:12"); nothing in the data
    says when their execute starts, so no counter says so."""
    for t, said in ((12.0, "around 0:12"), (-10.0, "during the buy phase")):
        (f,) = _setup_finding(monkeypatch, _cast_setup(cls, side, t))
        c = f["counter"].lower()
        for words in ("execute", "as their", "when they push", "retake starts", "entry"):
            assert words not in c, (words, f["counter"])
        assert said in c  # the one timing counted for this synthetic setup


@pytest.mark.parametrize("cls", ["smoke", "stall", "damage", "recon", "flash", "thrown"])
@pytest.mark.parametrize("side", ["defender", "attacker"])
def test_a_buy_phase_cast_is_never_countered_by_fighting_the_caster(monkeypatch, cls, side):
    """Issue 60: until the barriers drop nobody can reach the caster or push, so the counter is about the opening."""
    (f,) = _setup_finding(monkeypatch, _cast_setup(cls, side, -10.0))
    c = f["counter"].lower()
    for words in ("contest the", "punish", "time your push", "reposition when"):
        assert words not in c, (words, f["counter"])
    assert "before the barriers drop" in c and "during the buy phase" in c


@pytest.mark.parametrize("side", ["defender", "attacker"])
def test_a_caster_position_smoke_counter_never_claims_vision_is_denied_at_the_spot(monkeypatch, side):
    (f,) = _setup_finding(monkeypatch, _cast_setup("smoke", side))
    c = f["counter"].lower()
    assert "denied" not in c and "vision" not in c and "plan for" not in c


def test_placeable_counter_is_unchanged(monkeypatch):
    """For a placeable whose description says it detects enemies (issue 53); any other gets the neutral counter."""
    monkeypatch.setattr(cat, "DETECTS_ENEMIES", {**cat.DETECTS_ENEMIES, ABILITY: "made up: reveals enemies"})
    (f,) = _setup_finding(monkeypatch, _fake_setup(8.0, 3, 30))
    assert f["counter"].startswith("Expect Test Placed ") and "Clear it with recon, a utility trade or a planned break" in f["counter"]


def test_a_placeable_with_no_confirmed_detection_gets_the_neutral_counter(monkeypatch):
    (f,) = _setup_finding(monkeypatch, _fake_setup(8.0, 3, 30))
    assert f["counter"].startswith("Expect Test Placed ") and "information" not in f["counter"]


def test_a_map_standard_habit_is_not_called_a_tell(monkeypatch):
    (f,) = _setup_finding(monkeypatch, _fake_setup(1.03, 96, 100, k=70, n=71), self_scout=True)
    note = f["self_scout_note"]
    assert "tell" not in note.lower()
    assert note.startswith("An opponent scouting you would see Test Placed")  # the lead-in says "Little to read" (issue 51)
    assert "other teams do the same in 96% of comparable rounds (96/100). " in note
    assert f["self_scout_kind"] == "map_standard" and "most teams do this" not in note.lower()


@pytest.mark.parametrize("lift,bk,bn", [(1.25, 40, 100), (8.0, 3, 30), (8.0, 1, 10)])
def test_a_distinctive_or_unbaselined_habit_is_still_a_tell(monkeypatch, lift, bk, bn):
    (f,) = _setup_finding(monkeypatch, _fake_setup(lift, bk, bn), self_scout=True)
    assert f["self_scout_note"].startswith("An opponent scouting you would see Test Placed")  # the lead-in says "A tell"
    assert f["self_scout_kind"] in ("tell", "tell_alternative")


# --- issue 36: how often the agent is played, and the rate game by game ----------------------------------------

def test_a_setup_states_its_agent_games_and_per_game_counts(synth_store, fake_ability):
    s = synth_store
    # T1 defends 4 rounds in each of 6 games; the agent is fielded in G1-G5 only. The setup: 3, 3, 3, 2 and 0 rounds.
    # (Steady enough across games to keep a 25% lower bound once the interval allows for games: issue 41.)
    casts = {"G1": 3, "G2": 3, "G3": 3, "G4": 2, "G5": 0, "G6": 0}
    for i, g in enumerate(casts, 1):
        s.game(g, MAP, "T1", "OPP", started_at=f"2025-01-0{i}T00:00:00Z")
        for r in range(1, 5):
            s.round(g, r, "OPP", "T1", "T1")
            s.player(g, r, "p1", "T1", "defender", agent="testagent" if g != "G6" else "otheragent")
            s.player(g, r, "o1", "OPP", "attacker", agent="otheragent")
            if r <= casts[g]:
                s.cast(g, r, "p1", "T1", "defender", ABILITY, -10.0, 1000.0 + 10 * r, 1000.0)
    s.finish()
    (f,) = findings._setup_findings("T1", MAP, cat.DEVICE_CLASSES, None, False)
    assert (f["rate"]["k"], f["rate"]["n"], f["games"]) == (11, 20, {"k": 4, "n": 5})  # unchanged rate
    assert "in 11/20 defense rounds on Testagent across 4 of those 5 games (55%)" in f["statement"]
    assert f["statement"].endswith(" Testagent was in 5 of their 6 games here.")
    assert [(g["game_id"], g["k"], g["n"]) for g in f["per_game"]] == [
        ("G5", 0, 4), ("G4", 2, 4), ("G3", 3, 4), ("G2", 3, 4), ("G1", 3, 4)]
    assert f["per_game"][0]["date"] == "2025-01-05" and f["per_game"][0]["opponent"] == "OPP name"
    assert f["rate"]["deff"] > 1.5  # the zero game widens the interval ...
    assert f["rate"]["lo"] < stats.wilson(11, 20)[0] and f["rate"]["confidence"] == "medium"  # ... but it clears 25%


def test_games_of_wording_at_the_edges():
    assert findings._games_of({"games_k": 3, "games_n": 4}, "those") == " across 3 of those 4 games"
    assert findings._games_of({"games_k": 2, "games_n": 2}, "those") == " across both of those games"
    assert findings._games_of({"games_k": 5, "games_n": 5}, "their") == " across all 5 of their games"
    assert findings._games_of({"games_k": 1, "games_n": 1}, "those") == " in 1 game"
    assert findings.agent_presence("Viper", 7, 7) == " Viper was in all 7 of their games here."


def test_operator_view_team_rates_allow_for_rounds_of_one_game_being_alike(synth_store):
    # Issue 43: by economy, holder share, opening-kill rate and round win are built with stats.with_games.
    _operator_store(synth_store)
    d = operator.profile(Scope(team_id="T1", map=MAP, side="defender"))["sides"]["defender"]
    rates = [*d["by_economy"].values(), d["holders"][0]["rate"], d["opening_kill_rate"], *d["round_win"].values()]
    assert all("deff" in r and r["games_n"] == 1 for r in rates if r["n"])
    assert (d["opening_kill_rate"]["k"], d["opening_kill_rate"]["n"]) == (1, 5)
    assert (d["holders"][0]["rate"]["k"], d["holders"][0]["rate"]["n"]) == (4, 5)
    assert (d["round_win"]["with_op"]["k"], d["round_win"]["with_op"]["n"]) == (3, 5)
