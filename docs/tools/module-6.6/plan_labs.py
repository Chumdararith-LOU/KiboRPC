"""Recompute every number the lesson, figures, labs and README quote, and fail if one differs."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loop_model as m

TAU, FAN = m.NAV_DELAY, 3.216

def near(got, want, tol, what):
    if abs(got - want) > tol:
        raise AssertionError(f'{what}: computed {got}, lesson says {want}')

def recoveries():
    """360 returns to a fixed target: how much does recording the wish change?"""
    over = settle = 0.0
    n = 0
    for nav in (5, 50):
        for amax in (.011, .022, .0563):
            for i in range(60):
                d = .025 * (i + 1)
                a, b = (m.fly('now', nav, amax=amax, d=d, step=True, record=r) for r in ('sent', 'wish'))
                over = max(over, abs(a['over'] - b['over']) * 1000)
                settle = max(settle, abs(a['home'] - b['home']))
                n += 1
    return n, over, settle

def main():
    # section 1 and 3
    near(.25 * TAU * 1000, 25.0, 1e-9, 'cruise error')
    near((.25 * TAU + .5 * .034 * TAU ** 2) * 1000, 25.17, 1e-9, 'speeding-up error')
    near(math.degrees(.5 * TAU), 2.865, .001, 'turn error')
    near(25 / 50, .5, 1e-9, 'half'); near(math.degrees(.05) / 6, .48, .003, '48%')
    for wn, kp, kd, note, cross, pm in ((1.2, m.KP, m.KD, 6.9, 12.9, 61), (2.5, 6.25, 4.5, 14.3, 26.9, 47)):
        near(math.degrees(wn * TAU), note, .05, 'phase at natural frequency')
        w, margin = m.crossover(kp, kd)
        near(math.hypot(kp, kd * w) / w ** 2, 1, 1e-9, 'gain at crossover')
        near(math.degrees(w * TAU), cross, .05, 'phase at crossover')
        near(margin - math.degrees(w * TAU), pm, .6, 'phase margin left')
    # parked: the delay is a moving error
    for nav in (5, 50):
        for mode in ('none', 'now'):
            assert m.fly(mode, nav)['at_end'] < .0003, 'at rest'
    # section 4
    assert round(TAU / .02) == 5 and round((TAU + .2) / .02) == 15
    # section 5
    hist = [(0.02 * i, .034) for i in range(5)]
    for t, speed, moved in ((0, .2000, 0.00), (.02, .2007, 4.01), (.06, .2020, 12.06), (.1, .2034, 20.17)):
        p, v = m.replay([h for h in hist if h[0] < t], 0, t, 0, .2)
        near(v, speed, .00005, 'replay speed'); near(p * 1000, moved, .005, 'replay distance')
    bias = .00706
    near(bias * TAU * 1000, .7, .01, 'bias in position')
    near(.5 * .034 * TAU ** 2 * 1000, .17, .0001, 'acceleration term')
    cut = sum(.5 * .034 * .02 ** 2 for _ in range(5)) * 1000
    near(cut, .034, .0001, 'dropped term')
    # turn integration uses the rate at the start of each step
    alpha = .5 ** 2 * (.02 / .02)  # worst turn acceleration used by the notes, rad/s^2
    near(math.degrees(.5 * .0 + 5 * .5 * alpha * .02 ** 2), .0143, .02, 'attitude step')
    # section 6
    near(.02 * TAU * 1000, 2, 1e-9, 'velocity slip'); near(m.KD * .002, .0043, .00005, 'slip in command'); near(m.KD * .002 / .03, .14, .005, '14%')
    for w, a, deg in ((.5, .0172, .099), (.5 / math.sqrt(2), .0086, .049)):
        near(.069 * w * w, a, .0001, 'gyro term'); near(math.degrees(.069 * w * w * TAU), deg, .001, 'gyro slip')
    near(math.hypot(.5, .5), .71, .005, 'total rate')
    n, over, settle = recoveries()
    assert n == 360 and over < .1 and settle < .01, (n, over, settle)
    a, b = (m.fly('now', 5, amax=.022, d=.5, step=True, record=r) for r in ('sent', 'wish'))
    near(a['vel_est'] * 1000, .2, .1, 'speed error, sent'); near(b['vel_est'] * 1000, 16, 1, 'speed error, wished')
    # the three cases in the wish figure
    for w, cap, base, sent, wished in ((.43, .022, .43, .022, .022), (.05, .03, .02, .0135, .0092), (.05, .03, -.005, -.0115, -.0158)):
        lim = lambda x: max(-cap, min(cap, x))
        near(lim(base - m.KD * TAU * lim(w)), sent, .00006, 'sent order'); near(lim(base - m.KD * TAU * w), wished, .00006, 'wished order')
    # section 7
    lag = .034 * .01 * TAU * 1000
    push = .5 * (.14 / FAN) * TAU ** 2 * 1000
    wait = .25 * .05 * 1000
    near(lag, .034, .0001, 'fan lag'); near(push, .22, .003, 'push'); near(wait, 12.5, 1e-9, 'waiting pose')
    near(25.17 / lag, 740, 1, '740'); near(25.17 / push, 115, 1, '115'); near(25.17 / wait, 2, .02, '2'); near(wait / lag, 370, 3, '370')
    ages = [100 + t // 20 * 20 - t // 20 * 20 // 50 * 50 for t in range(0, 400)]
    assert min(ages) == 100 and max(ages) == 140, (min(ages), max(ages))
    near(.25 * .005 * 1000, 1.25, 1e-9, '200 Hz gap')
    # section 9
    for mode, a20, a200 in (('none', 31.8, 26.5), ('now', 5.5, .3), ('stamp', .3, .3)):
        near(m.fly(mode, 50)['track'] * 1000, a20, .05, mode + ' 20 Hz'); near(m.fly(mode, 5)['track'] * 1000, a200, .05, mode + ' 200 Hz')
    near(5.5 / .3, 16, 3, 'how many times better')
    near(m.fly('now', 50)['track'] / m.fly('stamp', 50)['track'], 16, 1.5, 'times better')
    # section 10
    scale = .85 / 1.15
    near(scale, .739, .0005, 'true over computed'); near(1 - scale, .26, .002, 'less'); near(1 / scale - 1, .35, .004, 'too big')
    near(.034 * .261 / (scale * 1.44) * 1000, 8.3, .05, 'weak fan error')
    for t, score in ((219.0, 139.7), (151.4, 164.5)):
        near(110 * (1 + (300 - t) / 300), score, .05, 'score')
    near(219 / 151.4, 1.45, .005, 'slower')
    for sc, delay, with_p, without in ((1, 100, 5.5, 31.8), (scale, 100, 12.8, 30.7), (1, 200, 32.2, 58.6), (scale, 200, 31.7, 55.4)):
        near(m.fly('now', scale=sc, delay_ms=delay)['track'] * 1000, with_p, .05, 'lies with'); near(m.fly('none', scale=sc, delay_ms=delay)['track'] * 1000, without, .05, 'lies without')
    # labs
    near(.15 * TAU * 1000, 15, 1e-9, 'lab A'); near(math.degrees(.3 * TAU), 1.72, .005, 'lab A heading'); near(1.72 / 6, .29, .005, 'lab A share')
    p, v = m.replay([(0, -.02)], 0, TAU, 0, .10)
    near(p * 1000, 9.9, 1e-9, 'lab B'); near(v, .098, 1e-9, 'lab B speed')
    near((.080 - .056) * TAU * 1000, 2.4, 1e-9, 'lab C'); near(m.KD * .0024, .0052, .00005, 'lab C pull')
    near(.2 * .030 * 1000, 6, 1e-9, 'lab D')
    print('PASS: every quoted number recomputed; 360 recoveries: overshoot differs by at most '
          f'{over:.3f} mm, settle time by {settle:.3f} s.')

if __name__ == '__main__':
    main()
