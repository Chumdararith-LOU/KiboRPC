"""Generate the Module 5.5 SVG figures. Phone-first: 480 units wide, text never below 15."""
from pathlib import Path
from html import escape
import math, textwrap

D = Path(__file__).resolve().parents[1] / 'docs/source/_static/images/module-5.5'
B, R, G, O, I, M, L, P = '#3569d4', '#c34b45', '#278753', '#bd761d', '#192636', '#556575', '#d6dfe8', '#dce9fb'
W = 480
A, V, AL, WM = .010, .20, .18, .4363          # Module 5.1 E2 refit: teaching values only

def T(d, a=A, v=V):
    return 0.0 if d <= 0 else 2 * math.sqrt(d / a) if d <= v * v / a else d / v + v / a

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

# ---------------------------------------------------------------- 1-2 zones
def center_vs_edge():
    b = ''
    for y, lab, stop, c in ((55, 'Centre target', 360, B), (165, 'Edge target', 322, G)):
        b += txt(18, y - 36, lab, 17, c, 700) + circ(360, y, 46, '#eef7f1', G, 2, True) + circ(360, y, 4, I, I)
        b += line(62, y, stop - 26, y, c, 3, False, True) + bot(40, y) + circ(stop, y, 8, c, c)
    b += txt(360, 232, 'centre', 15, I, 400, 'middle') + txt(300, 232, 'stop', 15, G, 700, 'middle') + line(300, 218, 320, 178, G, 1.5)
    fig('center-vs-edge', 'Two places the robot could stop', 240, b,
        'Dashed circle: the acceptance zone. Not to scale.')

def judge_zone():
    cx, cy, k = 240, 125, 12   # pixels per cm
    b = circ(cx, cy, 10 * k, '#eef7f1', G, 3) + circ(cx, cy, 5 * k, '#e8f0fd', B, 2.5, True) + circ(cx, cy, 4 * k, 'none', O, 2.5) + circ(cx, cy, 4, I, I)
    for i, (lab, c, dash) in enumerate((('Judge: Lv3 radius 10 cm', G, False), ('Audit: command within 5 cm', B, True), ('Command: up to 4 cm short', O, False))):
        y = 272 + 26 * i
        b += line(24, y - 5, 60, y - 5, c, 4, dash) + txt(70, y, lab, 15, I)
    fig('judge-zone', 'Three circles around one checkpoint', 334, b, 'The black dot is the exact centre.')

# ---------------------------------------------------------------- 3 time
def time_curve():
    X = lambda d: 58 + d * 100 * 18.5   # metres to px, 0..0.21 m
    Y = lambda t: 250 - t * 24
    b = line(58, 250, 456, 250, M, 2) + line(58, 250, 58, 12, M, 2)
    for cm in (0, 5, 10, 15, 20):
        b += txt(X(cm / 100), 270, cm, 15, M, 400, 'middle')
    for t in (0, 3, 6, 9):
        b += txt(48, Y(t) + 5, t, 15, M, 400, 'end') + line(58, Y(t), 456, Y(t), L, 1)
    pts = ' '.join(f'{"M" if i == 0 else "L"}{X(i / 500):.1f} {Y(T(i / 500)):.1f}' for i in range(0, 106))
    b += path(pts, B, 3.5)
    for d, c in ((.05, O), (.15, G), (.20, G)):
        b += circ(X(d), Y(T(d)), 6, c, c)
    b += txt(X(.05) + 10, Y(T(.05)) + 22, f'0→5 cm: {T(.05):.2f} s', 15, O, 700)
    b += txt(X(.175), Y(T(.15)) + 34, f'15→20 cm: {T(.2) - T(.15):.2f} s', 15, G, 700, 'middle')
    b += txt(66, 22, 'move time (s)', 15, M) + txt(456, 292, 'distance (cm)', 15, M, 400, 'end')
    fig('time-curve', 'Each extra centimetre costs less', 300, b,
        f'Rest-to-rest model, a = {A} m/s². The curve flattens as the move gets longer.')

def speed_profiles():
    X = lambda t: 58 + t * 40
    Y = lambda v: 200 - v * 3600
    b = line(58, 200, 456, 200, M, 2) + line(58, 200, 58, 12, M, 2) + txt(66, 22, 'speed (m/s)', 15, M)
    for t in (0, 3, 6, 9):
        b += txt(X(t), 222, t, 15, M, 400, 'middle')
    for d, c in ((.20, B), (.15, G)):
        t = T(d)
        b += path(f'M{X(0)} {Y(0)}L{X(t / 2):.1f} {Y(A * t / 2):.1f}L{X(t):.1f} {Y(0)}', c, 3.5)
    b += txt(456, 242, 'time (s)', 15, M, 400, 'end')
    b += line(70, 265, 100, 265, B, 4) + txt(108, 270, f'20 cm: {T(.2):.2f} s', 15, I)
    b += line(268, 265, 298, 265, G, 4) + txt(306, 270, f'15 cm: {T(.15):.2f} s', 15, I)
    fig('speed-profiles', 'Stopping 5 cm short of a 20 cm move', 282, b,
        f'Both are triangles: speed up, then brake. The shorter one ends {T(.2) - T(.15):.2f} s sooner.')

def move_slices():
    total = T(.20); t5 = math.sqrt(2 * .05 / A); mid = total - 2 * t5
    k = 444 / total; x = 18; b = ''
    for lab, dur, c in (('first 5 cm', t5, B), ('middle 10', mid, M), ('last 5 cm', t5, B)):
        b += rect(x, 30, k * dur - 3, 62, c, c, 6) + txt(x + k * dur / 2, 57, lab, 15, '#ffffff', 700, 'middle')
        b += txt(x + k * dur / 2, 80, f'{dur:.2f} s', 15, '#ffffff', 400, 'middle'); x += k * dur
    b += txt(18, 16, 'one 20 cm move, by time', 15, M)
    fig('move-slices', 'Inside one move, both ends take equal time', 104, b,
        'Speeding up and braking mirror each other, so the first and last 5 cm match.')

# ---------------------------------------------------------------- 4 savings
def saving_by_leg():
    rows = []
    for lab, d, c in (('1 m leg', 1.0, G), ('3 m leg', 3.0, B), ('6.39 m leg', 6.39, B)):
        s = T(d) - T(d - .05); rows.append((lab, s, f'{s:.2f} s', c))
    turn = math.radians(6) / WM
    rows.append(('6° less turning (turn over 61°)', turn, f'{turn:.2f} s', O))
    body, h = bars(rows, .6)
    fig('saving-by-leg', 'What 5 cm or 6° saves', h, body,
        'Longer legs save less for the same 5 cm. Model values from Module 5.1.')

def leg_ledger():
    s = T(3) - T(2.95); t = math.radians(6) / WM
    body, h = bars((('5 cm on a 3 m leg', s, f'{s:.2f} s', B), ('6° on a 90° turn', t, f'{t:.2f} s', O),
                    ('One leg', s + t, f'{s + t:.2f} s', G)), .6)
    body += txt(18, h + 20, f'12 such legs: {12 * (s + t):.1f} s', 19, G, 700)
    fig('leg-ledger', 'Small savings add up over 12 legs', h + 30, body,
        'A simple tally, not the study. It assumes 12 equal legs and translate-then-turn.')

# ---------------------------------------------------------------- 5-7 error
def parking():
    b = ''
    def garage(y, label, rear, c, note):
        g = txt(18, y, label, 17, c, 700) + rect(110, y + 14, 340, 56, '#fff', M, 2) + line(110, y + 14, 110, y + 70, R, 4)
        g += rect(rear, y + 24, 150, 36, P, B, 12) + circ(rear + 32, y + 62, 9, I, I) + circ(rear + 118, y + 62, 9, I, I)
        g += txt(rear + 75, y + 47, 'car →', 15, I, 700, 'middle') + txt(110, y + 92, note, 15, c)
        return g
    b += garage(18, 'Planned: safe edge', 148, G, 'rear bumper well inside the door')
    b += garage(138, 'Stops short: fails', 62, R, 'rear bumper still outside the door')
    fig('parking', 'The safe edge leaves room for a miss', 244, b,
        'Red line: the door. Driving right, stopping short is the failure. Overshooting moves the car deeper in.')

def error_circle():
    cx, cy, k = 220, 160, 15
    b = circ(cx, cy, 10 * k, '#eef7f1', G, 3) + circ(cx, cy, 4, I, I) + circ(cx - 4 * k, cy, 2.4 * k, '#fdf0d8', O, 2.5)
    b += circ(cx - 4 * k, cy, 5, O, O) + line(cx - 4 * k, cy, cx - 6.4 * k, cy, R, 3, False, True)
    b += line(cx, cy, cx - 4 * k + 6, cy, B, 3) + txt(cx - 2 * k, cy - 2.4 * k - 10, '4 cm command', 15, B, 700, 'middle')
    b += txt(cx - 4 * k, cy + 2.4 * k + 22, 'miss up to 2.4 cm', 15, O, 700, 'middle') + txt(cx + 8, cy + 5, 'centre', 15, I)
    b += txt(cx, 32, '10 cm limit', 15, G, 700, 'middle') + txt(cx, cy + 10 * k + 26, 'worst: 6.4 cm from centre', 15, R, 700, 'middle')
    fig('error-circle', 'Command plus the worst miss', 340, b,
        'The robot can land anywhere in the orange disc. All of it is inside the green zone.')

def worst(name, title, parts, limit, unit, caption):
    k = 430 / limit; x = 24; b = ''
    for lab, val, c in parts:
        b += rect(x, 26, k * val, 44, c, c, 4) + txt(x + k * val / 2, 54, f'{val:g}{unit}', 17, '#ffffff', 700, 'middle'); x += k * val
    b += line(454, 14, 454, 82, R, 3, True) + txt(454, 12, f'limit {limit:g}{unit}', 15, R, 700, 'end')
    for i, (lab, val, c) in enumerate(parts):
        b += rect(24, 96 + 26 * i, 14, 14, c, c, 3) + txt(46, 108 + 26 * i, lab, 15, I)
    total = sum(p[1] for p in parts)
    b += txt(24, 116 + 26 * len(parts), f'total {total:g}{unit}, spare {limit - total:g}{unit}', 17, G, 700)
    fig(name, title, 126 + 26 * len(parts), b, caption)

# ---------------------------------------------------------------- 8-9 EdgeModel
def edgemodel_flow():
    body, h = cards((('1. Take the real leg', 'distance and turn angle between two poses', B),
                     ('2. Subtract the slack', 'd − s and angle − δ, never below zero', O),
                     ('3. Price the smaller leg', 'same bang-coast-bang formula, plus settle', G)), 76)
    fig('edgemodel-flow', 'How EdgeModel shrinks a leg', h, body, 'Only the price changes. The planner code stays the same.')

def shrink():
    b = txt(18, 16, 'Real leg', 17, B, 700) + line(60, 48, 420, 48, B, 5) + circ(60, 48, 9, B, B) + circ(420, 48, 9, B, B)
    b += txt(240, 76, 'd', 17, B, 700, 'middle') + txt(18, 116, 'Leg the planner prices', 17, G, 700)
    b += line(60, 148, 370, 148, G, 5) + circ(60, 148, 9, G, G) + circ(370, 148, 9, G, G)
    b += line(376, 148, 420, 148, R, 3, True) + txt(215, 176, 'd − s', 17, G, 700, 'middle') + txt(400, 176, 's', 17, R, 700, 'middle')
    fig('shrink', 'The study makes every leg shorter', 190, b, 'It does the same to the turn angle, using δ.')

def turn_geometry():
    b = ''
    cases = (('Carry straight on', 0, 'saves nothing', R), ('Turn a right angle', 90, 'saves about s', O), ('Turn straight back', 180, 'saves 2s', G))
    for i, (lab, psi, res, c) in enumerate(cases):
        y = 10 + 116 * i
        b += txt(18, y + 12, lab, 17, I, 700) + txt(462, y + 12, res, 17, c, 700, 'end')
        cy = y + 62
        b += line(60, cy, 222, cy, B, 4) + circ(60, cy, 7, B, B)
        b += circ(260, cy, 6, I, I) + circ(226, cy, 7, O, O)
        if psi == 0:
            b += line(232, cy - 12, 420, cy - 12, G, 3, True, True)
        elif psi == 90:
            b += line(226, cy, 260, cy + 46, G, 3, True, True)
        else:
            b += line(222, cy + 14, 66, cy + 14, G, 3, True, True)
        b += txt(236, cy - 24 if psi == 0 else cy - 14, 's', 15, O, 700, 'middle')
    fig('turn-geometry', 'What a short stop saves depends on the next leg', 356, b,
        'Orange: where the robot stops. Black: the checkpoint. Dashed green: the next leg starts short.')

# ---------------------------------------------------------------- 10-11 study
STUDY = (('Exact centre', 289, 339, 394), ('Lv3 edge', 282, 331, 384), ('Lv2 edge', 269, 315, 364), ('Lv1 edge', 255, 298, 339))

def study(name, title, col, caption):
    rows = [(r[0], r[col], f'{r[col]} s', G if r[col] <= 300 else B) for r in STUDY]
    body, h = bars(rows, 420, 300, '300 s limit')
    fig(name, title, h + 6, body, caption)

def study_saving():
    rows = [(f'{r[0]}, Very Hard', 394 - r[3], f'{394 - r[3]} s', G if i == 0 else O) for i, r in enumerate(STUDY[1:])]
    body, h = bars(rows, 60)
    fig('study-saving', 'Time saved against exact centre', h, body, 'Differences of the reported medians. The study was not re-run.')

def fits_meaning():
    body, h = bars((('Median raw time', 298, '298 s', G), ('With pad 1.03 and reserve 6 s', 298 * 1.03 + 6, f'{298 * 1.03 + 6:.0f} s', R)),
                   360, 300, '300 s')
    fig('fits-meaning', 'The word “fits” needs a definition', h + 6, body,
        'Raw, 298 s fits. With the Module 5.3 margins it does not. The lesson does not say which it meant.')

def score_cliff():
    m = 2 - 290 / 300
    rows = [('All 11 stops + goal, Lv3', 150 * m, f'{150 * m:.0f}', G), ('10 stops + goal, Lv3', 110 * m, f'{110 * m:.0f}', O)]
    body, h = bars(rows, 160)
    fig('score-cliff', 'Skipping one stop costs a lot', h, body,
        'Module 5.3 score model, both finishing at 290 s. The 30-point bonus needs every stop.')

def break_even():
    target = 110 * (2 - 290 / 300) / (2 - 298 / 300)
    p1, p2 = (target - 30) / 12, target / 12
    body, h = bars((('If the bonus counts at the lower grade', p1, f'{p1:.1f} pt', G),
                    ('If the bonus does not count', p2, f'{p2:.1f} pt', O),
                    ('Lv3, for comparison', 10, '10 pt', B)), 11)
    fig('break-even', 'What a lower-grade report must pay', h, body,
        'Complete all 12 at a lower grade (298 s) against skipping one at Lv3 (290 s). Real values not supplied.')

# ---------------------------------------------------------------- 12-13 fallback
def fallback_flow():
    body, h = cards((('Tier 1: full edge', '4 cm and 4°. Pass the audit? Use it.', G),
                     ('Tier 2: half edge', '2 cm and 2°. Pass the audit? Use it.', O),
                     ('Tier 3: exact centre', '0 cm and 0°. Test it, then use it.', B),
                     ('Last line of the function', 'No tier passed: return the exact centre.', M)), 66)
    fig('fallback-flow', 'Try the bold option, then step back', h, body, 'Each arrow means the audit failed.')

def audit_room():
    b = ''
    for y, lab, val, lim, u in ((0, 'Distance from centre', 4, 5, ' cm'), (92, 'Angle from perfect aim', 4, 4.5, '°')):
        b += txt(18, y + 18, lab, 17, I, 700) + rect(18, y + 30, 400, 30, '#e6edf5', '#e6edf5', 4)
        b += rect(18, y + 30, 400 * val / 5, 30, G, G, 4) + txt(30, y + 51, f'tier 1 asks {val}{u}', 15, '#ffffff', 700)
        x = 18 + 400 * lim / 5
        b += line(x, y + 24, x, y + 68, R, 3, True) + txt(min(x, 462), y + 84, f'audit {lim:g}{u}', 15, R, 700, 'end')
    fig('audit-room', 'Tier 1 is already inside the audit', 186, b,
        'So, as the notes describe the audit, tiers 2 and 3 are never reached.')

def command_vs_actual():
    body, h = cards((('What the audit checks', 'the commanded pose: where we ask it to go', B),
                     ('What the judge checks', 'the actual pose: command plus arrival error', O)), 80)
    fig('command-vs-actual', 'The audit cannot see the miss', h, body,
        'The gap between audit and judge limits is the room kept for the miss.')

# ---------------------------------------------------------------- 14 W4
def w4_distance():
    k = 40; x0 = 36
    b = line(x0, 70, x0 + 10 * k, 70, M, 3)
    for cm in range(0, 11, 2):
        b += line(x0 + cm * k, 64, x0 + cm * k, 76, M, 2) + txt(x0 + cm * k, 100, f'{cm}', 15, M, 400, 'middle')
    b += rect(x0 + 2 * k, 48, 3 * k, 22, G, G, 4) + txt(x0 + 3.5 * k, 36, 'reported 2–5 cm', 15, G, 700, 'middle')
    b += line(x0 + 10 * k, 30, x0 + 10 * k, 78, R, 3, True) + txt(x0 + 10 * k + 8, 22, 'Lv3 limit', 15, R, 700, 'end')
    b += txt(x0 + 5 * k, 124, 'distance from centre (cm)', 15, M, 400, 'middle')
    fig('w4-distance', 'W4 reports landed well inside', 134, b, 'Source-reported range for 24 reports. Raw log not supplied.')

def w4_angles():
    body, h = bars((('Centering, largest reported', 4.2, '4.2°', B), ('Roll, largest reported', 2.6, '2.6°', O)), 11, 10, 'limit 10°')
    fig('w4-angles', 'W4 angles stayed under the limit', h + 6, body, 'Source-reported values. Raw log not supplied.')

def saving_proof():
    body, h = cards((('Run A: edge on', 'same course, same start, time it', G),
                     ('Run B: edge off', 'change only the edge setting, time it', B),
                     ('Saving = B − A', 'repeat several times to see the spread', O)), 70)
    fig('saving-proof', 'How to measure the real saving', h, body, 'One run with the edge on cannot show what it saved.')

# ---------------------------------------------------------------- 16 next
def next_step():
    b = txt(18, 16, 'Turn after moving', 17, B, 700) + rect(18, 28, 270, 40, B, B, 5) + rect(292, 28, 110, 40, O, O, 5)
    b += txt(153, 54, 'move', 15, '#ffffff', 700, 'middle') + txt(347, 54, 'turn', 15, '#ffffff', 700, 'middle')
    b += txt(18, 104, 'Both at once', 17, G, 700) + rect(18, 116, 270, 32, B, B, 5) + rect(18, 152, 110, 32, O, O, 5)
    b += txt(153, 138, 'move', 15, '#ffffff', 700, 'middle') + txt(73, 174, 'turn', 15, '#ffffff', 700, 'middle')
    b += line(288, 112, 288, 192, G, 2, True) + txt(296, 178, 'done sooner', 15, G, 700)
    fig('next-step', 'Part 6: move and turn together', 196, b,
        'Possible only if the fans can supply both at once. That check is the next lesson.')

def build():
    D.mkdir(parents=True, exist_ok=True)
    center_vs_edge(); judge_zone(); time_curve(); speed_profiles(); move_slices(); saving_by_leg(); leg_ledger(); parking(); error_circle()
    worst('worst-position', 'Worst-case distance at the audit limit', (('commanded, at most', 5, B), ('arrival error, worst reported', 2.4, O)), 10, ' cm',
          'Even a command at the 5 cm audit limit stays inside Lv3.')
    worst('worst-angle', 'Worst-case angle at the audit limit', (('commanded, at most', 4.5, B), ('arrival error, worst reported', 3.5, O)), 10, '°',
          'Uses the reported worst errors. They are observations, not guarantees.')
    edgemodel_flow(); shrink(); turn_geometry()
    study('study-normal', 'Normal courses: median times', 1, 'Green is at or under 300 s. Source-reported medians of 30 courses.')
    study('study-hard', 'Hard courses: median times', 2, 'Only the Lv1 median is under 300 s. Source-reported.')
    study('study-very-hard', 'Very Hard: no strategy gets under 300 s', 3, 'Source-reported medians of 30 courses.')
    study_saving(); fits_meaning(); score_cliff(); break_even(); fallback_flow(); audit_room(); command_vs_actual()
    w4_distance(); w4_angles(); saving_proof(); next_step()
    print(len(list(D.glob('*.svg'))), 'SVGs')

if __name__ == '__main__':
    build()
