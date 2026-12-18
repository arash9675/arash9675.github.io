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
        self.dots = {}  # (tone, role) -> dots; role marks the dots story-anim.js animates
        self.extra = []

    def dot(self, x, y, tone="k", s=S, role=""):
        self.dots.setdefault((tone, role), []).append((x, y, s))

    def text(self, x, y, s, cls="sa-t", anchor=None, attrs=""):
        a = f' text-anchor="{anchor}"' if anchor else ""
        self.extra.append(f'<text class="{cls}" x="{x:g}" y="{y:g}"{a}{attrs}>{s}</text>')

    def svg(self):
        out = [f'<svg class="{self.cls} sa-dots" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{self.label}">']
        for (tone, role), ds in sorted(self.dots.items(), key=lambda kv: "gkh".index(kv[0][0])):
            d = "".join(f"M{x - s / 2:.1f} {y - s / 2:.1f}h{s:g}v{s:g}h-{s:g}z" for x, y, s in ds)
            r = f' data-r="{role}"' if role else ""
            out.append(f'  <path class="sd-{tone}"{r} d="{d}"/>')
        out += ["  " + e for e in self.extra]
        out.append("</svg>\n")
        return "\n".join(out)


def gauss(r):
    return r.gauss(0, 1)


def games():
    # Players per day over half a year (illustrative numbers): flat with a weekly rhythm, then a step up after each
    # change ships: the tutorial level update, then the A/B test winner. story-anim.js plays it date by date and lets a
    # click burst the dots apart. Marks with data-x appear when the playhead reaches them.
    p, r = Pic("sa-games", 320, 214, "Players per day over six months: flat at first, then growing after a tutorial "
               "level update and again after the winning version of an A/B test ships"), random.Random(7)
    x0, y0, w, h = 8, 30, 304, 160
    evs = (0.34, 0.67)  # the two changes ship here
    rise = lambda u, e, k: k / (1 + math.exp(-16 * (u - e - 0.07))) * (u > e)
    top = lambda u: 0.8 - 0.045 * math.sin(u * 52) - rise(u, evs[0], 0.24) - rise(u, evs[1], 0.26)
    p.text(x0, 14, "Players per day")
    step = 6
    for gx in range(0, w + 1, step):
        u = gx / w
        y = y0 + top(u) * h + step
        while y <= y0 + h:
            p.dot(x0 + gx + r.uniform(-1, 1), y + r.uniform(-1, 1), "g")
            y += step
    for k in range(0, 77):
        u = k / 76
        p.dot(x0 + u * w, y0 + top(u) * h + r.uniform(-.6, .6), "h", role="top")
    for e, (l1, l2) in zip(evs, (("Tutorial level", "update ships"), ("A/B test:", "version B ships"))):
        ex = x0 + e * w  # the change: a dotted line through the plot
        for yy in range(int(y0) + 4, int(y0 + h) + 1, 5):
            p.dot(ex, yy, "k", 1.6)
        at = f' data-x="{ex:.0f}"'
        p.text(ex - 5, y0 + 12, l1, "sa-t sa-s sa-strong", "end", at)
        p.text(ex - 5, y0 + 25, l2, "sa-t sa-s", "end", at)
    for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun")):
        p.text(x0 + i * w / 6, y0 + h + 16, m, "sa-t sa-xs")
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


def globe_rows():
    js = (ROOT / "assets" / "js" / "signal.js").read_text(encoding="utf-8")
    block = js[js.index("globe: () =>"):]
    rows = re.findall(r'"([ .lh]{96})"', block[:block.index("];")])
    assert len(rows) == 48, len(rows)
    return rows


def bi():
    # Branch data from Europe and Africa migrates into Snowflake; Snowpark builds new tables and views from it.
    # Roles for story-anim.js: in/out = flow lines (particles run along them), cell = table cells that fill up.
    p = Pic("sa-bi", 320, 272, "Data from Europe and Africa migrates into Snowflake, where Snowpark builds new tables and views")
    rows = globe_rows()

    def land(r0, r1, c0, c1, ox, oy):  # crop of the dot-field world map (cells are twice as tall as wide)
        for j in range(r0, r1):
            for i in range(c0, c1):
                if rows[j][i] in "lh":
                    p.dot(ox + (i - c0) * 3, oy + (j - r0) * 6, "k", 2)
    land(3, 12, 54, 72, 10, 34); p.text(36, 104, "Europe", "sa-t sa-c")
    land(20, 36, 67, 92, 4, 128); p.text(40, 236, "Africa", "sa-t sa-c")

    cx, cy = 160, 84  # Snowflake drum
    for ring in range(6):
        yy = cy + ring * 10
        for a in range(0, 360, 14):
            t = math.radians(a)
            x, y = cx + math.cos(t) * 30, yy + math.sin(t) * 7
            if ring == 0 or math.sin(t) > 0:
                p.dot(x, y, "k" if ring == 0 else "g")
    p.text(cx, cy + 78, "Snowflake", "sa-t sa-c sa-strong")

    def bez(a, b, c, d, n):
        for i in range(n + 1):
            t = i / n
            yield tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * b[k] + 3 * (1 - t) * t * t * c[k] + t ** 3 * d[k] for k in (0, 1))
    for a, d in (((64, 60), (126, 98)), ((86, 170), (126, 116))):  # migration into Snowflake
        for x, y in bez(a, (100, a[1]), (104, d[1]), d, 14):
            p.dot(x, y, "h", 1.8, "in")
    p.text(96, 122, "migrate", "sa-t sa-s sa-c")
    for d in ((228, 66), (228, 186)):  # Snowpark builds tables and views
        for x, y in bez((194, 108), (212, 108), (208, d[1]), d, 12):
            p.dot(x, y, "h", 1.8, "out")
    p.text(222, 130, "Snowpark", "sa-t sa-hott")

    def table(x, y, cols, nrows, label):
        p.text(x, y - 10, label, "sa-t sa-s")
        for c in range(cols):
            p.dot(x + c * 8, y, "h", 2.4, "head")
        for rr in range(1, nrows + 1):
            for c in range(cols):
                p.dot(x + c * 8, y + rr * 7, "k", 2.2, "cell")
    table(236, 52, 10, 5, "new tables")
    table(236, 176, 10, 4, "views")
    return p


def globe():
    # The forest dashboard's two study countries on a sliced disk: the same grid the dot field uses (signal.js GEN.globe).
    rows = globe_rows()
    p = Pic("sa-globe", 320, 272, "Globe with Brazil and Uganda highlighted")
    cx, cy, R = 160, 136, 122
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = cx - R + (i + .5) / 96 * 2 * R, cy - R + (j + .5) / 48 * 2 * R
            if ch == "l":
                p.dot(x, y, "k", 1.9)
            elif ch == "h":  # the two study regions; story-anim.js zooms into them
                p.dot(x, y, "h", 2.3, "br" if x < cx else "ug")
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
