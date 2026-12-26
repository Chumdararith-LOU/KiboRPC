#!/usr/bin/python3
# -*- coding:utf-8 -*-
"""Kibo-RPC 7th, team program v1.

Design: course Module 13. One rule above all: never report a checkpoint until
our own copy of the judge (scorer.py) says Lv3 and the robot has held still
for HOLD_S seconds. Around it: a Held-Karp route (planner.py), a mission clock
with a "go home" rule, bounded waits everywhere, and a safe stop.

Helper modules geometry.py, scorer.py and planner.py live next to this file.
"""
import json
import os
import sys
import threading
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import rospy  # noqa: E402
import actionlib  # noqa: E402
from platform_msgs.msg import UserLogic  # noqa: E402
from platform_msgs.srv import StopProcessingUserNode, StopProcessingUserNodeResponse  # noqa: E402
from geometry_msgs.msg import PoseStamped  # noqa: E402
from krpc_ib2_msgs.srv import MissionStart, MissionFinished, CheckPoints  # noqa: E402
from krpc_ib2_msgs.msg import CheckpointPassedAction, CheckpointPassedGoal  # noqa: E402
from ib2_msgs.msg import CtlCommandAction, CtlCommandGoal, CtlCommandResult, CtlStatusType  # noqa: E402
from ib2_msgs.msg import Navigation  # noqa: E402

import geometry as g  # noqa: E402
import fanmode  # noqa: E402
import glide  # noqa: E402
import judge_link  # noqa: E402
import planner  # noqa: E402
import startup_probe  # noqa: E402
import scorer  # noqa: E402

VERSION = "v5.9 2026-12-27"

# ---------------------------------------------------------------------------
# Tuning (seconds are ROS/sim time). Measured values: experiment log, E1 + E2 (v1 Normal run).
# ---------------------------------------------------------------------------
TIME_LIMIT_S = 300.0        # official mission limit, counted from Mission Start (v1.8; = web scorer)
GO_HOME_RESERVE_S = 6.0     # v1.8: was 15. Margin kept when deciding to visit one more checkpoint
GO_HOME_FACTOR = 1.03       # v1.8: was 1.05. Web whole missions ran 0.95-1.03 x the estimate
GOAL_LEG_FACTOR = 1.15      # v1.8: web goal legs ran 1.10-1.20 x the estimate (5 runs)
HARD_STOP_S = 285.0         # past this, stop everything and report mission finished
GOAL_HARD_STOP_S = 294.0    # v1.6: on the goal leg only (web W2-H: goal held at 284.6 s, 0.4 s
                            # before the 285 s stop; goal legs ran 10-20 % over the model)
HOLD_S = 1.0                # Lv3 + still must hold this long before reporting
STILL_WINDOW_S = 0.5        # stillness is measured from pose change over this window,
STILL_SPEED = 0.03          # m/s    not from nav twist (sim adds ~7 mm/s velocity bias)
STILL_TURN_DEG = 8.0        # deg/s  (E2: 0.01 / 2.0 waited ~1.6 s per checkpoint for nothing)
DIST_MARGIN = 0.8           # report only if distance <= 0.8 x the Lv3 radius ...
ANGLE_MARGIN_DEG = 2.0      # ... and centering, roll <= Lv3 angle - 2 deg
MOVE_TIMEOUT_MIN_S = 25.0
MOVE_TIMEOUT_MAX_S = 100.0  # E2: the 5.3 m goal leg took 57 s; v1's 60 s cap was too tight
EXTRA_SETTLE_S = 6.0        # extra watching after the controller reports success
MAX_AIM_FIXES = 1
EDGE_POS_M = 0.04           # v1.7: stop up to 4 cm short of the CP centre, on the approach side
EDGE_ANG_DEG = 4.0          # v1.7: and stop each turn up to 4 deg early (web arrival error <= 2.4 cm, 3.5 deg)
EDGE_CHECK_DIST_FRAC = 0.5  # the commanded pose itself must be within 0.5 x Lv3 radius ...
EDGE_CHECK_ANG_DEG = 4.5    # ... and centering, roll <= 4.5 deg, or we fall back toward the centre
MAX_MOVE_RETRIES = 2        # web W1: the controller aborted 4 moves in 3 runs (result 1); resend
RETRY_PAUSE_S = 0.5         # let the controller finish its stopping profile before resending
WAIT_SERVICE_S = 10.0
WAIT_ACTION_S = 10.0
CANCEL_WAIT_S = 10.0
NAV_STALE_S = 1.0
LOOP_HZ = 20.0
JUDGE_WAIT_S = 45.0         # E6: never announce Mission Start before the judge listens
NO_JUDGE_WAIT_S = 5.0       # if no judge is visible at all, do not stall the run

# v2.0: fly with our own controller (fanmode.py / fanctl.py) through /ctl/wrench; JAXA's
# controller (/ctl/command) stays as the fallback if anything looks wrong.
FAN_MODE = True
GLIDE = True                # v5.0: fly through the checkpoints without stopping (glide.py + src/mpc); any trouble -> v2.6
MAX_RECOVERIES = 3          # v2.5: per mission, brake-and-fly-again after being knocked off course
FAN_PAD = 1.05              # planner padding for our controller's leg times (offline sim: real/plan 0.96)
FAN_GOAL_FACTOR = 1.0
FAN_MODEL = fanmode.FanModel()

MODEL = planner.MotionModel(accel=0.010, v_max=0.20, ang_accel=0.18, w_max=0.4363,
                            settle=3.0)


class MissionAbort(Exception):
    """Raised to leave the checkpoint loop (stop request, hard stop, shutdown)."""


class UserTemplate:

    def __init__(self):
        glide.remember_addresses()          # v5.1: before the first ROS connection
        rospy.init_node('krpc_user')
        # v1.4.1: logging only. Times when the judge connects to /gs/data.
        self.__probe = startup_probe.StartupProbe(rospy.get_name())

        # Action clients
        self.__command = actionlib.SimpleActionClient('/ctl/command', CtlCommandAction)
        self.__checkpoint_client = actionlib.SimpleActionClient('/event/checkpoint_passed', CheckpointPassedAction)

        # Service clients
        self.__mission_start = rospy.ServiceProxy('/event/mission_start', MissionStart)
        self.__mission_finished = rospy.ServiceProxy('/event/mission_finished', MissionFinished)
        self.__checkpoints = rospy.ServiceProxy('/mission/get_checkpoints', CheckPoints)

        # Navigation (our pose, the same topic the judge reads)
        self.__nav_lock = threading.Lock()
        self.__nav = None
        self.__nav_stamp = None
        self.__nav_hist = deque()
        self.__mission_started = False
        self.__fan = fanmode.FanPilot(self.__command, self.__checkpoint_client, self.__fan_nav)   # v5.0: before the nav callback needs it
        self.__glide = glide.GlidePilot(self.__fan, self.__checkpoint_client) if GLIDE and FAN_MODE else None
        self.__glide_order = None
        self.__subscriber_nav = rospy.Subscriber('/sensor_fusion/navigation', Navigation, self.__callback_nav)

        # Subscriber
        self.__subscriber_start = rospy.Subscriber('/ib2_user/start', UserLogic, self.__callback_start)  # DO NOT REMOVE THIS LINE

        # Service server
        self.__stop_processing_server = rospy.Service('/ib2_user/stop', StopProcessingUserNode, self.__stop_processing) # DO NOT REMOVE THIS LINE

        self.__started = False
        self.__action_active = False
        self.__stop_requested = False
        self.__t0 = None
        self.__finished_sent = False
        self.__recoveries = 0
        self.__goal_spec = None
        self.__hard_stop = HARD_STOP_S
        rospy.set_param('/ib2_user/ready', True) # DO NOT REMOVE THIS LINE
        rospy.loginfo('krpc_user %s ready', VERSION)

    # ------------------------------------------------------------------
    # Small helpers
    # ------------------------------------------------------------------
    def __callback_nav(self, msg):
        p = msg.pose.pose.position
        o = msg.pose.pose.orientation
        v = msg.twist.linear
        w = msg.twist.angular
        now = rospy.get_time()
        with self.__nav_lock:
            self.__nav = ([p.x, p.y, p.z], [o.x, o.y, o.z, o.w],
                          [v.x, v.y, v.z], [w.x, w.y, w.z])
            self.__nav_stamp = now
            self.__nav_hist.append((now, self.__nav[0], self.__nav[1]))
            while self.__nav_hist and now - self.__nav_hist[0][0] > 2.0:
                self.__nav_hist.popleft()
        if not self.__mission_started:
            self.__fan.note_velocity([v.x, v.y, v.z])     # docked and still: learns the nav velocity bias

    def __fan_nav(self):
        with self.__nav_lock:
            if self.__nav is None:
                return None
            return self.__nav[0], self.__nav[1], self.__nav[2], self.__nav[3], self.__nav_stamp

    def __pose(self):
        """Latest (position, quaternion, velocity, angular velocity), or None if stale."""
        with self.__nav_lock:
            nav, stamp = self.__nav, self.__nav_stamp
        if nav is None or stamp is None or rospy.get_time() - stamp > NAV_STALE_S:
            return None
        return nav

    def __is_still(self):
        """True if position and attitude barely changed over the last STILL_WINDOW_S."""
        with self.__nav_lock:
            hist = list(self.__nav_hist)
        if len(hist) < 2:
            return False
        t1, p1, q1 = hist[-1]
        old = [h for h in hist if t1 - h[0] >= STILL_WINDOW_S]
        if not old:
            return False
        t0, p0, q0 = old[-1]
        dt = t1 - t0
        return (g.distance(p0, p1) / dt < STILL_SPEED
                and g.q_angle_deg(q0, q1) / dt < STILL_TURN_DEG)

    def __elapsed(self):
        return rospy.get_time() - self.__t0 if self.__t0 is not None else 0.0

    def __check_abort(self):
        if rospy.is_shutdown():
            raise MissionAbort('ROS shutdown')
        if self.__stop_requested:
            raise MissionAbort('stop requested')
        if self.__elapsed() > self.__hard_stop:
            raise MissionAbort('hard stop at %.1f s' % self.__elapsed())

    def __call_service(self, name, proxy, retries=3):
        for attempt in range(1, retries + 1):
            try:
                rospy.wait_for_service(name, timeout=WAIT_SERVICE_S)
                res = proxy()
                rospy.loginfo('%s -> success=%s message=%s', name, res.success,
                              res.message if len(res.message) < 200 else res.message[:200] + '...')
                return res
            except Exception as exc:  # rospy.ROSException, ServiceException
                rospy.logwarn('%s attempt %d/%d failed: %s', name, attempt, retries, exc)
                if rospy.is_shutdown():
                    break
        return None

    # ------------------------------------------------------------------
    # Moving
    # ------------------------------------------------------------------
    def __send_move(self, position, quaternion):
        target = PoseStamped()
        target.header.frame_id = 'iss_body'
        target.header.stamp = rospy.Time.now()
        target.pose.position.x, target.pose.position.y, target.pose.position.z = position
        (target.pose.orientation.x, target.pose.orientation.y,
         target.pose.orientation.z, target.pose.orientation.w) = quaternion
        goal = CtlCommandGoal(target=target, type=CtlStatusType(type=CtlStatusType.MOVE_TO_ABSOLUTE_TARGET))
        self.__command.send_goal(goal)
        self.__action_active = True

    def __action_done(self):
        """Poll the move action briefly. Returns its result type, or None while running."""
        if not self.__action_active:
            return CtlCommandResult.TERMINATE_SUCCESS
        if self.__command.wait_for_result(rospy.Duration(0.01)):
            self.__action_active = False
            res = self.__command.get_result()
            return res.type if res is not None else CtlCommandResult.TERMINATE_ABORTED
        return None

    def __cancel_move(self):
        """Cancel the running move and WAIT until it has really ended (lesson from E1)."""
        if not self.__action_active:
            return True
        self.__command.cancel_goal()
        ok = self.__command.wait_for_result(rospy.Duration(CANCEL_WAIT_S))
        self.__action_active = False
        if not ok:
            rospy.logwarn('cancel did not complete within %.0f s', CANCEL_WAIT_S)
        return ok

    def __wait_move_end(self, deadline):
        """After reporting, let the running move finish before the next goal."""
        rate = rospy.Rate(LOOP_HZ)
        while self.__action_active and rospy.get_time() < deadline:
            if rospy.is_shutdown() or self.__stop_requested:
                break
            if self.__action_done() is not None:
                return
            rate.sleep()
        self.__cancel_move()

    # ------------------------------------------------------------------
    # Fly to one checkpoint, self-check, and report
    # ------------------------------------------------------------------
    def __visit(self, spec, is_goal=False):
        """Returns the level reported (0 if not reported)."""
        tag = 'goal' if is_goal else 'checkpoint'
        nav = self.__pose()
        est = MODEL.move_time(nav[0], nav[1], spec.position, spec.target_q, include_settle=False) if nav else 40.0
        timeout = max(MOVE_TIMEOUT_MIN_S, min(MOVE_TIMEOUT_MAX_S, 1.5 * est + 15.0))
        rospy.loginfo('[%6.1f s] -> %s %d: est %.1f s, timeout %.1f s', self.__elapsed(), tag, spec.id, est, timeout)

        self.__send_move(*self.__edge_target(spec))
        t_start = rospy.get_time()
        move_deadline = t_start + timeout
        settle_deadline = None
        hold_since = None
        best = None
        aim_fixes = 0
        retries = 0
        rate = rospy.Rate(LOOP_HZ)

        while True:
            self.__check_abort()
            now = rospy.get_time()
            nav = self.__pose()
            if nav is not None:
                ev = scorer.evaluate(nav[0], nav[1], spec)
                still = self.__is_still()
                if best is None or ev['level'] > best['level']:
                    best = ev
                if self.__safe_lv3(ev, spec) and still:
                    hold_since = hold_since if hold_since is not None else now
                    if now - hold_since >= HOLD_S:
                        self.__log_eval(spec, ev, 'Lv3 held')
                        accepted = self.__report(spec)
                        self.__wait_move_end(now + EXTRA_SETTLE_S)
                        return 3 if accepted else 0
                else:
                    hold_since = None
            else:
                hold_since = None

            result = self.__action_done()
            if result is not None and settle_deadline is None:
                rospy.loginfo('[%6.1f s] move result %d after %.1f s', self.__elapsed(), result, now - t_start)
                if (result != CtlCommandResult.TERMINATE_SUCCESS and retries < MAX_MOVE_RETRIES
                        and self.__retry_fits(spec, is_goal)):
                    # v1.5: the move ended without success (web W1: aborted at once on the
                    # first move, and mid-flight on a goal leg). Send the same target again.
                    retries += 1
                    rospy.sleep(RETRY_PAUSE_S)
                    self.__check_abort()
                    nav = self.__pose()
                    est = (MODEL.move_time(nav[0], nav[1], spec.position, spec.target_q, include_settle=False)
                           if nav else 40.0)
                    timeout = max(MOVE_TIMEOUT_MIN_S, min(MOVE_TIMEOUT_MAX_S, 1.5 * est + 15.0))
                    rospy.logwarn('[%6.1f s] move to %s %d ended with result %d; retry %d (est %.1f s)',
                                  self.__elapsed(), tag, spec.id, result, retries, est)
                    self.__send_move(*self.__edge_target(spec))
                    t_start = rospy.get_time()
                    move_deadline = t_start + timeout
                    hold_since = None
                    continue
                settle_deadline = now + EXTRA_SETTLE_S

            if settle_deadline is not None and now > settle_deadline:
                # Controller finished but our check never held Lv3. Try one aim fix.
                if nav is not None and aim_fixes < MAX_AIM_FIXES and ev['distance_level'] >= 1:
                    aim_fixes += 1
                    q_fix = g.aim_from_here(nav[0], spec.marker_position, spec.target_q)
                    self.__log_eval(spec, ev, 'aim fix %d' % aim_fixes)
                    self.__send_move(spec.position, q_fix)
                    settle_deadline = None
                    move_deadline = now + MOVE_TIMEOUT_MIN_S
                    continue
                break

            if now > move_deadline:
                rospy.logwarn('[%6.1f s] move to %s %d timed out', self.__elapsed(), tag, spec.id)
                self.__cancel_move()
                break
            rate.sleep()

        # Could not hold Lv3: report the best we have now if it scores at all.
        self.__cancel_move()
        nav = self.__pose()
        if nav is not None:
            ev = scorer.evaluate(nav[0], nav[1], spec)
            if ev['level'] >= 1:
                self.__log_eval(spec, ev, 'fallback')
                return ev['level'] if self.__report(spec) else 0
            self.__log_eval(spec, ev, 'NOT reported')
        return 0

    def __edge_target(self, spec):
        """v1.7: the pose to command for this checkpoint, from where the robot is now.

        Instead of the exact centre, stop a little short on the approach side and end the
        turn a little early, while the commanded pose itself stays well inside Lv3 (so the
        controller's own arrival error still leaves us inside our report margins).
        """
        nav = self.__pose()
        if nav is None:
            return spec.position, spec.target_q
        p0, q0 = nav[0], nav[1]
        r3 = min([t for t, lvl in spec.distance_bands if lvl == 3] or [0.1])
        a3 = min([t for bands in (spec.centering_bands, spec.roll_bands) for t, lvl in bands if lvl == 3] or [10.0])
        away = g.distance(p0, spec.position)
        for frac in (1.0, 0.5, 0.0):
            shift = min(EDGE_POS_M * frac, away)
            u = g.v_unit(g.v_sub(p0, spec.position), [0.0, 0.0, 0.0])
            p_cmd = g.v_add(spec.position, g.v_scale(u, shift))
            q_aim = g.aim_from_here(p_cmd, spec.marker_position, spec.target_q)
            turn = g.q_angle_deg(q0, q_aim)
            early = min(EDGE_ANG_DEG * frac, turn)
            q_cmd = g.q_slerp(q0, q_aim, 1.0 - early / turn) if turn > 1e-6 else q_aim
            ev = scorer.evaluate(p_cmd, q_cmd, spec)
            if (ev['level'] == 3 and ev['distance'] <= EDGE_CHECK_DIST_FRAC * r3
                    and (ev['centering_deg'] or 0.0) <= min(EDGE_CHECK_ANG_DEG, a3 / 2.0)
                    and (ev['roll_deg'] or 0.0) <= min(EDGE_CHECK_ANG_DEG, a3 / 2.0)):
                return p_cmd, q_cmd
        return spec.position, spec.target_q

    def __retry_fits(self, spec, is_goal):
        """v1.5: is there time to fly this leg again (and still get home)?"""
        nav = self.__pose()
        if nav is None:
            return False
        if is_goal:
            return True          # always try for the goal; the hard stop still applies
        goal = self.__goal_spec
        need = MODEL.move_time(nav[0], nav[1], spec.position, spec.target_q)
        if goal is not None:
            need += GOAL_LEG_FACTOR * MODEL.move_time(spec.position, spec.target_q, goal.position, goal.target_q)
        ok = self.__elapsed() + GO_HOME_FACTOR * need + GO_HOME_RESERVE_S <= TIME_LIMIT_S
        if not ok:
            rospy.logwarn('[%6.1f s] no time to retry cp %d (needs %.0f s)', self.__elapsed(), spec.id, need)
        return ok

    @staticmethod
    def __safe_lv3(ev, spec):
        """Lv3 with a margin, so a small wobble at report time cannot drop a level."""
        if ev['level'] != 3:
            return False
        r3 = min(t for t, lvl in spec.distance_bands if lvl == 3) if any(
            lvl == 3 for _, lvl in spec.distance_bands) else 0.1
        if ev['distance'] > DIST_MARGIN * r3:
            return False
        for value, bands in ((ev['centering_deg'], spec.centering_bands), (ev['roll_deg'], spec.roll_bands)):
            if value is None or not bands:
                continue
            a3 = min([t for t, lvl in bands if lvl == 3] or [10.0])
            if value > a3 - ANGLE_MARGIN_DEG:
                return False
        return True

    def __log_eval(self, spec, ev, why):
        rospy.loginfo('[%6.1f s] cp %d %s: level %d | dist %.3f m | centering %s | roll %s',
                      self.__elapsed(), spec.id, why, ev['level'], ev['distance'],
                      '%.1f deg' % ev['centering_deg'] if ev['centering_deg'] is not None else '-',
                      '%.1f deg' % ev['roll_deg'] if ev['roll_deg'] is not None else '-')

    def __report(self, spec):
        try:
            if not self.__checkpoint_client.wait_for_server(rospy.Duration(WAIT_ACTION_S)):
                rospy.logerr('checkpoint_passed server not available')
                return False
            self.__checkpoint_client.send_goal(CheckpointPassedGoal(checkpoint_id=spec.id))
            if self.__checkpoint_client.wait_for_result(rospy.Duration(WAIT_ACTION_S)):
                rospy.loginfo('[%6.1f s] reported cp %d: %s', self.__elapsed(), spec.id,
                              self.__checkpoint_client.get_result())
                result = self.__checkpoint_client.get_result()
                return bool(result is not None and result.success)
            self.__checkpoint_client.cancel_goal()
            rospy.logwarn('checkpoint_passed for %d did not answer', spec.id)
        except Exception as exc:
            rospy.logerr('report failed: %s', exc)
        return False

    # ------------------------------------------------------------------
    # Mission flow
    # ------------------------------------------------------------------
    def __run_user_flow(self, msg):
        # Until Mission Start the clock runs from the start signal (only for the hard stop);
        # v1.8 restarts it at Mission Start, the official clock.
        self.__t0 = rospy.get_time()
        self.__probe.mark('start signal')
        started = False
        try:
            # v1.4: get everything ready BEFORE announcing Mission Start (E6).
            if not self.__command.wait_for_server(rospy.Duration(WAIT_ACTION_S)):
                rospy.logerr('/ctl/command server not available')
            if not self.__checkpoint_client.wait_for_server(rospy.Duration(WAIT_ACTION_S)):
                rospy.logwarn('/event/checkpoint_passed server not available yet')
            self.__probe.mark('servers ready')
            course = self.__load_course()
            self.__probe.mark('course loaded')
            self.__wait_for_judge()
            self.__probe.mark('gate passed')
            plan = self.__plan(course) if course is not None else None
            self.__probe.mark('mission_start call')
            # v1.8: the official clock (web scorer: Mission Start -> Mission Finish) starts here.
            rospy.loginfo('[%6.1f s] start-up took %.1f s; mission clock restarts at Mission Start',
                          self.__elapsed(), self.__elapsed())
            self.__t0 = rospy.get_time()
            self.__mission_started = True
            res = self.__call_service('/event/mission_start', self.__mission_start)
            self.__probe.mark('mission_start returned')
            started = True
            rospy.loginfo('[%6.1f s] %s', self.__elapsed(), self.__probe.summary())
            self.__probe.stop()
            if res is None:
                rospy.logerr('mission_start failed; continuing anyway')
            if plan is None:
                return
            self.__fly_course(*plan)
        except MissionAbort as exc:
            rospy.logwarn('[%6.1f s] mission aborted: %s', self.__elapsed(), exc)
        except Exception as exc:
            rospy.logerr('user flow failed: %s', exc)
        finally:
            if self.__fan.active:
                self.__fan.release()
            self.__cancel_move()
            if not started:
                self.__call_service('/event/mission_start', self.__mission_start)
            self.__finish()

    def __wait_for_judge(self):
        """Wait (bounded) until the judge is connected to /gs/data."""
        t0 = rospy.get_time()
        detail = ''
        rate = rospy.Rate(5.0)
        while True:
            self.__check_abort()
            try:
                ready, judge_seen, detail = judge_link.judge_listening(rospy.get_name())
            except Exception as exc:  # introspection unavailable: do not block forever
                ready, judge_seen, detail = False, False, 'check failed: %s' % exc
            if judge_seen:
                self.__probe.mark('judge subscribed')
            if ready:
                self.__probe.mark('judge connected')
                rospy.loginfo('[%6.1f s] %s', self.__elapsed(), detail)
                return True
            limit = JUDGE_WAIT_S if judge_seen else NO_JUDGE_WAIT_S
            if rospy.get_time() - t0 >= limit:
                break
            rate.sleep()
        rospy.logwarn('[%6.1f s] judge link not confirmed (%s); starting anyway',
                      self.__elapsed(), detail)
        return False

    def __load_course(self):
        res = self.__call_service('/mission/get_checkpoints', self.__checkpoints)
        if res is None or not res.success:
            rospy.logerr('no checkpoints')
            return None
        rospy.loginfo('course json: %s', res.message)
        data = json.loads(res.message)
        cps = data.get('checkpoints', data.get('Checkpoints', []))
        specs = [scorer.CheckpointSpec(cp) for cp in cps]
        goal_id = data.get('goalpoint_id')
        goal = [s for s in specs if s.id == goal_id]
        if not goal:
            rospy.logerr('goal %s not among checkpoints', goal_id)
            return None
        stops = [s for s in specs if s.id != goal_id]
        rospy.loginfo('course: %d checkpoints + goal %d', len(stops), goal_id)
        return stops, goal[0]

    def __plan(self, course):
        stops, goal = course
        nav = self.__wait_for_nav()
        start = (nav[0], nav[1])
        if self.__glide is not None and self.__glide.available:
            try:
                self.__glide_order, t = self.__glide.plan(stops, goal, nav[0], nav[1])
                rospy.loginfo('[%6.1f s] glide route %s, planned %.1f s (calm), score %.1f', self.__elapsed(),
                              self.__glide_order, t, planner.mission_score(len(self.__glide_order), True, t))
            except Exception as exc:
                rospy.logwarn('glide planning failed (%s); flying v2.6', exc)
                self.__glide_order = None
        # v1.8: the subset with the highest expected official score that fits the budget
        # (same feasibility rule as "go home"), timed from Mission Start, which comes next.
        if FAN_MODE:
            model, pad, gf = FAN_MODEL, FAN_PAD, FAN_GOAL_FACTOR
        else:
            model, pad, gf = MODEL, GO_HOME_FACTOR, GOAL_LEG_FACTOR
        order, est, score = planner.plan_route_score(
            start, [(s.id, s.position, s.target_q) for s in stops],
            (goal.id, goal.position, goal.target_q), model,
            TIME_LIMIT_S, GO_HOME_RESERVE_S, pad, gf, t_start=0.0)
        skipped = [s.id for s in stops if s.id not in order]
        rospy.loginfo('[%6.1f s] route %s, expected finish %.0f s after Mission Start, '
                      'expected score %.1f, planned skips %s', self.__elapsed(), order, est, score, skipped)
        return stops, goal, order

    def __fly_course(self, stops, goal, order):
        by_id = dict((s.id, s) for s in stops)
        self.__goal_spec = goal
        levels = {}
        if self.__glide_order is not None:
            self.__hard_stop = GOAL_HARD_STOP_S
            try:
                self.__glide.fly(self.__check_abort, self.__elapsed, self.__finish)
                rospy.loginfo('[%6.1f s] levels %s', self.__elapsed(), self.__glide.levels)
                return
            except (glide.GlideAbort, fanmode.FanAbort) as exc:
                rospy.logwarn('[%6.1f s] glide stopped: %s; v2.6 takes over', self.__elapsed(), exc)
            if self.__finished_sent:
                return
            self.__hard_stop = HARD_STOP_S
            levels = dict(self.__glide.levels)
            order = self.__takeover(stops, goal, levels)
        fan = FAN_MODE and self.__fan.engage()
        if FAN_MODE and not fan:
            rospy.logwarn('[%6.1f s] fan mode could not take over; flying with JAXA\'s controller', self.__elapsed())
        for cp_id in order[:-1]:
            self.__check_abort()
            spec = by_id[cp_id]
            nav = self.__wait_for_nav()
            if fan:
                model, pad, gf = FAN_MODEL, FAN_PAD, FAN_GOAL_FACTOR
            else:
                model, pad, gf = MODEL, GO_HOME_FACTOR, GOAL_LEG_FACTOR
            need = (model.move_time(nav[0], nav[1], spec.position, spec.target_q)
                    + gf * model.move_time(spec.position, spec.target_q, goal.position, goal.target_q))
            if self.__elapsed() + pad * need + GO_HOME_RESERVE_S > TIME_LIMIT_S:
                rospy.logwarn('[%6.1f s] go home: cp %d needs %.0f s more', self.__elapsed(), cp_id, need)
                break
            fan, levels[cp_id] = self.__visit_any(spec, fan, False)
        self.__hard_stop = GOAL_HARD_STOP_S     # v1.6: let a late goal leg finish
        fan, levels[goal.id] = self.__visit_any(goal, fan, True)
        if FAN_MODE:                            # v2.3: verdicts judged in flight replace the provisional 3s
            levels.update(dict((k, v[0]) for k, v in self.__fan.results.items()))
        rospy.loginfo('[%6.1f s] levels %s', self.__elapsed(), levels)
        if fan:
            # Report the finish while still holding: the judge checks the goal pose for 1 s after it.
            self.__finish()
            try:
                self.__fan.hold(fanmode.FINISH_HOLD_S, self.__check_abort)
            except (fanmode.FanAbort, MissionAbort) as exc:
                rospy.logwarn('[%6.1f s] hold after finish ended: %s', self.__elapsed(), exc)
            self.__fan.release()

    def __takeover(self, stops, goal, done):
        """v5.0: glide gave up. Stop the robot and plan the checkpoints that are left the v2.6 way."""
        if self.__fan.active:
            try:
                self.__fan.brake_to_rest(self.__check_abort)
            except fanmode.FanAbort as exc:
                rospy.logwarn('[%6.1f s] braking: %s', self.__elapsed(), exc)
        self.__glide.settle_open_report()
        done.update(self.__glide.levels)
        left = [s for s in stops if s.id not in done]
        nav = self.__wait_for_nav()
        order, est, score = planner.plan_route_score(
            (nav[0], nav[1]), [(s.id, s.position, s.target_q) for s in left], (goal.id, goal.position, goal.target_q),
            FAN_MODEL, TIME_LIMIT_S, GO_HOME_RESERVE_S, FAN_PAD, FAN_GOAL_FACTOR, t_start=self.__elapsed())
        rospy.loginfo('[%6.1f s] v2.6 route for the rest: %s (finish about %.0f s)', self.__elapsed(), order, est)
        return order

    def __visit_any(self, spec, fan, is_goal):
        """v2.0: our controller when it is in charge; on any trouble hand back to JAXA's."""
        while fan:
            try:
                level, _msg = self.__fan.visit(spec, self.__check_abort, self.__elapsed,
                                               'goal' if is_goal else 'checkpoint')
                if level > 0:
                    return True, level
                if self.__recoveries < MAX_RECOVERIES:
                    # v2.6: a rejected or unanswered report: fly to it again ourselves (no hand-back)
                    self.__recoveries += 1
                    rospy.logwarn('[%6.1f s] cp %d not accepted in fan mode; flying it again (recovery %d of %d)',
                                  self.__elapsed(), spec.id, self.__recoveries, MAX_RECOVERIES)
                    continue
                rospy.logwarn('[%6.1f s] cp %d not accepted in fan mode; retrying with JAXA\'s controller',
                              self.__elapsed(), spec.id)
            except fanmode.FanAbort as exc:
                if exc.recoverable and self.__recoveries < MAX_RECOVERIES:
                    # v2.5: pushed off course / hit the station / spun: stop, then fly this leg again ourselves
                    self.__recoveries += 1
                    rospy.logwarn('[%6.1f s] fan mode: %s; braking and flying the leg again (recovery %d of %d)',
                                  self.__elapsed(), exc, self.__recoveries, MAX_RECOVERIES)
                    try:
                        if self.__fan.brake_to_rest(self.__check_abort):
                            continue
                        rospy.logwarn('[%6.1f s] fan mode: could not stop', self.__elapsed())
                    except fanmode.FanAbort as exc2:
                        rospy.logwarn('[%6.1f s] fan mode: %s while braking', self.__elapsed(), exc2)
                rospy.logwarn('[%6.1f s] fan mode stopped: %s; handing back to JAXA\'s controller',
                              self.__elapsed(), exc)
            break
        if fan:
            self.__fan.brake_and_release()       # v2.1: hand JAXA's controller a robot at rest
            rospy.sleep(0.5)
            fan = False
            failed = self.__fan.resolve_pending(self.__check_abort, self.__elapsed, hold=False)
            if failed is not None:               # v2.3: a report judged in flight failed: fly it again
                rospy.logwarn('[%6.1f s] cp %d failed while flying on; retrying with JAXA\'s controller',
                              self.__elapsed(), failed['spec'].id)
                self.__fan.results[failed['spec'].id] = (self.__visit(failed['spec'], is_goal=False), 'jaxa')
        return fan, self.__visit(spec, is_goal=is_goal)

    def __wait_for_nav(self):
        rate = rospy.Rate(LOOP_HZ)
        t_end = rospy.get_time() + 5.0
        while rospy.get_time() < t_end:
            nav = self.__pose()
            if nav is not None:
                return nav
            self.__check_abort()
            rate.sleep()
        raise MissionAbort('no navigation data')

    def __finish(self):
        if self.__finished_sent or rospy.is_shutdown():
            return
        self.__finished_sent = True
        self.__call_service('/event/mission_finished', self.__mission_finished)
        rospy.loginfo('[%6.1f s] mission finished sent', self.__elapsed())

    def __callback_start(self, msg):
        if self.__started:
            rospy.logwarn('start callback is already processed')
            return
        self.__started = True

        rospy.loginfo('start %s', msg)
        self.__run_user_flow(msg)

    def __stop_processing(self, request):
        try:
            self.__stop_requested = True
            if self.__fan.active:
                self.__fan.release()
            if self.__action_active:
                self.__command.cancel_goal()
                self.__command.wait_for_result(rospy.Duration(CANCEL_WAIT_S))
                self.__action_active = False
            rospy.loginfo('finish processing')
            return StopProcessingUserNodeResponse(result=StopProcessingUserNodeResponse.SUCCESS)
        except Exception as exc:
            rospy.logerr('stop processing failed: %s', exc)
            return StopProcessingUserNodeResponse(result=StopProcessingUserNodeResponse.ERROR)

    def run(self):
        rospy.spin()


if __name__ == '__main__':
    UserTemplate().run()
