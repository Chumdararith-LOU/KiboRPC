"""Recompute every number the lesson, figures, labs and README quote, and fail if one differs.

return_model.py is a one-axis toy; wrench_model.py is the 3D toy from Module 6.7. Neither is your
fanctl.py. Needs numpy.
"""
import sys
from math import sqrt
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import leg_model as m
import wrench_model as w
import return_model as r

M = r.MASS

def near(got, want, tol, what):
    if abs(got - want) > tol:
        raise AssertionError(f'{what}: computed {got}, lesson says {want}')

def main():
    # capacities from the fan layout
    X, Y, Z = np.eye(3)
    for axis, key in ((X, 'x'), (Y, 'y'), (Z, 'z')):
        near(m.force_cap(axis), r.CAP[key], .0001, 'capacity ' + key)
    weak = np.array([-0.3922, 0.7131, 0.5811])
    near(m.force_cap(weak), r.CAP['weakest'], .0002, 'weakest capacity')
    near(1.2 ** 2, r.KP, 1e-9, 'kp'); near(2 * .9 * 1.2, r.KD, 1e-9, 'kd')
    # section 3: sideways table and directions
    for d, asked, cap in ((.15, 10.0, 6), (.42, 28.0, 9.8), (.56, 37.3, 11.5), (1.0, 66.7, 15.5), (2.0, 133, 20)):
        near(100 * r.KP / r.KD * d, asked, .4, f'asked {d}'); near(100 * r.cap_speed(d, r.CAP['y']), cap, .05, f'cap {d}')
    for key, v in (('x', 20), ('y', 15.5), ('weakest', 13.1)):
        near(100 * r.cap_speed(1.0, r.CAP[key]), v, .05, 'cap at 1 m ' + key)
    # section 4: crossovers
    for key, floor, ceil in (('weakest', .23, 2.30), ('y', .18, 1.65), ('z', .15, 1.35), ('x', .11, .92)):
        near(r.d_floor(r.CAP[key]), floor, .006, 'floor ' + key); near(r.d_ceil(r.CAP[key]), ceil, .006, 'ceiling ' + key)
    near(r.VC_MAX / (r.KP / r.KD), .09, 1e-9, 'spring below 9 cm')
    # section 5
    k = r.KP / r.KD
    near(k * k * .1, .044, .0006, 'linear at 10 cm'); near(k * k * 1.0, .444, .001, 'linear at 1 m')
    near(r.QUIET * r.CAP['y'] / M, .029, .0005, 'most braking'); near(k * k / (r.QUIET * r.CAP['y'] / M), 15, .2, '15 times')
    near(.4 * r.CAP['weakest'] / M / r.KD * 1000, 4.1, .05, 'lag behind the curve')
    weakc = r.CAP['weakest']
    for d, old, new, saved, notes_new, notes_saved in ((.56, 10.0, 9.3, .8, 8.06, 1.27), (1.0, 17.4, 13.7, 3.6, 11.93, 4.74)):
        a, b = r.run(d, weakc, 0)['settle'], r.run(d, weakc)['settle']
        near(a, old, .06, 'old time'); near(b, new, .06, 'curve time'); near(a - b, saved, .06, 'saved')
        acc = .4 * weakc / M
        floor = r.d_floor(weakc)
        formula = sqrt(2 * (d - .03) / acc) - sqrt(2 * (floor - .03) / acc) + floor / .06
        near(formula, notes_new, .02, 'notes formula'); near(d / .06 - formula, notes_saved, .02, 'notes saving')
        assert a - b < d / .06 - formula, 'the notes saving is an upper bound here'
    near(r.run(.15, r.CAP['y'], 0)['settle'] - r.run(.15, r.CAP['y'])['settle'], 0, .005, 'no gain at 15 cm')
    # section 6: budget
    near(.95 * .6, .57, 1e-12, 'turn share'); near(.95 - .57, r.HOT, 1e-12, 'push share')
    for eta, share, R in ((.4, .95, .42), (.4, .38, 1.05), (.65, .95, .68), (.65, .38, 1.71)):
        near(eta / share, R, .006, 'R')
    rng = np.random.default_rng(1)
    for axis, key in ((X, 'x'), (Y, 'y'), (Z, 'z'), (weak, 'weakest')):
        axis = axis / np.linalg.norm(axis)
        shares = []
        for _ in range(1500):
            T = rng.normal(size=3)
            T = T * (.57 / m.load(np.zeros(3), T))
            F, _ = w.limit(axis * m.force_cap(axis), T)
            shares.append(np.linalg.norm(F) / m.force_cap(axis))
        if key == 'weakest':
            assert min(shares) > .445, min(shares)
        else:
            near(min(shares), .38, .001, 'share min'); near(max(shares), .38, .001, 'share max')
    near(.45 * r.CAP['weakest'] * 1000, 32, .2, 'weakest push with a full turn')
    # section 7: overshoot
    near(r.formula_at_speed(1.0, .65 / .38), .66, .005, '66 cm'); near(r.formula_at_speed(2.0, .65 / .38), 1.37, .005, '137 cm')
    near(r.formula_from_rest(1.0, .65 / .38), .22, .006, '22 cm')
    near(r.formula_at_speed(2.0, .4 / .38), .074, .001, '7 cm'); near(.4 / .38 * .03 / (.4 / .38 - 1), .6, .005, '0.6 m')
    for d, new, bold, old in ((.56, 7, 12, 7), (1.0, 7, 24, 7), (2.0, 8, 51, 7)):
        near(100 * r.run(d, share=r.HOT)['over'], new, .5, f'0.40 at {d}')
        near(100 * r.run(d, eta=.65, vmax=.25, share=r.HOT)['over'], bold, .5, f'0.65 at {d}')
        near(100 * r.run(d, eta=0, share=r.HOT)['over'], old, .5, f'old at {d}')
    a_hot = r.HOT * .0996 / M
    near(.06 ** 2 / (2 * a_hot), .15, .005, 'floor stopping distance')
    # the 3D toy: a real turn error and spin settle before the robot brakes
    worst = 0.0
    for deg, spin in ((90, 0), (90, -.5), (150, -.5), (180, 0)):
        for eta, vmax in ((.4, .2), (.65, .25)):
            worst = max(worst, w.fly(start=(0, 1.0, 0), deg=deg, spin=spin, seconds=40, eta=eta, vmax=vmax)['over'])
    assert worst < .01, worst
    # section 8
    near(1.8 / .06, 30, 1e-9, '30 s')
    for key, simple, peak in (('z', .96, 1.33), ('y', 1.81, 2.82), ('weakest', 2.89, 6.09)):
        near(r.textbook(r.CAP[key]), simple, .01, 'notes distance ' + key); near(r.pulse(r.CAP[key])['peak'], peak, .006, 'toy peak ' + key)
    p = r.pulse(r.CAP['y'])
    near(p['speed'], .23, .005, 'speed at pulse end'); near(p['cross'], 16.4, .06, 'abort time')
    near(p['peak'] - p['at_end'], .92, .02, 'almost a metre')
    # section 9
    for d, eta, v in ((.56, .4, 11.5), (1.0, .4, 15.5), (1.0, .65, 19.8)):
        near(100 * sqrt(2 * eta * .0996 / M * (d - .03)), v, .05, f'curve speed {d}')
    near(.4 * .0996 / M, .01239, .000005, 'assumed'); near(.65 * .0996 / M, .0201, .00005, 'bold assumed'); near(a_hot, .0118, .00005, 'real')
    near(2 * .65 * .0996 / M * .97 / (2 * a_hot), 1.66, .005, 'stop distance')
    near(r.run(1.0, eta=0)['settle'], 17.0, .06, 'old 1 m'); near(r.run(1.0)['settle'], 11.9, .06, 'curve 1 m')
    # section 10
    for d, t in ((.15, 2.5), (.42, 7.0), (.56, 9.3)):
        near(d / .06, t, .05, 'return at 6')
    near(8.8 + 10.3 + 8.8, 28, .15, 'W7 total')
    for key, total in (('weakest', 1.0), ('y', 2.2), ('z', 3.0), ('x', 4.8)):
        got = sum(r.run(d, r.CAP[key], 0)['settle'] - r.run(d, r.CAP[key])['settle'] for d in (.15, .42, .56))
        near(got, total, .06, 'saved on three legs ' + key)
    near(1.2 / .367, 3.3, .05, 'points to seconds')
    near(r.formula_at_speed(.785, .4 / .38), .01, .001, 'W8 formula')
    assert r.run(.785)['over'] < .001
    near(100 * r.run(.785, share=r.HOT)['over'], 7, .5, 'W8 with a full turn')
    # not covered
    near(.05 * .2 * 1000, 10, 1e-9, 'late report'); near(.01 * .2 * 1000, 2, 1e-9, 'fan lag')
    # labs
    near(100 * r.cap_speed(.42, .0996), 9.8, .05, 'lab A'); near(.4 * .1222 / M, .0152, .00005, 'lab B a')
    near(.06 ** 2 / (2 * .4 * .1222 / M), .118, .0006, 'lab B d'); near(r.d_floor(r.CAP['z']), .15, .003, 'lab B')
    near(.5 / .38, 1.32, .005, 'lab C R'); near(r.formula_at_speed(1.0, .5 / .38), .28, .005, 'lab C')
    print('PASS: every quoted number recomputes.')

if __name__ == '__main__':
    main()
