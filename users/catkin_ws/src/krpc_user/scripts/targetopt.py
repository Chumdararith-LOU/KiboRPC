# -*- coding: utf-8 -*-
"""v2.7: Route + Lv3 checkpoint target optimizer and asymmetric nose-arc leg profile.

Pure Python 3.6 (standard library only, no numpy, no ROS) so it runs both inside
the robot node and in offline tests.

Components:
  1. AsymLeg: simultaneous smooth turn + push trajectory that accelerates out of
     checkpoints at up to 88% fan load (optionally bowing attitude toward the +-X
     strong fan axis, with body +-Z rolled toward ISS +-Y) while braking at <= 66%
     fan load so tailwind/crosswind pulses never cause wall overshoots. Falls back
     to fanctl.Leg whenever shorter.
  2. top_k_routes: Held-Karp dynamic programming returning up to k distinct full-
     coverage route orders so candidate routes can be compared after target tuning.
  3. optimize_route_targets: coordinate descent over safe Lv3 sphere interiors and
     attitude cones minimizing total leg flight duration along a route, keeping the
     first checkpoint at its exact centre for the ~3 s initial judge wait.
"""
import bisect
import math

import fans
import geometry as g
import scorer

LOAD_ACC = 0.88
LOAD_BRK = 0.66
ASYM_V_MAX = 0.31
ASYM_W_MAX = 0.64
ASYM_BETA = 0.45

R_OPT_MAX = 0.046          # m, max target offset from checkpoint centre (Lv3 is 0.10 m)
ANG_OPT_MAX = 4.0          # deg, max centering / roll at planned target (Lv3 is 10.0 deg)
GOAL_R_MAX = 0.032         # m, tighter target offset at the final goal checkpoint
GOAL_ANG_MAX = 3.0         # deg


def _rotvec_between(qa, qb):
    dq = g.q_mul(g.q_conj(qa), qb)
    if dq[3] < 0.0:
        dq = [-x for x in dq]
    s = math.sqrt(dq[0] * dq[0] + dq[1] * dq[1] + dq[2] * dq[2])
    if s < 1e-12:
        return [0.0, 0.0, 0.0]
    ang = 2.0 * math.atan2(s, dq[3])
    return [dq[0] / s * ang, dq[1] / s * ang, dq[2] / s * ang]


def _bezier_q(q0, qm, q1, u_param):
    a = g.q_slerp(q0, qm, u_param)
    b = g.q_slerp(qm, q1, u_param)
    return g.q_slerp(a, b, u_param)


def _best_cruise_q(q0, q1, u, torque_cap_fn):
    q_mid_geo = g.q_slerp(q0, q1, 0.5)
    best = None
    for sgn in (1.0, -1.0):
        bx = g.q_rotate(q_mid_geo, [sgn, 0.0, 0.0])
        q_base = g.q_normalize(g.q_mul(g.q_shortest_arc(bx, u), q_mid_geo))
        for k in range(12):
            phi = 2.0 * math.pi * k / 12.0
            qc = g.q_normalize(g.q_mul(g.q_from_axis_angle(u, phi), q_base))
            r1, r2 = _rotvec_between(q0, qc), _rotvec_between(qc, q1)
            n1, n2 = g.v_norm(r1), g.v_norm(r2)
            c1 = n1 / math.sqrt(max(torque_cap_fn(r1) / 0.0135, 1e-6)) if n1 > 1e-6 else 0.0
            c2 = n2 / math.sqrt(max(torque_cap_fn(r2) / 0.0135, 1e-6)) if n2 > 1e-6 else 0.0
            bz_w = g.q_rotate(qc, [0.0, 0.0, 1.0])
            cost = (c1 + c2) - 0.35 * abs(bz_w[1])
            if best is None or cost < best[0]:
                best = (cost, qc)
    return best[1]


def solve_asym_arc(p0, q0, p1, q1, d, u, qc, beta, mass, inertia, v_max, w_max, load_acc, load_brk):
    M = max(24, min(52, int(math.ceil(d / 0.04))))
    ds = d / float(M)
    qm = g.q_slerp(g.q_slerp(q0, q1, 0.5), qc, beta) if beta > 1e-6 else None
    qs = []
    for i in range(M + 1):
        f = i / float(M)
        ua = f * f * (3.0 - 2.0 * f)
        qs.append(g.q_slerp(q0, q1, ua) if qm is None else _bezier_q(q0, qm, q1, ua))

    ws = []
    for i in range(M + 1):
        if i == 0:
            ws.append([x / ds for x in _rotvec_between(qs[0], qs[1])])
        elif i == M:
            ws.append([x / ds for x in _rotvec_between(qs[M - 1], qs[M])])
        else:
            rm = _rotvec_between(qs[i], qs[i - 1])
            rp = _rotvec_between(qs[i], qs[i + 1])
            ws.append([(rp[k] - rm[k]) / (2.0 * ds) for k in range(3)])

    als = []
    for i in range(M + 1):
        if i == 0:
            als.append([(ws[1][k] - ws[0][k]) / ds for k in range(3)])
        elif i == M:
            als.append([(ws[M][k] - ws[M - 1][k]) / ds for k in range(3)])
        else:
            als.append([(ws[i + 1][k] - ws[i - 1][k]) / (2.0 * ds) for k in range(3)])

    ub_node = [g.q_rotate(g.q_conj(qs[i]), u) for i in range(M + 1)]
    vmax_node = [v_max] * (M + 1)
    vmax_node[0] = 0.0
    vmax_node[M] = 0.0
    for i in range(1, M):
        wn = g.v_norm(ws[i])
        if wn > 1e-6:
            vmax_node[i] = min(vmax_node[i], w_max / wn)
        Iw = [inertia[k] * ws[i][k] for k in range(3)]
        gy = g.v_cross(ws[i], Iw)
        T_u = [inertia[k] * als[i][k] + gy[k] for k in range(3)]
        tl = fans.load([0.0, 0.0, 0.0], T_u)
        if tl > 1e-9:
            lim = load_acc if i < M // 2 else load_brk
            vmax_node[i] = min(vmax_node[i], math.sqrt(0.55 * lim / tl))

    def max_along_acc(i, v_sq, sign, load_lim):
        ub = ub_node[i]
        ws_i, als_i = ws[i], als[i]
        Iw = [inertia[k] * ws_i[k] for k in range(3)]
        gy = g.v_cross(ws_i, Iw)
        T0 = [(inertia[k] * als_i[k] + gy[k]) * v_sq for k in range(3)]
        if fans.load([0.0, 0.0, 0.0], T0) >= load_lim:
            return 0.0
        lo, hi = 0.0, 0.058
        for _ in range(9):
            mid = 0.5 * (lo + hi)
            at = sign * mid
            Fb = [mass * at * ub[k] for k in range(3)]
            Tb = [T0[k] + inertia[k] * ws_i[k] * at for k in range(3)]
            if fans.load(Fb, Tb) <= load_lim:
                lo = mid
            else:
                hi = mid
        return lo

    v = list(vmax_node)
    for i in range(M):
        v_sq = v[i] * v[i]
        am = max_along_acc(i, v_sq, 1.0, load_acc)
        v_next = math.sqrt(max(0.0, v_sq + 2.0 * am * ds))
        if v_next < v[i + 1]:
            v[i + 1] = v_next
    for i in range(M, 0, -1):
        v_sq = v[i] * v[i]
        am = max_along_acc(i, v_sq, -1.0, load_brk)
        v_prev = math.sqrt(max(0.0, v_sq + 2.0 * am * ds))
        if v_prev < v[i - 1]:
            v[i - 1] = v_prev

    t_arr = [0.0] * (M + 1)
    for i in range(M):
        v_avg = 0.5 * (v[i] + v[i + 1])
        if v_avg <= 1e-6:
            return None
        t_arr[i + 1] = t_arr[i] + ds / v_avg
    return (t_arr[-1], ds, M, qs, ws, als, v, t_arr)


class AsymLeg(object):
    """Reference leg with fast departure acceleration and conservative braking reserve."""
    is_nose_arc = True

    def __init__(self, p0, q0, p1, q1, base_leg_cls=None, mass=3.216, inertia=None,
                 torque_cap_fn=None, v_max=None, w_max=None, load_acc=None, load_brk=None, max_beta=None):
        import fanctl
        base_cls = fanctl.BalancedLeg if base_leg_cls is None else base_leg_cls
        inertia = fanctl.INERTIA if inertia is None else inertia
        torque_cap_fn = fanctl.torque_cap if torque_cap_fn is None else torque_cap_fn
        vm = ASYM_V_MAX if v_max is None else v_max
        wm = ASYM_W_MAX if w_max is None else w_max
        la = LOAD_ACC if load_acc is None else load_acc
        lb = LOAD_BRK if load_brk is None else load_brk
        mb = ASYM_BETA if max_beta is None else max_beta

        self.p0, self.q0 = list(p0), g.q_normalize(q0)
        self.p1, self.q1 = list(p1), g.q_normalize(q1)
        self.d = g.distance(p0, p1)
        self.u = g.v_scale(g.v_sub(p1, p0), 1.0 / self.d) if self.d > 1e-6 else [1.0, 0.0, 0.0]
        base = base_cls(p0, q0, p1, q1, v_max=vm, w_max=wm)
        self.ang = base.ang
        if self.d < 0.25:
            self._arc = None
            self._base = base
            self.duration = base.duration
            return

        qc = _best_cruise_q(self.q0, self.q1, self.u, torque_cap_fn) if mb > 0.0 else self.q0
        betas = (0.0,) if mb <= 0.0 else (0.0, mb)
        best_sol = None
        for b in betas:
            sol = solve_asym_arc(self.p0, self.q0, self.p1, self.q1, self.d, self.u, qc, b,
                                 mass, inertia, vm, wm, la, lb)
            if sol is not None and (best_sol is None or sol[0] < best_sol[0]):
                best_sol = sol
        if best_sol is None or best_sol[0] >= base.duration - 0.05:
            self._arc = None
            self._base = base
            self.duration = base.duration
            return
        self._arc = best_sol
        self.duration = best_sol[0]

    def s_at(self, t):
        if self._arc is None:
            return self._base.s_at(t)
        tot, ds, M, _, _, _, v, t_arr = self._arc
        if t <= 0.0:
            return 0.0
        if t >= tot:
            return self.d
        i = max(0, min(M - 1, bisect.bisect_right(t_arr, t) - 1))
        dt = t - t_arr[i]
        seg_dt = t_arr[i + 1] - t_arr[i]
        at = (v[i + 1] - v[i]) / seg_dt if seg_dt > 1e-9 else 0.0
        return min(self.d, i * ds + max(0.0, min(ds, v[i] * dt + 0.5 * at * dt * dt)))

    def ref(self, t):
        if self._arc is None:
            return self._base.ref(t)
        tot, ds, M, qs, ws, als, v, t_arr = self._arc
        if t >= tot:
            z = [0.0, 0.0, 0.0]
            return list(self.p1), z, z, list(self.q1), z, z
        t = max(0.0, t)
        i = max(0, min(M - 1, bisect.bisect_right(t_arr, t) - 1))
        seg_dt = t_arr[i + 1] - t_arr[i]
        dt = t - t_arr[i]
        at = (v[i + 1] - v[i]) / seg_dt if seg_dt > 1e-9 else 0.0
        vt = v[i] + at * dt
        ds_sub = max(0.0, min(ds, v[i] * dt + 0.5 * at * dt * dt))
        s = i * ds + ds_sub
        frac = ds_sub / ds
        p = g.v_add(self.p0, g.v_scale(self.u, s))
        vel = g.v_scale(self.u, vt)
        acc = g.v_scale(self.u, at)
        q = g.q_slerp(qs[i], qs[i + 1], frac)
        ws_t = [ws[i][k] + frac * (ws[i + 1][k] - ws[i][k]) for k in range(3)]
        als_t = [als[i][k] + frac * (als[i + 1][k] - als[i][k]) for k in range(3)]
        w = [ws_t[k] * vt for k in range(3)]
        al = [als_t[k] * vt * vt + ws_t[k] * at for k in range(3)]
        return p, vel, acc, q, w, al


def top_k_routes(start, stops, goal, model, k_top=3):
    """Held-Karp returning up to k_top distinct full-coverage route orders."""
    n = len(stops)
    nodes = [start] + [(p, q) for _, p, q in stops] + [(goal[1], goal[2])]
    gi = n + 1
    if n == 0:
        return [([goal[0]], model.move_time(nodes[0][0], nodes[0][1], nodes[gi][0], nodes[gi][1]))]
    c = [[model.move_time(nodes[i][0], nodes[i][1], nodes[j][0], nodes[j][1])
          for j in range(n + 2)] for i in range(n + 2)]
    full = (1 << n) - 1
    inf = float("inf")
    best = [[inf] * n for _ in range(1 << n)]
    parent = [[-1] * n for _ in range(1 << n)]
    for k in range(n):
        best[1 << k][k] = c[0][k + 1]
    for mask in range(1, 1 << n):
        row = best[mask]
        for last in range(n):
            base = row[last]
            if base == inf:
                continue
            for nxt in range(n):
                bit = 1 << nxt
                if mask & bit:
                    continue
                val = base + c[last + 1][nxt + 1]
                if val < best[mask | bit][nxt]:
                    best[mask | bit][nxt] = val
                    parent[mask | bit][nxt] = last
    finals = sorted((best[full][k] + c[k + 1][gi], k) for k in range(n))
    out = []
    for tot, last in finals[:k_top]:
        order = []
        mask = full
        cur = last
        while cur != -1:
            order.append(cur)
            prev = parent[mask][cur]
            mask ^= 1 << cur
            cur = prev
        order.reverse()
        out.append(([stops[idx][0] for idx in order] + [goal[0]], tot))
    return out


def optimize_route_targets(start_pose, stops, goal, order, fast_leg_fn, eval_leg_fn, stop_s=0.90):
    """Optimize (position, quaternion) inside safe Lv3 bounds along `order`.

    The first checkpoint (k == 0) is kept at its exact nominal centre and attitude so
    it retains the full 10 cm / 10 deg Lv3 buffer during the ~3 s first judge verdict.
    Returns (estimated_duration_s, list_of_positions, list_of_quaternions).
    """
    by_id = dict((s.id, s) for s in stops)
    by_id[goal.id] = goal
    seq = [by_id[cid] for cid in order]
    n = len(seq)
    p_dock, q_dock = list(start_pose[0]), list(start_pose[1])

    def bounds_of(k_idx, s):
        if k_idx == 0:
            return 0.0, 0.0
        r3 = min([t for t, lvl in s.distance_bands if lvl == 3] or [0.10])
        a3 = min([t for bands in (s.centering_bands, s.roll_bands) for t, lvl in bands if lvl == 3] or [10.0])
        if k_idx == n - 1:
            return min(GOAL_R_MAX, 0.32 * r3), min(GOAL_ANG_MAX, 0.30 * a3)
        return min(R_OPT_MAX, 0.46 * r3), min(ANG_OPT_MAX, 0.40 * a3)

    def project_safe(k_idx, cand):
        s = seq[k_idx]
        r_lim, _ = bounds_of(k_idx, s)
        if r_lim <= 1e-9:
            return list(s.position)
        c = s.position
        dvec = g.v_sub(cand, c)
        # Never shift toward the marker wall or toward outer Kibo wall planes
        away_wall = g.v_unit(g.v_sub(c, s.marker_position), [1.0, 0.0, 0.0])
        into = g.v_dot(dvec, away_wall)
        if into < 0.0:
            dvec = g.v_sub(dvec, g.v_scale(away_wall, into))
        for ax_i, lo_b, hi_b in ((0, 0.25, 6.80), (1, -0.49, 0.49), (2, 0.08, 1.38)):
            if c[ax_i] < lo_b and dvec[ax_i] < 0.0:
                dvec[ax_i] = 0.0
            if c[ax_i] > hi_b and dvec[ax_i] > 0.0:
                dvec[ax_i] = 0.0
        dn = g.v_norm(dvec)
        if dn > r_lim:
            dvec = g.v_scale(dvec, r_lim / dn)
        return g.v_add(c, dvec)

    pts = [list(s.position) for s in seq]
    for _ in range(16):
        for k in range(1, n):
            r_lim, _ = bounds_of(k, seq[k])
            prev_p = pts[k - 1]
            if k == n - 1:
                u = g.v_unit(g.v_sub(prev_p, seq[k].position))
                pts[k] = project_safe(k, g.v_add(seq[k].position, g.v_scale(u, r_lim)))
            else:
                nxt_p = pts[k + 1]
                step_dir = g.v_unit(g.v_add(g.v_unit(g.v_sub(prev_p, pts[k])),
                                            g.v_unit(g.v_sub(nxt_p, pts[k]))))
                pts[k] = project_safe(k, g.v_add(pts[k], g.v_scale(step_dir, 0.02)))

    qs = [list(seq[0].target_q)] + [
        g.aim_from_here(pts[k], seq[k].marker_position, seq[k].target_q) for k in range(1, n)
    ]

    dirs = [
        [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1],
        [0.7, 0.7, 0], [0.7, -0.7, 0], [0.7, 0, 0.7], [0.7, 0, -0.7], [0, 0.7, 0.7], [0, 0.7, -0.7],
    ]
    for it in range(3):
        step_deg = 3.8 if it == 0 else (2.0 if it == 1 else 1.0)
        step_pos = 0.020 if it == 0 else 0.010
        rad = math.radians(step_deg)
        for k in range(1, n):
            s = seq[k]
            _, ang_lim = bounds_of(k, s)
            pa, qa = pts[k - 1], qs[k - 1]
            has_next = (k < n - 1)
            pb, qb = (pts[k + 1], qs[k + 1]) if has_next else (None, None)

            def pair_time(pk, qk):
                t = fast_leg_fn(pa, qa, pk, qk)
                if has_next:
                    t += fast_leg_fn(pk, qk, pb, qb)
                return t

            best_t = pair_time(pts[k], qs[k])
            for ax in dirs:
                cand_q = g.q_normalize(g.q_mul(qs[k], g.q_from_axis_angle(ax, rad)))
                ev = scorer.evaluate(pts[k], cand_q, s)
                if (ev["level"] == 3 and (ev["centering_deg"] or 0.0) <= ang_lim
                        and (ev["roll_deg"] or 0.0) <= ang_lim):
                    ct = pair_time(pts[k], cand_q)
                    if ct < best_t:
                        best_t, qs[k] = ct, cand_q

            for pdir in ([1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]):
                cand_p = project_safe(k, [pts[k][j] + step_pos * pdir[j] for j in range(3)])
                ev = scorer.evaluate(cand_p, qs[k], s)
                cand_q = qs[k]
                if ev["level"] != 3 or (ev["centering_deg"] or 0.0) > ang_lim or (ev["roll_deg"] or 0.0) > ang_lim:
                    q_aim = g.aim_from_here(cand_p, s.marker_position, s.target_q)
                    turn = g.q_angle_deg(q_aim, qs[k])
                    cand_q = g.q_slerp(q_aim, qs[k], min(1.0, (ang_lim - 0.3) / max(turn, 1e-3)))
                    ev = scorer.evaluate(cand_p, cand_q, s)
                    if ev["level"] != 3 or (ev["centering_deg"] or 0.0) > ang_lim or (ev["roll_deg"] or 0.0) > ang_lim:
                        continue
                ct = pair_time(cand_p, cand_q)
                if ct < best_t:
                    best_t, pts[k], qs[k] = ct, cand_p, cand_q

    tot = 0.0
    ca, cqa = p_dock, q_dock
    for k in range(n):
        tot += eval_leg_fn(ca, cqa, pts[k], qs[k]) + stop_s
        ca, cqa = pts[k], qs[k]
    return tot, pts, qs
