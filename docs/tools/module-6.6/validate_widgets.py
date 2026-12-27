"""Drive every widget in a real browser and compare it with loop_model.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
from math import cos, sin, radians
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loop_model as m
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.6'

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

def rep(v0, acc, quad):
    p, v = 0.0, v0
    for a in acc:
        p, v = p + v * .02 + (.5 * a * .02 ** 2 if quad else 0), v + a * .02
    return p * 1000, v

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

        pages = {n: open_page(n) for n in ('delay', 'replay', 'wish', 'ledger', 'loop')}
        for name, pg in pages.items():
            for trial in range(40):
                v = pick(pg, rng)
                flags = {}
                for key in [e.get_attribute('id') for e in pg.query_selector_all('input[type=checkbox]')]:
                    flags[key] = rng.random() < .5
                    pg.set_checked('#' + key, flags[key])
                set_sliders(pg, v)
                if name == 'delay':
                    mm = (v['v'] * .1 * v['ms'] / 100 + .5 * v['a'] * (v['ms'] / 1000) ** 2) * 1000
                    deg = math.degrees(v['w'] * v['ms'] / 1000)
                    near(pg, 'mm', mm, .006); near(pg, 'pm', mm * 2, .6); near(pg, 'deg', deg, .006); near(pg, 'pd', deg / 6 * 100, .6)
                    near(pg, 'pp', math.degrees(m.crossover(m.KP, m.KD)[0] * v['ms'] / 1000), .06)
                    near(pg, 'pt', math.degrees(m.crossover(6.25, 4.5)[0] * v['ms'] / 1000), .06)
                elif name == 'replay':
                    acc = [v['a1']] * 2 + [v['a2']] * 3
                    full, speed = rep(v['v0'], acc, True)
                    pm, _ = m.replay([(.02 * i, a) for i, a in enumerate(acc)], 0, .1, 0, v['v0'])
                    assert abs(pm * 1000 - full) < 1e-9
                    cut = rep(v['v0'], acc, False)[0]
                    near(pg, 'moved', full if flags['quad'] else cut, .0006); near(pg, 'speed', speed, .00006)
                    near(pg, 'raw', abs(full), .006); near(pg, 'lost', abs(full - cut), .0006)
                elif name == 'wish':
                    lim = lambda x: max(-v['c'], min(v['c'], x))
                    real = lim(v['w'])
                    near(pg, 'sent', real, .0006); near(pg, 'dv', abs(v['w'] - real) * 100, .06)
                    near(pg, 'o1', lim(v['base'] - m.KD * .1 * real), .00006); near(pg, 'o2', lim(v['base'] - m.KD * .1 * v['w']), .00006)
                elif name == 'ledger':
                    lag = v['a'] * .001 * 1000
                    push = .5 * (v['f'] / 1000 / 3.216) * .01 * 1000
                    wait = 0 if flags['stamp'] else v['v'] * v['gap']
                    near(pg, 'lag', lag, .0006); near(pg, 'push', push, .0006); near(pg, 'wait', wait, .006)
                    big = max(lag, push, wait)
                    if big > 0:
                        near(pg, 'ratio', (v['v'] * .1 + .5 * v['a'] * .01) * 1000 / big, .6)
                elif name == 'loop':
                    kw = dict(nav_ms=int(v['nav']), delay_ms=int(v['dl']), scale=v['sc'])
                    r = [m.fly(mode, **kw) for mode in ('none', 'now', 'stamp')]
                    for i, x in enumerate(r):
                        near(pg, f't{i}', x['track'] * 1000, .06)
                    near(pg, 'e1', r[1]['est'] * 1000, .006); near(pg, 'end', r[1]['at_end'] * 1000, .006)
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
        press('delay', ['cruise'], {'mm': '25.00', 'pm': '50%', 'deg': '2.86', 'pd': '48%', 'pp': '12.9', 'pt': '26.9'})
        press('delay', ['speeding'], {'mm': '25.17'})
        press('delay', ['parked'], {'mm': '0.00', 'verdict': 'still true'})
        press('delay', ['twice'], {'mm': '50.00', 'verdict': 'whole margin'})
        press('replay', ['notes'], {'moved': '20.170', 'speed': '0.2034', 'lost': '0.034'})
        press('replay', ['coast'], {'moved': '20.000', 'speed': '0.2000'})
        press('wish', ['notes'], {'sent': '0.030', 'dv': '2.0', 'o1': '0.0135', 'o2': '0.0092'})
        press('wish', ['deep'], {'o1': '0.0220', 'o2': '0.0220', 'verdict': 'the same'})
        press('wish', ['brake'], {'o1': '-0.0115', 'o2': '-0.0158'})
        press('wish', ['free'], {'verdict': 'Nothing was cut'})
        press('ledger', ['notes'], {'lag': '0.034', 'push': '0.218', 'wait': '12.50', 'ratio': '2 to 1', 'verdict': 'waiting pose'})
        press('ledger', ['jaxa'], {'wait': '1.25'})
        press('ledger', ['rest'], {'verdict': 'Nothing left'})
        press('loop', ['true', 'hz20'], {'t0': '31.8', 't1': '5.5', 't2': '0.3'})
        press('loop', ['true', 'hz200'], {'t0': '26.5', 't1': '0.3', 't2': '0.3'})
        press('loop', ['lies'], {'t0': '55.4', 't1': '31.7'})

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
    print(f'PASS: {checks} random slider states match loop_model.py; presets, {len(LABS)} labs and {len(QUIZ)} quiz questions work.')

if __name__ == '__main__':
    main()
