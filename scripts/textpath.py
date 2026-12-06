"""Turn text into SVG path data with the Archivo font, so the cards look the same everywhere."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
_cache = {}


def _font(name):
    if name not in _cache:
        f = TTFont(FONTS / f"archivo-{name}.ttf")
        _cache[name] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _cache[name]


def width(text, size, font="med", track=0.0):
    f, gs, cmap, upm = _font(font)
    s = size / upm
    w = sum(gs[cmap.get(ord(c), ".notdef")].width for c in text) * s
    return w + track * size * max(len(text) - 1, 0)


def path(text, x, y, size, font="med", track=0.0, anchor="start"):
    """SVG path data for text with its baseline at y. track is letter-spacing in em."""
    f, gs, cmap, upm = _font(font)
    s = size / upm
    if anchor == "end":
        x -= width(text, size, font, track)
    elif anchor == "middle":
        x -= width(text, size, font, track) / 2
    pen = SVGPathPen(gs)
    for c in text:
        g = gs[cmap.get(ord(c), ".notdef")]
        g.draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
        x += g.width * s + track * size
    return pen.getCommands()
