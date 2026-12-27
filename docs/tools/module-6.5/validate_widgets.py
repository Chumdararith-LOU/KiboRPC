"""Drive every widget in a real browser and compare it with leg_model.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
from math import cos, sin, radians
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import leg_model as m
import plan_labs as labs
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.5'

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

        pages = {n: open_page(n) for n in ('ray', 'need', 'caps', 'hunt', 'swap')}
        A0, A = labs.legs('A')
        B0, B = labs.legs('B')

        def leg(d, deg, side, balance=True, **kw):
            if side:
                return m.example(d, deg, axis=(1, 0, 0), direction=(0, 1, 0), balance=balance, **kw)
            return m.example(d, deg, balance=balance, **kw)

        def with_limits(efm, etm, plan, side):
            old = m.ETA_F_MAX, m.ETA_T_MAX
            m.ETA_F_MAX, m.ETA_T_MAX = efm, etm
            args = (.5, 170, True) if side else (3, 90, False)
            out = leg(*args, balance=False, plan_load=plan), leg(*args, plan_load=plan)
            m.ETA_F_MAX, m.ETA_T_MAX = old
            return out

        for name, pg in pages.items():
            for trial in range(40):
                if name == 'hunt':
                    if rng.random() < .3:
                        pg.click('#swap')
                    pg.click('#reset')
                    side = 'Leg B' in text(pg, 'verdict')
                    L0 = B0 if side else A0
                    n = rng.randrange(1, 25)
                    for _ in range(n):
                        pg.click('#next')
                    lo, hi = 0.0, L0.scaled[2]
                    for row in labs.hunt(L0, n, L0.scaled[2]):
                        lo, hi = (row[0], row[2]) if row[3] else (row[2], row[1])
                    near(pg, 'n', n, 0); near(pg, 'lo', lo, .0006); near(pg, 'hi', hi, .0006)
                else:
                    v = pick(pg, rng)
                    flags = {}
                    for key in [e.get_attribute('id') for e in pg.query_selector_all('input[type=checkbox]')]:
                        flags[key] = rng.random() < .5
                        pg.set_checked('#' + key, flags[key])
                    set_sliders(pg, v)
                if name == 'ray':
                    a, al = v['k'] * A0.first[0], v['k'] * A0.first[1]
                    near(pg, 'tp', m.profile(3, m.V_MAX, a)[3], .06); near(pg, 'tr', m.profile(A.ang, m.W_MAX, al)[3], .06)
                    near(pg, 'peak', A.load_of(a, al) * 100, .6); near(pg, 'ratio', a / al, .0006)
                elif name == 'need':
                    a = m.need(v['d'], v['v'], v['T'])
                    if math.isinf(a):
                        assert text(pg, 'a') == 'none'
                    else:
                        near(pg, 'a', a, .00006)
                    near(pg, 'joint', 2 * v['d'] / v['v'], .06)
                elif name == 'caps':
                    side = text(pg, 'leg') == 'B'
                    L0, L = with_limits(v['efm'], v['etm'], v['plan'], side)
                    near(pg, 't', L.duration, .006); near(pg, 'a', L.acc, .00006); near(pg, 'al', L.alpha, .00006)
                    assert ('kept' in text(pg, 'bind')) == (abs(L.duration - L0.duration) < 1e-9 and abs(L.acc - L0.acc) < 1e-12), (v, text(pg, 'bind'))
                    if rng.random() < .3:
                        pg.click('#swap')
                elif name == 'swap':
                    args = (v['d'], v['deg'], flags['b'])
                    L0, L = leg(*args, balance=False), leg(*args)
                    near(pg, 't0', L0.duration, .006); near(pg, 't1', L.duration, .006)
                    near(pg, 'da', 100 * (L.acc / L0.acc - 1), .6); near(pg, 'dal', 100 * (L.alpha / L0.alpha - 1), .6)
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
        press('ray', ['v21'], {'tp': '28.4', 'tr': '5.6', 'peak': '80', 'verdict': '22.8'})
        press('ray', ['raw'], {'ratio': '0.074', 'verdict': 'Over'})
        press('need', ['a14'], {'a': '0.1250', 'shape': 'trapezoid'})
        press('need', ['join'], {'a': '0.0208', 'verdict': 'join'})
        press('need', ['tight'], {'a': 'none', 'shape': 'impossible'})
        press('caps', ['def'], {'t': '23.48', 'a': '0.0218', 'al': '0.0114', 'bind': 'push cap + joint limit'})
        press('caps', ['loose'], {'t': '23.48', 'bind': 'joint limit'})
        press('caps', ['low'], {'t': '28.39', 'bind': 'kept v2.1'})
        press('caps', ['swap'], {'leg': 'B', 't': '12.15', 'bind': 'joint limit'})
        press('hunt', ['all'], {'hi': '23.479', 'gap': 'µs', 'verdict': '23.48'})
        press('hunt', ['swap', 'all'], {'hi': '12.146', 'verdict': '12.15'})
        press('swap', ['A'], {'t0': '28.39', 't1': '23.48', 'da': '+46%', 'dal': '-94%', 'rate': '28.6 → 7.7', 'late': 'push'})
        press('swap', ['B'], {'t0': '12.48', 't1': '12.15', 'da': '-4%', 'dal': '+6%', 'rate': '27.3 → 28.0', 'late': 'turn'})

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
    print(f'PASS: {checks} random slider states match leg_model.py; presets, {len(LABS)} labs and {len(QUIZ)} quiz questions work.')

if __name__ == '__main__':
    main()
