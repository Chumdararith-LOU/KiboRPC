"""Drive every widget in a real browser and compare it with brake_model.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
import numpy as np
from math import cos, sin, sqrt, radians
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brake_model as r
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.9'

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

        pages = {n: open_page(n) for n in ('stop', 'drift', 'clip', 'handover', 'keys')}
        def choose(pg, i, k):
            options = [o.get_attribute('value') for o in pg.query_selector_all(f'#{i} option')]
            value = options[k % len(options)]
            pg.select_option('#' + i, value)
            return value

        for name in ('stop', 'drift', 'clip', 'handover'):
            pg = pages[name]
            for trial in range(50):
                v = pick(pg, rng)
                if name == 'stop':
                    k, ax = choose(pg, 'dir', trial), choose(pg, 'ax', trial // 4)
                    gate = rng.random() < .6
                    pg.set_checked('#gate', gate)
                elif name == 'drift':
                    ax = choose(pg, 'ax', trial)
                elif name == 'handover':
                    k, ax = choose(pg, 'dir', trial), choose(pg, 'ax', trial // 4)
                set_sliders(pg, v)
                if name == 'stop':
                    t, left, spin = r.brake(r.DIR[k] * v['v'] / 100, np.eye(3)['xyz'.index(ax)] * v['w'], spin_gate=gate)
                    if t is None:
                        assert text(pg, 't') == 'over 30 s', (k, v, text(pg, 't'))
                    else:
                        near(pg, 't', t, .06)
                    near(pg, 'left', left * 100, .06); near(pg, 'wl', spin, .006)
                elif name == 'drift':
                    near(pg, 'toy', r.drift(v['w'], ax), .006); near(pg, 'notes', r.notes_drift(v['w'], ax), .006)
                elif name == 'clip':
                    raw = np.array([v['cx'], v['cy'], v['cz']])
                    d = raw / np.linalg.norm(raw) if np.linalg.norm(raw) else raw
                    T = d * r.m.torque_cap(d) * v['k'] if np.linalg.norm(raw) else d
                    F = np.array([0.0, v['f'] / 1000, 0.0])
                    got_f, got_t, over = r.deliver(F, T)
                    near(pg, 'n', over, 0); near(pg, 'ang', r.angle(got_t, T), .51)
                    near(pg, 'tq', np.linalg.norm(got_t) * 1000, .006); near(pg, 'off', np.linalg.norm(got_f - F) * 1000, .51)
                elif name == 'handover':
                    x = r.handover(v['v'] / 100, r.DIR.get(k, np.array([.5, .7, -.5])), v['w'], np.eye(3)['xyz'.index(ax)])
                    near(pg, 'ask', np.linalg.norm(x['F0']) * 1000, .51); near(pg, 'got', np.linalg.norm(x['F']) * 1000, .51)
                    near(pg, 'ang', x['force_angle'], .51); near(pg, 'off', x['force_off'] * 1000, .51)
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
        press('stop', ['full'], {'t': '11.5', 'verdict': 'little to spare'})
        press('stop', ['spin'], {'t': '12.8', 'verdict': 'Too slow'})
        press('stop', ['still'], {'t': '2.5'})
        press('drift', ['gate'], {'toy': '0.44', 'notes': '0.20', 'verdict': 'Cheap'})
        press('drift', ['edge'], {'toy': '6.', 'verdict': 'gone'})
        press('drift', ['fast'], {'verdict': 'gone'})
        press('clip', ['one'], {'ang': '0°', 'tq': '8.19', 'off': '0 mN', 'verdict': 'Only weaker'})
        press('clip', ['two'], {'ang': '45°', 'tq': '3.03', 'off': '0 mN', 'verdict': 'twist turned'})
        press('clip', ['push'], {'verdict': 'push is wrong'})
        press('handover', ['gate'], {'ask': '72', 'verdict': 'Clean'})
        press('handover', ['fast'], {'verdict': 'Clipped'})
        press('handover', ['spin'], {'ask': '0 mN', 'off': '0 mN', 'verdict': 'Clean'})
        press('keys', ['call', 'call'], {'z': '6', 'g': '1', 'a': 'False', 'h': 'yes'})
        pg = pages['keys']
        for fix, goals, active in ((False, '1', 'False'), (True, '2', 'True')):
            pg.reload(); pg.set_checked('#fail', True); pg.set_checked('#fix', fix)
            pg.click('#call'); pg.click('#call')
            assert (text(pg, 'g'), text(pg, 'a'), text(pg, 'h')) == (goals, active, 'no'), (fix, text(pg, 'g'), text(pg, 'a'))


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
    print(f'PASS: {checks} settings match brake_model.py; presets, {len(LABS)} labs and {len(QUIZ)} quiz questions work.')

if __name__ == '__main__':
    main()
