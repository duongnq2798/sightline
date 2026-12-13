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
    std = findings.self_scout_opening("X", "at Y", base, 1.1, base)
    assert std == "An opponent scouting you would see X at Y in 80% of rounds, but other teams do the same in 80% of comparable rounds (80/100). "
    assert findings.self_scout_opening("X", "at Y", base, 1.3, base) == "An opponent scouting you would see X at Y in 80% of rounds. "


def test_operator_and_attack_notes_name_no_counted_alternative():
    early = findings.early_operator_finding("defender", _early_side(14, 3), self_scout=True)
    assert early["self_scout_kind"] == "tell"
    assert findings.early_operator_finding("defender", _early_side(14, 3), self_scout=False)["self_scout_kind"] is None
    fwd = findings.operator_forwardness_finding("defender", _fwd_side([0.35, 0.50]), self_scout=True)
    assert fwd["self_scout_kind"] == "tell" and fwd["self_scout_note"].startswith("An opponent scouting you would see")


def test_a_site_lean_note_is_a_tell():
    from sightline.analysis import attack
    from tests.test_attack import SITES, _league, _rounds, _site
    out = attack.summarise(_rounds([("S2", 45)] * 18 + [("S1", 60)] * 2), SITES, _site, _league(30, 30))
    (f,) = findings.attack_site_findings(out, self_scout=True)
    assert f["self_scout_kind"] == "tell" and f["self_scout_note"].endswith("an opponent can stack it.")


# --- issue 51: no note repeats its lead-in -------------------------------------------------------------------------

# The words each kind's lead-in says on the match sheet and the Finding panel (web/src/format.ts selfScoutLead), and
# the openings the notes used before issue 51.
LEADS = {"tell_alternative": ("vary it", "this is a tell"), "tell": ("a tell", "this is a tell"),
         "map_standard": ("little to read", "most teams do this")}


def _notes():
    from sightline.analysis import attack
    from tests.test_attack import SITES, _league, _rounds, _site
    base = stats.rate(80, 100).as_dict()
    out = [("map_standard", findings.self_scout_opening("X", "at Y", base, 1.1, base)),
           ("tell", findings.self_scout_opening("X", "at Y", base, 1.3, base)),
           ("tell", findings.early_operator_finding("defender", _early_side(14, 3), self_scout=True)["self_scout_note"]),
           ("tell", findings.operator_forwardness_finding("defender", _fwd_side([0.35, 0.50]), self_scout=True)["self_scout_note"])]
    ap = attack.summarise(_rounds([("S2", 45)] * 18 + [("S1", 60)] * 2), SITES, _site, _league(30, 30))
    out += [("tell", f["self_scout_note"]) for f in findings.attack_site_findings(ap, self_scout=True)]
    return out


def test_no_note_starts_with_the_words_its_lead_in_says():
    for kind, note in _notes():
        low = note.lower()
        assert not any(low.startswith(w) for w in LEADS[kind]), (kind, note)
        assert "this is a tell" not in low and "most teams do this" not in low and "little to read" not in low
