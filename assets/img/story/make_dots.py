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


# Passed master's courses (Transcript of Records, Uni Bonn, 15 Oct 2026) with their credits, grouped by area;
# topics are taken from each course's "Contents" in the module handbook (MSc Computer Science, March 2026).
COURSES = [
    ("Data analysis", "k", [
        ("Foundations of Data Science", 9, "high-dimensional data, SVD, learning"),
        ("Lab Data Science in Practice", 9, "ML on real-world datasets"),
        ("Spatio-Temporal Data Analytics", 6, "spatio-temporal data, predictive models"),
        ("Biomedical Data Science and AI", 6, "Bayesian inference, tests, PCA, HMMs"),
        ("Seminar Data Mining & Learning", 4, "data-mining and learning papers"),
    ]),
    ("Intelligent systems", "k", [
        ("Robot Learning", 6, "reinforcement learning, MDPs, imitation"),
        ("Seminar AI Ethics", 4, "AI safety and alignment research"),
    ]),
    ("Security and human–AI interaction", "h", [
        ("Secure Software Engineering", 6, "threat modeling, secure coding"),
        ("Side Channel Attacks", 6, "timing, cache attacks, Spectre"),
        ("Human Factors of Security & Privacy", 6, "user studies"),
        ("Security in Digital Supply Chains", 6, "supply-chain attacks, adversarial ML"),
    ]),
]
# Courses attended (lectures or exercises done) whose exam is not passed yet; Technical Neural Nets left out.
ATTENDED = "Principles of ML, Algorithms for Data Science, Visual Data Analysis, Artificial Life, Humanoid Robotics, Geometric Deep Learning, Sensor Data Fusion, Audio Signal Processing"


def study():
    # One row per passed course: name and topics on the left, one column of three dots per credit on the right.
    total = sum(c for _, _, cs in COURSES for _, c, _ in cs)
    p = Pic("sa-study", 320, 380, f"Passed master's courses by area, one dot column per credit, {total} credits in all")
    y, x0 = 10, 228
    for area, tone, courses in COURSES:
        credits = sum(c for _, c, _ in courses)
        p.text(0, y + 4, area, "sa-t sa-hott" if tone == "h" else "sa-t sa-strong")
        p.text(316, y + 4, f"{credits} credits", "sa-t sa-s", "end")
        y += 18
        for name, cred, topics in courses:
            p.text(0, y + 4, name, "sa-t sa-s sa-strong2")
            p.text(0, y + 16, topics, "sa-t sa-xs")
            for c in range(cred):
                for j in range(3):
                    p.dot(x0 + c * 9.5, y + j * 5, tone)
            y += 26
        y += 6
    p.text(0, y + 6, f"{total} of 120 credits passed, transcript of October 2026", "sa-t sa-s")
    # attended courses: wrapped small text
    words, line, lines = ATTENDED.split(", "), "Also attended: ", []
    for w in words:
        if len(line) + len(w) > 66:
            lines.append(line.rstrip()); line = ""
        line += w + ", "
    lines.append(line.rstrip(", "))
    for i, l in enumerate(lines):
        p.text(0, y + 24 + i * 13, l, "sa-t sa-xs")
    p.h = int(y + 24 + len(lines) * 13)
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
