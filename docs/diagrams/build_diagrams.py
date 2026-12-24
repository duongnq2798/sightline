"""Draw every diagram in the README and docs: SVG here, PNG copies in png/.

    python docs/diagrams/build_diagrams.py            # needs fonttools and brotli, and `npm ci` done in web/
    python docs/diagrams/build_diagrams.py --png      # also needs playwright with Chromium
    python docs/diagrams/build_diagrams.py --gallery <folder>   # 1500x1000 copies for an image gallery

The build stops when text leaves its box, when texts or boxes overlap, or when a connector crosses something it does
not belong to (kit.Canvas.lint). The shapes are written from the code they describe: when the code changes, change the
diagram here, not the exported file.
"""
from __future__ import annotations

import sys
from pathlib import Path

from kit import BG, INK, INK2, KIND, LIME, LINE, MUTED, ORANGE, STRONG, SURFACE, SURFACE2, TEAL, Canvas

HERE = Path(__file__).resolve().parent


def hero() -> Canvas:
    c = Canvas("hero", 1000, 300, "Sightline",
               "Sightline: what a VALORANT team repeats, counted, with the rounds to prove it. "
               "817 series, 1,983 games and 40,595 rounds analysed.", header=False)
    # The mark's idea at full size: one spot, one aim line. Decoration, not data.
    c.raw(f'<g fill="none" stroke="{LINE}"><circle cx="742" cy="212" r="34"/><circle cx="742" cy="212" r="72"/>'
          f'<path d="M742 212L934 62" stroke="{LIME}" stroke-width="5" stroke-linecap="round"/></g>'
          f'<circle cx="742" cy="212" r="10" fill="{INK}"/><circle cx="934" cy="62" r="8" fill="{LIME}"/>', "back")
    c.mark(40, 44, 60)
    c.text(116, 94, "Sightline", 66, "pro", INK)
    c.text(40, 152, "What a VALORANT team repeats,", 34, "pro", INK)
    c.text(40, 190, "counted, with the rounds to prove it.", 34, "pro", INK)
    x = 40
    for n, what in (("817", "series"), ("1,983", "games"), ("40,595", "rounds")):
        r = c.text(x, 252, n, 24, "mono6", INK)
        r = c.text(r.x + r.w + 8, 252, what, 16, "ui", MUTED)
        x = r.x + r.w + 28
    return c


def system() -> Canvas:
    c = Canvas("system-architecture", 1000, 772, "System architecture",
               "GRID feeds, ability supplements and rosters are read by the ingest pipeline into a local SQLite store. The "
               "analysis engine reads the store, the local API serves findings from it and keeps a result cache, and the "
               "browser app shows them. Everything runs on one computer.",
               "Official match files go in, counted findings come out. Everything runs on one computer.")
    c.band(24, 96, 952, 148, "FILES YOU SUPPLY", "Downloaded by you from the official data repository. Never in this one.")
    c.box("feeds", 40, 134, 296, 96, "input", "GRID match feeds", "Every cast, kill and plant,\none event per line")
    c.box("supp", 352, 134, 296, 96, "input", "Ability supplements", "Where each caster stood\nand where they aimed")
    c.box("meta", 664, 134, 296, 96, "input", "Game list and rosters", "Which games count,\nteam and player names")
    c.band(24, 284, 952, 432, "ONE COMPUTER", "Nothing hosted, no account, no upload. The app calls only its own local API.",
           dash=True, stroke=STRONG, ly=698)
    c.box("ingest", 40, 308, 236, 136, "code", "Ingest pipeline", "Reads the series in parallel, keeps the listed games and sets each round's clock.", "sightline/ingest")
    c.box("store", 382, 308, 236, 136, "disk", "Analysis store", "SQLite: rounds, casts, kills, positions. Read-only once built.", ".cache/sightline.sqlite")
    c.box("analysis", 724, 308, 236, 136, "code", "Analysis engine", "Clusters, rates, intervals and league baselines. No language model.", "sightline/analysis")
    c.box("web", 40, 538, 236, 136, "coach", "Browser app", "Ranked habits on a floor plan, round replays, the match sheet.", "web (React, TypeScript)")
    c.box("api", 382, 538, 236, 136, "code", "Local API", "11 read-only routes on 127.0.0.1. Also serves the built app.", "sightline/api (FastAPI)")
    c.box("cache", 724, 538, 236, 136, "disk", "Result cache", "One JSON file per answer. A rebuild or a new analysis version retires it.", ".cache/results")
    c.link([(158, 244), (158, 308)], ("ingest",))
    c.label(172, 270, "python -m sightline build", "start", font="mono", size=12)
    c.link([(276, 376), (382, 376)], ("ingest", "store"))
    c.label(329, 366, "writes once")
    c.link([(618, 376), (724, 376)], ("store", "analysis"))
    c.label(671, 366, "rounds")
    c.link([(440, 444), (440, 538)], ("store", "api"))
    c.label(428, 495, "one round, for the replay", "end")
    c.link([(842, 444), (842, 492), (560, 492), (560, 538)], ("analysis", "api"))
    c.label(700, 482, "findings with their counts")
    c.link([(276, 588), (382, 588)], ("web", "api"))
    c.label(329, 578, "GET /api")
    c.link([(382, 626), (276, 626)], ("web", "api"))
    c.label(329, 646, "JSON")
    c.link([(618, 606), (724, 606)], ("api", "cache"), both=True)
    c.label(671, 596, "reuse or save")
    c.legend(748, ["input", "code", "disk", "coach"])
    return c


def user_flow() -> Canvas:
    c = Canvas("user-flow", 1000, 520, "User flow",
               "A coach picks a team, a map and how recent the games should be, reads the ranked habits, opens one, replays "
               "its rounds, pins it and prints the match sheet. Picking your own team switches to self-scout.",
               "From picking an opponent to handing the players a printed sheet.")
    W, H, G = 214, 128, 32
    X = [24 + i * (W + G) for i in range(4)]
    y1, y2 = 100, 284
    steps = [("1", "Pick a team", "The first visit opens on the team Cloud9 has met most.", X[0], y1, "code"),
             ("2", "Pick map and games", "Any map they played. All games, the last 10 or the last 20.", X[1], y1, "code"),
             ("3", "Read what they repeat", "Ranked by how often it happens, at worst, and how unusual it is.", X[2], y1, "coach"),
             ("4", "Open one habit", "Its spot on the map, the league's rate and the rounds behind it.", X[3], y1, "coach"),
             ("5", "Watch the round", "Casts, kills, plant and recorded positions on a timeline.", X[3], y2, "coach"),
             ("6", "Pin what matters", "Pins stay in this browser and refresh when the analysis changes.", X[2], y2, "code"),
             ("7", "Print the match sheet", "Each pinned habit with its map, the call and its count.", X[1], y2, "coach")]
    for n, t, b, x, y, k in steps:
        r = c.box(n, x, y, W, H, k, body=b)
        _retitle(c, r, n, t, b)
    r = c.box("self", X[0], y2, W, H, "coach")
    _retitle(c, r, "", "Self-scout", "Pick your own team: the same habits, worded as what an opponent could read.")
    m = y1 + H / 2
    for i in range(3):
        c.link([(X[i] + W, m), (X[i + 1], m)], (str(i + 1), str(i + 2)))
    c.link([(X[3] + W / 2, y1 + H), (X[3] + W / 2, y2)], ("4", "5"))
    m2 = y2 + H / 2
    c.link([(X[3], m2), (X[2] + W, m2)], ("5", "6"))
    c.link([(X[2], m2), (X[1] + W, m2)], ("6", "7"))
    c.link([(X[2] + W / 2, y2), (X[2] + W / 2, y1 + H)], ("6", "3"), dash=True)
    c.label(X[2] + W / 2 + 12, 261, "next habit", "start")
    c.link([(X[0] + W / 2, y1 + H), (X[0] + W / 2, y2)], ("1", "self"))
    c.label(X[0] + W / 2 + 12, 261, "your own team", "start")
    c.text(24, 452, "Want every setup, not only the ranked ones? The Utility, Operator and Attack tabs list them, and open the same replay.", 14, "ui", INK2)
    c.raw(f'<rect x="24" y="483" width="16" height="11" rx="2.5" fill="{SURFACE}" stroke="{STRONG}"/><rect x="190" y="483" width="16" height="11" rx="2.5" fill="{SURFACE}" stroke="{LIME}"/>')
    c.text(48, 493, "The coach's choice", 12.5, "ui", MUTED)
    c.text(214, 493, "What Sightline shows", 12.5, "ui", MUTED)
    return c


def _retitle(c: Canvas, r, n: str, title: str, body: str) -> None:
    """Redraw a box's text with a step number in front of the title."""
    # drop the body the box drew at the title's height
    for t in [t for t, o in c.owners if o is r]:
        c.texts.remove(t)
    c.owners = [(t, o) for t, o in c.owners if o is not r]
    while not c.front[-1].startswith("<rect"):
        c.front.pop()
    x = r.x + 14
    if n:
        c.text(x, r.y + 30, n, 14, "mono6", MUTED, owner=r)
        x += 16
    c.text(x, r.y + 30, title, 16, "ui6", INK, owner=r)
    c.para(r.x + 14, r.y + 56, body, r.w - 28, 13.5, owner=r)


def data_flow() -> Canvas:
    c = Canvas("data-flow", 1000, 820, "Data flow",
               "One recorded ability cast on its way from the GRID feed to a finding: filtered to games that count, put on "
               "the round clock, joined to its caster's position and aim, stored, scoped, clustered, compared and shown.",
               "What happens to one recorded cast on its way to a finding.")
    rows = [
        ("input", "A line in a GRID feed", "One event: a cast, a kill, a plant, with who and when.", "856 series read, 0 errors", "Read as a stream, line by line, many series at once."),
        ("code", "Keep only what was played", "Games not in the official list never enter the store.", "Restored rounds counted once", "When a match restarts a round, the replay replaces the first attempt."),
        ("code", "Put it on the round clock", "Zero is the end of the buy phase.", "Buy-phase casts are negative", "A wall set before the barriers drop shows as before zero."),
        ("code", "Add where the caster stood", "Joined to the ability supplement by event ID.", "99.6% get position and aim", "The rest keep the feed's 2D position, and no aim is made up."),
        ("disk", "Analysis store", "42,556 rounds, 1,403,552 casts, 4,982,868 positions.", "9 invariants checked", "No cast stored twice, at most ten players a round, and seven more."),
        ("code", "Take the rounds in scope", "One team, map and side; all games or the last few.", "40,595 rounds are analysed", "Rounds of games GRID marks invalid stay out of every count."),
        ("code", "Count, then compare", "Rounds with a cast at that spot, then the same for other teams.", "An interval on every habit", "It widens when a habit swings from game to game."),
        ("coach", "A finding on the map", "Its rate, its league rate, and the rounds it came from.", "Every round opens", "Long lists show 40 to 60 rounds and say how many there are."),
    ]
    y, h, g = 100, 66, 20
    for i, (k, t, b, s, n) in enumerate(rows):
        r = c.box(t, 24, y, 440, h, k)
        c.text(40, y + 28, t, 16, "ui6", INK, owner=r)
        c.text(40, y + 50, b, 13, "ui", INK2, owner=r)
        c.raw(f'<path d="M476 {y + h / 2}H508" stroke="{LINE}" stroke-width="1.6"/>')
        c.text(520, y + 28, s, 15, "ui6", INK2)
        c.text(520, y + 50, n, 13, "ui", MUTED)
        if i < len(rows) - 1:
            c.link([(244, y + h), (244, y + h + g)], (t, rows[i + 1][1]))
        y += h + g
    c.legend(796, ["input", "code", "disk", "coach"])
    return c


def components() -> Canvas:
    c = Canvas("component-architecture", 1000, 828, "Component architecture",
               "The modules by layer: the React app calls the FastAPI routes, the routes call the analysis modules through "
               "the result cache, the analysis reads the SQLite store, and the ingest modules write it.",
               "The modules in the repository. An arrow points from a layer to the one it uses.")

    def chip(x, y, w, name, what, kind="code", h=60):
        r = c.box(name, x, y, w, h, kind, fill=SURFACE2)
        c.text(x + 12, y + 25, name, 13.5, "mono6", INK, owner=r)
        c.text(x + 12, y + 46, what, 12.5, "ui", INK2, owner=r)

    def row(y, items, x=40, w=920, gap=12):
        cw = (w - gap * (len(items) - 1)) / len(items)
        for i, it in enumerate(items):
            chip(round(x + i * (cw + gap), 1), y, round(cw, 1), *it)

    c.band(24, 96, 952, 114, "web/src", "React and TypeScript. No UI kit, no chart library.")
    row(134, [("App.tsx", "Team, map, tabs, pins", "coach"), ("views/", "One file per tab", "coach"), ("components/", "Map, replay, cards", "coach"), ("api.ts", "Typed API client")])
    c.band(24, 250, 952, 114, "sightline/api", "FastAPI")
    row(288, [("app.py", "11 GET routes, input checks, the built web app"), ("cache.py", "Memory, then disk; the same request computes once")])
    c.band(24, 404, 952, 258, "sightline/analysis", "NumPy, SciPy, scikit-learn")
    row(442, [("findings.py", "Ranks what the four modules below report, and fills the sentence templates with their counts")])
    row(514, [("setups.py", "Repeated utility"), ("operator.py", "Operator habits"), ("attack.py", "Sites by buy"), ("duels.py", "Opening duels")])
    row(586, [("scope.py", "Which rounds count"), ("maps.py", "Floor plans, sites"), ("stats.py", "Intervals, tests"), ("store.py", "Read-only queries")])
    y = 702
    r = c.box("sqlite", 24, y, 236, 72, "disk")
    c.text(40, y + 30, "sightline.sqlite", 13.5, "mono6", INK, owner=r)
    c.text(40, y + 52, "The analysis store", 12.5, "ui", INK2, owner=r)
    c.boxes.append(type(r)(340, y, 636, 72, "ingest"))
    c.raw(f'<rect x="340" y="{y}" width="636" height="72" rx="8" fill="{SURFACE}" stroke="{STRONG}" stroke-opacity=".6"/><path d="M348 {y + .75}H968" stroke="{STRONG}" stroke-width="2.5"/>')
    c.text(356, y + 30, "sightline/ingest", 13.5, "mono6", INK)
    c.text(356, y + 52, "Finds the feeds, parses them in parallel, builds and indexes the store, checks 9 invariants", 12.5, "ui", INK2)
    c.link([(500, 210), (500, 250)])
    c.label(514, 234, "HTTP, JSON", "start")
    c.link([(500, 364), (500, 404)])
    c.label(514, 388, "plain function calls", "start")
    c.link([(142, 662), (142, 702)], ("sqlite",))
    c.label(156, 686, "reads", "start")
    c.link([(340, 738), (260, 738)], ("sqlite", "ingest"))
    c.label(300, 728, "writes")
    c.legend(806, ["code", "disk", "coach"])
    return c


def sequence() -> Canvas:
    c = Canvas("sequence-diagram", 1000, 742, "Sequence: from a pick to a replay",
               "The coach picks a team and map. The app asks the API for findings; the API looks in the result cache and runs "
               "the analysis only on a miss. The coach opens a round and the API reads it straight from the store.",
               "What happens when a coach picks a team and map, then opens one round.")
    X = [96, 298, 500, 702, 904]
    names = [("Coach", "", "coach"), ("Browser app", "web", "coach"), ("Local API", "api/app.py", "code"), ("Result cache", "api/cache.py", "disk"), ("Analysis", "reads the store", "code")]
    end = 696
    for x, (n, s, k) in zip(X, names):
        c.raw(f'<path d="M{x} 152V{end}" stroke="{LINE}" stroke-width="1.6"/>', "back")
        r = c.box(n, x - 72, 100, 144, 52, k)
        c.text(x, 123 if s else 131, n, 15, "ui6", INK, "middle", owner=r)
        if s:
            c.text(x, 142, s, 12, "mono", MUTED, "middle", owner=r)
    c.back.append(f'<rect x="612" y="292" width="364" height="112" rx="8" fill="none" stroke="{STRONG}" stroke-dasharray="6 5"/>')
    c.text(716, 312, "Only if it is not stored yet", 12.5, "ui6", INK2)

    def msg(y, a, b, s, dash=False):
        x1, x2 = X[a], X[b]
        d = 5 if x2 > x1 else -5
        c.link([(x1 + d, y), (x2 - d, y)], dash=dash, color=INK2 if not dash else MUTED)
        c.label((x1 + x2) / 2, y - 9, s)

    msg(196, 0, 1, "picks team and map")
    msg(234, 1, 2, "GET /api/findings")
    msg(272, 2, 3, "asked before?")
    msg(350, 3, 4, "compute it")
    msg(388, 4, 3, "findings, saved to disk", True)
    msg(438, 3, 2, "the stored JSON", True)
    msg(474, 2, 1, "ranked findings", True)
    msg(508, 1, 0, "cards and map", True)
    msg(556, 0, 1, "opens a round")
    msg(594, 1, 2, "GET /api/round/…")
    msg(632, 2, 1, "every event in it", True)
    msg(670, 1, 0, "the replay", True)
    c.para(516, 590, "A replay is one round read straight from the store: no analysis, nothing to cache.", 172, 13, fill=MUTED)
    c.raw(f'<path d="M24 718h26" stroke="{INK2}" stroke-width="1.6"/><path d="M124 718h26" stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="5 4"/>')
    c.text(58, 722, "Request", 12.5, "ui", MUTED)
    c.text(158, 722, "Answer", 12.5, "ui", MUTED)
    return c


def finding_rules() -> Canvas:
    c = Canvas("finding-rules", 1000, 642, "How a repeated setup becomes a ranked finding",
               "Casts of one ability are grouped by spot. Groups that are frequent, seen in at least three games and aimed "
               "alike go on. Each is compared with every other team in comparable rounds and labelled team-specific, spot "
               "not area, in between or map-standard, which sets its weight in the ranking.",
               "Counting rules with fixed thresholds. No language model takes part.")
    y, w, h = 100, 288, 132
    X = [24, 356, 688]
    c.box("casts", X[0], y, w, h, "disk", "1  Take the casts", "One ability by one team, on one map and side, in the games in scope.")
    c.box("group", X[1], y, w, h, "code", "2  Group them by spot", "DBSCAN joins casts within 3.2\u00a0m for placed devices, 2.6\u00a0m for the rest.")
    c.box("bar", X[2], y, w, h, "code", "3  Is it a habit?", "Low end of the 95% interval at 25% or more. Seen in 4 rounds and 3 games, out of 6 rounds or more. Alike aim, unless a placed device.")
    y2 = 284
    c.box("out", X[1], y2, w, 104, "code", "Left out of the ranking", "Still listed in the Utility tab once it was seen in 3 rounds.")
    c.box("league", X[2], y2, w, 104, "code", "4  Do others do it too?", "Same circle and a wider one of at least 8\u00a0m, in other teams' rounds with the same agent.")
    c.link([(X[0] + w, y + 66), (X[1], y + 66)], ("casts", "group"))
    c.link([(X[1] + w, y + 66), (X[2], y + 66)], ("group", "bar"))
    c.link([(X[2] + w / 2, y + h), (X[2] + w / 2, y2)], ("bar", "league"))
    c.label(X[2] + w / 2 + 12, y + h + 31, "yes", "start")
    c.link([(X[2] + 40, y + h), (X[2] + 40, y + h + 26), (X[1] + w / 2, y + h + 26), (X[1] + w / 2, y2)], ("bar", "out"))
    c.label(X[1] + w / 2 + 14, y + h + 45, "no", "start")
    y3, w3, g3 = 440, 226, 16
    labels = [("Team-specific", "At least 2× the league, at the spot and in the wider circle.", "weight 1.1 to 1.2", "coach"),
              ("Spot, not area", "At least 2× at the spot, 1.25× to 2× in the wider circle.", "weight 0.8", "code"),
              ("In between", "1.25× to 2× at the spot. The card shows the plain multiple.", "weight 0.8", "code"),
              ("Map-standard", "Under 1.25× in either circle. Others do it about as often.", "weight 0.35", "code")]
    bus = 414
    for i, (t, b, s, k) in enumerate(labels):
        x = 24 + i * (w3 + g3)
        r = c.box(t, x, y3, w3, 118, k, t, b)
        c.text(x + 14, y3 + 103, s, 12.5, "mono", LIME if k == "coach" else MUTED, owner=r)
        c.link([(X[2] + w / 2, y2 + 104), (X[2] + w / 2, bus), (x + w3 / 2, bus), (x + w3 / 2, y3)] if abs(x + w3 / 2 - (X[2] + w / 2)) > 1
               else [(X[2] + w / 2, y2 + 104), (X[2] + w / 2, y3)], ("league", t))
    c.text(24, 594, "Rank = low end of the 95% interval × weight, so a frequent habit few others share comes first.", 14, "ui", INK2)
    c.text(24, 617, "Fewer than 20 league rounds to compare: no label, weight 0.7. Placed and thrown devices get 0.05 on top.", 13, "ui", MUTED)
    return c


def anatomy() -> Canvas:
    c = Canvas("finding-anatomy", 1000, 540, "How to read a finding",
               "A finding explained part by part: the habit, its rate with the count and 95% interval, the league's rate on "
               "the same scale, the label, the call for the players and the list of rounds.",
               "One real finding, redrawn to explain it: NRG on Haven, defense. Not a screenshot.")
    x, y, w, h = 310, 100, 380, 412
    c.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{SURFACE}" stroke="{STRONG}"/>')
    ix = x + 24
    c.text(ix, 136, "Toxic Screen lineup at A Sewer", 22, "pro", INK)
    c.text(ix, 160, "s0m on Viper, 14 m from B site, in the buy phase", 13.5, "ui", INK2)
    c.text(ix, 224, "73%", 52, "pro", INK)
    c.text(ix + 98, 204, "30/41", 20, "mono6", INK)
    c.text(ix + 98, 224, "rounds on Viper, 95% CI 44–90%", 12.5, "ui", MUTED)
    # the rate bar: interval, rate, league rate, on one 0 to 100% scale
    bw, by = w - 48, 262
    at = lambda p: round(ix + bw * p, 1)
    c.raw(f'<path d="M{ix} {by}H{ix + bw}" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>'
          f'<path d="M{at(.439)} {by}H{at(.905)}" stroke="{TEAL}" stroke-width="6"/>'
          f'<circle cx="{at(.732)}" cy="{by}" r="7" fill="{INK}"/>'
          f'<path d="M{at(.121)} {by - 11}V{by + 11}" stroke="{ORANGE}" stroke-width="3"/>')
    c.text(ix, by + 30, "Other teams: 12% (176/1,458) within 8 m", 12.5, "ui", INK2)
    c.raw(f'<rect x="{ix}" y="310" width="264" height="26" rx="6" fill="{SURFACE2}" stroke="{LIME}"/>')
    c.text(ix + 12, 328, "Team-specific · 6.1× league within 8 m", 12.5, "ui6", LIME)
    c.text(ix, 366, "The call", 13.5, "ui6", INK)
    c.para(ix, 387, "It is cast before the barriers drop: plan your opening for that sightline to be cut.", bw, 13.5)
    c.raw(f'<path d="M{ix} 442H{ix + bw}" stroke="{LINE}"/>')
    c.text(ix, 466, "By game", 12.5, "ui", MUTED)
    gx = ix + 62
    for s in ("10/11", "11/12", "9/13", "0/5"):
        r = c.text(gx, 466, s, 13, "mono", INK2)
        gx = r.x + r.w + 16
    c.text(ix, 492, "30 rounds, each one opens as a replay", 13, "ui", INK2)

    def note(side, ty, head, body):
        nx = 24 if side == "l" else 722
        c.text(nx, ty, head, 14.5, "ui6", INK)
        c.para(nx, ty + 20, body, 236, 13, fill=MUTED)
        a, b = (264, x + 16) if side == "l" else (714, x + w - 16)
        c.raw(f'<path d="M{a} {ty - 5}H{b}" stroke="{STRONG}" stroke-width="1.2"/><circle cx="{b}" cy="{ty - 5}" r="2.5" fill="{INK2}"/>')

    note("l", 134, "The habit", "Which ability, and from which named place on the map.")
    note("l", 222, "The rate, with its count", "How often, out of how many rounds, and how sure that is.")
    note("l", 328, "The label", "Team-specific: at least twice the league, at the spot and around it.")
    note("l", 466, "Game by game", "Here one game had none at all, so the interval is wide.")
    note("r", 267, "The league, same scale", "The orange mark is other teams' Vipers. White is NRG, teal its 95% interval.")
    note("r", 385, "The call", "What to expect and try. A rule-based suggestion to test in scrims.")
    note("r", 492, "The proof", "Watch any round it counts.")
    return c


ALL = [hero, system, user_flow, data_flow, components, sequence, finding_rules, anatomy]


def main() -> None:
    problems = []
    for fn in ALL:
        c = fn()
        problems += [f"{c.slug}: {p}" for p in c.lint()]
        (HERE / f"{c.slug}.svg").write_text(c.svg(), encoding="utf-8", newline="\n")
        print(f"{c.slug}.svg  {c.w}x{c.h}  {(HERE / f'{c.slug}.svg').stat().st_size // 1024} KB")
    if problems:
        print("\n".join(problems))
        raise SystemExit(f"{len(problems)} layout problems")
    if "--png" in sys.argv:
        png()
    if "--gallery" in sys.argv:
        gallery(Path(sys.argv[sys.argv.index("--gallery") + 1]))


def png() -> None:
    """2x PNG copies; Devpost takes no SVG."""
    from playwright.sync_api import sync_playwright
    (HERE / "png").mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for fn in ALL:
            c = fn()
            page = b.new_page(viewport={"width": c.w, "height": c.h}, device_scale_factor=2)
            page.set_content(f'<body style="margin:0;background:{BG}"><img width="{c.w}" src="data:image/svg+xml;base64,{_b64(c.svg())}">')
            page.wait_for_function("document.images[0].complete")
            page.screenshot(path=HERE / "png" / f"{c.slug}.png")
            page.close()
        b.close()


def gallery(out: Path) -> None:
    """3:2 copies (1500x1000) for the Devpost gallery, each diagram centred on the app's background."""
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1500, "height": 1000}, device_scale_factor=2)
        for i, fn in enumerate(ALL, 1):
            c = fn()
            k = min(1420 / c.w, 940 / c.h)
            page.set_content(f'<body style="margin:0;height:100vh;display:grid;place-items:center;background:{BG}">'
                             f'<img width="{c.w * k:.0f}" src="data:image/svg+xml;base64,{_b64(c.svg())}">')
            page.wait_for_function("document.images[0].complete")
            page.screenshot(path=out / f"{i:02d}-{c.slug}.png")
        b.close()


def _b64(s: str) -> str:
    import base64
    return base64.b64encode(s.encode()).decode()


if __name__ == "__main__":
    main()
