"""Build assets/skills-light.svg and skills-dark.svg: the 'What I use' badges, in the poster colours."""
from pathlib import Path
from textpath import path, width

OUT = Path(__file__).resolve().parent.parent / "assets"
W, PAD = 1200, 36
ON = "#17111f"
THEMES = {"light": ("#f5efe6", "#17111f", "#6a5f70"), "dark": ("#17111f", "#f5efe6", "#b3a8ba")}
GROUPS = [
    ("Code", "#ff5247", ["PowerShell", "Python", "C#", "C++", "JavaScript", "Bash", "REST APIs", "Claude API"]),
    ("Microsoft and cloud", "#ffb21e", ["Microsoft 365", "Azure", "Intune", "Dynamics 365", "Entra ID"]),
    ("Infrastructure", "#17c3ad", ["Linux", "Docker", "Proxmox", "VMware vSphere", "Apache", "Git"]),
]
SIZE, CH, CGAP, RGAP = 22, 50, 10, 12


def build(theme):
    bg, ink, soft = THEMES[theme]
    out, y = [], PAD
    for title, col, items in GROUPS:
        out.append(f'<path fill="{soft}" d="{path(title.upper(), PAD, y + 18, 17, "bold", 0.08)}"/>')
        y += 32
        x = PAD
        for item in items:
            cw = width(item, SIZE, "xbold", -0.01) + 40
            if x + cw > W - PAD:
                x, y = PAD, y + CH + RGAP
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{CH}" rx="{CH / 2}" fill="{col}"/>')
            out.append(f'<path fill="{ON}" d="{path(item, x + 20, y + CH / 2 + SIZE * 0.36, SIZE, "xbold", -0.01)}"/>')
            x += cw + CGAP
        y += CH + 30
    h = y - 30 + PAD
    names = ", ".join(i for _, _, items in GROUPS for i in items)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="What I use: {names}">'
           f'<rect width="{W}" height="{h}" rx="24" fill="{bg}"/>' + "".join(out) + "</svg>")
    (OUT / f"skills-{theme}.svg").write_text(svg)


if __name__ == "__main__":
    for t in THEMES:
        build(t)
