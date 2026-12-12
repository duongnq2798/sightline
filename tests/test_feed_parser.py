"""Parser tests on synthetic GRID feeds (see tests/feedkit.py). No licensed data is needed to run them."""
from __future__ import annotations

import pytest

from sightline.catalog.weapons import primary_weapon
from sightline.ingest.feed import iter_jsonl_zst, load_supplement, parse_series, ts_ms

from tests.feedkit import Feed, player, supplement_row, team, write_jsonl_zst

F = Feed
A1, A2 = ("a1", "T1", "attacker"), ("a2", "T1", "attacker")
D1, D2 = ("d1", "T2", "defender"), ("d2", "T2", "defender")
VALID = {(1, "G1"): 1}


def freeze_teams():
    return [
        team("T1", "attacker", [
            player("a1", "jett", x=0, y=-1000, loadout=4700, items=("melee", "classic", "operator")),
            player("a2", "sova", x=50, y=-1000, loadout=3900, items=("melee", "classic", "vandal")),
        ]),
        team("T2", "defender", [
            player("d1", "killjoy", x=0, y=1000, loadout=2900, items=("melee", "classic", "spectre")),
            player("d2", "omen", x=50, y=1000, loadout=800, items=("melee", "classic")),
        ]),
    ]


def spawn_teams():
    """Round-start positions: each side bunched at its spawn, far from where it stands at freeze end."""
    return [
        team("T1", "attacker", [player("a1", "jett", x=0, y=-5000), player("a2", "sova", x=150, y=-5000)]),
        team("T2", "defender", [player("d1", "killjoy", x=0, y=5000), player("d2", "omen", x=150, y=5000)]),
    ]


def full_round(feed: Feed, game_id: str = "G1", no: int = 1, start: float = 100.0, spawn_state: bool = True) -> Feed:
    """One complete round. Freeze time ends at ``start + 30`` so every round-relative t is ``wall - 30``."""
    s = start
    ev = "" if game_id == "G1" else f"{game_id}:"  # event IDs are unique in GRID data, so keep them unique here
    feed.at(s + 2).emit(F.started_round(no, game_id=game_id, teams=spawn_teams() if spawn_state else None))
    feed.at(s + 10).emit(F.ability(f"{ev}buy-{no}", "d1", "T2", "defender", "nanoswarm", (500, 600)))
    feed.at(s + 30).emit(F.freeze_end(game_id, freeze_teams()))
    feed.at(s + 35).emit(F.ability(f"{ev}precise-{no}", "a2", "T1", "attacker", "recon-bolt", (1, 2)))
    feed.at(s + 36).emit(F.ability(f"{ev}nopos-{no}", "a2", "T1", "attacker", "shock-bolt", None))
    feed.at(s + 40).emit(F.pickup(A1, (10, 10), "operator"))
    feed.at(s + 41).emit(F.pickup(A1, (11, 11), "operator"))
    feed.at(s + 45).emit(F.damage(A1, (20, 20), D1, (30, 30)))
    feed.at(s + 46).emit(F.kill(A1, (20, 20), D1, (30, 30), "operator"))
    feed.at(s + 50).emit(F.kill(D2, None, A2, (40, 40), "classic"))
    snap = [
        team("T1", "attacker", [player("a1", "jett", x=700, y=800), player("a2", "sova", x=0, y=0, alive=False)]),
        team("T2", "defender", [player("d1", "killjoy", x=0, y=0, alive=False), player("d2", "omen", x=710, y=810)]),
    ]
    feed.at(s + 60).emit(F.plant(A1, (700, 800), game_id, snap))
    feed.at(s + 70).emit(F.team_won("T1"), F.ended_round(no, {"T1": (True, "bombDetonated"), "T2": (False, "")}))
    return feed


def one_game_feed(rounds: int = 1) -> Feed:
    feed = Feed().at(0).emit(F.started_feed()).at(1).emit(F.started_game("G1"))
    for i in range(rounds):
        full_round(feed, no=i + 1, start=100.0 + 200 * i)
    return feed.at(100 + 200 * rounds).emit(F.ended_game("G1"))


@pytest.fixture
def parsed(tmp_path):
    feed = one_game_feed().write(tmp_path / "feed.jsonl.zst")
    sup = write_jsonl_zst(tmp_path / "sup.jsonl.zst", [supplement_row("precise-1", pos=(100.0, 200.0, 50.0))])
    return parse_series(feed, sup, "S", VALID)


def by_key(rows, idx):
    return {r[idx]: r for r in rows}


# --- rounds -----------------------------------------------------------------------------------------

def test_round_row_has_sides_winner_economy_and_plant(parsed):
    assert parsed.warnings == []
    assert len(parsed.rounds) == 1
    (series, game, no, att, dfn, winner, win_type, att_lv, def_lv, px, py, pt, planter) = parsed.rounds[0]
    assert (series, game, no) == ("S", "G1", 1)
    assert (att, dfn, winner, win_type) == ("T1", "T2", "T1", "bombDetonated")
    assert (att_lv, def_lv) == (4700 + 3900, 2900 + 800)
    assert (px, py, pt, planter) == (700, 800, 30.0, "a1")


def test_round_players_get_agent_primary_weapon_spawn_death_and_operator_pickup(parsed):
    rp = by_key(parsed.round_players, 3)
    assert set(rp) == {"a1", "a2", "d1", "d2"}
    # (series, game, round, player, team, side, agent, weapon, loadout, spawn_x, spawn_y, death_t, op_pickup_t)
    # Spawn comes from the round-start state (0, -5000), not the freeze-end position (0, -1000).
    assert rp["a1"][4:] == ("T1", "attacker", "jett", "operator", 4700, 0, -5000, None, 10.0)
    assert rp["d2"][9:11] == (150, 5000)
    assert rp["a2"][6:8] == ("sova", "vandal")
    assert rp["a2"][11] == 20.0  # killed at wall 150 -> 20 s after the barriers dropped
    assert rp["d1"][7] == "spectre" and rp["d1"][11] == 16.0
    assert rp["d2"][7] == "classic" and rp["d2"][11] is None  # survived the round
    assert rp["d2"][12] is None  # never touched an Operator


def test_no_round_start_state_means_no_spawn_not_the_freeze_end_position(tmp_path):
    feed = Feed().at(0).emit(F.started_feed()).at(1).emit(F.started_game("G1"))
    full_round(feed, spawn_state=False)
    path = feed.at(300).emit(F.ended_game("G1")).write(tmp_path / "feed.jsonl.zst")
    sup = write_jsonl_zst(tmp_path / "sup.jsonl.zst", [])
    rp = by_key(parse_series(path, sup, "S", VALID).round_players, 3)
    assert rp["a1"][9:11] == (None, None)
    assert rp["a1"][7] == "operator"  # the rest of the freeze-end state is still read


def test_operator_pickup_time_is_the_first_pickup_only(parsed):
    rp = by_key(parsed.round_players, 3)
    assert rp["a1"][12] == 10.0  # second pickup at +11 s is ignored


# --- casts ------------------------------------------------------------------------------------------

def test_cast_joined_with_supplement_uses_precise_position_and_aim(parsed):
    casts = by_key(parsed.casts, 0)
    c = casts["precise-1"]
    # (event, series, game, round, player, team, side, agent, ability, slot, t, x, y, z, vx, vy, vz, quality, dt, precise)
    assert c[1:11] == ("S", "G1", 1, "a2", "T1", "attacker", "sova", "recon-bolt", "ABILITY_1", 5.0)
    assert c[11:17] == (100.0, 200.0, 50.0, 1.0, 0.0, 0.0)
    assert c[17:] == ("interpolated", 200, 1)


def test_buy_phase_cast_without_supplement_falls_back_to_grid_position(parsed):
    c = by_key(parsed.casts, 0)["buy-1"]
    assert c[10] == -20.0  # cast 20 s before the barriers dropped
    assert c[7] == "killjoy"  # agent resolved at round close, although the cast came before freeze-end
    assert c[11:13] == (500.0, 600.0)
    assert c[13:17] == (None, None, None, None)  # no height, no aim without the supplement
    assert c[17:] == ("grid_only", None, 0)


def test_cast_without_any_position_is_dropped(parsed):
    assert "nopos-1" not in by_key(parsed.casts, 0)
    assert len(parsed.casts) == 2


# --- kills ------------------------------------------------------------------------------------------

def test_kills_mark_only_the_first_as_opening_and_keep_missing_positions_empty(parsed):
    # (series, game, round, t, killer, killer_team, victim, victim_team, weapon, kx, ky, vx, vy, opening)
    first, second = sorted(parsed.kills, key=lambda k: k[3])
    assert first[3:] == (16.0, "a1", "T1", "d1", "T2", "operator", 20.0, 20.0, 30.0, 30.0, 1)
    assert second[3:] == (20.0, "d2", "T2", "a2", "T1", "classic", None, None, 40.0, 40.0, 0)


# --- position samples -------------------------------------------------------------------------------

def test_samples_come_from_every_positioned_event_and_skip_dead_players_in_snapshots(parsed):
    src = {}
    for s in parsed.samples:
        src.setdefault(s[9], []).append(s)
    assert len(src["freeze_end"]) == 4 and all(s[6] == 0.0 for s in src["freeze_end"])
    assert {s[3] for s in src["plant_snapshot"]} == {"a1", "d2"}  # dead players have no position
    assert len(src["ability"]) == 2  # the cast with no position adds no sample
    assert len(src["pickup"]) == 2
    assert len(src["damage_dealt"]) == len(src["damage_taken"]) == 1
    assert len(src["kill"]) == 1  # the second killer had no position
    assert len(src["death"]) == 2
    buy = next(s for s in src["ability"] if s[3] == "d1")
    assert buy[6] == -20.0 and buy[4:6] == ("T2", "defender")


# --- scope: sessions, rolled-back games, incomplete rounds ------------------------------------------

def test_games_not_listed_as_valid_are_ignored(tmp_path):
    feed = Feed().at(0).emit(F.started_feed()).at(1).emit(F.started_game("G0"))
    full_round(feed, "G0", 1, 100)  # an attempt that was rolled back
    feed.at(300).emit(F.ended_game("G0")).at(301).emit(F.started_game("G1"))
    full_round(feed, "G1", 1, 400)
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", VALID)
    assert {r[1] for r in rec.rounds} == {"G1"}
    assert {c[2] for c in rec.casts} == {"G1"}
    assert {s[1] for s in rec.samples} == {"G1"}


def test_a_restarted_feed_starts_a_new_session(tmp_path):
    feed = Feed().at(0).emit(F.started_feed()).at(1).emit(F.started_game("G1"))
    full_round(feed, "G1", 1, 100)  # session 1: not the valid copy
    feed.at(300).emit(F.started_feed()).at(301).emit(F.started_game("G1"))
    full_round(feed, "G1", 1, 400)  # session 2: the valid copy
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", {(2, "G1"): 1})
    assert len(rec.rounds) == 1
    assert len(rec.kills) == 2  # not 4: the session-1 copy is dropped


def test_feed_without_a_start_event_counts_as_session_one(tmp_path):
    feed = Feed().at(1).emit(F.started_game("G1"))
    full_round(feed, "G1", 1, 100)
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", VALID)
    assert len(rec.rounds) == 1


def test_round_without_a_winner_is_skipped_with_a_warning(tmp_path):
    feed = Feed().at(0).emit(F.started_feed()).at(1).emit(F.started_game("G1"))
    feed.at(100).emit(F.started_round(1)).at(130).emit(F.freeze_end("G1", freeze_teams()))
    feed.at(140).emit(F.kill(A1, (1, 1), D1, (2, 2), "vandal"))
    full_round(feed, "G1", 1, 200)  # the round is replayed and completes
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", VALID)
    assert len(rec.rounds) == 1
    assert len(rec.kills) == 2  # the abandoned attempt's kill is not kept
    assert len(rec.warnings) == 1 and "round 1: incomplete" in rec.warnings[0]


def test_a_rolled_back_round_keeps_only_the_replayed_attempt(tmp_path):
    # Seen in the official data: round 14 completes, round 15 starts, then the match is restored to the
    # start of round 14 and it is played again. Only the replay counts.
    feed = Feed().at(0).emit(F.started_game("G1"))
    full_round(feed, "G1", 1, 100)
    feed.at(300).emit(F.started_round(2)).at(330).emit(F.freeze_end("G1", freeze_teams()))
    feed.at(340).emit(F.kill(A1, (1, 1), D1, (2, 2), "vandal"), F.kill(A2, (3, 3), D2, (4, 4), "vandal"))
    feed.at(350).emit(F.team_won("T1"), F.ended_round(2, {"T1": (True, "opponentEliminated"), "T2": (False, "")}))
    feed.at(360).emit(F.started_round(3))  # abandoned when the match is restored
    full_round(feed, "G1", 2, 500)  # the replay of round 2: different winner and kills
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", VALID)
    assert [r[2] for r in rec.rounds] == [1, 2]
    assert len(rec.round_players) == 8
    r2_kills = [k for k in rec.kills if k[2] == 2]
    assert len(r2_kills) == 2 and {k[4] for k in r2_kills} == {"a1", "d2"}  # the replay's kills only
    assert len({c[0] for c in rec.casts}) == len(rec.casts)
    assert len([s for s in rec.samples if s[2] == 2 and s[9] == "freeze_end"]) == 4
    assert any("round 2: replayed" in w for w in rec.warnings)


def test_inactive_roster_players_are_not_counted_as_playing(tmp_path):
    teams = freeze_teams()
    bench = player("bench", None, x=0, y=0, loadout=0, items=())
    bench["participationStatus"] = "inactive"
    bench["character"] = {"id": "", "name": ""}
    del bench["position"]
    teams[1]["players"].append(bench)
    feed = Feed().at(0).emit(F.started_game("G1")).at(100).emit(F.started_round(1))
    feed.at(130).emit(F.freeze_end("G1", teams))
    feed.at(170).emit(F.team_won("T2"), F.ended_round(1, {"T2": (True, "opponentEliminated"), "T1": (False, "")}))
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", VALID)
    assert {rp[3] for rp in rec.round_players} == {"a1", "a2", "d1", "d2"}
    assert rec.rounds[0][8] == 2900 + 800


def test_round_without_full_state_at_freeze_end_has_no_sides_and_is_skipped(tmp_path):
    feed = Feed().at(0).emit(F.started_game("G1")).at(100).emit(F.started_round(1))
    feed.at(130).emit(F.freeze_end("G1", [], full_state=False))
    feed.at(170).emit(F.team_won("T1"), F.ended_round(1, {"T1": (True, "opponentEliminated")}))
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", VALID)
    assert rec.rounds == [] and rec.round_players == []
    assert len(rec.warnings) == 1


def test_round_that_never_left_the_buy_phase_is_dropped(tmp_path):
    feed = Feed().at(0).emit(F.started_game("G1")).at(100).emit(F.started_round(1))
    feed.at(110).emit(F.ability("x", "a1", "T1", "attacker", "updraft", (1, 1)))
    feed.at(120).emit(F.ended_game("G1"))
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", VALID)
    assert rec.rounds == [] and rec.casts == [] and rec.samples == []


def test_round_number_falls_back_to_the_round_id(tmp_path):
    feed = Feed().at(0).emit(F.started_game("G1")).at(100).emit(F.started_round(7, with_sequence=False))
    feed.at(130).emit(F.freeze_end("G1", freeze_teams()))
    feed.at(170).emit(F.team_won("T2"), F.ended_round(7, {"T2": (True, "opponentEliminated"), "T1": (False, "")}))
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", VALID)
    assert [r[2] for r in rec.rounds] == [7]
    assert rec.rounds[0][5:7] == ("T2", "opponentEliminated")


def test_winner_comes_from_round_end_when_team_won_round_is_missing(tmp_path):
    feed = Feed().at(0).emit(F.started_game("G1")).at(100).emit(F.started_round(1))
    feed.at(130).emit(F.freeze_end("G1", freeze_teams()))
    feed.at(170).emit(F.ended_round(1, {"T1": (False, ""), "T2": (True, "defuse")}))
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", VALID)
    assert rec.rounds[0][5:7] == ("T2", "defuse")


def test_many_rounds_keep_their_own_time_anchor(tmp_path):
    rec = parse_series(one_game_feed(rounds=3).write(tmp_path / "f.zst"), None, "S", VALID)
    assert [r[2] for r in rec.rounds] == [1, 2, 3]
    assert {r[11] for r in rec.rounds} == {30.0}  # plant time is relative to each round's own freeze-end
    assert sorted(k[3] for k in rec.kills) == [16.0, 16.0, 16.0, 20.0, 20.0, 20.0]
    assert len(rec.round_players) == 12


def test_agents_reset_between_games(tmp_path):
    feed = Feed().at(0).emit(F.started_game("G1"))
    full_round(feed, "G1", 1, 100)
    feed.at(300).emit(F.ended_game("G1")).at(301).emit(F.started_game("G2"))
    # In game 2 the freeze-end state carries no agents: nothing must leak over from game 1.
    teams = freeze_teams()
    for t in teams:
        for p in t["players"]:
            p.pop("character")
    feed.at(400).emit(F.started_round(1)).at(430).emit(F.freeze_end("G2", teams))
    feed.at(440).emit(F.ability("g2", "a1", "T1", "attacker", "updraft", (1, 1)))
    feed.at(470).emit(F.team_won("T1"), F.ended_round(1, {"T1": (True, "opponentEliminated"), "T2": (False, "")}))
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", {(1, "G1"): 1, (1, "G2"): 2})
    g2 = [rp for rp in rec.round_players if rp[1] == "G2"]
    assert len(g2) == 4 and all(rp[6] is None for rp in g2)
    assert by_key(rec.casts, 0)["g2"][7] is None


# --- supplement -------------------------------------------------------------------------------------

def test_supplement_uses_the_interpolated_sample(tmp_path):
    path = write_jsonl_zst(tmp_path / "s.zst", [supplement_row("e1", before_ms=-40, after_ms=60)])
    assert load_supplement(path)["e1"] == (100.0, 200.0, 50.0, 1.0, 0.0, 0.0, "interpolated", 100, "ABILITY_1")


def test_supplement_gap_uses_the_closest_frame(tmp_path):
    rows = [
        supplement_row("late", quality="gap_exceeded", before_ms=-900, after_ms=200, interpolated=False),
        supplement_row("early", quality="gap_exceeded", before_ms=-50, after_ms=1200, interpolated=False),
        supplement_row("one_side", quality="gap_exceeded", before_ms=-700, after_ms=None, interpolated=False),
    ]
    sup = load_supplement(write_jsonl_zst(tmp_path / "s.zst", rows))
    assert sup["late"][0] == 110.0 and sup["late"][7] == 1100  # frame_after is closer
    assert sup["early"][0] == 90.0  # frame_before is closer
    assert sup["one_side"][0] == 90.0 and sup["one_side"][7] is None


def test_supplement_skips_rows_without_a_grid_event_or_a_position(tmp_path):
    rows = [
        supplement_row("not_in_grid", in_grid=False),
        {**supplement_row("x"), "grid_event_id": None},
        supplement_row("no_interp", interpolated=False),
        supplement_row("gap_no_frames", quality="gap_exceeded", before_ms=None, after_ms=None, interpolated=False),
        supplement_row("ok"),
    ]
    assert set(load_supplement(write_jsonl_zst(tmp_path / "s.zst", rows))) == {"ok"}


def test_missing_supplement_file_means_no_precise_casts(tmp_path):
    assert load_supplement(tmp_path / "absent.zst") == {}
    rec = parse_series(one_game_feed().write(tmp_path / "f.zst"), tmp_path / "absent.zst", "S", VALID)
    assert {c[19] for c in rec.casts} == {0}


# --- small helpers ----------------------------------------------------------------------------------

def test_reader_skips_blank_lines(tmp_path):
    path = tmp_path / "b.zst"
    from tests.feedkit import _zstd

    with _zstd.open(path, "wt", encoding="utf-8") as f:
        f.write('{"a": 1}\n\n   \n{"a": 2}\n')
    assert [r["a"] for r in iter_jsonl_zst(path)] == [1, 2]


def test_timestamps_parse_utc_with_z():
    assert ts_ms("1970-01-01T00:00:01.500Z") == 1500
    assert ts_ms("2025-03-01T12:00:00.250Z") - ts_ms("2025-03-01T12:00:00.000Z") == 250


@pytest.mark.parametrize("items,expected", [
    (["melee", "classic", "operator", "vandal"], "operator"),
    (["melee", "ghost", "spectre"], "spectre"),
    (["melee", "classic"], "classic"),
    (["melee", "spike"], None),
    ([None, "sheriff"], "sheriff"),
    ([], None),
])
def test_primary_weapon_picks_the_highest_ranked_gun(items, expected):
    assert primary_weapon(items) == expected
