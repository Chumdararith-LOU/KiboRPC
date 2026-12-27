"""Draw every figure and HTML card for Part 7. All numbers come from one place."""
import math, sys
from html import escape
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/part-7', S / 'visuals/part-7'

GREEN, ORANGE, RED, BLUE, GREY = '#16a34a', '#d97706', '#dc2626', '#2563eb', '#9ca3af'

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
    return f'<img class="p7-diagram" src="../_static/images/part-7/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="p7-title">{title}</div>' if title else ''
    foot = f'<p class="p7-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="p7-card">{head}{inner}{foot}</div>\n')
def figure(name, title, caption):
    card(name, img(name), title, caption)

def photo(name, file, title, alt, caption, limit=None):
    style = f' style="max-width:{limit}px"' if limit else ''
    card(name, f'<img class="p7-photo" src="../_static/images/part-7/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="p7-flow">' + '<span class="p7-arrow">↓</span>'.join(f'<div class="p7-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="p7-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')




# ---------------------------------------------------------------- figures
def box(out, x, y, w, h, lines_, colour, size=12):
    out += [rect(x, y, w, h, colour, op=.13), rect(x, y, w, h, stroke=colour)]
    y0 = y + h / 2 - (len(lines_) - 1) * 7.5 + 4
    for i, s in enumerate(lines_):
        out.append(text(x + w / 2, y0 + 15 * i, s, size=size if i == 0 else 10, anchor='middle', weight=600 if i == 0 else 400))

def down(out, x, y1, y2, c=GREY):
    out.append(arrow(x, y1, x, y2, c, 2))

def layers():
    out = []
    for i, (name, owns, promise, c) in enumerate((
            ('user_template.py', 'mission, clock, budget', '“I report, stop in time, clean up”', BLUE),
            ('fanmode.py', 'one leg, report, hand-over', '“I fly it, or raise a typed abort”', GREEN),
            ('fanctl.py', 'reference and wrench', '“Legal orders, or I say I cannot”', ORANGE))):
        box(out, 12, 6 + 82 * i, 270, 62, [name, owns, promise], c)
        if i:
            out.append(arrow(312, 6 + 82 * i + 8, 312, 6 + 82 * i - 34, RED, 2))
    out += [text(312, 24, 'trouble', size=10, anchor='middle', c=RED), text(312, 36, 'goes up', size=10, anchor='middle', c=RED)]
    svg('layers', 340, 268, 'Three layers, each with a promise to the one above',
        'Three stacked boxes: user_template owns the mission, fanmode owns one leg, fanctl owns the reference and the wrench. Arrows show trouble passed upward only when needed.', out)

def threads():
    out = [text(12, 14, 'Who is running, and when', size=12, weight=600)]
    rows = (('main', 'spin(): only waits', GREY, [(0, 1)]),
            ('nav', 'writes the whiteboard', GREEN, [(i / 10, .05) for i in range(10)]),
            ('start', 'the whole mission', BLUE, [(.08, .9)]),
            ('probe', 'until the start is sent', ORANGE, [(.08, .2)]),
            ('stop', 'only if the platform calls', RED, [(.72, .08)]))
    for i, (name, what, c, spans) in enumerate(rows):
        y = 26 + 34 * i
        out += [text(12, y + 17, name, size=12, weight=600), text(62, y + 8, what, size=10), rect(62, y + 13, 266, 10, GREY, op=.12)]
        out += [rect(62 + 266 * a, y + 13, max(3, 266 * w), 10, c, op=.45 if c == GREY else 1) for a, w in spans]
    out.append(text(328, 204, 'time →', size=10, anchor='end'))
    svg('threads', 340, 210, 'Each connection delivers on its own thread',
        'Five lanes over time. The main thread only waits. The nav thread writes often. The start thread runs the whole mission. The probe runs early. The stop thread runs only when called.', out)

def startup_fig():
    out = []
    steps = (('1. Wait for servers', 'no point planning if we cannot fly', GREY),
             ('2. Load the course', 'the judge connects meanwhile', GREY),
             ('3. Wait for the judge', 'plan only for a scored run', GREY),
             ('4. Plan the route', 'free: the clock is not running', GREEN),
             ('5. Set t0', 'the official clock starts', RED),
             ('6. Call mission_start', 'the judge stamps a bit later', BLUE),
             ('7. Fly', 'the budget is now spending', BLUE))
    for i, (a, b_, c) in enumerate(steps):
        y = 6 + 46 * i
        box(out, 30, y, 280, 36, [a, b_], c)
        if i < 6:
            down(out, 170, y + 36, y + 46)
    svg('startup', 340, 320, 'Everything slow happens before the clock starts',
        'Seven steps in order: wait for servers, load the course, wait for the judge, plan, set t0, call mission start, fly. The clock starts at step five.', out)

def checklist():
    out = []
    steps = ('wait, load, gate, plan', 'set t0, mission_start', 'each checkpoint', 'the goal', 'finish, hold, release')
    for i, s in enumerate(steps):
        y = 6 + 44 * i
        box(out, 12, y, 200, 30, [s], BLUE, 11)
        if i < 4:
            down(out, 112, y + 30, y + 44)
        out.append(arrow(214, y + 15, 262, y + 15, RED, 1.5))
    out += [line(268, 19, 268, 222, RED, 3), arrow(268, 216, 268, 238, RED, 3), text(276, 100, 'abort', c=RED, size=11), text(276, 115, 'or bug', c=RED, size=11)]
    down(out, 112, 212, 238)
    box(out, 12, 240, 316, 48, ['finally', 'release · cancel · announce if needed · finish'], GREEN)
    svg('checklist', 340, 294, 'Every line of the checklist has a way out to finally',
        'Five stages in a column. Each has a red arrow for an abort or a bug. All routes end in the finally block: release, cancel, announce if needed, finish.', out)

def race():
    out = [text(70, 14, 'mission thread', size=11, anchor='middle', weight=600), text(262, 14, 'stop thread', size=11, anchor='middle', weight=600)]
    # life lines, broken where a box sits
    out += [line(70, a, 70, b_, GREY, 1) for a, b_ in ((20, 26), (52, 154), (180, 186), (212, 232))]
    out += [line(262, a, 262, b_, GREY, 1) for a, b_ in ((20, 58), (84, 90), (116, 122), (148, 232))]
    def at(y, x, s, c):
        box(out, x - 62, y, 124, 26, [s], c, 11)
    at(26, 70, 'check: no stop', BLUE)
    at(58, 262, 'stop = True', RED)
    at(90, 262, 'three zeros', RED)
    at(122, 262, 'KEEP_POSE, off', RED)
    at(154, 70, 'publish push', ORANGE)
    at(186, 70, 'check: abort', BLUE)
    out += [text(170, 176, 'after the zeros', size=10, anchor='middle', c=ORANGE),
            text(170, 248, 'finally: active is False, so no more zeros', size=11, anchor='middle')]
    svg('race', 340, 256, 'A push can be published after the stop handler sent zeros',
        'Two timelines. The mission thread checks for a stop, then the stop thread sends zeros and KEEP_POSE, then the mission thread still publishes its push order.', out)

def stations():
    out = []
    names = ('1 poll verdict', '2 overlap gate', '3 ramp speed', '4 two clocks', '5 step, publish',
             '6 progress', '7 counters', '8 settle, report', '9 timeouts')
    order = ((0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (0, 1), (0, 2), (1, 2), (2, 2))
    for n, (c, r) in zip(names, order):
        num, rest = n.split(' ', 1)
        box(out, 6 + 113 * c, 8 + 66 * r, 102, 46, [num, rest], GREEN if num in '45' else BLUE)
    out += [arrow(108, 31, 119, 31), arrow(221, 31, 232, 31), arrow(283, 54, 283, 74), arrow(232, 97, 221, 97),
            arrow(119, 97, 108, 97), arrow(57, 120, 57, 140), arrow(108, 163, 119, 163), arrow(221, 163, 232, 163),
            text(170, 204, 'then sleep until the next 20 ms tick', size=11, anchor='middle')]
    svg('stations', 340, 212, 'Nine stations, fifty times a second',
        'Nine numbered boxes joined by arrows: poll verdict, overlap gate, ramp speed, two clocks, step and publish, progress, counters, settle and report, timeouts.', out)

def lead():
    out = [text(12, 16, 'Seen from above', size=12, weight=600), line(20, 130, 322, 130, GREY, 1.5, '5 4'),
           circle(178, 130, 9, fill=BLUE), text(178, 152, 'reference', size=11, anchor='middle'),
           circle(150, 52, 11, fill=ORANGE), text(150, 34, 'robot', size=11, anchor='middle'),
           line(150, 63, 150, 130, ORANGE, 1.5, '3 3'), text(142, 100, 'side 40 cm', size=11, anchor='end'),
           line(150, 130, 178, 130, RED, 4), text(204, 116, 'lead 8 cm', size=11),
           text(12, 178, 'The lead limit sees 8 cm and lets the clock run.', size=11),
           text(12, 194, 'The real miss is 41 cm.', size=11, weight=600)]
    svg('lead', 340, 202, 'A sideways miss does not show in the lead limit',
        'A dashed leg line with the reference on it and the robot far to one side. Along the line it lags 8 centimetres, sideways it misses by 40 centimetres.', out)

def recovery():
    out = []
    steps = (('fanctl', 'sees 0.44 m and 60° in raw nav', ORANGE),
             ('fanmode', 'calls it recoverable, brakes to rest', GREEN),
             ('user_template', 'spends 1 of 3, keeps fan mode', BLUE),
             ('a new Leg', 'planned from the new pose', GREEN),
             ('judge mirror', 'safe for 0.3 s, then report', GREEN),
             ('the clock', 'go-home rule checked again', BLUE))
    for i, (a, b_, c) in enumerate(steps):
        y = 6 + 48 * i
        box(out, 30, y, 280, 38, [a, b_], c)
        if i < 5:
            down(out, 170, y + 38, y + 48)
    svg('recovery', 340, 290, 'One event passes through every layer',
        'Six boxes in order: fanctl detects, fanmode classifies and brakes, user_template spends a recovery, a new leg is planned, the report is checked, the clock is checked again.', out)

# ---------------------------------------------------------------- cards
ICONS = {
    'director': '<path d="M4 9h16v11H4zM4 9l2-5 4 3 4-4 4 5"/>',
    'board': '<path d="M3 4h18v12H3zM8 20l4-4 4 4M7 9h7M7 12h4"/>',
    'watch': '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/>',
    'list': '<path d="M9 6h11M9 12h11M9 18h11M3 6l1.5 1.5L7 5M3 12l1.5 1.5L7 11M3 18l1.5 1.5L7 17"/>',
    'drum': '<ellipse cx="12" cy="9" rx="8" ry="3"/><path d="M4 9v8c0 4 16 4 16 0V9M6 3l6 6M18 3l-6 6"/>',
    'backup': '<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>'}

def cards():
    photo('photo-label', 'int-ball2-label.jpg', 'Know which one it is',
          'A black and white photograph of an Int-Ball2 robot with a label that reads JEM Camera Robot 2, part number 217017-001, serial number 001.',
          'An Int-Ball2 with its name label. A surface picture from '
          '<a href="https://github.com/jaxa/int-ball2_simulator">JAXA’s public Int-Ball2 simulator</a> (Apache 2.0), resized. No date is given.', limit=420)
    people = (('director', '1. The Director', 'user_template.py: decides, does not fly.'),
              ('board', '2. The Whiteboard', 'The shared pose, and its lock.'),
              ('watch', '3. The Stopwatch', 'When the clock starts, and when to go home.'),
              ('list', '4. The Checklist', 'Abort from any line, clean up at the end.'),
              ('drum', '5. The Rhythm', 'The 50 Hz flying loop.'),
              ('backup', '6. The Backup Pilot', 'JAXA’s controller, kept ready.'))
    card('characters', '<hr>'.join(f'<div class="p7-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    steps = (('Start signal', 'wait, load, gate, plan'), ('Official clock', 'announce, then take the fans'),
             ('For each checkpoint', 'go home? fly, settle, report'), ('The goal', 'finish, hold, release'),
             ('finally', 'always: clean up and close'))
    card('pipeline', flow(*(f'<b>{a}</b><p class="p7-caption">{c}</p>' for a, c in steps)), 'The mission in one column')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('layers', layers, 'Three layers', ''),
            ('threads', threads, 'The threads', 'A sketch. Widths are not measured times.'),
            ('startup', startup_fig, 'The start, in order', ''),
            ('checklist', checklist, 'The state machine', ''),
            ('race', race, 'The narrow window', 'From the code as the notes print it. Not seen on a robot.'),
            ('stations', stations, 'One cycle', ''),
            ('lead', lead, 'What the lead limit sees', 'An example, not flight data.'),
            ('recovery', recovery, 'W12, layer by layer', 'As reported by the notes.'))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
