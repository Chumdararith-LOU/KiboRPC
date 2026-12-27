"""A one-line-of-flight toy of the control loop in the Module 6.6 notes. Standard library only.

It is not your ib2sim.py or fanctl.py: one direction, no noise, no integral term.
The plant moves every 1 ms with a 10 ms fan lag. Navigation is sampled, delayed and held.
The controller runs every 20 ms with the notes' gains (kp 1.44, kd 2.16).
"""
from collections import deque
from math import sqrt

KP, KD, NAV_DELAY, FAN_LAG = 1.44, 2.16, 0.1, 0.01
DT, TICK = 0.001, 20            # plant step (s), plant steps per control tick
AMAX = 0.181 / 3.216            # nose-first fan limit, m/s^2

def reference(t, d=3.0, vmax=0.25, acc=0.034):
    """(position, velocity, acceleration) of a rest-to-rest leg."""
    if d > vmax * vmax / acc:
        ta, tc, vp = vmax / acc, (d - vmax * vmax / acc) / vmax, vmax
    else:
        ta, tc, vp = sqrt(d / acc), 0.0, sqrt(d * acc)
    T = 2 * ta + tc
    if t <= 0: return 0.0, 0.0, 0.0
    if t >= T: return d, 0.0, 0.0
    if t < ta: return 0.5 * acc * t * t, acc * t, acc
    if t < ta + tc: return 0.5 * acc * ta * ta + vp * (t - ta), vp, 0.0
    r = T - t
    return d - 0.5 * acc * r * r, acc * r, -acc

def leg_time(d=3.0, vmax=0.25, acc=0.034):
    return d / vmax + vmax / acc if d > vmax * vmax / acc else 2 * sqrt(d / acc)

def replay(hist, t_from, now, p, v):
    """The notes' _predict for position: hold each command until the next one."""
    for i, (tc, a) in enumerate(hist):
        t_end = hist[i + 1][0] if i + 1 < len(hist) else now
        t_beg = max(tc, t_from)
        if t_end <= t_beg: continue
        dt = t_end - t_beg
        p, v = p + v * dt + 0.5 * a * dt * dt, v + a * dt
    return p, v

def fly(mode='now', nav_ms=50, delay_ms=100, scale=1.0, record='sent', amax=AMAX,
        d=3.0, step=False, extra=6.0, phase_ms=0, trace=False):
    """mode: 'none' (raw nav), 'now' (t_nav = now - 0.1), 'stamp' (t_nav = the pose's own time).
    scale: true acceleration / computed acceleration. record: 'sent' or 'wish' goes in the history.
    step=True: the robot starts at rest d metres short of a fixed target (no planned motion)."""
    end = (40.0 if step else leg_time(d) + extra)
    n = int(round(end / DT))
    xs = [0.0] * (n + 1)
    vs = [0.0] * (n + 1)
    p = v = act = cmd = 0.0
    sample = (0.0, 0.0, -delay_ms * DT)       # position, velocity, time it was true
    hist = deque()
    out = dict(track=0.0, est=0.0, at_end=None, over=0.0, home=0.0, vel_est=0.0, trace=[])
    T = 0.0 if step else leg_time(d)
    for k in range(n):
        t = k * DT
        xs[k], vs[k] = p, v
        if (k - phase_ms) % nav_ms == 0:
            j = max(0, k - delay_ms)
            sample = (xs[j], vs[j], (k - delay_ms) * DT)
        if k % TICK == 0:
            pn, vn, stamp = sample
            pr, vr, ar = (d, 0.0, 0.0) if step else reference(t, d)
            t_from = t - NAV_DELAY if mode == 'now' else stamp
            while hist and hist[0][0] < t_from - 0.2:
                hist.popleft()
            pe, ve = (pn, vn) if mode == 'none' else replay(list(hist), t_from, t, pn, vn)
            e = pr - pe
            vmax = 0.06
            if abs(e) > 0.03:                  # the notes' braking curve (RET_ETA = 0.4)
                vmax = max(0.06, min(0.2, sqrt(2 * 0.4 * amax * (abs(e) - 0.03))))
            vc = max(-vmax, min(vmax, KP / KD * e))
            want = ar + KD * (vr + vc - ve)
            cmd = max(-amax, min(amax, want))
            hist.append((t, cmd if record == 'sent' else want))
            out['est'] = max(out['est'], abs(pe - p))
            out['vel_est'] = max(out['vel_est'], abs(ve - v))
            if t <= T: out['track'] = max(out['track'], abs(p - pr))
            if trace and k % 100 == 0:
                out['trace'].append((round(t, 2), p - pr, pe - p))
        act += (cmd - act) * DT / FAN_LAG
        a = scale * act
        v += a * DT
        p += v * DT
        if step:
            out['over'] = max(out['over'], p - d)
            if abs(p - d) > 0.005: out['home'] = t
        elif out['at_end'] is None and t >= T + 3.0:
            out['at_end'] = abs(p - d)
    return out

def crossover(kp, kd):
    """(crossover frequency rad/s, phase margin without delay, degrees) for feedback kp + kd s on a double integrator."""
    from math import atan, degrees
    w = sqrt((kd * kd + sqrt(kd ** 4 + 4 * kp * kp)) / 2)
    return w, degrees(atan(w * kd / kp))
