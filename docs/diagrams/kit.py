"""A small SVG kit for the README diagrams.

Text is drawn as glyph outlines taken from the app's own fonts (Barlow Condensed, Inter, JetBrains Mono), so a diagram
looks the same on GitHub, on Devpost and offline: an SVG shown through <img> cannot load a web font. Each SVG keeps a
<title> and a <desc> for screen readers.

Knowing every glyph's width also lets ``Canvas.lint`` fail the build when text leaves its box, when two texts or two
boxes overlap, or when a connector runs through a box it does not belong to.
"""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "web" / "node_modules"

# The app's design tokens (web/src/styles.css).
BG, SURFACE, SURFACE2, LINE, STRONG = "#0c0c0e", "#141417", "#1b1b1f", "#2b2b31", "#6e6e76"
INK, INK2, MUTED = "#f1f1ec", "#c8c8c1", "#9b9b93"
LIME, ORANGE, TEAL = "#c6f24a", "#ec8b3c", "#2fb4be"

# One colour per kind of thing, the same in every diagram.
KIND = {"input": ORANGE, "code": STRONG, "disk": TEAL, "coach": LIME}
KIND_LABEL = {"input": "Files you supply", "code": "Code that runs", "disk": "Stored on your disk", "coach": "What the coach sees"}

_FACES = {
    "pro": ("@fontsource/barlow-condensed/files/barlow-condensed-latin-600-normal.woff2", None),
    "ui": ("@fontsource-variable/inter/files/inter-latin-wght-normal.woff2", {"wght": 400}),
    "ui6": ("@fontsource-variable/inter/files/inter-latin-wght-normal.woff2", {"wght": 620}),
    "mono": ("@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2", {"wght": 450}),
    "mono6": ("@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2", {"wght": 650}),
}


class Face:
    def __init__(self, name: str):
        path, loc = _FACES[name]
        if not (FONTS / path).exists():
            raise SystemExit(f"Font not found: {FONTS / path}\nRun `npm ci` in web/ first.")
        self.name, self.font = name, TTFont(FONTS / path)
        self.upem = self.font["head"].unitsPerEm
        self.cmap = self.font.getBestCmap()
        self.glyphs = self.font.getGlyphSet(location=loc) if loc else self.font.getGlyphSet()

    def glyph(self, ch: str) -> str:
        if ord(ch) not in self.cmap:
            raise ValueError(f"{self.name} has no glyph for {ch!r}")
        return self.cmap[ord(ch)]

    def width(self, s: str, size: float, track: float = 0) -> float:
        return sum(self.glyphs[self.glyph(c)].width for c in s) * size / self.upem + track * max(0, len(s) - 1)

    def path(self, ch: str) -> str:
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.0f}")
        self.glyphs[self.glyph(ch)].draw(pen)
        return pen.getCommands()


_faces: dict[str, Face] = {}


def face(name: str) -> Face:
    if name not in _faces:
        _faces[name] = Face(name)
    return _faces[name]


def wrap(s: str, width: float, size: float, font: str = "ui") -> list[str]:
    out: list[str] = []
    for para in s.split("\n"):
        line = ""
        for word in para.split(" "):
            t = f"{line} {word}".strip()
            if line and face(font).width(t, size) > width:
                out.append(line)
                line = word
            else:
                line = t
        out.append(line)
    return out


@dataclass
class Rect:
    x: float
    y: float
    w: float
    h: float
    name: str = ""

    def hits(self, o: "Rect", slack: float = 0) -> bool:
        return (self.x + slack < o.x + o.w and o.x + slack < self.x + self.w
                and self.y + slack < o.y + o.h and o.y + slack < self.y + self.h)

    def holds(self, o: "Rect", pad: float = 0) -> bool:
        return (o.x >= self.x + pad and o.y >= self.y + pad
                and o.x + o.w <= self.x + self.w - pad and o.y + o.h <= self.y + self.h - pad)


class Canvas:
    def __init__(self, slug: str, w: int, h: int, title: str, desc: str, sub: str | None = None, header: bool = True):
        self.slug, self.w, self.h, self.title, self.desc = slug, w, h, title, desc
        self.back: list[str] = []   # frames, bands
        self.lines: list[str] = []  # connectors, always behind boxes
        self.front: list[str] = []
        self.defs: dict[tuple[str, str], str] = {}
        self.texts: list[Rect] = []
        self.boxes: list[Rect] = []
        self.links: list[tuple[list[tuple[float, float]], tuple[str, ...]]] = []
        self.owners: list[tuple[Rect, Rect]] = []  # (text, the box it must stay in)
        if header:
            self.mark(24, 22, 30)
            self.text(66, 45, title, 25, "pro", INK, track=.2)
            if sub:
                self.text(24, 76, sub, 14, "ui", MUTED)

    # --- drawing -----------------------------------------------------------------------------------------------

    def raw(self, s: str, layer: str = "front") -> None:
        getattr(self, layer).append(s)

    def mark(self, x: float, y: float, s: float) -> None:
        """The product's mark (web/public/favicon.svg)."""
        self.raw(f'<g transform="translate({x} {y}) scale({s / 34:.4f})"><rect width="34" height="34" rx="8" fill="#1f1f23"/>'
                 f'<circle cx="10" cy="24" r="2.8" fill="{INK}"/><path d="M10 24L26 8" stroke="{LIME}" stroke-width="2.6" '
                 f'stroke-linecap="round"/><circle cx="26" cy="8" r="2.2" fill="{LIME}"/></g>')

    def text(self, x: float, y: float, s: str, size: float = 13, font: str = "ui", fill: str = INK2, anchor: str = "start",
             track: float = 0, owner: Rect | None = None, layer: str = "front") -> Rect:
        """``y`` is the baseline."""
        f = face(font)
        w = f.width(s, size, track)
        x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
        k = size / f.upem
        uses, adv = [], 0.0
        for ch in s:
            if ch != " ":
                key = (font, ch)
                if key not in self.defs:
                    self.defs[key] = f"g{len(self.defs)}"
                uses.append(f'<use href="#{self.defs[key]}" x="{adv:.0f}"/>')
            adv += f.glyphs[f.glyph(ch)].width + track / k
        self.raw(f'<g fill="{fill}" transform="translate({x0:.1f} {y:.1f}) scale({k:.5f} -{k:.5f})">{"".join(uses)}</g>', layer)
        r = Rect(x0, y - size * .74, w, size * .94, s)
        self.texts.append(r)
        if owner is not None:
            self.owners.append((r, owner))
        return r

    def para(self, x: float, y: float, s: str, width: float, size: float = 13, font: str = "ui", fill: str = INK2,
             lead: float = 1.42, anchor: str = "start", owner: Rect | None = None) -> float:
        """Wrapped text; returns the baseline after the last line."""
        for line in wrap(s, width, size, font):
            self.text(x, y, line, size, font, fill, anchor, owner=owner)
            y += size * lead
        return y

    def box(self, name: str, x: float, y: float, w: float, h: float, kind: str = "code", title: str = "", body: str = "",
            code: str = "", fill: str = SURFACE, title_size: float = 16, body_size: float = 13) -> Rect:
        """A node: a coloured top edge says what kind of thing it is; title, optional code name, plain-words body."""
        r = Rect(x, y, w, h, name)
        c = KIND[kind]
        self.boxes.append(r)
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{c}" '
                 f'stroke-opacity="{.75 if kind != "code" else .6}"/>'
                 f'<path d="M{x + 8} {y + .75}H{x + w - 8}" stroke="{c}" stroke-width="2.5"/>')
        ty = y + 28
        if title:
            for line in wrap(title, w - 28, title_size, "ui6"):
                self.text(x + 14, ty, line, title_size, "ui6", INK, owner=r)
                ty += title_size * 1.25
        if code:
            for line in code.split("\n"):
                self.text(x + 14, ty + 1, line, 12, "mono", MUTED if kind == "code" else c, owner=r)
                ty += 17
        if body:
            self.para(x + 14, ty + 4, body, w - 28, body_size, owner=r)
        return r

    def band(self, x: float, y: float, w: float, h: float, label: str, note: str = "", dash: bool = False,
             stroke: str = LINE, fill: str = "none", ly: float | None = None) -> Rect:
        self.back.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}"'
                         f'{" stroke-dasharray=" + chr(34) + "6 5" + chr(34) if dash else ""}/>')
        ly = y + 24 if ly is None else ly
        t = self.text(x + 16, ly, label, 13, "mono6", INK2, track=.6)
        if note:
            self.text(t.x + t.w + 14, ly, note, 13, "ui", MUTED)
        return Rect(x, y, w, h, label)

    def link(self, pts: list[tuple[float, float]], ends: tuple[str, ...] = (), color: str = MUTED, dash: bool = False,
             both: bool = False, width: float = 1.6, head: bool = True) -> None:
        """An orthogonal connector with 8 px rounded corners and an arrowhead at the last point."""
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if abs(x1 - x2) > .01 and abs(y1 - y2) > .01:
                raise ValueError(f"{self.slug}: diagonal connector {pts}")
        d = f"M{pts[0][0]} {pts[0][1]}"
        for i in range(1, len(pts)):
            x, y = pts[i]
            if i < len(pts) - 1:
                px, py = pts[i - 1]
                nx, ny = pts[i + 1]
                r = min(8, (abs(x - px) + abs(y - py)) / 2, (abs(nx - x) + abs(ny - y)) / 2)
                ux, uy = _unit(px - x, py - y)
                vx, vy = _unit(nx - x, ny - y)
                d += f"L{x + ux * r:g} {y + uy * r:g}Q{x} {y} {x + vx * r:g} {y + vy * r:g}"
            else:
                d += f"L{x} {y}"
        self.lines.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"'
                          f'{" stroke-dasharray=" + chr(34) + "5 4" + chr(34) if dash else ""}/>')
        if head:
            self._head(pts[-2], pts[-1], color)
        if both:
            self._head(pts[1], pts[0], color)
        self.links.append((pts, ends))

    def _head(self, a: tuple[float, float], b: tuple[float, float], color: str) -> None:
        ux, uy = _unit(b[0] - a[0], b[1] - a[1])
        x, y = b
        px, py = -uy, ux
        self.lines.append(f'<path d="M{x} {y}L{x - ux * 9 + px * 4.5:g} {y - uy * 9 + py * 4.5:g}'
                          f'L{x - ux * 9 - px * 4.5:g} {y - uy * 9 - py * 4.5:g}Z" fill="{color}"/>')

    def label(self, x: float, y: float, s: str, anchor: str = "middle", fill: str = INK2, font: str = "ui", size: float = 12.5) -> None:
        """A connector label. It sits beside its line, never on it."""
        self.text(x, y, s, size, font, fill, anchor)

    def legend(self, y: float, kinds: list[str], x: float = 24) -> None:
        for k in kinds:
            self.raw(f'<rect x="{x}" y="{y - 9}" width="16" height="11" rx="2.5" fill="{SURFACE}" stroke="{KIND[k]}"/>'
                     f'<path d="M{x + 2} {y - 8.6}h12" stroke="{KIND[k]}" stroke-width="2"/>')
            r = self.text(x + 24, y, KIND_LABEL[k], 12.5, "ui", MUTED)
            x = r.x + r.w + 28

    # --- checks ------------------------------------------------------------------------------------------------

    def lint(self) -> list[str]:
        bad = []
        frame = Rect(0, 0, self.w, self.h)
        for t in self.texts:
            if not frame.holds(t, 10):
                bad.append(f"text outside the canvas: {t.name!r}")
        for t, box in self.owners:
            if not box.holds(t, 5):
                bad.append(f"text leaves its box {box.name!r}: {t.name!r}")
        for i, a in enumerate(self.texts):
            for b in self.texts[i + 1:]:
                if a.hits(b, .5):
                    bad.append(f"texts overlap: {a.name!r} / {b.name!r}")
        for i, a in enumerate(self.boxes):
            for b in self.boxes[i + 1:]:
                if a.hits(b):
                    bad.append(f"boxes overlap: {a.name!r} / {b.name!r}")
        for pts, ends in self.links:
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                seg = Rect(min(x1, x2) - .8, min(y1, y2) - .8, abs(x1 - x2) + 1.6, abs(y1 - y2) + 1.6)
                for b in self.boxes:
                    if b.name not in ends and seg.hits(b):
                        bad.append(f"connector {ends} runs through box {b.name!r}")
                for t in self.texts:
                    if seg.hits(t):
                        bad.append(f"connector {ends} runs through text {t.name!r}")
        return bad

    def svg(self) -> str:
        glyphs = "".join(f'<path id="{i}" d="{face(f).path(c)}"/>' for (f, c), i in self.defs.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'role="img" aria-labelledby="{self.slug}-title {self.slug}-desc">'
                f'<title id="{self.slug}-title">{escape(self.title)}</title><desc id="{self.slug}-desc">{escape(self.desc)}</desc>'
                f'<defs>{glyphs}</defs><rect x=".5" y=".5" width="{self.w - 1}" height="{self.h - 1}" rx="14" fill="{BG}" stroke="{LINE}"/>'
                + "\n".join(self.back + self.lines + self.front) + "</svg>\n")


def _unit(x: float, y: float) -> tuple[float, float]:
    n = (x * x + y * y) ** .5 or 1
    return round(x / n), round(y / n)
