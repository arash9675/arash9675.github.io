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


# Master's courses (Transcript of Records, Uni Bonn, 15 Oct 2026; topics from the module handbook, March 2026), drawn as
# three dot clusters with no names or numbers. Each course is a patch of dots (more credits, more dots). A course that spans
# two areas has weights in both, so its dots spread over both clusters and the gap between them: the clusters tangle.
# Areas: D data analysis, I intelligent systems, S security and human-AI interaction.
# (credits, {area: weight}, passed?)   Technical Neural Nets left out (not passed, no longer attempted).
COURSES = [
    (9, {"D": 1}, True),                    # Foundations of Data Science
    (9, {"D": .85, "I": .15}, True),        # Lab Data Science in Practice
    (6, {"D": 1}, True),                    # Spatio-Temporal Data Analytics
    (6, {"D": .55, "I": .45}, True),        # Biomedical Data Science and AI (Bayesian inference, HMMs)
    (4, {"D": .7, "I": .3}, True),          # Seminar Data Mining & Learning
    (6, {"I": 1}, True),                    # Robot Learning
    (4, {"I": .5, "S": .5}, True),          # Seminar AI Ethics (AI safety and alignment)
    (6, {"S": 1}, True),                    # Secure Software Engineering
    (6, {"S": 1}, True),                    # Side Channel Attacks
    (6, {"S": .6, "D": .4}, True),          # Human Factors of Security & Privacy (user studies)
    (6, {"S": .55, "I": .45}, True),        # Security in Digital Supply Chains (adversarial ML)
    (6, {"D": .5, "I": .5}, False),         # Principles of ML
    (6, {"D": 1}, False),                   # Algorithms for Data Science
    (6, {"D": .8, "S": .2}, False),         # Visual Data Analysis
    (6, {"I": 1}, False),                   # Artificial Life
    (6, {"I": 1}, False),                   # Humanoid Robotics
    (6, {"I": .6, "D": .4}, False),         # Geometric Deep Learning
    (6, {"D": .5, "I": .5}, False),         # Sensor Data Fusion
    (6, {"D": 1}, False),                   # Audio Signal Processing
]
AREAS = {"D": (72, 92), "I": (250, 96), "S": (162, 200)}


def study():
    p, r = Pic("sa-study", 320, 290, "Master's courses as three tangled dot clusters: data analysis, intelligent systems, "
               "and security with human–AI interaction. Solid dots are passed courses, faint dots attended ones."), random.Random(5)
    G = 5.2  # dots sit on a grid like the dot field; a taken cell is skipped, so cores are dense and edges thin out
    taken = set()

    def place(x, y, tone):
        c = (round(x / G), round(y / G))
        if c in taken or not (3 < c[0] * G < 317 and 24 < c[1] * G < 268):
            return False
        taken.add(c); p.dot(c[0] * G, c[1] * G, tone); return True

    for cred, w, passed in sorted(COURSES, key=lambda c: not c[2]):  # passed first: they take the cores
        areas, weights = list(w), list(w.values())
        centre = [sum(AREAS[a][i] * w[a] for a in areas) for i in (0, 1)]
        n = cred * (6 if passed else 3)
        while n > 0:
            for _ in range(8):  # a few tries before giving up on a dot
                a = r.choices(areas, weights)[0]
                cx, cy = AREAS[a]
                # a mixed course spreads along the line between its areas, so its dots cross the gap
                t = r.uniform(0, .9) if len(areas) > 1 else 0
                x = cx + (centre[0] - cx) * t + gauss(r) * 17
                y = cy + (centre[1] - cy) * t + gauss(r) * 14
                if place(x, y, "g" if not passed else ("h" if a == "S" else "k")):
                    break
            n -= 1
    p.text(4, 14, "Data analysis", "sa-t sa-strong")
    p.text(316, 14, "Intelligent systems", "sa-t sa-strong", "end")
    p.text(160, 284, "Security and human–AI interaction", "sa-t sa-hott", "middle")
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
