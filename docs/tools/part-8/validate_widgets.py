"""Drive every widget in a real browser and compare it with shove_model.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shove_model as r
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/part-8'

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

        names = ('air', 'clock', 'shove', 'brake', 'spin', 'worth')
        pages = {n: open_page(n) for n in names}
        def choose(pg, i):
            value = rng.choice([o.get_attribute('value') for o in pg.query_selector_all(f'#{i} option')])
            pg.select_option('#' + i, value)
            return value

        for name in names:
            pg = pages[name]
            for trial in range(60):
                v = pick(pg, rng)
                set_sliders(pg, v)
                if name == 'air':
                    near(pg, 't', r.drag_table(v['v']) * 1000, .051)
                    near(pg, 's', r.drag_square(v['v']) * 1000, .051)
                elif name == 'clock':
                    need, have, hold = r.clock(v['r'], v['p'])
                    near(pg, 'need', need, .051); near(pg, 'have', have, .51); near(pg, 'hold', hold, .0051)
                    assert text(pg, 'verdict').endswith('does not fit.') == (have < 300 - 1e-6)
                elif name == 'shove':
                    d = choose(pg, 'd')
                    during, _, after, total = r.excursion(v['f'] / 1000, v['t'], d)
                    near(pg, 'a', during, .0051); near(pg, 'b', after, .0051); near(pg, 'c', total, .0051)
                    if abs(total - 2) > 1e-6:
                        assert text(pg, 'verdict').startswith('Over 2 m') == (total > 2), (v, d, total)
                elif name == 'brake':
                    d = choose(pg, 'd')
                    t, s = r.braking(v['v'], d)
                    near(pg, 't', t, .051); near(pg, 's', s, .0051)
                    assert text(pg, 'k') == ('yes' if t <= 12 else 'no')
                elif name == 'spin':
                    a = choose(pg, 'a')
                    near(pg, 'd', r.spin_drift(v['w'], a), .051)
                elif name == 'worth':
                    loss, net, be = r.fix_value(v['n'], v['c'], v['k'])
                    near(pg, 'l', loss, .0051); near(pg, 'net', net, .0051)
                    assert abs(float(text(pg, 'be').split()[-1]) - be) <= .51
                no_bad_text(pg)
                assert pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), name + ' scrolls sideways'
                checks += 1

        # Buttons must reproduce the statements in the lesson.
        def press(name, button, expect):
            pg = pages[name]; pg.reload(); pg.click('#' + button)
            for i, want in expect.items():
                assert want in text(pg, i), (name, button, i, text(pg, i), want)
        press('air', 'typ', {'t': '3.8', 's': '1.4'})
        press('air', 'max', {'t': '27.3', 'k': '5×', 'verdict': 'Bigger'})
        press('clock', 'web', {'need': '13.9', 'have': '259', 'verdict': 'does not fit'})
        press('clock', 'mac', {'have': '360', 'verdict': 'fits'})
        press('clock', 'long', {'have': '324', 'verdict': 'fits'})
        press('shove', 'side', {'a': '1.81', 'c': '2.67', 'verdict': 'Over 2 m'})
        press('shove', 'ud', {'c': '1.16', 'verdict': 'Inside'})
        press('shove', 'short', {'c': '1.04', 'verdict': 'Inside'})
        press('brake', 'cruise', {'t': '11.9', 'k': 'yes'})
        press('brake', 'w11', {'t': '8.1', 's': '0.69'})
        press('brake', 'long', {'t': '17.2', 'k': 'no'})
        press('spin', 'gate', {'d': '0.6', 'verdict': 'Inside'})
        press('spin', 'edge', {'verdict': 'Past the settle'})
        press('spin', 'graze', {'d': '39.2'})
        press('worth', 'hold', {'l': '0.28', 'net': '-1.2', 'be': '37', 'verdict': 'costs more'})
        press('worth', 'even', {'be': '37'})
        press('worth', 'upper', {'verdict': 'pays'})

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
    print(f'PASS: {checks} settings match shove_model.py; presets, {len(LABS)} labs and {len(QUIZ)} quiz questions work.')

if __name__ == '__main__':
    main()
