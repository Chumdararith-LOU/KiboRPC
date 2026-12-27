"""Draw every figure and HTML card for Module 6.8. All numbers come from one place."""
import json, math, sys
import numpy as np
from html import escape
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/module-6.8', S / 'visuals/module-6.8'

GREEN, ORANGE, RED, BLUE, GREY = '#16a34a', '#d97706', '#dc2626', '#2563eb', '#9ca3af'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_model as r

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
    return f'<img class="m68-diagram" src="../_static/images/module-6.8/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="m68-title">{title}</div>' if title else ''
    foot = f'<p class="m68-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="m68-card">{head}{inner}{foot}</div>\n')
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
    card(name, f'<img class="m68-photo" src="../_static/images/module-6.8/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="m68-flow">' + '<span class="m68-arrow">↓</span>'.join(f'<div class="m68-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="m68-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')



def bars(b, y, label, value, full, colour, note, x0=110, ww=170):
    b += [text(12, y + 11, label, size=11), rect(x0, y, ww, 14, GREY, op=.15), rect(x0, y, max(1, ww * value / full), 14, colour),
          text(328, y + 11, note, size=11, anchor='end', weight=600)]

def curve():
    g = Graph(200, 0, 24, 'sideways distance, cm', 'speed cap, cm/s')
    g.ticks([(v, str(v)) for v in (0, 50, 100, 165, 200)], [(0, '0'), (6, '6'), (15, '15'), (20, '20')])
    ds = [i for i in range(0, 201)]
    for cap, colour in ((r.CAP['x'], GREEN), (r.CAP['weakest'], ORANGE), (r.CAP['y'], BLUE)):
        g.curve([(d, 100 * r.cap_speed(d / 100, cap)) for d in ds], colour, 2.6)
    g.key([(GREEN, 'nose first', ''), (BLUE, 'sideways', ''), (ORANGE, 'weakest', '')])
    svg('curve', 340, 236, 'The cap grows like a square root and then stops at 20',
        'Speed cap against distance for three directions. Each is flat at 6 near the line, then rises in a curve. Nose first reaches the ceiling of 20 first, at 92 centimetres.', g.b)

def zones():
    b = [text(12, 16, 'Who sets the speed, by distance from the line', size=11, weight=600)]
    X = lambda d: 84 + 240 * d / 2.0
    for i, (name, key) in enumerate((('weakest', 'weakest'), ('sideways', 'y'), ('up, down', 'z'), ('nose first', 'x'))):
        y = 28 + 24 * i
        cap = r.CAP[key]
        cuts = [0, .09, min(2, r.d_floor(cap)), min(2, r.d_ceil(cap)), 2.0]
        b.append(text(12, y + 11, name, size=11))
        for (a, c), colour in zip(zip(cuts, cuts[1:]), (GREY, ORANGE, BLUE, GREEN)):
            if c > a:
                b.append(rect(X(a), y, X(c) - X(a), 15, colour))
    for d, lab in ((0, '0'), (1, '1 m'), (2, '2 m, abort')):
        b.append(text(X(d), 138, lab, size=10, anchor='middle' if d < 2 else 'end'))
    for i, (colour, lab) in enumerate(((GREY, 'spring'), (ORANGE, 'floor'), (BLUE, 'curve'), (GREEN, 'ceiling'))):
        x = 12 + 82 * i
        b += [rect(x, 148, 12, 12, colour), text(x + 17, 158, lab, size=11)]
    svg('zones', 340, 166, 'Four zones: spring, floor, curve and ceiling',
        'Four horizontal strips, one per direction, from the line to 2 metres. Each starts with the spring up to 9 centimetres, then the floor, the curve and, except in the weakest direction, the ceiling.', b)

def ramps():
    g = Graph(100, 0, 0.47, 'distance, cm', 'braking needed, m/s²')
    g.ticks([(v, str(v)) for v in (0, 25, 50, 75, 100)], [(0.029, '0.029'), (0.2, '0.2'), (0.44, '0.44')])
    k = r.KP / r.KD
    g.curve([(d, k * k * d / 100) for d in range(0, 101)], RED, 2.6)
    top = r.QUIET * r.CAP['y'] / r.MASS
    g.curve([(0, top), (100, top)], GREY, 1.6, '5 4')
    g.curve([(0, r.RET_ETA * r.CAP['y'] / r.MASS), (100, r.RET_ETA * r.CAP['y'] / r.MASS)], BLUE, 2.6)
    g.key([(RED, 'straight line: v = 0.667 d', ''), (GREY, 'most the fans give, sideways', '5 4'), (BLUE, 'square root: always the same', '')])
    svg('ramps', 340, 236, 'A straight-line rule asks for far more braking when far away',
        'Braking needed against distance. The straight-line rule climbs steadily to 0.44. The square root stays flat at 0.012, below the most the fans can give, 0.029.', g.b)

def budget():
    b = [text(12, 16, 'Share of the fans’ push: assumed and real', size=11, weight=600)]
    rows = (('real, quiet turn', .95, GREY), ('real, full turn', .38, ORANGE), ('assumed 0.40', .40, BLUE), ('assumed 0.65', .65, RED))
    for i, (name, v, c) in enumerate(rows):
        bars(b, 28 + 26 * i, name, v, 1.0, c, f'{v:.2f}', 110, 180)
    x = 110 + 180 * .38
    b.append(line(x, 24, x, 130, ORANGE, 2, '4 3'))
    svg('budget', 340, 140, '0.40 is just past the worst case, 0.65 is far past it',
        'Four bars. Real push share is 0.95 with a quiet turn and 0.38 with a full turn. The curve assumed 0.40, or 0.65 in the rejected version.', b)

def overshoot():
    g = Graph(40, -28, 104, 'time, s', 'distance to the line, cm')
    g.ticks([(v, str(v)) for v in (0, 10, 20, 30, 40)], [(-24, '−24'), (0, '0'), (50, '50'), (100, '100')])
    for eta, vmax, colour in ((.65, .25, RED), (.4, .2, BLUE)):
        g.curve([(t, d * 100) for t, d in r.run(1.0, eta=eta, vmax=vmax, share=r.HOT, seconds=40, keep=True)['trace']], colour, 2.4)
    g.curve([(0, 0), (40, 0)], GREY, 1, '3 3')
    g.key([(BLUE, '0.40: 7 cm past the line', ''), (RED, '0.65: 24 cm past the line', '')])
    svg('overshoot', 340, 220, 'With a full turn, 0.65 overshoots much farther than 0.40',
        'Distance to the line against time from 1 metre. The 0.40 setting dips 7 centimetres past the line. The 0.65 setting dips 24 centimetres past before coming back.', g.b)

def pulse():
    g = Graph(40, 0, 3.0, 'time, s', 'distance from the line, m')
    g.ticks([(v, str(v)) for v in (0, 10, 16, 30, 40)], [(0, '0'), (1, '1'), (2, '2'), (3, '3')])
    for key, colour in (('y', RED), ('z', BLUE)):
        g.curve(r.pulse(r.CAP[key], total=40, keep=True)['trace'], colour, 2.4)
    g.curve([(0, 2), (40, 2)], GREY, 1.6, '5 4')
    g.b.append(line(g.X(16), g.Y(0), g.X(16), g.Y(3), GREY, 1, '3 3'))
    g.b.append(text(g.X(16) + 4, g.Y(0.12), 'pulse ends', size=10))
    g.key([(RED, 'sideways: passes 2 m', ''), (BLUE, 'up or down: stays inside', ''), (GREY, 'abort line', '5 4')])
    svg('pulse', 340, 236, 'The robot keeps moving out after the pulse ends',
        'Distance against time. Sideways, the robot is at 1.9 metres when the 16 second pulse ends and drifts on to 2.8 metres, past the 2 metre abort line. Up or down peaks at 1.3 metres.', g.b)

# ---------------------------------------------------------------- cards
ICONS = {
    'chart': '<path d="M4 4v16h16M5 18c1-7 6-11 14-12"/>',
    'signs': '<path d="M12 3v18M12 5h7l2 2.5-2 2.5h-7M12 12H5l-2 2.5L5 17h7"/>',
    'root': '<path d="M3 13l3 0 3 7 4-16h8"/>',
    'budget': '<circle cx="12" cy="12" r="9"/><path d="M12 3v9l7 6"/>',
    'over': '<path d="M3 12h13M12 8l4 4-4 4M19 5v14"/><circle cx="22" cy="12" r="1"/>',
    'fence': '<path d="M4 21V6l2-3 2 3v15M16 21V6l2-3 2 3v15M2 10h20M2 16h20"/>'}

def cards():
    photo('photo-wall', 'kibo-racks.jpg', 'What lies past the line',
          'A photograph of two equipment rack fronts inside the Japanese Kibo module: one with a screen, switches and cables, and one holding a blue bag of strapped white packages.',
          'Two rack fronts inside Kibo, the Japanese module where Int-Ball2 flies. Flying past a line matters in a room with walls. A surface picture from NASA’s '
          '<a href="https://github.com/nasa/astrobee_media">Astrobee simulator media</a>, used under '
          '<a href="https://www.nasa.gov/multimedia/guidelines/index.html">NASA’s media guidelines</a>. Cropped. No date is given.', limit=460)
    people = (('chart', '1. The Stopping Chart', 'How fast you may go at each distance.'),
              ('signs', '2. The Three Signs', 'Ceiling, curve and floor.'),
              ('root', '3. The Square Root', 'Why the curve has that shape.'),
              ('budget', '4. The Brake Budget', 'What the fans will really give.'),
              ('over', '5. The Overshoot', 'What happens if the chart lies.'),
              ('fence', '6. The Fence', 'The abort line at 2 m.'))
    card('characters', '<hr>'.join(f'<div class="m68-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    steps = (('Distance', 'how far from the line'), ('Capacity', 'what the fans can push that way'),
             ('Curve', 'speed you can still stop from'), ('Clamp', 'keep it between 6 and 20 cm/s'))
    card('pipeline', flow(*(f'<b>{a}</b><p class="m68-caption">{b}</p>' for a, b in steps)), 'One call of return_speed')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('curve', curve, 'The braking curve', 'RET_ETA 0.4, ceiling 0.20 m/s.'),
            ('zones', zones, 'Four zones', 'Computed from JAXA’s fan layout.'),
            ('ramps', ramps, 'Straight line or square root', 'The straight line here is the spring’s own ratio.'),
            ('budget', budget, 'The brake budget', ''),
            ('overshoot', overshoot, 'Coming home with a full turn', 'Toy, sideways, from rest at 1 m. The extreme case.'),
            ('pulse', pulse, 'After the pulse', 'Toy. A steady 140 mN for 16 s. No walls.'))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
