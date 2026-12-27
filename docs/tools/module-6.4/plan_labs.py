"""Check every number that the Module 6.4 lesson states. Run: python3 plan_labs.py (needs numpy)."""
from math import pi, radians, sqrt, degrees
import numpy as np
import leg_model as m

W = np.array([0.3315, 0.6027, 0.4911])          # busiest-fan newtons per newton, from the notes
WT = np.array([19.8198, 13.1935, 7.3257])       # the same per newton-metre
G = m.example(1.0, 180, balance=False)          # the notes' example: push along x, turn 180 deg about z
TRUE_CAP = m.FMAX / np.hypot(W[0], W[1])
NAIVE_ACC = m.ETA_F * m.force_cap([1, 0, 0]) / m.MASS
NINE_ACC = m.ETA_F * G.cap / m.MASS

def fans(F, T):
    """Force asked of each of the eight fans, in newtons."""
    x = m.ALLOC @ np.r_[F, T]
    return x - x.min()

def cap_at(deg):
    return m.force_cap(G.body_dir(deg / 180))

def sweep_cap(samples, turn=180):
    g = m.example(1.0, turn, balance=False)
    return min(m.force_cap(g.body_dir(k / (samples - 1))) for k in range(samples))

def fly(acc, d=1.0, steps=4000):
    """Fly the unbalanced 180 deg leg. Return (duration, peak load, seconds with four or more fans over)."""
    al = m.ETA_T * m.torque_cap(G.axis) / G.inertia
    pp, pr = m.profile(d, m.V_MAX, acc), m.profile(pi, m.W_MAX, al)
    T = max(pp[3], pr[3]); dt = T / steps
    peak = four = 0.0
    for i in range(steps):
        t = (i + .5) * dt
        a = m.sample(t, acc, pp)[2]
        th, _, thdd = m.sample(t, al, pr)
        F = m.rotate(m.qconj(m.from_axis((0, 0, 1), th)), np.array([a, 0.0, 0.0])) * m.MASS
        x = fans(F, m.INERTIA * G.axis * thdd)
        peak = max(peak, x.max() / m.FMAX)
        four += dt * ((x > m.FMAX + 1e-12).sum() >= 4)
    return T, peak, four

def random_legs(n=600, seed=64):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        p = rng.uniform([-2, -2, -1], [2, 2, 1])
        yield p, m.random_quat(rng), m.random_quat(rng)

def sampling_error(u, axis, turn, samples=9, dense=801):
    """How much the sampled capacity can exceed the true one, for one turn."""
    u, a = u / np.linalg.norm(u), axis / np.linalg.norm(axis)
    th = np.linspace(0, turn, dense)[:, None]
    g = np.abs(u * np.cos(th) + np.cross(a, u) * np.sin(th) + a * (a @ u) * (1 - np.cos(th))) @ W
    return g.max() / g[np.linspace(0, dense - 1, samples).astype(int)].max() - 1

# The turn with the largest sampling error found by a long random search plus a local search.
def worst_sampling(samples, tries, seed=1):
    rng = np.random.default_rng(seed)
    best, arg = 0.0, None
    for i in range(tries):
        u, a = rng.normal(size=3), rng.normal(size=3)
        e = sampling_error(u, a, pi if i % 2 else rng.uniform(0, pi), samples)
        if e > best: best, arg = e, (u / np.linalg.norm(u), a / np.linalg.norm(a))
    step = 0.1
    while step > 1e-3:
        for _ in range(150):
            u, a = arg[0] + rng.normal(size=3) * step, arg[1] + rng.normal(size=3) * step
            e = sampling_error(u, a, pi, samples)
            if e > best: best, arg = e, (u / np.linalg.norm(u), a / np.linalg.norm(a))
        step *= .6
    return best

def check():
    near = lambda a, b, tol: abs(a - b) <= tol or (_ for _ in ()).throw(AssertionError((a, b, tol)))
    rng = np.random.default_rng(0)
    # capacities and weights
    for k, (f, t) in enumerate(zip((181.00, 99.55, 122.18), (3.027, 4.548, 8.190))):
        e = np.eye(3)[k]
        near(m.force_cap(e) * 1000, f, .006); near(m.torque_cap(e) * 1000, t, .0006)
        near(1 / (m.force_cap(e) / m.FMAX), W[k], 5e-5)
    # linear in size, and the closed form for any direction
    for _ in range(500):
        F, T, s = rng.normal(size=3) * .05, rng.normal(size=3) * .003, rng.uniform(.1, 3)
        near(m.load(s * F, s * T), s * m.load(F, T), 1e-9)
        near(m.load(F, [0, 0, 0]), np.abs(F) @ W / m.FMAX, 1e-3)
        four = [m.load(a * F, b * T) for a in (1, -1) for b in (1, -1)]
        near(max(four), min(four), 1e-9)                        # all four signs are equal
        assert max(four) >= max(m.load(F, [0, 0, 0]), m.load([0, 0, 0], T)) - 1e-9
    near(m.FMAX / np.linalg.norm(W) * 1000, 70.99, .006)
    near(m.FMAX / np.linalg.norm(WT) * 1000, 2.409, .001)
    u = W / np.linalg.norm(W)
    for a, b in zip(u, (.392, .713, .581)): near(a, b, .0006)
    x = np.sort(fans(u * m.FMAX / np.linalg.norm(W), [0, 0, 0])) / m.FMAX
    near(x[-1], 1, 1e-4); near(x[0], 0, 1e-9)
    # the arc
    for deg, cap in ((0, 181.0), (22.5, 111.8), (45, 90.8), (67.5, 87.8), (90, 99.6), (180, 181.0)):
        near(cap_at(deg) * 1000, cap, .06)
    near(TRUE_CAP * 1000, 87.23, .006); near(degrees(np.arctan2(W[1], W[0])), 61.2, .05)
    near(min(cap_at(d) for d in np.linspace(0, 180, 7201)), TRUE_CAP, 2e-6)
    near(sweep_cap(9) / TRUE_CAP - 1, .0061, .0001); near(sweep_cap(5) / TRUE_CAP - 1, .041, .0005)
    w9, w5 = worst_sampling(9, 4000), worst_sampling(5, 2000)
    assert .020 < w9 < .0235 and .075 < w5 < .09, (w9, w5)
    # inertia
    for axis, want in (((1, 0, 0), .013625), ((0, 1, 0), .013997), ((0, 0, 1), .013057), ((1, 1, 1), .013559)):
        a = np.asarray(axis, float) / np.linalg.norm(axis)
        near(m.INERTIA @ a**2, want, 1e-6)
    r = m.INERTIA.min() / m.INERTIA.max()
    near(degrees(np.arcsin((1 - r) / (1 + r))), 1.99, .005)
    a = rng.normal(size=(200000, 3)); a /= np.linalg.norm(a, axis=1)[:, None]
    ratio = ((np.abs(a) * m.INERTIA) @ WT) / ((a**2 @ m.INERTIA) * (np.abs(a) @ WT))
    near(ratio.min(), .992, .001); near(ratio.max(), 1.023, .001)
    # the numeric sign example
    F, T = np.array([.0905, 0, 0]), np.array([0, 0, .004095])
    near(m.load([0, 0, 0], T), .50, .001); near(m.load(F, T), 1.0, .001); near(m.load(-F, T), 1.0, .001)
    # the 180 degree leg
    near(NAIVE_ACC, .033769, 1e-6); near(NINE_ACC, .016373, 1e-6)
    near(m.MASS * NAIVE_ACC / TRUE_CAP, 1.245, .0005); near(m.MASS * NINE_ACC / TRUE_CAP, .604, .0005)
    bad = G.body_dir(degrees(np.arctan2(W[1], W[0])) / 180) * m.MASS * NAIVE_ACC
    assert (fans(bad, [0, 0, 0]) > m.FMAX).sum() == 2
    yb = W[1] * m.MASS * NAIVE_ACC
    near(degrees(np.arcsin(m.FMAX / yb)), 66.4, .05)
    T1, p1, f1 = fly(NAIVE_ACC); T2, p2, f2 = fly(NINE_ACC)
    near(p1, 1.245, .001); near(f1, 1.64, .02); near(p2, .641, .001); assert f2 == 0
    near(T1, 10.88, .01); near(T2, 15.63, .01)
    near(G.first[1], .2196, .0001); near(G.peak_before, .879, .0005); near(G.k, .910, .0005)
    near(.8 / G.peak_before, G.k, 1e-4); near(G.scaled[0], .0149, .00005)
    # random legs: how often it fits at once, smallest scale, call counts, reverse legs, extra torque
    ks, peaks, calls, flown, gyro = [], [], [], [], []
    for i, (p, q0, q1) in enumerate(random_legs()):
        m.calls[0] = 0
        L = m.Leg((0, 0, 0), q0, p, q1)
        calls.append(m.calls[0]); ks.append(L.k); peaks.append(L.peak_before)
        if i < 100:
            near(m.Leg(p, q1, (0, 0, 0), q0).duration, L.duration, 1e-6)
        plain = full = 0.0
        for t in np.linspace(0, L.duration, 121):
            _, _, acc, q, om, al = L.ref(t)
            F = m.rotate(m.qconj(q), acc) * m.MASS
            base = m.INERTIA * al
            plain = max(plain, m.load(F, base))
            full = max(full, m.load(F, base + np.cross(om, m.INERTIA * om)))
        flown.append(full); gyro.append(full - plain)
    near(np.mean(np.array(peaks) <= .8), .575, .001)
    near(min(ks), .859, .0005); near(max(peaks), .932, .0005)
    assert (min(calls), int(np.median(calls)), max(calls)) == (371, 803, 1415), (min(calls), np.median(calls), max(calls))
    near(max(flown), .815, .001); near(max(gyro), .0105, .0005); assert np.percentile(gyro, 99) < .0045
    # the floor can never trigger: push at most 60%, twist at most 0.35 * 1.023
    assert .8 / (m.ETA_F + m.ETA_T * 1.023) > .83
    assert 9 + 1 + 36 + 14 * 36 + 36 + 1 + 24 * 36 + 36 == 1487 and 169 * 1487 == 251303
    print(f'All checks passed. Legs that fit at once {np.mean(np.array(peaks) <= .8):.1%}, calls {min(calls)}-{max(calls)}, '
          f'peak flown {max(flown):.3f}, worst 9-sample error {w9:.4f}, worst 5-sample {w5:.4f}.')

if __name__ == '__main__':
    check()
