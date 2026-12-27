"""Generate the Module 6.1 SVG figures. Phone-first: 480 units wide, text never below 15."""
from pathlib import Path
from html import escape
import math, textwrap

D = Path(__file__).resolve().parents[1] / 'docs/source/_static/images/module-6.1'
B, R, G, O, I, M, L, P = '#3569d4', '#c34b45', '#278753', '#bd761d', '#192636', '#556575', '#d6dfe8', '#dce9fb'
W = 480
import json
FC = json.loads((Path(__file__).resolve().parents[1] / 'reference/fan-capacity.json').read_text())

def txt(x, y, s, size=15, c=I, w=400, a='start'):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" '
            f'font-weight="{w}" fill="{c}" text-anchor="{a}">{escape(str(s))}</text>')
def rect(x, y, w, h, fill='#fff', stroke=L, r=8, sw=1.5):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(d, c=M, w=2.5, dash=False, arrow=False, fill='none'):
    extra = (' stroke-dasharray="6 5"' if dash else '') + (f' marker-end="url(#a{c[1:]})"' if arrow else '')
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}"{extra}/>'
def line(x1, y1, x2, y2, c=M, w=2.5, dash=False, arrow=False):
    return path(f'M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}', c, w, dash, arrow)
def circ(x, y, r, fill=P, stroke=B, w=2.5, dash=False):
    d = ' stroke-dasharray="6 5"' if dash else ''
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"{d}/>'

def fig(name, title, h, body, caption):
    tl = textwrap.wrap(title, 36)
    top = 18 + 26 * len(tl)
    cl = textwrap.wrap(caption, 48)
    total = top + h + 21 * len(cl) + 18
    defs = ''.join(f'<marker id="a{c[1:]}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
                   f'<path d="M0 0L10 5L0 10Z" fill="{c}"/></marker>' for c in (B, R, G, O, M, I))
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{total}" viewBox="0 0 {W} {total}" role="img">'
           f'<title>{escape(title)}</title><defs>{defs}</defs>' + rect(1, 1, W - 2, total - 2, '#f8fafc', '#cbd5e1', 14))
    out += ''.join(txt(18, 34 + 26 * i, s, 20, I, 700) for i, s in enumerate(tl))
    out += f'<g transform="translate(0 {top})">{body}</g>'
    out += ''.join(txt(18, top + h + 20 + 21 * i, s, 15, M) for i, s in enumerate(cl))
    (D / f'{name}.svg').write_text(out + '</svg>')

def bars(rows, maximum, limit=None, limit_label='', unit_w=330):
    """rows = (label, value, shown value, colour). Label sits above its bar."""
    out, x0 = '', 18
    for i, (label, val, show, c) in enumerate(rows):
        y = 22 + i * 58
        out += txt(x0, y, label, 15, I, 600) + rect(x0, y + 9, unit_w, 22, '#e6edf5', '#e6edf5', 4)
        out += rect(x0, y + 9, max(3, unit_w * val / maximum), 22, c, c, 4) + txt(x0 + unit_w + 10, y + 26, show, 15, I, 700)
    h = 22 + len(rows) * 58
    if limit is not None:
        x = x0 + unit_w * limit / maximum
        out += line(x, 26, x, h - 18, R, 2.5, True) + txt(x, h + 2, limit_label, 15, R, 700, 'middle')
        h += 10
    return out, h

def cards(items, h=84):
    """Stacked cards joined by arrows: (heading, text, colour)."""
    out = ''
    for i, (head, body, c) in enumerate(items):
        y = i * (h + 24)
        out += rect(30, y, 420, h, '#fff', c, 10, 2) + txt(240, y + 26, head, 17, c, 700, 'middle')
        out += ''.join(txt(240, y + 50 + 20 * j, s, 15, I, 400, 'middle') for j, s in enumerate(textwrap.wrap(body, 43)))
        if i < len(items) - 1:
            out += line(240, y + h + 2, 240, y + h + 20, M, 2.5, False, True)
    return out, len(items) * (h + 24) - 24

def bot(x, y, r=20):
    return circ(x, y, r) + rect(x + r - 4, y - 7, 11, 14, '#30445f', '#30445f', 3)


def stacked(y, parts, scale, x0=18, h=34):
    """parts = (seconds, colour, inside label). One bar on a shared scale."""
    out, x = '', x0
    for v, c, lab in parts:
        w = v * scale
        out += rect(x, y, w, h, c, '#fff', 3, 1)
        if lab and w > len(lab) * 9 + 8:
            out += txt(x + w / 2, y + h / 2 + 5, lab, 15, '#fff', 700, 'middle')
        x += w
    return out
def legend(items, y):
    return ''.join(rect(20, y + 26 * i - 13, 14, 14, c, c, 3) + txt(44, y + 26 * i, s, 15, I) for i, (s, c) in enumerate(items))

def over_the_limit():
    b, h = bars([('Flown: 9 of 12 stops (W5 run)', 280.4, '280 s', G), ('Estimate: all stops, stock', 368, '368 s', R)], 400, 300, '300 s limit', 370)
    fig('over-the-limit', 'All stops do not fit in 300 s', h, b, 'Very Hard course. Both figures are reported by the lesson notes.')

def two_styles():
    b = txt(18, 20, 'Forklift: one job at a time', 17, B, 700) + stacked(32, [(150, B, 'drive'), (30, M, ''), (80, O, 'turn'), (100, '#94a3b8', 'wait')], 1)
    b += txt(18, 102, 'Helicopter: jobs overlap', 17, G, 700) + stacked(114, [(170, G, 'fly'), (40, '#94a3b8', '')], 1) + stacked(150, [(80, O, 'turn')], 1)
    b += line(378, 26, 378, 70, B, 2, True) + line(228, 110, 228, 190, G, 2, True) + txt(236, 172, 'done sooner', 15, G, 700)
    fig('two-styles', 'Overlapping jobs finish sooner', 196, b, 'A picture of the idea. Lengths are not to scale.')

def still_stops():
    b = line(40, 160, 450, 160, M, 2) + line(40, 160, 40, 20, M, 2) + txt(48, 26, 'speed', 15, M)
    b += path('M40 160L120 55L300 55L380 160', G, 3.5)
    b += rect(380, 120, 56, 40, '#fdf0d8', O, 4) + txt(408, 108, 'settle', 15, O, 700, 'middle')
    b += txt(40, 186, 'at rest', 15, I) + txt(380, 186, 'at rest', 15, I, 400, 'middle') + txt(210, 45, 'cruise', 15, G, 700, 'middle')
    fig('still-stops', 'The new leg still starts and ends still', 196, b, 'The shape of one rest-to-rest leg, followed by the settle time.')

def stock_settings():
    b, h = cards([('Use 40% of the push', 'whatever the fans can give in the travel direction', B), ('Move first', 'the planned turn starts when the move ends', B), ('Then turn', 'at no more than 25 degrees per second', B), ('Then hold', '3.0 s before reporting success', O)])
    fig('stock-settings', 'What JAXA’s code tells the robot to do', h, b, 'From ctl.yaml and pos_att_profiler.cpp in the public simulator.')

def setting_or_physics():
    cap = FC['axis_N']['x']
    b, h = bars([('Fans, best direction', cap, f'{cap:.3f} N', G), ('Stock setting, same direction', .4 * cap, f'{.4 * cap:.3f} N', B)], cap, unit_w=320)
    fig('setting-or-physics', 'The stock limit is a chosen share', h, b, 'Force along the robot’s x axis. Software picks the 40%.')

def stock_speed():
    X = lambda t: 48 + t * 11; Y = lambda v: 190 - v * 800
    half = math.sqrt(3 / .01)
    b = line(48, 190, 456, 190, M, 2) + line(48, 190, 48, 16, M, 2) + txt(56, 24, 'speed (m/s)', 15, M)
    b += line(48, Y(.2), 456, Y(.2), R, 2, True) + txt(456, Y(.2) - 8, 'cap 0.20', 15, R, 700, 'end')
    b += path(f'M{X(0)} {Y(0)}L{X(half):.1f} {Y(.01 * half):.1f}L{X(2 * half):.1f} {Y(0)}', B, 3.5)
    b += txt(X(half) + 22, Y(.01 * half) + 16, f'peak {.01 * half:.3f}', 15, B, 700)
    b += txt(48, 212, '0 s', 15, M) + txt(X(2 * half), 212, f'{2 * half:.2f} s', 15, M, 400, 'middle')
    fig('stock-speed', '3 m stock move: never reaches the cap', 220, b, 'Speed up for half the time, brake for the other half.')

S = 9.6   # pixels per second on the two leg timelines
def stock_timeline():
    b = stacked(10, [(34.64, B, 'move 34.64'), (1.7, M, ''), (6.02, O, 'turn'), (3.0, '#94a3b8', '')], S)
    b += legend([('move 34.64 s', B), ('gap 1.70 s', M), ('turn 6.02 s', O), ('hold 3.00 s', '#94a3b8')], 74)
    b += txt(456, 176, 'total 45.37 s', 17, I, 700, 'end')
    fig('stock-timeline', 'Stock leg: four waits in a row', 186, b, '3 m and 90°, one after another.')

def new_timeline():
    b = stacked(10, [(19.35, G, 'move 19.35'), (1.6, '#94a3b8', '')], S) + stacked(50, [(4.14, O, '')], S) + txt(66, 74, 'turn 4.14 s', 15, O, 700)
    b += legend([('move 19.35 s', G), ('turn 4.14 s, hidden inside it', O), ('settle 1.60 s', '#94a3b8')], 118)
    b += txt(456, 196, 'total 20.95 s', 17, I, 700, 'end')
    fig('new-timeline', 'New leg: the turn rides along', 206, b, '3 m and 90° with the notes’ best-case values.')

def leg_totals():
    b, h = bars([('Stock controller', 45.37, '45.37 s', B), ('New, notes’ values', 20.95, '20.95 s', G)], 45.37, unit_w=350)
    fig('leg-totals', 'On paper the leg is more than halved', h, b, '3 m and 90°. A calculation, not a measured flight.')

def capacity_map():
    cx, cy, k = 240, 170, 800
    ring = FC['xy_ring_N']
    pts = ' '.join(f'{"M" if i == 0 else "L"}{cx + k * v * math.cos(math.radians(3 * i)):.1f} {cy - k * v * math.sin(math.radians(3 * i)):.1f}' for i, v in enumerate(ring))
    b = circ(cx, cy, k * FC['need_N'], 'none', R, 2.5, True) + path(pts + 'Z', B, 3, fill=P) + circ(cx, cy, 4, I, I)
    b += line(cx, cy, cx + 176, cy, M, 1.5, False, True) + txt(456, cy + 24, 'x', 15, M, 400, 'end') + line(cx, cy, cx, cy - 140, M, 1.5, False, True) + txt(cx + 10, cy - 132, 'y', 15, M)
    b += line(22, 330, 58, 330, B, 4) + txt(68, 335, 'most the fans can push that way', 15, I)
    b += line(22, 356, 58, 356, R, 3, True) + txt(68, 361, f'{FC["need_N"]:.3f} N, needed for 0.034 m/s²', 15, I)
    fig('capacity-map', 'Push strength depends on direction', 372, b, 'A flat slice through the robot’s x–y plane, calculated from JAXA’s fan layout.')

def capacity_need():
    b, h = bars([('Best direction', FC['max_N'], f'{FC["max_N"]:.3f} N', G), ('Middle direction', FC['median_N'], f'{FC["median_N"]:.3f} N', O), ('Weakest direction', FC['min_N'], f'{FC["min_N"]:.3f} N', R)], FC['max_N'], FC['need_N'], f'need {FC["need_N"]:.3f} N', 330)
    fig('capacity-need', 'Most directions cannot give 0.109 N', h, b, 'Full fan power, no twisting. Upper limits from this lesson’s calculation.')

def T(d, a, v):
    return 2 * math.sqrt(d / a) if d <= v * v / a else d / v + v / a

def leg_by_accel():
    rows = []
    for lab, a, c in (('Notes’ value, 0.034', .034, G), ('80% of middle direction', .8 * FC['median_N'] / FC['mass_kg'], O), ('80% of weakest', .8 * FC['min_N'] / FC['mass_kg'], R)):
        t = T(3, a, .25) + 1.6
        rows.append((lab, t, f'{t:.1f} s', c))
    rows.append(('Logged v2.0 leg (167° turn)', 29.7, '29.7 s', M))
    b, h = bars(rows, 30, unit_w=350)
    fig('leg-by-accel', 'The same 3 m leg at different pushes', h, b, 'First three: model with v = 0.25 m/s. Last: reported in Module 5.1.')

def sum_or_max():
    b = txt(18, 20, 'Sum: move, then turn', 17, B, 700) + stacked(32, [(250, B, 'move'), (110, O, 'turn')], 1) + txt(398, 55, 'A + B', 17, B, 700)
    b += txt(18, 106, 'Maximum: both together', 17, G, 700) + stacked(118, [(250, G, 'move')], 1) + stacked(154, [(110, O, 'turn')], 1) + txt(398, 160, 'max', 17, G, 700)
    fig('sum-or-max', 'A sum becomes a maximum', 194, b, 'The settle time is added after either one.')

def turn_wins():
    b = txt(18, 20, 'Long leg: the move decides', 17, G, 700) + stacked(32, [(300, G, 'move')], 1) + stacked(68, [(90, O, 'turn')], 1)
    b += txt(18, 138, 'Tiny hop: the turn decides', 17, O, 700) + stacked(150, [(80, G, 'move')], 1) + stacked(186, [(190, O, 'turn')], 1)
    fig('turn-wins', 'The longer job sets the time', 228, b, 'Below about 0.15 m, a 90° turn outlasts the move at the notes’ values.')

def shared_fans():
    b, h = cards([('Push request', 'force to move the robot', B), ('Twist request', 'torque to turn it', O), ('Same eight fans', 'if any fan would exceed its limit, slow the plan', R)])
    fig('shared-fans', 'Both requests draw on the same fans', h, b, 'The idea of balancing. The real _balance() code was not supplied.')

def waterfall(name, title, rows, total_label, caption):
    total = sum(v for _, v, _ in rows)
    out, x = '', 18
    for i, (lab, v, c) in enumerate(rows):
        y, w = 22 + i * 56, 440 * v / total
        out += txt(18, y, f'{lab}: {v:.2f} s', 15, I, 600) + rect(x, y + 9, w, 20, c, c, 3)
        x += w
    out += txt(456, 30 + len(rows) * 56, total_label, 17, I, 700, 'end')
    fig(name, title, 42 + len(rows) * 56, out, caption)

def savings_split():
    waterfall('savings-split', 'Where the 24.41 s come from', [('Higher acceleration', 13.76, G), ('Higher speed cap', 1.53, '#3a9d6a'), ('No separate turn', 6.02, O), ('No gap', 1.70, M), ('Shorter settle', 1.40, B)], 'total 24.41 s', '3 m and 90°, changes applied in this order.')

def logged_split():
    waterfall('logged-split', 'The logged leg saved 17.04 s', [('Higher acceleration', 6.54, G), ('Turn overlapped', 9.10, O), ('Shorter settle', 1.40, B)], 'total 17.04 s', '3 m and 167°: 46.74 s modelled stock against a logged 29.7 s (Module 5.1).')

def braking_bars():
    b, h = bars([('Stock: 0.20 m/s, 0.010', 2.0, '2.00 m', B), ('New, logged push 0.0152', .0625 / .0304, f'{.0625 / .0304:.2f} m', O), ('New, notes’ 0.034', .0625 / .068, f'{.0625 / .068:.2f} m', G)], 2.2, unit_w=350)
    fig('braking-bars', 'Braking distance from top speed', h, b, 'v² / 2a, with no disturbance and no reaction delay.')

def braking_curves():
    X = lambda d: 48 + d * 190; Y = lambda v: 200 - v * 680
    b = line(48, 200, 456, 200, M, 2) + line(48, 200, 48, 16, M, 2) + txt(456, 30, 'speed (m/s), by distance', 15, M, 400, 'end')
    for v0, a, c, lab in ((.20, .010, B, 'stock'), (.25, .034, G, 'new')):
        d_end = v0 * v0 / (2 * a)
        pts = ' '.join(f'{"M" if i == 0 else "L"}{X(d_end * i / 60):.1f} {Y(math.sqrt(max(0, v0 * v0 - 2 * a * d_end * i / 60))):.1f}' for i in range(61))
        b += path(pts, c, 3.5) + txt(X(d_end), 222, f'{d_end:.2f} m', 15, c, 700, 'middle')
    b += txt(70, Y(.25) + 2, 'new: 0.25', 15, G, 700) + txt(X(1.35), Y(.155) - 12, 'stock: 0.20', 15, B, 700) + txt(456, 246, 'distance to stop', 15, M, 400, 'end')
    fig('braking-curves', 'Faster, yet it can stop sooner', 252, b, 'This needs the full 0.034 m/s² in the braking direction.')

def twelve_legs():
    b = ''
    for i in range(12):
        x, y = 50 + (i % 6) * 76, 36 + (i // 6) * 84
        goal = i == 11
        b += circ(x, y, 20, '#eef7f1' if goal else P, G if goal else B) + txt(x, y + 6, 'G' if goal else i + 1, 17, I, 700, 'middle')
    b += txt(240, 180, '11 checkpoints + 1 goal = 12 legs', 17, I, 700, 'middle')
    fig('twelve-legs', 'Very Hard is 12 legs, not 13', 190, b, 'Module 5.2 counts 11 ordinary checkpoints on Very Hard.')

def savings_mismatch():
    b, h = bars([('12 legs × 15 s', 180, '180 s', O), ('12 legs × 20 s', 240, '240 s', O), ('368 s − 205 s', 163, '163 s', R)], 250, unit_w=350)
    fig('savings-mismatch', 'The claimed saving is too large', h, b, 'Even the low end exceeds the gap between the two totals.')

def takeover():
    b, h = cards([('1. Learn the sensor bias', 'while the robot is still docked', M), ('2. Ask for STAND_BY', 'goal type 0 to the stock controller', B), ('3. Wait for confirmation', '0.5 s of STAND_BY status, with retries', O), ('4. Command the fans', 'our 50 Hz wrench messages', G)])
    fig('takeover', 'One commander at a time', h, b, 'Steps as described in the notes. The full engage() was not supplied.')

def one_zero_wrench():
    b = line(24, 80, 456, 80, M, 2)
    for x in (40, 66, 92, 118):
        b += line(x, 80, x, 34, B, 6)
    b += txt(24, 22, 'stock is flying', 15, B, 700) + line(150, 20, 150, 110, R, 2.5, True) + txt(150, 130, 'STAND_BY', 15, R, 700, 'middle')
    b += circ(186, 80, 8, '#fff', O, 3) + txt(186, 58, 'one zero', 15, O, 700, 'middle') + txt(340, 68, 'then silence', 17, I, 700, 'middle')
    fig('one-zero-wrench', 'Stand by means one zero, then quiet', 140, b, 'The behaviour in JAXA’s public ctl.cpp.')

def watch_loop():
    b, h = cards([('Is status STAND_BY?', 'if yes, do nothing', G), ('Has 0.5 s passed?', 'if not, wait for a later tick', O), ('Count the attempt', 'too many: raise FanAbort', R), ('Send STAND_BY again', 'and remember when it was sent', B)])
    fig('watch-loop', 'What the watchdog should do', h, b, 'The last line, remembering the time, is missing from the excerpt.')

def watchdog_bug():
    b = txt(18, 20, 'As shown: every tick', 17, R, 700)
    for i in range(6):
        b += line(40 + i * 14, 70, 40 + i * 14, 34, R, 6)
    b += txt(140, 60, 'abort after 0.1 s', 15, R, 700) + line(24, 70, 456, 70, M, 2)
    b += txt(18, 112, 'With the line: every 0.5 s', 17, G, 700) + line(24, 162, 456, 162, M, 2) + line(40, 162, 40, 126, G, 6)
    b += circ(280, 144, 9, '#eef7f1', G, 3) + txt(280, 188, 'STAND_BY confirmed', 15, G, 700, 'middle')
    fig('watchdog-bug', 'One missing line breaks the rate limit', 198, b, 'Assumes 50 Hz calls, a limit of 5 and confirmation in 0.3 s.')

def thread_error():
    b = txt(100, 20, 'Watch thread', 17, O, 700, 'middle') + txt(360, 20, 'Mission thread', 17, B, 700, 'middle')
    b += rect(30, 36, 140, 56, '#fff', O) + txt(100, 70, 'raise FanAbort', 15, O, 700, 'middle')
    b += rect(290, 36, 140, 56, '#fff', B) + txt(360, 70, 'except FanAbort', 15, B, 700, 'middle')
    b += line(172, 64, 228, 64, R, 3, False, True) + line(232, 44, 232, 84, R, 4) + txt(240, 118, 'does not cross by itself', 17, R, 700, 'middle')
    fig('thread-error', 'An error stays in its own thread', 130, b, 'Python behaviour. A flag or queue can carry the news across.')

def abort_flow():
    b, h = cards([('FanAbort raised', 'stale data, far off path, or no settle', R), ('Recoverable, tries left?', 'yes: brake to rest, try the leg again', O), ('Otherwise', 'brake, send zeros, ask stock to hold pose', B), ('Finish with stock', 'fan mode stays off', G)])
    fig('abort-flow', 'Retry, or hand back', h, b, 'As described in the notes.')

def retry_loop():
    b = txt(18, 20, 'As shown', 17, R, 700) + ''.join(rect(18 + i * 74, 32, 66, 34, '#fbeaea', R) + txt(51 + i * 74, 54, 'try', 15, R, 700, 'middle') for i in range(5)) + txt(410, 54, '…', 20, R, 700)
    b += txt(18, 108, 'With a counter (limit 2)', 17, G, 700) + ''.join(rect(18 + i * 94, 120, 84, 34, c, G) + txt(60 + i * 94, 142, s, 15, I, 700, 'middle') for i, (s, c) in enumerate((('try', '#fff'), ('retry 1', '#fff'), ('retry 2', '#fff'), ('stock', '#eef7f1'))))
    fig('retry-loop', 'Retries need a counter that counts', 164, b, 'The limit of 2 is an example. The real value was not given.')

def not_covered():
    b = rect(18, 8, 210, 190, '#eef7f1', G) + txt(123, 36, 'Caught', 17, G, 700, 'middle') + rect(252, 8, 210, 190, '#fbeaea', R) + txt(357, 36, 'Needs a test', 17, R, 700, 'middle')
    for i, s in enumerate(('stale nav data', 'far off the path', 'no settle in 60 s')):
        b += txt(123, 72 + 34 * i, s, 15, I, 400, 'middle')
    for i, s in enumerate(('other exceptions', 'program dies', 'bad data while braking', 'wall before 2 m')):
        b += txt(357, 72 + 34 * i, s, 15, I, 400, 'middle')
    fig('not-covered', 'A safety net with edges', 206, b, 'Left: causes named in the notes. Right: cases the excerpt does not settle.')

def two_days():
    b, h = cards([('22 Nov: v1.8 on the web', '95.9 pt on Very Hard, 3 of 12 stops missed', R), ('23 Nov: local test', 'new controller flies Very Hard in 222 s', O), ('24 Nov: web run W7', 'reported as confirmation; figures not given', G)])
    fig('two-days', 'From a shortfall to a new controller', h, b, 'Reported by the lesson notes. Logs were not supplied.')

def score_check():
    b, h = cards([('Base points', '8 stops + goal at 10 each = 90', B), ('Time factor', '2 − 280.4 / 300 = 1.065', O), ('Score', '90 × 1.065 = 95.9', G)])
    fig('score-check', 'The score fits 11 stops plus goal', h, b, 'Scoring rule from Module 5.3. No bonus: stops were missed.')

def drift():
    b = line(30, 150, 450, 40, B, 3, True) + path('M30 150C150 118 250 116 450 108', R, 3.5)
    b += bot(30, 150, 14) + txt(450, 28, 'plan', 17, B, 700, 'end') + txt(450, 138, 'push only', 17, R, 700, 'end') + line(450, 50, 450, 98, O, 3, False, True) + txt(436, 80, 'error', 15, O, 700, 'end')
    fig('drift', 'Without feedback, errors pile up', 170, b, 'A sketch of the idea, not a simulation.')

FIGS = (over_the_limit, two_styles, still_stops, stock_settings, setting_or_physics, stock_speed, stock_timeline, new_timeline, leg_totals,
        capacity_map, capacity_need, leg_by_accel, sum_or_max, turn_wins, shared_fans, savings_split, logged_split, braking_bars,
        braking_curves, twelve_legs, savings_mismatch, takeover, one_zero_wrench, watch_loop, watchdog_bug, thread_error, abort_flow,
        retry_loop, not_covered, two_days, score_check, drift)

if __name__ == '__main__':
    D.mkdir(parents=True, exist_ok=True)
    for f in FIGS:
        f()
    print(len(list(D.glob('*.svg'))), 'SVGs')
