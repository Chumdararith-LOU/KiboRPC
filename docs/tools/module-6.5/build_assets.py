"""Draw every figure and HTML card for Module 6.5. All numbers come from one place."""
import json, math, sys
import numpy as np
from html import escape
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/module-6.5', S / 'visuals/module-6.5'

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
    return f'<img class="m65-diagram" src="../_static/images/module-6.5/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="m65-title">{title}</div>' if title else ''
    foot = f'<p class="m65-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="m65-card">{head}{inner}{foot}</div>\n')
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
    card(name, f'<img class="m65-photo" src="../_static/images/module-6.5/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="m65-flow">' + '<span class="m65-arrow">↓</span>'.join(f'<div class="m65-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="m65-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')



A0, A = labs.legs('A')
B0, B = labs.legs('B')

def poly(g, pts, colour, width=2.5, dash=''):
    g.curve([(x, y) for x, y in pts], colour, width, dash)

def bar_pair(b, y, label, value, full, colour, op=1.0, note=None):
    w = 222 * value / full
    b += [text(12, y + 11, label, size=11), rect(62, y, 222, 14, GREY, op=.15), rect(62, y, max(1, w), 14, colour, op=op),
          text(328, y + 11, note if note is not None else f'{value:.1f} s', size=11, anchor='end', weight=600)]

# ---------------------------------------------------------------- figures
def idle_bars():
    a1, al1, T, tp, tr = A0.scaled
    b = [text(12, 16, 'v2.1: the turn finishes and waits', size=11, weight=600)]
    bar_pair(b, 26, 'push', tp, T, BLUE)
    bar_pair(b, 46, 'turn', tr, T, ORANGE)
    b += [rect(62 + 222 * tr / T, 46, 222 * (tp - tr) / T, 14, stroke=ORANGE, sw=1.2), text(62 + 222 * (tr + tp) / (2 * T), 57, f'idle {tp - tr:.1f} s', size=10, anchor='middle'),
          text(12, 88, 'Balanced: both finish together', size=11, weight=600)]
    bar_pair(b, 98, 'push', A.prof_p[3], T, BLUE)
    bar_pair(b, 118, 'turn', A.prof_r[3], T, ORANGE)
    svg('idle-bars', 340, 142, 'The idle turn, before and after balancing',
        f'Leg A. Before: the push takes {tp:.1f} seconds and the turn {tr:.1f}, leaving the turn idle. After balancing both take {A.duration:.1f} seconds.', b)

def cap_turn():
    g = Graph(90, 60, 200, 'how far round the turn', 'push the fans can give, mN')
    g.b[1] = line(40, 150, 330, 150, GREY, 1)
    g.ticks([(v, f'{v}°') for v in (0, 30, 60, 90)], [(60, '60'), (100, '100'), (150, '150'), (200, '200')])
    poly(g, [(x, 1000 * m.force_cap(A.body_dir(x / 90))) for x in np.linspace(0, 90, 150)], BLUE)
    for k in range(9):
        g.b.append(circle(g.X(11.25 * k), g.Y(1000 * m.force_cap(A.body_dir(k / 8))), 3.5, ORANGE))
    g.curve([(0, 181), (90, 181)], RED, 1.8, '5 4')
    g.curve([(0, 1000 * A.cap), (90, 1000 * A.cap)], GREEN, 1.8, '5 4')
    g.key([(BLUE, 'what the fans can push, heading by heading', ''), (ORANGE, 'the 9 looks', ''),
           (RED, 'the notes used: 181 mN', '5 4'), (GREEN, 'the planner takes: 87.6 mN', '5 4')])
    svg('cap-turn', 340, 252, 'Leg A turns, so the nose strength is not enough',
        'Push capacity across a 90 degree turn. It starts at 181 millinewtons, falls to about 87, and ends near 100. The notes used 181; the planner takes the lowest, 87.6.', g.b)

def ray_curve():
    g = Graph(0.025, 0, 0.25, 'push acceleration a, m/s²', 'twist acceleration α, rad/s²')
    g.ticks([(v, f'{v:g}') for v in (0, .005, .01, .015, .02, .025)], [(0, '0'), (.1, '0.1'), (.2, '0.2')])
    a0, al0, _ = A0.first
    a1, al1 = A0.scaled[:2]
    g.curve([(0, 0), (a0, al0)], ORANGE)
    pts = [labs.demand(A, T) for T in np.linspace(A.duration, 120, 400)]
    poly(g, pts, BLUE)
    g.curve([labs.demand(A, T) for T in np.linspace(22, A.duration, 30)], BLUE, 2, '4 3')
    for (x, y), c, lab, dx, dy, anchor in (((a0, al0), ORANGE, 'first plan', -8, -3, 'end'), ((a1, al1), ORANGE, 'v2.1', 8, 12, 'start'),
                                           ((A.acc, A.alpha), GREEN, 'balanced', 6, -8, 'start')):
        g.b += [circle(g.X(x), g.Y(y), 4.5, c), text(g.X(x) + dx, g.Y(y) + dy, lab, size=11, anchor=anchor, weight=600)]
    g.key([(ORANGE, 'ray: what one dimmer can reach', ''), (BLUE, 'curve: both finish together', ''), (BLUE, 'dashed: too fast to pass', '4 3')])
    svg('ray-curve', 340, 236, 'The dimmer ray never reaches the balanced plan',
        'Twist acceleration against push acceleration. A straight ray from zero goes up to the first plan. A separate low curve of finish-together plans lies far to the '
        'lower right, where the balanced plan sits.', g.b)

def need_curve():
    g = Graph(40, 0, 0.13, 'deadline T, seconds', 'needed acceleration, m/s²')
    g.ticks([(v, str(v)) for v in (0, 10, 20, 30, 40)], [(0, '0'), (.05, '0.05'), (.1, '0.10')])
    poly(g, [(T, m.need(3, .25, T)) for T in np.linspace(13.95, 24, 120)], ORANGE)
    poly(g, [(T, m.need(3, .25, T)) for T in np.linspace(24, 40, 80)], GREEN)
    g.b += [line(g.X(12), 22, g.X(12), 150, RED, 1.5, '5 4'), circle(g.X(24), g.Y(m.need(3, .25, 24)), 4.5, BLUE),
            text(g.X(24), g.Y(m.need(3, .25, 24)) - 8, 'join at 24 s', size=11, anchor='start', weight=600)]
    g.key([(ORANGE, 'trapezoid: it cruises', ''), (GREEN, 'triangle: never cruises', ''), (RED, '12 s: impossible at or below this', '5 4')])
    svg('need-curve', 340, 236, 'Less acceleration is needed when there is more time',
        'Needed acceleration against deadline for a 3 metre slide. It shoots up near 12 seconds, falls smoothly, and passes from the trapezoid curve to the triangle curve '
        'at 24 seconds without a jump.', g.b)

def caps_meet():
    g = Graph(0.025, 0, 1.0, 'push acceleration a, m/s²', 'busiest fan, share of its limit')
    g.ticks([(v, f'{v:g}') for v in (0, .005, .01, .015, .02, .025)], [(0, '0'), (.4, '40%'), (.8, '80%'), (1, '100%')])
    ac = labs.caps(A)[0]
    xs = np.linspace(0, .025, 100)
    poly(g, [(x, A.load_of(x, A.alpha)) for x in xs], BLUE)
    g.curve([(0, .8), (.025, .8)], RED, 1.5, '5 4')
    g.b += [line(g.X(ac), 22, g.X(ac), 150, GREEN, 1.8, '3 3'), circle(g.X(ac), g.Y(.8), 4.5, GREEN),
            text(g.X(ac) - 6, 140, 'a cap', GREEN, 11, 'end', 600)]
    g.key([(BLUE, 'peak load, with the balanced twist', ''), (RED, 'PLAN_LOAD, 80%', '5 4'), (GREEN, 'ETA_F_MAX: the push cap', '3 3')])
    svg('caps-meet', 340, 236, 'The push cap and the joint limit meet at one point',
        'Peak fan load against push acceleration for leg A. The load line crosses the 80 percent limit exactly where the push cap stands, at about 0.0218 metres per second squared.', g.b)

def hunt_fig():
    rows = labs.hunt(A0, 8, A0.scaled[2])
    T = A0.scaled[2]
    X = lambda t: 40 + 280 * t / T
    b = [text(12, 16, 'Eight tries of the deadline hunt', size=11, weight=600)]
    for i, (lo, hi, mid, ok) in enumerate(rows):
        y = 34 + 19 * i
        b += [text(12, y + 4, str(i + 1), size=11), line(X(lo), y, X(hi), y, GREY, 6), circle(X(mid), y, 5, GREEN if ok else RED)]
    b += [line(X(A.duration), 24, X(A.duration), 180, BLUE, 1.5, '4 3'), text(X(A.duration) - 4, 196, f'answer {A.duration:.2f} s', BLUE, 11, 'end', 600),
          circle(18, 216, 5, GREEN), text(28, 220, 'middle fits', size=11), circle(120, 216, 5, RED), text(130, 220, 'middle does not', size=11)]
    svg('hunt', 340, 230, 'The hunt closes in on the shortest deadline',
        'Eight rows. Each shows a grey range that halves, with a dot at its middle, green if that time fits and red if not. The ranges close around 23.48 seconds.', b)

def monotone():
    F = A.body_dir(5 / 8) * m.MASS
    Tq = m.INERTIA * A.axis * 0.12
    g = lambda a: max(m.load(F * a * i, Tq * j) for i in (1, -1) for j in (1, -1))
    X = lambda a: 185 + 140 * a / 0.025
    Y = lambda v: 140 - 120 * v / 1.0
    b = [text(8, 12, 'busiest fan', size=10), line(45, 140, 325, 140, GREY, 1), line(185, 20, 185, 140, GREY, 1, '3 3'),
         text(45, 156, '−0.025', size=10, anchor='middle'), text(185, 156, '0', size=10, anchor='middle'), text(325, 156, '0.025', size=10, anchor='middle'),
         text(325, 172, 'push a, both directions', size=10, anchor='end'), text(181, Y(.8) - 4, '80%', size=10, anchor='end'), line(45, Y(.8), 325, Y(.8), RED, 1.2, '5 4')]
    pts = ' '.join(f'{X(a):.1f},{Y(g(a)):.1f}' for a in np.linspace(-.025, .025, 201))
    b.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>')
    b.append(text(185, 192, 'Same on both sides. Lowest in the middle.', size=11, anchor='middle'))
    svg('monotone', 340, 200, 'The four sign check never falls as the push grows',
        'Peak load against push acceleration from minus 0.025 to plus 0.025, with a fixed twist. The curve is a mirror image about zero, lowest at zero, '
        'and it only rises going outwards.', b)

def swap_bars():
    b = []
    for top, name, L0, L in ((0, 'Leg A: push was late', A0, A), (108, 'Leg B: turn was late', B0, B)):
        T, tp, tr = L0.scaled[2], L0.scaled[3], L0.scaled[4]
        b.append(text(12, top + 16, name, size=11, weight=600))
        for i, (lab, v, c, op) in enumerate((('push', tp, BLUE, .45), ('turn', tr, ORANGE, .45), ('push ✓', L.prof_p[3], BLUE, 1), ('turn ✓', L.prof_r[3], ORANGE, 1))):
            bar_pair(b, top + 24 + 19 * i, lab, v, T, c, op)
    b.append(text(12, 228, '✓ = balanced', size=11))
    svg('swap-bars', 340, 236, 'Who gets more depends on who was late',
        f'Two groups of bars. Leg A goes from {A0.scaled[2]:.1f} to {A.duration:.1f} seconds. Leg B goes from {B0.scaled[2]:.2f} to {B.duration:.2f} seconds, a small gain '
        'because it was almost balanced already.', b)

def s5_bars():
    X = lambda v: 80 + 225 * v / 35
    b = [text(12, 16, 'Seconds saved, seed 1, as reported', size=11, weight=600), rect(X(17), 24, X(28) - X(17), 104, GREEN, op=.18),
         text((X(17) + X(28)) / 2, 142, 'headline 17–28 s', GREEN, 11, 'middle', 600)]
    for i, (name, v) in enumerate((('Normal', 16.8), ('Hard', 8.1), ('Very hard', 30.4))):
        y = 34 + 32 * i
        b += [text(12, y + 12, name, size=11), rect(80, y, X(v) - 80, 16, BLUE), text(X(v) + 4, y + 12, f'{v} s', size=11, weight=600)]
    svg('s5-bars', 340, 150, 'The headline range does not fit the parts',
        'Bars of seconds saved: Normal 16.8, Hard 8.1, Very hard 30.4. A shaded band from 17 to 28 seconds marks the headline figure; all three bars end outside it.', b)

def buffer():
    b = [text(12, 16, 'Room left before the report drops', size=11, weight=600)]
    for y, name, v, c in ((28, 'fly on', 50, ORANGE), (58, 'wait at centre', 97, GREEN)):
        b += [text(12, y + 12, name, size=11), rect(110, y, 180, 16, GREY, op=.15), rect(110, y, 180 * v / 100, 16, c),
              text(328, y + 12, f'{v} mm', size=11, anchor='end', weight=600)]
    svg('buffer', 340, 84, 'Waiting leaves about twice the room',
        'Two bars of room left in millimetres, from the notes: flying on leaves 50, waiting at the centre leaves about 97.', b)

# ---------------------------------------------------------------- cards
ICONS = {
    'wait': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'ray': '<path d="M4 20L20 4M20 4h-7M20 4v7"/>',
    'ruler': '<path d="M3 8h18v8H3zM7 8v4M11 8v4M15 8v4M19 8v4"/>',
    'gate': '<path d="M5 21V4h14v17M9 12l2 2 4-4"/>',
    'hunt': '<circle cx="10" cy="10" r="6"/><path d="M15 15l5 5"/>',
    'swap': '<path d="M4 8h14M14 4l4 4-4 4M20 16H6M10 12l-4 4 4 4"/>'}

def cards():
    photo('photo-lab', 'floating-platform-lab.jpg', 'A real robot that floats and fires thrusters',
          'A real photograph looking down into a dark room. A round robot made of black struts, dotted with small white, blue and red lights, sits on a smooth black floor. '
          'A glowing blue line coils from it up to the wall.',
          'A real floating robot in a laboratory, with a blue line trailing to the wall. The repository does not label this picture. The same team’s '
          '<a href="https://arxiv.org/html/2310.04266v2">paper</a> describes their platform: it floats on air bearings, has eight on-off thrusters, and works in the ZeroG '
          'Laboratory at the University of Luxembourg. Like the robot in this lesson, it must reach a place and a heading with shared thrusters. Photo from the '
          '<a href="https://github.com/elharirymatteo/RANS/blob/main/omniisaacgymenvs/images/fp_lab.png">RANS repository</a> (BSD 3-Clause).')
    people = (('wait', '1. The Idle Partner', 'Finishes early. Does nothing.'),
              ('ray', '2. The Ray', 'Turns both down together.'),
              ('ruler', '3. The Backwards Ruler', 'From a deadline to an effort.'),
              ('gate', '4. The Gatekeeper', 'Says yes or no to a deadline.'),
              ('hunt', '5. The Deadline Hunt', 'Halves the range 24 times.'),
              ('swap', '6. The Swap', 'The late one gets more.'))
    card('characters', '<hr>'.join(f'<div class="m65-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    steps = (('1. Weakest push', '9 looks along the turn'), ('2. First plan', '60% push, 35% twist'), ('3. Dim', 'until legal at 80%'),
             ('4. Hunt', 'shortest common deadline, 24 tries'), ('5. Rebuild', 'both profiles, one finish time'))
    card('build-flow', flow(*(f'<b>{a}</b><p class="m65-caption">{b}</p>' for a, b in steps)), 'From two poses to a balanced plan')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('idle-bars', idle_bars, 'Finishing early is waste', 'Leg A: 3 m along x, turn 90°.'),
            ('cap-turn', cap_turn, 'Look along the whole turn', ''),
            ('ray-curve', ray_curve, 'Two different families of plans', 'Leg A.'),
            ('need-curve', need_curve, 'The backwards ruler', 'A 3 m slide, top speed 0.25 m/s.'),
            ('caps-meet', caps_meet, 'Where the two limits meet', ''),
            ('hunt', hunt_fig, 'Higher or lower', ''),
            ('monotone', monotone, 'Why the hunt can trust a “no”', 'Leg A, one heading, twist fixed at 0.12 rad/s².'),
            ('swap-bars', swap_bars, 'The swap, both ways', ''),
            ('s5-bars', s5_bars, 'Check the headline against its parts', ''),
            ('buffer', buffer, 'Wait, or fly on?', 'From the notes. Not reproduced.'))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
