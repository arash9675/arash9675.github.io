"""Draws the story pictures (games, study, bi, globe) as square dots, the same visual language as the dot field.

Run from the repo root:  py assets/img/story/make_dots.py   (then py build.py)
Dots are drawn as one <path> per tone: d-g faint grey, d-k dark grey, d-h signal orange (style.css .sd-*).
The globe reuses the sliced-disk grid from assets/js/signal.js (GEN.globe), so it matches the dot-field formation.
scan.svg is not made here: it is hand-drawn and animated, with dotted strokes in style.css.
"""
import math, random, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "assets" / "img" / "story"
S = 2.2  # dot size in viewBox units (about the size of a dot-field dot)


class Pic:
    def __init__(self, cls, w, h, label):
        self.cls, self.w, self.h, self.label = cls, w, h, label
        self.dots = {"g": [], "k": [], "h": []}
        self.extra = []

    def dot(self, x, y, tone="k", s=S):
        self.dots[tone].append((x, y, s))

    def text(self, x, y, s, cls="sa-t", anchor=None):
        a = f' text-anchor="{anchor}"' if anchor else ""
        self.extra.append(f'<text class="{cls}" x="{x:g}" y="{y:g}"{a}>{s}</text>')

    def svg(self):
        out = [f'<svg class="{self.cls} sa-dots" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{self.label}">']
        for tone, ds in self.dots.items():
            if not ds:
                continue
            d = "".join(f"M{x - s / 2:.1f} {y - s / 2:.1f}h{s:g}v{s:g}h-{s:g}z" for x, y, s in ds)
            out.append(f'  <path class="sd-{tone}" d="{d}"/>')
        out += ["  " + e for e in self.extra]
        out.append("</svg>\n")
        return "\n".join(out)


def gauss(r):
    return r.gauss(0, 1)


def games():
    # Players rising over a series of small tweaks (the dot field's "growth" shape), and an A/B test where B wins.
    p, r = Pic("sa-games", 320, 272, "Players rising as small tweaks ship, and an A/B test where B wins"), random.Random(7)
    x0, y0, w, h = 8, 30, 304, 150
    top = lambda u: 0.92 - 0.8 / (1 + math.exp(-9 * (u - 0.55))) - 0.06 * u
    p.text(x0, 14, "Players, tweak after tweak")
    step = 6
    for gx in range(0, w + 1, step):
        u = gx / w
        t = y0 + top(u) * h
        y = t + step
        while y <= y0 + h:
            p.dot(x0 + gx + r.uniform(-1, 1), y + r.uniform(-1, 1), "g")
            y += step
    for k in range(0, 61):
        u = k / 60
        p.dot(x0 + u * w, y0 + top(u) * h + r.uniform(-.8, .8), "h")
    # tweaks: small dark ticks under the baseline where a change shipped
    for u in (0.2, 0.38, 0.52, 0.66, 0.82):
        for j in range(3):
            p.dot(x0 + u * w, y0 + h + 8 + j * 4, "k", 1.8)
    p.text(312, y0 + h + 32, "each tick: a small change shipped", "sa-t sa-s", "end")
    # A/B test: one row of dots per variant, one dot per 100 players (illustrative)
    ya, yb = 236, 256
    p.text(x0, ya + 4, "A"); p.text(x0, yb + 4, "B", "sa-t sa-hott")
    for i in range(26):
        p.dot(30 + i * 6, ya, "k")
    for i in range(38):
        p.dot(30 + i * 6, yb, "h")
    p.text(x0, 222, "A/B test, B wins", "sa-t sa-s")
    return p


def study():
    # Three fields of the master's, one cluster each; size follows how many course topics
    # fall in it (from the module handbooks of the passed courses: 12 data analysis, 5 intelligent systems, 9 security).
    p, r = Pic("sa-study", 320, 272, "Three clusters: data analysis, intelligent systems, and security and human–AI interaction"), random.Random(3)
    groups = [  # (cx, cy, spread, topics, tone, label, label x, label y, anchor)
        (96, 92, 32, 12, "k", "data analysis", 96, 160, "middle"),
        (254, 62, 20, 5, "g", "intelligent systems", 254, 106, "middle"),
        (214, 178, 26, 9, "h", "security and human–AI", 214, 242, "middle"),
    ]
    for cx, cy, sp, n, tone, lab, lx, ly, an in groups:
        placed = []
        tries = 0
        while len(placed) < n * 16 and tries < 20000:
            tries += 1
            gx, gy = gauss(r), gauss(r)
            if gx * gx + gy * gy > 4.4:  # keep each cluster compact so its label sits clear below it
                continue
            x, y = cx + gx * sp, cy + gy * sp * 0.8
            if any((x - a) ** 2 + (y - b) ** 2 < 4.6 ** 2 for a, b in placed):
                continue
            placed.append((x, y))
        for x, y in placed:
            p.dot(x, y, tone)
        p.text(lx, ly, lab, "sa-t sa-hott" if tone == "h" else "sa-t", an)
    return p


def bi():
    # Two databases feed one ETL step into the Finance and Operations dashboards.
    p = Pic("sa-bi", 320, 272, "Snowflake and Informix feed an ETL step into Finance and Operations dashboards")
    def drum(cx, cy, label):
        for ring in range(6):  # stacked discs of dots
            yy = cy + ring * 11
            for a in range(0, 360, 14):
                t = math.radians(a)
                x, y = cx + math.cos(t) * 34, yy + math.sin(t) * 8
                if ring == 0 or math.sin(t) > 0:
                    p.dot(x, y, "k" if ring == 0 else "g")
        p.text(cx, cy + 82, label, "sa-t sa-c")
    drum(46, 22, "Snowflake"); drum(46, 140, "Informix")
    # flows: dots along two curves that meet at the ETL step
    def bez(a, b, c, d, n):
        for i in range(n + 1):
            t = i / n
            yield tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * b[k] + 3 * (1 - t) * t * t * c[k] + t ** 3 * d[k] for k in (0, 1))
    for start in ((86, 52), (86, 170)):
        for x, y in bez(start, (112, start[1]), (110, 118), (134, 118), 12):
            p.dot(x, y, "h")
    for i in range(4):
        p.dot(140 + i * 6, 118, "h")
    p.text(134, 104, "ETL", "sa-t sa-c sa-hott")
    # dashboard: bars of stacked dots, the latest month in signal, on a dotted baseline
    base, bars = 226, [9, 13, 7, 16, 20]
    for b, n in enumerate(bars):
        for row in range(n):
            for col in range(3):
                p.dot(180 + b * 26 + col * 5, base - 6 - row * 5.5, "h" if b == len(bars) - 1 else "k")
    for i in range(0, 132, 4):
        p.dot(176 + i, base, "g", 1.6)
    p.text(176, 28, "Finance", "sa-t sa-hott"); p.text(232, 28, "Operations")
    p.text(4, 266, "European branches migrated and checked ✓", "sa-t sa-s")
    return p


def globe():
    # The forest dashboard's two study countries on a sliced disk: the same grid the dot field uses (signal.js GEN.globe).
    js = (ROOT / "assets" / "js" / "signal.js").read_text(encoding="utf-8")
    block = js[js.index("globe: () =>"):]
    rows = re.findall(r'"([ .lh]{96})"', block[:block.index("];")])
    assert len(rows) == 48, len(rows)
    p = Pic("sa-globe", 320, 272, "Globe with Brazil and Uganda highlighted")
    cx, cy, R = 160, 136, 122
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = cx - R + (i + .5) / 96 * 2 * R, cy - R + (j + .5) / 48 * 2 * R
            if ch == "l":
                p.dot(x, y, "k", 1.9)
            elif ch == "h":
                p.dot(x, y, "h", 2.3)
            elif ch == "." and i % 2 == 0:
                p.dot(x, y, "g", 1.3)
    for k in range(180):  # dotted rim
        a = k / 180 * 2 * math.pi
        p.dot(cx + math.cos(a) * (R + 3), cy + math.sin(a) * (R + 3), "g", 1.6)
    p.extra += ['<path class="sa-lead" d="M87,146 L32,208 H6"/>', '<path class="sa-lead" d="M253,125 L279,91 H318"/>']
    p.text(6, 202, "Brazil", "sa-lbl"); p.text(318, 86, "Uganda", "sa-lbl", "end")
    return p


if __name__ == "__main__":
    for name, fn in (("games", games), ("study", study), ("bi", bi), ("globe", globe)):
        (OUT / f"{name}.svg").write_text(fn().svg(), encoding="utf-8", newline="\n")
        print("wrote", name)
