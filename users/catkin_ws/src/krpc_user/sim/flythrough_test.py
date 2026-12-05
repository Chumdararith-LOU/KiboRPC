"""v3.0 closed-loop check: fly the fly-through path with our controller in the physics simulator.

First checkpoint: a v2.6 balanced leg, settle, and a held-still report (the judge's first answer takes ~3 s).
Then ONE fly-through path to the goal. At every checkpoint passed, a cautious judge: the report goes out
when the robot enters the judging zone, the hold starts LAG s later and lasts HOLD s (simulated time);
the worst level over 30 Hz nav samples counts.

usage: flythrough_test.py <repo> <level> <first seed> <count> [--gravity] [--pass=0.10] [--load=0.8]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "scripts")); sys.path.insert(0, os.path.join(HERE, "..", "tests"))
ARGS = list(sys.argv)
import geometry as g, planner, scorer, fanctl, pathplan, flythrough
from ib2sim import IB2Sim

CTL_HZ = 50.0
LAG, HOLD, FIRST_WAIT = 0.3, 1.0, 3.0
RECOVERY = "replan"        # "leg": settled balanced leg back + held report; "replan": plan with the missed cp as a stop
ANSWER_LAG = 0.2          # the verdict arrives this long after the hold (dry_run --weblag model)


def opt(name, default):
    return next((a.split("=", 1)[1] for a in ARGS if a.startswith("--%s=" % name)), default)


class FanModel(object):
    def move_time(self, p0, q0, p1, q1, include_settle=True):
        return fanctl.Leg(p0, q0, p1, q1).duration + (1.6 if include_settle else 0.0)


def settle_leg(sim, ctl, spec, t_limit=60.0):
    p0, v0, q0, w0 = sim.nav()
    leg = fanctl.Leg(p0, q0, spec.position, spec.target_q)
    t0 = sim.t
    still = None
    while sim.t - t0 < leg.duration + t_limit:
        ref = leg.ref(sim.t - t0)
        sim.command(*ctl.wrench(sim.t, sim.nav(), ref))
        sim.step(1.0 / CTL_HZ)
        if sim.t - t0 < leg.duration - 0.5:
            continue
        p, v, q, w = sim.nav()
        ev = scorer.evaluate(p, q, spec)
        slow = g.v_norm(g.v_sub(v, ctl.vel_bias)) < 0.01 and g.v_norm(w) < 0.02
        if ev["level"] == 3 and ev["distance"] <= 0.05 and (ev["centering_deg"] or 0) <= 6 and (ev["roll_deg"] or 0) <= 6 and slow:
            still = still if still is not None else sim.t
            if sim.t - still >= 0.3:
                return leg, t0
        else:
            still = None
    return leg, t0


def settle_hold(sim, ctl, spec, ref, t_limit=15.0):
    """Track a fixed final pose until settled (Lv3 margin, slow, 0.3 s), then report: LAG, then the HOLD."""
    t0, still = sim.t, None
    while sim.t - t0 < t_limit:
        sim.command(*ctl.wrench(sim.t, sim.nav(), ref))
        sim.step(1.0 / CTL_HZ)
        p, v, q, w = sim.nav()
        ev = scorer.evaluate(p, q, spec)
        slow = g.v_norm(g.v_sub(v, ctl.vel_bias)) < 0.01 and g.v_norm(w) < 0.02
        if ev["level"] == 3 and ev["distance"] <= 0.05 and (ev["centering_deg"] or 0) <= 6 and (ev["roll_deg"] or 0) <= 6 and slow:
            still = still if still is not None else sim.t
            if sim.t - still >= 0.3:
                break
        else:
            still = None
    return hold_judge(sim, ctl, spec, lambda t: ref, LAG, HOLD)


def hold_judge(sim, ctl, spec, refn, wait, hold):
    """Keep tracking refn(t) for wait s, then judge for hold s; returns the worst level."""
    t_end = sim.t + wait
    while sim.t < t_end:
        sim.command(*ctl.wrench(sim.t, sim.nav(), refn(sim.t)))
        sim.step(1.0 / CTL_HZ)
    worst, t_end = 3, sim.t + hold
    while sim.t < t_end:
        sim.command(*ctl.wrench(sim.t, sim.nav(), refn(sim.t)))
        sim.step(1.0 / 30.0)
        p, v, q, w = sim.nav()
        worst = min(worst, scorer.evaluate(p, q, spec)["level"])
    return worst


def run(payload, seed, pass_v, load, gravity, gstart=None, contact=False, log=False):
    station = None
    if contact:
        import station as st_mod
        station = st_mod.Station()
    sim = IB2Sim(seed=seed, web_gravity=("real" if gravity else False), gravity_start=gstart, station=station)
    ctl = fanctl.FanController()
    for _ in range(50):
        sim.step(0.02); ctl.learn_bias(sim.nav()[1])
    cps = payload["checkpoints"]; gid = payload["goalpoint_id"]
    specs = dict((c["checkpoint_id"], scorer.CheckpointSpec(c)) for c in cps)
    stops = [(c["checkpoint_id"], c["position"], c["attitude"]["quaternion"]) for c in cps if c["checkpoint_id"] != gid]
    gc = specs[gid]
    order, est, _ = planner.plan_route_score(([0.2, 0, 0], list(g.IDENTITY)), stops, (gid, gc.position, gc.target_q),
                                             FanModel(), 300, 6, 1.05, 1.0)
    t_start = sim.t
    levels, worst_pass = {}, []
    # 1) first checkpoint: balanced leg + held-still report
    first = specs[order[0]]
    leg, t0 = settle_leg(sim, ctl, first)
    levels[first.id] = hold_judge(sim, ctl, first, lambda t: leg.ref(t - t0), FIRST_WAIT - HOLD + LAG, HOLD)
    if log:
        print("  first cp %d judged at %.1f s (start leg %.1f s planned)" % (first.id, sim.t - t_start, leg.duration))
    # 2) fly-through to the goal, run by the follower (gated reports, time scaling); a missed report window
    #    means: settled leg back to that checkpoint, held report, then a new plan for the rest
    route = [specs[c] for c in order]
    hist, reports = [], {}
    pos, plan_total, n_recover, lost = 0, 0.0, 0, {}
    t_fly = sim.t
    stop_first = False
    while pos < len(route) - 1:
        p0, v0, q0, w0 = sim.nav()
        rest = route[pos + 1:]
        P = [p0] + [r.position for r in rest]
        Q = [q0] + [r.target_q for r in rest]
        flags = [True] + [False] * (len(rest) - 1) + [True]
        if stop_first:
            flags[1] = True
        tr = pathplan.plan(P, Q, flags, pass_v=pass_v, load=load, markers=[None] + [r.marker_position for r in rest])
        plan_total += tr.duration
        fol = flythrough.Follower(tr, [None] + rest, scorer.evaluate)
        rep_local = {}
        t_seg = sim.t
        while not fol.done and fol.recover is None and sim.t - t_seg < tr.duration + 120.0:
            for kk, tr_ in rep_local.items():
                if kk not in fol.answered and sim.t >= tr_ + LAG + HOLD + ANSWER_LAG:
                    fol.on_answer(kk)
            ref, rep = fol.step(sim.t, sim.nav())
            if rep is not None:
                rep_local[rep] = sim.t
                reports[pos + rep] = sim.t
            sim.command(*ctl.wrench(sim.t, sim.nav(), ref))
            sim.step(1.0 / CTL_HZ)
            p, v, q, w = sim.nav()
            hist.append((sim.t, p, q))
        for kk_, vv_ in fol.lost.items():
            lost[kk_] = lost.get(kk_, 0.0) + vv_
        stop_first = False
        if fol.recover is None:
            break
        rk = pos + fol.recover
        n_recover += 1
        if log:
            print("  RECOVERY at cp %d (window missed; last check: dist, centering, roll[, track deg, rate err] = %s)" % (
                route[rk].id, tuple(round(x, 3) for x in fol.recover_diag)))
        if RECOVERY == "leg":
            legr, tr0 = settle_leg(sim, ctl, route[rk])
            levels[route[rk].id] = hold_judge(sim, ctl, route[rk], lambda t, legr=legr, tr0=tr0: legr.ref(t - tr0), LAG, HOLD + ANSWER_LAG)
            reports.pop(rk, None)
            pos = rk
        else:                       # new plan from here, with the missed checkpoint as a full stop
            reports.pop(rk, None)
            pos = rk - 1
            stop_first = True
            continue
        stop_first = False
    for k in range(1, len(route)):
        spec = route[k]
        if spec.id in levels and k not in reports:
            continue
        if k not in reports:
            levels[spec.id] = 0
            worst_pass.append((9, 99))
            continue
        t_rep = reports[k]
        win = [h for h in hist if t_rep + LAG <= h[0] <= t_rep + LAG + HOLD]
        evs = [scorer.evaluate(h[1], h[2], spec) for h in win[::2]]
        lvl = min(e["level"] for e in evs) if evs else 0
        levels[spec.id] = lvl
        worst_pass.append((max(e["distance"] for e in evs), max(max(e["centering_deg"] or 0, e["roll_deg"] or 0) for e in evs)) if evs else (9, 99))
        if log:
            print("  cp %2d: level %d, worst dist %.3f m, worst angle %.1f deg, reported at %.1f s" % (
                spec.id, lvl, worst_pass[-1][0], worst_pass[-1][1], t_rep - t_start))
    T = sim.t - t_start
    if log and sim.contacts:
        c = sim.contacts
        hits = [x for i, x in enumerate(c) if i == 0 or x[0] - c[i - 1][0] > 0.5]
        print("  CONTACTS %d hits at %s s (mission time); fly-through started at %.1f s" % (len(hits), [round(h[0] - t_start, 1) for h in hits], t_fly - t_start))
    if log:
        print("  fly-through: plans %.1f s, flown %.1f s, recoveries %d, follower lost %s" % (plan_total, sim.t - t_fly, n_recover,
              dict((k, round(v, 1)) for k, v in lost.items())))
    all_ok = all(levels.get(c["checkpoint_id"], 0) > 0 for c in cps)
    n3 = sum(1 for l in levels.values() if l == 3)
    score = (10 * n3 + (30 if all_ok else 0)) * (1 + (300 - T) / 300.0)
    contacts = len(sim.contacts)
    return T, plan_total, levels, all_ok, score, worst_pass, contacts, n_recover


if __name__ == "__main__":
    sys.argv = [ARGS[0], ARGS[1]]
    import test_offline as T_
    level, first, count = ARGS[2], int(ARGS[3]), int(ARGS[4])
    pass_v, load = None, float(opt("load", fanctl.PLAN_LOAD))
    gravity = "--gravity" in ARGS
    pathplan.TORQUE_LOAD_MAX = float(opt("tq", pathplan.TORQUE_LOAD_MAX))
    pathplan.ATT_LEAD_M = float(opt("lead", pathplan.ATT_LEAD_M))
    RECOVERY = opt("recovery", RECOVERY)
    e = opt("err", None)
    if e is not None:
        a_, b_, c_, d_ = [float(x) for x in e.split(",")]
        flythrough.ERR_POS_M, flythrough.ERR_ANG_DEG = (a_, b_), (c_, d_)
    pathplan.PASS_V = float(opt("pass", pathplan.PASS_V))
    fanctl.TORQUE_SHARE = float(opt("tshare", 1.0))     # v3.0: the plan already budgets the torque
    for seed in range(first, first + count):
        _, payload = T_.make_course(level, seed)
        gs = (seed * 131 + 977) % 3300 if gravity else None
        T, plan_t, levels, ok, score, wp, nc, nrec = run(payload, seed, pass_v, load, gravity, gstart=gs, contact=gravity, log="--log" in ARGS)
        print("RESULT level=%s seed=%d duration=%.1f path_plan=%.1f levels=%s goal=%s score=%.1f worst_pass_dist=%.3f worst_pass_angle=%.1f contacts=%d recoveries=%d" % (
            level, seed, T, plan_t, sorted(levels.values()), ok, score, max(w[0] for w in wp) if wp else 0, max(w[1] for w in wp) if wp else 0, nc, nrec))
