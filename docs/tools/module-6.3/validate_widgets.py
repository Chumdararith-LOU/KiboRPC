"""Drive every widget in a real browser and compare it with leg_model.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
from math import degrees
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import leg_model as m
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.3'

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

        names = ('leg-player', 'short-way', 'count-from-end', 'fan-budget', 'balance')
        pages = {n: open_page(n) for n in names}
        G = m.example(6.39, 179)
        for name, pg in pages.items():
            for trial in range(40):
                v = pick(pg, rng)
                flags = {}
                for key in [e.get_attribute('id') for e in pg.query_selector_all('input[type=checkbox]')]:
                    flags[key] = rng.random() < .5
                    pg.set_checked('#' + key, flags[key])
                set_sliders(pg, v)
                if name in ('leg-player', 'balance'):
                    L = m.example(v['d'], v['deg'])
                    a1, al1, T1, tp, tr = L.scaled
                if name == 'leg-player':
                    a, al, T = (L.acc, L.alpha, L.duration) if flags['bal'] else (a1, al1, T1)
                    t = T * v['pct'] / 100
                    s, sd, _ = m.sample(t, a, m.profile(L.d, m.V_MAX, a))
                    th, _, _ = m.sample(t, al, m.profile(L.ang, m.W_MAX, al))
                    near(pg, 'dur', T, .011); near(pg, 's', s, .011); near(pg, 'v', sd * 100, .11); near(pg, 'head', degrees(th), .7)
                elif name == 'balance':
                    near(pg, 'before', T1, .011); near(pg, 'after', L.duration, .011); near(pg, 'saved', T1 - L.duration, .016); near(pg, 'k', L.k, .0011)
                elif name == 'short-way':
                    g = v['g']; flown = 360 - g if g > 180 else g
                    near(pg, 'flown', flown, .1); near(pg, 'w', math.cos(math.radians(g) / 2), .0006)
                    assert text(pg, 'dir') == ('none' if flown == 0 else 'either' if flown == 180 else 'right' if g > 180 else 'left')
                elif name == 'count-from-end':
                    prof = m.profile(v['dist'], m.V_MAX, v['a'])
                    s, sd, sdd = m.sample(v['t'], v['a'], prof, flags['stop'])
                    near(pg, 's', s, .006); near(pg, 'v', sd * 100, .06); near(pg, 'acc', sdd, .0006); near(pg, 'T', prof[3], .06)
                else:
                    d = G.body_dir(v['f'] / 100)
                    F, T = d * m.MASS * v['a'], m.INERTIA * G.axis * v['al']
                    four = [m.load(x * F, y * T) for x in (1, -1) for y in (1, -1)]
                    for i, want in enumerate(four):
                        near(pg, f'c{i + 1}', want * 100, .06)
                    assert len({text(pg, f'c{i}') for i in (1, 2, 3, 4)}) == 1
                    worst = G.load_of(v['a'], v['al'])
                    near(pg, 'worst', worst * 100, .06); near(pg, 'k', min(1, .8 / worst) if worst else 1, .0011)
                no_bad_text(pg)
                assert pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), name + ' scrolls sideways'
                checks += 1

        # Buttons must reproduce the worked numbers in the lesson.
        def press(name, button, expect):
            pg = pages[name]; pg.reload(); pg.click('#' + button)
            for i, want in expect.items():
                assert want in text(pg, i), (name, button, i, text(pg, i), want)
        press('leg-player', 'goal', {'dur': '37.02', 'verdict': 'finish together'})
        press('leg-player', 'hop', {'dur': '7.68'})
        press('short-way', 'a', {'flown': '90°', 'dir': 'left'})
        press('short-way', 'b', {'flown': '90°', 'dir': 'right', 'w': '-0.707'})
        press('short-way', 'c', {'flown': '179°', 'dir': 'right'})
        press('count-from-end', 'goal', {'T': '37.0', 'phase': 'brake'})
        press('count-from-end', 'late', {'acc': '-0.0218', 'v': '0.0', 'verdict': 'still says brake'})
        press('count-from-end', 'short', {'verdict': 'No cruise'})
        press('fan-budget', 'first', {'worst': '87.9', 'k': '0.911', 'verdict': 'shrink both'})
        press('fan-budget', 'fixed', {'worst': '80.0', 'verdict': 'Inside'})
        press('fan-budget', 'noturn', {'worst': '60.0'})
        press('balance', 'goal', {'before': '42.34', 'after': '37.02', 'saved': '5.32', 'verdict': 'push speeds up', 'k': '0.911', 'push': '0.0149 → 0.0218', 'turn': '0.192 → 0.0091'})
        press('balance', 'hop', {'before': '8.85', 'after': '7.68', 'verdict': 'turn speeds up'})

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
