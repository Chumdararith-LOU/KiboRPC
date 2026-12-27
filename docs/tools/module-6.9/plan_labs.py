"""Recompute every number the lesson, figures, labs and README quote, and fail if one differs.

brake_model.py holds the toys; leg_model.py the fan layout. Neither is your fanctl.py. Needs numpy.
"""
import sys
from math import exp, sqrt, degrees
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import brake_model as b

m, M = b.m, b.M

def near(got, want, tol, what):
    if abs(got - want) > tol:
        raise AssertionError(f'{what}: computed {got}, lesson says {want}')

def main():
    # capacities from the fan layout
    for k in b.CAP:
        near(m.force_cap(b.DIR[k]), b.CAP[k], .0002, 'capacity ' + k)
    # section 3: the pedal
    weak = .95 * b.CAP['weakest'] / M
    near(b.KD * .25, .54, 1e-9, 'asked'); near(weak, .021, .0001, 'weakest braking'); near(b.KD * .25 / weak, 26, .5, '26 times')
    near(weak / b.KD * 100, 1, .05, 'eases off below 1 cm/s')
    # section 4: the timer
    near(.25 / weak, 11.92, .005, 'notes time'); near(.25 / (.95 * b.CAP['x'] / M), 4.7, .05, 'notes nose')
    near(.13 / weak, 6.2, .02, 'notes typical')
    for k, t in (('weakest', 11.5), ('y', 8.3), ('z', 6.9), ('x', 4.8)):
        near(b.brake(b.DIR[k] * .25, b.ZERO)[0], t, .05, 'stop time ' + k)
    near(b.brake(b.WEAK * .25, b.X * .5)[0], 12.8, .05, 'spinning about the nose')
    assert b.brake(b.WEAK * .25, b.Z * .75)[0] > b.BRAKE_MAX_S
    # section 5: gates and drift
    for spin, axis, notes, toy in ((.05, 'x', .57, .51), (.05, 'z', .20, .44), (.163, 'x', 6.0, 6.1), (.75, 'z', 45, 45)):
        near(b.notes_drift(spin, axis), notes, .1 if notes > 10 else .06 if notes > 1 else .006, f'notes drift {spin} {axis}')
        near(b.drift(spin, axis), toy, .5 if toy > 10 else .06 if toy > 1 else .006, f'toy drift {spin} {axis}')
    near(b.drift(.05, 'y'), .44, .006, 'y drift')
    load = lambda axis: float(b.I['xyz'.index(axis)]) * b.KDA * .05 / m.torque_cap(np.eye(3)['xyz'.index(axis)])
    near(load('z'), .36, .01, 'z load'); near(load('y'), .69, .01, 'y load'); near(load('x'), 1.01, .01, 'x load')
    near(b.linear_drift(.02, b.WEAK) * 1000, 9.7, .05, 'slide'); near(.5 * .02 * (.02 / weak) * 1000, 9.5, .05, 'notes slide')
    near(exp(-b.KDA * b.NAV_AGE), .64, .005, '0.64'); near(1 - b.KDA * b.NAV_AGE, .55, 1e-9, '0.55')
    near(1 / exp(-.45), 1.6, .05, '1.6 times'); near(1 / .55, 1.8, .05, '1.8 times')
    # section 6: clipping
    near(np.linalg.norm(b.deliver(b.X * 1.0, b.ZERO)[0]) * 1000, 181, .1, '181 mN')
    for axis, want in ((b.X, 3.03), (b.Y, 4.55), (b.Z, 8.19)):
        F, T, _ = b.deliver(b.ZERO, axis * 1.0)
        near(np.linalg.norm(F), 0, 1e-12, 'no push'); near(float(T @ axis) * 1000, want, .005, 'twist'); near(np.linalg.norm(T) * 1000, want, .005, 'twist only')
    stray = turned = 0.0
    dirs = b.random_directions(6000, 7)
    for size in (1.2, 1.5, 2, 4):
        for d in dirs:
            F, T, _ = b.deliver(b.ZERO, d * m.torque_cap(d) * size)
            stray = max(stray, np.linalg.norm(F)); turned = max(turned, b.angle(T, d))
    assert len(dirs) * 4 == 24000 and stray < 1e-9, stray
    near(turned, 91, .6, 'worst twist turn')
    d = np.array([1.0, 1.0, 0.0]) / sqrt(2)
    T = b.deliver(b.ZERO, d * m.torque_cap(d) * 4)[1]
    near(b.angle(T, b.X), 0, 1e-6, 'x only')
    # section 7: hand-over
    near(M * b.J_KD * .02, .072, .0005, '72 mN'); near(M * b.KD * .02, .139, .0005, '139 mN')
    for speed, want in ((.02, .2), (.03, 22), (.05, 56), (.13, 60)):
        near(b.worst_handover(speed, n=6000)[1], want, .05 if want < 1 else .5, f'push error at {speed}')
    off, _, cliff = b.worst_handover(.02, .05, n=6000)
    near(off, .14, .005, 'push off with spin'); near(cliff, .05, .006, 'cliff share')
    assert b.worst_handover(0, .57, n=6000)[0] < 1e-9
    # section 9
    near((.25 - .02) / weak, 10.97, .006, 'down to 2 cm/s'); near((.25 - .02) / weak + .5, 11.47, .006, 'with hold')
    both = b.brake(b.ZERO, b.Z * .75); only = b.brake(b.ZERO, b.Z * .75, spin_gate=False)
    near(both[0], 2.5, .05, 'both gates'); assert both[2] < .01
    near(only[0], .5, 1e-9, 'speed only'); near(only[2], .57, .005, 'spin left')
    near(b.CAP['weakest'] * 1000, 71, .1, '71 mN')
    # section 10
    assert 3 * 12 + 12 == 48
    near(.9 / (6 / 200), 30, 1e-9, '30 points'); near(165.0 - 164.1, .9, 1e-9, 'gain')
    # labs
    near((.13 - .02) / weak, 5.2, .05, 'lab A'); near((.13 - .02) / weak + .5, 5.7, .05, 'lab A hold')
    near(b.brake(b.WEAK * .13, b.ZERO)[0], 5.8, .05, 'lab A toy')
    alpha = .57 * m.torque_cap(b.X) / float(b.I[0])
    near(alpha, .127, .0005, 'lab B alpha'); near(.01 / (2 * alpha), .039, .0005, 'lab B rad'); near(degrees(.01 / (2 * alpha)), 2.3, .05, 'lab B deg')
    near(.04 * exp(-.45), .026, .0005, 'lab C')
    near(M * b.J_KD * .04, .143, .0005, 'lab D'); near(M * b.J_KD * .04 / b.CAP['y'], 1.4, .05, 'lab D ratio')
    print('PASS: every quoted number recomputes.')

if __name__ == '__main__':
    main()
