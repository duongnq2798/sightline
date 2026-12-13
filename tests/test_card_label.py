"""The compact card's ledger line (SELF_REVIEW issue 46): k/n, the short count label and the 95% interval fit on one
line of the 1280x800 card for every finding kind, in the worst case: a 3-digit k and n, the longest name the catalog
can put in the label, and the widest interval the formatter prints. Synthetic inputs only."""
import inspect

import pytest

from sightline.analysis import findings, setups
from sightline.catalog import abilities as cat

KINDS = {"utility_setup", "operator_usage", "operator_position", "operator_forwardness", "attack_site", "opening_duel"}
# The widest k/n and interval the card can print: 999/999, and "99.5%–>99.9%" (one decimal at the low end, and the
# ">99.9%" form at the high end: wider than the "99.7%–99.9%" the issue names).
WORST_FRAC, WORST_CI = "999/999", "99.5%–>99.9%"


def _line(label: str) -> str:
    return f"{WORST_FRAC} {label} · 95% CI {WORST_CI}"


def _every_label(kind: str) -> list[str]:
    """Every label the kind can produce from the catalog and the analysis' fixed words."""
    f = findings.SHORT_LABEL[kind]
    if kind == "utility_setup":
        agents = {a for a, _, _ in cat.ABILITIES.values()}
        return [f(a, per) for a in agents for per in (True, False)] + [f(None, False)]
    if kind == "operator_position":  # the split is printed m:ss, under ten minutes
        return [f(s) for s in ("0:20", "9:59")]
    if kind == "operator_forwardness":
        return [f(w) for w in ("further forward", "further back")]
    if kind == "attack_site":
        return [f(e) for e in findings.ECON_LABEL.values()]
    assert not inspect.signature(f).parameters
    return [f()]


def test_every_finding_kind_has_a_short_label():
    assert set(findings.SHORT_LABEL) == KINDS


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_the_worst_case_line_fits_on_one_line_of_the_1280_card(kind):
    for label in _every_label(kind):
        line = _line(label)
        assert len(line) <= findings.CARD_LINE_CHARS, f"{kind}: {line!r} is {len(line)} characters"


def test_the_longest_catalog_agent_is_the_longest_setup_line():
    longest = max((a for a, _, _ in cat.ABILITIES.values()), key=len)
    assert len(_line(setups.count_label_short(longest, True))) <= findings.CARD_LINE_CHARS
    assert setups.count_label_short("brimstone", True) == "rounds on Brimstone"
    assert setups.count_label_short("brimstone", False) == "rounds"  # a side-round rate says no agent


def test_short_labels_repeat_neither_side_nor_place():
    for kind in KINDS:
        for label in _every_label(kind):
            assert not any(w in label for w in ("attack ", "defense ", " site", "A Top")), label
