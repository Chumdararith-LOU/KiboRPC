"""Standalone checks for Module 6.1: standard library only. No robot, simulator or network."""
import math, threading

def move_time(dist, v_max, accel):
    if dist <= 1e-9:
        return 0.0
    return 2 * math.sqrt(dist / accel) if dist <= v_max ** 2 / accel else dist / v_max + v_max / accel

def stock_leg(d, th):
    return move_time(d, .20, .010) + 1.7 + move_time(th, .4363, .18) + 3.0

def new_leg(d, th, a=.034, v=.25, al=.5, w=.5):
    return max(move_time(d, v, a), move_time(th, w, al)) + 1.6

class Abort(Exception):
    pass

def watchdog(fixed, confirm_s=0.3, gap_s=0.5, limit=5, hz=50):
    """The excerpt's rate limit after one override. Returns (goals sent, seconds, outcome)."""
    last, count, sent, first, tick = -10**9, 0, 0, None, 0
    while True:
        if first is not None and tick >= first + round(confirm_s * hz):
            return sent, tick / hz, 'standby'
        if tick - last >= round(gap_s * hz):
            count += 1
            if count > limit:
                return sent, tick / hz, 'abort'
            sent += 1
            first = tick if first is None else first
            if fixed:                      # the line missing from the excerpt
                last = tick
        tick += 1

def retries(count_them, limit=2, cap=1000):
    """A leg that always fails recoverably. Returns attempts made (cap means: no end)."""
    used, attempts = 0, 0
    while attempts < cap:
        attempts += 1
        if used < limit:
            used += 1 if count_them else 0
            continue
        break
    return attempts

def thread_does_not_propagate():
    seen, caught, old = [], False, threading.excepthook
    threading.excepthook = lambda args: seen.append(args.exc_type)
    try:
        def watch():
            raise Abort('standby keeps being overridden')
        try:
            t = threading.Thread(target=watch); t.start(); t.join()
        except Abort:
            caught = True
    finally:
        threading.excepthook = old
    return seen == [Abort] and not caught

def main():
    th = math.pi / 2
    near = lambda a, b: abs(a - b) < 0.006
    assert near(stock_leg(3, th), 45.365) and near(new_leg(3, th), 20.953)
    assert near(stock_leg(3, th) - new_leg(3, th), 24.41)
    assert near(move_time(3, .20, .034), 20.88)
    assert near(0.2**2 / .02, 2.0) and near(.25**2 / .068, 0.919) and near(.25**2 / .0304, 2.056)
    assert near(3.216 * .034, 0.109)
    assert near(90 * (2 - 280.4 / 300), 95.88)
    assert near((368 - 205) / 12, 13.583)
    assert watchdog(False) == (5, 0.1, 'abort')
    assert watchdog(True) == (1, 0.3, 'standby')
    assert retries(False) == 1000 and retries(True) == 3
    assert thread_does_not_propagate()
    print('PASS: leg times, braking, score, savings, watchdog, retry and thread checks reproduced.')

if __name__ == '__main__':
    main()
