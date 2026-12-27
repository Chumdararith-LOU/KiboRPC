"""Drive every widget in a real browser and compare it with return_model.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
import numpy as np
from math import cos, sin, sqrt, radians
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_model as r
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.8'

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

        pages = {n: open_page(n) for n in ('curve', 'race', 'budget', 'overshoot', 'pulse')}
        for name, pg in pages.items():
            for trial in range(40):
                v = pick(pg, rng)
                flags = {}
                for key in [e.get_attribute('id') for e in pg.query_selector_all('input[type=checkbox]')]:
                    flags[key] = rng.random() < .5
                    pg.set_checked('#' + key, flags[key])
                dirs = [o.get_attribute('value') for o in pg.query_selector_all('#dir option')]
                k = None
                if dirs:
                    k = dirs[trial % len(dirs)]
                    pg.select_option('#dir', k)
                set_sliders(pg, v)
                if name == 'curve':
                    d, eta, vm = v['d'] / 100, v['eta'], v['vm']
                    ask = r.KP / r.KD * d
                    c = r.cap_speed(d, r.CAP[k], eta, vm)
                    near(pg, 'ask', ask * 100, .06); near(pg, 'cp', c * 100, .06); near(pg, 'used', min(ask, c) * 100, .06)
                elif name == 'race':
                    d = v['d'] / 100
                    a, b = (r.run(d, r.CAP[k], eta, seconds=60)['settle'] for eta in (0, .4))
                    near(pg, 't0', a, .06); near(pg, 't1', b, .06); near(pg, 'sv', a - b, .06)
                elif name == 'budget':
                    left = .95 - v['t']
                    near(pg, 'pl', left, .006); near(pg, 'r', v['eta'] / left, .006); near(pg, 'mn', left * r.CAP['y'] * 1000, .06)
                elif name == 'overshoot':
                    d, eta, vm = v['d'] / 100, v['eta'], v['vm']
                    share = r.HOT if flags['hot'] else r.QUIET
                    R = eta / share
                    if eta == 0:
                        assert [text(pg, i) for i in ('R', 'fs', 'fr')] == ['off', '—', '—']
                    else:
                        near(pg, 'R', R, .006)
                        near(pg, 'fs', max(0, r.formula_at_speed(d, R)) * 100, .06)
                        near(pg, 'fr', max(0, r.formula_from_rest(d, R)) * 100, .06)
                    near(pg, 'toy', r.run(d, eta=eta, vmax=vm, share=share, seconds=90)['over'] * 100, .06)
                elif name == 'pulse':
                    x = r.pulse(r.CAP[k], v['f'] / 1000, v['s'])
                    near(pg, 'tb', r.textbook(r.CAP[k], v['f'] / 1000, v['s']), .006)
                    near(pg, 'end', x['at_end'], .006); near(pg, 'pk', x['peak'], .006)
                    if x['cross'] is None:
                        assert text(pg, 'cr') == 'never', (k, v, text(pg, 'cr'))
                    else:
                        near(pg, 'cr', x['cross'], .06)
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
        press('curve', ['b15'], {'ask': '10.0', 'used': '6.0', 'verdict': 'Floor'})
        press('curve', ['b56'], {'ask': '37.3', 'used': '11.5', 'verdict': 'Curve'})
        press('curve', ['b100'], {'used': '15.5'})
        press('curve', ['off'], {'used': '6.0'})
        press('race', ['b15'], {'sv': '0.0', 'verdict': 'No gain'})
        press('race', ['b100'], {'t0': '17.0', 't1': '11.9'})
        press('budget', ['quiet'], {'pl': '0.95', 'r': '0.42'})
        press('budget', ['full'], {'pl': '0.38', 'r': '1.05'})
        press('budget', ['bold'], {'r': '1.71', 'verdict': 'Far too bold'})
        press('overshoot', ['b65'], {'R': '1.71', 'fs': '65.9', 'fr': '22.4', 'toy': '24.3', 'verdict': 'Outside'})
        press('overshoot', ['b40'], {'R': '1.05', 'toy': '7.1'})
        press('overshoot', ['old'], {'R': 'off', 'toy': '6.8', 'verdict': 'Outside'})
        press('pulse', ['side'], {'tb': '1.81', 'end': '1.90', 'pk': '2.82', 'cr': '16.4'})
        press('pulse', ['up'], {'tb': '0.95', 'pk': '1.33', 'cr': 'never'})
        press('pulse', ['weak'], {'tb': '2.89', 'pk': '6.09'})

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
    print(f'PASS: {checks} random slider states match return_model.py; presets, {len(LABS)} labs and {len(QUIZ)} quiz questions work.')

if __name__ == '__main__':
    main()
