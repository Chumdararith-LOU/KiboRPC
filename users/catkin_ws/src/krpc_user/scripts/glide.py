"""v5.0: fly through every checkpoint without stopping, with a flight plan that is re-solved live.

The heavy work is C++ (src/mpc, built by catkin as libkrpc_mpc.so): about twice a second it solves the
minimum-time flight through ALL remaining checkpoints from the robot's current state, inside JAXA's exact
fan limits, the Lv3 zones and the station walls, including the outside push measured from navigation data.
This file is the ROS side: it feeds navigation in, publishes /ctl/wrench, sends the reports, passes the
judge's answers back, and gives up cleanly (GlideAbort) so that the v2.6 code can finish the mission.
"""
import ctypes
import os
import re
import socket
import subprocess
import tempfile
import threading

import rospy

import fanmode
import geometry as g

API_VERSION = 59
LIB_NAME = 'libkrpc_mpc.so'
HERE = os.path.dirname(os.path.realpath(__file__))
SRC = os.path.join(HERE, '..', 'src', 'mpc')

CTL_HZ = 50.0
STANDBY_OK_S = 0.10          # JAXA's controller reported standby this long -> we may push
STANDBY_RESEND_S = 0.6
STANDBY_MAX_S = 6.0
VERDICT_WAIT_S = 15.0        # as v2.6: a busy judge may take long
MAX_REJECTS = 4              # per checkpoint; then hand over to v2.6
STUCK_S = 75.0               # no checkpoint passed for this long -> hand over to v2.6
FINISH_BY_S = 291.0          # skip checkpoints rather than miss the 300 s limit
FINISH_HOLD_S = 2.5
LOG_EVERY_S = 2.0
PARAMS = {}                  # name -> value overrides for the solver (tests)


def remember_addresses():
    """v5.1: look every host name up only once per process.

    On the web simulator the first look-up of a thread can hang for 5.0 s of wall time (one of two parallel DNS
    answers gets lost; the C library then switches that thread to a safe mode). v5.0 sent Mission Finished from a new
    thread and paid this in all three W13 runs: about 2 s of mission time. With the answer remembered from start-up,
    no later call can wait for it."""
    original = socket.getaddrinfo
    if getattr(original, 'remembers', False):
        return
    known = {}

    def getaddrinfo(*args, **kwargs):
        key = (args, tuple(sorted(kwargs.items())))
        if key not in known:
            known[key] = original(*args, **kwargs)      # errors are not remembered
        return known[key]
    getaddrinfo.remembers = True
    socket.getaddrinfo = getaddrinfo


class GlideAbort(Exception):
    pass


def _candidates():
    ws = os.path.join(HERE, '..', '..', '..')
    dirs = [os.path.join(ws, 'devel', 'lib'), os.path.join(ws, 'install', 'lib')]
    for var in ('CMAKE_PREFIX_PATH', 'LD_LIBRARY_PATH'):
        for d in os.environ.get(var, '').split(':'):
            if d:
                dirs += [d, os.path.join(d, 'lib')]
    dirs += [HERE, os.path.join(HERE, '..', 'lib')]
    return [os.path.join(d, LIB_NAME) for d in dirs]


def _open(path):
    lib = ctypes.CDLL(path)
    lib.kmt_version.restype = ctypes.c_int
    if lib.kmt_version() != API_VERSION:
        raise OSError('%s: version %d, need %d' % (path, lib.kmt_version(), API_VERSION))
    lib.kmt_new.restype = ctypes.c_void_p
    lib.kmt_order.restype = ctypes.c_double
    lib.kmt_finish_ok.restype = ctypes.c_int
    return lib


def load_library():
    """The catkin-built library; if it is missing, build it here once. None if neither works."""
    for path in _candidates():
        if os.path.isfile(path):
            try:
                lib = _open(path)
                rospy.loginfo('glide: solver library %s', path)
                return lib
            except Exception as exc:
                rospy.logwarn('glide: cannot use %s: %s', path, exc)
    try:
        out = os.path.join(tempfile.mkdtemp(prefix='krpc_mpc_'), LIB_NAME)
        src = [os.path.join(SRC, f) for f in ('capi.cpp', 'pilot.cpp', 'krpc_mpc.cpp')]
        subprocess.check_call(['g++', '-std=c++14', '-O3', '-fno-math-errno', '-fPIC', '-shared', '-pthread', '-o', out] + src)
        rospy.logwarn('glide: library was not built by catkin; compiled it to %s', out)
        return _open(out)
    except Exception as exc:
        rospy.logwarn('glide: no solver library (%s); flying v2.6 instead', exc)
        return None


def _d(values):
    return (ctypes.c_double * len(values))(*values)


class GlidePilot(object):

    def __init__(self, fan, checkpoint_client):
        self.fan = fan                       # fanmode.FanPilot: publisher, standby handling, navigation
        self.cpc = checkpoint_client
        self.lib = load_library()
        self.h = None
        self.specs = {}
        self.order = []
        self.levels = {}
        self.goal_id = None
        self.open_report = None              # (checkpoint, time) while the judge has not answered

    @property
    def available(self):
        return self.lib is not None

    def _new(self):
        if self.h is not None:
            self.lib.kmt_free(self.h)
        self.h = ctypes.c_void_p(self.lib.kmt_new())
        for k, v in PARAMS.items():
            if not self.lib.kmt_set(self.h, k.encode(), ctypes.c_double(v)):
                rospy.logwarn('glide: unknown parameter %s', k)

    # ------------------------------------------------------------------ before Mission Start
    def plan(self, stops, goal, p, q):
        """Best visiting order for a flight without stops. Returns (ids, planned time)."""
        self._new()
        self.goal_id = goal.id
        self.specs = dict((s.id, s) for s in list(stops) + [goal])
        for s in list(stops) + [goal]:       # the goal must be added last
            self.lib.kmt_add_cp(self.h, s.id, _d(s.position), _d(s.marker_position), _d(s.target_q))
        ids = (ctypes.c_int * len(self.specs))()
        t = self.lib.kmt_order(self.h, _d(p), _d(q), ids)
        self.plan_seconds = t
        self.order = list(ids)
        if sorted(self.order) != sorted(self.specs) or self.order[-1] != goal.id or not 0.0 < t < 1000.0:
            raise GlideAbort('bad route %s (%.1f s)' % (self.order, t))
        return self.order, t

    # ------------------------------------------------------------------ flight
    def _engage(self, check_abort):
        """JAXA's controller to standby, as fast as its status allows."""
        fan = self.fan
        from ib2_msgs.msg import CtlStatusType
        if len(fan.vel_samples) >= 10:
            for v in list(fan.vel_samples)[-100:]:
                fan.ctl.learn_bias(v)
        rate = rospy.Rate(CTL_HZ)
        t0 = sent = rospy.get_time()
        fan._ctl_goal(CtlStatusType.STAND_BY)
        since = None
        while rospy.get_time() - t0 < STANDBY_MAX_S:
            check_abort()
            now = rospy.get_time()
            if fan.status == CtlStatusType.STAND_BY and fan.status_t is not None and fan.status_t > sent:
                since = since if since is not None else now
                if now - since >= STANDBY_OK_S:
                    fan.active = True
                    return
            else:
                since = None
                if now - sent > STANDBY_RESEND_S:
                    sent = now
                    fan._ctl_goal(CtlStatusType.STAND_BY)
            rate.sleep()
        raise GlideAbort('standby not confirmed (status %s)' % fan.status)

    def _tick(self, out):
        # Use one navigation sample for both state and timestamp.
        n = self.fan.get_nav()
        now = rospy.get_time()
        if n is None or now - n[4] > fanmode.NAV_STALE_S:
            raise fanmode.FanAbort('navigation stale')
        p, q, v, w = n[:4]
        rep = self.lib.kmt_tick(self.h, ctypes.c_double(now), ctypes.c_double(n[4]),
                                _d(list(p) + list(q) + list(v) + list(w)), out)
        F, T = list(out[0:3]), list(out[3:6])
        if not all(abs(x) < 1.0 for x in F + T):         # also catches NaN
            raise GlideAbort('solver returned %s %s' % (F, T))
        self.fan._publish(F, T)
        self.fan._watch_status(now)
        return rep, (p, v, q, w)

    def fly(self, check_abort, elapsed, finish):
        """Fly the whole course. finish() sends Mission Finished. Raises GlideAbort (hand over to v2.6)."""
        self._engage(check_abort)
        p, v, q, w = self.fan._nav()
        ids = (ctypes.c_int * len(self.order))(*self.order)
        if not self.lib.kmt_start(self.h, ctypes.c_double(rospy.get_time()), _d(p), _d(q), ids, len(self.order),
                                  _d(self.fan.ctl.vel_bias)):
            rospy.logwarn('glide: first plan did not converge fully; it will be refined in flight')
        out = (ctypes.c_double * 12)()
        rate = rospy.Rate(CTL_HZ)
        pending, rejects, late_since = None, {}, None
        t_pass = t_log = rospy.get_time()
        last_pass = elapsed()
        rospy.loginfo('[%6.1f s] glide: flying %s', elapsed(), self.order)
        while self.lib.kmt_remaining(self.h) > 0:
            check_abort()
            now = rospy.get_time()
            if pending is not None:
                cp, t_rep = pending
                if self.cpc.wait_for_result(rospy.Duration(0.001)):
                    res = self.cpc.get_result()
                    msg = res.message if res is not None else ''
                    ok = bool(res is not None and res.success) or 'already passed' in msg
                    m = re.search(r'band=(\d)', msg)
                    pending = self.open_report = None
                    self.lib.kmt_verdict(self.h, ctypes.c_double(now), cp, 1 if ok else 0)
                    if ok:
                        self.levels[cp] = int(m.group(1)) if m else 3
                        t_pass = now
                        clock = elapsed()
                        rospy.loginfo('v5.9 cp=%d interval=%.2fs projected_finish=%.2fs drift=%+.2fs',
                                      cp, clock - last_pass, clock + out[8],
                                      clock + out[8] - self.plan_seconds)
                        last_pass = clock
                    else:
                        rejects[cp] = rejects.get(cp, 0) + 1
                    rospy.loginfo('[%6.1f s] glide: cp %d %s (%s) after %.2f s | to go %.1f s, solver %s',
                                  elapsed(), cp, 'passed' if ok else 'REJECTED', msg, now - t_rep, out[8], self.stats())
                    if rejects.get(cp, 0) >= MAX_REJECTS:
                        raise GlideAbort('cp %d rejected %d times' % (cp, MAX_REJECTS))
                    if self.lib.kmt_remaining(self.h) == 0:
                        break
                elif now - t_rep > VERDICT_WAIT_S:
                    rospy.logwarn('[%6.1f s] glide: no verdict for cp %d', elapsed(), cp)
                    raise GlideAbort('the judge does not answer')
            if now - t_pass > STUCK_S:
                raise GlideAbort('no checkpoint passed for %.0f s' % STUCK_S)
            rep, nav = self._tick(out)
            if rep >= 0 and pending is None:
                self.cpc.send_goal(self.fan._cp_goal(rep))
                pending = self.open_report = (rep, now)
                rospy.loginfo('[%6.1f s] glide: cp %d reported in flight', elapsed(), rep)
            # out of time (many disturbances): drop checkpoints, keep the points already won
            if elapsed() > 200.0 and elapsed() + out[8] > FINISH_BY_S and self.lib.kmt_remaining(self.h) > 1 and pending is None:
                late_since = late_since if late_since is not None else now
                if now - late_since > 3.0:
                    cur = self.lib.kmt_current(self.h)
                    rospy.logwarn('[%6.1f s] glide: %.0f s to go does not fit; skipping cp %d', elapsed(), out[8], cur)
                    self.lib.kmt_skip(self.h, cur)
                    late_since = None
            else:
                late_since = None
            if now - t_log >= LOG_EVERY_S:
                t_log = now
                rospy.loginfo('[%6.1f s] glide: to cp %d at (%.2f, %.2f, %.2f), %.2f m/s | tracking %.3f m %.1f deg | '
                              'push %.0f mN | to go %.1f s', elapsed(), self.lib.kmt_current(self.h), nav[0][0], nav[0][1],
                              nav[0][2], g.v_norm(nav[1]), out[6], out[7], 3216.0 * g.v_norm(list(out[9:12])), out[8])
            rate.sleep()
        # Mission Finished must not block the control loop: the judge now holds the goal pose for 1 s more.
        self.lib.kmt_hold(self.h)
        t_wait = rospy.get_time()            # normally no wait at all: only if the next second would not be safe
        while not self.lib.kmt_finish_ok(self.h, ctypes.c_double(rospy.get_time())) and rospy.get_time() - t_wait < 6.0:
            check_abort()
            self._tick(out)
            rate.sleep()
        if rospy.get_time() - t_wait > 0.1:
            rospy.loginfo('[%6.1f s] glide: steadied at the goal for %.1f s before finishing', elapsed(), rospy.get_time() - t_wait)
        th = threading.Thread(target=finish)
        th.daemon = True
        th.start()
        t_end = rospy.get_time() + FINISH_HOLD_S
        while rospy.get_time() < t_end and not rospy.is_shutdown():
            try:
                check_abort()
                self._tick(out)
            except Exception as exc:
                rospy.logwarn('[%6.1f s] glide: hold after finish ended: %s', elapsed(), exc)
                break
            rate.sleep()
        th.join(5.0)
        self.fan.release()

    def settle_open_report(self, timeout_s=5.0):
        """After giving up: wait for the verdict of a report that is still open, and book it if it passed."""
        if self.open_report is None:
            return
        cp, self.open_report = self.open_report[0], None
        if self.cpc.wait_for_result(rospy.Duration(timeout_s)):
            res = self.cpc.get_result()
            if res is not None and res.success:
                m = re.search(r'band=(\d)', res.message)
                self.levels[cp] = int(m.group(1)) if m else 3

    def stats(self):
        o = (ctypes.c_double * 4)()
        self.lib.kmt_stats(self.h, o)
        return '%d solves, %d failed, max %.0f ms, mean %.0f ms' % (o[0], o[1], o[2], o[3])
