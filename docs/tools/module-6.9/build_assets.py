"""Draw every figure and HTML card for Module 6.9. All numbers come from one place."""
import json, math, sys
import numpy as np
from html import escape
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/module-6.9', S / 'visuals/module-6.9'

GREEN, ORANGE, RED, BLUE, GREY = '#16a34a', '#d97706', '#dc2626', '#2563eb', '#9ca3af'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import brake_model as b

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
    return f'<img class="m69-diagram" src="../_static/images/module-6.9/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="m69-title">{title}</div>' if title else ''
    foot = f'<p class="m69-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="m69-card">{head}{inner}{foot}</div>\n')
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
    card(name, f'<img class="m69-photo" src="../_static/images/module-6.9/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="m69-flow">' + '<span class="m69-arrow">↓</span>'.join(f'<div class="m69-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="m69-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')



def bars(b, y, label, value, full, colour, note, x0=110, ww=170):
    b += [text(12, y + 11, label, size=11), rect(x0, y, ww, 14, GREY, op=.15), rect(x0, y, max(1, ww * value / full), 14, colour),
          text(328, y + 11, note, size=11, anchor='end', weight=600)]

def pedal():
    rows = (('Feedforward: follow the plan', False), ('Position: go to a place', False),
            ('Integral: fight a steady push', False), ('Damping: oppose motion', True))
    out = [text(12, 16, 'The flying controller, as brake() uses it', size=12, weight=600)]
    for i, (name, kept) in enumerate(rows):
        y = 28 + 32 * i
        colour = GREEN if kept else GREY
        out += [rect(12, y, 316, 26, colour, op=.16 if kept else .10), rect(12, y, 316, 26, stroke=colour),
                text(24, y + 17, name, size=12), text(316, y + 17, 'kept' if kept else 'removed', size=11, anchor='end', weight=600)]
        if not kept:
            out.append(line(22, y + 13, 24 + 6.0 * len(name), y + 13, RED, 1.5))
    svg('pedal', 340, 160, 'Only the damping term is left in the brake',
        'Four boxes. Feedforward, position and integral are crossed out as removed. Only damping, which opposes motion, is kept.', out)

def stop_times():
    rows = [(n, b.brake(b.DIR[k] * .25, b.ZERO)[0]) for n, k in
            (('weakest', 'weakest'), ('sideways', 'y'), ('up, down', 'z'), ('nose first', 'x'))]
    rows.append(('weakest, spinning', b.brake(b.WEAK * .25, b.X * .5)[0]))
    out = [text(12, 16, 'Seconds to pass the gate from 25 cm/s', size=12, weight=600)]
    for i, (name, t) in enumerate(rows):
        bars(out, 30 + 24 * i, name, t, 14, RED if t > 12 else BLUE, f'{t:.1f} s', 116, 164)
    x = 116 + 164 * 12 / 14
    out += [line(x, 26, x, 148, ORANGE, 2, '4 3'), text(x, 162, '12 s limit', size=11, anchor='middle')]
    svg('stoptime', 340, 170, 'The 12 second limit is tight in the weakest direction',
        'Five bars. Weakest 11.5 seconds, sideways 8.3, up or down 6.9, nose first 4.8. Weakest while spinning takes 12.8 seconds and crosses the 12 second limit.', out)

def drift():
    g = Graph(0.2, 0, 3.0, 'leftover spin, rad/s', 'drift about z, degrees')
    g.ticks([(v, f'{v:g}') for v in (0, .05, .1, .15, .2)], [(0, '0'), (1, '1'), (2, '2'), (3, '3')])
    ss = [i / 400 for i in range(0, 81)]
    g.curve([(s, b.notes_drift(s, 'z')) for s in ss], GREY, 2, '5 4')
    g.curve([(s, b.drift(s, 'z')) for s in ss], BLUE, 2.6)
    g.b.append(line(g.X(.05), 22, g.X(.05), 150, ORANGE, 1.5, '3 3'))
    g.b.append(text(g.X(.05) + 4, 32, 'gate', size=11))
    g.key([(BLUE, 'toy with the real gains', ''), (GREY, 'notes: fans always full', '5 4')])
    svg('drift', 340, 222, 'At the gate the real drift is more than the notes say',
        'Drift against leftover spin about z. At 0.05 radians per second the toy gives 0.44 degrees and the notes 0.20. Near 0.15 the two lines meet.', g.b)

def clip():
    d = np.array([1, 1, 0.]) / math.sqrt(2)
    cap = b.m.torque_cap(d)
    got = b.deliver(b.ZERO, d * cap * 4)[1] * 1000
    want = d * cap * 4 * 1000
    ox, oy, k = 60, 168, 17
    out = [text(12, 16, 'A mixed twist, four times too hard', size=12, weight=600),
           arrow(ox, oy, ox + 250, oy, GREY, 1), arrow(ox, oy, ox, 30, GREY, 1),
           text(316, oy + 16, 'twist about x', size=11, anchor='end'), text(ox - 8, 36, 'y', size=11, anchor='end'),
           arrow(ox, oy, ox + k * want[0], oy - k * want[1], GREY, 3),
           text(ox + k * want[0] + 6, oy - k * want[1] + 4, 'asked: 45°', size=12),
           arrow(ox, oy, ox + k * got[0], oy - k * got[1], RED, 4),
           text(ox + k * got[0] + 8, oy - 8, 'got: x only', c=RED, size=12, weight=600),
           text(12, 204, f'asked {np.linalg.norm(want):.1f} mN·m, got {np.linalg.norm(got):.1f}. No stray push.', size=11)]
    svg('clip', 340, 212, 'Clipping turns a mixed twist toward one axis',
        'Two arrows. The asked twist points halfway between x and y. The delivered twist points along x only and is much shorter. No push results.', out)

def handover():
    rows = [(f'{int(v * 100)} cm/s', b.worst_handover(v, n=6000)[1]) for v in (.02, .03, .05, .13)]
    out = [text(12, 16, 'JAXA’s first push: worst direction error', size=12, weight=600)]
    for i, (name, a) in enumerate(rows):
        bars(out, 30 + 26 * i, name, a, 70, GREEN if a < 1 else ORANGE if a < 30 else RED, f'{a:.1f}°' if a < 1 else f'{a:.0f}°', 70, 210)
    out.append(text(12, 146, 'Speed at hand-over, no spin.', size=11))
    svg('handover', 340, 154, 'Above 2 cm/s the hand-over push starts to veer',
        'Four bars of worst push direction error by speed. 2 centimetres per second 0.2 degrees, 3 gives 22, 5 gives 56 and 13 gives 60 degrees.', out)

def ladder():
    out = []
    def box(y, s, colour, x=12, w=316):
        out.extend([rect(x, y, w, 28, colour, op=.14), rect(x, y, w, 28, stroke=colour), text(x + w / 2, y + 18, s, size=12, anchor='middle')])
    box(4, 'A fan leg fails', RED)
    out.append(arrow(170, 34, 170, 50))
    box(52, 'Recoverable, and fewer than 3 tries used?', ORANGE)
    out += [arrow(92, 82, 92, 108), text(98, 98, 'yes', size=11), arrow(258, 82, 258, 172), text(264, 130, 'no', size=11)]
    box(110, 'Stop, up to 12 s', BLUE, 12, 160)
    out += [arrow(92, 140, 92, 172), text(98, 160, 'quiet', size=11),
            arrow(172, 124, 254, 124), text(212, 118, 'failed', size=11, anchor='middle')]
    box(174, 'Fly the leg again', GREEN, 12, 160)
    box(174, 'Hand back, 12 s', RED, 184, 144)
    out += [arrow(256, 204, 256, 230)]
    box(232, 'Release, then JAXA', GREY, 184, 144)
    svg('ladder', 340, 264, 'What happens after a fan leg fails',
        'A flow chart. A recoverable fault with fewer than three tries leads to a stop of up to 12 seconds, then flying again. A failed stop or any other fault leads to hand back, release and the JAXA controller.', out)

# ---------------------------------------------------------------- cards
ICONS = {
    'pedal': '<path d="M7 3h10l-2 13H9zM9 16v5h6v-5M9 7h6M9 11h6"/>',
    'timer': '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/>',
    'gates': '<path d="M4 21V4M20 21V4M4 8h16M4 14h16"/>',
    'clip': '<path d="M3 18l6-10h6l6 10M9 8V4M15 8V4"/>',
    'valet': '<circle cx="12" cy="7" r="3.5"/><path d="M5 21c0-5 3-8 7-8s7 3 7 8M9 14l3 3 3-3"/>',
    'keys': '<circle cx="8" cy="8" r="4.5"/><path d="M11.5 11.5L21 21M17 17l3-3M14 14l3-3"/>'}

def cards():
    photo('photo-rest', 'int-ball2-at-rest.jpg', 'At rest is a thing you make',
          'A side view of an Int-Ball2 robot, a black and white ball with round camera rings and slotted vents, close beside grey and black equipment.',
          'An Int-Ball2 beside station equipment. The picture does not show whether it was docked, held or floating. A surface picture from '
          '<a href="https://github.com/jaxa/int-ball2_simulator">JAXA’s public Int-Ball2 simulator</a> (Apache 2.0), resized. No date is given.', limit=460)
    people = (('pedal', '1. The Pedal', 'brake(): push against motion.'),
              ('timer', '2. The Timer', 'Twelve seconds to stop.'),
              ('gates', '3. The Two Gates', 'Slow enough, and not spinning.'),
              ('clip', '4. The Clipped Fans', 'What happens when you ask too much.'),
              ('valet', '5. The Valet', 'Hand-over to JAXA’s controller.'),
              ('keys', '6. The Keys', 'release(): let go safely.'))
    card('characters', '<hr>'.join(f'<div class="m69-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    steps = (('brake()', 'push against speed and spin'), ('Gates', 'quiet for 0.5 s without a break'),
             ('brake_to_rest', 'fly the leg again'), ('brake_and_release', 'or hand the robot to JAXA'))
    card('pipeline', flow(*(f'<b>{a}</b><p class="m69-caption">{c}</p>' for a, c in steps)), 'How a stop ends')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('pedal', pedal, 'One term left', ''),
            ('stoptime', stop_times, 'Against the timer', 'Toy. The spinning case: 0.5 rad/s about the nose.'),
            ('drift', drift, 'Leftover spin', 'Both use JAXA’s fan layout.'),
            ('clip', clip, 'Clipped twist', 'JAXA’s public clipping rule.'),
            ('handover', handover, 'Speed at hand-over', 'Worst of 6,000 random directions, JAXA’s public gain.'),
            ('ladder', ladder, 'The failure ladder', 'From the notes’ code.'))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
