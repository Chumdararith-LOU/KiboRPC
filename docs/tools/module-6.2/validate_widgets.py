"""Drive every widget in a real browser and compare it with control_labs.py.

Needs: pip install playwright && playwright install chromium
"""
import math, random, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import control_labs as m
from build_widgets import LABS, QUIZ

W = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.2'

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

        names = ('spring-damper', 'one-tick', 'map-follow', 'bucket', 'knock-back', 'orbit')
        pages = {n: open_page(n) for n in names}
        for name, pg in pages.items():
            for trial in range(40):
                v = pick(pg, rng)
                flags = {}
                for key in [e.get_attribute('id') for e in pg.query_selector_all('input[type=checkbox]')]:
                    flags[key] = rng.random() < .5
                    pg.set_checked('#' + key, flags[key])
                set_sliders(pg, v)
                if name == 'spring-damper':
                    r = m.step_metrics(v['wn'] ** 2, 2 * v['z'] * v['wn'], v['lag'] / 1000)
                    near(pg, 'past', r['overshoot'] * 10, .006)
                    if r['settle'] <= 19.9:
                        near(pg, 'settle', r['settle'], .006)
                    else:
                        assert text(pg, 'settle') == 'not in 20 s'
                    if r['rise'] is not None:
                        near(pg, 'rise', r['rise'], .006)
                elif name == 'one-tick':
                    r = m.one_tick(v['e'] / 100, v['v'] / 100, v['ar'], v['cap'])
                    near(pg, 'asked', r['asked'] * 100, .06); near(pg, 'lid', r['vc'] * 100, .06)
                    near(pg, 'a', r['a'], .0006); near(pg, 'f', r['force'] * 1000, .6); near(pg, 'sent', r['scale'] * 100, .6)
                elif name == 'map-follow':
                    r = m.follow(v['ar'], flags['usea'], flags['usev'])
                    near(pg, 'behind', r['behind'] * 100, .006); near(pg, 'past', r['past'] * 100, .006)
                elif name == 'bucket':
                    r = m.windup('bucket' if flags['lid'] else 'pour', v['ki'], v['held'] / 100, v['secs'], T=v['secs'] + 200)
                    near(pg, 'past', r['past'] * 100, .006)
                    if r['home'] <= 199.9:
                        near(pg, 'home', r['home'], .06)
                elif name == 'knock-back':
                    for mode in ('none', 'fixed', 'curve'):
                        r = m.knock(v['d'] / 100, v['push'] / 1000, mode, v['eta'])
                        near(pg, mode, r['past'] * 100, .06)
                        if mode == 'curve' and r['home'] <= 59.9:
                            near(pg, 'home', r['home'], .06)
                else:
                    r = m.orbit(v['start'] / 100, v['lag'] / 1000, v['delay'], v['noise'] / 100, flags['cap'])
                    near(pg, 'size', r['tail_max'] * 100, .02)
                no_bad_text(pg)
                assert pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), name + ' scrolls sideways'
                checks += 1

        # Buttons must reproduce the worked numbers in the lesson.
        def press(name, button, expect):
            pg = pages[name]; pg.reload(); pg.click('#' + button)
            for i, want in expect.items():
                assert want in text(pg, i), (name, button, i, text(pg, i), want)
        press('spring-damper', 'notes', {'past': '0.01 cm', 'rise': '2.39', 'settle': '3.92'})
        press('spring-damper', 'ring', {'past': '10.0', 'verdict': 'does not settle'})
        press('spring-damper', 'jaxa', {'kp': None} if False else {'gains': '0.62 and 1.12'})
        press('one-tick', 'trace', {'asked': '6.7', 'lid': '6.0', 'a': '0.086', 'f': '278', 'sent': '65%'})
        press('one-tick', 'small', {'lid': '0.7', 'f': '46', 'sent': '100%'})
        press('one-tick', 'jump', {'asked': '66.7', 'lid': '20.0'})
        press('map-follow', 'full', {'behind': '0.05', 'verdict': 'within'})
        press('map-follow', 'noa', {'behind': '2.04', 'past': '2.04'})
        press('map-follow', 'none', {'behind': '28.59'})
        press('bucket', 'pour', {'past': '1.39', 'home': '49.8'})
        press('bucket', 'full', {'past': '1.18', 'home': '10.3'})
        press('knock-back', 'lesson', {'none': '10.4', 'fixed': '0.0', 'curve': '0.0', 'home': '8.8'})
        press('knock-back', 'greedy', {'curve': '8.7', 'verdict': 'promised too much'})
        press('orbit', 'v20', {'size': '0.06', 'verdict': 'settles'})
        press('orbit', 'v21', {'size': '0.06', 'verdict': 'settles'})
        press('orbit', 'slow', {'size': '2.61', 'verdict': 'wobbling'})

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
    print(f'PASS: {checks} random slider states match control_labs.py; presets, {len(LABS)} labs and {len(QUIZ)} quiz questions work.')

if __name__ == '__main__':
    main()
