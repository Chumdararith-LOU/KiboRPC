"""Drive every widget in a real browser and compare it with wrench_model.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
import numpy as np
from math import cos, sin, sqrt, radians
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import leg_model as m
import wrench_model as w
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.7'

def set_sliders(pg, values):
    for k, v in values.items():
        pg.evaluate('([k,v])=>{const e=document.getElementById(k);e.value=v;e.dispatchEvent(new Event("input"))}', [k, str(v)])

def text(pg, i):
    return pg.locator('#' + i).inner_text()

def number(pg, i):
    return float(text(pg, i).split()[0].rstrip('°s%'))

def near(pg, i, want, tol):
    got = number(pg, i)
    assert abs(got - want) <= tol, f'{i}: page {got}, python {want}'

def pick(pg, rng):
    """Random in-range values for every slider on the page."""
    out = {}
    for e in pg.query_selector_all('input[type=range]'):
        lo, hi, step = (float(e.get_attribute(a)) for a in ('min', 'max', 'step'))
        out[e.get_attribute('id')] = round(lo + step * rng.randrange(int(round((hi - lo) / step)) + 1), 4)
    return out

def no_bad_text(pg):
    body = pg.inner_text('body')
    assert 'NaN' not in body and 'Infinity' not in body and 'undefined' not in body, body

X, Y, Z = np.eye(3)

def home(d, eta, vmax, capped):
    """One-axis return, the same steps as the calculator, built on the python cap."""
    dt, amax = .002, .95 * m.force_cap(Y) / m.MASS
    p, v, act, a, over, last = d, 0.0, 0.0, 0.0, 0.0, 0.0
    for k in range(15000):
        t = k * dt
        if k % 10 == 0:
            vc = -w.KP / w.KD * p
            if capped:
                D = abs(p)
                c = .06 if D <= .03 else max(.06, min(vmax, sqrt(2 * eta * m.force_cap(Y) / m.MASS * (D - .03))))
                if abs(vc) > c: vc = math.copysign(c, vc)
            a = max(-amax, min(amax, w.KD * (vc - v)))
            if abs(p) > .05: last = t
        act += (a - act) * dt / .01; v += act * dt; p += v * dt; over = max(over, -p)
    return over * 1000, last

def main():
    rng, errors, checks = random.Random(5), [], 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        def open_page(name):
            pg = browser.new_page(viewport={'width': 360, 'height': 800})
            pg.on('pageerror', lambda e: errors.append(f'{name}: {e}'))
            pg.on('console', lambda c: errors.append(f'{name}: {c.text}') if c.type == 'error' else None)
            pg.goto((W / f'{name}.html').as_uri())
            return pg

        pages = {n: open_page(n) for n in ('cap', 'trim', 'frames', 'limiter', 'cycle')}
        for name, pg in pages.items():
            for trial in range(40):
                v = pick(pg, rng)
                flags = {}
                for key in [e.get_attribute('id') for e in pg.query_selector_all('input[type=checkbox]')]:
                    flags[key] = rng.random() < .5
                    pg.set_checked('#' + key, flags[key])
                set_sliders(pg, v)
                if name == 'cap':
                    d, eta, vm = v['d'] / 100, v['eta'], v['vm']
                    ask = w.KP / w.KD * d
                    a_ret = eta * m.force_cap(Y) / m.MASS
                    c = .06 if d <= .03 else max(.06, min(vm, sqrt(2 * a_ret * (d - .03))))
                    near(pg, 'ask', ask * 100, .06); near(pg, 'cp', c * 100, .06); near(pg, 'used', min(ask, c) * 100, .06)
                    on, off = home(d, eta, vm, True), home(d, eta, vm, False)
                    near(pg, 'o1', on[0], .2); near(pg, 'o0', off[0], .2); near(pg, 't1', on[1], .15)
                elif name == 'trim':
                    e, t = v['e'] / 100, v['t']
                    off = flags['sat'] or e >= w.I_ZONE
                    corr = 0 if off else min(w.I_MAX, w.KI * e * t)
                    near(pg, 'corr', corr, .00006); near(pg, 'mn', corr * m.MASS * 1000, .06)
                    if off or e == 0:
                        assert text(pg, 'full') == 'never' and text(pg, 'need') == 'never'
                    else:
                        near(pg, 'full', w.I_MAX / (w.KI * e), .06); near(pg, 'need', .0037 / (w.KI * e), .006)
                elif name == 'frames':
                    th, phi = radians(v['th']), radians(v['phi'])
                    axis = np.array([sin(phi), 0.0, cos(phi)])          # turn axis z, error axis phi away from it
                    qr = m.from_axis(axis, th)
                    r = float(np.linalg.norm(m.rotate(qr, Z * v['wr']) - Z * v['wr']))
                    a2 = float(np.linalg.norm(m.rotate(qr, Z * v['al']) - Z * v['al']))
                    near(pg, 'r', r, .0006); near(pg, 'a1', w.KDA * r, .0006); near(pg, 'a2', a2, .0006)
                    near(pg, 'sh', w.KDA * r / .5 * 100, .6)
                elif name == 'limiter':
                    F, T = Y * v['f'] / 1000, Z * v['tq'] / 1000
                    Fs, Ts = w.limit(F, T)
                    near(pg, 'ld', w.load(F, T), .006); near(pg, 'sf', Fs[1] * 1000, .06)
                    near(pg, 'st', Ts[2] * 1000, .006); near(pg, 'sl', w.load(Fs, Ts), .006)
                elif name == 'cycle':
                    y, h = v['y'] / 100, radians(v['h'])
                    qr_q = m.from_axis(Z, h)
                    F, T = w.ask(Y * -y, w.ZERO, m.IDENT, w.ZERO, w.hold(qr_q))
                    # the calculator turns the push into the body frame of a robot h degrees behind
                    Fw = np.linalg.norm(F)
                    F = np.array([-Fw * sin(h), -Fw * cos(h), 0.0])
                    Fs, Ts = w.limit(F, T)
                    near(pg, 'fa', Fw * 1000, .06); near(pg, 'ta', T[2] * 1000, .006); near(pg, 'ld', w.load(F, T), .006)
                    near(pg, 'sf', np.linalg.norm(Fs) * 1000, .06); near(pg, 'st', Ts[2] * 1000, .006)
                no_bad_text(pg)
                assert pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), name + ' scrolls sideways'
                checks += 1

        # Buttons must reproduce the worked numbers in the lesson.
        def press(name, buttons, expect):
            pg = pages[name]; pg.reload()
            for b in buttons:
                pg.click('#' + b)
            for i, want in expect.items():
                assert want in text(pg, i), (name, buttons, i, text(pg, i), want)
        press('cap', ['b3'], {'ask': '2.0', 'used': '2.0', 'verdict': 'nothing'})
        press('cap', ['b9'], {'ask': '6.0', 'cp': '6.0'})
        press('cap', ['b50'], {'ask': '33.3', 'cp': '10.8', 'o1': '0.', 'o0': '11'})
        press('cap', ['b165'], {'ask': '110.0', 'cp': '20.0', 'verdict': 'RET_VMAX'})
        press('trim', ['b1'], {'corr': '0.0036', 'need': '0.93', 'full': '5.0'})
        press('trim', ['b5'], {'corr': '0.0200', 'mn': '64.3', 'verdict': 'ceiling'})
        press('trim', ['far'], {'corr': '0.0000', 'verdict': '5 cm'})
        press('trim', ['max'], {'verdict': 'maxed'})
        press('frames', ['across'], {'r': '0.259', 'a1': '1.165', 'a2': '0.259'})
        press('frames', ['along'], {'r': '0.000', 'verdict': 'No false'})
        press('frames', ['small'], {'a2': '0.009'})
        press('limiter', ['ca'], {'ld': '1.40', 'sf': '94.6'})
        press('limiter', ['cb'], {'sf': '94.6'})
        press('limiter', ['cc'], {'ld': '1.43', 'st': '4.67'})
        press('limiter', ['under'], {'st': '7.77', 'verdict': 'fits'})
        press('limiter', ['over'], {'st': '4.67'})
        press('cycle', ['ca'], {'vc': '2.0', 'fa': '138.9', 'ld': '1.40', 'sf': '94.6'})
        press('cycle', ['cb'], {'vc': '10.8', 'fa': '749', 'sf': '94.6'})
        press('cycle', ['cc'], {'wc': '0.200', 'ta': '11.75', 'st': '4.67'})

        pg = open_page('labs')
        for i, (_, _, steps) in enumerate(LABS):
            for step in steps:
                pg.click(f'#b{i}')
                assert step[0] in pg.inner_text(f'#l{i}')
            pg.click(f'#b{i}')
            assert pg.inner_text(f'#l{i}') == ''

        pg = open_page('checkpoint-quiz')
        for i, (_, choices, answer, _) in enumerate(QUIZ):
            for j in range(len(choices)):
                if j != answer:
                    pg.click(f'#q{i}c{j}'); assert pg.inner_text(f'#f{i}').startswith('Not yet')
            pg.click(f'#q{i}c{answer}'); assert pg.inner_text(f'#f{i}').startswith('Correct')
        assert pg.inner_text('#verdict') == f'{len(QUIZ)} of {len(QUIZ)} correct.'
        browser.close()
    assert not errors, errors
    print(f'PASS: {checks} random slider states match wrench_model.py; presets, {len(LABS)} labs and {len(QUIZ)} quiz questions work.')

if __name__ == '__main__':
    main()
