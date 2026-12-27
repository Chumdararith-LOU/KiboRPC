"""Recompute every number the lesson, figures, labs and README quote, and fail if one differs.

The toy (wrench_model.py) rebuilds the notes' listings. It is not your fanctl.py. Needs numpy.
"""
import math, sys
from math import degrees, pi, radians, sin, sqrt
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import leg_model as m
import wrench_model as w

MASS, IZ = 3.216, 0.0130568
X, Y, Z = np.eye(3)

def near(got, want, tol, what):
    if abs(got - want) > tol:
        raise AssertionError(f'{what}: computed {got}, lesson says {want}')

def slow_turn(turn, ceiling=None, share=None, seconds=30.0, dt=0.002):
    """One-axis turn with weak torque. ceiling: largest acceleration; share: part of each order delivered."""
    prof = m.profile(radians(turn), 0.5, 0.5)
    th = om = act = a = peak = 0.0
    at3 = None
    for k in range(int(round(seconds / dt))):
        t = k * dt
        if k % 10 == 0:
            s, sd, sdd = m.sample(t, 0.5, prof)
            wc = max(-w.WC_MAX, min(w.WC_MAX, w.KPA / w.KDA * (s - th)))
            a = sdd + w.KDA * (sd + wc - om)
            if ceiling is not None: a = max(-ceiling, min(ceiling, a))
            if share is not None: a *= share
        act += (a - act) * dt / 0.01
        om += act * dt
        th += om * dt
        err = degrees(abs(s - th))
        peak = max(peak, err)
        if at3 is None and t >= 3.0 - 1e-9: at3 = err
    return peak, at3

def main():
    # capacities from the fan layout
    force = [m.force_cap(a) * 1000 for a in (X, Y, Z)]
    torque = [m.torque_cap(a) * 1000 for a in (X, Y, Z)]
    for got, want in zip(force, (181.0, 99.55, 122.2)): near(got, want, 0.06, 'force capacity')
    for got, want in zip(torque, (3.03, 4.55, 8.19)): near(got, want, 0.006, 'torque capacity')
    near(MASS, m.MASS, 1e-9, 'mass')
    # section 4: gains, cap table
    near(w.KP / w.KD, 0.667, 0.0004, 'ratio')
    near(w.KP, 1.2 ** 2, 1e-9, 'kp'); near(w.KD, 2 * 0.9 * 1.2, 1e-9, 'kd')
    for d, asked, cap in ((.03, 2.0, 6), (.09, 6.0, 6), (.175, 11.7, 6), (.50, 33.3, 10.8), (1.65, 110, 20)):
        near(100 * w.KP / w.KD * d, asked, 0.05, f'asked at {d}')
        near(100 * w.return_speed(Y * d, w.ZERO, m.IDENT), cap, 0.05, f'cap at {d}')
    near(.06 / (w.KP / w.KD), .09, 1e-9, 'cap starts')
    def first_d(speed):
        a = w.RET_ETA * m.force_cap(Y) / MASS
        return speed ** 2 / (2 * a) + w.MARGIN
    near(first_d(.06) * 100, 17.5, 0.1, 'curve above floor')
    near(first_d(.2), 1.645, 0.002, 'top speed from')
    a_ret_x = w.RET_ETA * m.force_cap(X) / MASS
    near(.2 ** 2 / (2 * a_ret_x) + w.MARGIN, .92, 0.01, 'top speed along nose')
    on, off = w.fly(cap=True), w.fly(cap=False)
    near(on['peak_speed'] * 100, 8.8, .05, 'speed with cap'); near(off['peak_speed'] * 100, 13.2, .05, 'speed without')
    near(on['over'] * 1000, .1, .06, 'overshoot with'); near(off['over'] * 1000, 111, .5, 'overshoot without')
    near(on['settle'], 7.5, .06, 'settle with'); near(off['settle'], 11.2, .06, 'settle without')
    # section 5: trim
    near(w.I_MAX * MASS * 1000, 64.3, .05, 'ceiling force')
    near(11.9 / 1000 / MASS, .0037, .00001, 'need')
    near(w.I_MAX * MASS * 1000 / 11.9, 5.4, .05, 'ceiling/need'); near(w.I_MAX * MASS * 1000 / 140, .46, .005, 'ceiling/pulse')
    near(.0037 / (w.KI * .01), .925, 1e-9, 'fill time')
    # section 6: frames
    r = 2 * .5 * sin(radians(15))
    near(r, .259, .0005, 'skip wr'); near(w.KDA * r, 1.165, .0005, 'false order'); near(w.KDA * r / .5, 2.3, .05, 'times plan')
    near(2 * .5 * sin(radians(.5)), .0087, .0001, 'alr at 1 deg')
    q, qr = m.IDENT, m.from_axis(Z, radians(30))
    wr = np.array([.5, 0, 0])
    conv = m.rotate(m.qconj(q), m.rotate(qr, wr))
    near(np.linalg.norm(conv - wr), r, 1e-9, 'conversion, across axis')
    near(np.linalg.norm(m.rotate(qr, Z * .5) - Z * .5), 0, 1e-12, 'conversion, along axis')
    # the listing uses alr as it is
    _, T = w.ask(w.ZERO, w.ZERO, qr, w.ZERO, (w.ZERO, w.ZERO, w.ZERO, qr, w.ZERO, X * .5), cap=True)
    near(T[0] / m.INERTIA[0], .5, 1e-9, 'alr added unconverted')
    I = m.INERTIA
    def worst_gyro(rates):
        return max(float(np.linalg.norm(np.cross(v, I * v))) for v in rates) * 1000
    pairs = [np.eye(3)[i] * .5 + np.eye(3)[j] * .5 for i, j in ((0, 1), (0, 2), (1, 2))]
    near(worst_gyro(pairs), .235, .0006, 'gyro, two axes')
    near(worst_gyro([v / sqrt(2) for v in pairs]), .117, .0006, 'gyro, total .5')
    near(.235 / torque[0] * 100, 7.8, .05, 'share of x torque')
    # section 7: limiter
    near(w.SHARE * w.LOAD_MAX, .57, 1e-12, 'share')
    near(.38 * 71.0, 27.0, .05, 'guarantee'); near(.38 * 71.0 / 11.9, 2.3, .05, 'times disturbance')
    rng = np.random.default_rng(1)
    for _ in range(2000):
        F, T = rng.normal(size=3), rng.normal(size=3) * .03
        F, T = F * rng.uniform(0, 3), T * rng.uniform(0, 3)
        Fs, Ts = w.limit(F, T)
        assert w.load(Fs, Ts) <= w.LOAD_MAX + 1e-9
        if w.load(F, T) > w.LOAD_MAX:
            assert np.linalg.norm(Fs) / np.linalg.norm(F) * w.load(F, w.ZERO) >= min(.38, w.load(F, w.ZERO)) - 1e-6, '38%'
    for turn, wants in ((90, (7, 19, 79)), (180, (6, 14, 152))):
        for order, want in zip(('turn', 'push', 'push-all'), wants):
            start = (0, .5, 0) if turn == 90 else (0, 1.5, 0)
            near(w.fly(start=start, order=order, turn=turn, seconds=30)['peak_att'], want, .6, f'{order} {turn}')
    peak, at3 = slow_turn(90, ceiling=.15)
    near(at3, 33, .6, '30% at 3 s')
    near(slow_turn(180, ceiling=.15)[0], 72, .6, '30% on 180')
    near(slow_turn(90, share=.3)[0], 8.6, .1, '30% of each order')
    near(.5 * .35 * 9 * 180 / pi, 90.2, .1, 'notes table')
    for load, sent in ((.949, 7.77), (.951, 4.67)):
        _, T = w.limit(w.ZERO, Z * load * torque[2] / 1000)
        near(T[2] * 1000, sent, .006, f'torque at load {load}')
    hold_now = w.fly(start=(0, 0, 0), turn=90, seconds=20)['settle']
    hold_spare = w.fly(start=(0, 0, 0), turn=90, order='spare', seconds=20)['settle']
    assert abs(hold_now - hold_spare) < .1, (hold_now, hold_spare)
    # section 8
    assert 100 * 99 // 10000 == 0
    # section 9
    F, T = w.ask(Y * -.03, w.ZERO, m.IDENT, w.ZERO, w.hold())
    near(F[1] * 1000, 139, .5, 'A asked'); near(w.load(F, T), 1.40, .005, 'A load')
    near(w.limit(F, T)[0][1] * 1000, 94.6, .05, 'A sent'); near(.95 * force[1], 94.6, .05, 'A rule')
    near(.95 * force[1] / 1000 / (MASS * w.KD * w.KP / w.KD), .0204, .0003, 'saturates from 2.0 cm')
    near(w.return_speed(Y * .5, w.ZERO, m.IDENT), .108, .0005, 'B cap')
    F, T = w.ask(Y * -.5, w.ZERO, m.IDENT, w.ZERO, w.hold())
    near(F[1] * 1000, 749, .5, 'B asked'); near(w.limit(F, T)[0][1] * 1000, 94.6, .05, 'B sent')
    F, T = w.ask(w.ZERO, w.ZERO, m.IDENT, w.ZERO, w.hold(m.from_axis(Z, pi / 2)))
    near(w.KPA / w.KDA * pi / 2, 2.18, .005, 'C asked speed'); near(T[2] * 1000, 11.75, .006, 'C torque')
    near(w.load(F, T), 1.43, .005, 'C load'); near(w.limit(F, T)[1][2] * 1000, 4.67, .006, 'C sent')
    near(w.KPA / w.KDA, 1.389, .0005, 'turn ratio')
    # section 10
    near(sqrt(.95), .9747, .00005, 'duty')
    near(279.1 - 158.2, 120.9, .05, 'time gap'); near(162.0 - 117.7, 44.3, .05, 'points gap')
    # labs
    F, T = w.ask(Y * -.12, w.ZERO, m.IDENT, w.ZERO, w.hold())
    near(F[1] * 1000, 417, .5, 'lab A'); near(w.limit(F, T)[0][1] * 1000, 94.6, .05, 'lab A sent')
    near(w.KP / w.KD * .12, .08, 1e-9, 'lab A speed')
    F, T = w.ask(w.ZERO, w.ZERO, m.IDENT, w.ZERO, w.hold(m.from_axis(Z, radians(5))))
    near(radians(5), .0873, .00005, 'lab B angle'); near(w.KPA / w.KDA * radians(5), .121, .0005, 'lab B speed')
    near(T[2] * 1000, 7.12, .006, 'lab B torque'); near(w.load(F, T), .87, .005, 'lab B load')
    near(.0037 / (w.KI * .02), .46, .003, 'lab C'); near(w.I_MAX / (w.KI * .02), 2.5, 1e-9, 'lab C full')
    r = 2 * .5 * sin(radians(5))
    near(r, .087, .0005, 'lab D rate'); near(r * w.KDA, .39, .003, 'lab D order'); near(r * w.KDA / .5 * 100, 78, .6, 'lab D share')
    print('PASS: every quoted number recomputes.')

if __name__ == '__main__':
    main()
