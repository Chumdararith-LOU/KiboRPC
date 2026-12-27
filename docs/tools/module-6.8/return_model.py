"""A one-axis toy of the return to the line, built to test the Module 6.8 lesson's claims.

It uses the notes' gains and return_speed settings, a 20 ms control step and a 10 ms fan lag.
The fans' push is clipped to share x capacity. No delay, noise, trim or turning.
It is not your fanctl.py. Capacities come from JAXA's public fan layout (see leg_model.py).
"""
from math import copysign, sqrt

MASS = 3.216
CAP = {'weakest': 0.071, 'y': 0.09955, 'z': 0.1222, 'x': 0.1810}   # N, fans.load == 1
KP, KD = 1.44, 2.16
VC_MAX, RET_VMAX, RET_ETA, MARGIN = 0.06, 0.20, 0.4, 0.03
QUIET, HOT = 0.95, 0.38          # share of the capacity left for the push
ABORT = 2.0

def cap_speed(d, cap, eta=RET_ETA, vmax=RET_VMAX):
    """return_speed: d is the distance from the line in metres."""
    if eta <= 0 or d <= MARGIN:
        return VC_MAX
    return max(VC_MAX, min(vmax, sqrt(2 * eta * cap / MASS * (d - MARGIN))))

def d_floor(cap, eta=RET_ETA):
    return MARGIN + VC_MAX ** 2 / (2 * eta * cap / MASS)

def d_ceil(cap, eta=RET_ETA, vmax=RET_VMAX):
    return MARGIN + vmax ** 2 / (2 * eta * cap / MASS)

def command(d, v, cap, eta, vmax, share):
    """Braking/pushing order (m/s^2, positive = toward the line). d = distance still to go."""
    vc = KP / KD * d
    c = cap_speed(abs(d), cap, eta, vmax)
    if abs(vc) > c:
        vc = copysign(c, vc)
    limit = share * cap / MASS
    return max(-limit, min(limit, KD * (vc - v)))

def run(d0, cap=CAP['y'], eta=RET_ETA, vmax=RET_VMAX, share=QUIET, v0=0.0, seconds=150.0, dt=0.002, keep=False):
    """Return from d0 metres. over = farthest past the line, settle = last time outside 5 cm."""
    d, v, act, a = d0, v0, 0.0, 0.0
    over = settle = peak = 0.0
    trace = []
    for k in range(int(round(seconds / dt))):
        t = k * dt
        if k % 10 == 0:
            a = command(d, v, cap, eta, vmax, share)
            if abs(d) > 0.05:
                settle = t
            if keep and k % 100 == 0:
                trace.append((round(t, 2), d))
        act += (a - act) * dt / 0.01
        v += act * dt
        d -= v * dt
        over = max(over, -d)
        peak = max(peak, v)
    return dict(over=over, settle=settle, peak=peak, trace=trace)

def formula_at_speed(d, R):
    """The notes' overshoot: already at the curve's speed at distance d."""
    return (R - 1) * d - R * MARGIN

def formula_from_rest(d, R):
    """Start at rest, speed up with the real authority, brake where you meet the curve."""
    return ((R - 1) * d - 2 * R * MARGIN) / (1 + R)

def pulse(cap, force=0.14, seconds=16.0, total=90.0, dt=0.002, keep=False):
    """A steady force pushes the robot off a line while it fights with the quiet share.
    x = distance from the line. Returns where it is when the pulse ends, and the farthest point."""
    x = v = act = a = 0.0
    peak, cross, end = 0.0, None, None
    trace = []
    for k in range(int(round(total / dt))):
        t = k * dt
        if k % 10 == 0:
            # command() works with the distance to go and the speed toward the line
            a = command(x, -v, cap, RET_ETA, RET_VMAX, QUIET)
            if keep and k % 250 == 0:
                trace.append((round(t, 2), x))
        act += (a - act) * dt / 0.01
        if end is None and t >= seconds:
            end = (x, v)
        v += ((force / MASS if t < seconds else 0.0) - act) * dt
        x += v * dt
        if cross is None and x >= ABORT:
            cross = t
        peak = max(peak, x)
    return dict(at_end=end[0], speed=end[1], peak=peak, cross=cross, trace=trace)

def textbook(cap, force=0.14, seconds=16.0):
    """The notes' table: half a t squared, up to the end of the pulse."""
    return max(0.0, 0.5 * (force - QUIET * cap) / MASS * seconds ** 2)
