"""Draw every figure and HTML card for Module 6.4. All numbers come from one place."""
import json, math, sys
import numpy as np
from html import escape
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/module-6.4', S / 'visuals/module-6.4'

GREEN, ORANGE, RED, BLUE, GREY = '#16a34a', '#d97706', '#dc2626', '#2563eb', '#9ca3af'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import leg_model as m
import plan_labs as labs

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
    return f'<img class="m64-diagram" src="../_static/images/module-6.4/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="m64-title">{title}</div>' if title else ''
    foot = f'<p class="m64-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="m64-card">{head}{inner}{foot}</div>\n')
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
    card(name, f'<img class="m64-photo" src="../_static/images/module-6.4/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="m64-flow">' + '<span class="m64-arrow">↓</span>'.join(f'<div class="m64-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="m64-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')



G = labs.G                       # the notes' example: push along x, turn 180 degrees about z
AXES = (('x (nose)', BLUE), ('y', ORANGE), ('z', GREEN))
W = labs.W
UNIT = W / np.linalg.norm(W)

def bar_row(y, label, share, colour, right=None):
    return [text(12, y + 10, label, size=11), rect(70, y, 220, 12, GREY, op=.18),
            rect(70, y, max(0, 220 * min(share, 1.35)), 12, colour),
            text(328, y + 10, right if right is not None else f'{share:.0%}', size=11, anchor='end', weight=600)]

# ---------------------------------------------------------------- figures
def linear_load():
    g = Graph(200, 0, 2.0, 'push asked, mN', 'busiest fan, share of its limit')
    g.ticks([(v, str(v)) for v in (0, 50, 100, 150, 200)], [(0, '0'), (.5, '50%'), (1, '100%'), (1.5, '150%'), (2, '200%')])
    for (name, c), e in zip(AXES, np.eye(3)):
        cap = 1000 * m.force_cap(e)
        g.curve([(0, 0), (200, 200 / cap)], c)
        g.b.append(circle(g.X(cap), g.Y(1), 4, c))
    g.curve([(0, 1), (200, 1)], RED, 1.5, '5 4')
    g.key([(BLUE, 'along x (nose): full at 181 mN', ''), (ORANGE, 'along y: full at 99.6 mN', ''), (GREEN, 'along z: full at 122 mN', '')])
    svg('linear-load', 340, 240, 'Load grows in a straight line with the push',
        'Three straight lines from zero, one for each body axis, rising with the push asked. They cross the 100 percent limit at 99.6 millinewtons for y, '
        '122 for z and 181 for x.', g.b)

def fan_table():
    b = [text(12, 16, 'Which directions each fan helps', size=11, weight=600), text(12, 34, 'positive x, y, z', size=10)]
    xs = [70 + 34 * i for i in range(8)]
    b += [text(x, 50, str(i), size=11, anchor='middle') for i, x in enumerate(xs)]
    b.append(text(12, 50, 'fan', size=11))
    WP = m.ALLOC[:, :3] - m.ALLOC[:, :3].min(0)
    for row, (name, c) in enumerate((('x', BLUE), ('y', ORANGE), ('z', GREEN))):
        y = 74 + 30 * row
        b.append(text(12, y + 4, f'{name}  {W[row]:.3f}', c, 11, weight=600))
        for i, x in enumerate(xs):
            b.append(circle(x, y, 9, c if WP[i, row] > 1e-9 else 'none', c if WP[i, row] > 1e-9 else GREY, 1.5))
    b += [rect(xs[7] - 14, 58, 28, 90, stroke=RED, sw=2, rx=6), text(328, 168, 'fan 7 gets all three', RED, 11, 'end', 600)]
    svg('fan-table', 340, 178, 'One fan gets all three directions',
        'A table of eight fans numbered 0 to 7 against the three push directions. A filled dot means the fan helps. Fan 0 helps with none; fan 7 helps with '
        'all of x, y and z and is outlined in red.', b)

def weak_fans():
    x = labs.fans(UNIT * m.FMAX / np.linalg.norm(W), [0, 0, 0]) / m.FMAX
    b = [text(12, 16, 'Push 71 mN in the weakest direction', size=11, weight=600)]
    for i, v in enumerate(x):
        b += bar_row(28 + 19 * i, f'fan {i}', v, RED if v > .999 else BLUE, f'{v:.0%}')
    svg('weak-fans', 340, 184, 'At the weakest direction one fan is already full',
        'Eight bars, one per fan, for a 71 millinewton push in the weakest direction. ' + ', '.join(f'fan {i} {v:.0%}' for i, v in enumerate(x)) + '.', b)

def cap_arc():
    g = Graph(180, 60, 200, 'how far round the turn', 'push the fans can give, mN')
    g.b[1] = line(40, 150, 330, 150, GREY, 1)
    g.ticks([(v, f'{v}°') for v in (0, 45, 90, 135, 180)], [(60, '60'), (100, '100'), (150, '150'), (200, '200')])
    g.curve([(a, 1000 * labs.cap_at(a)) for a in np.linspace(0, 180, 160)], BLUE)
    for k in range(9):
        g.b.append(circle(g.X(22.5 * k), g.Y(1000 * labs.cap_at(22.5 * k)), 3.5, ORANGE))
    for k in range(5):
        g.b.append(rect(g.X(45 * k) - 5, g.Y(1000 * labs.cap_at(45 * k)) - 5, 10, 10, stroke=GREEN, sw=1.8, rx=1))
    g.b.append(line(40, g.Y(1000 * labs.TRUE_CAP), 330, g.Y(1000 * labs.TRUE_CAP), RED, 1.5, '5 4'))
    g.key([(BLUE, 'capacity along this turn', ''), (ORANGE, '9 looks: lowest 87.8 mN', ''), (GREEN, '5 looks (squares): lowest 90.8 mN', ''),
           (RED, 'true lowest: 87.2 mN', '5 4')])
    svg('cap-arc', 340, 252, 'Nine looks land close to the true low point',
        'Capacity against turn angle for a push along x while turning 180 degrees about z. It starts at 181 millinewtons, dips to 87.2 near 61 and 119 degrees, '
        'rises to 99.6 at 90, and ends at 181. Nine dots come close to the dips; five squares miss them.', g.b)

def cone():
    ex, ey, ez = np.array([1.0, 0.0]), np.array([.42, -.32]), np.array([0.0, -1.0])
    def P(cx, v):
        p = v[0] * ex + v[1] * ey + v[2] * ez
        return cx + 56 * p[0], 92 + 56 * p[1]
    b = []
    for cx, tilt, title, sub in ((90, 90, 'push ⟂ axis', 'full-size circle'), (250, 40, 'push 40° from axis', 'smaller circle')):
        t = math.radians(tilt)
        ring = [P(cx, (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))) for a in np.linspace(0, 2 * math.pi, 90)]
        b += [circle(cx, 92, 56, stroke=GREY, w=1),
              f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in ring)}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>',
              arrow(cx, 92, *P(cx, (0, 0, 1.2)), RED, 2), arrow(cx, 92, *P(cx, (math.sin(t), 0, math.cos(t))), BLUE, 2.5),
              text(cx, 166, title, size=11, anchor='middle', weight=600), text(cx, 181, sub, size=10, anchor='middle')]
    b += [text(12, 200, 'Red: turn axis. Blue: push direction as the robot sees it.', size=10)]
    svg('cone', 340, 208, 'The push direction sweeps a circle around the turn axis',
        'Two spheres. On the left the push arrow is at right angles to the turn axis and its tip traces the widest circle of the sphere. On the right the push '
        'is 40 degrees from the axis and its tip traces a much smaller circle near the top.', b)

def tilt():
    O = (70, 150)
    end = lambda deg, r: (O[0] + r * math.cos(math.radians(deg)), O[1] - r * math.sin(math.radians(deg)))
    b = [text(12, 16, 'The twist needed leans off the axis', size=11, weight=600), line(O[0], O[1], 320, O[1], GREY, 1), line(O[0], O[1], O[0], 30, GREY, 1),
         arrow(*O, *end(34, 180), BLUE, 2.5), arrow(*O, *end(18, 180), ORANGE, 2.5),
         text(248, 48, 'axis a', BLUE, 11, 'middle', 600), text(266, 100, 'I × a', ORANGE, 12, 'middle', 600),
         text(12, 172, 'Drawn about 9 times wider than real: at most 1.99°.', size=10)]
    svg('tilt', 340, 180, 'The true twist arrow is tilted by under two degrees',
        'Two arrows from one point. One is the turn axis. The other, the twist that is really needed, leans a little away from it. The angle is drawn much '
        'larger than its real maximum of 1.99 degrees.', b)

def half_and_half():
    F, T = np.array([.0905, 0, 0]), np.array([0, 0, .004095])
    b = []
    for top, title, ff, tt in ((0, 'twist alone', 0 * F, T), (78, 'push + twist', F, T), (156, 'reversed push + twist', -F, T)):
        x = labs.fans(ff, tt) / m.FMAX
        b.append(text(12, top + 16, f'{title}: busiest {x.max():.0%}', size=11, weight=600))
        for i, v in enumerate(x):
            px = 28 + 37 * i
            b += [rect(px, top + 24, 26, 34, GREY, op=.18), rect(px, top + 58 - 34 * v, 26, max(0, 34 * v), RED if v > .999 else BLUE),
                  text(px + 13, top + 70, str(i), size=10, anchor='middle')]
    svg('half-and-half', 340, 232, 'Two halves can fill one fan',
        'Three rows of eight fan bars. Twist alone puts fans 0, 3, 6 and 7 at half. Push plus twist puts fans 6 and 7 at full. Reversing the push puts fans '
        '0 and 3 at full instead.', b)

def dimmer_line():
    peak, k = G.peak_before, G.k
    g = Graph(1.05, 0, 1.0, 'scale k', 'busiest fan, share of its limit')
    g.ticks([(0, '0'), (.25, '0.25'), (.5, '0.5'), (.75, '0.75'), (1, '1')], [(0, '0'), (.4, '40%'), (.8, '80%'), (1, '100%')])
    g.curve([(0, 0), (1, peak)], BLUE)
    g.curve([(0, .8), (1.05, .8)], RED, 1.5, '5 4')
    lo, hi = 0.0, 1.0
    for _ in range(4):
        mid = (lo + hi) / 2
        g.b.append(circle(g.X(mid), g.Y(mid * peak), 4, 'none', ORANGE, 2))
        lo, hi = (mid, hi) if mid * peak <= .8 else (lo, mid)
    g.b += [circle(g.X(k), g.Y(.8), 4, GREEN), line(g.X(k), g.Y(.8), g.X(k), 150, GREEN, 1.5, '3 3'),
            text(g.X(k) - 5, 140, 'k = 0.910', GREEN, 11, 'end', 600), text(g.X(1) - 6, g.Y(peak) - 8, '87.9%', ORANGE, 11, 'end', 600)]
    g.key([(BLUE, 'load is a straight line in k', ''), (ORANGE, 'first four halvings', ''), (RED, 'the budget, 80%', '5 4')])
    svg('dimmer-line', 340, 236, 'One division finds the same scale as fourteen halvings',
        'A straight line from zero to 87.9 percent at scale 1, crossing the 80 percent budget at scale 0.910. Circles at 0.5, 0.75, 0.875 and 0.9375 show the '
        'first four halvings closing in.', g.b)

def flight_series(acc, d=1.0, n=600):
    al = m.ETA_T * m.torque_cap(G.axis) / G.inertia
    pp, pr = m.profile(d, m.V_MAX, acc), m.profile(math.pi, m.W_MAX, al)
    T = max(pp[3], pr[3])
    out = []
    for i in range(n):
        t = (i + .5) * T / n
        a = m.sample(t, acc, pp)[2]
        th, _, thdd = m.sample(t, al, pr)
        F = m.rotate(m.qconj(m.from_axis((0, 0, 1), th)), np.array([a, 0.0, 0.0])) * m.MASS
        out.append((t, labs.fans(F, m.INERTIA * G.axis * thdd).max() / m.FMAX))
    return out

def flown_load():
    g = Graph(16, 0, 1.4, 'time, s', 'busiest fan, share of its limit')
    g.ticks([(v, str(v)) for v in (0, 4, 8, 12, 16)], [(0, '0'), (.5, '50%'), (1, '100%')])
    for acc, c, dash in ((labs.NAIVE_ACC, RED, ''), (labs.NINE_ACC, GREEN, '')):
        p = ' '.join(f'{g.X(x):.1f},{g.Y(y):.1f}' for x, y in flight_series(acc))
        g.b.append(f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="2.5"/>')
    g.curve([(0, 1), (16, 1)], 'currentColor', 1.5, '5 4')
    g.key([(RED, 'naive plan: up to 124.5%', ''), (GREEN, 'nine snapshots: up to 64.1%', ''), ('currentColor', 'a fan’s limit', '5 4')])
    svg('flown-load', 340, 240, 'The naive plan goes over the limit in flight',
        'Busiest fan load against time for a 1 metre leg with a 180 degree turn. The naive plan rises above the 100 percent line, to 124.5 percent, and lasts '
        '10.9 seconds. The nine-snapshot plan stays below 65 percent and lasts 15.6 seconds.', g.b)

def cost_bars():
    rows = (('9 snapshots + 1 twist', 10), ('dimmer: first look', 36), ('dimmer: 14 halvings', 504), ('balancer', 937))
    b = [text(12, 16, 'Calls to fans.load for one leg, at most', size=11, weight=600)]
    for i, (label, v) in enumerate(rows):
        y = 32 + 34 * i
        b += [text(12, y + 8, label, size=11), rect(12, y + 13, max(2, 270 * v / 937), 12, BLUE), text(20 + max(2, 270 * v / 937), y + 23, str(v), size=11, weight=600)]
    svg('cost-bars', 340, 170, 'The balancer is the biggest cost',
        'Four bars: the snapshots and one twist take 10 calls, the first dimmer look 36, the 14 halvings 504 and the balancer 937. The total is 1,487.', b)

# ---------------------------------------------------------------- cards
ICONS = {
    'ruler': '<path d="M3 8h18v8H3zM7 8v4M11 8v4M15 8v4M19 8v4"/>',
    'weak': '<circle cx="12" cy="12" r="9"/><path d="M12 12l6-6M18 10V6h-4"/>',
    'camera': '<path d="M3 7h4l2-2h6l2 2h4v12H3z"/><circle cx="12" cy="13" r="4"/>',
    'spin': '<path d="M20 12a8 8 0 11-3-6M17 2v4h-4"/>',
    'signs': '<path d="M6 7h6M9 4v6M14 17h6M5 19L19 5"/>',
    'dial': '<circle cx="12" cy="13" r="8"/><path d="M12 13l4-4M9 2h6"/>'}

def cards():
    photo('photo-overhead', 'astrobee-overhead.jpg', 'A plan has to work for a real machine',
          'A real photograph looking straight down on a test floor. A white and black free-flying robot with a small gripper arm sits at the left, near stacked '
          'cardboard boxes. Green and purple computer graphics are drawn over the edges of the picture.',
          'A real camera looks down on a test floor. A free-flying Astrobee robot (left, gripper arm out) is near stacked boxes. The coloured bands are computer '
          'graphics drawn on top. Astrobee has different fans from the robot in this lesson. The source gives no date or place. From '
          '<a href="https://github.com/nasa/astrobee/blob/master/doc/images/mobility/overhead_cropped.png">NASA’s Astrobee repository</a> (Apache 2.0).')
    card('three-questions', flow('<b>1. How hard can they push?</b><p class="m64-caption">along this line, at every attitude</p>',
                                 '<b>2. How hard can they twist?</b><p class="m64-caption">about this axis</p>',
                                 '<b>3. Both at once?</b><p class="m64-caption">if not, shrink both</p>'), 'Three questions before a leg may fly')
    people = (('ruler', '1. The Ruler', 'One look gives the exact limit.'),
              ('weak', '2. The Weakest Stroke', 'The direction where the fans are poorest.'),
              ('camera', '3. The Nine Snapshots', 'Looks at the whole turn.'),
              ('spin', '4. The Stand-in Inertia', 'How hard this axis is to spin.'),
              ('signs', '5. The Four Signs', 'Speeding up and braking, both ways.'),
              ('dial', '6. The Dimmer', 'Turns push and twist down together.'))
    card('characters', '<hr>'.join(f'<div class="m64-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    steps = (('1. Snapshots', 'weakest push of 9 attitudes'), ('2. First push', '0.6 × weakest ÷ mass'), ('3. First twist', '0.35 × twist limit ÷ inertia'),
             ('4. Check', '9 attitudes × 4 signs'), ('5. Dim', 'until the busiest fan is at 80%'), ('6. Times', 'worked out again'))
    card('build-flow', flow(*(f'<b>{a}</b><p class="m64-caption">{b}</p>' for a, b in steps)), 'The check, in order')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('linear-load', linear_load, 'Ask twice, work twice', 'Computed with the rebuild.'),
            ('fan-table', fan_table, 'Who helps with what', 'For a negative direction, the other fans of each pair help.'),
            ('weak-fans', weak_fans, 'The weakest stroke', ''),
            ('cap-arc', cap_arc, 'Where to look', 'Push along x, turn 180° about z.'),
            ('cone', cone, 'A circle, not always the biggest one', ''),
            ('tilt', tilt, 'A small tilt', ''),
            ('half-and-half', half_and_half, 'Half plus half', 'Push 90.5 mN, twist 4.1 mN·m.'),
            ('dimmer-line', dimmer_line, 'Halving, or dividing', 'The 180° leg.'),
            ('flown-load', flown_load, 'Two plans, flown', '1 m leg, 180° turn, not yet balanced.'),
            ('cost-bars', cost_bars, 'Where the calls go', ''))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
