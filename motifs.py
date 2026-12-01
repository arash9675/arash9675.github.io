"""Generates the line-art section backgrounds in assets/img/bg (used as CSS masks).

Run:  python3 motifs.py assets/img/bg
Each drawing carries its own slow CSS animation, which stops for visitors who ask for reduced motion.
"""
import math, random, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/img/bg"
CALM = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def svg(w, h, body, sw=1.5, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none" '
            f'stroke="#000" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">'
            f'<style>{css}{CALM}</style>{body}</svg>')


def save(n, s):
    open(f"{OUT}/{n}.svg", "w").write(s)


P = lambda pts: "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)

# Hero: topographic contours, like the forest-map polygons of the GRAS dashboard. Rings pulse outward like a ripple.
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
        body.append(f'<path class="r" style="animation-delay:{k * .45:.2f}s" d="{P(pts)}Z"/>')
save("contours", svg(800, 700, "".join(body), css=".r{animation:ripple 5s ease-in-out infinite}"
                     "@keyframes ripple{0%,100%{opacity:.35}50%{opacity:1}}"))

# Projects: dot grid with a forecast line that draws itself, an uncertainty band and bars that grow
body = [f'<circle cx="{x}" cy="{y}" r="1.4" fill="#000" stroke="none"/>' for x in range(20, 800, 40) for y in range(20, 600, 40)]
random.seed(3)
pts, v = [], 380
for i in range(41):
    v += random.uniform(-38, 34); v = min(max(v, 140), 520)
    pts.append((i * 20, v))
body.append(f'<path class="line" pathLength="1" d="{P(pts)}" stroke-width="2.2"/>')
body.append(f'<path class="band" d="{P([(x, y - 30) for x, y in pts[30:]])}" stroke-dasharray="6 8"/>')
body.append(f'<path class="band" d="{P([(x, y + 30) for x, y in pts[30:]])}" stroke-dasharray="6 8"/>')
for i, hgt in enumerate([60, 110, 85, 150, 120]):
    x = 520 + i * 52
    body.append(f'<rect class="bar" style="animation-delay:{i * .4:.1f}s" x="{x}" y="{600 - hgt}" width="30" height="{hgt}"/>')
save("chart", svg(800, 600, "".join(body), css=
    ".line{stroke-dasharray:1;animation:draw 9s ease-in-out infinite}"
    "@keyframes draw{0%{stroke-dashoffset:1}45%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:-1}}"
    ".band{animation:march 3s linear infinite}@keyframes march{to{stroke-dashoffset:-28}}"
    ".bar{transform-box:fill-box;transform-origin:bottom;animation:grow 6s ease-in-out infinite}"
    "@keyframes grow{0%,100%{transform:scaleY(.55)}50%{transform:scaleY(1)}}"))

# Experience: a career path that branches and merges, with milestones (runs left to right). Dashes travel the path.
body = ['<path class="go" d="M0 130 H1000"/>',
        '<path class="go" d="M140 130 C200 130 200 50 260 50 H430 C490 50 490 130 550 130"/>',
        '<path class="go" d="M600 130 C660 130 660 210 720 210 H820 C870 210 870 130 920 130"/>',
        '<path class="go" d="M300 50 C340 50 340 0 380 0"/>']
for i, (x, y) in enumerate([(70, 130), (140, 130), (260, 50), (360, 50), (380, 0), (550, 130), (600, 130), (760, 210), (340, 130), (920, 130)]):
    body.append(f'<circle class="n" style="animation-delay:{i * .5:.1f}s" cx="{x}" cy="{y}" r="9"/>')
save("path", svg(1000, 230, "".join(body), 2, css=
    ".go{stroke-dasharray:18 10;animation:march 4s linear infinite}@keyframes march{to{stroke-dashoffset:-56}}"
    ".n{transform-box:fill-box;transform-origin:center;animation:pop 5s ease-in-out infinite}"
    "@keyframes pop{0%,70%,100%{transform:scale(1)}80%{transform:scale(1.7)}}"))

# Skills: a small graph, nodes linked to their nearest neighbours (graph neural networks). A signal sweeps across it.
random.seed(11)
nodes = [(random.uniform(30, 770), random.uniform(30, 470)) for _ in range(26)]
edges = set()
for i, a in enumerate(nodes):
    near = sorted(range(len(nodes)), key=lambda j: (nodes[j][0]-a[0])**2 + (nodes[j][1]-a[1])**2)[1:3]
    for j in near:
        edges.add(tuple(sorted((i, j))))
body = [f'<path class="e" style="animation-delay:{(nodes[i][0] / 160):.2f}s" d="M{nodes[i][0]:.0f},{nodes[i][1]:.0f} L{nodes[j][0]:.0f},{nodes[j][1]:.0f}"/>' for i, j in edges]
body += [f'<circle class="v" style="animation-delay:{x / 160:.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="{random.choice([5, 7, 10])}"/>' for x, y in nodes]
save("network", svg(800, 500, "".join(body), css=
    ".e{animation:glow 5s ease-in-out infinite}.v{animation:glow 5s ease-in-out infinite;fill:#000;fill-opacity:0}"
    "@keyframes glow{0%,100%{opacity:.4;fill-opacity:0}50%{opacity:1;fill-opacity:1}}"))

# Contact: a paper plane bobbing at the end of its moving trail
body = ['<path class="t" d="M20 420 C160 420 200 300 300 320 S420 460 500 360 S560 180 680 150" stroke-dasharray="2 12" stroke-width="3"/>',
        '<g class="pl"><path d="M700 140 L800 90 L760 200 L735 160 Z M735 160 L800 90"/></g>']
save("plane", svg(820, 460, "".join(body), 2.5, css=
    ".t{animation:march 2.5s linear infinite}@keyframes march{to{stroke-dashoffset:-28}}"
    ".pl{animation:bob 4s ease-in-out infinite}@keyframes bob{0%,100%{transform:translate(0,0)}50%{transform:translate(8px,-12px)}}"))

# Games: pixel blocks that blink on and off, and a d-pad with buttons being pressed
random.seed(5)
body = []
for i in range(34):
    x, y = random.randrange(0, 760, 20), random.randrange(0, 360, 20)
    body.append(f'<rect class="px" style="animation-delay:{random.uniform(0, 6):.2f}s" x="{x}" y="{y}" width="20" height="20"/>')
body.append('<path d="M600 230 h40 v-40 h40 v40 h40 v40 h-40 v40 h-40 v-40 h-40 Z"/>')
body.append('<circle class="b" cx="500" cy="250" r="16"/><circle class="b" style="animation-delay:.6s" cx="460" cy="290" r="16"/>')
save("pixels", svg(800, 400, "".join(body), 1.6, css=
    ".px{animation:blink 6s steps(1) infinite}@keyframes blink{0%,100%{opacity:1}40%{opacity:.15}70%{opacity:1}}"
    ".b{fill:#000;animation:press 2.4s steps(1) infinite}@keyframes press{0%,100%{fill-opacity:0}20%{fill-opacity:1}35%{fill-opacity:0}}"))


# Design: print crop marks and registration targets that turn slowly
def reg(x, y, r=18, d=0):
    return (f'<g class="reg" style="animation-delay:{d}s;transform-origin:{x}px {y}px"><circle cx="{x}" cy="{y}" r="{r}"/>'
            f'<circle cx="{x}" cy="{y}" r="{r/2}"/><path d="M{x-r-10},{y} H{x+r+10} M{x},{y-r-10} V{y+r+10}"/></g>')


body = ['<path d="M120 60 V110 M60 120 H110 M680 60 V110 M690 120 H740 M120 340 V290 M60 280 H110 M680 340 V290 M690 280 H740"/>',
        '<rect class="cut" x="160" y="160" width="480" height="80" stroke-dasharray="4 8"/>',
        reg(400, 40), reg(400, 360, d=-3), reg(30, 200, d=-6), reg(770, 200, d=-9)]
save("print", svg(800, 400, "".join(body), css=
    ".reg{animation:turn 12s linear infinite}@keyframes turn{to{transform:rotate(360deg)}}"
    ".cut{animation:march 3s linear infinite}@keyframes march{to{stroke-dashoffset:-24}}"))

# Automation: steps linked by connectors that carry data along, each step lighting up in turn
body = []
for i, (x, y) in enumerate([(40, 60), (240, 60), (440, 160), (240, 260), (640, 160)]):
    body.append(f'<rect class="s" style="animation-delay:{i * .7:.1f}s" x="{x}" y="{y}" width="120" height="60" rx="10"/>')
body.append('<path class="c" d="M160 90 H240 M360 90 C400 90 400 190 440 190 M560 190 H640 M360 290 C400 290 400 190 440 190"/>')
body.append('<path d="M232 84 L240 90 L232 96 M632 184 L640 190 L632 196"/>')
save("flow", svg(800, 360, "".join(body), 2, css=
    ".c{stroke-dasharray:10 8;animation:march 1.8s linear infinite}@keyframes march{to{stroke-dashoffset:-36}}"
    ".s{fill:#000;fill-opacity:0;animation:lit 3.5s ease-in-out infinite}@keyframes lit{0%,100%{fill-opacity:0}15%{fill-opacity:.35}35%{fill-opacity:0}}"))
print("ok")


# ---- one drawing per project, taken from what that project is about ----

# GRAS forest maps: reference polygons with trees inside; in one polygon the trees are cleared and grow back
random.seed(21)
def tree(x, y, s=1, cls=""):
    return (f'<path class="{cls}" d="M{x},{y - 22*s} L{x - 11*s},{y} L{x + 11*s},{y} Z M{x},{y} V{y + 8*s}"/>')
body = ['<path class="poly" d="M40 60 L250 30 L300 160 L190 250 L60 210 Z"/>',
        '<path class="poly" d="M420 90 L640 60 L760 200 L600 330 L450 270 Z"/>',
        '<path class="poly" d="M220 300 L380 290 L410 380 L260 390 Z"/>']
for x, y in [(100, 110), (150, 90), (200, 120), (120, 170), (180, 180), (240, 160), (150, 220)]:
    body.append(tree(x, y))
for i, (x, y) in enumerate([(500, 140), (560, 120), (620, 150), (520, 210), (590, 210), (660, 230), (560, 280), (690, 180)]):
    body.append(tree(x, y, 1, f"cut d{i % 4}"))
for x, y in [(280, 340), (330, 330), (370, 360)]:
    body.append(tree(x, y, .8))
save("forest", svg(800, 420, "".join(body), 1.6, css=
    ".poly{stroke-dasharray:8 7;animation:march 5s linear infinite}@keyframes march{to{stroke-dashoffset:-60}}"
    ".cut{animation:clear 8s ease-in-out infinite}.d1{animation-delay:.6s}.d2{animation-delay:1.2s}.d3{animation-delay:1.8s}"
    "@keyframes clear{0%,20%,90%,100%{opacity:1}45%,70%{opacity:.08}}"))

# metaex: papers on the left, their lines read one by one, and structured fields filling in on the right
body = []
for k, (x, y) in enumerate([(40, 60), (70, 90), (100, 120)]):
    body.append(f'<rect x="{x}" y="{y}" width="150" height="200" rx="4"/>')
for i in range(8):
    w = 110 - (i % 3) * 20
    body.append(f'<path class="ln" style="animation-delay:{i * .35:.2f}s" d="M120 {160 + i * 18} h{w}"/>')
body.append('<path class="arr" d="M290 220 H420"/><path d="M410 210 L422 220 L410 230"/>')
body.append('<path d="M480 90 C455 90 465 140 450 150 C465 160 455 210 480 210 M480 230 C455 230 465 280 450 290 C465 300 455 350 480 350"/>')
body.append('<path d="M720 90 C745 90 735 140 750 150 C735 160 745 210 720 210 M720 230 C745 230 735 280 750 290 C735 300 745 350 720 350"/>')
for i in range(6):
    y = 110 + i * 42
    body.append(f'<path d="M500 {y} h60"/><path class="val" style="animation-delay:{i * .35:.2f}s" d="M580 {y} h{110 - (i % 2) * 30}"/>')
save("papers", svg(800, 400, "".join(body), 1.8, css=
    ".ln,.val{animation:read 4.2s ease-in-out infinite}@keyframes read{0%,100%{opacity:.25}20%,40%{opacity:1}}"
    ".arr{stroke-dasharray:10 8;animation:march 1.6s linear infinite}@keyframes march{to{stroke-dashoffset:-36}}"))

# Traffic forecasting: a road network with speed sensors, traffic moving along the roads
body = []
roads = ["M0 300 C200 280 300 120 520 110 S760 160 800 60",
         "M60 0 C120 120 260 200 420 230 S700 330 800 340",
         "M0 160 H300 C380 160 420 300 520 400",
         "M600 0 C560 120 640 220 620 400"]
for i, d in enumerate(roads):
    body.append(f'<path d="{d}" stroke-width="5" opacity=".35"/>')
    body.append(f'<path class="car" style="animation-duration:{3 + i * .8:.1f}s" d="{d}" stroke-dasharray="14 40" stroke-width="3"/>')
for i, (x, y) in enumerate([(205, 255), (390, 130), (300, 205), (520, 270), (150, 160), (410, 265), (615, 180), (725, 300), (610, 110)]):
    body.append(f'<circle class="sen" style="animation-delay:{i * .4:.1f}s" cx="{x}" cy="{y}" r="8"/>')
save("roads", svg(800, 400, "".join(body), 2, css=
    ".car{animation:drive 3s linear infinite}@keyframes drive{to{stroke-dashoffset:-108}}"
    ".sen{fill:#000;fill-opacity:0;animation:ping 3.6s ease-in-out infinite}@keyframes ping{0%,100%{fill-opacity:0}30%{fill-opacity:1}60%{fill-opacity:0}}"))

# TerminCheck: a booking calendar checked day by day until a free slot lights up, with an alert bell
body = []
for r in range(5):
    for c in range(7):
        x, y = 40 + c * 70, 60 + r * 62
        cls = "free" if (r, c) == (3, 4) else "chk"
        body.append(f'<rect class="{cls}" style="animation-delay:{(r * 7 + c) * .12:.2f}s" x="{x}" y="{y}" width="56" height="48" rx="6"/>')
body.append('<path d="M40 30 H530"/>')
body.append('<g class="bell"><path d="M640 170 C640 120 700 120 700 170 V210 L715 228 H625 L640 210 Z M660 238 C662 252 678 252 680 238"/></g>')
save("calendar", svg(800, 400, "".join(body), 1.8, css=
    ".chk{animation:scan 6s steps(1) infinite;stroke-opacity:.5}@keyframes scan{0%,100%{stroke-opacity:.5}2%{stroke-opacity:1}6%{stroke-opacity:.5}}"
    ".free{fill:#000;fill-opacity:0;animation:hit 6s ease-in-out infinite}@keyframes hit{0%,55%,100%{fill-opacity:0}65%,90%{fill-opacity:.8}}"
    ".bell{transform-origin:670px 125px;animation:ring 6s ease-in-out infinite}"
    "@keyframes ring{0%,62%,100%{transform:rotate(0)}66%{transform:rotate(14deg)}70%{transform:rotate(-12deg)}74%{transform:rotate(8deg)}78%{transform:rotate(0)}}"))

# Unbound games: eggs from The Tokhme-Morgh that wobble, a tooth from The Tooth Fairy, and Zero One's 0s and 1s
random.seed(9)
body = []
for i, (x, y, s) in enumerate([(120, 120, 1), (230, 260, .8), (620, 100, .9), (700, 290, 1.1), (420, 330, .7)]):
    body.append(f'<g class="egg" style="animation-delay:{i * .5:.1f}s;transform-origin:{x}px {y + 38 * s:.0f}px">'
                f'<path d="M{x},{y - 40 * s:.0f} C{x + 34 * s:.0f},{y - 40 * s:.0f} {x + 34 * s:.0f},{y + 38 * s:.0f} {x},{y + 38 * s:.0f} '
                f'C{x - 34 * s:.0f},{y + 38 * s:.0f} {x - 34 * s:.0f},{y - 40 * s:.0f} {x},{y - 40 * s:.0f} Z"/></g>')
body.append('<path class="tooth" d="M470 120 C470 80 520 80 530 100 C540 80 590 80 590 120 C590 160 575 170 570 220 C567 240 552 240 548 215 L540 175 C538 168 522 168 520 175 L512 215 C508 240 493 240 490 220 C485 170 470 160 470 120 Z"/>')
for i in range(12):
    x, y = 300 + (i % 4) * 34, 60 + (i // 4) * 50
    d = f'M{x + 10},{y} C{x + 24},{y} {x + 24},{y + 34} {x + 10},{y + 34} C{x - 4},{y + 34} {x - 4},{y} {x + 10},{y} Z' if random.random() < .5 else f'M{x + 4},{y + 6} L{x + 12},{y} V{y + 34}'
    body.append(f'<path class="bit" style="animation-delay:{random.uniform(0, 4):.2f}s" d="{d}"/>')
save("eggs", svg(800, 400, "".join(body), 2, css=
    ".egg{animation:wob 3s ease-in-out infinite}@keyframes wob{0%,60%,100%{transform:rotate(0)}70%{transform:rotate(-8deg)}80%{transform:rotate(7deg)}90%{transform:rotate(-3deg)}}"
    ".tooth{animation:float 5s ease-in-out infinite}@keyframes float{50%{transform:translateY(-10px)}}"
    ".bit{animation:flip 4s steps(1) infinite}@keyframes flip{0%,100%{opacity:1}50%{opacity:.15}}"))

# Murder in Shelter: players around a table, the spotlight passing from player to player, a moon for the night phase
body = ['<circle cx="400" cy="210" r="70"/>']
n = 9
for i in range(n):
    a = i / n * 2 * math.pi - math.pi / 2
    x, y = 400 + 165 * math.cos(a), 210 + 150 * math.sin(a)
    body.append(f'<g class="pl" style="animation-delay:{i * .6:.1f}s"><circle cx="{x:.0f}" cy="{y - 14:.0f}" r="13"/>'
                f'<path d="M{x - 24:.0f},{y + 26:.0f} C{x - 24:.0f},{y + 2:.0f} {x + 24:.0f},{y + 2:.0f} {x + 24:.0f},{y + 26:.0f}"/></g>')
body.append('<path class="moon" d="M700 40 A40 40 0 1 0 740 100 A32 32 0 1 1 700 40 Z"/>')
save("players", svg(800, 400, "".join(body), 2, css=
    ".pl{fill:#000;fill-opacity:0;animation:turn 5.4s steps(1) infinite}@keyframes turn{0%{fill-opacity:.9}11%,100%{fill-opacity:0}}"
    ".moon{animation:night 6s ease-in-out infinite}@keyframes night{0%,100%{opacity:.2}50%{opacity:1}}"))

# Skydiving VR: parachutes drifting down toward a landing target
def chute(x, y, s=1):
    return (f'<path d="M{x - 50 * s:.0f},{y} C{x - 50 * s:.0f},{y - 60 * s:.0f} {x + 50 * s:.0f},{y - 60 * s:.0f} {x + 50 * s:.0f},{y} '
            f'C{x + 30 * s:.0f},{y - 12 * s:.0f} {x + 15 * s:.0f},{y - 12 * s:.0f} {x},{y} C{x - 15 * s:.0f},{y - 12 * s:.0f} {x - 30 * s:.0f},{y - 12 * s:.0f} {x - 50 * s:.0f},{y} Z '
            f'M{x - 50 * s:.0f},{y} L{x},{y + 50 * s:.0f} L{x + 50 * s:.0f},{y} M{x},{y} V{y + 50 * s:.0f}"/><circle cx="{x}" cy="{y + 58 * s:.0f}" r="{8 * s:.0f}"/>')
body = [f'<g class="ch" style="animation-delay:{d}s">{chute(x, y, s)}</g>' for x, y, s, d in [(200, 90, 1, 0), (420, 60, .75, -2), (600, 120, .9, -4)]]
body.append('<g class="tg"><ellipse cx="420" cy="350" rx="150" ry="34"/><ellipse cx="420" cy="350" rx="95" ry="21"/><ellipse cx="420" cy="350" rx="40" ry="9"/></g>')
save("parachute", svg(800, 400, "".join(body), 2, css=
    ".ch{animation:fall 7s ease-in-out infinite}@keyframes fall{0%,100%{transform:translate(0,-10px)}50%{transform:translate(14px,24px)}}"
    ".tg ellipse{animation:aim 3s ease-in-out infinite}.tg ellipse:nth-child(2){animation-delay:.3s}.tg ellipse:nth-child(3){animation-delay:.6s}"
    "@keyframes aim{0%,100%{opacity:.35}50%{opacity:1}}"))
print("projects ok")

# Volunteering: Wi-Fi waves for the dorm network mentoring, and a 48-hour game jam clock
body = []
for i, r in enumerate([40, 80, 120, 160]):
    body.append(f'<path class="w" style="animation-delay:{i * .35:.2f}s" d="M{200 - r * .8:.0f},{300 - r * .6:.0f} A{r},{r} 0 0 1 {200 + r * .8:.0f},{300 - r * .6:.0f}"/>')
body.append('<circle cx="200" cy="300" r="10" fill="#000"/>')
body.append('<circle cx="600" cy="200" r="120"/>')
for k in range(12):
    a = k / 12 * 2 * math.pi
    body.append(f'<path d="M{600 + 105 * math.cos(a):.0f},{200 + 105 * math.sin(a):.0f} L{600 + 115 * math.cos(a):.0f},{200 + 115 * math.sin(a):.0f}"/>')
body.append('<g class="hand"><path d="M600 200 V110"/></g><path d="M600 200 L660 230"/>')
save("volunteer", svg(800, 400, "".join(body), 2.5, css=
    ".w{animation:wave 2.8s ease-in-out infinite}@keyframes wave{0%,100%{opacity:.2}40%{opacity:1}}"
    ".hand{transform-origin:600px 200px;animation:tick 8s steps(12) infinite}@keyframes tick{to{transform:rotate(360deg)}}"))
print("volunteer ok")
