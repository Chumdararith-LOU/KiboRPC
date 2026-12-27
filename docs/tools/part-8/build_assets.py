"""Draw every figure and HTML card for Part 8. All numbers come from one place."""
import math, sys
from html import escape
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shove_model as M

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/part-8', S / 'visuals/part-8'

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
    return f'<img class="p8-diagram" src="../_static/images/part-8/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="p8-title">{title}</div>' if title else ''
    foot = f'<p class="p8-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="p8-card">{head}{inner}{foot}</div>\n')
def figure(name, title, caption):
    card(name, img(name), title, caption)

def photo(name, file, title, alt, caption, limit=None):
    style = f' style="max-width:{limit}px"' if limit else ''
    card(name, f'<img class="p8-photo" src="../_static/images/part-8/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="p8-flow">' + '<span class="p8-arrow">↓</span>'.join(f'<div class="p8-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="p8-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')




# ---------------------------------------------------------------- figures
def box(out, x, y, w, h, lines_, colour, size=12):
    out += [rect(x, y, w, h, colour, op=.13), rect(x, y, w, h, stroke=colour)]
    y0 = y + h / 2 - (len(lines_) - 1) * 7.5 + 4
    for i, s in enumerate(lines_):
        out.append(text(x + w / 2, y0 + 15 * i, s, size=size if i == 0 else 10, anchor='middle', weight=600 if i == 0 else 400))

def down(out, x, y1, y2, c=GREY):
    out.append(arrow(x, y1, x, y2, c, 2))

# ---------------------------------------------------------------- figures
def box(out, x, y, w, h, lines_, colour, size=12):
    out += [rect(x, y, w, h, colour, op=.13), rect(x, y, w, h, stroke=colour)]
    y0 = y + h / 2 - (len(lines_) - 1) * 7.5 + 4
    for i, s in enumerate(lines_):
        out.append(text(x + w / 2, y0 + 15 * i, s, size=size if i == 0 else 10, anchor='middle', weight=600 if i == 0 else 400))

def down(out, x, y1, y2, c=GREY):
    out.append(arrow(x, y1, x, y2, c, 2))

def stack(name, title, alt, steps, height_each=38, gap=10):
    out = []
    for i, (a, b_, c) in enumerate(steps):
        y = 6 + (height_each + gap) * i
        box(out, 20, y, 300, height_each, [a, b_], c)
        if i < len(steps) - 1:
            down(out, 170, y + height_each, y + height_each + gap)
    svg(name, 340, 6 + (height_each + gap) * len(steps), title, alt, out)

def layers():
    stack('layers', 'Three layers of defence',
          'Three boxes in order of time. Headroom in the plan before the clock starts, limits and shaping every 20 milliseconds, and recovery only after a failure.',
          (('1. Plan-time headroom', 'before the clock: PLAN_LOAD 0.8', GREEN),
           ('2. Run-time limits', 'every 20 ms: LOAD_MAX 0.95, braking', BLUE),
           ('3. Recovery', 'after a failure: brake, re-fly, hand back', ORANGE)), 44, 16)

def polar():
    out = []
    k = 420                                     # pixels per newton
    def curve(cx, cy, vec):
        pts = []
        for i in range(361):
            t = math.radians(i)
            r = k * 0.95 * M.force_capacity(vec(t))
            pts.append(f'{cx + r * math.cos(t):.1f},{cy - r * math.sin(t):.1f}')
        return f'<polygon points="{" ".join(pts)}" fill="{BLUE}" fill-opacity=".16" stroke="{BLUE}" stroke-width="2"/>'
    for cx, label, up, vec in ((88, 'seen from above', 'side (y)', lambda t: (math.cos(t), math.sin(t), 0)),
                               (254, 'seen from the side', 'up (z)', lambda t: (math.cos(t), 0, math.sin(t)))):
        cy = 108
        out += [circle(cx, cy, k * M.PEAK, stroke=RED, dash='5 4'), curve(cx, cy, vec),
                line(cx - 80, cy, cx + 80, cy, GREY, .8), line(cx, cy - 80, cx, cy + 80, GREY, .8),
                text(cx, 16, label, size=11, anchor='middle', weight=600),
                text(cx + 4, 32, up, size=10), text(cx + 80, cy + 16, 'nose', size=10, anchor='end')]
    out += [line(14, 206, 34, 206, BLUE, 3), text(40, 210, 'fans at 95%', size=11),
            line(150, 206, 170, 206, RED, 2, '5 4'), text(176, 210, 'peak pulse, 0.142 N', size=11),
            text(170, 230, 'Only near the nose and tail does blue reach red.', size=11, anchor='middle')]
    svg('polar', 340, 238, 'Fan push by direction against the peak pulse',
        'Two polar plots from JAXA fan matrices. The blue fan capacity stays inside the dashed pulse circle except in a narrow range toward the nose and the tail.', out)

def excursion():
    out = [text(12, 16, 'A 16 s pulse of 0.14 N, from rest', size=12, weight=600)]
    X = lambda d: 78 + 248 * d / 3.0
    for i, (name, d) in enumerate((('up (z)', 'z'), ('side (y)', 'y'), ('nose', 'nose'))):
        during, _, after, total = M.excursion(0.14, 16, d)
        y = 36 + 34 * i
        out += [text(12, y + 13, name, size=11), rect(78, y, 248, 18, GREY, op=.1)]
        if total:
            out += [rect(78, y, X(during) - 78, 18, BLUE), rect(X(during), y, X(total) - X(during), 18, ORANGE),
                    text(X(total) + 4, y + 13, f'{total:.2f}', size=10) if total < 2.7 else text(X(total) - 4, y + 13, f'{total:.2f} m', size=10, anchor='end', c='#fff')]
        else:
            out.append(text(84, y + 13, 'holds: 0 m', size=10))
    out += [line(X(2), 28, X(2), 138, RED, 2.5), text(X(2), 152, '2 m abort', c=RED, size=11, anchor='middle'),
            rect(14, 164, 10, 10, BLUE), text(29, 173, 'during the pulse', size=10),
            rect(150, 164, 10, 10, ORANGE), text(165, 173, 'braking afterwards', size=10)]
    svg('excursion', 340, 182, 'Sideways, the slide after the pulse crosses the abort line',
        'Bars for three directions. Up and down totals 1.16 metres. Sideways is 1.81 metres during the pulse plus 0.87 braking, 2.67 in all, past the 2 metre abort. The nose holds.', out)

def caps():
    out = [text(12, 16, 'Share of the busiest fan', size=12, weight=600)]
    for i, (name, v, c) in enumerate((('start: push', .6, GREY), ('start: turn', .35, GREY), ('one part of a leg', .8, GREEN),
                                      ('PLAN_LOAD (joint)', .8, GREEN), ('turn share at run', .57, ORANGE), ('LOAD_MAX', .95, RED))):
        y = 30 + 28 * i
        out += [text(12, y + 12, name, size=10), rect(120, y, 180, 16, GREY, op=.12), rect(120, y, 180 * v, 16, c),
                text(304, y + 12, f'{v:g}', size=10)]
    out += [line(120 + 180 * .8, 26, 120 + 180 * .8, 196, GREEN, 1.2, '4 3'),
            text(12, 214, 'Between 0.80 and 0.95 is room to correct.', size=11)]
    svg('caps', 340, 222, 'The ladder of limits',
        'Bars for each limit: seed push 0.6, seed turn 0.35, part ceiling 0.8, joint plan load 0.8, turn share 0.57 and the run-time maximum 0.95.', out)

def forensics():
    stack('forensics', 'Five steps that found the gravity module',
          'Five boxes in order: disprove the cheap idea with a count, find the adversary in the logs, model it, let the model fail, and replay a real failure before fixing it.',
          (('1. Kill the cheap idea', 'count who publishes', GREY),
           ('2. Find it in the logs', 'gravity set every second', GREY),
           ('3. Model it', 'one axis at first', BLUE),
           ('4. Let the model fail', 'W10: three axes and a wall', ORANGE),
           ('5. Replay, then fix', '61° in the twin, 60° on the web', GREEN)))

def suspects():
    out = [text(12, 16, 'Who can make 0.75 rad/s of spin?', size=12, weight=600)]
    for i, (name, why, ok) in enumerate((('gravity module', 'no torque at all', False), ('our fans, as logged', '0.2 to 1.1 mN·m', False),
                                         ('our fans at full', '3 to 8 mN·m', False), ('JAXA’s controller', 'silent in the probe', False),
                                         ('airflow', 'about 0.14 mN·m', False), ('a knock on the wall', 'up to 1.19 rad/s', True))):
        y = 28 + 30 * i
        c = GREEN if ok else RED
        out += [rect(12, y, 316, 24, c, op=.12), text(20, y + 16, ('✓ ' if ok else '✗ ') + name, size=11, weight=600),
                text(320, y + 16, why, size=10, anchor='end')]
    svg('suspects', 340, 212, 'Only contact can explain the spin',
        'Six suspects. Gravity, the fans at logged and full strength, the JAXA controller and airflow are ruled out. A knock on the wall remains.', out)

def ladder():
    out = []
    box(out, 60, 6, 220, 34, ['a fan leg fails'], RED)
    down(out, 170, 40, 52)
    box(out, 60, 52, 220, 40, ['can retry, budget left?', 'recoveries < 3'], BLUE)
    down(out, 90, 92, 116, GREEN)
    down(out, 250, 92, 176, ORANGE)
    out += [text(96, 108, 'yes', size=10), text(256, 108, 'no', size=10)]
    box(out, 12, 116, 156, 40, ['brake_to_rest', 'up to 12 s'], GREEN, 11)
    down(out, 90, 156, 224, GREEN)
    out += [arrow(150, 156, 196, 176, ORANGE, 2), text(178, 160, 'brake failed', size=10)]
    box(out, 12, 224, 156, 40, ['fly the leg again', 'keeps fan mode'], GREEN, 11)
    box(out, 180, 176, 148, 40, ['brake_and_release', 'up to 12 s'], ORANGE, 11)
    down(out, 254, 216, 224, ORANGE)
    box(out, 180, 224, 148, 40, ['JAXA flies', 'the rest'], ORANGE, 11)
    svg('ladder', 340, 272, 'The recovery ladder',
        'A failed leg is retried after a gentle brake if the fault allows and budget is left. Otherwise, or if that brake fails, the robot is braked and handed to JAXA.', out)

def flythrough():
    out = [text(12, 16, 'Score under recorded gravity', size=12, weight=600)]
    for i, (level, a, b_) in enumerate((('Normal', 157.9, 159.0), ('Hard', 175.9, 172.7), ('Very hard', 187.6, 185.6))):
        y = 30 + 48 * i
        out.append(text(12, y + 22, level, size=11))
        for j, (v, c) in enumerate(((a, BLUE), (b_, ORANGE))):
            out += [rect(78, y + 18 * j, 1.15 * v, 15, c), text(82 + 1.15 * v, y + 12 + 18 * j, f'{v:.1f}', size=10)]
    out += [rect(78, 180, 10, 10, BLUE), text(93, 189, 'v2.6', size=10), rect(150, 180, 10, 10, ORANGE), text(165, 189, 'fly-through', size=10),
            text(12, 210, 'Bars start at zero, so small gaps look small.', size=10)]
    svg('flythrough', 340, 218, 'In disturbed air the fly-through loses its lead',
        'Paired bars per level. Version 2.6 scores 157.9, 175.9 and 187.6. The fly-through scores 159.0, 172.7 and 185.6, lower on Hard and Very hard.', out)

# ---------------------------------------------------------------- cards
ICONS = {
    'shover': '<path d="M3 12h11M10 7l5 5-5 5M19 4v16"/>',
    'arm': '<path d="M4 18h16M6 18l4-9 4 3 3-6M14 4l3 2-2 3"/>',
    'cushion': '<path d="M5 7q7-3 14 0-2 5 0 10-7 3-14 0 2-5 0-10z"/>',
    'detective': '<circle cx="10" cy="10" r="6"/><path d="M15 15l6 6"/>',
    'net': '<path d="M3 8q9 14 18 0M3 8h18M7 8v7M12 8v9M17 8v7"/>',
    'accountant': '<path d="M12 4v16M5 7h14M5 7l-3 6h6zM19 7l-3 6h6zM8 20h8"/>'}

def cards():
    photo('photo-vents', 'int-ball2-vents.jpg', 'The robot that gets shoved',
          'A photograph of an Int-Ball2 robot seen from one side, showing a round white vented cap, a port marked COM OUT and dark round openings.',
          'An Int-Ball2: a vented cap and a port marked COM_OUT. A surface picture from '
          '<a href="https://github.com/jaxa/int-ball2_simulator">JAXA’s public Int-Ball2 simulator</a> (Apache 2.0), cropped. No date is given.', limit=420)
    people = (('shover', '1. The Shover', 'The gravity module: moves the floor.'),
              ('arm', '2. The Arm Wrestler', 'Physics: who is stronger, and for how long.'),
              ('cushion', '3. The Cushion', 'Headroom: never plan at the limit.'),
              ('detective', '4. The Detective', 'Logs and replays: measure first.'),
              ('net', '5. The Safety Net', 'Recovery: fail cheaply.'),
              ('accountant', '6. The Accountant', 'Is the fix worth its price?'))
    card('characters', '<hr>'.join(f'<div class="p8-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    rules = ('List the enemy before the defence.', 'Kill the cheap idea with a count.', 'Ask what physics allows.',
             'Leave room in the plan.', 'Test each margin on both sides.', 'Price a fix against the expected loss.',
             'Retry what can be retried.', 'Give every wait an end.', 'Replay the failure before you fix it.',
             'Record the settings and the checks.', 'Not every loophole is for using.')
    card('playbook', '<ol class="p8-rules">' + ''.join(f'<li>{r}</li>' for r in rules) + '</ol>', 'Eleven rules')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('layers', layers, 'Three layers', ''),
            ('polar', polar, 'Who is stronger', 'Computed from JAXA’s public fan matrices.'),
            ('excursion', excursion, 'Drift plus slide', 'Best case for a 95% cap. No walls, delay or baseline.'),
            ('caps', caps, 'The ladder of limits', ''),
            ('forensics', forensics, 'Five steps', ''),
            ('suspects', suspects, 'The line-up', 'Values from the notes.'),
            ('ladder', ladder, 'The recovery ladder', ''),
            ('flythrough', flythrough, 'Calm is not the test', 'Scores as reported. The runs may not share all settings.'))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
