"""Draw every figure and HTML card for Part 9. All numbers come from one place."""
import math, sys
from html import escape
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evidence_model as M

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/part-9', S / 'visuals/part-9'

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
    return f'<img class="p9-diagram" src="../_static/images/part-9/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="p9-title">{title}</div>' if title else ''
    foot = f'<p class="p9-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="p9-card">{head}{inner}{foot}</div>\n')
def figure(name, title, caption):
    card(name, img(name), title, caption)

def photo(name, file, title, alt, caption, limit=None):
    style = f' style="max-width:{limit}px"' if limit else ''
    card(name, f'<img class="p9-photo" src="../_static/images/part-9/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)


def flow(*steps):
    return '<div class="p9-flow">' + '<span class="p9-arrow">↓</span>'.join(f'<div class="p9-panel">{s}</div>' for s in steps) + '</div>'


def icon(n):
    return (f'<svg class="p9-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')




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
    stack('layers', 'Four places to test',
          'Four boxes in order of cost: rule tests in seconds, the fake world with a simple body in seconds, the fake world with physics in about half a minute, then Gazebo or the web in minutes.',
          (('1. test_offline', 'are the rules right? seconds', GREEN),
           ('2. fake world, simple body', 'does the logic survive? seconds', GREEN),
           ('3. fake world, physics', 'does the control survive? 15 to 30 s', BLUE),
           ('4. Gazebo or web', 'does it survive reality? minutes', ORANGE)), 44, 16)

def anchors():
    out = [text(12, 18, 'ib2.log: has times, few lines', size=12, weight=600), line(20, 46, 320, 46, GREY, 2),
           text(12, 138, 'localization_history: no times, many', size=12, weight=600), line(20, 108, 320, 108, GREY, 2)]
    for i in range(61):
        out.append(line(20 + 5 * i, 104, 20 + 5 * i, 112, GREY, 1))
    for k, x in enumerate((20, 95, 170, 245, 320)):
        end = k in (0, 4)
        c = BLUE if end else GREY
        out += [circle(x, 46, 5, c, c), arrow(x, 52, x, 100, c, 2.5 if end else 1.2),
                text(x, 36, f't{k + 1}', size=11, anchor='middle')]
    out += [text(20, 160, 'first', size=11, c=BLUE), text(320, 160, 'last', size=11, c=BLUE, anchor='end'),
            text(170, 160, 'only these two set the rate', size=11, anchor='middle')]
    svg('anchors', 340, 170, 'Timed points pinned into an untimed file',
        'Five timed points joined by arrows to places in a long untimed line. Only the first and the last, drawn in blue, set the rate.', out)

def stubs():
    stack('stubs', 'Four tricks, four walls',
          'Four boxes. Fake modules get past imports, fake classes get past named imports, a fake clock gets past time calls, and a run name skips the main block.',
          (('1. Fake modules', 'so "import rospy" succeeds', GREY),
           ('2. Fake classes', 'so "from x import Pose" works', GREY),
           ('3. Fake clock', 'so Time.now().to_sec() works', BLUE),
           ('4. A different run name', 'so the main block is skipped', BLUE)))

def ticks():
    out = [text(12, 18, 'The first 200 ms of a hold', size=12, weight=600)]
    X = lambda ms: 80 + 1.2 * ms
    for y, label, gap, c in ((48, 'asked', 100 / 3, GREY), (92, 'got', 40, BLUE)):
        out += [text(12, y + 4, label, size=11), line(X(0), y, X(200), y, GREY, 1)]
        k = 0
        while k * gap <= 200.001:
            out.append(circle(X(k * gap), y, 5, c, c))
            k += 1
    for ms in range(0, 201, 10):
        out.append(line(X(ms), 110, X(ms), 116, GREY, 1))
    out += [text(X(0), 130, '0', size=10, anchor='middle'), text(X(100), 130, '100', size=10, anchor='middle'),
            text(X(200), 130, '200 ms', size=10, anchor='middle'),
            text(12, 150, 'Asked every 33 ms. The world only looks every 10 ms.', size=10),
            text(12, 165, 'So a sample happens every 40 ms: 25 Hz.', size=11, weight=600)]
    svg('ticks', 340, 172, 'Asked for 30 Hz, got 25',
        'Two rows of dots over 200 milliseconds. Seven samples were asked for, but only six happen, spaced 40 milliseconds apart.', out)

def pairing():
    out = [text(12, 18, 'Same three courses, two versions', size=12, weight=600)]
    base = (60, 150, 250)
    for i, x in enumerate(base):
        y_old = (118, 70, 96)[i]
        out += [circle(x, y_old, 6, GREY, GREY), circle(x + 30, y_old - 12, 6, BLUE, BLUE),
                arrow(x + 4, y_old - 3, x + 24, y_old - 11, GREEN, 2),
                text(x + 15, 148, f'course {i + 1}', size=11, anchor='middle')]
    out += [circle(20, 170, 5, GREY, GREY), text(30, 174, 'old', size=11), circle(80, 170, 5, BLUE, BLUE), text(90, 174, 'new', size=11),
            text(12, 194, 'Courses differ a lot. Each arrow barely does.', size=11),
            text(12, 209, 'So compare the arrows, not the dots.', size=11, weight=600)]
    svg('pairing', 340, 216, 'Pairing removes the course effect',
        'For each of three courses the old and new scores are joined by a short arrow. The courses differ widely but every arrow is about the same small step up.', out)

def outputs():
    out = [text(12, 18, 'One bag, six files', size=12, weight=600)]
    for i, (name, ask) in enumerate((('publishers.txt', 'who else is talking?'), ('wrench.csv', 'what did we command?'),
                                     ('duty.csv', 'did a fan hit full?'), ('ctl_status.csv', 'did JAXA wake up?'),
                                     ('ctl_goals.csv', 'who sent a goal?'), ('rosout.txt', 'what did the world do?'))):
        y = 28 + 30 * i
        out += [rect(12, y, 316, 24, BLUE, op=.12), text(20, y + 16, name, size=11, weight=600),
                text(320, y + 16, ask, size=11, anchor='end')]
    svg('outputs', 340, 212, 'Six outputs, six questions',
        'Six rows pairing each file from the bag probe with the question it answers, from publishers to the simulator log.', out)

def noise():
    out = [text(12, 18, 'Noise against signal, mm/s²', size=12, weight=600)]
    X = lambda v: 104 + 200 * (math.log10(v) - math.log10(.3)) / (math.log10(60) - math.log10(.3))
    rows = (('A, h = 0.25 s', M.sigma_a(.25) * 1000, RED), ('B, t = 1 s', M.sigma_b(1) * 1000, ORANGE),
            ('C, h = 1 s', M.estimator_noise('C', 1) * 1000, GREEN), ('strong pulse', 44.2, BLUE), ('baseline', 3.7, BLUE))
    for i, (name, v, c) in enumerate(rows):
        y = 30 + 30 * i + (8 if i >= 3 else 0)
        out += [text(12, y + 14, name, size=11), rect(104, y, X(v) - 104, 19, c), text(X(v) + 4, y + 14, f'{v:.1f}' if v >= 1 else f'{v:.2f}', size=10)]
    out += [line(12, 122, 328, 122, GREY, .8, '4 3'), text(12, 204, 'Top three: noise. Bottom two: signals.', size=11),
            text(12, 219, 'Each step along the bar is a ratio (log scale).', size=10)]
    svg('noise', 340, 226, 'Three noise floors beside two signals',
        'On a log scale, estimator A noise is 33, B is 2.4 and C is 0.58 millimetres per second squared, beside a strong pulse of 44 and a baseline of 3.7.', out)

def pipeline():
    stack('pipeline', 'Eight steps, one failure',
          'Eight boxes in order: scoreboard, who published, fan duty, when, which way, the environment, the shape, and replay.',
          (('1. Scoreboard', 'summarize_runs: what failed?', GREY), ('2. Who published', 'publishers.txt', GREY),
           ('3. Fans', 'duty and status', GREY), ('4. When', 'accel_bursts', BLUE), ('5. Which way', 'fail_direction', BLUE),
           ('6. The world', 'rosout: gravity', BLUE), ('7. The shape', 'fail_timeline', ORANGE),
           ('8. Replay, then fix', 'dry_run with flags', GREEN)), 34, 9)

# ---------------------------------------------------------------- cards
ICONS = {
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/>',
    'court': '<path d="M14 4l6 6M11 7l6 6M15 9l-9 9M3 21h9"/>',
    'double': '<circle cx="12" cy="5" r="2.5"/><path d="M12 8v6M5 9l7 2 7-4M12 14l-5 6M12 14l6 4"/>',
    'umpire': '<path d="M12 4v16M5 7h14M5 7l-3 6h6zM19 7l-3 6h6zM8 20h8"/>',
    'box': '<path d="M4 7h16v11H4zM4 11h16M9 7V4h6v3"/>',
    'surveyor': '<path d="M12 4v4M8 21l4-13 4 13M9 17h6"/><circle cx="12" cy="4" r="1.5"/>'}

def cards():
    photo('photo-marker', 'test-marker.jpg', 'A known answer to test against',
          'A grey photograph of a printed square marker on an office wall, labelled Tag number 002, do not touch, with four small target circles around it.',
          'A printed tag used as test data for camera code. From '
          '<a href="https://github.com/nasa/astrobee">NASA’s Astrobee flight software</a> (Apache 2.0), cropped. The file name suggests 2014.', limit=420)
    people = (('clock', '1. The Clock Maker', 'Gives an undated file its times.'),
              ('court', '2. The Mock Judge', 'Rehearses with the real rules.'),
              ('double', '3. The Stunt Double', 'A fake world that takes the falls.'),
              ('umpire', '4. The Umpire', 'Says whether a change really helps.'),
              ('box', '5. The Black Box Reader', 'Finds who did what, and when.'),
              ('surveyor', '6. The Surveyor', 'Says how wrong a number can be.'))
    card('characters', '<hr>'.join(f'<div class="p9-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))
    rules = ('Test where it is cheap first.', 'Test against the real rules when you can.', 'Say what your fake world leaves out.',
             'Work out the power before the batch.', 'Pair the runs.', 'Keep every flag and every failed run.',
             'Probe the original bag.', 'State the noise beside the number.', 'Let one output remove one idea.',
             'Test the tools that judge your code.')
    card('playbook', '<ol class="p9-rules">' + ''.join(f'<li>{r}</li>' for r in rules) + '</ol>', 'Ten rules')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('layers', layers, 'Four places to test', ''),
            ('anchors', anchors, 'Borrowing a clock', ''),
            ('stubs', stubs, 'Four tricks', ''),
            ('ticks', ticks, 'The judge’s ticks', 'From the printed judge tick, with 10 ms steps.'),
            ('pairing', pairing, 'Why pair?', 'Made-up scores, to show the idea.'),
            ('outputs', outputs, 'Inside the black box', ''),
            ('noise', noise, 'Noise floors', 'For 0.85 mm of fresh noise on every line.'),
            ('pipeline', pipeline, 'From failure to fix', ''))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
