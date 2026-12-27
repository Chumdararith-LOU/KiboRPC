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

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.4'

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

        names = ('cap-explorer', 'sweep', 'four-signs', 'dimmer', 'naive-flight')
        pages = {n: open_page(n) for n in names}
        zero = np.zeros(3)
        leg = lambda deg: m.example(1.0, deg, balance=False)
        cap_of = lambda g, n: min(m.force_cap(g.body_dir(k / (n - 1))) for k in range(n))
        for name, pg in pages.items():
            for trial in range(40):
                v = pick(pg, rng)
                flags = {}
                for key in [e.get_attribute('id') for e in pg.query_selector_all('input[type=checkbox]')]:
                    flags[key] = rng.random() < .5
                    pg.set_checked('#' + key, flags[key])
                set_sliders(pg, v)
                if name == 'cap-explorer':
                    a, e = radians(v['az']), radians(v['el'])
                    u = np.array([cos(e) * cos(a), cos(e) * sin(a), sin(e)])
                    near(pg, 'cap', m.force_cap(u) * 1000, .06); near(pg, 'load', m.load(u * v['f'] / 1000, zero) * 100, .6)
                elif name == 'sweep':
                    g = leg(v['turn']); n = int(v['n'])
                    seen = cap_of(g, n); true = cap_of(g, 721)
                    near(pg, 'seen', seen * 1000, .06); near(pg, 'true', true * 1000, .06); near(pg, 'over', max(0, seen / true - 1) * 100, .06)
                elif name == 'four-signs':
                    d = leg(180).body_dir(v['th'] / 180)
                    F, T = d * v['f'] / 1000, np.array([0, 0, v['tq'] / 1000])
                    for i, (x, y) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
                        near(pg, f'c{i + 1}', m.load(x * F, y * T) * 100, .06)
                    assert len({text(pg, f'c{i}') for i in (1, 2, 3, 4)}) == 1
                elif name == 'dimmer':
                    g = leg(v['turn'])
                    a = v['ef'] * cap_of(g, 9) / m.MASS
                    al = v['et'] * m.torque_cap(g.axis) / g.inertia
                    peak = g.load_of(a, al)
                    k = min(1, v['b'] / peak)
                    near(pg, 'peak', peak * 100, .06); near(pg, 'k1', k, .00011); near(pg, 'k14', k, .00018)
                    assert number(pg, 'after') <= v['b'] * 100 + .06
                else:
                    g = leg(180)
                    acc = .6 * (cap_of(g, 9) if flags['smart'] else m.force_cap([1, 0, 0])) / m.MASS
                    al = m.ETA_T * m.torque_cap(g.axis) / g.inertia
                    pp, pr = m.profile(1, m.V_MAX, acc), m.profile(math.pi, m.W_MAX, al)
                    T = max(pp[3], pr[3]); t = T * v['pct'] / 100
                    acc_now = m.sample(t, acc, pp)[2]; th, _, thdd = m.sample(t, al, pr)
                    x = labs.fans(g.body_dir(th / math.pi) * acc_now * m.MASS, m.INERTIA * g.axis * thdd)
                    near(pg, 'dur', T, .06); near(pg, 'load', x.max() / m.FMAX * 100, .6); near(pg, 'over', (x > m.FMAX + 1e-12).sum(), 0)
                no_bad_text(pg)
                assert pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), name + ' scrolls sideways'
                checks += 1

        # Buttons must reproduce the worked numbers in the lesson.
        def press(name, button, expect):
            pg = pages[name]; pg.reload(); pg.click('#' + button)
            for i, want in expect.items():
                assert want in text(pg, i), (name, button, i, text(pg, i), want)
        press('cap-explorer', 'nose', {'cap': '181.0'})
        press('cap-explorer', 'side', {'cap': '99.6'})
        press('cap-explorer', 'weak', {'cap': '71.0', 'verdict': 'capacity'})
        press('sweep', 'nine', {'seen': '87.8', 'true': '87.2', 'over': '0.6', 'at': '61°'})
        press('sweep', 'five', {'seen': '90.8', 'over': '4.1'})
        press('four-signs', 'half', {'c1': '100.0', 'c3': '100.0', 'verdict': 'All four are equal'})
        press('four-signs', 'twist', {'c1': '50.0'})
        press('dimmer', 'notes', {'peak': '87.9', 'k1': '0.910', 'k14': '0.910', 'after': '80.0'})
        press('dimmer', 'greedy', {'verdict': 'shrink'})
        press('naive-flight', 'naive', {'dur': '10.9', 'verdict': 'cliff'})
        press('naive-flight', 'nine', {'dur': '15.6', 'over': '0'})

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
