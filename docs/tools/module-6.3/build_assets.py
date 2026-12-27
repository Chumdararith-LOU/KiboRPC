"""Draw every figure and HTML card for Module 6.3. All numbers come from one place."""
import json, math, sys
import numpy as np
from html import escape
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/module-6.3', S / 'visuals/module-6.3'

GREEN, ORANGE, RED, BLUE, GREY = '#16a34a', '#d97706', '#dc2626', '#2563eb', '#9ca3af'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import leg_model as m
import leg_labs as labs

# ---------------------------------------------------------------- SVG helpers
def text(x, y, s, c='currentColor', size=11, anchor='start', weight=400):
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{c}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{escape(s)}</text>')
def line(x1, y1, x2, y2, c='currentColor', w=1.5, dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{c}" stroke-width="{w}"{d}/>'
def circle(x, y, r, fill='none', stroke='none', w=1.5, dash='', op=1):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{w}"{d}/>'
def rect(x, y, w, h, fill='none', stroke='none', sw=1.5, rx=2, op=1):
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" '
            f'fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>')
def path(d, c='currentColor', w=2, fill='none', dash=''):
    s = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}"{s}/>'
def arrow(x1, y1, x2, y2, c=BLUE, w=2.5):
    a = math.atan2(y2 - y1, x2 - x1)
    p = [(x2, y2)] + [(x2 - 8 * math.cos(a + k), y2 - 8 * math.sin(a + k)) for k in (.45, -.45)]
    return line(x1, y1, x2 - 6 * math.cos(a), y2 - 6 * math.sin(a), c, w) + \
        f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in p)}" fill="{c}"/>'

ALT = {}
def svg(name, width, height, title, alt, body):
    ALT[name] = alt
    (IMG / f'{name}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">'
        f'<title>{escape(title)}</title><desc>{escape(alt)}</desc>'
        '<style>svg{color:#28313b;font-family:system-ui,sans-serif}'
        '@media(prefers-color-scheme:dark){svg{color:#e6e8ed}}</style>' + ''.join(body) + '</svg>\n')

def img(name):
    return f'<img class="m63-diagram" src="../_static/images/module-6.3/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="m63-title">{title}</div>' if title else ''
    foot = f'<p class="m63-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="m63-card">{head}{inner}{foot}</div>\n')
def figure(name, title, caption):
    card(name, img(name), title, caption)

# ---------------------------------------------------------------- graph helper
class Graph:
    """A small line graph: plot area 40..330 wide, 22..150 high."""
    def __init__(self, xmax, ymin, ymax, xlabel, ylabel):
        self.X = lambda x: 40 + 278 * x / xmax
        self.Y = lambda y: 150 - 128 * (y - ymin) / (ymax - ymin)
        self.b = [line(40, 22, 40, 150, GREY, 1), line(40, self.Y(max(ymin, 0)), 330, self.Y(max(ymin, 0)), GREY, 1),
                  text(8, 12, ylabel, size=10), text(330, 178, xlabel, size=10, anchor='end')]
    def ticks(self, xs, ys):
        for x, s in xs:
            self.b += [line(self.X(x), 150, self.X(x), 154, GREY, 1), text(self.X(x), 165, s, size=10, anchor='middle')]
        for y, s in ys:
            self.b += [line(36, self.Y(y), 40, self.Y(y), GREY, 1), text(34, self.Y(y) + 3.5, s, size=10, anchor='end')]
    def curve(self, pts, colour, width=2.5, dash=''):
        step = max(1, len(pts) // 160)
        p = ' '.join(f'{self.X(x):.1f},{self.Y(y):.1f}' for x, y in pts[::step])
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.b.append(f'<polyline points="{p}" fill="none" stroke="{colour}" stroke-width="{width}"{d}/>')
    def key(self, items, top=196):
        for i, (colour, label, dash) in enumerate(items):
            y = top + i * 16
            self.b += [line(12, y - 4, 32, y - 4, colour, 3, dash), text(38, y, label, size=11)]

def photo(name, file, title, alt, caption, limit=None):
    style = f' style="max-width:{limit}px"' if limit else ''
    card(name, f'<img class="m63-photo" src="../_static/images/module-6.3/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="m63-flow">' + '<span class="m63-arrow">↓</span>'.join(f'<div class="m63-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="m63-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')



G = m.example(6.39, 179)

def yaw_of(q):
    return 2 * math.atan2(q[2], q[3])

# ---------------------------------------------------------------- figures
def leg_path():
    b = [text(12, 16, 'Five moments of one leg, seen from above', size=11, weight=600), line(30, 72, 310, 72, GREY, 1.5, '5 4')]
    for i in range(5):
        t = G.duration * i / 4
        p, _, _, q, _, _ = G.ref(t)
        x, th = 30 + 280 * p[0] / G.d, yaw_of(q)
        c, s = math.cos(th), math.sin(th)
        pts = [(x + dx * c - dy * s, 72 - (dx * s + dy * c)) for dx, dy in ((13, 0), (-9, 10), (-9, -10))]
        b.append(f'<polygon points="{" ".join(f"{a:.1f},{b_:.1f}" for a, b_ in pts)}" fill="{BLUE}" fill-opacity=".8"/>')
        b += [text(x, 104, f'{t:.0f} s', size=10, anchor='middle'), text(x, 118, f'{math.degrees(th):.0f}°', ORANGE, 11, 'middle', 600),
              text(x, 45, f'{p[0]:.1f} m', size=10, anchor='middle')]
    b += [text(12, 142, 'Above: distance. Below: time and heading.', size=10)]
    svg('leg-path', 340, 150, 'The robot slides and turns at the same time',
        'A top view of a 6.39 metre leg with a 179 degree turn. Five triangles sit on one straight line at 0, 9, 19, 28 and 37 seconds. '
        'Each points a little further round, from 0 to 179 degrees, while the distance grows from 0 to 6.4 metres.', b)

def axis_fixed():
    axis = np.array([0.45, -0.35, 1.0]); axis /= np.linalg.norm(axis)
    view = np.array([[0.906, -0.423, 0.0], [0.145, 0.31, 0.94]])
    V = np.array([(x, y, z) for x in (-1, 1) for y in (-.7, .7) for z in (-.45, .45)], float)
    b = [text(12, 16, 'One axis, three moments of the turn', size=11, weight=600)]
    for i, deg in enumerate((0, 45, 90)):
        cx = 60 + 110 * i
        q = m.from_axis(axis, math.radians(deg))
        P = [view @ m.rotate(q, v) for v in V]
        xy = [(cx + 27 * x, 96 - 27 * y) for x, y in P]
        for a in range(8):
            for bb in range(a + 1, 8):
                if sum(abs(V[a] - V[bb]) > 1e-9) == 1:
                    b.append(line(*xy[a], *xy[bb], BLUE, 1.6))
        nose = view @ m.rotate(q, (1.0, 0, 0))
        b.append(circle(cx + 27 * nose[0], 96 - 27 * nose[1], 4, ORANGE))
        ax, ay = view @ axis
        b += [arrow(cx - 46 * ax, 96 + 46 * ay, cx + 58 * ax, 96 - 58 * ay, RED, 2),
              text(cx, 168, f'turned {deg}°', size=11, anchor='middle')]
    b += [text(12, 188, 'Red: the axis. Orange dot: the nose.', size=10)]
    svg('axis-fixed', 340, 196, 'The axis does not move during the turn',
        'Three drawings of the same box after turning 0, 60 and 120 degrees. A tilted red arrow through the box, the turn axis, points the same way in all three. '
        'An orange dot on the nose moves around it.', b)

def short_way():
    cx, cy, r = 170, 112, 68
    pt = lambda deg, rr=r: (cx + rr * math.cos(math.radians(deg)), cy - rr * math.sin(math.radians(deg)))
    def arc(a0, a1, rr, colour, dash=''):
        n = 60
        pts = [pt(a0 + (a1 - a0) * i / n, rr) for i in range(n + 1)]
        d = f' stroke-dasharray="{dash}"' if dash else ''
        return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{colour}" stroke-width="3"{d}/>'
    b = [text(12, 16, 'Target: 270° to the left', size=11, weight=600), circle(cx, cy, r, stroke=GREY, w=1),
         arc(0, 270, r + 7, GREY, '6 4'), arc(0, -90, r - 8, GREEN),
         arrow(cx, cy, *pt(0, r - 8), 'currentColor', 2), arrow(cx, cy, *pt(270, r - 8), BLUE, 2.5),
         text(*pt(0, r + 14), 'start', size=10), text(cx, cy + r + 24, 'finish', BLUE, 11, 'middle', 600),
         text(12, 60, 'long way', size=11), text(12, 75, '270°', GREY, 13, weight=600),
         text(262, 172, 'short way', GREEN, 11), text(262, 188, '90°', GREEN, 13, weight=600)]
    svg('short-way', 340, 212, 'The same finish, reached the short way',
        'A dial with a start arrow and a finish arrow. A dashed grey arc goes 270 degrees to the left. A solid green arc goes 90 degrees to the right. Both end at the same arrow.', b)

def cap_turn():
    g = Graph(179, 0, 200, 'how far round the turn', 'push the fans can give, mN')
    g.ticks([(0, '0°'), (45, '45°'), (90, '90°'), (135, '135°'), (179, '179°')], [(0, '0'), (50, '50'), (100, '100'), (150, '150'), (200, '200')])
    g.curve([(179 * f, 1000 * m.force_cap(G.body_dir(f))) for f in np.linspace(0, 1, 160)], BLUE)
    for k in range(9):
        g.b.append(circle(g.X(179 * k / 8), g.Y(1000 * m.force_cap(G.body_dir(k / 8))), 3.5, ORANGE))
    g.b.append(line(40, g.Y(1000 * G.cap), 318, g.Y(1000 * G.cap), RED, 1.5, '5 4'))
    g.key([(BLUE, 'capacity along this turn', ''), (ORANGE, 'the 9 places the code looks', ''), (RED, 'the value it keeps: 87.7 mN', '5 4')])
    svg('cap-turn', 340, 236, 'The fans get weaker in the middle of the turn',
        'A curve of the largest push the fans can give along the line, against how far the robot has turned. It starts at 181 millinewtons, dips to about 87 '
        'around the middle two quarters with a small bump at 90 degrees, and climbs back to 175 at the end. Nine dots mark the samples.', g.b)

def speed_profile():
    g = Graph(45, 0, 0.3, 'time', 'speed along the line, m/s')
    g.ticks([(s, f'{s} s') for s in (0, 10, 20, 30, 40)], [(0, '0'), (.1, '0.10'), (.2, '0.20'), (.25, '0.25')])
    a1 = G.scaled[0]
    for a, c, dash in ((a1, GREY, '6 3'), (G.acc, BLUE, '')):
        prof = m.profile(G.d, m.V_MAX, a)
        g.curve([(t, m.sample(t, a, prof)[1]) for t in np.linspace(0, prof[3], 300)], c, 2.5, dash)
    ta, tc, _, T = G.prof_p
    for x, s in ((ta / 2, 'speed up'), (ta + tc / 2, 'cruise'), (T - ta / 2, 'brake')):
        g.b.append(text(g.X(x), 144, s, size=10, anchor='middle'))
    g.key([(GREY, 'before balancing: 42.3 s', '6 3'), (BLUE, 'after balancing: 37.0 s', '')])
    svg('speed-profile', 340, 220, 'Speed up, cruise, brake',
        'Speed against time for the 6.39 metre leg. Both curves rise in a straight line to 0.25 metres a second, stay flat, then fall in a straight line to zero. '
        'The balanced one is steeper and ends at 37.0 seconds instead of 42.3.', g.b)

def from_end():
    X = lambda x: 24 + 292 * x
    b = [text(12, 16, 'Braking: measure back from the finish', size=11, weight=600),
         line(X(0), 62, X(1), 62, GREY, 3), line(X(.72), 62, X(1), 62, ORANGE, 5)]
    for x, label, anchor in ((0, 'start', 'start'), (.72, 'you', 'middle'), (1, 'finish', 'end')):
        b += [circle(X(x), 62, 6, BLUE if label == 'you' else 'currentColor'), text(X(x), 46, label, size=11, anchor=anchor)]
    b += [line(X(.72), 82, X(1), 82, ORANGE, 2), line(X(.72), 76, X(.72), 88, ORANGE, 2), line(X(1), 76, X(1), 88, ORANGE, 2),
          text(X(1), 102, 'still to go: ½ a t²', ORANGE, 12, 'end', 600), text(X(1), 117, 't = time left', size=10, anchor='end'),
          line(X(0), 132, X(.72), 132, BLUE, 2), line(X(0), 126, X(0), 138, BLUE, 2), line(X(.72), 126, X(.72), 138, BLUE, 2),
          text(X(.36), 152, 's = S − ½ a t²', BLUE, 12, 'middle', 600)]
    svg('from-end', 340, 162, 'Where you are is the total minus what is left',
        'A line from start to finish with a dot marked you near the finish. An orange bracket from you to the finish is labelled still to go: one half a t squared, '
        't being the time left. A blue bracket from the start to you is labelled s equals S minus one half a t squared.', b)

def after_end():
    end = G.duration
    g = Graph(end + 10, -0.03, 0.03, 'time', 'planned acceleration, m/s²')
    g.ticks([(0, '0'), (end, f'{end:.0f} s'), (end + 10, f'{end + 10:.0f} s')], [(-.02, '-0.02'), (0, '0'), (.02, '0.02')])
    ts = np.linspace(0, end + 10, 900)
    def acc(stop):
        return [(t, float(np.dot(G.ref(t, stop_at_end=stop)[2], G.u))) for t in ts]
    lit = acc(False); ok = acc(True)
    for pts, c, w, dash in ((lit, RED, 2.5, '6 3'), (ok, GREEN, 2.5, '')):
        p = ' '.join(f'{g.X(x):.1f},{g.Y(y):.1f}' for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ''
        g.b.append(f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}"{d}/>')
    g.key([(GREEN, 'right: zero once the leg is over', ''), (RED, 'table read literally: still braking', '6 3')])
    svg('after-end', 340, 220, 'After the leg ends, the plan must stop pushing',
        'Planned acceleration against time. Both lines are positive at the start, zero during cruise and negative while braking. After 37 seconds the correct green '
        'line returns to zero. The dashed red line stays at minus 0.022 metres a second squared.', g.b)

def load_line():
    g = Graph(1.05, 0, 1.0, 'scale k', 'busiest fan, share of its limit')
    g.ticks([(0, '0'), (.25, '0.25'), (.5, '0.5'), (.75, '0.75'), (1, '1')], [(0, '0'), (.4, '40%'), (.8, '80%'), (1, '100%')])
    g.curve([(k, k * G.peak_before) for k in (0, 1)], BLUE)
    g.curve([(0, .8), (1.05, .8)], RED, 1.5, '5 4')
    g.b += [circle(g.X(1), g.Y(G.peak_before), 4, ORANGE), circle(g.X(G.k), g.Y(.8), 4, GREEN),
            line(g.X(G.k), g.Y(.8), g.X(G.k), 150, GREEN, 1.5, '3 3'), text(g.X(G.k) - 5, 140, 'k = 0.911', GREEN, 11, 'end', 600),
            text(g.X(1) - 8, g.Y(G.peak_before) - 6, '87.9%', ORANGE, 11, 'end', 600)]
    g.key([(BLUE, 'load is a straight line in k', ''), (RED, 'the limit, 80%', '5 4')])
    svg('load-line', 340, 220, 'Half the order, half the load',
        'A straight line from zero rising to 87.9 percent at scale 1. A dashed limit line sits at 80 percent. They cross at scale 0.911.', g.b)

def balance_bars():
    b = []
    X = lambda t, full: 100 + 190 * t / full
    def block(top, title, L, full):
        out = [text(12, top, title, size=11, weight=600)]
        _, _, T1, tp, tr = L.scaled
        rows = (('push, before', tp, BLUE, .45), ('turn, before', tr, ORANGE, .45), ('push, after', L.prof_p[3], BLUE, 1), ('turn, after', L.prof_r[3], ORANGE, 1))
        for i, (label, t, c, op) in enumerate(rows):
            y = top + 10 + i * 18 + (6 if i > 1 else 0)
            out += [text(12, y + 10, label, size=11), rect(100, y, X(t, full) - 100, 13, c, op=op), text(X(t, full) + 4, y + 10.5, f'{t:.1f} s', size=10)]
        return out
    b += block(16, '6.39 m and 179°: the push decides', G, 43)
    b += block(128, '0.10 m and 179°: the turn decides', m.example(0.10, 179), 9)
    svg('balance-bars', 340, 232, 'Balancing makes the two finish together',
        'Two sets of bars. For the long leg, before balancing the push takes 42.3 seconds and the turn 8.9; after, both take 37.0. '
        'For the 10 centimetre leg, before balancing the push takes 5.2 seconds and the turn 8.9; after, both take 7.7.', b)

def queue():
    J = labs.jaxa_leg(6.39, 179)
    X = lambda t: 12 + 290 * t / 52
    b = [text(12, 16, 'One leg: 6.39 m and a 179° turn', size=11, weight=600)]
    b += [text(12, 36, 'JAXA’s way: slide, then turn', size=11),
          rect(X(0), 42, X(J['push']) - X(0), 16, BLUE), rect(X(J['push']), 42, X(J['total']) - X(J['push']), 16, ORANGE),
          text(X(J['total']) + 4, 54, f'{J["total"]:.1f}', size=11, weight=600)]
    for top, title, L_push, L_turn in ((80, 'Both at once, before balancing', G.scaled[3], G.scaled[4]), (138, 'Both at once, balanced', G.prof_p[3], G.prof_r[3])):
        b += [text(12, top, title, size=11), rect(X(0), top + 6, X(L_push) - X(0), 13, BLUE), rect(X(0), top + 22, X(L_turn) - X(0), 13, ORANGE),
              text(X(max(L_push, L_turn)) + 4, top + 17, f'{max(L_push, L_turn):.1f}', size=11, weight=600)]
    b += [rect(12, 188, 12, 10, BLUE), text(30, 197, 'push', size=11), rect(80, 188, 12, 10, ORANGE), text(98, 197, 'turn', size=11),
          text(328, 197, 'seconds; waits left out', size=10, anchor='end')]
    svg('queue', 340, 206, 'Doing both at once saves the queue',
        'Timelines. JAXA: a 40.8 second slide followed by a 9.0 second turn, 49.8 in all. Both at once before balancing: a 42.3 second push with an 8.9 second '
        'turn inside it. Balanced: push and turn both take 37.0 seconds.', b)

# ---------------------------------------------------------------- cards
ICONS = {
    'line': '<circle cx="4" cy="12" r="2"/><circle cx="20" cy="12" r="2"/><path d="M6 12h12"/>',
    'turn': '<path d="M20 12a8 8 0 11-3-6M17 2v4h-4"/>',
    'watch': '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/>',
    'fan': '<circle cx="12" cy="12" r="2"/><path d="M12 10c-1-7 6-7 2 0M14 12c7-1 7 6 0 2M12 14c1 7-6 7-2 0M10 12c-7 1-7-6 0-2"/>',
    'scale': '<path d="M12 3v18M6 21h12M4 7h16M4 7l-2 6h6zM20 7l-2 6h6z"/>',
    'mail': '<path d="M3 6h18v12H3zM3 6l9 7 9-7"/>'}

def cards():
    photo('photo-hatch', 'kibo-hatch-view.jpg', 'A straight line, seen from one end',
          'Black and white photograph looking through two square hatches and down the inside of the space station. A sign above the first hatch reads Welcome to KIBO.',
          'A real camera frame from inside the space station. The sign reads <b>“Welcome to KIBO!”</b> A leg is one straight line through a space like this. '
          'Turned 90° so the sign is upright. The source gives no date. From '
          '<a href="https://github.com/nasa/astrobee/blob/master/localization/sparse_mapping/test/data/m0004000.jpg">NASA’s Astrobee repository</a> (Apache 2.0).', limit=420)
    card('leg-flow', flow('<b>Two poses</b><p class="m63-caption">start place and attitude, end place and attitude</p>',
                          '<b>The Leg</b><p class="m63-caption">plan, check the fans, scale, balance</p>',
                          '<b>ref(t)</b><p class="m63-caption">where to be, how fast, which way to face</p>'),
         'What goes in, what comes out')
    people = (('line', '1. The Line', 'Slides straight from A to B.'),
              ('turn', '2. The Single Turn', 'One twist about one axis.'),
              ('watch', '3. The Stopwatch', 'Speed up, cruise, brake.'),
              ('fan', '4. The Fan Budget', 'No fan may be asked too much.'),
              ('scale', '5. The Balancer', 'Makes push and turn finish together.'),
              ('mail', '6. The Messenger', 'ref(t): answers the controller.'))
    card('characters', '<hr>'.join(f'<div class="m63-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    steps = (('1. Line', 'distance and direction'), ('2. Weakest push', 'look at 9 attitudes'), ('3. Turn', 'one axis, one angle'),
             ('4. First times', 'push at 0.6, turn at 0.35'), ('5. Fan check', 'shrink both to 80% load'), ('6. Balance', 'shortest shared time'))
    card('build', flow(*(f'<b>{a}</b><p class="m63-caption">{b}</p>' for a, b in steps)), 'Building one Leg, in order')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('leg-path', leg_path, 'A leg from above', 'Computed with the rebuild; yaw turn.'),
            ('cap-turn', cap_turn, 'The push you can promise', 'Line along the station’s x; robot yawing 179°.'),
            ('axis-fixed', axis_fixed, 'The axis stays put', 'A tilted example axis.'),
            ('short-way', short_way, 'Flip to the short way', 'Seen from above.'),
            ('speed-profile', speed_profile, 'The speed of the goal leg', 'Computed with the rebuild.'),
            ('from-end', from_end, 'Count from the end', ''),
            ('after-end', after_end, 'The fourth branch', 'Balanced goal leg.'),
            ('load-line', load_line, 'One division is enough', 'Goal leg, worst of 9 attitudes and 4 signs.'),
            ('balance-bars', balance_bars, 'Before and after balancing', 'Pale: before. Solid: after.'),
            ('queue', queue, 'Queue or overlap', 'JAXA settings from their public ctl.yaml.'))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
