"""Every self-scout note carries a kind the frontend can lead with true words (SELF_REVIEW issue 48): a tell that
names other teams' counted spot, a tell with none, or a habit other teams share. Synthetic inputs only."""
from sightline.analysis import findings, stats
from tests.test_operator_finding import _side as _early_side
from tests.test_operator_position import _side as _fwd_side


def test_the_kinds_are_the_three_the_frontend_knows():
    assert findings.SELF_SCOUT_KINDS == ("tell_alternative", "tell", "map_standard")


def test_map_standard_rule_matches_the_note_opening():
    base = stats.rate(80, 100).as_dict()
    assert findings.is_map_standard_for_self_scout(1.1, base)
    assert not findings.is_map_standard_for_self_scout(1.3, base)
    assert not findings.is_map_standard_for_self_scout(1.1, stats.rate(8, 10).as_dict())  # under 20 league rounds
    assert findings.self_scout_opening("X", "at Y", base, 1.1, base).startswith("Most teams do this:")
    assert findings.self_scout_opening("X", "at Y", base, 1.3, base).startswith("This is a tell:")


def test_operator_and_attack_notes_name_no_counted_alternative():
    early = findings.early_operator_finding("defender", _early_side(14, 3), self_scout=True)
    assert early["self_scout_kind"] == "tell"
    assert findings.early_operator_finding("defender", _early_side(14, 3), self_scout=False)["self_scout_kind"] is None
    fwd = findings.operator_forwardness_finding("defender", _fwd_side([0.35, 0.50]), self_scout=True)
    assert fwd["self_scout_kind"] == "tell" and fwd["self_scout_note"].startswith("This is a tell:")


def test_a_site_lean_note_is_a_tell():
    from sightline.analysis import attack
    from tests.test_attack import SITES, _league, _rounds, _site
    out = attack.summarise(_rounds([("S2", 45)] * 18 + [("S1", 60)] * 2), SITES, _site, _league(30, 30))
    (f,) = findings.attack_site_findings(out, self_scout=True)
    assert f["self_scout_kind"] == "tell" and f["self_scout_note"].endswith("an opponent can stack it.")
