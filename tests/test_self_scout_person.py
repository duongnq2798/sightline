"""Self-scout statements address the team (SELF_REVIEW issue 55): "Your opening duel", "You won", "your 8 games",
while a sentence about other teams keeps its own "their". Synthetic sentences and findings only."""
from sightline.analysis import findings


def test_pronouns_become_second_person():
    s = ("Their opening duel is at Mid Top in 9/73 attack rounds across 7 of their 8 games (12%), against 5% of other "
         "teams' attack rounds (167/3599, lift 2.7). They won 3 of those 9 (95% CI 12%–65%).")
    assert findings.second_person(s) == (
        "Your opening duel is at Mid Top in 9/73 attack rounds across 7 of your 8 games (12%), against 5% of other "
        "teams' attack rounds (167/3599, lift 2.7). You won 3 of those 9 (95% CI 12%–65%).")


def test_a_sentence_about_other_teams_keeps_their():
    s = ("They field an Operator in 22/89 defense rounds across 5 games (25%). Other teams field one in 31% of their "
         "defense rounds on this map (1120/3583): about as often.")
    assert findings.second_person(s) == (
        "You field an Operator in 22/89 defense rounds across 5 games (25%). Other teams field one in 31% of their "
        "defense rounds on this map (1120/3583): about as often.")


def test_their_before_other_teams_in_one_sentence_is_the_team():
    s = "Their median Operator position is further back than 85% of 34 other teams' Operator players."
    assert findings.second_person(s) == "Your median Operator position is further back than 85% of 34 other teams' Operator players."


def test_named_players_and_words_containing_they_are_untouched():
    s = "TestPlayer (Testagent) places Test Placed nearer their spawn than any site. Theyre, thereafter, theory."
    assert findings.second_person(s) == "TestPlayer (Testagent) places Test Placed nearer your spawn than any site. Theyre, thereafter, theory."


def test_self_scout_findings_carry_second_person_statements(monkeypatch):
    fake = [{"id": "d", "kind": "opening_duel", "score": 0.5, "title": "Opening duels at A Top",
             "statement": "Their opening duel is at A Top. They won 6 of those 11.", "context": "c"}]
    for name in ("_setup_findings", "_operator_findings", "_attack_findings", "duel_findings"):
        monkeypatch.setattr(findings, name, lambda *a, **k: [])
    monkeypatch.setattr(findings, "duel_findings", lambda *a, **k: [dict(f) for f in fake])
    (own,) = findings.findings("T1", "testmap", self_scout=True)
    assert own["statement"] == "Your opening duel is at A Top. You won 6 of those 11."
    (scouted,) = findings.findings("T1", "testmap", self_scout=False)
    assert scouted["statement"] == "Their opening duel is at A Top. They won 6 of those 11."
