"""Build the poster header (assets/header-light.svg and header-dark.svg). Run once; it does not change."""
from pathlib import Path
from textpath import path, width

OUT = Path(__file__).resolve().parent.parent / "assets"
W, H, PAD, GAP = 1200, 540, 36, 16
C1, C2, C3, ON = "#ff5247", "#ffb21e", "#17c3ad", "#17111f"
THEMES = {"light": ("#f5efe6", "#17111f"), "dark": ("#17111f", "#f5efe6")}

HEART = (f'<g class="beat"><path fill="{ON}" d="M50 86 15 52C4 41 6 23 20 17c9-4 20-1 30 10 10-11 21-14 30-10 14 6 16 24 5 35Z"/>'
         f'<path fill="none" stroke="{C1}" stroke-width="4" stroke-linecap="round" d="M24 30c4-5 10-6 14-4"/></g>')
BAR = (f'<g class="lift" fill="{ON}"><rect x="2" y="47" width="96" height="6" rx="3"/><rect x="12" y="28" width="10" height="44" rx="3"/>'
       '<rect x="24" y="34" width="7" height="32" rx="3"/><rect x="78" y="28" width="10" height="44" rx="3"/>'
       f'<rect x="69" y="34" width="7" height="32" rx="3"/></g><rect x="10" y="92" width="80" height="5" rx="2.5" fill="{ON}" opacity=".35"/>')
CODE = (f'<g fill="none" stroke="{ON}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M30 28 8 50l22 22M70 28l22 22-22 22"/><path d="M56 22 44 78"/></g>'
        f'<rect class="blink" x="40" y="86" width="22" height="6" rx="2" fill="{ON}"/>')

SLABS = [("Father", "The most important job I have.", C1, HEART),
         ("Powerlifter", "Squat, bench, deadlift. Repeat.", C2, BAR),
         ("Developer", "Building things that make the day easier.", C3, CODE)]

STYLE = """<style>
.beat{transform-box:fill-box;transform-origin:50% 55%;animation:beat 1.6s ease-in-out infinite}
.lift{animation:lift 2.6s cubic-bezier(.5,0,.3,1) infinite}
.blink{animation:blink 1.1s steps(1) infinite}
@keyframes beat{0%,40%,100%{transform:scale(1)}12%{transform:scale(1.12)}24%{transform:scale(1.04)}30%{transform:scale(1.1)}}
@keyframes lift{0%,15%{transform:translateY(0)}45%,60%{transform:translateY(-30px)}90%,100%{transform:translateY(0)}}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def build(theme):
    bg, ink = THEMES[theme]
    inner = W - 2 * PAD
    track = -0.045
    size = 100 * inner / width("Luigi Marino", 100, "black", track)
    base = PAD + size * 0.72
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Luigi Marino. Father, powerlifter, developer.">',
             STYLE, f'<rect width="{W}" height="{H}" rx="24" fill="{bg}"/>',
             f'<path fill="{ink}" d="{path("Luigi Marino", PAD, base, size, "black", track)}"/>']
    top = base + size * 0.24 + GAP
    sw = (inner - 2 * GAP) / 3
    sh = H - PAD - top
    for i, (title, line, col, em) in enumerate(SLABS):
        x = PAD + i * (sw + GAP)
        parts.append(f'<svg x="{x:.1f}" y="{top:.1f}" width="{sw:.1f}" height="{sh:.1f}" overflow="hidden">')
        parts.append(f'<rect width="{sw:.1f}" height="{sh:.1f}" rx="22" fill="{col}"/>')
        parts.append(f'<path fill="{ON}" d="{path(title, 26, 66, 46, "xbold", -0.03)}"/>')
        rows, cur = [], ""
        for word in line.split():
            test = f"{cur} {word}".strip()
            if cur and width(test, 22, "med") > sw - 54:
                rows.append(cur)
                cur = word
            else:
                cur = test
        rows.append(cur)
        for r, row in enumerate(rows):
            parts.append(f'<path fill="{ON}" fill-opacity=".8" d="{path(row, 27, 104 + r * 28, 22, "med")}"/>')
        e = 180
        parts.append(f'<svg x="{sw - e + 4:.1f}" y="{sh - e + 10:.1f}" width="{e}" height="{e}" viewBox="0 0 100 100" overflow="visible" opacity=".9">{em}</svg>')
        parts.append('</svg>')
    parts.append('</svg>')
    (OUT / f"header-{theme}.svg").write_text("".join(parts))


if __name__ == "__main__":
    for t in THEMES:
        build(t)
