"""Drive every widget in a real browser and compare it with flow_model.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flow_model as r
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/part-7'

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

        names = ('gohome', 'stopbtn', 'lead', 'verdict', 'margins', 'startup')
        pages = {n: open_page(n) for n in names}
        def choose(pg, i):
            options = [o.get_attribute('value') for o in pg.query_selector_all(f'#{i} option')]
            value = rng.choice(options)
            pg.select_option('#' + i, value)
            return value
        def flip(pg, i):
            on = rng.random() < .5
            pg.set_checked('#' + i, on)
            return on

        for name in names:
            pg = pages[name]
            for trial in range(60):
                v = pick(pg, rng)
                set_sliders(pg, v)
                if name == 'gohome':
                    mode = choose(pg, 'mode')
                    total, home = r.go_home(v['t'], v['a'], v['b'], mode)
                    near(pg, 'total', total, .051)
                    if abs(total - 300) > 1e-6:
                        assert text(pg, 'verdict').startswith('Go home') == home, (v, mode, total)
                elif name == 'stopbtn':
                    when, ok, fix = choose(pg, 'when'), flip(pg, 'kp'), flip(pg, 'fix')
                    want = {'jaxa': 'JAXA’s orders', 'zero': 'zero', 'push': 'your old push'}[r.stop_race(when, ok, fix)]
                    assert text(pg, 'last') == want, (when, ok, fix, text(pg, 'last'))
                elif name == 'lead':
                    pause, err, abort = r.guards(v['a'] / 100, v['s'] / 100, v['g'])
                    assert (text(pg, 'p'), text(pg, 'l')) == ('waits' if pause else 'runs', 'aborts' if abort else 'goes on'), v
                    near(pg, 'e', err, .0051)
                elif name == 'verdict':
                    o, why, ab = choose(pg, 'o'), choose(pg, 'r'), flip(pg, 'ab')
                    want = r.pending(o, why, ab)
                    got = (text(pg, 'lg'), text(pg, 'fb'), text(pg, 'rec'))
                    assert got == (str(want['logged']), 'yes' if want['flown_back'] else 'no', 'yes' if want['recorded'] else 'no'), (o, why, ab, got, want)
                elif name == 'margins':
                    x = r.arrival(v['a'], v['e'], v['d'])
                    near(pg, 'x', x, .051)
                    for i, m in (('m5', 5), ('m8', 8), ('lv', 10)):
                        assert text(pg, i) == ('passes' if x <= m + 1e-9 else 'fails'), (v, i, x)
                elif name == 'startup':
                    judge, wall = flip(pg, 'j'), flip(pg, 'w')
                    start = r.startup(v['r'], judge, wall, v['p'])
                    near(pg, 's', start, .51); near(pg, 'all', (start + 285 / v['r']) / 60, .051)
                    near(pg, 'fit', v['m'] * 60 * v['r'], .51)
                no_bad_text(pg)
                assert pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), name + ' scrolls sideways'
                checks += 1

        # Buttons must reproduce the statements in the lesson.
        def press(name, button, expect):
            pg = pages[name]; pg.reload(); pg.click('#' + button)
            for i, want in expect.items():
                assert want in text(pg, i), (name, button, i, text(pg, i), want)
        press('gohome', 'roomy', {'total': '148.0', 'verdict': 'Go:'})
        press('gohome', 'tight', {'total': '298.0', 'verdict': 'Go:'})
        press('gohome', 'slow', {'verdict': 'Go home'})
        press('stopbtn', 'usual', {'verdict': 'Safe: JAXA'})
        press('stopbtn', 'bad', {'last': 'your old push', 'verdict': 'Unsafe'})
        press('stopbtn', 'fixed', {'last': 'zero'})
        press('lead', 'side', {'p': 'runs', 'e': '0.41', 'verdict': 'does not notice'})
        press('lead', 'slow', {'p': 'waits'})
        press('lead', 'w12', {'l': 'aborts'})
        press('verdict', 'good', {'lg': '3', 'fb': 'no'})
        press('verdict', 'back', {'fb': 'yes', 'rec': 'yes'})
        press('verdict', 'lost', {'lg': '3', 'rec': 'no', 'verdict': 'Wrong log'})
        press('margins', 'edge', {'x': '5.5', 'm5': 'fails', 'm8': 'passes'})
        press('margins', 'mid', {'x': '1.5', 'm5': 'passes'})
        press('margins', 'worst', {'x': '7.4', 'm8': 'passes'})
        press('startup', 'slow', {'s': '241', 'fit': '259', 'verdict': 'full flight alone'})
        press('startup', 'full', {'s': '125', 'verdict': 'still fits'})
        press('startup', 'notes', {'s': '347'})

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
    print(f'PASS: {checks} settings match flow_model.py; presets, {len(LABS)} labs and {len(QUIZ)} quiz questions work.')

if __name__ == '__main__':
    main()
