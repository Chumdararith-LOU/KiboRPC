"""A rebuild of the planner in the Module 6.3, 6.4 and 6.5 notes, used to check every number in the lesson.

The fan layout, mass and fan limit are copied from JAXA's public simulator
(github.com/jaxa/int-ball2_simulator, commit e88db9d). The inertia is the diagonal that the 6.4 notes
quote; it matches JAXA's ib1.urdf. The allocator is the smallest-norm fan forces, shifted so the
lowest fan is zero. With the earlier single inertia it matched JAXA's own Wp/Wm matrices within
0.004% on 3000 random orders. It is not your fanctl.py or fans.py.
Quaternions are (x, y, z, w) and map body vectors to world. Needs numpy.
"""
from math import atan2, cos, inf, pi, radians, sin, sqrt
import numpy as np

MASS, FMAX = 3.216, 0.06
INERTIA = np.array([0.0136245, 0.0139967, 0.0130568])   # the notes' values
ETA_F, ETA_T, ETA_F_MAX, ETA_T_MAX = 0.6, 0.35, 0.8, 0.8
V_MAX, W_MAX, PLAN_LOAD, SAMPLES = 0.25, 0.5, 0.8, 9
KP, KQ = 1.44, 6.25          # Module 6.2 position and turning stiffness

_a, _b, _c = 0.754180198, 0.414799109, 0.509071634
_POS = [(1,1,1),(1,-1,1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,1,1),(-1,-1,1),(-1,-1,-1)]
_VEC = [(-1,-1,-1),(-1,1,-1),(-1,1,1),(-1,-1,1),(1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)]
POS = np.array([(0.045*x, 0.070*y, 0.0555*z) for x, y, z in _POS])
VEC = np.array([(_a*x, _b*y, _c*z) for x, y, z in _VEC])
WRENCH = np.vstack([VEC.T, np.cross(POS, VEC).T])      # 6 x 8
ALLOC = np.linalg.pinv(WRENCH)                          # 8 x 6
assert np.allclose(WRENCH @ np.ones(8), 0)              # all fans equal = no push, no twist

calls = [0]
def load(F, T):
    """Share of one fan's limit that the busiest fan needs for body force F and torque T."""
    calls[0] += 1
    x = ALLOC @ np.r_[F, T]
    return float(x.max() - x.min()) / FMAX

def force_cap(d):
    return 1.0 / load(np.asarray(d, float) / np.linalg.norm(d), np.zeros(3))

def torque_cap(axis):
    return 1.0 / load(np.zeros(3), np.asarray(axis, float) / np.linalg.norm(axis))

def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return np.array([aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx,
                     aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz])

def qconj(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])

def rotate(q, v):
    return qmul(qmul(q, np.r_[v, 0.0]), qconj(q))[:3]

def from_axis(axis, th):
    a = np.asarray(axis, float) / np.linalg.norm(axis)
    return np.r_[a * sin(th / 2), cos(th / 2)]

def slerp(q0, q1, f):
    d = qmul(qconj(q0), q1)
    if d[3] < 0: d = -d
    s = np.linalg.norm(d[:3])
    if s < 1e-12: return q0.copy()
    return qmul(q0, from_axis(d[:3] / s, f * 2 * atan2(s, d[3])))

def profile(dist, vmax, acc):
    """(accel time, cruise time, peak speed, total time)."""
    if dist <= 0: return (0.0, 0.0, 0.0, 0.0)
    if dist > vmax * vmax / acc:
        ta = vmax / acc
        tc = (dist - vmax * vmax / acc) / vmax
        return (ta, tc, vmax, 2 * ta + tc)
    ta = sqrt(dist / acc)
    return (ta, 0.0, acc * ta, 2 * ta)

def sample(t, a, prof, stop_at_end=True):
    """(distance, speed, acceleration). stop_at_end=False follows the notes' table literally."""
    ta, tc, vp, T = prof
    t = min(max(t, 0.0), T)
    S = vp * (ta + tc)
    if stop_at_end and t >= T: return (S, 0.0, 0.0)
    if t < ta: return (0.5*a*t*t, a*t, a)
    if t < ta + tc: return (0.5*a*ta*ta + vp*(t - ta), vp, 0.0)
    tr = T - t
    return (S - 0.5*a*tr*tr, a*tr, -a)

def need(dist, vmax, T):
    """Smallest acceleration that covers dist in time T."""
    if dist <= 0: return 0.0
    if T <= dist / vmax: return inf
    if 2 * dist / T <= vmax: return 4 * dist / T**2
    return vmax / (T - dist / vmax)

class Leg:
    def __init__(self, p0, q0, p1, q1, balance=True, eta_f=ETA_F, eta_t=ETA_T,
                 v_max=V_MAX, w_max=W_MAX, plan_load=PLAN_LOAD):
        self.p0, self.p1 = np.asarray(p0, float), np.asarray(p1, float)
        self.q0, self.q1 = np.asarray(q0, float), np.asarray(q1, float)
        self.v_max, self.w_max, self.plan_load = v_max, w_max, plan_load
        self.d = float(np.linalg.norm(self.p1 - self.p0))
        self.u = (self.p1 - self.p0) / self.d if self.d > 1e-9 else np.array([1.0, 0, 0])
        self.cap = min(force_cap(self.body_dir(k / (SAMPLES - 1))) for k in range(SAMPLES))
        self.acc = eta_f * self.cap / MASS
        dq = qmul(qconj(self.q0), self.q1)
        if dq[3] < 0: dq = -dq
        s = float(np.linalg.norm(dq[:3]))
        self.ang = 2.0 * atan2(s, dq[3])
        self.axis = dq[:3] / s if s > 1e-9 else np.array([1.0, 0, 0])
        self.inertia = float(INERTIA @ self.axis**2)
        self.alpha = eta_t * torque_cap(self.axis) / self.inertia
        self.rebuild()
        self.first = (self.acc, self.alpha, self.duration)
        counted = calls[0]                 # peak_before is our own diagnostic,
        self.peak_before = self.load_of(self.acc, self.alpha)
        calls[0] = counted                 # so it is not counted as a planner call
        k = self.joint_scale()
        self.k = k
        self.acc *= k; self.alpha *= k
        self.rebuild()
        self.scaled = (self.acc, self.alpha, self.duration, self.prof_p[3], self.prof_r[3])
        if balance: self.balance()

    def body_dir(self, f):
        return rotate(qconj(slerp(self.q0, self.q1, f)), self.u)

    def rebuild(self):
        self.prof_p = profile(self.d, self.v_max, self.acc)
        self.prof_r = profile(self.ang, self.w_max, self.alpha)
        self.duration = max(self.prof_p[3], self.prof_r[3])

    def load_of(self, a, al, samples=SAMPLES):
        T = INERTIA * self.axis * al
        worst = 0.0
        for j in range(samples):
            F = self.body_dir(j / (samples - 1)) * MASS * a * (self.d > 1e-9)
            for sf in (1.0, -1.0):
                for st in (1.0, -1.0):
                    worst = max(worst, load(sf * F, st * T))
        return worst

    def joint_scale(self):
        if self.load_of(self.acc, self.alpha) <= self.plan_load: return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(14):
            mid = 0.5 * (lo + hi)
            if self.load_of(self.acc * mid, self.alpha * mid) <= self.plan_load: lo = mid
            else: hi = mid
        return max(lo, 0.05)

    def balance(self):
        a_cap = ETA_F_MAX * self.cap / MASS
        al_cap = ETA_T_MAX * torque_cap(self.axis) / self.inertia     # asked once, as in the 6.3 listing

        def fits(T):
            a, al = need(self.d, self.v_max, T), need(self.ang, self.w_max, T)
            if a > a_cap or al > al_cap: return None
            if self.load_of(a, al) > self.plan_load: return None
            return a, al

        lo, hi = 0.0, self.duration
        if fits(hi) is None: return
        for _ in range(24):
            mid = 0.5 * (lo + hi)
            if mid > 0.0 and fits(mid) is not None: hi = mid
            else: lo = mid
        a, al = fits(hi)
        self.acc, self.alpha = max(a, 1e-6), max(al, 1e-6)
        self.rebuild()

    def ref(self, t, stop_at_end=True):
        s, sd, sdd = sample(t, self.acc, self.prof_p, stop_at_end)
        th, thd, thdd = sample(t, self.alpha, self.prof_r, stop_at_end)
        q = qmul(self.q0, from_axis(self.axis, th))
        return (self.p0 + self.u * s, self.u * sd, self.u * sdd, q / np.linalg.norm(q),
                self.axis * thd, self.axis * thdd)

IDENT = np.array([0.0, 0.0, 0.0, 1.0])

def example(d, deg, axis=(0, 0, 1), direction=(1, 0, 0), **kw):
    """A leg from the origin along a world direction with a turn about a body axis."""
    u = np.asarray(direction, float); u = u / np.linalg.norm(u)
    return Leg((0, 0, 0), IDENT, u * d, from_axis(axis, radians(deg)), **kw)

def random_quat(rng):
    q = rng.normal(size=4)
    return q / np.linalg.norm(q)
