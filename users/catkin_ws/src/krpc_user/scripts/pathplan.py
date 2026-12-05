#!/usr/bin/env python3
"""v3.0: fly-through path planning for our fan controller.

The whole route (start -> checkpoints -> goal) becomes ONE path:
  * straight segments between points, and a short curve through every checkpoint the robot flies
    through (it passes exactly through the checkpoint centre, tangent = the bisector of the two legs);
  * full stops at the start, at the FIRST checkpoint (the judge's first answer takes about 3 s), at
    sharp corners and at the goal;
  * the attitude turns from one checkpoint attitude to the next along the path and is held at the
    checkpoint attitude inside a "judging zone" around each checkpoint;
  * the speed along the path is time-optimal (forward/backward passes) under the SAME fan rule as v2.4:
    at every sample the body-frame push + torque use at most PLAN_LOAD of any fan; speed <= V_MAX,
    turn rate <= W_MAX, and speed <= PASS_V inside judging zones.

traj = plan(points, quats, stops) -> Trajectory with ref(t) = (p, v, a, q, w_body, alpha_body), exactly
what fanctl.FanController.wrench() takes, plus the time each checkpoint is passed.
Python 3.6, standard library only.
"""
import bisect
import math

import fanctl
import fans
import geometry as g

DS = 0.01                 # m, path sample spacing
PASS_V = 0.08             # m/s, speed limit inside a judging zone
ZONE_PRE_M = 0.13         # m, judging zone before a checkpoint flown through: turn done, then report
ZONE_POST_M = 0.08        # m, ... and after it (the hold is centred on the checkpoint in time)
HOLD_LAG_S = 0.3          # s, the judge's hold starts about this long after the report ...
HOLD_S = 1.0              # s, ... and lasts this long: the report goes out LAG + HOLD/2 before the pass
ATT_LEAD_M = 0.0          # m, the turn into a zone ends this far before it (settling stretch)
HOLD_DIST_M = 0.07        # m, at planned speed the judged hold must stay this close to the checkpoint
SMOOTH_M = 0.05           # m, moving average on the turn rate per metre (no torque spikes at zone edges)
STOP_ZONE_M = 0.03        # m, zone on each side of a stopping point (the hold runs while departing)
REPORT_BEFORE_M = 0.04    # m, report this far before the checkpoint centre when flying through
TURN_MIN_M = 0.12         # m, path kept free between two zones for the turn (zones shrink on short legs)
ZONE_PRE_MIN_M = 0.05     # m, ... but never below these
ZONE_POST_MIN_M = 0.06
BLEND_M = 0.20            # m, corner curve length on each side of a checkpoint (shortened on short legs)
MIN_LEG_M = 0.25          # m, both ends of a shorter leg become full stops
STOP_ANGLE_DEG = 100.0    # corners sharper than this (angle between the legs) become full stops
A_HI = 0.2                # m/s2, search bound for the along-path acceleration
TORQUE_LOAD_MAX = 0.8     # planned turning alone uses at most this share of the fans (the controller's limiter
                          # keeps torque under 0.6 x 0.95; the rest is room for attitude corrections)
MASS = fanctl.MASS
INERTIA = fanctl.INERTIA


def _unit(v):
    n = g.v_norm(v)
    return [x / n for x in v] if n > 1e-12 else [0.0, 0.0, 0.0]


def _hermite(p0, m0, p1, m1, u):
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1
    h10 = u ** 3 - 2 * u ** 2 + u
    h01 = -2 * u ** 3 + 3 * u ** 2
    h11 = u ** 3 - u ** 2
    return [h00 * p0[k] + h10 * m0[k] + h01 * p1[k] + h11 * m1[k] for k in range(3)]


def _angle_axis(qa, qb):
    """Rotation from qa to qb in qa's body frame: (angle, unit axis)."""
    dq = g.q_mul(g.q_conj(qa), qb)
    if dq[3] < 0.0:
        dq = [-x for x in dq]
    s = math.sqrt(dq[0] ** 2 + dq[1] ** 2 + dq[2] ** 2)
    if s < 1e-9:
        return 0.0, [1.0, 0.0, 0.0]
    return 2.0 * math.atan2(s, dq[3]), [dq[0] / s, dq[1] / s, dq[2] / s]


class Trajectory(object):
    """A time-parameterised path. Arrays are per path sample (spacing DS)."""

    def __init__(self):
        self.p, self.T, self.K = [], [], []          # position, unit tangent, curvature vector (d2p/ds2)
        self.q, self.ws, self.als = [], [], []       # attitude, body rate per metre, body accel per metre^2
        self.vmax = []                               # speed cap per sample
        self.v, self.t = [], []                      # planned speed and time per sample
        self.cp_index = []                           # sample index of each route point (0 = start)
        self.stop = []                               # route point is a full stop?
        self.zone = []                               # (first, last) sample of each judging zone (None at the start)
        self.report_index = []                       # sample where the report goes out
        self.step = DS                               # actual sample spacing after resampling

    # ------------------------------------------------------------------ reference
    @property
    def duration(self):
        return self.t[-1]

    def cp_time(self, k):
        return self.t[self.cp_index[k]]

    def index_at(self, t):
        i = bisect.bisect_right(self.t, t) - 1
        return max(0, min(i, len(self.t) - 2))

    def gap_q(self, gi, s):
        """Attitude in turn gi at path length s: smoothstep about the axis from qa to qb, with end terms that
        match the rates of the zones on both sides: qa * exp(wa L ha(x)) * exp(axis ang f(x)) * exp(wb L hb(x))."""
        ia, ib, qa, axis, ang, wa, wb = self.gaps[gi]
        L = (ib - ia) * self.step
        x = max(0.0, min(1.0, (s - ia * self.step) / L))
        f = 3 * x * x - 2 * x ** 3
        ha = x * (1 - x) ** 2
        hb = -x * x * (1 - x)
        q = qa
        if ha > 0.0 and any(wa):
            q = g.q_mul(q, _expq(g.v_scale(wa, L * ha)))
        q = g.q_mul(q, g.q_from_axis_angle(axis, ang * f))
        if hb < 0.0 and any(wb):
            q = g.q_mul(q, _expq(g.v_scale(wb, L * hb)))
        return g.q_normalize(q)

    def att(self, s):
        """Attitude, body rate per metre and body acceleration per metre^2 at path length s."""
        N = len(self.p)
        x = max(0.0, min(N - 1.0, s / self.step))
        i = min(int(x), N - 2)
        u = x - i
        gi = None
        for c in (self.gap_of[i], self.gap_of[i + 1]):
            if c is not None and self.gaps[c][0] * self.step - 1e-9 <= s <= self.gaps[c][1] * self.step + 1e-9:
                gi = c
                break
        if gi is not None:
            ia, ib = self.gaps[gi][0], self.gaps[gi][1]
            L = (ib - ia) * self.step
            h = 0.02 * L
            s0 = max(ia * self.step + h, min(ib * self.step - h, s))
            qm, q0, qp = self.gap_q(gi, s0 - h), self.gap_q(gi, s), self.gap_q(gi, s0 + h)
            rm = _rotvec(g.q_mul(g.q_conj(q0), qm)) if s0 == s else _rotvec(g.q_mul(g.q_conj(self.gap_q(gi, s0)), qm))
            c = q0 if s0 == s else self.gap_q(gi, s0)
            rp = _rotvec(g.q_mul(g.q_conj(c), qp))
            w = [(rp[k] - rm[k]) / (2 * h) for k in range(3)]
            al = [(rp[k] + rm[k]) / (h * h) for k in range(3)]
            return q0, w, al
        q = g.q_normalize(g.q_slerp(self.q[i], self.q[i + 1], u))
        return q, self.ws_fd[i], self.als_fd[i]

    def ref(self, t):
        if t >= self.t[-1]:
            i = len(self.t) - 1
            z = [0.0, 0.0, 0.0]
            return self.p[i], z, z, self.q[i], z, z
        t = max(0.0, t)
        i = self.index_at(t)
        dt = self.t[i + 1] - self.t[i]
        f = (t - self.t[i]) / dt if dt > 1e-9 else 0.0
        v0, v1 = self.v[i], self.v[i + 1]
        at = (v1 * v1 - v0 * v0) / (2.0 * self.step)           # along-path acceleration on this sample
        v = v0 + (v1 - v0) * f
        ds = (v0 * (t - self.t[i]) + 0.5 * at * (t - self.t[i]) ** 2) if dt > 1e-9 else 0.0
        u = max(0.0, min(1.0, ds / self.step))
        p = [self.p[i][k] + (self.p[i + 1][k] - self.p[i][k]) * u for k in range(3)]
        T, K = self.T[i], self.K[i]
        vel = g.v_scale(T, v)
        acc = g.v_add(g.v_scale(T, at), g.v_scale(K, v * v))
        q, ws, als = self.att(self.step * (i + u))
        w = g.v_scale(ws, v)
        al = g.v_add(g.v_scale(als, v * v), g.v_scale(ws, at))
        return p, vel, acc, q, w, al

    def s_at(self, t):
        """Path length flown at time t (for path following)."""
        if t >= self.t[-1]:
            return self.step * (len(self.t) - 1)
        i = self.index_at(max(0.0, t))
        dt = self.t[i + 1] - self.t[i]
        f = (t - self.t[i]) / dt if dt > 1e-9 else 0.0
        return self.step * (i + f)


# ---------------------------------------------------------------------- geometry of the path
def _build_path(points, stops):
    """Dense polyline through all points with corner curves at pass points. Returns (dense list, index of each point)."""
    n = len(points)
    dirs = [_unit(g.v_sub(points[k + 1], points[k])) for k in range(n - 1)]
    lens = [g.distance(points[k], points[k + 1]) for k in range(n - 1)]
    blend = [0.0] * n
    for k in range(1, n - 1):
        if not stops[k]:
            blend[k] = min(BLEND_M, 0.4 * lens[k - 1], 0.4 * lens[k])
    dense, idx = [list(points[0])], [0]
    for k in range(n - 1):
        a = points[k]
        b = points[k + 1]
        start = g.v_add(a, g.v_scale(dirs[k], blend[k]))       # after the previous corner curve
        end = g.v_sub(b, g.v_scale(dirs[k], blend[k + 1]))     # before the next corner curve
        seg = g.distance(start, end)
        m = max(1, int(seg / 0.002))
        for j in range(1, m + 1):
            dense.append(g.v_add(start, g.v_scale(g.v_sub(end, start), j / float(m))))
        if k + 1 < n - 1 and blend[k + 1] > 0.0:
            r = blend[k + 1]
            tb = _unit(g.v_add(dirs[k], dirs[k + 1]))
            after = g.v_add(b, g.v_scale(dirs[k + 1], r))
            m = max(4, int(r / 0.002))
            for j in range(1, m + 1):                               # end -> checkpoint
                dense.append(_hermite(end, g.v_scale(dirs[k], r), b, g.v_scale(tb, r), j / float(m)))
            idx.append(len(dense) - 1)
            for j in range(1, m + 1):                               # checkpoint -> after
                dense.append(_hermite(b, g.v_scale(tb, r), after, g.v_scale(dirs[k + 1], r), j / float(m)))
        else:
            idx.append(len(dense) - 1)
    return dense, idx


def _resample(dense, idx):
    """Uniform spacing DS by arc length. Returns (points, index of each route point)."""
    cum = [0.0]
    for i in range(1, len(dense)):
        cum.append(cum[-1] + g.distance(dense[i - 1], dense[i]))
    total = cum[-1]
    m = int(round(total / DS))
    out, j = [], 0
    for i in range(m + 1):
        s = min(total, i * total / float(m)) if m > 0 else 0.0
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        seg = cum[j + 1] - cum[j]
        f = (s - cum[j]) / seg if seg > 1e-12 else 0.0
        out.append([dense[j][k] + (dense[j + 1][k] - dense[j][k]) * f for k in range(3)])
    step = total / float(m) if m > 0 else DS
    new_idx = [int(round(cum[i] / step)) for i in idx]
    return out, new_idx, step


# ---------------------------------------------------------------------- the speed profile
def _load(i, v, at, traj):
    acc = g.v_add(g.v_scale(traj.T[i], at), g.v_scale(traj.K[i], v * v))
    F = g.q_rotate(g.q_conj(traj.q[i]), g.v_scale(acc, MASS))
    al = g.v_add(g.v_scale(traj.als[i], v * v), g.v_scale(traj.ws[i], at))
    Tq = [INERTIA[k] * al[k] for k in range(3)]
    lt = fans.load([0.0, 0.0, 0.0], Tq)
    return max(fans.load(F, Tq), lt * fanctl.PLAN_LOAD / TORQUE_LOAD_MAX)


def _v_cap(i, traj, limit):
    hi = traj.vmax[i]
    if hi <= 0.0:
        return 0.0
    if _load(i, hi, 0.0, traj) <= limit:
        return hi
    lo = 0.0
    for _ in range(16):
        mid = 0.5 * (lo + hi)
        if _load(i, mid, 0.0, traj) <= limit:
            lo = mid
        else:
            hi = mid
    return lo


def _a_bound(i, v, traj, limit, sign):
    """Largest |a| (sign +1: speeding up, -1: braking) that keeps the load within limit at speed v."""
    if _load(i, v, 0.0, traj) > limit:
        return 0.0
    if _load(i, v, sign * A_HI, traj) <= limit:
        return A_HI
    lo, hi = 0.0, A_HI
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        if _load(i, v, sign * mid, traj) <= limit:
            lo = mid
        else:
            hi = mid
    return lo


def _expq(r):
    th = math.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2)
    if th < 1e-12:
        return [0.0, 0.0, 0.0, 1.0]
    return g.q_from_axis_angle([x / th for x in r], th)


def _rotvec(q):
    if q[3] < 0.0:
        q = [-x for x in q]
    s = math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2)
    if s < 1e-12:
        return [0.0, 0.0, 0.0]
    ang = 2.0 * math.atan2(s, q[3])
    return [q[0] / s * ang, q[1] / s * ang, q[2] / s * ang]


def corner_stops(points, stops):
    """The stop flags plan() will use: the given ones, corners sharper than STOP_ANGLE_DEG, and both ends of
    legs shorter than MIN_LEG_M (no room to turn at speed between them)."""
    stops = list(stops)
    for k in range(len(points) - 1):
        if g.distance(points[k], points[k + 1]) < MIN_LEG_M:
            stops[k] = stops[k + 1] = True
    for k in range(1, len(points) - 1):
        a = _unit(g.v_sub(points[k], points[k - 1]))
        b = _unit(g.v_sub(points[k + 1], points[k]))
        ang = math.degrees(math.acos(max(-1.0, min(1.0, g.v_dot(a, b)))))
        if ang > STOP_ANGLE_DEG:
            stops[k] = True
    return stops


def plan(points, quats, stops, pass_v=None, load=None, markers=None):
    """points/quats: route poses (0 = start, last = goal); stops: full stop at each point?
    markers: marker position per point (None for the start): inside a judging zone the robot aims at it."""
    pass_v = PASS_V if pass_v is None else pass_v
    limit = fanctl.PLAN_LOAD if load is None else load
    n = len(points)
    stops = corner_stops(points, stops)
    # sharp corners become stops
    for k in range(1, n - 1):
        a = _unit(g.v_sub(points[k], points[k - 1]))
        b = _unit(g.v_sub(points[k + 1], points[k]))
        if math.degrees(math.acos(max(-1.0, min(1.0, g.v_dot(a, b))))) > STOP_ANGLE_DEG:
            stops[k] = True
    dense, idx = _build_path(points, stops)
    pts, idx, step = _resample(dense, idx)
    tr = Trajectory()
    tr.p, tr.cp_index, tr.stop, tr.step = pts, idx, stops, step
    N = len(pts)
    # tangent and curvature by finite differences (curvature 0 at stops, where the speed is 0 anyway)
    for i in range(N):
        a = pts[max(0, i - 1)]
        b = pts[min(N - 1, i + 1)]
        tr.T.append(_unit(g.v_sub(b, a)))
        if 0 < i < N - 1:
            tr.K.append([(pts[i + 1][k] - 2 * pts[i][k] + pts[i - 1][k]) / (step * step) for k in range(3)])
        else:
            tr.K.append([0.0, 0.0, 0.0])
    for k in range(n):
        if stops[k]:
            tr.K[idx[k]] = [0.0, 0.0, 0.0]
    # judging zones: [first, last] sample per point (none at the start)
    pre = [0] * n
    post = [0] * n
    for k in range(1, n):
        if stops[k] or k == n - 1:
            pre[k] = post[k] = int(round(STOP_ZONE_M / step))
        else:
            pre[k], post[k] = int(round(ZONE_PRE_M / step)), int(round(ZONE_POST_M / step))
    if n > 1:
        post[n - 1] = 0
    # short legs: shrink the zones on both sides so the turn keeps TURN_MIN_M of path
    turn_min = int(round(TURN_MIN_M / step))
    for k in range(n - 1):
        avail = idx[k + 1] - idx[k] - turn_min
        need = post[k] + pre[k + 1]
        if k + 1 > 0 and need > avail and need > 0:
            f = max(0.0, avail) / float(need)
            fl_post = 0 if (k == 0) else (int(round(ZONE_POST_MIN_M / step)) if not stops[k] else post[k])
            fl_pre = int(round(ZONE_PRE_MIN_M / step)) if not (stops[k + 1] or k + 1 == n - 1) else pre[k + 1]
            post[k] = max(min(post[k], fl_post), int(post[k] * f))
            pre[k + 1] = max(min(pre[k + 1], fl_pre), int(pre[k + 1] * f))
    tr.zone = [None] + [(max(0, idx[k] - pre[k]), min(N - 1, idx[k] + post[k])) for k in range(1, n)]
    # never let two zones touch: a stop's zone shrinks to the stop itself, two passes split with a gap
    for k in range(1, n - 1):
        a0, b0 = tr.zone[k]
        a1, b1 = tr.zone[k + 1]
        if b0 + 2 < a1:
            continue
        if stops[k]:
            b0 = idx[k]
        if stops[k + 1] or k + 1 == n - 1:
            a1 = idx[k + 1]
        if b0 + 2 >= a1:
            m = (idx[k] + idx[k + 1]) // 2
            b0, a1 = max(idx[k], min(b0, m - 2)), min(idx[k + 1], max(a1, m + 2))
        tr.zone[k], tr.zone[k + 1] = (a0, b0), (a1, b1)
    tr.report_index = [None] + [(idx[k] - int(round(REPORT_BEFORE_M / step))) if (not stops[k] and k < n - 1) else idx[k]
                                for k in range(1, n)]
    tr.q = [None] * N
    tr.gaps = []
    # inside a zone: aim at the marker from the path point (centering and roll stay 0 as the robot moves)
    for k in range(1, n):
        a, b = tr.zone[k]
        for i in range(a, b + 1):
            if markers is not None and markers[k] is not None:
                tr.q[i] = g.aim_from_here(pts[i], markers[k], quats[k])
            else:
                tr.q[i] = list(quats[k])
    # between zones: a smoothstep turn from the attitude leaving one zone to the attitude entering the next
    for k in range(n - 1):
        ia = idx[0] if k == 0 else tr.zone[k][1]
        ib = tr.zone[k + 1][0]
        if k == 0:
            tr.q[ia] = list(quats[0])
        if ib <= ia:                                    # zones overlap: hand over at once
            continue
        lead = min(int(round(ATT_LEAD_M / step)), (ib - ia) // 3)
        for i in range(ib - lead, ib):                  # the turn ends a little before the zone: time to settle
            if markers is not None and markers[k + 1] is not None:
                tr.q[i] = g.aim_from_here(pts[i], markers[k + 1], quats[k + 1])
            else:
                tr.q[i] = list(quats[k + 1])
        ib -= lead
        qa, qb = tr.q[ia], tr.q[ib]
        ang, axis = _angle_axis(qa, qb)
        # rates (per metre, body frame) at both ends, so the turn joins the zones' aiming without a jump
        wa = [0.0, 0.0, 0.0]
        if k > 0 and ia - 1 >= 0 and tr.q[ia - 1] is not None:
            wa = [x / step for x in _rotvec(g.q_mul(g.q_conj(tr.q[ia - 1]), qa))]
        wb = [0.0, 0.0, 0.0]
        if ib + 1 < N and tr.q[ib + 1] is not None:
            wb = [x / step for x in _rotvec(g.q_mul(g.q_conj(qb), tr.q[ib + 1]))]
        tr.gaps.append((ia, ib, qa, axis, ang, wa, wb))
        for i in range(ia + 1, ib):
            tr.q[i] = tr.gap_q(len(tr.gaps) - 1, i * step)
    for i in range(N):
        if tr.q[i] is None:
            tr.q[i] = tr.q[i - 1]
    # body rate per metre and its derivative: exact in the turns between zones (smoothstep about a fixed body
    # axis), by finite differences of the attitude elsewhere (zones: slow changes only)
    raw = []                                           # per interval i..i+1: exactly the slerp's rate
    for i in range(N):
        j = min(N - 1, i + 1)
        r = _rotvec(g.q_mul(g.q_conj(tr.q[i]), tr.q[j])) if j > i else [0.0, 0.0, 0.0]
        raw.append([x / step for x in r])
    tr.gap_of = [None] * N
    for gi, gp in enumerate(tr.gaps):
        ia, ib = gp[0], gp[1]
        for i in range(ia, ib + 1):
            tr.gap_of[i] = gi
    tr.ws_fd = raw
    tr.als_fd = [[0.0, 0.0, 0.0]] * N                  # zones: slow attitude changes, no feed-forward needed
    tr.ws, tr.als = [], []
    for i in range(N):
        q_, w_, a_ = tr.att(i * step)
        tr.ws.append(w_)
        tr.als.append(a_)
    # speed caps
    tr.vmax = [fanctl.V_MAX] * N
    for i in range(N):
        wn = g.v_norm(tr.ws[i])
        if wn > 1e-9:
            tr.vmax[i] = min(tr.vmax[i], fanctl.W_MAX / wn)
    for k in range(1, n):
        for i in range(tr.zone[k][0], tr.zone[k][1] + 1):
            tr.vmax[i] = min(tr.vmax[i], pass_v)
        if stops[k] or k == 0 or k == n - 1:
            tr.vmax[idx[k]] = 0.0
    cap = [_v_cap(i, tr, limit) for i in range(N)]
    # backward pass (braking), then forward pass (speeding up)
    vb = [0.0] * N
    for i in range(N - 2, -1, -1):
        d = _a_bound(i + 1, vb[i + 1], tr, limit, -1.0)
        vb[i] = min(cap[i], math.sqrt(vb[i + 1] ** 2 + 2.0 * d * step))
    v = [0.0] * N
    for i in range(N - 1):
        a = _a_bound(i, v[i], tr, limit, +1.0)
        v[i + 1] = min(vb[i + 1], math.sqrt(v[i] ** 2 + 2.0 * a * step))
    # never 0 between two samples except at real stops (keeps time finite)
    t = [0.0]
    for i in range(N - 1):
        vm = 0.5 * (v[i] + v[i + 1])               # constant acceleration over a sample: exact
        t.append(t[-1] + step / max(vm, 1e-4))
    tr.v, tr.t = v, t
    # report moments: centre the judge's hold on the pass, inside the zone; and the window of report moments
    # whose whole hold (at planned speed) stays inside the zone and within HOLD_DIST_M of the checkpoint
    tr.report_window = [None] * n
    for k in range(1, n):
        if tr.stop[k] or k == n - 1:
            tr.report_window[k] = (idx[k], None)
            continue
        a, b = tr.zone[k]
        i = idx[k]
        while i > a and t[idx[k]] - t[i - 1] <= HOLD_LAG_S + 0.5 * HOLD_S:
            i -= 1
        tr.report_index[k] = i
        good = []
        for j in range(a, idx[k] + 1):
            te = t[j] + HOLD_LAG_S + HOLD_S + 0.2
            if te > t[b]:
                break
            m = j
            ok = True
            while m <= b and t[m] <= te:
                if t[m] >= t[j] + HOLD_LAG_S and g.distance(pts[m], pts[idx[k]]) > HOLD_DIST_M:
                    ok = False
                    break
                m += 1
            if ok:
                good.append(j)
        lo, hi = (good[0], good[-1]) if good else (i, i)
        tr.report_index[k] = max(lo, min(hi, i))
        tr.report_window[k] = (lo, hi)
    return tr
