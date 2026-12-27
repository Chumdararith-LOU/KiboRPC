"""Draw every figure and HTML card for Module 6.6. All numbers come from one place."""
import json, math, sys
import numpy as np
from html import escape
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/module-6.6', S / 'visuals/module-6.6'

GREEN, ORANGE, RED, BLUE, GREY = '#16a34a', '#d97706', '#dc2626', '#2563eb', '#9ca3af'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loop_model as m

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
    return f'<img class="m66-diagram" src="../_static/images/module-6.6/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="m66-title">{title}</div>' if title else ''
    foot = f'<p class="m66-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="m66-card">{head}{inner}{foot}</div>\n')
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
    card(name, f'<img class="m66-photo" src="../_static/images/module-6.6/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="m66-flow">' + '<span class="m66-arrow">↓</span>'.join(f'<div class="m66-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="m66-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')



TAU, KD = m.NAV_DELAY, m.KD

def bars(b, y, label, value, full, colour, note, x0=110, w=170, op=1.0):
    b += [text(12, y + 11, label, size=11), rect(x0, y, w, 14, GREY, op=.15), rect(x0, y, max(1, w * value / full), 14, colour, op=op),
          text(328, y + 11, note, size=11, anchor='end', weight=600)]

def late_photo():
    b = [text(12, 16, 'At 0.25 m/s, the report is 25 mm behind', size=11, weight=600), line(16, 80, 324, 80, GREY, 1, '4 3')]
    b += [circle(110, 80, 24, stroke=ORANGE, w=2, dash='4 3'), text(110, 122, 'the report says', ORANGE, 11, 'middle', 600),
          circle(230, 80, 24, fill=BLUE, op=.25, stroke=BLUE, w=2.5), text(230, 122, 'the robot is here', BLUE, 11, 'middle', 600),
          arrow(122, 45, 218, 45, RED), text(170, 36, '25 mm in 0.1 s', RED, 11, 'middle', 600)]
    svg('late-photo', 340, 136, 'The report shows where the robot was',
        'A dashed circle shows the reported place and a solid circle, 25 millimetres ahead, shows where the robot really is.', b)

def phase():
    b = [text(12, 16, 'Phase lost to 0.1 s of delay', size=11, weight=600)]
    rows = (('position', 1.2, m.KP, m.KD), ('turning', 2.5, 6.25, 4.5))
    for i, (name, wn, kp, kd) in enumerate(rows):
        y = 30 + 50 * i
        w, _ = m.crossover(kp, kd)
        b.append(text(12, y + 8, name, size=11, weight=600))
        bars(b, y + 14, 'notes', math.degrees(wn * TAU), 30, GREY, f'{math.degrees(wn * TAU):.1f}°', 80, 205)
        bars(b, y + 30, 'crossover', math.degrees(w * TAU), 30, RED, f'{math.degrees(w * TAU):.1f}°', 80, 205)
    svg('phase', 340, 130, 'Delay costs about twice the phase the notes say',
        'Bars of phase lost. Position loop: 6.9 degrees in the notes against 12.9 at the crossover. Turning loop: 14.3 against 26.9.', b)

def diary():
    X = lambda t: 290 + 1000 * t          # t in seconds relative to now
    b = [text(12, 16, 'The diary: one order every 20 ms', size=11, weight=600)]
    for k in range(13, 0, -1):
        t = -0.02 * k + 0.008
        used = t + 0.02 > -TAU
        b.append(rect(X(t), 50, 18, 26, BLUE if used else GREY, op=.9 if used else .35, rx=2))
    xn = X(-TAU)
    b += [line(xn, 30, xn, 96, RED, 2), text(xn, 110, 't_nav = now − 0.1 s', RED, 11, 'middle', 600), line(X(0), 30, X(0), 96, GREEN, 2),
          text(X(0), 28, 'now', GREEN, 11, 'middle', 600), line(xn, 42, X(0), 42, 'currentColor', 1), text((xn + X(0)) / 2, 36, 'replayed', size=10, anchor='middle'),
          rect(12, 122, 12, 10, BLUE), text(30, 131, 'used in the replay', size=11), rect(150, 122, 12, 10, GREY, op=.35), text(168, 131, 'older, kept a while', size=11)]
    svg('diary', 340, 140, 'The replay covers the last tenth of a second',
        'A row of command blocks, 20 milliseconds each. A line marks now minus 0.1 seconds. Blocks after it, including the one straddling it, are used.', b)

def staircase():
    g = Graph(100, 0, 22, 'time since the old report, ms', 'mm moved')
    g.ticks([(v, str(v)) for v in (0, 20, 40, 60, 80, 100)], [(0, '0'), (10, '10'), (20, '20')])
    pts = [(t, (0.2 * t / 1000 + 0.5 * 0.034 * (t / 1000) ** 2) * 1000) for t in range(0, 101, 2)]
    g.curve(pts, BLUE)
    g.curve([(0, 0), (100, 0)], ORANGE, 2.5)
    for t in (0, 20, 40, 60, 80, 100):
        g.b.append(circle(g.X(t), g.Y((0.2 * t / 1000 + 0.017 * (t / 1000) ** 2) * 1000), 3.5, BLUE))
    g.b.append(text(g.X(100), g.Y(20.17) - 8, '20.2 mm', size=11, anchor='end', weight=600))
    g.key([(BLUE, 'replayed: 20 ms for each order', ''), (ORANGE, 'raw report: has not moved', '')])
    svg('staircase', 340, 220, 'The replay walks forward one order at a time',
        'Distance moved against time. The replayed line rises in five steps of 20 milliseconds to 20.2 millimetres. The raw report stays at zero.', g.b)

def wish():
    b = [text(12, 16, 'What the loop sends next, m/s²', size=11, weight=600)]
    cases = (('deep in the limit', 0.43, 0.022, 0.43), ('leaving the limit', 0.05, 0.03, 0.02), ('braking', 0.05, 0.03, -0.005))
    for i, (name, w, cap, base) in enumerate(cases):
        y = 28 + 58 * i
        out = [max(-cap, min(cap, base - KD * TAU * x)) for x in (min(w, cap), w)]
        b.append(text(12, y + 9, name, size=11, weight=600))
        for j, (lab, v, c) in enumerate((('sent', out[0], GREEN), ('wished', out[1], ORANGE))):
            yy = y + 16 + 18 * j
            x0 = 170
            b += [text(12, yy + 11, lab + ' diary', size=11), rect(min(x0, x0 + 3800 * v), yy, abs(3800 * v), 13, c),
                  line(x0, yy - 1, x0, yy + 14, GREY, 1), text(328, yy + 11, f'{v:+.4f}', size=11, anchor='end', weight=600)]
    svg('wish', 340, 205, 'A wished diary matters only when the fans are not maxed out',
        'Three cases. Deep in the limit both diaries send the same 0.022. Leaving the limit they send 0.0135 and 0.0092. Braking they send minus 0.0115 and minus 0.0158.', b)

def age():
    g = Graph(200, 0, 160, 'time, ms', 'true age of the pose in use, ms')
    g.ticks([(v, str(v)) for v in (0, 50, 100, 150, 200)], [(0, '0'), (100, '100'), (140, '140')])
    pts = []
    for t in range(0, 201):
        tick = t // 20 * 20
        pts.append((t, 100 + tick - tick // 50 * 50))
    g.curve(pts, BLUE)
    g.curve([(0, 100), (200, 100)], RED, 1.8, '5 4')
    g.key([(BLUE, 'real age at each control tick', ''), (RED, 'what the code assumes: 100 ms', '5 4')])
    svg('age', 340, 220, 'The pose in use is often older than 0.1 s',
        'A step line of pose age with 20 hertz reports and 50 hertz control. It moves between 100 and 140 milliseconds, above the assumed 100.', g.b)

def ledger():
    b = [text(12, 16, 'What the replay leaves behind, mm', size=11, weight=600)]
    for i, (name, v, c) in enumerate((('to correct', 25.17, BLUE), ('waiting pose', 12.5, RED), ('0.14 N push', 0.218, ORANGE), ('fan lag', 0.034, ORANGE))):
        bars(b, 30 + 26 * i, name, v, 25.17, c, f'{v:g}' if v < 1 else f'{v:.1f}', 110, 180)
    b.append(text(12, 148, 'Reports at 20 Hz. Worst case.', size=11))
    svg('ledger', 340, 158, 'The waiting pose is by far the largest error left',
        'Bars in millimetres: 25.2 to correct, then left over 12.5 from the waiting pose, 0.22 from a push and 0.034 from fan lag.', b)

def guard():
    b = []
    def box(x, y, w, s1, s2, c):
        b.extend([rect(x, y, w, 40, c, c, 1.5, 6, .12), text(x + w / 2, y + 17, s1, size=11, anchor='middle', weight=600), text(x + w / 2, y + 32, s2, size=10, anchor='middle')])
    box(100, 6, 140, 'raw report', '0.1 s old or more', GREY)
    box(8, 86, 152, 'replay, then control', 'good tracking', BLUE)
    box(180, 86, 152, 'abort check', 'reads it untouched', RED)
    b += [arrow(130, 48, 84, 84), arrow(210, 48, 256, 84, RED)]
    svg('guard', 340, 132, 'The safety check does not trust the replay',
        'The raw report splits two ways. One path is replayed and used for control. The other goes straight to the abort check.', b)

def loop_compare():
    g = Graph(25, -2, 36, 'time, s', 'ahead of the plan, mm')
    g.ticks([(v, str(v)) for v in (0, 5, 10, 15, 20, 25)], [(0, '0'), (10, '10'), (20, '20'), (30, '30')])
    for mode, c, dash in (('none', RED, ''), ('now', ORANGE, ''), ('stamp', GREEN, '')):
        g.curve([(t, e * 1000) for t, e, _ in m.fly(mode, trace=True)['trace']], c, 2, dash)
    g.key([(RED, 'no prediction', ''), (ORANGE, 'replay from now − 0.1', ''), (GREEN, 'replay from the stamp', '')])
    svg('loop-compare', 340, 236, 'Tracking error in the toy loop with 20 Hz reports',
        'Three lines of distance from the plan over a 3 metre leg. Without prediction it reaches about 30 millimetres, with replay about 5, and with the time stamp under 1.', g.b)

def lies():
    b = [text(12, 16, 'Toy loop: largest tracking error, mm', size=11, weight=600)]
    cases = (('all true', 1, 100), ('weak fans', .85 / 1.15, 100), ('extra delay', 1, 200), ('all three', .85 / 1.15, 200))
    for i, (name, sc, dl) in enumerate(cases):
        y = 26 + 40 * i
        b.append(text(12, y + 9, name, size=11, weight=600))
        for j, (mode, c, lab) in enumerate((('now', BLUE, 'replay'), ('none', GREY, 'none'))):
            v = m.fly(mode, scale=sc, delay_ms=dl)['track'] * 1000
            bars(b, y + 12 + 13 * j - 1, '', v, 60, c, f'{v:.1f}', 90, 195)
            b.append(text(84, y + 23 + 13 * j - 1, lab, size=10, anchor='end'))
    svg('lies', 340, 190, 'Even a wrong replay beats no replay',
        'Four pairs of bars. With replay against without: all true 5.5 and 31.8, weak fans 12.8 and 30.7, extra delay 32.2 and 58.6, all three 31.7 and 55.4 millimetres.', b)

# ---------------------------------------------------------------- cards
ICONS = {
    'photo': '<path d="M3 7h4l2-3h6l2 3h4v13H3z"/><circle cx="12" cy="13" r="4"/>',
    'diary': '<path d="M6 3h13v18H6a2 2 0 010-4h13M9 7h7M9 11h7"/>',
    'replay': '<path d="M4 12a8 8 0 108-8H8M8 1L5 4l3 3M10 9l6 3-6 3z"/>',
    'honest': '<path d="M4 20h16M5 15l10-10 4 4-10 10H5z"/>',
    'blind': '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zM4 4l16 16"/>',
    'guard': '<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z"/>'}

def cards():
    photo('photo-lab', 'atmos-free-flyer.jpg', 'A real free-flying robot',
          'A real photograph of a tall floating robot on a shiny black floor, made of three clear round plates with blue air tubes, thrusters, wiring, a small camera and a gripper arm '
          'with a yellow rubber duck on top.',
          'A free-flyer of the ATMOS testbed at KTH’s Space Robotics Laboratory. It floats on air and steers with thrusters. The testbed’s '
          '<a href="https://arxiv.org/abs/2501.16973">paper</a> says motion capture measures where the robots are. Any measurement like that takes time to arrive. Photo from the '
          '<a href="https://github.com/DISCOWER/w3_atmos/blob/main/figures/platform.jpg">ATMOS website repository</a> (GPL-3.0).', limit=420)
    people = (('photo', '1. The Late Photo', 'Shows where you were.'),
              ('diary', '2. The Diary', 'Every order, with its time.'),
              ('replay', '3. The Replay', 'Walks the diary up to now.'),
              ('honest', '4. The Honest Entry', 'Writes what was sent.'),
              ('blind', '5. The Blind Spots', 'What the diary cannot know.'),
              ('guard', '6. The Raw Guard', 'Checks safety without guesses.'))
    card('characters', '<hr>'.join(f'<div class="m66-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    steps = (('1. Old report', 'position, speed, attitude, turn rate'), ('2. Remove the bias', 'the known speed offset'), ('3. Replay', 'every order since t_nav'),
             ('4. Control law', 'compare with the plan at now'), ('5. Limit', 'fit the fans'), ('6. Write it down', 'the limited order'))
    card('pipeline', flow(*(f'<b>{a}</b><p class="m66-caption">{b}</p>' for a, b in steps)), 'One control tick')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('late-photo', late_photo, 'Old news', ''), ('phase', phase, 'Delay also costs phase', ''),
            ('diary', diary, 'What the replay reads', ''), ('staircase', staircase, 'Rebuilding the gap', 'From 0.20 m/s, five orders of 0.034 m/s².'),
            ('wish', wish, 'Sent or wished?', 'Present order, computed with each diary.'),
            ('age', age, 'The waiting pose', 'Reports at 20 Hz, control at 50 Hz, both starting together.'),
            ('ledger', ledger, 'The residual ledger', ''), ('guard', guard, 'Two readers, one report', ''),
            ('loop-compare', loop_compare, 'Our toy loop', 'A toy, not your simulator.'),
            ('lies', lies, 'Three lies, with and without replay', 'A toy, not your simulator. Reports at 20 Hz.'))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
