"""v3.0 fly-through follower: runs a pathplan.Trajectory with time scaling and gated reports.

The planned trajectory is a timetable; the follower runs it on its own clock tau, advancing at rate r (0..1):
  * before a checkpoint's judging zone: r -> 1 (full planned speed);
  * in the zone: report at the first moment inside the planned report window (every hold started in it stays
    in the zone and near the checkpoint) at which the robot really is in Lv3 shape (measured distance and
    angles inside a margin, held GATE_HOLD_S). If the window closes first, `recover` is set to that route
    point: the caller flies back with a settled leg, reports, and replans the rest of the route;
  * after the report: r is cut so the rest of the judging zone lasts at least until the judge has had its
    hold (HOLD_LAG_S + HOLD_S + margin), or until the answer comes back, whichever is first.
Full stops (sharp corners) and the goal use the same rule: the trajectory's speed there is 0, so the robot
waits on the spot until the gate opens, and the short stop zone after them is crawled during the hold.

ref scaling with r: v, w x r; a, alpha x r^2 plus the rate-change term (dr/dt) x v, w.
"""
import math
import geometry as g
import pathplan

GATE_DIST_M = 0.085       # report only when within this of the checkpoint ...
GATE_ANGLE_DEG = 5.0      # ... and centering and roll both under this ...
GATE_HOLD_S = 0.15        # ... continuously for this long,
GATE_TRACK_DEG = 4.0      # ... while tracking the planned attitude this well
GATE_RATE = 0.03          # rad/s, ... and turning at the planned rate (sweeping through doesn't count)
HOLD_MARGIN_S = 0.3       # s, extra time in the zone after the expected end of the hold
ERR_POS_M = (0.0, 0.0)    # m, tracking error where the timetable starts to slow / stops
ERR_ANG_DEG = (0.0, 0.0)  # deg, same for the attitude
R_RATE = 0.4              # 1/s, how fast the time rate may change (the robot can only brake gently)


class Follower(object):
    def __init__(self, traj, specs, evaluate, lag=pathplan.HOLD_LAG_S, hold=pathplan.HOLD_S):
        """traj: pathplan.Trajectory; specs[k]: checkpoint spec of route point k (None for the start);
        evaluate(p, q, spec) -> dict(level, distance, centering_deg, roll_deg)."""
        self.tr, self.specs, self.evaluate = traj, specs, evaluate
        self.lag, self.hold = lag, hold
        self.tau, self.r, self.t_last = 0.0, 1.0, None
        self.k = 1                                  # next route point to report
        self.n = len(traj.cp_index)
        self.good_since = None
        self.reported = {}                          # k -> real time of the report
        self.answered = set()
        self.done = False
        self.last_ref = None
        self.recover = None                          # route point that needs the recovery (set by the follower)
        self.lost = {"gate": 0.0, "hold": 0.0, "end": 0.0, "error": 0.0}   # time lost (1 - r) dt, by reason (diagnostics)
        self._why = None
        self.gate_log = {}

    # -- the judge's answer (optional; without it the follower waits the modelled hold)
    def on_answer(self, k):
        self.answered.add(k)

    def _target_rate(self, t, nav):
        tr, k = self.tr, self.k
        if k >= self.n:
            return 1.0, None
        p, v, q, w = nav
        za, zb = tr.zone[k]
        cp = tr.cp_index[k]
        end = (k == self.n - 1)
        i = tr.index_at(self.tau)
        if k in self.reported:
            t_rep = self.reported[k]
            if k in self.answered or t >= t_rep + self.lag + self.hold + HOLD_MARGIN_S:
                self.k += 1
                self.good_since = None
                if end:
                    self.done = True
                return 1.0, None
            self._why = "end" if end else "hold"
            if end:
                return 0.0, None
            z_left = max(0.0, tr.t[zb] - self.tau)
            h_left = t_rep + self.lag + self.hold + HOLD_MARGIN_S - t
            return max(0.0, min(1.0, z_left / max(1e-3, h_left))), None
        if i < za:
            return 1.0, None
        ev = self.evaluate(p, q, self.specs[k])
        ok = (ev["level"] == 3 and ev["distance"] <= GATE_DIST_M and (ev["centering_deg"] or 0.0) <= GATE_ANGLE_DEG
              and (ev["roll_deg"] or 0.0) <= GATE_ANGLE_DEG)
        diag = (ev["distance"], ev["centering_deg"] or 0.0, ev["roll_deg"] or 0.0)
        if ok and self.last_ref is not None:
            # ... and really tracking the zone's attitude (not just sweeping through it while still turning)
            rq, rw = self.last_ref[3], self.last_ref[4]
            dq = g.q_mul(g.q_conj(rq), q)
            ang = 2.0 * math.degrees(math.acos(min(1.0, abs(dq[3]))))
            rw_b = g.q_rotate(g.q_conj(q), g.q_rotate(rq, rw))      # planned rate in the current body frame
            werr = g.v_norm(g.v_sub(w, rw_b))                      # nav rate is in the body frame
            ok = ang <= GATE_TRACK_DEG and werr <= GATE_RATE
            diag = diag + (ang, werr)
        if ok:
            self.good_since = self.good_since if self.good_since is not None else t
        else:
            self.good_since = None
        lo, hi = tr.report_window[k]
        due = self.tau >= tr.t[lo] - 1e-6
        if hi is not None and self.tau > tr.t[hi] + 1e-6 and not (ok and t - self.good_since >= GATE_HOLD_S):
            # the last good report moment has passed: hand over to the recovery (fly back, settle, report)
            self.recover = k
            self.recover_diag = diag
            return 1.0, None
        if due and not ok:
            self.gate_log.setdefault(k, []).append((round(ev["distance"], 3), round(ev["centering_deg"] or 0, 1), round(ev["roll_deg"] or 0, 1)))
        if ok and due and t - self.good_since >= GATE_HOLD_S:
            self.reported[k] = t
            return self._target_rate(t, nav)[0], k
        if ok or not due or hi is not None:
            return 1.0, None
        # a stop or the goal (planned speed 0 there): wait on the spot until the gate opens
        self._why = "gate"
        return 0.0, None

    def _error_rate(self, nav):
        """Slow the timetable down while the robot is off its reference (a disturbance push, fans at their
        limit), so the reference waits for the robot instead of running away from it."""
        if self.last_ref is None or ERR_POS_M[1] <= 0.0:
            return 1.0
        p, v, q, w = nav
        ep = g.distance(p, self.last_ref[0])
        dq = g.q_mul(g.q_conj(self.last_ref[3]), q)
        ea = 2.0 * math.degrees(math.acos(min(1.0, abs(dq[3]))))
        fp = (ep - ERR_POS_M[0]) / (ERR_POS_M[1] - ERR_POS_M[0])
        fa = (ea - ERR_ANG_DEG[0]) / (ERR_ANG_DEG[1] - ERR_ANG_DEG[0])
        r = 1.0 - max(0.0, min(1.0, max(fp, fa)))
        if r < 1.0:
            self._why = self._why or "error"
        return r

    def step(self, t, nav):
        """Call every control cycle. Returns (ref, k_to_report or None)."""
        if self.t_last is None:
            self.t_last = t
        dt = max(0.0, t - self.t_last)
        self.t_last = t
        self._why = None
        rt, rep = self._target_rate(t, nav)
        rt = min(rt, self._error_rate(nav))
        r0 = self.r
        if self._why:
            self.lost[self._why] += (1.0 - self.r) * dt
        if rt > self.r:
            self.r = min(rt, self.r + R_RATE * dt)
        else:
            self.r = max(rt, self.r - R_RATE * dt)
        self.tau = min(self.tr.duration, self.tau + self.r * dt)
        k = self.k
        if k < self.n and k not in self.reported and self.tr.report_window[k][1] is None:
            t_stop = self.tr.t[self.tr.cp_index[k]]      # a stop or the goal: never run past it unreported
            if self.tau >= t_stop:
                self.tau, self.r = t_stop, 0.0
        p, vel, acc, q, w, al = self.tr.ref(self.tau)
        r = self.r
        dr = (r - r0) / dt if dt > 1e-6 else 0.0            # d(position)/dt = r v  ->  accel r^2 a + dr v
        acc = g.v_add(g.v_scale(acc, r * r), g.v_scale(vel, dr))
        al = g.v_add(g.v_scale(al, r * r), g.v_scale(w, dr))
        self.last_ref = (p, g.v_scale(vel, r), acc, q, g.v_scale(w, r), al)
        return self.last_ref, rep
