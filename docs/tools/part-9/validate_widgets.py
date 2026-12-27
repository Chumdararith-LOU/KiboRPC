"""Drive every widget in a real browser and compare it with evidence_model.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evidence_model as r
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/part-9'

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

        names = ('clock', 'cover', 'ticks', 'power', 'noise', 'lag')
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
                if name == 'clock':
                    near(pg, 'w', r.drop_error(v['d'], v['a']), .0051)
                    near(pg, 'r', 190 * (200 - v['d']) / 200, .051)
                elif name == 'cover':
                    share = r.lv3_distance_share(v['h'], v['r'])
                    near(pg, 's', 100 * share, .051); near(pg, 'n', share * 6480, .51)
                elif name == 'ticks':
                    step = int(choose(pg, 's'))
                    count, rate = r.tick_plan(step, v['z'], v['h'])
                    near(pg, 'a', rate, .051); near(pg, 'n', count, 0)
                elif name == 'power':
                    near(pg, 'e', v['s'] * math.sqrt(2 / v['n']), .0051)
                    near(pg, 'p', 100 * r.power(v['n'], v['s'], v['d']), .51)
                    near(pg, 't', 2 * v['n'], 0)
                elif name == 'noise':
                    which = choose(pg, 'w')
                    sigma = r.estimator_noise(which, v['t'], v['p'] / 1000)
                    near(pg, 's', sigma * 1000, .0051); near(pg, 'f', sigma * r.MASS * 1000, .051)
                elif name == 'lag':
                    near(pg, 'f', r.lag_mean(v['t'], v['u'] / 1000) * 1000 if v['u'] else 181, .051)
                no_bad_text(pg)
                assert pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), name + ' scrolls sideways'
                checks += 1

        # Buttons must reproduce the statements in the lesson.
        def press(name, button, expect):
            pg = pages[name]; pg.reload(); pg.click('#' + button)
            for i, want in expect.items():
                assert want in text(pg, i), (name, button, i, text(pg, i), want)
        press('clock', 'none', {'w': '0.00', 'verdict': 'Every line'})
        press('clock', 'mid', {'w': '1.01', 'r': '188.1', 'e': '0.00'})
        press('clock', 'early', {'w': '1.49'})
        press('cover', 'lv3', {'s': '1.2', 'n': '79'})
        press('cover', 'lv1', {'s': '33.0'})
        press('cover', 'tight', {'n': '10'})
        press('ticks', 'code', {'a': '25.0', 'g': '40', 'n': '26', 'verdict': 'Fewer'})
        press('ticks', 'fine', {'a': '29.4', 'n': '30'})
        press('ticks', 'exact', {'a': '25.0', 'verdict': 'You get'})
        press('power', 'notes', {'e': '1.00', 'p': '52', 'verdict': 'coin flip'})
        press('power', 'three', {'e': '6.53'})
        press('power', 'enough', {'p': '80', 'verdict': 'good chance'})
        press('noise', 'a', {'s': '33.31', 'f': '107.1', 'verdict': 'barely'})
        press('noise', 'b', {'s': '2.40', 'f': '7.7'})
        press('noise', 'c', {'s': '0.58', 'f': '1.9', 'verdict': 'baseline'})
        press('lag', 'notes', {'f': '177.4', 'e': '7.7', 'verdict': 'fits'})
        press('lag', 'nolag', {'f': '181.0', 'z': '0.9'})
        press('lag', 'slow', {'f': '163.8', 'verdict': 'stretch'})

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
    print(f'PASS: {checks} settings match evidence_model.py; presets, {len(LABS)} labs and {len(QUIZ)} quiz questions work.')

if __name__ == '__main__':
    main()
