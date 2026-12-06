"""Build assets/stats-light.svg and stats-dark.svg from GitHub data, in the same poster style as the header.

Runs daily in GitHub Actions. Uses STATS_TOKEN if set (a token that can see private repos),
otherwise GITHUB_TOKEN, which only sees public repos. Run with --demo to draw sample numbers.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from textpath import path, width

OUT = Path(__file__).resolve().parent.parent / "assets"
USER = os.environ.get("GH_USER", "Luigi-Marino")
W, PAD, GAP = 1200, 36, 16
C1, C2, C3, ON = "#ff5247", "#ffb21e", "#17c3ad", "#17111f"
C4 = "#9b7bff"
THEMES = {"light": ("#f5efe6", "#17111f", "#6a5f70"), "dark": ("#17111f", "#f5efe6", "#b3a8ba")}

QUERY = """query($login:String!){user(login:$login){createdAt
 repositories(ownerAffiliations:OWNER,isFork:false,first:100){totalCount
  nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 contributionsCollection{totalCommitContributions restrictedContributionsCount
  contributionCalendar{totalContributions}}}}"""


def fetch():
    token = os.environ.get("STATS_TOKEN") or os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        sys.exit(f"GitHub API error: {data['errors']}")
    u = data["data"]["user"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    cc = u["contributionsCollection"]
    since = datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00")).year
    return {"contributions": cc["contributionCalendar"]["totalContributions"],
            "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
            "repos": u["repositories"]["totalCount"],
            "since": since,
            "langs": langs}


def demo():
    return {"contributions": 1287, "commits": 942, "repos": 14, "since": 2022,
            "langs": {"PowerShell": 420000, "Python": 380000, "C#": 150000, "JavaScript": 90000,
                      "HTML": 60000, "C++": 30000, "Java": 8000}}


def build(theme, d):
    bg, ink, soft = THEMES[theme]
    inner = W - 2 * PAD
    tiles = [(f"{d['contributions']:,}", f"contributions in the last year", C1),
             (f"{d['commits']:,}", "commits in the last year", C2),
             (f"{d['repos']}", f"repositories since {d['since']}", C3)]
    th = 170
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{{H}}" viewBox="0 0 {W} {{H}}" role="img" '
           f'aria-label="GitHub stats: {tiles[0][0]} contributions, {tiles[1][0]} commits, {tiles[2][0]} repositories">',
           f'<rect width="{W}" height="{{H}}" rx="24" fill="{bg}"/>']
    tw = (inner - 2 * GAP) / 3
    for i, (num, label, col) in enumerate(tiles):
        x = PAD + i * (tw + GAP)
        out.append(f'<rect x="{x:.1f}" y="{PAD}" width="{tw:.1f}" height="{th}" rx="22" fill="{col}"/>')
        out.append(f'<path fill="{ON}" d="{path(num, x + 26, PAD + 92, 76, "black", -0.04)}"/>')
        out.append(f'<path fill="{ON}" fill-opacity=".8" d="{path(label, x + 28, PAD + 140, 22, "med")}"/>')

    # languages: one segmented bar plus a legend
    y = PAD + th + 56
    out.append(f'<path fill="{ink}" d="{path("Languages I write", PAD, y, 30, "xbold", -0.03)}"/>')
    total = sum(d["langs"].values()) or 1
    top = sorted(d["langs"].items(), key=lambda kv: -kv[1])[:5]
    rest = total - sum(v for _, v in top)
    if rest / total >= 0.01:
        top.append(("Other", rest))
    cols = [C1, C2, C3, C4, ink, soft]
    by = y + 26
    bh = 28
    out.append(f'<clipPath id="bar"><rect x="{PAD}" y="{by}" width="{inner}" height="{bh}" rx="{bh / 2}"/></clipPath><g clip-path="url(#bar)">')
    x = PAD
    for (name, v), col in zip(top, cols):
        w = inner * v / total
        out.append(f'<rect x="{x:.1f}" y="{by}" width="{w + 0.5:.1f}" height="{bh}" fill="{col}"/>')
        x += w
    out.append('</g>')
    lx, ly = PAD, by + bh + 44
    for (name, v), col in zip(top, cols):
        label = f"{name} {100 * v / total:.0f}%"
        lw = 30 + width(label, 23, "bold")
        if lx + lw > W - PAD:
            lx, ly = PAD, ly + 36
        out.append(f'<circle cx="{lx + 9}" cy="{ly - 7}" r="9" fill="{col}"/>')
        out.append(f'<path fill="{ink}" d="{path(label, lx + 26, ly, 23, "bold")}"/>')
        lx += lw + 28
    out.append('</svg>')
    h = ly + PAD - 6
    (OUT / f"stats-{theme}.svg").write_text("".join(out).replace("{H}", str(int(h))))


if __name__ == "__main__":
    data = demo() if "--demo" in sys.argv else fetch()
    for t in THEMES:
        build(t, data)
    print(json.dumps({k: v for k, v in data.items() if k != "langs"}))
