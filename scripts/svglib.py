"""Tiny SVG toolkit for the profile README.

Text is converted to glyph outlines (shared <defs> + <use>), so every card
renders identically on GitHub, in any browser, with no web fonts and no
font files published in this repository.
"""

from __future__ import annotations

import html
import os
import urllib.request
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CACHE = ROOT / ".cache" / "fonts"

# Brand palette (matches the website).
INK = "#171412"
INK_PANEL = "#151316"
PAPER = "#f6f1e6"
PAPER_SOFT = "#fbf8f1"
PINK = "#ff3d8f"
PINK_DEEP = "#d81b6a"
TEAL = "#0ea7a5"
TEAL_BRIGHT = "#3ee6d6"
VIOLET = "#8b5cf6"
GOLD = "#ffc83d"

# Open-licensed fonts (SIL OFL), fetched on demand from google/fonts.
OFL_FONTS = {
    "Sora[wght].ttf": "https://github.com/google/fonts/raw/main/ofl/sora/Sora%5Bwght%5D.ttf",
    "JetBrainsMono[wght].ttf": "https://github.com/google/fonts/raw/main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
    "Anton-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf",
}

# The website's display fonts are not redistributable: they are read from a
# local folder (BRAND_FONTS) and only their outlines end up in the SVGs.
BRAND_FONTS = Path(
    os.environ.get(
        "BRAND_FONTS",
        ROOT.parent / "website/mywebsite/mysite_django/static/fonts",
    )
)


def ofl_path(name: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / name
    if not p.exists():
        req = urllib.request.Request(OFL_FONTS[name], headers={"User-Agent": "readme-builder"})
        with urllib.request.urlopen(req, timeout=60) as r:
            p.write_bytes(r.read())
    return p


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def num(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


# --------------------------------------------------------------------------- fonts


class Font:
    """A font whose text is emitted as reusable glyph outlines."""

    _count = 0

    def __init__(self, path: Path | str, wght: float | None = None, fallback: "Font | None" = None,
                 space: float = 1.0):
        tt = TTFont(str(path))
        if wght is not None and "fvar" in tt:
            tt = instancer.instantiateVariableFont(tt, {"wght": wght}, updateFontNames=False)
        self.tt = tt
        self.gs = tt.getGlyphSet()
        self.cmap = tt.getBestCmap()
        self.upm = tt["head"].unitsPerEm
        self.hmtx = tt["hmtx"]
        os2 = tt["OS/2"]
        self.cap = getattr(os2, "sCapHeight", 0) or int(self.upm * 0.7)
        self.fallback = fallback
        self.space = space
        Font._count += 1
        self.prefix = f"f{Font._count}"
        self.kern = self._read_kerning()

    # Pair kerning from GPOS (PairPos formats 1 and 2, through Extension lookups).
    def _read_kerning(self) -> dict[tuple[str, str], int]:
        pairs: dict[tuple[str, str], int] = {}
        if "GPOS" not in self.tt:
            return pairs
        gpos = self.tt["GPOS"].table
        if not gpos.LookupList:
            return pairs
        for lookup in gpos.LookupList.Lookup:
            for st in lookup.SubTable:
                kind = lookup.LookupType
                if kind == 9:
                    kind, st = st.ExtensionLookupType, st.ExtSubTable
                if kind != 2:
                    continue
                cov = st.Coverage.glyphs
                if st.Format == 1:
                    for g1, ps in zip(cov, st.PairSet):
                        for rec in ps.PairValueRecord:
                            v = getattr(rec.Value1, "XAdvance", 0) if rec.Value1 else 0
                            if v and (g1, rec.SecondGlyph) not in pairs:
                                pairs[(g1, rec.SecondGlyph)] = v
                elif st.Format == 2:
                    c1 = st.ClassDef1.classDefs if st.ClassDef1 else {}
                    c2 = st.ClassDef2.classDefs if st.ClassDef2 else {}
                    by_class2: dict[int, list[str]] = {}
                    for g, c in c2.items():
                        by_class2.setdefault(c, []).append(g)
                    for g1 in cov:
                        rec1 = st.Class1Record[c1.get(g1, 0)]
                        for ci, rec2 in enumerate(rec1.Class2Record):
                            v = getattr(rec2.Value1, "XAdvance", 0) if rec2.Value1 else 0
                            if not v:
                                continue
                            for g2 in by_class2.get(ci, []):
                                pairs.setdefault((g1, g2), v)
        return pairs

    def advance(self, g: str) -> float:
        adv = self.hmtx[g][0]
        return adv * self.space if g == self.cmap.get(32) else adv

    def glyph(self, ch: str) -> tuple["Font", str]:
        g = self.cmap.get(ord(ch))
        if g is None and self.fallback is not None:
            return self.fallback.glyph(ch)
        return self, (g or ".notdef")

    def width(self, text: str, size: float, ls: float = 0.0) -> float:
        w, prev = 0.0, None
        for ch in text:
            f, g = self.glyph(ch)
            scale = size / f.upm
            if prev and prev[0] is f:
                w += f.kern.get((prev[1], g), 0) * scale
            w += f.advance(g) * scale + ls * size
            prev = (f, g)
        return w - (ls * size if text else 0)

    def wrap(self, text: str, size: float, max_w: float, ls: float = 0.0) -> list[str]:
        lines: list[str] = []
        for para in text.split("\n"):
            cur = ""
            for word in para.split(" "):
                trial = f"{cur} {word}" if cur else word
                if cur and self.width(trial, size, ls) > max_w:
                    lines.append(cur)
                    cur = word
                else:
                    cur = trial
            lines.append(cur)
        return lines


class Doc:
    """One SVG document: collects glyph defs, gradients, filters and body."""

    def __init__(self, w: float, h: float, title: str, desc: str = ""):
        self.w, self.h = w, h
        self.title, self.desc = title, desc
        self.defs: list[str] = []
        self.glyphs: dict[str, str] = {}
        self.body: list[str] = []
        self.css: list[str] = []
        self._ids = 0

    def uid(self, stem: str) -> str:
        self._ids += 1
        return f"{stem}{self._ids}"

    def add(self, *parts: str) -> None:
        self.body.extend(parts)

    def _glyph_ref(self, font: Font, g: str) -> str:
        gid = f"{font.prefix}-{g}".replace(".", "_")
        if gid not in self.glyphs:
            pen = SVGPathPen(font.gs, ntos=lambda v: str(round(v)))
            font.gs[g].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
            d = pen.getCommands()
            self.glyphs[gid] = f'<path id="{gid}" d="{d}"/>' if d else f'<g id="{gid}"/>'
        return gid

    def text(
        self,
        s: str,
        x: float,
        y: float,
        font: Font,
        size: float,
        fill: str = PAPER,
        ls: float = 0.0,
        anchor: str = "start",
        opacity: float | None = None,
        cls: str | None = None,
        style: str | None = None,
    ) -> float:
        """Draw `s` with its baseline at y. Returns the drawn width."""
        width = font.width(s, size, ls)
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        # Runs are grouped per font so that each <g> carries a single scale.
        runs: list[tuple[Font, list[str]]] = []
        cx, prev = 0.0, None
        for ch in s:
            f, g = font.glyph(ch)
            scale = size / f.upm
            if prev and prev[0] is f:
                cx += f.kern.get((prev[1], g), 0) * scale
            if ch != " ":
                gid = self._glyph_ref(f, g)
                if not runs or runs[-1][0] is not f:
                    runs.append((f, []))
                runs[-1][1].append(f'<use href="#{gid}" x="{round(cx / scale)}"/>')
            cx += f.advance(g) * scale + ls * size
            prev = (f, g)
        attrs = f' fill="{fill}"'
        if opacity is not None:
            attrs += f' opacity="{num(opacity)}"'
        if cls:
            attrs += f' class="{cls}"'
        if style:
            attrs += f' style="{style}"'
        inner = "".join(
            f'<g transform="translate({num(x)} {num(y)}) scale({size / f.upm:.5f})">{"".join(uses)}</g>'
            for f, uses in runs
        )
        self.add(f"<g{attrs}>{inner}</g>")
        return width

    def para(
        self,
        s: str,
        x: float,
        y: float,
        font: Font,
        size: float,
        max_w: float,
        lh: float,
        fill: str = PAPER,
        opacity: float | None = None,
        ls: float = 0.0,
    ) -> float:
        """Wrapped paragraph; y is the first baseline. Returns the last baseline."""
        lines = font.wrap(s, size, max_w, ls)
        for i, line in enumerate(lines):
            self.text(line, x, y + i * lh, font, size, fill, ls=ls, opacity=opacity)
        return y + (len(lines) - 1) * lh

    def render(self) -> str:
        css = ""
        if self.css:
            css = "<style>" + "".join(self.css) + "</style>"
        desc = f"<desc>{esc(self.desc)}</desc>" if self.desc else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{num(self.w)}" height="{num(self.h)}" '
            f'viewBox="0 0 {num(self.w)} {num(self.h)}" role="img" aria-label="{esc(self.title)}">'
            f"<title>{esc(self.title)}</title>{desc}{css}"
            f'<defs>{"".join(self.glyphs.values())}{"".join(self.defs)}</defs>'
            f'{"".join(self.body)}</svg>\n'
        )

    def save(self, name: str) -> Path:
        ASSETS.mkdir(parents=True, exist_ok=True)
        p = ASSETS / name
        p.write_text(self.render(), encoding="utf-8")
        return p


# --------------------------------------------------------------------------- shared pieces

REDUCED_MOTION = (
    "@media (prefers-reduced-motion: reduce){*{animation:none!important;transition:none!important}}"
)

RISE_CSS = (
    "@keyframes rise{from{opacity:0;transform:translateY(18px)}}"
    ".rise{animation:rise .9s cubic-bezier(.2,.8,.2,1) both}"
)


def grain(doc: Doc, w: float, h: float, opacity: float = 0.09, rx: float = 0) -> None:
    """Film grain like the website's background."""
    fid = doc.uid("grain")
    doc.defs.append(
        f'<filter id="{fid}" x="0" y="0" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>'
        f'<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.4 -.45"/></filter>'
    )
    doc.add(
        f'<rect width="{num(w)}" height="{num(h)}" rx="{num(rx)}" filter="url(#{fid})" opacity="{opacity}"/>'
    )


def chip(doc: Doc, x: float, y: float, label: str, font: Font, size: float, fg: str, bg: str,
         stroke: str | None = None, pad_x: float = 12, h: float = 30, ls: float = 0.04) -> float:
    """A rounded tag; (x, y) is its top-left corner. Returns its width."""
    w = font.width(label, size, ls) + pad_x * 2
    st = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
    doc.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{h}" rx="{h / 2}" fill="{bg}"{st}/>')
    doc.text(label, x + pad_x, y + h / 2 + font.cap * size / font.upm / 2, font, size, fg, ls=ls)
    return w


def chips(doc: Doc, x: float, y: float, labels: list[str], max_w: float, font: Font, size: float,
          fg: str, bg: str, stroke: str | None = None, gap: float = 8, h: float = 30) -> float:
    """Flowing row of chips. Returns the y below the last row."""
    cx, cy = x, y
    for label in labels:
        w = font.width(label, size, 0.04) + 24
        if cx > x and cx + w > x + max_w:
            cx, cy = x, cy + h + gap
        cx += chip(doc, cx, cy, label, font, size, fg, bg, stroke, h=h) + gap
    return cy + h
