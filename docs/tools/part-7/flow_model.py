"""Small stand-alone models of the logic quoted in the Part 7 notes.

These are NOT user_template.py or fanmode.py. They copy the branches the notes show,
with stubs for everything else, so each claim in the lesson can be run.
Standard library only.
"""
import math
import random
import threading

# Constants as given by the notes (Part 7, and Modules 5.x / 6.x).
TIME_LIMIT, RESERVE = 300.0, 6.0
FACTORS = {'fan': (1.05, 1.0), 'jaxa': (1.03, 1.15)}      # (pad, goal-leg factor)
LEAD_M, POS_FAIL_M, ATT_FAIL_DEG = 0.10, 2.0, 60.0


# ---------------------------------------------------------------- go-home rule
def go_home(elapsed, leg, goal_leg, mode):
    pad, gf = FACTORS[mode]
    total = elapsed + pad * (leg + gf * goal_leg) + RESERVE
    return total, total > TIME_LIMIT


# ---------------------------------------------------------------- startup waits
def startup(rtf, judge=True, wall_services=True, planning=0.0):
    """Longest start the listed waits allow, in wall seconds.
    wall_services: the service waits count wall seconds, as rospy.wait_for_service does.
    A service CALL has no limit at all, so this is not a true worst case."""
    sim = 10 + 10 + (45 if judge else 5) + planning
    services = 30 + 30
    if wall_services:
        return sim / rtf + services
    return (sim + services) / rtf


def mission_wall(rtf, judge=True, wall_services=True, flight=285.0):
    return startup(rtf, judge, wall_services) + flight / rtf


# ---------------------------------------------------------------- stillness noise
def still_noise(sigma=0.00085, window=0.5):
    return math.sqrt(2) * sigma / window


def still_noise_mc(n=200000, seed=3):
    rng = random.Random(seed)
    xs = [(rng.gauss(0, .00085) - rng.gauss(0, .00085)) / .5 for _ in range(n)]
    return math.sqrt(sum(x * x for x in xs) / n)


# ---------------------------------------------------------------- the lead limit
def guards(ahead, side, att_deg):
    """ahead: how far the reference leads along the leg (m). side: sideways miss (m).
    Returns (push clock pauses, tracking error m, leg aborts)."""
    pause = ahead > LEAD_M                       # progress is a projection on the leg line
    err = math.hypot(ahead, side)                # tracking uses the full distance
    return pause, err, err > POS_FAIL_M or att_deg > ATT_FAIL_DEG


# ---------------------------------------------------------------- the pending verdict
def pending(outcome, reason='plain', flyback_aborts=False, retries=1):
    """The overlapped report for checkpoint A, judged while flying to B.
    Copies the branches of the notes' visit() and _poll_pending().
    flyback_aborts: it aborts before it has sent its new report.
    outcome: 'accepted2', 'accepted3', 'rejected', 'silent'."""
    levels = {'A': 3}                            # provisional 3 returned at overlap
    results, flown_back = {}, False
    state = {'msg': reason, 'reports': 1}

    class Abort(Exception):
        pass

    def visit_back():
        nonlocal flown_back
        flown_back = True
        if flyback_aborts:
            raise Abort()
        return 3

    try:
        if outcome.startswith('accepted'):
            results['A'] = int(outcome[-1])
        elif outcome == 'silent':
            results['A'] = 0                     # 15 s: record 0, carry on
        else:                                    # 'fail'
            if state['reports'] <= retries and reason not in ('already', 'not started'):
                results['A'] = visit_back()      # pending was cleared before this line
            else:
                results['A'] = 0
    except Abort:
        pass                                     # __visit_any brakes and re-flies B, not A
    levels.update(results)
    return {'logged': levels['A'], 'flown_back': flown_back, 'recorded': 'A' in results}


# ---------------------------------------------------------------- release, finish
class Fan:
    """release() as printed in Module 6.9, plus a topic that keeps its last message."""
    def __init__(self, keep_pose_ok=True):
        self.active, self.ok, self.last, self.holding = True, keep_pose_ok, 'push', False

    def publish(self, what):
        self.last = what

    def release(self):
        for _ in range(3):
            self.publish('zero')
        if self.active and self.ok:
            self.holding = True
        self.active = False


def stop_race(when, keep_pose_ok, fixed=False):
    """when: 'before' the abort check, 'between' check and publish, 'after' publish.
    Returns what is left on the fans once the stop handler and finally have both run."""
    fan, flag = Fan(keep_pose_ok), False

    def handler():
        nonlocal flag
        flag = True
        fan.release()

    if when == 'before':
        handler()
    if not flag:                                 # __check_abort
        if when == 'between':
            handler()
        if not (fixed and flag):                 # the proposed guard inside publish
            fan.publish('push')
        if when == 'after':
            handler()
    if fan.active:                               # finally
        fan.release()
    if fan.holding:                              # JAXA publishes all the time once holding
        return 'jaxa'
    return fan.last


def stop_race_threads(fixed=False):
    """The 'between' case with two real threads, ordered by events."""
    fan, stop, lock = Fan(keep_pose_ok=False), threading.Event(), threading.Lock()
    checked, released = threading.Event(), threading.Event()

    def mission():
        try:
            if not stop.is_set():
                checked.set()
                released.wait(2)
                with lock:
                    if not (fixed and stop.is_set()):
                        fan.publish('push')
        finally:
            if fan.active:
                fan.release()

    def handler():
        checked.wait(2)
        with lock:
            stop.set()
            fan.release()
        released.set()

    ts = [threading.Thread(target=f) for f in (mission, handler)]
    for t in ts:
        t.start()
    for t in ts:
        t.join(3)
    return fan.last


def finish_twice(call_works):
    """__finish as printed: flag first, then the service call. Called twice."""
    sent, delivered = False, 0
    for attempt in range(2):
        if sent:
            continue
        sent = True
        if call_works[attempt]:
            delivered += 1
    return delivered


# ---------------------------------------------------------------- JAXA-path margins
def arrival(aim_cm, error_cm, angle_deg):
    """Distance from the marker when you aim aim_cm off it and miss by error_cm."""
    return math.sqrt(max(0.0, aim_cm ** 2 + error_cm ** 2
                         + 2 * aim_cm * error_cm * math.cos(math.radians(angle_deg))))


# ---------------------------------------------------------------- stock move timeout
def profile_time(d, v, a):
    return 2 * math.sqrt(d / a) if d < v * v / a else d / v + v / a


def move_timeout(est):
    return max(25.0, min(100.0, 1.5 * est + 15.0))
