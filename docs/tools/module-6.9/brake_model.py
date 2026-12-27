"""Toys that test the claims in the Module 6.9 notes.

brake()      our pure-damping brake with the notes' gains, gates and hold, on a rigid body with
             JAXA's public fan layout (leg_model.py, wrench_model.py).
drift()      one axis: a rest-to-rest hold that is entered while still spinning.
jaxa_fans()  the fan saturation rule copied from JAXA's public fsm.cpp.
handover()   the first command of JAXA's public controller, with the gains in its ctl.yaml.

It is not your fanctl.py or fanmode.py. No navigation noise; the speed gate reads the true speed
(standing in for the prediction) and the spin gate reads a 0.1 s old spin. Needs numpy.
"""
from math import degrees, sqrt
import numpy as np
import leg_model as m
import wrench_model as w

M, I = m.MASS, m.INERTIA
KD, KDA, KPA, WC_MAX = 2.16, 4.5, 6.25, 0.2
BRAKE_SPEED, RECOVER_SPIN, HOLD, BRAKE_MAX_S = 0.02, 0.05, 0.5, 12.0
NAV_AGE, DT, LAG = 0.1, 0.002, 0.01
# JAXA's public controller (ctl.yaml)
J_KD, J_KDA, J_INERTIA = 1.1152, 3.2361, 0.0136

ZERO = np.zeros(3)
X, Y, Z = np.eye(3)
WEAK = np.array([-0.3922, 0.7131, 0.5811]) / np.linalg.norm([-0.3922, 0.7131, 0.5811])
CAP = {'weakest': .071, 'y': .09955, 'z': .1222, 'x': .1810}
DIR = {'weakest': WEAK, 'y': Y, 'z': Z, 'x': X}


def brake(v0, spin0, spin_gate=True, seconds=30.0):
    """Run the brake until its gate has held for 0.5 s.

    Returns (time or None, speed then, spin then)."""
    v, om = np.array(v0, float), np.array(spin0, float)
    q = m.IDENT.copy()
    Fa = Ta = F = T = ZERO
    old = [om.copy()] * int(round(NAV_AGE / .02))
    since = None
    for k in range(int(round(seconds / DT)) + 1):
        t = k * DT
        if k % 10 == 0:
            raw = old.pop(0)
            old.append(om.copy())
            quiet = np.linalg.norm(v) < BRAKE_SPEED and (not spin_gate or np.linalg.norm(raw) < RECOVER_SPIN)
            if quiet:
                since = t if since is None else since
                if t - since >= HOLD - 1e-9:
                    return t, float(np.linalg.norm(v)), float(np.linalg.norm(om))
            else:
                since = None
            F0 = m.rotate(m.qconj(q), M * (-KD * v))
            T0 = I * (-KDA * om) + np.cross(om, I * om)
            F, T = w.limit(F0, T0)
        Fa = Fa + (F - Fa) * DT / LAG
        Ta = Ta + (T - Ta) * DT / LAG
        v = v + m.rotate(q, Fa) / M * DT
        om = om + (Ta - np.cross(om, I * om)) / I * DT
        angle = float(np.linalg.norm(om)) * DT
        if angle > 0:
            q = m.qmul(q, m.from_axis(om, angle))
            q = q / np.linalg.norm(q)
    return None, float(np.linalg.norm(v)), float(np.linalg.norm(om))


def drift(spin, axis, seconds=10.0, keep=False):
    """Largest attitude error (degrees) after starting a hold at rest while spinning."""
    i = 'xyz'.index(axis)
    inertia, cap = float(I[i]), m.torque_cap(np.eye(3)[i])
    th = 0.0
    om = float(spin)
    act = torque = 0.0
    peak = 0.0
    trace = []
    for k in range(int(round(seconds / DT))):
        if k % 10 == 0:
            wc = max(-WC_MAX, min(WC_MAX, KPA / KDA * -th))
            torque = inertia * KDA * (wc - om)
            if abs(torque) / cap > .95:
                torque = .57 * cap * (1 if torque > 0 else -1)
        act += (torque - act) * DT / LAG
        om += act / inertia * DT
        th += om * DT
        peak = max(peak, abs(th))
        if keep and k % 50 == 0:
            trace.append((round(k * DT, 2), degrees(th)))
    return (degrees(peak), trace) if keep else degrees(peak)


def notes_drift(spin, axis):
    i = 'xyz'.index(axis)
    alpha = .57 * m.torque_cap(np.eye(3)[i]) / float(I[i])
    return degrees(spin * spin / (2 * alpha))


def fan_forces(F, T):
    """Smallest non-negative fan forces (N) for a body force and torque."""
    x = m.ALLOC @ np.r_[F, T]
    return x - x.min()


def jaxa_fans(f):
    """fsm.cpp: four or more fans over the limit -> the four largest full, the rest off."""
    f = np.asarray(f, float)
    if (f > m.FMAX + 1e-12).sum() >= 4:
        out = np.zeros(8)
        out[np.argsort(-np.round(f, 9), kind='stable')[:4]] = m.FMAX      # ties: lowest fan number
        return out
    return np.minimum(f, m.FMAX)


def deliver(F, T):
    """(delivered force, delivered torque, number of fans asked over the limit)."""
    asked = fan_forces(F, T)
    wrench = m.WRENCH @ jaxa_fans(asked)
    return wrench[:3], wrench[3:], int((asked > m.FMAX + 1e-12).sum())


def angle(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na < 1e-9 or nb < 1e-9:
        return 0.0
    return degrees(np.arccos(np.clip(a @ b / na / nb, -1, 1)))


def handover(speed, vdir, spin=0.0, adir=None):
    """JAXA's first command when it holds the pose it is given."""
    F0 = -M * J_KD * speed * np.asarray(vdir, float) / np.linalg.norm(vdir)
    T0 = ZERO if adir is None else -J_KDA * J_INERTIA * spin * np.asarray(adir, float) / np.linalg.norm(adir)
    F, T, over = deliver(F0, T0)
    return dict(F0=F0, T0=T0, F=F, T=T, over=over, force_off=float(np.linalg.norm(F - F0)),
                force_angle=angle(F, F0), torque_angle=angle(T, T0))


def random_directions(n, seed):
    v = np.random.default_rng(seed).normal(size=(n, 3))
    return v / np.linalg.norm(v, axis=1)[:, None]


def worst_handover(speed, spin=0.0, n=3000, seed=2):
    """Worst case over random directions: (force off N, push angle deg, share with four fans over)."""
    dv, da = random_directions(n, seed), random_directions(n, seed + 1)
    rows = [handover(speed, a, spin, b) for a, b in zip(dv, da)]
    return (max(r['force_off'] for r in rows), max(r['force_angle'] for r in rows),
            sum(r['over'] >= 4 for r in rows) / n)


def linear_drift(speed, direction, seconds=10.0):
    """Farthest slide (m) after starting a hold at rest while still moving."""
    p, v = ZERO.copy(), np.asarray(direction, float) * speed
    Fa = F = ZERO
    far = 0.0
    for k in range(int(round(seconds / DT))):
        if k % 10 == 0:
            F, _ = w.limit(*w.ask(p, v, m.IDENT, ZERO, w.hold()))
        Fa = Fa + (F - Fa) * DT / LAG
        v = v + Fa / M * DT
        p = p + v * DT
        far = max(far, float(np.linalg.norm(p)))
    return far
