"""The wrench() and _limit() listings from the Module 6.7 notes, rebuilt to test the lesson's claims.

Fan layout and allocation come from leg_model.py (JAXA's public layout). The gains and limits are
the notes' values. It is not your fanctl.py or fans.py: no navigation delay, no prediction.
The toy plant is a rigid body with a 10 ms fan lag. Needs numpy.
"""
from math import atan2, degrees, pi, radians, sin, sqrt
import numpy as np
import leg_model as m

MASS, INERTIA = m.MASS, m.INERTIA
KP, KD, KPA, KDA, KI = 1.44, 2.16, 6.25, 4.5, 0.4
I_MAX, I_ZONE = 0.02, 0.05
VC_MAX, RET_VMAX, RET_ETA, MARGIN, WC_MAX = 0.06, 0.20, 0.4, 0.03, 0.2
LOAD_MAX, SHARE = 0.95, 0.6
ZERO = np.zeros(3)

def load(F, T):
    return m.load(F, T)

def limit(F, T, order='turn', share=SHARE):
    """order: 'turn' = the notes (turn keeps up to share), 'push' = the mirror image,
    'push-all' = the push keeps everything it can, the turn gets what is left."""
    F, T = np.asarray(F, float), np.asarray(T, float)
    if load(F, T) <= LOAD_MAX:
        return F, T
    if order == 'spare':      # a hypothetical: the turn may also use whatever the push leaves free
        spare = max(share * LOAD_MAX, LOAD_MAX - load(F, ZERO))
        if load(ZERO, T) > spare:
            T = T * (spare / load(ZERO, T))
        lo, hi = 0.0, 1.0
        for _ in range(20):
            mid = 0.5 * (lo + hi)
            if load(F * mid, T) <= LOAD_MAX: lo = mid
            else: hi = mid
        return F * lo, T
    first, second = (T, F) if order == 'turn' else (F, T)
    cap = LOAD_MAX * (1.0 if order == 'push-all' else share)
    pair = (lambda a: load(ZERO, a)) if order == 'turn' else (lambda a: load(a, ZERO))
    if pair(first) > cap:
        first = first * (cap / pair(first))
    lo, hi = 0.0, 1.0
    for _ in range(20):
        mid = 0.5 * (lo + hi)
        got = load(second * mid, first) if order == 'turn' else load(first, second * mid)
        if got <= LOAD_MAX: lo = mid
        else: hi = mid
    return (second * lo, first) if order == 'turn' else (first, second * lo)

def return_speed(pr, p, q, eta=RET_ETA, vmax=RET_VMAX):
    """eta <= 0 is the kill switch: the old fixed cap."""
    e = pr - p
    d = float(np.linalg.norm(e))
    if d <= MARGIN or eta <= 0:
        return VC_MAX
    a_ret = eta * m.force_cap(m.rotate(m.qconj(q), e / d)) / MASS
    return max(VC_MAX, min(vmax, sqrt(2 * a_ret * (d - MARGIN))))

def rotvec(q):
    if q[3] < 0: q = -q
    s = float(np.linalg.norm(q[:3]))
    return np.zeros(3) if s < 1e-12 else q[:3] / s * 2 * atan2(s, q[3])

def ask(p, v, q, w, ref, corr=ZERO, cap=True, eta=RET_ETA, vmax=RET_VMAX):
    """Stations 6 to 11 before the limiter. ref = (pr, vr, ar, qr, wr, alr)."""
    pr, vr, ar, qr, wr, alr = ref
    vc = KP / KD * (pr - p)
    n = float(np.linalg.norm(vc))
    c = return_speed(pr, p, q, eta, vmax) if cap else 1e9
    if n > c: vc = vc * (c / n)
    a_cmd = ar + KD * (vr + vc - v) + corr
    e = rotvec(m.qmul(m.qconj(q), qr))
    wr_b = m.rotate(m.qconj(q), m.rotate(qr, wr))
    wc = KPA / KDA * e
    n = float(np.linalg.norm(wc))
    if n > WC_MAX: wc = wc * (WC_MAX / n)
    al_cmd = alr + KDA * (wr_b + wc - w)
    T = INERTIA * al_cmd + np.cross(w, INERTIA * w)
    F = m.rotate(m.qconj(q), MASS * a_cmd)
    return F, T

def hold(qr=m.IDENT):
    return (ZERO, ZERO, ZERO, qr, ZERO, ZERO)

def fly(start=(0, 0.5, 0), deg=0.0, spin=0.0, order='turn', turn=0.0, seconds=30.0, cap=True, dt=0.002, keep=False, eta=RET_ETA, vmax=RET_VMAX):
    """Recover to the origin (turn=0), or hold the origin's position while the reference turns
    `turn` degrees about z (0.5 rad/s^2 up to 0.5 rad/s). Attitude error `deg` and spin are about z."""
    p, v = np.array(start, float), np.zeros(3)
    q = m.from_axis((0, 0, 1), radians(deg)); w = np.array([0.0, 0.0, spin])
    Fa = Ta = F = T = ZERO
    prof = m.profile(radians(turn), 0.5, 0.5) if turn else None
    every = int(round(0.02 / dt))
    out = dict(peak_att=0.0, settle=None, over=0.0, peak_speed=0.0, limited=0, ticks=0, trace=[])
    u0 = -np.array(start, float); d0 = float(np.linalg.norm(u0))
    u0 = u0 / d0 if d0 > 1e-9 else np.zeros(3)
    last_bad = 0.0
    for k in range(int(round(seconds / dt))):
        t = k * dt
        if k % every == 0:
            if turn:
                s, sd, sdd = m.sample(t, 0.5, prof)
                z = np.array([0.0, 0.0, 1.0])
                ref = (ZERO, ZERO, ZERO, m.from_axis(z, s), z * sd, z * sdd)
            else:
                ref = hold()
            F0, T0 = ask(p, v, q, w, ref, cap=cap, eta=eta, vmax=vmax)
            out['ticks'] += 1; out['limited'] += load(F0, T0) > LOAD_MAX
            F, T = limit(F0, T0, order)
            err = degrees(np.linalg.norm(rotvec(m.qmul(m.qconj(q), ref[3]))))
            out['peak_att'] = max(out['peak_att'], err)
            if np.linalg.norm(p) > 0.05 or err > 6.0: last_bad = t
            if keep and k % (every * 5) == 0:
                out['trace'].append((round(t, 2), float(np.linalg.norm(p)), err, float(np.linalg.norm(v)), float(p[1])))
        Fa = Fa + (F - Fa) * dt / 0.01
        Ta = Ta + (T - Ta) * dt / 0.01
        v = v + m.rotate(q, Fa) / MASS * dt
        p = p + v * dt
        w = w + (Ta - np.cross(w, INERTIA * w)) / INERTIA * dt
        ang = float(np.linalg.norm(w)) * dt
        if ang > 0:
            q = m.qmul(q, m.from_axis(w, ang)); q = q / np.linalg.norm(q)
        out['peak_speed'] = max(out['peak_speed'], float(np.linalg.norm(v)))
        out['over'] = max(out['over'], float(p @ u0))
    out['settle'] = None if last_bad > seconds - 0.5 else last_bad
    return out
