"""Every number Module 6.3 quotes, computed in one place and checked. Run: python3 leg_labs.py"""
from math import degrees, radians
import numpy as np
import leg_model as m

GOAL = dict(d=6.39, deg=179)      # the notes' E3 distance and turn, as a yaw turn heading along x
HOP = dict(d=0.10, deg=179)       # a turn-heavy leg of our own

def goal(**kw):
    return m.example(GOAL['d'], GOAL['deg'], **kw)

def jaxa_leg(d, deg):
    """JAXA's published settings: slide first, then turn (ctl.yaml: eta 0.4, 0.2 m/s, 0.436332 rad/s)."""
    a = 0.4 * m.force_cap((1, 0, 0)) / m.MASS
    al = 0.4 * m.torque_cap((0, 0, 1)) / 0.0136
    push, turn = m.profile(d, 0.20, a)[3], m.profile(radians(deg), 0.436332312998582, al)[3]
    return dict(a=a, alpha=al, push=push, turn=turn, total=push + turn)

def random_legs(n=600, seed=63):
    rng, out = np.random.default_rng(seed), []
    for _ in range(n):
        u = rng.normal(size=3); d = rng.uniform(0.3, 6.5)
        q0, q1 = m.random_quat(rng), m.random_quat(rng)
        m.calls[0] = 0
        L = m.Leg((0, 0, 0), q0, u / np.linalg.norm(u) * d, q1)
        calls = m.calls[0]
        a1, al1, T1, tp, tr = L.scaled
        dense = L.load_of(L.acc, L.alpha, samples=401)
        nine = L.load_of(L.acc, L.alpha)
        five = L.load_of(L.acc, L.alpha, samples=5)
        divide = min(1.0, m.PLAN_LOAD / L.load_of(L.first[0], L.first[1]))
        out.append(dict(push_decides=tp >= tr, gap=abs(divide - L.k), saved=T1 - L.duration, calls=calls,
                        up=L.acc > a1 * (1 + 1e-6), down=L.alpha < al1 * (1 - 1e-6),
                        dense=dense, over9=dense / nine, over5=dense / five))
    return out

def check():
    close = lambda got, want, tol: abs(got - want) <= tol or _fail(got, want)
    close(m.force_cap((1, 0, 0)), 0.181, 5e-4)
    G = goal()
    body = [m.force_cap(G.body_dir(k / 8)) * 1000 for k in range(9)]
    for got, want in zip(body, (181.0, 111.9, 90.9, 87.7, 99.1, 87.9, 90.5, 110.4, 175.5)):
        close(got, want, .05)
    close(G.cap * 1000, 87.7, .05)
    close(G.first[0], 0.01636, 5e-6); close(G.first[1], 0.2108, 5e-5); close(G.first[2], 40.84, .006)
    close(G.peak_before, 0.879, 5e-4); close(G.k, 0.911, 5e-4)
    a1, al1, T1, tp, tr = G.scaled
    close(a1, 0.0149, 5e-5); close(al1, 0.192, 5e-4); close(tp, 42.34, .006); close(tr, 8.85, .006)
    close(G.acc, 0.0218, 5e-5); close(G.alpha, 0.0091, 5e-5); close(G.duration, 37.02, .006)
    close(G.prof_p[3], G.prof_r[3], 1e-3); close(T1 - G.duration, 5.32, .006)
    close(G.load_of(G.acc, G.alpha), 0.8, 1e-4)
    close(G.alpha * G.inertia / m.torque_cap(G.axis), 0.015, 5e-4)
    close(G.acc / m.KP * 100, 1.5, .02); close(degrees(al1 / m.KQ), 1.76, .006)
    H = m.example(HOP['d'], HOP['deg'])
    close(H.scaled[3], 5.18, .006); close(H.scaled[4], 8.85, .006); close(H.duration, 7.68, .006)
    close(H.acc, 0.0068, 5e-5); close(H.alpha, 0.350, 5e-4)
    J = jaxa_leg(**GOAL)
    close(J['push'], 40.83, .006); close(J['turn'], 8.97, .006); close(J['total'], 49.8, .02)
    # The notes' own example numbers.
    a = 0.6 * 0.085 / m.MASS; al = 0.35 * 0.005 / 0.0135
    close(m.profile(6.39, 0.25, a)[3], 41.3, .05); close(m.profile(radians(179), 0.5, al)[3], 10.11, .006)
    T = m.profile(6.39, 0.25, 0.8 * 0.085 / m.MASS)[3]
    close(T, 37.4, .03); close(m.need(radians(179), 0.5, T), 0.0089, 5e-5)
    # The inverse profile really is the inverse, and the brake branch meets the cruise branch.
    for d in np.linspace(.01, 8, 200):
        for Tn in np.linspace(d / .25 * 1.001, d / .25 * 4 + 3, 30):
            close(m.profile(d, .25, m.need(d, .25, Tn))[3], Tn, 1e-9)
    ta, tc, vp, Tp = G.prof_p
    for edge in (ta, ta + tc):
        close(m.sample(edge - 1e-7, G.acc, G.prof_p)[0], m.sample(edge + 1e-7, G.acc, G.prof_p)[0], 1e-6)
    close(m.sample(Tp - 1e-7, G.acc, G.prof_p)[0], G.d, 1e-6)
    assert np.linalg.norm(G.ref(G.duration + 30)[2]) == 0
    close(np.linalg.norm(G.ref(G.duration + 30, stop_at_end=False)[2]), G.acc, 1e-12)
    # The turn axis stays put in the room as well as on the robot.
    for L in (G, m.example(6.39, 120, axis=(1, 1, 0), direction=(0, 1, 0))):
        world = np.array([m.rotate(L.ref(t)[3], L.axis) for t in np.linspace(0, L.duration, 40)])
        assert np.ptp(world, axis=0).max() < 1e-12
    # Each fan has a twin with the opposite push and the same twist, so sign choices never matter.
    twist = np.cross(m.POS, m.VEC)
    twins = [[j + 1 for j in range(8) if np.allclose(m.VEC[j], -m.VEC[i]) and np.allclose(twist[j], twist[i])] for i in range(8)]
    assert twins == [[8], [5], [6], [7], [2], [3], [4], [1]], twins
    rng = np.random.default_rng(3)
    for _ in range(2000):
        F, T = rng.normal(size=3) * .05, rng.normal(size=3) * .002
        four = [m.load(a * F, b * T) for a in (1, -1) for b in (1, -1)]
        close(max(four), min(four), 1e-9)
    R = random_legs()
    share = sum(r['push_decides'] for r in R) / len(R)
    close(share, 0.98, .006)
    assert max(r['gap'] for r in R) <= 2**-14 + 1e-12
    close(max(r['over9'] for r in R), 1.017, 5e-4); close(max(r['over5'] for r in R), 1.063, 5e-4)
    close(max(r['dense'] for r in R), 0.814, 5e-4)
    close(np.median([r['saved'] for r in R]), 4.2, .05)
    calls = [r['calls'] for r in R]
    assert (min(calls), max(calls)) == (288, 1476), (min(calls), max(calls))
    push = [r for r in R if r['push_decides']]
    assert all(r['up'] for r in push) and sum(r['down'] for r in push) / len(push) > .99
    print(f'All checks passed. Random legs: push decides {share:.0%}, load calls {min(calls)}-{max(calls)}, '
          f'dense load max {max(r["dense"] for r in R):.3f}.')

def _fail(got, want):
    raise AssertionError(f'got {got}, lesson says {want}')

if __name__ == '__main__':
    check()
