"""Small models behind the Part 9 lesson. Standard library only. Not the team's tools."""
import math, random

SIGMA_P = 0.00085          # reported-position noise, m (from the notes)
MASS = 3.216               # kg
NOSE = 0.181               # N, JAXA public fan matrices (see Part 8)
RATE = 190.0               # pose lines per second (the technical report's figure)
WINDOW = 4000              # forward search window, lines

# ---------------------------------------------------------------- clock recovery
def path(seconds=200.0, rate=RATE, noise=SIGMA_P, seed=1):
    """A made-up flight: 6 s legs and 4 s holds, on a zig-zag that never repeats."""
    rng = random.Random(seed); pts = []
    stops = [(0.35 * k, 0.4 * (k % 2), 0.2 * (k % 3)) for k in range(40)]
    for i in range(int(seconds * rate)):
        t = i / rate; k = int(t // 10); s = t - 10 * k
        a, b = stops[k], stops[k + 1]
        f = min(s / 6.0, 1.0); f = f * f * (3 - 2 * f)
        pts.append(tuple(a[j] + (b[j] - a[j]) * f + rng.gauss(0, noise) for j in range(3)))
    return pts

def find(loc, p, start, window=WINDOW):
    best, bi = 1e9, start
    for i in range(start, min(len(loc), start + window)):
        q = loc[i]
        d = (q[0]-p[0])**2 + (q[1]-p[1])**2 + (q[2]-p[2])**2
        if d < best: best, bi = d, i
    return bi

def fit(loc, ib2, window=WINDOW):
    anchors, idx = [], 0
    for t, p in ib2:
        idx = find(loc, p, idx, window)
        anchors.append((t, idx))
    rate = (anchors[-1][1] - anchors[0][1]) / (anchors[-1][0] - anchors[0][0])
    t_first = anchors[0][0] - anchors[0][1] / rate
    return rate, t_first, anchors

def clock_run(seconds=200.0, every=1.0, drop_at=None, drop=0.0, seed=1, window=WINDOW):
    """Date every line, then compare with the truth. Returns worst error (s) and more."""
    loc = path(seconds, seed=seed)
    step = int(every * RATE)
    ib2 = [(i / RATE, tuple(round(v, 4) for v in loc[i])) for i in range(0, len(loc), step)]
    truth = [i / RATE for i in range(len(loc))]
    if drop > 0:
        a, b = int(drop_at * RATE), int((drop_at + drop) * RATE)
        loc = loc[:a] + loc[b:]; truth = truth[:a] + truth[b:]
        ib2 = [(t, p) for t, p in ib2 if not drop_at <= t < drop_at + drop]
    rate, t_first, anchors = fit(loc, ib2, window)
    errs = [t_first + i / rate - truth[i] for i in range(len(loc))]
    wrong = [abs(truth[min(i, len(truth)-1)] - t) for t, i in anchors]
    return {'worst': max(abs(e) for e in errs), 'anchor_worst': max(wrong), 'rate': rate,
            'anchors': len(anchors), 'errs': errs, 'truth': truth}

def drop_error(drop, drop_at, seconds=200.0):
    """Ideal anchors, one gap: worst time error of the two-point line (closed form)."""
    kept = seconds - drop
    rate_scale = kept / seconds                      # lines per second, relative
    before = drop_at / rate_scale - drop_at          # error just before the gap
    after = drop_at / rate_scale - (drop_at + drop)  # error just after it
    return max(abs(before), abs(after))

# ---------------------------------------------------------------- acceleration noise
def sigma_a(h, sp=SIGMA_P):            # central second difference
    return math.sqrt(6) * sp / h**2

def sigma_b(t, sp=SIGMA_P):            # mean acceleration from rest
    return 2 * math.sqrt(2) * sp / t**2

def sigma_c(h, n, sp=SIGMA_P):         # least-squares quadratic over [-h, h]
    return sp / h**2 * math.sqrt(45.0 / n)

def lag_mean(t, tau=0.01, force=NOSE):
    """Force the 'from rest' estimator reports for a step push with first-order lag."""
    x = t*t/2 - tau*t + tau*tau*(1 - math.exp(-t/tau))
    return force * 2 * x / t**2

# ---------------------------------------------------------------- batches
def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))

def power(n, sigma, delta, z=1.959964):
    """Unpaired two-sample z test, two-sided 5 %."""
    se = sigma * math.sqrt(2.0 / n); d = delta / se
    return phi(d - z) + phi(-d - z)

def n_for(sigma, delta, pw=0.8):
    zb = 0.8416212 if pw == 0.8 else None
    return math.ceil(2 * (sigma * (1.959964 + zb) / delta)**2)

# ---------------------------------------------------------------- the fake judge
def judge_samples(hold, step=0.01, want=1/30):
    """Count samples when 'nxt = t + want' is checked once per world step."""
    t, nxt, n, last = 0.0, 0.0, 0, None
    times = []
    while t <= hold + 1e-9:
        if t >= nxt - 1e-12:
            times.append(t); nxt = t + want
        t += step
    return times

def lv3_distance_share(half=0.35, radius=0.10):
    """Share of poses drawn uniformly in a cube that fall inside the sphere."""
    assert radius <= half
    return 4.0 / 3.0 * math.pi * radius**3 / (2 * half)**3

def tick_plan(step_ms, hz, hold):
    """Samples taken when 'next = now + 1/hz' is checked every step_ms of world time."""
    gap = math.ceil((1000.0 / hz) / step_ms - 1e-9) * step_ms
    return int(math.floor(hold * 1000.0 / gap + 1e-9)) + 1, 1000.0 / gap

def estimator_noise(which, span, sp=SIGMA_P):
    """A and C take h = span; B takes t = span. Returns m/s^2."""
    if which == 'A': return sigma_a(span, sp)
    if which == 'B': return sigma_b(span, sp)
    n = int(math.floor(2 * span * RATE / 4 + 1e-9)) + 1
    return sigma_c(span, n, sp)
