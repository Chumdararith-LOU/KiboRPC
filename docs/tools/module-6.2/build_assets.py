"""Draw every figure and HTML card for Module 6.2. All numbers come from one place."""
import json, math, sys
from html import escape
from pathlib import Path

S = Path(__file__).resolve().parents[1] / 'docs/source/_static'
IMG, VIS = S / 'images/module-6.2', S / 'visuals/module-6.2'

GREEN, ORANGE, RED, BLUE, GREY = '#16a34a', '#d97706', '#dc2626', '#2563eb', '#9ca3af'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import control_labs as m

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
    return f'<img class="m62-diagram" src="../_static/images/module-6.2/{name}.svg" alt="{escape(ALT[name])}" loading="lazy">'
def card(name, inner, title='', caption=''):
    head = f'<div class="m62-title">{title}</div>' if title else ''
    foot = f'<p class="m62-caption">{caption}</p>' if caption else ''
    (VIS / f'{name}.html').write_text(f'<div class="m62-card">{head}{inner}{foot}</div>\n')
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

def response(z, start=.10, T=10.0, dt=.001):
    x, v, out = start, 0.0, []
    for i in range(int(T / dt) + 1):
        out.append((i * dt, x))
        v += (-m.KP * x - 2 * z * m.POS_WN * v) * dt
        x += v * dt
    return out

# ---------------------------------------------------------------- figures
def spring_ask():
    k = 250 / 463
    b = [text(12, 16, 'Force the spring asks for, at rest', size=11, weight=600)]
    for i, (label, mN, c) in enumerate((('1 cm off', 46, GREEN), ('3 cm off', 139, ORANGE), ('10 cm off', 463, RED))):
        y = 30 + i * 36
        b += [text(12, y + 5, label, size=11), text(12, y + 19, f'{mN} mN', c, 11, 'start', 600), rect(72, y - 2, mN * k, 20, c)]
    for mN, c, label, ty in ((100, ORANGE, 'fans along y: 100', 146), (181, BLUE, 'fans along x: 181', 160)):
        b += [line(72 + mN * k, 24, 72 + mN * k, ty - 10, c, 2, '5 4'), text(72 + mN * k, ty, label, c, 11, 'start', 600)]
    svg('spring-ask', 340, 168, 'A spring soon asks for more than the fans have',
        'Three bars of the force a spring of stiffness 1.44 asks for: 46 millinewtons at 1 centimetre, 139 at 3 centimetres and 463 at 10 centimetres. '
        'The fans give at most 100 along y and 181 along x.', b)

def damping():
    g = Graph(10, -5, 10.5, 'time', 'cm from the mark')
    g.ticks([(s, f'{s} s') for s in (0, 2, 4, 6, 8, 10)], [(-4, '-4'), (0, '0'), (5, '5'), (10, '10')])
    for z, c, dash in ((.3, ORANGE, ''), (2.0, GREY, '6 3'), (.9, GREEN, '')):
        g.curve([(t, x * 100) for t, x in response(z)], c, 2.5, dash)
    g.key([(ORANGE, 'ζ = 0.3: wobbles past the mark', ''), (GREEN, 'ζ = 0.9: quick and calm', ''), (GREY, 'ζ = 2.0: sluggish', '6 3')])
    svg('damping', 340, 236, 'Too little braking wobbles, too much crawls',
        'Three curves of distance from the mark over 10 seconds, all starting at 10 centimetres. With damping 0.3 the robot swings past to about minus 3.7 centimetres and wobbles. '
        'With 0.9 it glides in and settles by about 4 seconds. With 2.0 it creeps in slowly.', g.b)

def rise_time():
    g = Graph(6, 0, 1.1, 'time', 'share of the way')
    g.ticks([(s, f'{s} s') for s in range(7)], [(0, '0'), (.5, '50%'), (1, '100%')])
    pts = [(t, 1 - x / .10) for t, x in response(.9, T=6)]
    t10 = next(t for t, y in pts if y >= .1); t90 = next(t for t, y in pts if y >= .9)
    for t, y in ((t10, .1), (t90, .9)):
        g.b += [line(g.X(t), 150, g.X(t), g.Y(y), BLUE, 1.5, '4 3'), circle(g.X(t), g.Y(y), 4, BLUE)]
    g.curve(pts, GREEN, 3)
    g.b += [line(g.X(t10), 118, g.X(t90), 118, BLUE, 2), text(g.X((t10 + t90) / 2), 112, f'{t90 - t10:.1f} s', BLUE, 12, 'middle', 600),
            line(g.X(t10 + 1.5), 40, g.X(t10 + 1.5), 150, RED, 1.5, '3 3'), text(g.X(t10 + 1.5), 34, '1.5 s from 10%', RED, 11, 'middle', 600)]
    g.key([(GREEN, 'ζ = 0.9, stiffness from ωn = 1.2', ''), (BLUE, 'from 10% to 90%', ''), (RED, 'where the shortcut says', '3 3')])
    svg('rise-time', 340, 236, 'The real rise takes 2.4 seconds, not 1.5',
        'A curve rising from 0 to 100 percent. It passes 10 percent and reaches 90 percent 2.4 seconds later. A dashed line 1.5 seconds after the 10 percent point shows the shortcut answer, where the curve is only about three quarters of the way.', g.b)

def vc_lid():
    g = Graph(30, 0, 21, 'error', 'correction speed, cm/s')
    g.ticks([(s, f'{s} cm') for s in (0, 9, 20, 30)], [(0, '0'), (6, '6'), (12, '12'), (20, '20')])
    es = [i / 4 for i in range(121)]
    g.curve([(e, m.KP / m.KD * e) for e in es], GREY, 2, '6 4')
    g.curve([(e, min(m.KP / m.KD * e, m.return_cap(e / 100, m.AX['y']) * 100)) for e in es], GREEN, 3)
    g.b += [circle(g.X(9), g.Y(6), 4, BLUE), text(g.X(9) - 6, g.Y(6) - 8, 'lid starts', BLUE, 11, 'end', 600)]
    g.key([(GREY, 'asked: 0.667 × error', '6 4'), (GREEN, 'allowed after the lid (along y)', '')])
    svg('vc-lid', 340, 220, 'The lid stops the chase speed from growing',
        'Correction speed against error. A dashed line rises steadily to 20 centimetres per second at 30 centimetres. The allowed speed follows it up to 9 centimetres, '
        'then stays at 6, and rises a little beyond 17.5 centimetres.', g.b)

def map_lag():
    with_map, without = m.follow(.03), m.follow(.03, use_a=False)
    end = with_map['total'] + 4
    g = Graph(end, -2.4, 2.4, 'time', 'cm behind the plan')
    g.ticks([(s, f'{s} s') for s in (0, 3, 6, 9, 12) if s <= end], [(-2, '-2'), (0, '0'), (2, '2')])
    g.curve([(t, e * 100) for t, e in without['trace'] if t <= end], ORANGE, 3)
    g.curve([(t, e * 100) for t, e in with_map['trace'] if t <= end], GREEN, 3)
    g.b += [text(g.X(1), 30, 'speeding up', size=10), text(g.X(end - 3), 30, 'braking', size=10, anchor='end')]
    g.key([(ORANGE, 'no map acceleration: 2 cm behind, then past', ''), (GREEN, 'with the map: almost zero', '')])
    svg('map-lag', 340, 220, 'Without the map the robot trails, then overshoots',
        'Distance behind a plan that speeds up at 0.03 metres per second squared, cruises and brakes. Without the plan’s acceleration the robot falls about 2 centimetres behind, '
        'catches up, and runs about 2 centimetres ahead while braking. With it the line stays near zero.', g.b)

def bucket_learn():
    out = m.learn_offset(.007, T=25)
    g = Graph(25, 0, 1.8, 'time', 'mm off the line')
    g.ticks([(s, f'{s} s') for s in (0, 5, 10, 15, 20, 25)], [(0, '0'), (.5, '0.5'), (1, '1'), (1.5, '1.5')])
    g.curve([(t, -x * 1000) for t, x in out['pd']], ORANGE, 3)
    g.curve([(t, -x * 1000) for t, x in out['pid']], GREEN, 3)
    g.key([(ORANGE, 'spring and shock: stays at 1.5 mm', ''), (GREEN, 'with the bucket (example KI = 0.3)', '')])
    svg('bucket-learn', 340, 220, 'The bucket slowly removes a steady offset',
        'Distance off the line under a steady 7 millinewton pull. Without the bucket it rises to 1.5 millimetres and stays there. With the bucket it peaks lower and falls to nearly zero by about 20 seconds.', g.b)

def windup():
    g = Graph(60, -2.2, 1.8, 'seconds after release', 'cm from the line')
    g.ticks([(s, f'{s} s') for s in (0, 10, 20, 30, 40, 50, 60)], [(-2, '-2'), (0, '0'), (1, '1')])
    for mode, c in (('pour', ORANGE), ('bucket', GREEN)):
        g.curve([(t - 30, x * 100) for t, x, _ in m.windup(mode)['trace'] if 30 <= t <= 90], c, 3)
    g.key([(ORANGE, 'lid only on what pours out', ''), (GREEN, 'lid on the bucket itself', '')])
    svg('windup', 340, 220, 'An overfilled bucket takes far longer to drain',
        'Position after being held 2 centimetres off for 30 seconds. Both robots cross the line. With the lid only on the output it stays more than 1 centimetre past for over 40 seconds. '
        'With the lid on the bucket it returns to the line within about 10 seconds.', g.b)

def knock():
    g = Graph(16, -14, 52, 'time', 'cm from the line')
    g.ticks([(s, f'{s} s') for s in (0, 4, 8, 12, 16)], [(-10, '-10'), (0, '0'), (25, '25'), (50, '50')])
    for mode, c, dash in (('none', RED, ''), ('fixed', BLUE, '6 3'), ('curve', GREEN, '')):
        g.curve([(t, x * 100) for t, x, _ in m.knock(.5, .1, mode, T=16)['trace']], c, 2.5, dash)
    g.key([(RED, 'no lid: shoots 10 cm past', ''), (BLUE, 'always 6 cm/s', '6 3'), (GREEN, 'brake curve: home first', '')])
    svg('knock', 340, 236, 'Flying home from 50 centimetres, three ways',
        'Position against time after starting 50 centimetres off the line. With no speed lid the robot shoots about 10 centimetres past. With a fixed 6 centimetres per second it arrives gently. '
        'With the brake curve it arrives gently and about a second sooner.', g.b)

def brake_curve():
    g = Graph(1.8, 0, 26, 'distance from the line', 'speed lid, cm/s')
    g.ticks([(s, f'{s:g} m') for s in (0, .5, 1, 1.5)], [(0, '0'), (6, '6'), (20, '20')])
    ds = [i / 200 for i in range(361)]
    g.curve([(d, m.KP / m.KD * d * 100) for d in ds if m.KP / m.KD * d <= .26], GREY, 2, '6 4')
    g.curve([(d, m.return_cap(d, m.AX['y']) * 100) for d in ds], GREEN, 3)
    g.b += [text(g.X(.42), 30, 'spring alone', size=11), text(g.X(.62), g.Y(10.5), 'brake here', GREEN, 11, 'start', 600)]
    g.key([(GREEN, 'brake curve along y, η = 0.4 (example)', ''), (GREY, 'what the spring asks', '6 4')])
    svg('brake-curve', 340, 220, 'The allowed speed shrinks as you get close',
        'Speed lid against distance. It is flat at 6 centimetres per second up to 17.5 centimetres, then rises in a gentle curve to 20 centimetres per second at about 1.6 metres. '
        'A dashed line for the plain spring climbs far more steeply.', g.b)

def orbit():
    g = Graph(30, -5, 5, 'time', 'cm from the line')
    g.ticks([(s, f'{s} s') for s in (0, 10, 20, 30)], [(-4, '-4'), (0, '0'), (4, '4')])
    g.curve([(t, x * 100) for t, x in m.orbit(delay=.8, T=30)['trace']], ORANGE, 2.5)
    g.curve([(t, x * 100) for t, x in m.orbit(T=30)['trace']], GREEN, 3)
    g.key([(GREEN, '10 ms lag and noise: settles', ''), (ORANGE, 'add 0.8 s delay: keeps wobbling', '')])
    svg('orbit', 340, 220, 'Ten milliseconds of lag does not make an orbit',
        'Position against time from 4 centimetres off. With a 10 millisecond lag and noise the robot returns and stays on the line. With an extra 0.8 second delay it keeps wobbling by a few centimetres.', g.b)

# ---------------------------------------------------------------- cards
PHOTOS = S / 'images/module-6.2/photos'
ICONS = {
    'map': '<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14"/>',
    'spring': '<path d="M3 12h3l2-6 3 12 3-12 3 12 2-6h2"/>',
    'shock': '<path d="M12 2v5M8 7h8v9H8zM12 16v3M9 22h6M12 19v3"/>',
    'bucket': '<path d="M5 8h14l-2 13H7zM5 8a7 5 0 0114 0"/>',
    'brake': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M19 5a10 10 0 010 14"/>',
    'loop': '<path d="M20 12a8 8 0 11-3-6M17 2v4h-4"/>',
}

def icon(n):
    return (f'<svg class="m62-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>')

def panel(head, kpi, note, cls=''):
    return (f'<div class="m62-panel"><div class="m62-caption">{head}</div><div class="m62-kpi {cls}">{kpi}</div>'
            f'<div class="m62-caption">{note}</div></div>')

def bars(rows, top, limit=None):
    out = ''
    for label, value, shown, colour in rows:
        mark = f'<span class="m62-limit" style="left:{100 * limit / top:.2f}%"></span>' if limit else ''
        out += (f'<div class="m62-barlabel"><span>{label}</span><b>{shown}</b></div><div class="m62-track">'
                f'<i style="width:{100 * value / top:.2f}%;background:{colour}"></i>{mark}</div>')
    return out

def flow(*steps):
    return '<div class="m62-flow">' + '<span class="m62-arrow">↓</span>'.join(f'<div class="m62-panel">{s}</div>' for s in steps) + '</div>'

def photo(name, file, title, alt, caption, limit=None):
    style = f' style="max-width:{limit}px"' if limit else ''
    card(name, f'<img class="m62-photo" src="../_static/images/module-6.2/photos/{file}" alt="{escape(alt)}" loading="lazy"{style}>', title, caption)

def cards():
    photo('photo-lab', 'astrobee-granite-lab.jpg', 'Where free-flyers learn to push and stop',
          'Black and white wide-angle photograph of an Astrobee robot, a cube with two dark side modules, standing in a NASA Ames laboratory '
          'built to look like the inside of the space station, with a NASA Silicon Valley banner behind it.',
          'A real photograph: NASA’s Astrobee in the granite lab at NASA Ames. It is <b>not</b> Int-Ball2, and this lesson’s code was not tested on it. '
          'The blue “0” marks a surveyed point. Date not given. From '
          '<a href="https://github.com/nasa/astrobee/blob/master/localization/sparse_mapping/images/Point2.jpg">NASA’s Astrobee repository</a> (Apache 2.0).')

    card('goal-to-force', flow('<b>Where the plan wants you</b><p class="m62-caption">and where you think you are</p>',
                               '<b>The controller</b><p class="m62-caption">runs every 20 ms</p>',
                               '<b>Three pushes, three twists</b><p class="m62-caption">shared out to eight fans</p>'),
         'From a goal to a push')

    people = (('map', '1. The Map', 'Feedforward. Pushes as the plan says.'),
              ('spring', '2. The Spring', 'P. Pulls you toward the line.'),
              ('shock', '3. The Shock Absorber', 'D. Resists the wrong speed.'),
              ('bucket', '4. The Bucket', 'I. Remembers a steady pull.'),
              ('brake', '5. The Brake Curve', 'Limits how fast you chase.'),
              ('loop', '6. The 20 ms Loop', 'Puts it all together, 50 times a second.'))
    card('characters', '<hr>'.join(f'<div class="m62-person">{icon(i)}<div><b>{n}</b><p>{t}</p></div></div>' for i, n, t in people))

    steps = (('1. Clean and predict', 'remove speed bias, look 0.1 s ahead'), ('2. Add the voices', 'map + spring + shock + bucket'),
             ('3. Do the turn', 'same idea, with angles'), ('4. Turn into forces', 'mass × acceleration, robot’s view'),
             ('5. Fit the fans', 'shrink if any fan passes 95%'), ('6. Write down what you sent', 'the predictor reads it next tick'))
    card('tick', flow(*(f'<b>{a}</b><p class="m62-caption">{b}</p>' for a, b in steps)), 'One tick of wrench()')

def main():
    IMG.mkdir(parents=True, exist_ok=True); VIS.mkdir(parents=True, exist_ok=True)
    for p in list(IMG.glob('*.svg')) + list(VIS.glob('*.html')):
        p.unlink()
    figs = (('spring-ask', spring_ask, 'Small errors fit, big ones do not', 'Dashed lines: the fans’ best pure push.'),
            ('damping', damping, 'Three kinds of braking', 'Ideal model, no fan limit.'),
            ('rise-time', rise_time, 'How long it really takes', 'Ideal model, one step from rest.'),
            ('vc-lid', vc_lid, 'A lid on the chase', 'Zero plan speed.'),
            ('map-lag', map_lag, 'What the map is worth', 'Plan: 1.5 m, top speed 0.2 m/s. No lids.'),
            ('bucket-learn', bucket_learn, 'The bucket at work', 'Model; the gain is our example.'),
            ('windup', windup, 'Where you put the lid', 'Held 2 cm off for 30 s, then freed.'),
            ('knock', knock, 'Knocked 50 cm off', 'Along y, 100 mN. Model.'),
            ('brake-curve', brake_curve, 'The brake curve', 'Never below 6, never above 20 cm/s.'),
            ('orbit', orbit, 'Can lag make an orbit?', 'One-axis model with noise. Starts 4 cm off.'))
    for name, fn, title, caption in figs:
        fn()
        figure(name, title, caption)
    cards()
    print(len(list(IMG.glob('*.svg'))), 'SVGs,', len(list(VIS.glob('*.html'))), 'cards.')

if __name__ == '__main__':
    main()
