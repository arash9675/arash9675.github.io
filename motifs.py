"""Generates the line-art section backgrounds in assets/img/bg (used as CSS masks)."""
import math, random, sys
OUT = sys.argv[1]
def svg(w, h, body, sw=1.5):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none" '
            f'stroke="#000" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
def save(n, s): open(f"{OUT}/{n}.svg", "w").write(s)
P = lambda pts: "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)

# Hero: topographic contours, like the forest-map polygons of the GRAS dashboard
random.seed(7)
body = []
for cx, cy, n, r0 in [(560, 250, 9, 30), (250, 520, 6, 26)]:
    ph = [random.uniform(0, 6.28) for _ in range(4)]
    for k in range(n):
        r = r0 + k * 26
        pts = []
        for i in range(121):
            a = i / 120 * 2 * math.pi
            d = r * (1 + .16 * math.sin(3 * a + ph[0] + k * .15) + .09 * math.sin(5 * a + ph[1]) + .05 * math.sin(7 * a + ph[2] + k * .3))
            pts.append((cx + d * math.cos(a), cy + d * .82 * math.sin(a)))
        body.append(f'<path d="{P(pts)}Z"/>')
save("contours", svg(800, 700, "".join(body)))

# Projects: dot grid with a forecast line and a few bars (dashboards, traffic forecasting)
body = [f'<circle cx="{x}" cy="{y}" r="1.4" fill="#000" stroke="none"/>' for x in range(20, 800, 40) for y in range(20, 600, 40)]
random.seed(3)
pts, v = [], 380
for i in range(41):
    v += random.uniform(-38, 34); v = min(max(v, 140), 520)
    pts.append((i * 20, v))
body.append(f'<path d="{P(pts)}" stroke-width="2.2"/>')
fc = [(800, pts[-1][1])]
body.append(f'<path d="{P([(x, y - 30) for x, y in pts[30:]])}" stroke-dasharray="6 8"/>')
body.append(f'<path d="{P([(x, y + 30) for x, y in pts[30:]])}" stroke-dasharray="6 8"/>')
for i, hgt in enumerate([60, 110, 85, 150, 120]):
    x = 520 + i * 52
    body.append(f'<rect x="{x}" y="{600 - hgt}" width="30" height="{hgt}"/>')
save("chart", svg(800, 600, "".join(body)))

# Experience: a career path that branches and merges, with milestones (runs left to right)
body = ['<path d="M0 130 H1000"/>',
        '<path d="M140 130 C200 130 200 50 260 50 H430 C490 50 490 130 550 130"/>',
        '<path d="M600 130 C660 130 660 210 720 210 H820 C870 210 870 130 920 130"/>',
        '<path d="M300 50 C340 50 340 0 380 0"/>']
for x, y in [(70, 130), (140, 130), (260, 50), (360, 50), (380, 0), (550, 130), (600, 130), (760, 210), (340, 130), (920, 130)]:
    body.append(f'<circle cx="{x}" cy="{y}" r="9"/>')
save("path", svg(1000, 230, "".join(body), 2))

# Skills: a small graph, nodes linked to their nearest neighbours (graph neural networks)
random.seed(11)
nodes = [(random.uniform(30, 770), random.uniform(30, 470)) for _ in range(26)]
edges = set()
for i, a in enumerate(nodes):
    near = sorted(range(len(nodes)), key=lambda j: (nodes[j][0]-a[0])**2 + (nodes[j][1]-a[1])**2)[1:3]
    for j in near: edges.add(tuple(sorted((i, j))))
body = [f'<path d="M{nodes[i][0]:.0f},{nodes[i][1]:.0f} L{nodes[j][0]:.0f},{nodes[j][1]:.0f}"/>' for i, j in edges]
body += [f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.choice([5, 7, 10])}"/>' for x, y in nodes]
save("network", svg(800, 500, "".join(body)))

# Contact: a paper plane and its looping trail
body = ['<path d="M20 420 C160 420 200 300 300 320 S420 460 500 360 S560 180 680 150" stroke-dasharray="2 12" stroke-width="3"/>',
        '<path d="M700 140 L800 90 L760 200 L735 160 Z M735 160 L800 90"/>']
save("plane", svg(820, 460, "".join(body), 2.5))

# Games: pixel blocks and a d-pad
random.seed(5)
body = []
for _ in range(34):
    x, y = random.randrange(0, 760, 20), random.randrange(0, 360, 20)
    body.append(f'<rect x="{x}" y="{y}" width="20" height="20"/>')
body.append('<path d="M600 230 h40 v-40 h40 v40 h40 v40 h-40 v40 h-40 v-40 h-40 Z"/>')
body.append('<circle cx="500" cy="250" r="16"/><circle cx="460" cy="290" r="16"/>')
save("pixels", svg(800, 400, "".join(body), 1.6))

# Design: print crop and registration marks
def reg(x, y, r=18):
    return f'<circle cx="{x}" cy="{y}" r="{r}"/><circle cx="{x}" cy="{y}" r="{r/2}"/><path d="M{x-r-10},{y} H{x+r+10} M{x},{y-r-10} V{y+r+10}"/>'
body = ['<path d="M120 60 V110 M60 120 H110 M680 60 V110 M690 120 H740 M120 340 V290 M60 280 H110 M680 340 V290 M690 280 H740"/>',
        '<rect x="160" y="160" width="480" height="80" stroke-dasharray="4 8"/>', reg(400, 40), reg(400, 360), reg(30, 200), reg(770, 200)]
save("print", svg(800, 400, "".join(body)))

# Automation: steps linked by arrows
body = []
for i, (x, y) in enumerate([(40, 60), (240, 60), (440, 160), (240, 260), (640, 160)]):
    body.append(f'<rect x="{x}" y="{y}" width="120" height="60" rx="10"/>')
body.append('<path d="M160 90 H240 M360 90 C400 90 400 190 440 190 M560 190 H640 M360 290 C400 290 400 190 440 190"/>')
body.append('<path d="M232 84 L240 90 L232 96 M632 184 L640 190 L632 196"/>')
save("flow", svg(800, 360, "".join(body), 2))
print("ok")
