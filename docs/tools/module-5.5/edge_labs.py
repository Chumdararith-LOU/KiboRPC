"""Offline checks for Module 5.5. Standard library only; no robot, simulator or judge.

The geometry helpers and scorer here are teaching stand-ins: the project's g.*,
scorer.evaluate, planner.py and tolerance_study.py were not supplied.
"""
import math, random
from types import SimpleNamespace

A, V, AL, WM = .010, .20, .18, .4363          # Module 5.1 E2 refit, teaching values
EDGE_POS_M, EDGE_ANG_DEG = .04, 4.0
EDGE_CHECK_DIST_FRAC, EDGE_CHECK_ANG_DEG = 0.5, 4.5
LV3_RADIUS_M, LV3_ANGLE_DEG = .10, 10.0

def profile_time(d, v, a):
    return 0.0 if d <= 0 else 2 * math.sqrt(d / a) if d <= v * v / a else d / v + v / a

add = lambda a, b: tuple(x + y for x, y in zip(a, b))
sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
scale = lambda a, k: tuple(x * k for x in a)
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
norm = lambda a: math.sqrt(dot(a, a))
unit = lambda a: scale(a, 1 / norm(a))
cross = lambda a, b: (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])

def qmul(a, b):
    aw, ax, ay, az = a; bw, bx, by, bz = b
    return (aw*bw - ax*bx - ay*by - az*bz, aw*bx + ax*bw + ay*bz - az*by,
            aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw)
def qrot(q, v):
    return qmul(qmul(q, (0.0,) + tuple(v)), (q[0], -q[1], -q[2], -q[3]))[1:]
def qangle(a, b):
    return math.degrees(2 * math.acos(min(1.0, abs(dot(a, b)))))
def slerp(a, b, t):
    d = dot(a, b)
    if d < 0: b, d = scale(b, -1), -d
    if d > 1 - 1e-12: return b
    th = math.acos(d)
    return add(scale(a, math.sin((1 - t) * th) / math.sin(th)), scale(b, math.sin(t * th) / math.sin(th)))
def random_q(rng):
    q = tuple(rng.gauss(0, 1) for _ in range(4)); return scale(q, 1 / norm(q))

def aim_from_here(p, marker, target_q):
    """Smallest turn of target_q that points its +X camera axis at the marker."""
    now, want = qrot(target_q, (1, 0, 0)), unit(sub(marker, p))
    axis = cross(now, want)
    if norm(axis) < 1e-12: return target_q
    half = math.acos(max(-1.0, min(1.0, dot(now, want)))) / 2
    n = unit(axis)
    return qmul((math.cos(half),) + scale(n, math.sin(half)), target_q)

def evaluate(p, q, spec):
    d = norm(sub(p, spec.position))
    want = unit(sub(spec.marker_position, p))
    centering = math.degrees(math.acos(max(-1.0, min(1.0, dot(qrot(q, (1, 0, 0)), want)))))
    aimed = aim_from_here(p, spec.marker_position, spec.target_q)
    delta = qmul(q, (aimed[0], -aimed[1], -aimed[2], -aimed[3]))
    roll = math.degrees(2 * math.atan2(abs(dot(delta[1:], want)), abs(delta[0])))     # twist about the view line
    level = 3 if d <= LV3_RADIUS_M and centering <= LV3_ANGLE_DEG and roll <= LV3_ANGLE_DEG else 0
    return {'level': level, 'distance': d, 'centering_deg': centering, 'roll_deg': roll}

def edge_target(nav, spec):
    """The lesson's function with its two faults repaired. Returns (p, q, fraction used)."""
    if nav is None:
        return spec.position, spec.target_q, None
    p0, q0 = nav
    away = norm(sub(p0, spec.position))                 # assumed meaning of away_from_target
    for frac in (1.0, 0.5, 0.0):
        shift = min(EDGE_POS_M * frac, away)
        p_cmd = spec.position
        if shift > 0:
            p_cmd = add(spec.position, scale(unit(sub(p0, spec.position)), shift))
        q_aim = aim_from_here(p_cmd, spec.marker_position, spec.target_q)
        turn = qangle(q0, q_aim)
        early = min(EDGE_ANG_DEG * frac, turn)
        q_cmd = q_aim if turn <= 1e-6 else slerp(q0, q_aim, 1 - early / turn)   # no divide by zero
        ev = evaluate(p_cmd, q_cmd, spec)
        if (ev['level'] == 3 and ev['distance'] <= EDGE_CHECK_DIST_FRAC * LV3_RADIUS_M + 1e-12
                and ev['centering_deg'] <= EDGE_CHECK_ANG_DEG and ev['roll_deg'] <= EDGE_CHECK_ANG_DEG):
            return p_cmd, q_cmd, frac
    return spec.position, spec.target_q, None

def fallback_experiment(n=20000, seed=55):
    rng = random.Random(seed); used = {}
    for i in range(n):
        pos = tuple(rng.uniform(-3, 3) for _ in range(3))
        marker = add(pos, scale(unit(tuple(rng.gauss(0, 1) for _ in range(3))), rng.uniform(.3, 1.5)))
        spec = SimpleNamespace(position=pos, marker_position=marker, target_q=random_q(rng))
        away = rng.choice((0.0, .01, .04, 1.0, 5.0))
        p0 = add(pos, scale(unit(tuple(rng.gauss(0, 1) for _ in range(3))), away))
        q0 = aim_from_here(p0, marker, spec.target_q) if i % 10 == 0 else random_q(rng)
        p, q, frac = edge_target((p0, q0), spec)
        used[frac] = used.get(frac, 0) + 1
        assert norm(sub(p, pos)) <= EDGE_POS_M + 1e-9
    return used

def path_saving(points, s):
    """Real path length saved when each stop is s short on the approach side."""
    here, total = points[0], 0.0
    for c in points[1:]:
        stop = add(c, scale(unit(sub(here, c)), s)); total += norm(sub(stop, here)); here = stop
    return sum(norm(sub(b, a)) for a, b in zip(points, points[1:])) - total

def shortest_order(pts):
    """Held-Karp: visit all middle points between a fixed first and last point."""
    mid = pts[1:-1]; n = len(mid)
    d = [[norm(sub(x, y)) for y in mid] for x in mid]
    best = [[math.inf] * n for _ in range(1 << n)]; parent = [[None] * n for _ in range(1 << n)]
    for i in range(n): best[1 << i][i] = norm(sub(pts[0], mid[i]))
    for mask in range(1, 1 << n):
        for i in range(n):
            v = best[mask][i]
            if v == math.inf: continue
            row = d[i]
            for j in range(n):
                if not mask >> j & 1 and v + row[j] < best[mask | 1 << j][j]:
                    best[mask | 1 << j][j] = v + row[j]; parent[mask | 1 << j][j] = i
    mask = (1 << n) - 1
    i = min(range(n), key=lambda k: best[mask][k] + norm(sub(mid[k], pts[-1])))
    order = []
    while i is not None:
        order.append(mid[i]); mask, i = mask ^ (1 << i), parent[mask][i]
    return [pts[0]] + order[::-1] + [pts[-1]]

def geometry_experiment(shortest, n=200, legs=12, seed=7, s=.04):
    rng = random.Random(seed); ratios = []
    for _ in range(n):
        pts = [tuple(rng.uniform(0, 6) for _ in range(3))]
        while len(pts) <= legs:
            c = tuple(rng.uniform(0, 6) for _ in range(3))
            if norm(sub(c, pts[-1])) > 1: pts.append(c)
        if shortest: pts = shortest_order(pts)
        ratios.append(path_saving(pts, s) / (legs * s))
    ratios.sort()
    return ratios[len(ratios)//20], sum(ratios)/len(ratios), ratios[-len(ratios)//20]

def labs():
    ang = math.radians
    def leg(s_cm, d_deg):
        return (profile_time(3, V, A) - profile_time(3 - s_cm/100, V, A)
                + profile_time(ang(90), WM, AL) - profile_time(ang(90 - d_deg), WM, AL))
    close = lambda x, y, tol=5e-4: abs(x - y) <= tol
    assert close(profile_time(.20, V, A), 8.944) and close(profile_time(.20, V, A) - profile_time(.15, V, A), 1.198)
    assert close(profile_time(.05, V, A), 4.472)
    assert close(leg(5, 6), .530) and close(leg(4, 4), .392)
    assert close(12 * leg(5, 6), 6.4, .05) and close(12 * leg(4, 4), 4.7, .05)
    assert close(298 * 1.03 + 6, 312.94, 1e-9) and close((300 - 6) / 1.03, 285.437)
    print('Labs A-C: all printed values reproduced.')

if __name__ == '__main__':
    labs()
    print('Tier used over 20,000 random approaches:', fallback_experiment())
    for shortest, name in ((False, 'random order'), (True, 'shortest order')):
        lo, mean, hi = geometry_experiment(shortest)
        print(f'Real distance saved / EdgeModel claim, {name}: mean {mean:.2f}, 5th-95th percentile {lo:.2f}-{hi:.2f}')
