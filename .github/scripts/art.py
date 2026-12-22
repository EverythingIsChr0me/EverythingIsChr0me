"""Draws the pixel art on this profile. Standard library only.

  python art.py static              banner and buttons
  python art.py grid                contribution grid (needs GITHUB_TOKEN)
"""
import json
import os
import random
import sys
import urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path

USER = "EverythingIsChr0me"
ASSETS = Path(__file__).resolve().parents[2] / "assets"

# 5x7 font, one byte per column, low bit on top. The zero has a slash, as nature intended.
FONT = {c: bytes.fromhex(h) for c, h in {
    "0": "3E5149453E", "1": "00427F4000", "2": "4261514946", "3": "2141454B31", "4": "1814127F10",
    "5": "2745454539", "6": "3C4A494930", "7": "0171090503", "8": "3649494936", "9": "064949291E",
    "A": "7E1111117E", "B": "7F49494936", "C": "3E41414122", "D": "7F4141221C", "E": "7F49494941",
    "F": "7F09090901", "G": "3E4149497A", "H": "7F0808087F", "I": "00417F4100", "J": "2040413F01",
    "K": "7F08142241", "L": "7F40404040", "M": "7F020C027F", "N": "7F0408107F", "O": "3E4141413E",
    "P": "7F09090906", "Q": "3E4151215E", "R": "7F09192946", "S": "4649494931", "T": "01017F0101",
    "U": "3F4040403F", "V": "1F2040201F", "W": "3F4038403F", "X": "6314081463", "Y": "0708700807",
    "Z": "6151494543", " ": "0000000000", ".": "0060600000", ":": "0036360000", "-": "0808080808",
}.items()}


def text(s, x, y, scale=1):
    """Yield every pixel of a string."""
    for i, ch in enumerate(s):
        for cx, col in enumerate(FONT[ch]):
            for cy in range(7):
                if col >> cy & 1:
                    for dx in range(scale):
                        for dy in range(scale):
                            yield x + (i * 6 + cx) * scale + dx, y + cy * scale + dy


def width(s, scale=1):
    return (len(s) * 6 - 1) * scale


def ramp(stops, t):
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            f = (t - a) / (b - a) if b > a else 1
            return "#%02x%02x%02x" % tuple(round(p + (q - p) * f) for p, q in zip(ca, cb))
    return "#%02x%02x%02x" % stops[-1][1]


def paths(px):
    """Turn {(x, y): color} into one <path> per color, merging horizontal runs."""
    rows = defaultdict(list)
    for (x, y), c in px.items():
        rows[c, y].append(x)
    d = defaultdict(str)
    for (c, y), xs in sorted(rows.items()):
        xs.sort()
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x != prev + 1 if x is not None else True:
                d[c] += f"M{start} {y}h{prev - start + 1}v1h-{prev - start + 1}z"
                start = x
            prev = x
    return "".join(f'<path fill="{c}" d="{v}"/>' for c, v in d.items())


def sprite(art, colors, x=0, y=0):
    return {(x + i, y + j): colors[ch] for j, row in enumerate(art) for i, ch in enumerate(row) if ch in colors}


def svg(w, h, scale, label, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * scale}" height="{h * scale}" '
            f'role="img" aria-label="{label}" shape-rendering="crispEdges"><title>{label}</title>'
            f"<style>{style}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n")


SKY = [(0, (9, 11, 34)), (.35, (38, 24, 84)), (.68, (134, 44, 116)), (.88, (240, 112, 92)), (1, (255, 200, 120))]
SEA = [(0, (120, 52, 104)), (.35, (58, 30, 88)), (1, (12, 14, 42))]
CHROME = [(0, (70, 132, 220)), (.42, (222, 242, 255)), (.52, (255, 255, 255)), (.521, (52, 28, 60)),
          (.72, (176, 84, 96)), (.9, (250, 184, 98)), (1, (255, 238, 186))]
INK, DEAD = "#0a0b1e", "#ff00ff"


def banner():
    W, H, HZ = 240, 80, 55
    rnd = random.Random(1999)
    px = {(x, y): ramp(SKY, y / HZ // .06 * .06) if y < HZ else ramp(SEA, (y - HZ) / (H - HZ) // .1 * .1)
          for y in range(H) for x in range(W)}

    # Sun, sliced the way all sunsets were between 1983 and 1989.
    for y in range(HZ - 21, HZ):
        for x in range(170, 214):
            if (x - 191.5) ** 2 + (y - HZ) ** 2 < 441 and (HZ - y) not in (3, 4, 8, 12):
                px[x, y] = ramp([(0, (255, 240, 170)), (1, (255, 128, 104))], (y - HZ + 21) / 21 // .15 * .15)
    for y in range(HZ + 1, H, 2):
        half = max(2, 20 - (y - HZ))
        for x in range(191 - half + rnd.randrange(4), 191 + half - rnd.randrange(4)):
            px[x, y] = "#e0707a" if y < HZ + 9 else "#8a3f74"

    # Headland on the right, two palms on the left.
    for x in range(204, W):
        top = HZ - min(15, int((x - 204) * 1.1)) + (x % 7 == 0)
        for y in range(top, HZ + 1):
            px[x, y] = "#1a1236" if y > top else "#3a2358"
    fronds = ["..xx...xx..", ".xxxx.xxxx.", "xx..xxx..xx", "x..xxxxx..x", "..xx.x.xx..", "..x..x..x.."]
    for bx, by, h in ((7, 24, 31), (22, 33, 22)):
        px |= sprite(fronds, {"x": "#140e2c"}, bx, by)
        px |= {(bx + 5 + (j > h // 2), by + 5 + j): "#140e2c" for j in range(h - 4)}
    for x in range(0, 40):
        for y in range(HZ - (3 if 4 < x < 30 else 1), HZ + 1):
            px[x, y] = "#140e2c"

    # The wordmark.
    big = set(text("CHR0ME", 50, 19, 4))
    for x, y in big:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (2, 2), (1, 2), (2, 1)):
            px[x + dx, y + dy] = INK
    px |= {(x, y): ramp(CHROME, (y - 19) / 27) for x, y in big}
    small = set(text("EVERYTHING IS", 50, 7))
    px |= {(x + 1, y + 1): INK for x, y in small}
    px |= {p: "#e8f2ff" for p in small}
    px |= {p: "#33225a" for p in text("IN THE FUTURE", 82, 71)}  # if you can read this, hello
    px[226, 9] = DEAD

    # Stars and sea glints blink on their own clocks.
    tw = ""
    for i in range(34):
        x, y = rnd.randrange(W), rnd.randrange(2, 26)
        if (x, y) not in big and px[x, y] not in (INK, "#e8f2ff", "#140e2c", DEAD) and not 48 < x < 192:
            tw += f'<rect class="t" style="animation-delay:-{rnd.random() * 5:.1f}s" x="{x}" y="{y}" width="1" height="1" fill="#dfe9ff"/>'
    for i in range(26):
        x, y = rnd.randrange(W - 6), rnd.randrange(HZ + 2, H - 1)
        tw += f'<rect class="t" style="animation-delay:-{rnd.random() * 5:.1f}s" x="{x}" y="{y}" width="{rnd.randrange(2, 6)}" height="1" fill="#c78bc0"/>'

    glint = {(0, j): "#ffffff" for j in range(-3, 4)} | {(i, 0): "#ffffff" for i in range(-3, 4)}

    # A lobster has claimed the headland. It waves.
    red = {"r": "#e4483a", "d": "#9c2a30", "w": "#ffffff"}
    body = sprite([".......", ".r...r.", "..wrw..", "..rrr..", ".drrrd.", "..rrr..", ".d.r.d."], red, 222, 33)
    up = sprite(["rr...rr", "r.....r", "r.....r"], red, 222, 32)
    down = sprite(["rr.....", "r.....r", "r....rr"], red, 222, 32)

    # An eight, plus cox. They face backward and still get where they're going.
    def crew(lean, blade):
        b = {(x, 6): "#f4f6ff" for x in range(0, 66)} | {(x, 7): "#9fb4d8" for x in range(3, 62)}
        b |= {(6, 4): "#ffc46b", (6, 5): "#d23b3b", (7, 5): "#d23b3b"}
        for s in range(8):
            x = 13 + s * 6
            b |= {(x + lean, 3): "#f0ae94", (x + lean, 4): "#d23b3b", (x, 5): "#d23b3b", (x + 1, 5): "#20243c"}
            for k in range(1, 5):
                b[x + (k * blade) // 2, 5 + k] = "#ffe3b0" if k < 4 else "#d23b3b"
        return paths(b)

    style = (".t{animation:t 5s steps(1) infinite}@keyframes t{0%,100%{opacity:1}30%{opacity:.35}60%{opacity:0}}"
             ".g{animation:g 7s steps(1) infinite;opacity:0}@keyframes g{0%,90%{opacity:0}91%{opacity:.6}93%{opacity:1}97%{opacity:.5}}"
             ".a{animation:a 1.8s steps(1) infinite}.b{animation:a 1.8s steps(1) -.9s infinite;opacity:0}"
             "@keyframes a{0%{opacity:1}50%{opacity:0}}"
             ".s{transform:translate(64px,58px);animation:s 48s steps(320) -13s infinite}"
             "@keyframes s{from{transform:translate(-70px,58px)}to{transform:translate(250px,58px)}}")
    art = (paths(px) + tw + f'<g transform="translate(74 21)"><g class="g">{paths(glint)}</g></g>'
           + paths(body) + f'<g class="a">{paths(up)}</g><g class="b">{paths(down)}</g>'
           + f'<g class="s"><g class="a">{crew(-1, 1)}</g><g class="b">{crew(1, -1)}</g></g>')
    label = "Pixel art banner: Everything is chr0me, in chrome letters over a synthwave sunset. A rowing eight crosses the bay while a lobster waves from the headland."
    (ASSETS / "banner.svg").write_text(svg(W, H, 5, label, art, style), encoding="utf-8", newline="\n")


ICONS = {
    "linkedin": ("LINKEDIN", ["b........", "b........", "...bbbb..", "b..bb..b.", "b..b...b.", "b..b...b.", "b..b...b."], "#0a66c2"),
    "youtube": ("WORK MODERN", [".bbbbbbb.", "bbbwbbbbb", "bbbwwbbbb", "bbbwwwbbb", "bbbwwbbbb", "bbbwbbbbb", ".bbbbbbb."], "#d8232a"),
    "prompts": ("COWORK PROMPTS", ["b........", ".b.......", "..b......", "...b.....", "..b......", ".b.......", "b...bbbbb"], "#1c7c4a"),
}


def buttons():
    """Link buttons with the bevel that shipped in 1995 and never needed a redesign."""
    for name, (label, icon, color) in ICONS.items():
        w, h = width(label) + 25, 17
        px = {(x, y): "#c9d2e0" for x in range(w) for y in range(h)}
        px |= {(x, 0): "#ffffff" for x in range(w)} | {(0, y): "#ffffff" for y in range(h)}
        px |= {(x, h - 2): "#8793a8" for x in range(1, w)} | {(w - 2, y): "#8793a8" for y in range(1, h)}
        px |= {(x, h - 1): "#2a3142" for x in range(w)} | {(w - 1, y): "#2a3142" for y in range(h)}
        px |= sprite(icon, {"b": color, "w": "#ffffff"}, 6, 5)
        px |= {p: "#141a28" for p in text(label, 19, 5)}
        (ASSETS / f"btn-{name}.svg").write_text(svg(w, h, 2, label.title(), paths(px)), encoding="utf-8", newline="\n")


LEVELS = ["#1d2436", "#35518a", "#5f9ae0", "#d3e9ff", "#ffc46b"]


def grid():
    query = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query, "variables": {"u": USER}}).encode(),
                                 {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-art"})
    with urllib.request.urlopen(req, timeout=30) as r:
        cal = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    (ASSETS / "contributions.svg").write_text(draw_grid(cal), encoding="utf-8", newline="\n")


def draw_grid(cal):
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    active = sorted(d["contributionCount"] for d in days if d["contributionCount"])

    def level(n):
        return 0 if not n else 1 + min(3, 4 * sum(a < n for a in active) // len(active))

    W, H, top = 53 * 5 + 11, 72, 22
    px = {(x, y): "#0d1120" for x in range(W) for y in range(H)}
    for x in range(W):
        px[x, 0] = px[x, H - 1] = "#3a4664"
    for y in range(H):
        px[0, y] = px[W - 1, y] = "#3a4664"
    month = None
    for i, w in enumerate(cal["weeks"][-53:]):
        first = date.fromisoformat(w["contributionDays"][0]["date"])
        if first.month != month and first.day <= 7 and i < 51:
            px |= {p: "#7f8db0" for p in text(first.strftime("%b")[0].upper(), 6 + i * 5, top - 9)}
        month = first.month
        for d in w["contributionDays"]:
            c = LEVELS[level(d["contributionCount"])]
            px |= {(6 + i * 5 + dx, top + d["weekday"] * 5 + dy): c for dx in range(4) for dy in range(4)}
    total = f"{cal['totalContributions']} CONTRIBUTIONS IN THE LAST YEAR"
    px |= {p: "#d3e9ff" for p in text(total, 6, 4)}
    note = "DARK SQUARES: IN MEETINGS"
    px |= {p: "#7f8db0" for p in text(note, W - 6 - width(note), 61)}
    label = f"Contribution grid in chrome: {cal['totalContributions']} contributions in the last year. The dark squares were meetings."
    return svg(W, H, 4, label, paths(px))


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    if sys.argv[1:] == ["static"]:
        banner()
        buttons()
    elif sys.argv[1:] == ["grid"]:
        grid()
    else:
        sys.exit(__doc__)
