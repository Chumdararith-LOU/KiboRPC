"""Models behind every number in Module 6.2. Run it to recompute and check them.

Everything here is a simplified model: one axis at a time, a 50 Hz loop, an optional
fan lag, fan limit and sensor noise. It is not the flight code and not flight data.
"""
import json, math, random
from pathlib import Path

R = Path(__file__).resolve().parents[1]
FC = json.loads((R / 'reference/fan-capacity.json').read_text())
MASS = 3.216
AX = FC['axis_N']                       # largest push with no twist, newtons

POS_WN, ATT_WN, ZETA = 1.2, 2.5, 0.9
KP, KD = POS_WN ** 2, 2 * ZETA * POS_WN
KPA, KDA = ATT_WN ** 2, 2 * ZETA * ATT_WN
VC_MAX, WC_MAX = 0.06, 0.2
RET_VMAX, RET_MARGIN = 0.20, 0.03
I_ZONE, I_MAX = 0.05, 0.02
FAN_LAG, HZ = 0.01, 50
# Not given in the notes. Example values, always labelled as such.
EXAMPLE_KI, EXAMPLE_ETA = 0.3, 0.4
JAXA_KP, JAXA_KD = 0.6219, 1.1152       # ctl_only/ctl.yaml


def wn_zeta(kp, kd):
    w = math.sqrt(kp)
    return w, kd / (2 * w)


def overshoot(z):
    """Fraction of the step that an ideal second-order loop passes the target by."""
    return 0.0 if z >= 1 else math.exp(-math.pi * z / math.sqrt(1 - z * z))


def step_metrics(kp, kd, lag=0.0, dt=0.001, T=20.0):
    """Unit step from rest: 10-90% rise time, 2% settling time, overshoot."""
    x = v = a = t = 0.0
    t10 = t90 = None
    peak, settle = 0.0, 0.0
    while t < T:
        cmd = kp * (1 - x) - kd * v
        a = cmd if lag == 0 else a + (cmd - a) * min(1.0, dt / lag)
        v += a * dt
        x += v * dt
        t += dt
        if t10 is None and x >= .1: t10 = t
        if t90 is None and x >= .9: t90 = t
        peak = max(peak, x)
        if abs(1 - x) > .02: settle = t
    return {'rise': None if t90 is None else t90 - t10, 'settle': settle, 'overshoot': max(0.0, peak - 1)}


def delay_margin(kp, kd):
    """Pure delay (s) that would make the continuous PD loop oscillate for ever."""
    w = math.sqrt((kd * kd + math.sqrt(kd ** 4 + 4 * kp * kp)) / 2)
    return math.atan(kd * w / kp) / w, w


def return_cap(d, cap_n, eta=EXAMPLE_ETA):
    """The notes' return_speed: the fastest correction speed allowed d metres out."""
    if d <= RET_MARGIN + 1e-6:
        return VC_MAX
    a = eta * cap_n / MASS
    return max(VC_MAX, min(RET_VMAX, math.sqrt(2 * a * (d - RET_MARGIN))))


def knock(d0, cap_n, mode, eta=EXAMPLE_ETA, T=60.0, dt=1 / HZ, kp=KP, kd=KD):
    """Start at rest d0 metres off the line and fly back.

    mode: 'none' (no speed cap), 'fixed' (VC_MAX) or 'curve' (return_speed).
    Returns the trace, how far it shot past the line and when it stayed within 1 cm.
    """
    x, v, a, t, past, home = d0, 0.0, 0.0, 0.0, 0.0, 0.0
    amax = cap_n / MASS
    trace = []
    while t < T - 1e-9:
        cap = {'none': 1e9, 'fixed': VC_MAX, 'curve': return_cap(abs(x), cap_n, eta)}[mode]
        vc = max(-cap, min(cap, kp / kd * (0 - x)))
        cmd = max(-amax, min(amax, kd * (vc - v)))
        for _ in range(20):
            a += (cmd - a) * min(1.0, dt / 20 / FAN_LAG)
            v += a * dt / 20
            x += v * dt / 20
        t += dt
        trace.append((t, x, v))
        past = max(past, -x if d0 > 0 else x)
        if abs(x) > .01: home = t
    return {'trace': trace, 'past': past, 'home': home}


def follow_lag(a_r, kp=KP):
    """Steady distance behind a reference that accelerates at a_r, with no feedforward."""
    return a_r / kp


def cruise_lag(v_r, kp=KP, kd=KD):
    """Steady distance behind if even the reference velocity were left out."""
    return kd * v_r / kp


def offset(force_n, kp=KP):
    """Where a PD loop rests against a constant push."""
    return force_n / (MASS * kp)


def windup(mode, ki=EXAMPLE_KI, held=0.02, hold_s=30.0, T=120.0, dt=1 / HZ):
    """Held 2 cm off for 30 s, then let go.

    mode: 'bucket' caps the stored total, 'pour' caps only what comes out, 'off' has no I term.
    """
    x, v, integ, t, past, home = -held, 0.0, 0.0, 0.0, 0.0, 0.0
    trace = []
    while t < T - 1e-9:
        e = -x
        if mode != 'off' and abs(e) < I_ZONE:
            integ += e * dt
            if mode == 'bucket':
                integ = max(-I_MAX / ki, min(I_MAX / ki, integ))
        corr = 0.0 if mode == 'off' else max(-I_MAX, min(I_MAX, ki * integ))
        if t < hold_s:
            x, v = -held, 0.0
        else:
            v += (KP * -x - KD * v + corr) * dt
            x += v * dt
            past = max(past, x)
            if abs(x) > .002: home = t - hold_s
        t += dt
        trace.append((t, x, corr))
    return {'trace': trace, 'past': past, 'home': home, 'stored': ki * integ}


def learn_offset(force_n, ki=EXAMPLE_KI, T=60.0, dt=1 / HZ):
    """Constant push on a resting robot: offset over time with and without I."""
    out = {}
    for name, k in (('pd', 0.0), ('pid', ki)):
        x, v, integ, trace = 0.0, 0.0, 0.0, []
        for i in range(int(T / dt)):
            e = -x
            if abs(e) < I_ZONE:
                integ += e * dt
            corr = max(-I_MAX, min(I_MAX, k * integ))
            v += (KP * e - KD * v + corr - force_n / MASS) * dt
            x += v * dt
            trace.append(((i + 1) * dt, x))
        out[name] = trace
    return out


def noise_source(seed):
    """A tiny random-number maker that the web page can copy exactly."""
    state = seed

    def uniform():
        nonlocal state
        state = state * 48271 % 2147483647
        return state / 2147483647

    def gauss(sd):
        u1, u2 = uniform(), uniform()
        return sd * math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
    return gauss


def one_tick(e, v, a_r=0.0, cap_n=AX['x']):
    """One axis of the notes' position loop for a single 50 Hz tick (plan speed zero)."""
    cap = return_cap(abs(e), cap_n)
    asked = KP / KD * e
    vc = max(-cap, min(cap, asked))
    a = a_r + KD * (vc - v)
    force = MASS * a
    scale = 1.0 if abs(force) <= cap_n else cap_n / abs(force)
    return {'asked': asked, 'vc': vc, 'a': a, 'force': force, 'scale': scale}


def follow(a_r, use_a=True, use_v=True, dist=1.5, v_max=0.2, dt=1 / HZ):
    """Chase a plan that speeds up, cruises and brakes. No lids, no fan limit."""
    peak = min(v_max, math.sqrt(a_r * dist))
    ta = peak / a_r
    tc = (dist - a_r * ta * ta) / peak
    total = 2 * ta + tc
    x = v = behind = past = 0.0
    trace = []
    for i in range(int((total + 8) / dt)):
        t = i * dt
        if t < ta:
            pr, vr, ar = .5 * a_r * t * t, a_r * t, a_r
        elif t < ta + tc:
            pr, vr, ar = .5 * a_r * ta * ta + peak * (t - ta), peak, 0.0
        elif t < total:
            left = total - t
            pr, vr, ar = dist - .5 * a_r * left * left, a_r * left, -a_r
        else:
            pr, vr, ar = dist, 0.0, 0.0
        a = (ar if use_a else 0) + KD * ((vr if use_v else 0) - v) + KP * (pr - x)
        behind = max(behind, pr - x)
        past = max(past, x - dist)
        trace.append((t, pr - x))
        v += a * dt
        x += v * dt
    return {'behind': behind, 'past': past, 'trace': trace, 'total': total}


def orbit(start=0.04, lag=FAN_LAG, delay=0.0, fan_noise=0.2, cap=True, T=60.0, seed=1,
          kp=KP, kd=KD, cap_n=AX['y'], dt=1 / HZ, nav_noise=True):
    """The case study: start off the line, add lag, delay and noise, and watch.

    Noise sizes follow JAXA's simulator: 20% on fan force, 0.85 mm and 1.8 mm/s on navigation.
    """
    gauss = noise_source(seed)
    x, v, a, t = start, 0.0, 0.0, 0.0
    amax = cap_n / MASS
    queue = [(x, v)] * int(round(delay / dt))
    trace = []
    while t < T - 1e-9:
        queue.append((x, v))
        xs, vs = queue.pop(0)
        if nav_noise:
            xs += gauss(.00085)
            vs += gauss(.0018)
        lim = VC_MAX if cap else 1e9
        vc = max(-lim, min(lim, kp / kd * -xs))
        cmd = max(-amax, min(amax, kd * (vc - vs)))
        cmd *= 1 + gauss(fan_noise)
        for _ in range(10):
            if lag > 0:
                a += (cmd - a) * min(1.0, dt / 10 / lag)
            else:
                a = cmd
            v += a * dt / 10
            x += v * dt / 10
        t += dt
        trace.append((t, x))
    tail = [abs(p) for s, p in trace if s > T / 2]
    return {'trace': trace, 'tail_max': max(tail), 'tail_rms': math.sqrt(sum(p * p for p in tail) / len(tail))}


def damping(kp, kd, lag):
    """Damping ratio of the slow pole pair when the fans lag by `lag` seconds."""
    import numpy as np
    roots = np.roots([lag, 1, kd, kp] if lag else [1, kd, kp])
    pair = max((r for r in roots if abs(r.imag) > 1e-9), key=lambda r: r.real)
    return float(-pair.real / abs(pair))


def gyro_max(rate, inertia=(0.01400, 0.01434, 0.01324)):
    """Largest |w x Iw| (N m) at a turn rate, for the simulator model's inertia."""
    spread = max(inertia) - min(inertia)
    return spread * rate * rate / 2


def held_overshoot(lag=FAN_LAG, dt=1 / HZ):
    """Overshoot when the command is updated at 50 Hz and held between ticks."""
    x = v = a = peak = 0.0
    for _ in range(int(20 / dt)):
        cmd = KP * (1 - x) - KD * v
        for _ in range(200):
            h = dt / 200
            a = cmd if lag == 0 else a + (cmd - a) * h / lag
            x += v * h + .5 * a * h * h
            v += a * h
        peak = max(peak, x)
    return max(0.0, peak - 1)


def numbers():
    """The headline values quoted in the lesson."""
    y = AX['y']
    dm_p, wc_p = delay_margin(KP, KD)
    dm_a, _ = delay_margin(KPA, KDA)
    return {
        'kp': KP, 'kd': KD, 'kpa': KPA, 'kda': KDA,
        'jaxa': wn_zeta(JAXA_KP, JAXA_KD),
        'overshoot': overshoot(ZETA),
        'step': step_metrics(KP, KD), 'step_lag': step_metrics(KP, KD, FAN_LAG),
        'step_att': step_metrics(KPA, KDA),
        'delay_margin': dm_p, 'delay_margin_att': dm_a, 'crossover': wc_p,
        'vc_from_10cm': KP / KD * .10, 'vc_cap_starts': VC_MAX * KD / KP,
        'wc_cap_starts_deg': math.degrees(WC_MAX * KDA / KPA),
        'cap_accel': KD * VC_MAX, 'cap_force': KD * VC_MAX * MASS,
        'lag': {a: follow_lag(a) for a in (0.005, 0.01, 0.02, 0.03)},
        'cruise_lag': cruise_lag(0.2),
        'offset_7mN': offset(.007), 'imax_force': I_MAX * MASS, 'imax_offset': I_MAX / KP,
        'knock': {m: {k: v for k, v in knock(.5, .1, m).items() if k != 'trace'} for m in ('none', 'fixed', 'curve')},
        'windup': {m: {k: v for k, v in windup(m).items() if k != 'trace'} for m in ('off', 'bucket', 'pour')},
        'curve_at_half': return_cap(.5, y), 'curve_leaves_floor': RET_MARGIN + VC_MAX ** 2 / (2 * EXAMPLE_ETA * y / MASS),
        'orbit': {name: {k: v for k, v in orbit(**kw).items() if k != 'trace'} for name, kw in
                  (('v20', {'cap': False}), ('v21', {}), ('slow', {'cap': False, 'delay': .8}),
                   ('slowcap', {'delay': .8}))},
        'eta': {e: {k: v for k, v in knock(.5, .1, 'curve', eta=e).items() if k != 'trace'} for e in (0.4, 0.7, 1.0, 1.5)},
        'poles': {t: damping(KP, KD, t) for t in (0.0, FAN_LAG, 0.1)},
        'learn_left': {k: {s: -v[int(s * HZ) - 1][1] for s in (5, 10, 20)} for k, v in learn_offset(.007).items()},
        'gyro_max': gyro_max(0.2),
    }


def check():
    n = numbers()
    assert abs(n['kp'] - 1.44) < 1e-9 and abs(n['kd'] - 2.16) < 1e-9
    assert abs(n['offset_7mN'] - .00151) < 2e-5
    assert abs(n['imax_force'] - .0643) < 1e-4
    # Velocity-matching and textbook PD are the same law when no cap acts.
    rng = random.Random(0)
    for _ in range(1000):
        e, v, vr, ar = (rng.uniform(-1, 1) for _ in range(4))
        assert abs((ar + KD * (vr + KP / KD * e - v)) - (ar + KP * e + KD * (vr - v))) < 1e-9
    assert held_overshoot() < .002
    assert n['overshoot'] < .002 and n['delay_margin'] > 50 * FAN_LAG
    assert n['knock']['none']['past'] > .05 > n['knock']['curve']['past']
    assert n['orbit']['v20']['tail_max'] < .01 and n['orbit']['v21']['tail_max'] < .01
    assert n['orbit']['slow']['tail_max'] > .02 and n['orbit']['slow'] == n['orbit']['slowcap']
    assert n['windup']['pour']['home'] > 3 * n['windup']['bucket']['home']
    assert follow(.03, use_a=False)['behind'] > .019 and follow(.03)['behind'] < .002
    t = one_tick(.10, .02)
    assert abs(t['vc'] - .06) < 1e-9 and abs(t['force'] - .278) < .001 and abs(t['scale'] - .65) < .01
    return n


if __name__ == '__main__':
    n = check()
    for k, v in n.items():
        print(k, v)
    print('All checks passed.')
