"""The early-Operator spot (SELF_REVIEW issue 5). Synthetic engagement positions only: no GRID data."""
from sightline.analysis import findings, operator, stats

OPS = [("G1", n) for n in range(1, 11)]  # ten Operator rounds


def _s(round_no, t, x, y, game="G1"):
    return {"game_id": game, "round_no": round_no, "t": t, "x": x, "y": y}


def test_presence_counts_rounds_not_samples_with_one_denominator():
    samples = [_s(1, 5, 0, 0), _s(1, 8, 10, 10), _s(2, 12, -50, 0), _s(3, 30, 0, 0), _s(3, 45, 5, 5)]
    pr = operator.spot_presence(samples, OPS, 0, 0, 200)
    assert pr["op_rounds"] == 10
    assert (pr["before"]["k"], pr["before"]["n"]) == (2, 10)
    assert (pr["after"]["k"], pr["after"]["n"]) == (1, 10)


def test_presence_after_the_split_is_measured_not_zero_for_lack_of_a_cluster():
    # One late engagement at the spot: no mid-round cluster could form, but the round is counted.
    pr = operator.spot_presence([_s(4, 33, 20, 0)], OPS, 0, 0, 200)
    assert pr["after"]["k"] == 1


def test_presence_ignores_positions_outside_the_circle_and_non_operator_rounds():
    samples = [_s(1, 5, 201, 0), _s(99, 5, 0, 0), _s(2, 5, 0, 0, game="OTHER")]
    pr = operator.spot_presence(samples, OPS, 0, 0, 200)
    assert pr["before"]["k"] == 0 and pr["after"]["k"] == 0


def test_split_boundary_is_after():
    pr = operator.spot_presence([_s(1, 20.0, 0, 0), _s(2, 19.99, 0, 0)], OPS, 0, 0, 200)
    assert pr["before_rounds"] == [("G1", 2)] and pr["after_rounds"] == [("G1", 1)]


def _side(before_k, after_k, n=20):
    pr = {"split": 20.0, "op_rounds": n, "before": stats.rate(before_k, n).as_dict(), "after": stats.rate(after_k, n).as_dict(),
          "before_evidence": [], "after_evidence": []}
    cluster = {"x": 0.0, "y": 0.0, "radius": 300.0, "near_site": "S1", "site_distance_cm": 400.0,
               "players": [{"name": "TestPlayer", "samples": 30}], "presence": pr}
    return {"time_buckets": [{"samples": 40, "rounds": 15, "clusters": [cluster]}], "aggression": None}


def test_statement_states_the_operator_round_denominator_and_the_measured_after_share():
    f = findings.early_operator_finding("defender", _side(14, 3), self_scout=False)
    assert "In 14 of the 20 defense rounds in which they held an Operator" in f["statement"]
    assert "After 0:20 it fought there in 3 of the same 20 rounds (15%)" in f["statement"]
    assert f["rate"]["n"] == 20
    assert f["rate_label"].startswith("defense Operator rounds fighting ") and f["rate_label"].endswith(" before 0:20")
    assert f["rate_label_short"] == "Operator rounds here before 0:20"


def test_no_rotation_claim():
    f = findings.early_operator_finding("defender", _side(14, 3), self_scout=False)
    for text in (f["statement"], f["counter"], f["context"]):
        assert "rotate" not in text
    assert "drops to" not in f["statement"]


def test_delay_advice_only_when_after_is_clearly_lower():
    clearly = findings.early_operator_finding("defender", _side(14, 1), self_scout=False)
    assert "after 0:20" in clearly["counter"]
    same = findings.early_operator_finding("defender", _side(14, 12), self_scout=False)
    assert "after 0:20" not in same["counter"]


def test_no_finding_on_too_few_rounds():
    assert findings.early_operator_finding("defender", _side(2, 0), self_scout=False) is None
