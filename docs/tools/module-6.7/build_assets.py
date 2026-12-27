"""Draw every figure and HTML card for Module 6.7. All numbers come from one place."""
import json, math, sys
import numpy as np
from html import escape
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/module-6.7', S / 'visuals/module-6.7'

GREEN, ORANGE, RED, BLUE, GREY = '#16a34a', '#d97706', '#dc2626', '#2563eb', '#9ca3af'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import leg_model as leg
import wrench_model as w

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
    return f'<img class="m67-diagram" src="../_static/images/module-6.7/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="m67-title">{title}</div>' if title else ''
    foot = f'<p class="m67-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="m67-card">{head}{inner}{foot}</div>\n')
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
    card(name, f'<img class="m67-photo" src="../_static/images/module-6.7/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="m67-flow">' + '<span class="m67-arrow">↓</span>'.join(f'<div class="m67-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="m67-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')



def bars(b, y, label, value, full, colour, note, x0=110, ww=170, op=1.0):
    b += [text(12, y + 11, label, size=11), rect(x0, y, ww, 14, GREY, op=.15), rect(x0, y, max(1, ww * value / full), 14, colour, op=op),
          text(328, y + 11, note, size=11, anchor='end', weight=600)]

def cap_of(d):
    """Cap on the approach speed (m/s) for a sideways error of d metres."""
    return w.return_speed(np.array([0.0, d, 0.0]), np.zeros(3), leg.IDENT)

def cap():
    g = Graph(60, 0, 26, 'sideways error, cm', 'speed, cm/s')
    g.ticks([(v, str(v)) for v in (0, 9, 17.5, 30, 45, 60)], [(0, '0'), (6, '6'), (10, '10'), (20, '20')])
    ds = [i / 2 for i in range(0, 121)]
    ask = [(d, w.KP / w.KD * d) for d in ds if w.KP / w.KD * d <= 26]
    g.curve(ask, GREY, 1.8, '5 4')
    g.curve([(d, 100 * cap_of(d / 100)) for d in ds], ORANGE, 2)
    g.curve([(d, min(w.KP / w.KD * d, 100 * cap_of(d / 100))) for d in ds], BLUE, 3)
    g.b.append(line(g.X(9), g.Y(0), g.X(9), g.Y(22), GREY, 1, '3 3'))
    g.b.append(text(g.X(9) + 4, g.Y(22), 'cap starts', size=10))
    g.key([(GREY, 'asked: 0.667 × error', '5 4'), (ORANGE, 'cap', ''), (BLUE, 'used', '')])
    svg('cap', 340, 236, 'The speed cap acts only beyond 9 centimetres',
        'Speed against error. The asked speed rises in a straight line. The cap is flat at 6 centimetres per second, then curves up. The used speed follows the lower of the two, leaving the asked line at 9 centimetres.', g.b)

def recover():
    g = Graph(20, -16, 56, 'time, s', 'sideways error, cm')
    g.ticks([(v, str(v)) for v in (0, 5, 10, 15, 20)], [(-10, '−10'), (0, '0'), (25, '25'), (50, '50')])
    for capped, c in ((False, RED), (True, BLUE)):
        g.curve([(r[0], r[4] * 100) for r in w.fly(cap=capped, keep=True, seconds=20)['trace']], c, 2.4)
    g.curve([(0, 0), (20, 0)], GREY, 1, '3 3')
    g.key([(BLUE, 'with the cap', ''), (RED, 'without: 11 cm past the line', '')])
    svg('recover', 340, 220, 'Without the cap the robot flies past its line',
        'Error against time from 50 centimetres. With the cap the line settles on zero. Without it the line dips to about minus 11 centimetres before returning.', g.b)

def integral():
    g = Graph(8, 0, 0.026, 'time with 1 cm error, s', 'trim, m/s²')
    g.ticks([(v, str(v)) for v in (0, 2, 4, 6, 8)], [(0, '0'), (0.0037, '0.0037'), (0.02, '0.02')])
    g.curve([(t / 10, min(w.I_MAX, w.KI * .01 * t / 10)) for t in range(81)], BLUE, 2.6)
    g.curve([(0, .0037), (8, .0037)], GREEN, 1.5, '5 4')
    g.curve([(0, .02), (8, .02)], RED, 1.5, '5 4')
    g.key([(BLUE, 'stored trim', ''), (GREEN, 'what the steady disturbance needs', '5 4'), (RED, 'ceiling', '5 4')])
    svg('integral', 340, 236, 'The trim fills slowly and stops at its ceiling',
        'Trim against time. It rises in a straight line, passes the needed 0.0037 after about 0.9 seconds, and stops flat at the ceiling of 0.02 after 5 seconds.', g.b)

def frames():
    b = [text(12, 16, 'Same turn rate, two frames, 30° apart', size=11, weight=600), circle(90, 100, 34, stroke=GREY, w=2)]
    for deg, c in ((0, ORANGE), (-30, BLUE)):
        a = math.radians(deg)
        b.append(arrow(90, 100, 90 + 110 * math.cos(a), 100 + 110 * math.sin(a), c))
    b += [text(206, 104, 'used as it is', ORANGE, 11, weight=600), text(192, 38, 'converted', BLUE, 11, weight=600),
          line(90 + 110, 100, 90 + 110 * math.cos(math.radians(30)), 100 - 55, RED, 2.5),
          text(196, 78, 'the false order', RED, 11, weight=600), text(12, 152, 'Seen from along the error axis. Not to scale.', size=10)]
    svg('frames', 340, 160, 'Skipping the conversion turns the wrong way',
        'Two arrows of equal length from the robot, 30 degrees apart. One is the converted turn rate, one is the unconverted one. The gap between their tips is the false order.', b)

def reverse():
    b = [text(12, 16, 'Toy: worst heading error, 90° turn, 50 cm off', size=11, weight=600)]
    rows = (('turn first (code)', 'turn', GREEN), ('mirrored', 'push', ORANGE), ('push takes all', 'push-all', RED))
    for i, (name, order, c) in enumerate(rows):
        v = w.fly(order=order, turn=90, seconds=25)['peak_att']
        bars(b, 30 + 28 * i, name, v, 90, c, f'{v:.0f}°', 110, 180)
    x = 110 + 180 * 60 / 90
    b += [line(x, 26, x, 108, RED, 2, '4 3'), text(x, 122, '60° abort', RED, 11, 'middle', 600)]
    svg('reverse', 340, 130, 'Only an uncapped push starves the turn into an abort',
        'Three bars of worst heading error: 7 degrees with the code, 19 with a mirrored limiter, 79 when the push takes everything, past the 60 degree abort line.', b)

def jump():
    tz = leg.torque_cap([0, 0, 1])
    X = lambda v: 40 + 290 * (v - .5) / .95
    Y = lambda t: 150 - 128 * t / 9
    b = [text(4, 12, 'torque sent, mN·m', size=10), line(40, 150, 330, 150, GREY, 1), line(40, 22, 40, 150, GREY, 1)]
    for v in (0, 4.67, 7.77):
        b.append(text(34, Y(v) + 3, f'{v:g}', size=10, anchor='end'))
    for v in (.5, .95, 1.43):
        b += [text(X(v), 164, f'{v:g}', size=10, anchor='middle'), line(X(v), 150, X(v), 154, GREY, 1)]
    def sent(load):
        return float(w.limit(np.zeros(3), np.array([0, 0, load * tz]))[1][2]) * 1000
    b.append(f'<polyline fill="none" stroke="{BLUE}" stroke-width="3" points="{X(.5):.1f},{Y(sent(.5)):.1f} {X(.95):.1f},{Y(sent(.95)):.1f}"/>')
    b.append(f'<polyline fill="none" stroke="{BLUE}" stroke-width="3" points="{X(.9501):.1f},{Y(sent(.9501)):.1f} {X(1.43):.1f},{Y(sent(1.43)):.1f}"/>')
    b += [line(X(.95), Y(sent(.95)), X(.95), Y(sent(.9501)), RED, 2, '4 3'), text(X(.95) + 6, Y(6.2), 'sudden drop', RED, 11, weight=600),
          text(330, 180, 'asked load (no push)', size=10, anchor='end')]
    svg('jump', 340, 186, 'Torque sent drops when the asked load passes 0.95',
        'Torque sent against asked load. It climbs to 7.77 at a load of 0.95, then drops straight down to 4.67 and stays flat.', b)

def cycles():
    b = [text(12, 16, 'Asked and sent in the three cycles', size=11, weight=600)]
    rows = (('A: force', 139, 94.6, 749, 'mN'), ('B: force', 749, 94.6, 749, 'mN'), ('C: torque', 11.75, 4.67, 11.75, 'mN·m'))
    for i, (name, asked, sent, full, unit) in enumerate(rows):
        y = 28 + 40 * i
        b.append(text(12, y + 9, name, size=11, weight=600))
        for j, (lab, v, c) in enumerate((('asked', asked, GREY), ('sent', sent, BLUE))):
            bars(b, y + 13 * j + 11, '', v, full, c, f'{v:g} {unit}', 70, 190)
            b.append(text(64, y + 13 * j + 22, lab, size=10, anchor='end'))
    svg('cycles', 340, 158, 'In all three cycles the fans get less than was asked',
        'Pairs of bars. Cycle A asks 139 and sends 94.6 millinewtons. Cycle B asks 749 and sends 94.6. Cycle C asks 11.75 and sends 4.67 millinewton metres.', b)

# ---------------------------------------------------------------- cards
ICONS = {
    'line': '<path d="M3 17h18M5 17v-5h4v5M11 17V8h4v9M17 17v-6h3v6"/><circle cx="7" cy="20" r="1.5"/><circle cx="17" cy="20" r="1.5"/>',
    'governor': '<path d="M4 18a8 8 0 1116 0M12 18l4-6"/><circle cx="12" cy="18" r="1.5"/>',
    'knob': '<circle cx="12" cy="12" r="8"/><path d="M12 12V5M5 21l2-2M19 21l-2-2"/>',
    'translator': '<path d="M4 7h14l-4-4M20 17H6l4 4"/>',
    'limiter': '<path d="M3 6h18M6 20v-9M12 20v-9M18 20v-9"/>',
    'log': '<path d="M6 3h13v18H6a2 2 0 010-4h13M9 7h7M9 11h7"/>'}

def cards():
    photo('photo-robot', 'int-ball2-fan-side.jpg', 'The fans at the end of the line',
          'A photograph of the white and black ball-shaped Int-Ball2 robot seen from one side, with four round fan grilles in its black panels, a blue light ring and two small lenses.',
          'One side of an Int-Ball2, with four of its eight fan openings. Everything in this lesson ends up as an order to those fans. A surface picture from the 3D model in '
          '<a href="https://github.com/jaxa/int-ball2_simulator">JAXA’s public simulator</a> (Apache 2.0). No date is given.', limit=360)
    people = (('line', '1. The Assembly Line', 'Twelve jobs in a fixed order.'),
              ('governor', '2. The Speed Governor', 'Caps how fast you head back.'),
              ('knob', '3. The Trim Knob', 'Slowly removes a steady push.'),
              ('translator', '4. The Translator', 'Puts everything in one frame.'),
              ('limiter', '5. The Master Limiter', 'Decides who loses.'),
              ('log', '6. The Logbook', 'Writes what was sent.'))
    card('characters', '<hr>'.join(f'<div class="m67-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    def steps(rows):
        return flow(*(f'<b>{a}</b><p class="m67-caption">{b}</p>' for a, b in rows))
    card('stations', steps((('Stations 1–4', 'clean the inputs'), ('Stations 5–7', 'decide the push'), ('Stations 8–10', 'decide the turn'), ('Stations 11–12', 'fit, then record'))), 'The line in four parts')
    card('pipeline', steps((('Want', 'target plus corrections'), ('Cap', 'approach speed and turn speed'), ('Fit', 'turn first, then push'), ('Record', 'what was really sent'))), 'One control cycle')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('cap', cap, 'Where the cap bites', 'Sideways error. The cap curve uses RET_ETA = 0.4.'),
            ('recover', recover, 'Coming home from 50 cm', 'Toy, not your simulator.'),
            ('integral', integral, 'How the trim fills', 'A steady 1 cm error, held for illustration.'),
            ('frames', frames, 'Two frames, two arrows', ''),
            ('reverse', reverse, 'Who may lose?', 'Toy, not your simulator.'),
            ('jump', jump, 'More asked, less sent', 'Turn only, about the z axis.'),
            ('cycles', cycles, 'Three cycles', 'The two force rows share a scale. Torque has its own.'))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
