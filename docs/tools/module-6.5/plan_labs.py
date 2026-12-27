"""Check every number that the Module 6.5 lesson states. Run: python3 plan_labs.py (needs numpy, about 1 minute)."""
from math import pi, degrees
import numpy as np
import leg_model as m

KW = {'A': dict(d=3.0, deg=90), 'B': dict(d=0.5, deg=170, axis=(1, 0, 0), direction=(0, 1, 0))}

def legs(name):
    """(v2.1 leg, balanced leg) for a worked example."""
    return m.example(**KW[name], balance=False), m.example(**KW[name])

def caps(leg):
    return 0.8 * leg.cap / m.MASS, 0.8 * m.torque_cap(leg.axis) / leg.inertia

def demand(leg, T):
    """(push acceleration, turn acceleration) needed to finish both in T seconds."""
    return m.need(leg.d, m.V_MAX, T), m.need(leg.ang, m.W_MAX, T)

def hunt(leg, tries, hi):
    """The first halvings of the deadline search: (lo, hi, mid, fits) rows."""
    a_cap, al_cap = caps(leg)
    lo, rows = 0.0, []
    for _ in range(tries):
        mid = 0.5 * (lo + hi)
        a, al = demand(leg, mid)
        ok = a <= a_cap and al <= al_cap and leg.load_of(a, al) <= m.PLAN_LOAD
        rows.append((lo, hi, mid, ok))
        lo, hi = (lo, mid) if ok else (mid, hi)
    return rows

def random_legs(n=1000, seed=65):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        p = rng.uniform([-2, -2, -1], [2, 2, 1])
        yield (0, 0, 0), m.random_quat(rng), p, m.random_quat(rng)

def durations(eta_f=0.8, eta_t=0.8):
    old = m.ETA_F_MAX, m.ETA_T_MAX
    m.ETA_F_MAX, m.ETA_T_MAX = eta_f, eta_t
    out = np.array([m.Leg(*x).duration for x in random_legs()])
    m.ETA_F_MAX, m.ETA_T_MAX = old
    return out

def turn_deg_s(angle, alpha):
    return degrees(m.profile(angle, m.W_MAX, alpha)[2])

def check():
    def near(a, b, tol):
        assert abs(a - b) <= tol, (a, b, tol)
    A0, A = legs('A')
    B0, B = legs('B')
    # capacity along leg A's turn
    near(m.force_cap([1, 0, 0]) * 1000, 181.0, .05); near(A.cap * 1000, 87.55, .01); near(B.cap * 1000, 77.31, .01)
    # v2.1
    a, al, T, tp, tr = A0.scaled
    near(T, 28.39, .005); near(tr, 5.64, .005); near(tp - tr, 22.75, .01); near(a, .01489, .00001); near(al, .2001, .0001)
    near(A0.first[0], .01634, .00001); near(A0.first[1], .2196, .0001); near(A0.first[0] / A0.first[1], .074, .001)
    b, bl, BT, btp, btr = B0.scaled
    near(BT, 12.476, .001); near(btp, 11.89, .005); near(btr, 12.48, .005); near(b, .01414, .00001); near(bl, .0762, .0001)
    # balanced
    near(A.duration, 23.4786, .001); near(A.acc, .02178, .00001); near(A.alpha, .0114, .00001)
    near(A.prof_p[3], A.prof_r[3], 1e-9); near(A.acc / A.alpha, 1.91, .005); near((A.acc / A.alpha) / (A0.first[0] / A0.first[1]), 26, .5)
    near(B.duration, 12.146, .001); near(B.acc, .01356, .00001); near(B.alpha, .0804, .00005)
    near(T - A.duration, 4.91, .005); near(BT - B.duration, .33, .005)
    near(A.acc / a - 1, .46, .005); near(A.alpha / al - 1, -.94, .005); near(B.acc / b - 1, -.04, .005); near(B.alpha / bl - 1, .06, .005)
    near(turn_deg_s(A.ang, al), 28.6, .05); near(turn_deg_s(A.ang, A.alpha), 7.7, .05)
    near(turn_deg_s(B.ang, bl), 27.3, .05); near(turn_deg_s(B.ang, B.alpha), 28.0, .05)
    near(12 + .25 / caps(A)[0], A.duration, .001)
    # the notes' own numbers
    near(.043253 / .019875, 2.18, .005); near(turn_deg_s(pi / 2, .184876), 28.6, .05); near(turn_deg_s(B.ang, .065505), 25.3, .05)
    near(A.load_of(.043253, .019875), 1.59, .005)
    worst = 0
    for j in range(9):
        x = m.ALLOC @ np.r_[A.body_dir(j / 8) * m.MASS * .043253, m.INERTIA * A.axis * .019875]
        worst = max(worst, int((x - x.min() > m.FMAX).sum()))
    assert worst == 4
    # the need table and the join
    for T_, want in ((14, .125), (18, .0417), (24, .0208), (30, .0133)):
        near(m.need(3, .25, T_), want, .00005)
    near(.25 ** 2 / 3, m.need(3, .25, 24), 1e-12)
    # the gatekeeper table
    for T_, a_, al_, load in ((22, .02500, .01298, .918), (23, .02273, .01188, .835), (23.47, .02180, .01141, .8006), (23.4786, .02178, .01140, .8000)):
        x, y = demand(A, T_)
        near(x, a_, .000006); near(y, al_, .000006); near(A.load_of(x, y), load, .0006)
    # the hunt table
    want = ((0, 28.39, 14.20, False), (14.20, 28.39, 21.29, False), (21.29, 28.39, 24.84, True),
            (21.29, 24.84, 23.07, False), (23.07, 24.84, 23.95, True), (23.07, 23.95, 23.51, True))
    for row, w in zip(hunt(A0, 6, A0.scaled[2]), want):
        near(row[0], w[0], .006); near(row[1], w[1], .006); near(row[2], w[2], .006); assert row[3] == w[3]
    near(20 / 2 ** 24 * 1e6, 1.19, .005)
    # the four-sign check is even and convex, so it never falls as one job grows
    rng = np.random.default_rng(1)
    for _ in range(4000):
        F, Tq = rng.normal(size=3) * .05, rng.normal(size=3) * .003
        g = lambda s, t: max(m.load(F * s * i, Tq * t * j) for i in (1, -1) for j in (1, -1))
        s, t = rng.uniform(0, 2, 2)
        assert g(s * 1.1, t) >= g(s, t) - 1e-12 and g(s, t * 1.1) >= g(s, t) - 1e-12
    # random legs
    push = both_up = turn_late = longer = 0
    push_cap = 0
    for x in random_legs():
        L0 = m.Leg(*x, balance=False); L = m.Leg(*x)
        a1, al1, T1, tp, tr = L0.scaled
        push += tp > tr
        if tp <= tr:
            turn_late += 1
            both_up += L.acc > a1 * 1.001 and L.alpha > al1 * 1.001
        longer += L.duration > T1 + 1e-9
        near(L.prof_p[3], L.prof_r[3], 1e-9)
        a_h, _ = demand(L, L.duration * (1 - 1e-5))
        push_cap += a_h > caps(L)[0]
        assert L.duration < T1          # fits(start) never failed: every leg got shorter
    near(push / 1000, .986, .0005); near(push_cap / 1000, .72, .005)
    assert longer == 0 and both_up > 0, (longer, both_up, turn_late)
    base = durations()
    assert np.abs(durations(10, 10) - base).max() == 0          # per-part caps never decide
    assert (np.abs(durations(.8, .6) - base) > 1e-4).sum() == 1
    # score arithmetic reported by the notes
    near(24.37 * .5, 12.19, .006); near(197.73 - 185.55, 12.18, 1e-9); near(191.80 - 187.06, 4.74, 1e-9)
    near(.005 * 59, .295, 1e-9); near(164.1 - 157.4, 6.7, 1e-9)
    print(f'All checks passed. Leg A {A0.scaled[2]:.2f} -> {A.duration:.2f} s, leg B {B0.scaled[2]:.3f} -> {B.duration:.3f} s, '
          f'push late on {push/10:.1f}% of legs, push cap meets the joint limit on {push_cap/10:.1f}%.')

if __name__ == '__main__':
    check()
