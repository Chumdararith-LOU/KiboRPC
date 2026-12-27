"""Small models behind every number in the Part 8 lesson. Standard library only.

These are teaching models. They are not fanctl.py or fanmode.py.
"""
import math

MASS = 3.216                 # kg
LOAD_MAX = 0.95
TRACK_ABORT = 2.0            # m
PEAK = 0.142                 # N, the largest single-axis pulse in the notes

# Fan allocation matrices, copied from JAXA's public simulator
# (guidance_control/ctl_only/ctl.yaml, commit e88db9d, Apache 2.0).
# Columns: Fx, Fy, Fz, Tx, Ty, Tz. Fans 1 to 8. Fmax is 0.06 N.
A, B, C = 0.3315, 0.6027, 0.4911
X, Y, Z = 19.8198, 13.1935, 7.3257
FMAX = 0.06
WP = [(0, 0, 0, 0, 0, Z), (0, B, 0, X, 0, 0), (0, B, C, 0, Y, 0), (0, 0, C, X, Y, Z),
      (A, 0, C, X, 0, 0), (A, 0, 0, 0, Y, 0), (A, B, 0, X, Y, Z), (A, B, C, 0, 0, Z)]
WM = [(A, B, C, X, Y, 0), (A, 0, C, 0, Y, Z), (A, 0, 0, X, 0, Z), (A, B, 0, 0, 0, 0),
      (0, B, 0, 0, Y, Z), (0, B, C, X, 0, Z), (0, 0, C, 0, 0, 0), (0, 0, 0, X, Y, 0)]

def allocate(y):
    """Thrust on each fan for a wrench y, the way the public allocator does it."""
    f = [sum(p * max(v, 0) + m * max(-v, 0) for p, m, v in zip(wp, wm, y)) for wp, wm in zip(WP, WM)]
    low = min(f)
    return [x - low for x in f]

def capacity(y):
    """Largest multiple of wrench y before one fan passes 0.06 N."""
    return FMAX / max(allocate(y))

def force_capacity(u):
    n = math.sqrt(sum(c * c for c in u))
    return capacity([c / n for c in u] + [0, 0, 0])

def weakest_force(step=1.0):
    """Search the sphere for the direction with the least push."""
    best, lat = (9.0, None), -90.0
    while lat <= 90:
        lon = 0.0
        while lon < 360:
            a, b = math.radians(lat), math.radians(lon)
            u = (math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a))
            best = min(best, (force_capacity(u), u))
            lon += step
        lat += step
    return best

def share_that_holds(pulse=PEAK, load=LOAD_MAX, n=40000):
    """Share of all directions in which load x capacity beats the pulse."""
    golden = math.pi * (3 - math.sqrt(5))
    hits = 0
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        r = math.sqrt(1 - z * z)
        u = (r * math.cos(golden * i), r * math.sin(golden * i), z)
        hits += load * force_capacity(u) >= pulse
    return hits / n

CAP = {'nose': 0.181, 'z': 0.122, 'y': 0.0996, 'weak': 0.071}   # N, as the notes round them

def excursion(force, seconds, direction):
    """Fight a pulse at the run-time cap, then brake flat out when it ends.

    Returns drift during the pulse, speed at its end, slide afterwards and the total.
    This is the least any controller with that cap can manage from rest.
    """
    cap = LOAD_MAX * CAP[direction]
    a = max(0.0, force - cap) / MASS
    v = a * seconds
    during = 0.5 * a * seconds ** 2
    after = v * v / (2 * cap / MASS)
    return during, v, after, during + after

def longest_survived(force, direction):
    """Longest pulse whose total excursion stays within the 2 m abort."""
    cap = LOAD_MAX * CAP[direction]
    a = (force - cap) / MASS
    if a <= 0:
        return math.inf
    return math.sqrt(TRACK_ABORT / (0.5 * a * (1 + a / (cap / MASS))))

def braking(speed, direction):
    """Time and distance to stop, with no pulse acting."""
    a = LOAD_MAX * CAP[direction] / MASS
    return speed / a, speed * speed / (2 * a)

# Drag on the robot in the public simulator: force_table_linear.csv, relative speed to newtons.
DRAG_TABLE = [(0.0, 0.0), (0.8, 0.01216), (0.85, 0.013173), (0.9, 0.014185), (0.95, 0.015198),
              (1.0, 0.01621), (1.05, 0.02174), (1.1, 0.02727)]

def drag_table(speed):
    for (x0, y0), (x1, y1) in zip(DRAG_TABLE, DRAG_TABLE[1:]):
        if speed <= x1:
            return y0 + (y1 - y0) * (speed - x0) / (x1 - x0)
    return DRAG_TABLE[-1][1]

def drag_square(speed):
    """The notes' way: scale 0.027 N at 1.1 m/s by speed squared."""
    return 0.027 * (speed / 1.1) ** 2

def clock(rtf, play_minutes):
    """Wall minutes for a 300 s mission; simulated seconds inside playTime;
    simulated length of a 1.0 s wall-clock hold."""
    return 300 / rtf / 60, play_minutes * 60 * rtf, 1.0 * rtf

ALPHA = {'z': 0.358, 'x': 0.127}     # rad/s^2 left for stopping a spin, as the notes give it

def spin_drift(omega, axis):
    """Degrees turned while removing a spin of omega rad/s."""
    return math.degrees(omega ** 2 / (2 * ALPHA[axis]))

def fix_value(one_in, cost_per_failure, fix_cost):
    """Expected points lost per run without the fix, net gain of adopting it,
    and the failure rate (one in ...) at which the two are equal."""
    loss = cost_per_failure / one_in
    return loss, loss - fix_cost, cost_per_failure / fix_cost

def upper95(failures, runs):
    """Clopper-Pearson upper bound (two-sided 95 %) for a failure rate."""
    def cdf(p):
        return sum(math.comb(runs, k) * p ** k * (1 - p) ** (runs - k) for k in range(failures + 1))
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) > 0.025 else (lo, mid)
    return lo

def score(base, seconds):
    return base * (1 + (300 - seconds) / 300)
