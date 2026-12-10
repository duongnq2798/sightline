"""Bring-your-own-data path: a folder of GRID series files, no hackathon meta/*.csv (synthetic feeds only)."""
from __future__ import annotations

import gzip
import json
import sqlite3
import zipfile

import pytest

from sightline import config
from sightline.ingest import build as build_mod
from sightline.ingest.discover import (
    SeriesCatalog, iter_jsonl, merge_catalogs, open_text, scan_folder, split_tournament,
)
from sightline.ingest.feed import parse_series
from sightline.ingest.integrity import check_store

from tests.feedkit import Feed, final_state, game_state, rolled_back_game, supplement_row, tournament
from tests.test_feed_parser import full_round

F = Feed


def series_feed(series_id: str = "S", *, title: str = "val", valid: bool = True) -> Feed:
    """A best-of-3 that went 2-0, with a map that was started, abandoned and rolled back before game 1.

    Game IDs are G0..G2 for series "S" and prefixed otherwise, as GRID game IDs are unique across series.
    """
    g = (lambda n: f"G{n}") if series_id == "S" else (lambda n: f"{series_id}-G{n}")
    feed = Feed(series_id).at(0).emit(F.started_feed(), tournament("Test Cup 2026 (Playoffs: Upper Bracket)"))
    feed.at(1).emit(F.started_game(g(0)))
    full_round(feed, g(0), 1, 10)  # complete round on the abandoned attempt: must not survive
    feed.at(90).emit(rolled_back_game(g(0)))
    feed.at(100).emit(F.started_game(g(1)))
    full_round(feed, g(1), 1, 200)
    full_round(feed, g(1), 2, 400)
    feed.at(600).emit(F.ended_game(g(1))).at(601).emit(F.started_game(g(2)))
    full_round(feed, g(2), 1, 700)
    games = [game_state(g(1), 1, "ascent", "T1"), game_state(g(2), 2, "lotus", "T1", score=(13, 11))]
    return feed.at(900).emit(final_state(games, valid=valid, title=title))


def zip_feed(feed: Feed, path):
    raw = path.with_suffix(".tmp.jsonl")
    raw.write_text("".join(json.dumps(e) + "\n" for e in feed.envelopes), encoding="utf-8")
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.write(raw, f"events_{feed.series_id}_grid.jsonl")
    raw.unlink()
    return path


# --- discovering the game list from the feed --------------------------------------------------------

def test_discovery_keeps_only_games_in_the_final_state(tmp_path):
    rec = parse_series(series_feed().write(tmp_path / "f.zst"), None, "S", None)
    assert sorted({(r[1], r[2]) for r in rec.rounds}) == [("G1", 1), ("G1", 2), ("G2", 1)]
    assert "G0" not in {k[1] for k in rec.kills}
    assert "G0" not in {s[1] for s in rec.samples}


def test_warnings_from_a_rolled_back_game_are_not_reported(tmp_path):
    from tests.test_feed_parser import freeze_teams

    feed = Feed().at(0).emit(F.started_game("G0")).at(10).emit(F.started_round(1))
    feed.at(40).emit(F.freeze_end("G0", freeze_teams()))  # unfinished round: would warn
    feed.at(60).emit(rolled_back_game("G0")).at(70).emit(F.started_game("G1"))
    full_round(feed, "G1", 1, 100)
    feed.at(300).emit(final_state([game_state("G1", 1, "ascent", "T1")]))
    assert parse_series(feed.write(tmp_path / "f.zst"), None, "S", None).warnings == []
    explicit = parse_series(tmp_path / "f.zst", None, "S", {(1, "G0"): 1, (1, "G1"): 1})
    assert len(explicit.warnings) == 1  # with G0 explicitly in scope it is reported


def test_discovery_rebuilds_the_games_table(tmp_path):
    cat = parse_series(series_feed().write(tmp_path / "f.zst"), None, "S", None).catalog
    assert cat.title == "val"
    assert cat.series["event"] == "Test Cup 2026" and cat.series["stage"] == "Playoffs"
    assert cat.series["teams"] == "Team One vs Team Two"
    g1, g2 = cat.games
    assert (g1["game_id"], g1["game_number"], g1["map"], g1["patch"]) == ("G1", 1, "ascent", "10.04")
    assert (g1["winner_team_id"], g1["team1_name"], g1["team2_id"]) == ("T1", "Team One", "T2")
    assert (g1["session"], g1["session_valid"], g1["finished"]) == (1, True, True)
    assert (g2["map"], g2["team1_score"], g2["team2_score"]) == ("lotus", 13, 11)
    assert cat.players["a1"] == ("A1", "T1")


def test_discovery_carries_grids_valid_flag(tmp_path):
    cat = parse_series(series_feed(valid=False).write(tmp_path / "f.zst"), None, "S", None).catalog
    assert {g["session_valid"] for g in cat.games} == {False}


def test_each_feed_session_keeps_its_own_games(tmp_path):
    feed = series_feed()
    # A second session recorded later starts with an empty games list (as in two official files).
    feed.at(5000).emit(F.started_feed()).at(5001).emit(F.started_game("G9"))
    full_round(feed, "G9", 1, 5100)
    feed.at(5300).emit(final_state([game_state("G9", 1, "bind", "T2")]))
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", None)
    assert [(g["game_id"], g["session"]) for g in rec.catalog.games] == [("G1", 1), ("G2", 1), ("G9", 2)]
    assert {r[1] for r in rec.rounds} == {"G1", "G2", "G9"}


def test_a_feed_without_a_final_state_keeps_nothing(tmp_path):
    feed = Feed().at(0).emit(F.started_game("G1"))
    full_round(feed, "G1", 1, 100)
    # The freeze-end and plant events carry full state, but only for the game being played, without a map.
    rec = parse_series(feed.write(tmp_path / "f.zst"), None, "S", None)
    assert [g["map"] for g in rec.catalog.games] == [""]


@pytest.mark.parametrize("name,expected", [
    ("VCT Americas - Kickoff 2025 (Knockouts: Knockouts)", ("VCT Americas - Kickoff 2025", "Knockouts")),
    ("Game Changers NA - Split 1 2025 (Swiss Stage)", ("Game Changers NA - Split 1 2025", "Swiss Stage")),
    ("Friendly scrim", ("Friendly scrim", "")),
    (None, ("", "")),
])
def test_tournament_names_split_into_event_and_stage(name, expected):
    assert split_tournament(name) == expected


def test_teams_and_players_merge_across_series():
    def cat(sid, start, team_name, player_team):
        return SeriesCatalog(series={"series_id": sid, "event": f"Cup {sid}", "stage": "", "scheduled_start": start, "teams": ""},
                             games=[], teams={"T1": team_name, "T2": "Other"}, players={"p1": ("Ace", player_team)}, title="val")
    teams, players, series = merge_catalogs([cat("2", "2025-06-01", "New Name", "T2"), cat("1", "2025-01-01", "Old Name", "T1")])
    t1 = next(t for t in teams if t["team_id"] == "T1")
    assert (t1["name"], t1["other_names"], t1["series_count"], t1["events"]) == ("New Name", "Old Name", 2, "Cup 1; Cup 2")
    assert players == [{"player_id": "p1", "name": "Ace", "latest_team_id": "T2", "latest_team_name": "Other"}]
    assert len(series) == 2


# --- reading the files GRID delivers ----------------------------------------------------------------

def test_every_accepted_format_reads_the_same(tmp_path):
    rows = [{"a": 1}, {"a": 2}]
    text = "".join(json.dumps(r) + "\n" for r in rows)
    (tmp_path / "x.jsonl").write_text(text, encoding="utf-8")
    with gzip.open(tmp_path / "x.jsonl.gz", "wt", encoding="utf-8") as f:
        f.write(text)
    with zipfile.ZipFile(tmp_path / "x.zip", "w") as z:
        z.writestr("events_1_grid.jsonl", text)
    from tests.feedkit import write_jsonl_zst
    write_jsonl_zst(tmp_path / "x.jsonl.zst", rows)
    for name in ("x.jsonl", "x.jsonl.gz", "x.zip", "x.jsonl.zst"):
        assert list(iter_jsonl(tmp_path / name)) == rows, name


def test_a_zip_must_hold_exactly_one_jsonl(tmp_path):
    with zipfile.ZipFile(tmp_path / "two.zip", "w") as z:
        z.writestr("a.jsonl", "{}\n")
        z.writestr("b.jsonl", "{}\n")
    with pytest.raises(ValueError, match="found 2"):
        with open_text(tmp_path / "two.zip"):
            pass


def test_folder_scan_classifies_files_by_content_not_name(tmp_path):
    zip_feed(series_feed("101"), tmp_path / "download (3).zip")
    sub = tmp_path / "nested"
    sub.mkdir()
    series_feed("102").write(sub / "whatever.jsonl.zst")
    series_feed("101").write(sub / "copy-of-101.jsonl.zst")
    with gzip.open(tmp_path / "abilities.jsonl.gz", "wt", encoding="utf-8") as f:
        f.write(json.dumps({**supplement_row("101-G1:precise-1"), "series_id": "101"}) + "\n")
    (tmp_path / "notes.jsonl").write_text('{"hello": "world"}\n', encoding="utf-8")
    (tmp_path / "broken.jsonl").write_text("not json\n", encoding="utf-8")
    (tmp_path / "games.csv").write_text("a,b\n", encoding="utf-8")

    found = scan_folder(tmp_path)
    assert {k: v.name for k, v in found.feeds.items()} == {"101": "download (3).zip", "102": "whatever.jsonl.zst"}
    assert found.supplements["101"].name == "abilities.jsonl.gz"
    assert sorted(s.split(":")[0] for s in found.skipped) == ["broken.jsonl", "copy-of-101.jsonl.zst", "notes.jsonl"]


# --- end to end ---------------------------------------------------------------------------------------

@pytest.fixture
def own_folder(tmp_path, monkeypatch):
    folder = tmp_path / "my-grid-downloads"
    folder.mkdir()
    zip_feed(series_feed("101"), folder / "events_101_grid.jsonl.zip")
    series_feed("102").write(folder / "events_102_grid.jsonl.zst")
    series_feed("103", title="lol").write(folder / "events_103_grid.jsonl.zst")
    with gzip.open(folder / "101-abilities.jsonl.gz", "wt", encoding="utf-8") as f:
        f.write(json.dumps({**supplement_row("101-G1:precise-1"), "series_id": "101"}) + "\n")
    cache = tmp_path / "cache"
    monkeypatch.setattr(config, "CACHE_DIR", cache)
    monkeypatch.setattr(config, "DB_PATH", cache / "sightline.sqlite")
    return folder


def test_build_from_a_folder_of_your_own_grid_files(own_folder):
    db = sqlite3.connect(build_mod.build(workers=1, feeds=own_folder))
    one = lambda sql: db.execute(sql).fetchone()[0]  # noqa: E731
    assert [name for name, bad in check_store(db) if bad] == []
    assert one("SELECT count(*) FROM series") == 2  # the League of Legends file is refused
    assert one("SELECT count(*) FROM games") == 4 and one("SELECT count(*) FROM games WHERE valid = 1") == 4
    assert one("SELECT group_concat(DISTINCT map) FROM (SELECT map FROM games ORDER BY map)") == "ascent,lotus"
    assert one("SELECT count(*) FROM rounds") == 6
    assert one("SELECT count(*) FROM rounds WHERE map IS NULL") == 0
    assert one("SELECT count(*) FROM casts WHERE precise = 1") == 1  # supplement matched to series 101 by content
    assert one("SELECT name FROM teams WHERE team_id = 'T1'") == "Team One"
    assert one("SELECT series_count FROM teams WHERE team_id = 'T1'") == 2
    assert one("SELECT latest_team_name FROM players WHERE player_id = 'd1'") == "Team Two"
    info = dict(db.execute("SELECT key, value FROM build_info").fetchall())
    assert info["source"].startswith("feed folder")
    assert "103: not a VALORANT series" in info["errors"]
    db.close()


def test_build_refuses_an_empty_folder(tmp_path):
    with pytest.raises(SystemExit, match="No GRID series events files"):
        build_mod.build(workers=1, feeds=tmp_path)
