#!/usr/bin/env python3
"""Upgrade Module 4.1 (Motion Models) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_arc, svg_bot, svg_box, svg_line, svg_mark, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = HERE.parents[1]
MD = DOCS / "source/part-04-mission-planning/module-4.1.md"
IMG = DOCS / "source/_static/images/module-5.1"


def _prof(d: float, v: float, a: float):
    ta = min(v / a, math.sqrt(d / a))
    vp = a * ta
    tc = max(0.0, (d - a * ta * ta) / v)
    return ta, tc, vp, 2 * ta + tc


def _sample(t: float, d: float, v: float, a: float):
    ta, tc, vp, tot = _prof(d, v, a)
    t = max(0.0, min(t, tot))
    s1 = 0.5 * a * ta * ta
    if t >= tot:
        return d, 0.0, 0.0
    if t < ta:
        return 0.5 * a * t * t, a * t, a
    if t < ta + tc:
        return s1 + vp * (t - ta), vp, 0.0
    tr = tot - t
    return d - 0.5 * a * tr * tr, a * tr, -a


def _vpts(d: float, v: float, a: float):
    ta, tc, vp, tot = _prof(d, v, a)
    return [(0.0, 0.0), (ta, vp), (ta + tc, vp), (tot, 0.0)]


def _T(d: float, v: float, a: float) -> float:
    return _prof(d, v, a)[-1]


def _schedule(title: str, rows, maxv: float, caption: str) -> str:
    x0, w = 88.0, 238.0
    parts = []
    for i, (lab, segs) in enumerate(rows):
        y = 20.0 + i * 38.0
        parts.append(svg_txt(8, y + 14, lab, 10.0, "currentColor", 700))
        parts.append(f'<rect x="{x0}" y="{y}" width="{w}" height="20" rx="4" fill="{SLATE}" fill-opacity="0.14"/>')
        for start, dur, c, tag in segs:
            xx = x0 + w * start / maxv
            ww = max(2.0, w * dur / maxv)
            parts.append(f'<rect x="{xx:.1f}" y="{y}" width="{ww:.1f}" height="20" rx="3" fill="{c}"/>')
            if ww >= 34 and tag:
                parts.append(svg_txt(xx + ww / 2, y + 13.5, tag, 10.0, "#fff", 700, "middle"))
    by = 20.0 + len(rows) * 38.0
    for k in range(5):
        tv = maxv * k / 4.0
        xx = x0 + w * k / 4.0
        parts.append(svg_txt(xx, by + 6, f"{tv:g}s", 10.0, MUTED, 500, "middle"))
    parts.append(svg_txt(170, by + 24, caption, 10.0, "currentColor", 500, "middle"))
    return svg_wrap(by + 34, title, "".join(parts))


def _triple_graphs(title: str, caption: str) -> str:
    d, v, a = 3.0, 0.25, 0.034
    ta, tc, vp, tot = _prof(d, v, a)
    x0, x1 = 44.0, 326.0
    X = lambda t: x0 + (x1 - x0) * t / tot
    specs = [
        ("Pos (m)", [(tot * i / 40, _sample(tot * i / 40, d, v, a)[0]) for i in range(41)], 0.0, 3.0, BLUE),
        ("Vel (m/s)", _vpts(d, v, a), 0.0, 0.25, GREEN),
        ("Accel", [(0, a), (ta, a), (ta, 0), (ta + tc, 0), (ta + tc, -a), (tot, -a), (tot, 0)], -a, a, ORANGE),
    ]
    parts = []
    for j, (lab, pts, lo, hi, col) in enumerate(specs):
        top = 20.0 + j * 56.0
        bot = top + 38.0
        Y = lambda y: bot - ((y - lo) / (hi - lo)) * 34.0
        parts.append(f'<rect x="{x0}" y="{top}" width="{x1-x0:.1f}" height="38" rx="3" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.35"/>')
        parts.append(svg_txt(x0, top - 4, lab, 10.0, "currentColor", 700))
        parts.append(svg_txt(x0 - 4, top + 9, f"{hi:g}", 10.0, MUTED, 400, "end"))
        parts.append(svg_txt(x0 - 4, bot, f"{lo:g}", 10.0, MUTED, 400, "end"))
        for tj in (ta, ta + tc):
            parts.append(svg_line(X(tj), top, X(tj), bot, MUTED, 0.9, dash=True))
        pd = " ".join(f"{X(px):.1f},{Y(py):.1f}" for px, py in pts)
        parts.append(f'<polyline points="{pd}" fill="none" stroke="{col}" stroke-width="1.9"/>')
    for tj, lbl in [(0, "0"), (ta, "7.35"), (ta + tc, "12.0"), (tot, "19.35s")]:
        parts.append(svg_txt(X(tj), 192, lbl, 10.0, MUTED, 600, "middle" if tj < tot else "end"))
    parts.append(svg_txt(170, 210, caption, 10.0, "currentColor", 500, "middle"))
    return svg_wrap(220, title, "".join(parts))


_a, _v, _d = 0.034, 0.25, 3.0
_ta, _tc, _vp, _tot = _prof(_d, _v, _a)
_sw = _v * _v / _a


# ---------------------------------------------------------------------------
# 28 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def robot_leg():
    body = "".join([
        svg_line(46, 56, 286, 56, MUTED, 1.5, arrow=True, dash=True),
        svg_bot(46, 56, 0, 14),
        svg_mark(290, 56, 18, 0),
        svg_txt(46, 88, "Start: v = 0", 10.0, BLUE, 700, "middle"),
        svg_txt(290, 88, "Target: v = 0", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 38, "3.00 m", 10.5, "currentColor", 700, "middle"),
        svg_txt(170, 108, "a = 0.034 m/s² · v cap = 0.25 m/s", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(120, "One planned straight leg: start and finish at rest", body)


def teaser_profiles():
    return svg_plot(
        "Two candidate speed profiles for 3 m",
        [
            ("Feasible", _vpts(_d, _v, _a), BLUE),
            ("Uncapped", _vpts(_d, 1.0, _a), RED),
        ],
        xmax=20.0, ymax=0.35, xticks=[0, 5, 10, 15, 20], yticks=[0, 0.1, 0.2, 0.25, 0.3],
        xlab="Time (s)", ylab="Speed (m/s)",
    )


def speed_trap():
    return svg_plot(
        "The faster candidate crosses the cap",
        [
            ("Uncapped", _vpts(_d, 1.0, _a), RED),
            ("Cap .25", [(0, 0.25), (20, 0.25)], ORANGE),
            ("Feasible", _vpts(_d, _v, _a), BLUE),
        ],
        xmax=20.0, ymax=0.35, xticks=[0, 5, 10, 15, 20], yticks=[0, 0.1, 0.2, 0.25, 0.3],
        xlab="Time (s)", ylab="Speed (m/s)",
        markers=[(math.sqrt(_d / _a), math.sqrt(_d * _a), RED)],
    )


def elevator_analogy():
    body = "".join([
        f'<rect x="14" y="16" width="148" height="96" rx="6" fill="{SLATE}" fill-opacity="0.08" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="178" y="16" width="148" height="96" rx="6" fill="{SLATE}" fill-opacity="0.08" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="34" y="72" width="28" height="24" rx="4" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}"/>',
        svg_line(48, 68, 48, 36, BLUE, 2.2, arrow=True),
        svg_txt(112, 56, "Short ride", 10.2, BLUE, 700, "middle"),
        svg_txt(112, 74, "No cruise", 10.0, MUTED, 500, "middle"),
        f'<rect x="198" y="80" width="28" height="20" rx="4" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}"/>',
        svg_line(212, 76, 212, 24, GREEN, 2.2, arrow=True),
        svg_txt(276, 56, "Long ride", 10.2, GREEN, 700, "middle"),
        svg_txt(276, 74, "Hits cap", 10.0, MUTED, 500, "middle"),
        svg_txt(170, 128, "Short: ramp/brake · Long: ramp/cruise/brake.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(138, "Short vs long elevator rides", body)


def train_analogy():
    body = "".join([
        svg_line(22, 42, 318, 42, MUTED, 1.5),
        f'<rect x="20" y="34" width="12" height="16" rx="2" fill="{MUTED}"/>',
        f'<rect x="150" y="34" width="12" height="16" rx="2" fill="{MUTED}"/>',
        f'<rect x="44" y="31" width="38" height="12" rx="3" fill="{BLUE}"/>',
        svg_line(86, 37, 144, 37, BLUE, 2.0, arrow=True),
        svg_txt(170, 22, "Short hop: accel then brake", 10.0, BLUE, 700, "middle"),
        svg_line(22, 92, 318, 92, MUTED, 1.5),
        f'<rect x="20" y="84" width="12" height="16" rx="2" fill="{MUTED}"/>',
        f'<rect x="306" y="84" width="12" height="16" rx="2" fill="{MUTED}"/>',
        f'<rect x="44" y="81" width="38" height="12" rx="3" fill="{GREEN}"/>',
        svg_line(86, 87, 300, 87, GREEN, 2.0, arrow=True),
        svg_txt(170, 72, "Long hop: accel, cruise, brake", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 118, "Same speed limit, different distance.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(128, "The next station determines the profile", body)


def jobs_analogy():
    return _schedule(
        "Two jobs: serial versus simultaneous",
        [
            ("Serial", [(0, 12, BLUE, "12 s"), (12, 8, ORANGE, "8 s")]),
            ("Job A", [(0, 12, BLUE, "12 s")]),
            ("Job B", [(0, 8, ORANGE, "8 s")]),
        ],
        20.0,
        "Serial 20 s vs concurrent 12 s.",
    )


def area_distance():
    body = "".join([
        svg_line(34, 108, 318, 108, MUTED, 1.4, arrow=True),
        svg_line(34, 108, 34, 20, MUTED, 1.4, arrow=True),
        f'<polygon points="34,108 118,36 228,36 304,108" fill="{BLUE}" fill-opacity="0.20" stroke="{BLUE}" stroke-width="2.0"/>',
        svg_line(118, 36, 118, 108, BLUE, 1.3, dash=True),
        svg_line(228, 36, 228, 108, BLUE, 1.3, dash=True),
        svg_txt(84, 96, "Ramp", 10.0, BLUE, 700, "middle"),
        svg_txt(173, 72, "Cruise", 10.2, BLUE, 700, "middle"),
        svg_txt(256, 96, "Brake", 10.0, BLUE, 700, "middle"),
        svg_txt(42, 26, "v", 10.0, MUTED, 700),
        svg_txt(314, 122, "Time", 10.0, MUTED, 600, "end"),
        svg_txt(170, 136, "Area under speed curve = distance.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(146, "Area under speed is distance", body)


def three_graphs():
    return _triple_graphs("The same 3 m leg in three graphs", "Position & speed continuous; accel jumps.")


def ramp_distance():
    body = "".join([
        svg_line(34, 98, 312, 98, MUTED, 1.4, arrow=True),
        svg_line(34, 98, 34, 20, MUTED, 1.4, arrow=True),
        f'<polygon points="34,98 228,30 228,98" fill="{BLUE}" fill-opacity="0.20" stroke="{BLUE}" stroke-width="2.0"/>',
        svg_line(228, 30, 228, 98, ORANGE, 1.5, dash=True),
        svg_txt(162, 82, "Area = ½ · tₐ · vₚ", 10.2, BLUE, 700, "middle"),
        svg_txt(228, 114, "tₐ = vₚ/a", 10.0, ORANGE, 700, "middle"),
        svg_txt(238, 38, "vₚ", 10.2, BLUE, 700),
        svg_txt(170, 132, "Both symmetric ramps total vₚ²/a.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(142, "Derive a ramp from constant acceleration", body)


def triangle_numeric():
    ta, tc, vp, tot = _prof(1.0, _v, _a)
    mx = math.ceil(tot / 5) * 5
    return svg_plot(
        "1 m: triangular profile (peak .184 m/s)",
        [
            ("Speed", _vpts(1.0, _v, _a), BLUE),
            ("Cap .25", [(0, 0.25), (mx, 0.25)], ORANGE),
        ],
        xmax=float(mx), ymax=0.30, xticks=[0, 5, 10, 15], yticks=[0, 0.1, 0.2, 0.25, 0.3],
        xlab="Time (s)", ylab="Speed (m/s)",
        markers=[(ta, vp, GREEN)],
    )


def trapezoid_numeric():
    ta, tc, vp, tot = _prof(_d, _v, _a)
    mx = math.ceil(tot / 5) * 5
    return svg_plot(
        "3 m: trapezoidal profile",
        [
            ("Speed", _vpts(_d, _v, _a), BLUE),
            ("Cap .25", [(0, 0.25), (mx, 0.25)], ORANGE),
        ],
        xmax=float(mx), ymax=0.30, xticks=[0, 5, 10, 15, 20], yticks=[0, 0.1, 0.2, 0.25, 0.3],
        xlab="Time (s)", ylab="Speed (m/s)",
        markers=[(ta, vp, GREEN), (ta + tc, vp, GREEN)],
    )


def time_curve():
    return svg_plot(
        "Travel time is continuous at the switch",
        [("T(d)", [(6 * i / 60, _T(6 * i / 60, _v, _a)) for i in range(61)], BLUE)],
        xmax=6.0, ymax=35.0, xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0, 10, 20, 30],
        xlab="Distance (m)", ylab="Time (s)",
        markers=[(_sw, 2 * _v / _a, ORANGE)],
    )


def slope_curve():
    pts = [
        (0.2 + 5.8 * i / 60, 1 / math.sqrt(_a * (0.2 + 5.8 * i / 60)) if 0.2 + 5.8 * i / 60 < _sw else 1 / _v)
        for i in range(61)
    ]
    return svg_plot(
        "The first derivative joins at 1/v = 4 s/m",
        [("dT/dd", pts, GREEN)],
        xmax=6.0, ymax=13.0, xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0, 4, 8, 12],
        xlab="Distance (m)", ylab="Slope (s/m)",
        markers=[(_sw, 1 / _v, ORANGE)],
    )


def brake_backward():
    body = "".join([
        svg_line(26, 62, 306, 62, MUTED, 1.5, arrow=True),
        svg_bot(190, 62, 0, 12),
        svg_mark(306, 62, 16, 0),
        svg_line(190, 36, 294, 36, ORANGE, 2.0, arrow=True),
        svg_txt(242, 26, "½ a tᵣ²", 10.2, ORANGE, 700, "middle"),
        svg_txt(190, 88, "s(t)", 10.0, BLUE, 700, "middle"),
        svg_txt(306, 88, "S", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 108, "tᵣ = T − t  →  s = S − ½ a tᵣ²", 10.0, "currentColor", 700, "middle"),
    ])
    return svg_wrap(120, "Brake by counting backward from the target", body)


def join_graphs():
    return _triple_graphs("At the joins: position and speed match", "Dashed lines mark both phase joins.")


def parallel_sequential():
    return _schedule(
        "Same tasks, different completion times",
        [
            ("Serial", [(0, 28.1, BLUE, "Push 28.1"), (28.1, 9.1, ORANGE, "9.1")]),
            ("Push", [(0, 28.1, BLUE, "28.1 s")]),
            ("Turn", [(0, 9.1, ORANGE, "9.1 s")]),
        ],
        40.0,
        "Sum 37.2 s vs concurrent max 28.1 s.",
    )


def rotation_dominates():
    return _schedule(
        "Rotation can also determine leg duration",
        [
            ("Push", [(0, 5, BLUE, "5 s")]),
            ("Turn", [(0, 8, ORANGE, "8 s")]),
            ("Leg", [(0, 8, GREEN, "max 8 s")]),
        ],
        10.0,
        "Position waits at rest once push completes.",
    )


def inverse_curve():
    pts = [
        (13 + 17 * i / 50, 0.25 / (13 + 17 * i / 50 - 12) if 13 + 17 * i / 50 < 24 else 12 / (13 + 17 * i / 50) ** 2)
        for i in range(51)
    ]
    return svg_plot(
        "Required acceleration rises near d/v = 12 s",
        [("a needed", pts, BLUE)],
        xmax=30.0, ymax=0.26, xticks=[0, 6, 12, 18, 24, 30], yticks=[0, 0.05, 0.1, 0.15, 0.2, 0.25],
        xlab="Requested T (s)", ylab="Accel (m/s²)",
        markers=[(_tot, 0.034, GREEN)],
    )


def three_m_controller():
    return svg_plot(
        "Translation comparison for the same 3 m",
        [
            ("Base .010", _vpts(3.0, 0.2, 0.01), ORANGE),
            ("Fan .034", _vpts(3.0, 0.25, 0.034), BLUE),
        ],
        xmax=35.0, ymax=0.30, xticks=[0, 5, 10, 15, 20, 25, 30, 35], yticks=[0, 0.1, 0.2, 0.25, 0.3],
        xlab="Time (s)", ylab="Speed (m/s)",
    )


def cap_sensitivity():
    return svg_plot(
        "2 m: raising cap above .174 m/s changes nothing",
        [
            ("Profile", _vpts(2.0, 0.25, 0.0152), BLUE),
            ("Cap .25", [(0, 0.25), (25, 0.25)], ORANGE),
            ("Cap .30", [(0, 0.30), (25, 0.30)], GREEN),
        ],
        xmax=25.0, ymax=0.32, xticks=[0, 5, 10, 15, 20, 25], yticks=[0, 0.1, 0.2, 0.25, 0.3],
        xlab="Time (s)", ylab="Speed (m/s)",
    )


def cp12_path():
    body = "".join([
        svg_line(46, 56, 294, 56, MUTED, 1.5, arrow=True, dash=True),
        svg_bot(46, 56, 0, 13),
        svg_bot(294, 56, 179, 13),
        svg_txt(46, 86, "Initial", 10.0, BLUE, 700, "middle"),
        svg_txt(294, 86, "Goal", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 38, "6.39 m", 10.5, "currentColor", 700, "middle"),
        svg_txt(170, 106, "179° angular change", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(118, "E3 goal leg: 6.39 m plus 179° rotation", body)


def saving_schedules():
    return _schedule(
        "3 m + 167° model comparison",
        [
            ("Base", [(0, 34.641, BLUE, "34.64 s"), (34.641, 9.104, ORANGE, "9.1"), (43.745, 3.0, MUTED, "")]),
            ("Fan p", [(0, 28.1, BLUE, "28.1 s"), (28.1, 1.6, GREEN, "")]),
            ("Fan t", [(0, 28.1, ORANGE, "≤ 28.1 s")]),
        ],
        50.0,
        "Base 46.745 s vs fan 29.7 s (save 17.045 s).",
    )


def timeout_timeline():
    x0, x1 = 22.0, 318.0
    X = lambda t: x0 + (x1 - x0) * t / 100.0
    body = "".join([
        svg_line(x0, 56, x1, 56, MUTED, 1.5, arrow=True),
        svg_line(X(60), 26, X(60), 84, RED, 2.2),
        svg_line(X(61.534), 48, X(61.534), 94, BLUE, 1.6),
        svg_line(X(64.534), 26, X(64.534), 56, GREEN, 1.6),
        svg_txt(X(60) - 4, 22, "60 s cap", 10.0, RED, 700, "end"),
        svg_txt(X(61.534), 108, "61.5 s flight", 10.0, BLUE, 700, "middle"),
        svg_txt(X(64.534) + 4, 22, "64.5 s total", 10.0, GREEN, 700, "start"),
        svg_txt(x0, 74, "0", 10.0, MUTED, 600),
        svg_txt(x1, 74, "100 s", 10.0, MUTED, 600, "end"),
    ])
    return svg_wrap(120, "A 60-second timeout is below the later estimate", body)


def timeout_curve():
    return svg_plot(
        "Timeout: clamp(1.5 × est + 15, 25, 100)",
        [
            ("Timeout", [(x, max(25.0, min(100.0, 1.5 * x + 15))) for x in (0, 20 / 3, 170 / 3, 100)], BLUE),
            ("Estimate", [(0, 0), (100, 100)], MUTED),
        ],
        xmax=100.0, ymax=110.0, xticks=[0, 20, 40, 60, 80, 100], yticks=[0, 25, 50, 75, 100],
        xlab="Estimate (s)", ylab="Timeout (s)",
        markers=[(61.534, 100.0, ORANGE)],
    )


def world_path():
    body = "".join([
        svg_line(34, 52, 304, 52, MUTED, 1.5, arrow=True),
        svg_bot(42, 52, 0, 10),
        svg_bot(124, 52, 0, 12),
        svg_mark(298, 52, 16, 0),
        svg_txt(42, 82, "(1, 2, 0)", 10.0, MUTED, 600, "middle"),
        svg_txt(124, 82, "(1.92, 2, 0)", 10.0, BLUE, 700, "middle"),
        svg_txt(298, 82, "(4, 2, 0)", 10.0, GREEN, 700, "end"),
        svg_txt(170, 104, "u = (1, 0, 0), s = 0.919 m", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(116, "World translation: p = p₀ + u × s", body)


def rotation_path():
    body = "".join([
        svg_bot(68, 54, 0, 15),
        svg_line(86, 54, 122, 54, BLUE, 2.2, arrow=True),
        svg_line(134, 54, 208, 54, MUTED, 1.6, arrow=True),
        svg_txt(170, 42, "Incr. θ", 10.0, ORANGE, 700, "middle"),
        svg_bot(262, 54, -75, 15),
        svg_line(266, 36, 282, 12, ORANGE, 2.2, arrow=True),
        svg_txt(68, 90, "Initial q₀", 10.0, BLUE, 700, "middle"),
        svg_txt(262, 90, "q₀ ⊗ q_axis(θ)", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(104, "Rotation uses the fixed-axis angular scalar", body)


def lead_limit():
    body = "".join([
        svg_line(24, 62, 316, 62, MUTED, 1.4, arrow=True),
        svg_bot(110, 62, 0, 12),
        svg_mark(228, 62, 16, 0),
        svg_line(110, 36, 218, 36, ORANGE, 2.0, arrow=True),
        svg_txt(164, 26, "Ref − measured", 10.0, ORANGE, 700, "middle"),
        svg_txt(110, 88, "Measured", 10.0, BLUE, 700, "middle"),
        svg_txt(228, 88, "Next ref", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 108, "If gap > LEAD_M, pause reference advance.", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(120, "Reference progress can lead the measured robot", body)


def next_routing():
    pts = {"S": (34, 64), "A": (108, 28), "B": (168, 88), "C": (236, 30), "G": (306, 80)}
    edges = [("S", "A", BLUE, False), ("A", "B", BLUE, False), ("B", "C", BLUE, False), ("C", "G", BLUE, False), ("S", "B", MUTED, True), ("A", "C", MUTED, True)]
    parts = []
    for a, b, c, dsh in edges:
        x1, y1 = pts[a]; x2, y2 = pts[b]
        dd = math.hypot(x2 - x1, y2 - y1)
        parts.append(svg_line(x1 + 11 * (x2 - x1) / dd, y1 + 11 * (y2 - y1) / dd, x2 - 13 * (x2 - x1) / dd, y2 - 13 * (y2 - y1) / dd, c, 1.8 if not dsh else 1.2, arrow=True, dash=dsh))
    for k, (x, y) in pts.items():
        col = BLUE if k == "S" else ORANGE if k == "G" else GREEN
        parts.append(f'<circle cx="{x}" cy="{y}" r="11" fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-width="1.5"/>')
        parts.append(svg_txt(x, y + 3.5, k, 10.0, col, 700, "middle"))
    parts.append(svg_txt(170, 118, "Next: choose visit order (Held–Karp).", 10.0, "currentColor", 600, "middle"))
    return svg_wrap(128, "Next: choose the order of checkpoint visits", "".join(parts))


SVGS = {
    "robot-leg.svg": robot_leg,
    "teaser-profiles.svg": teaser_profiles,
    "speed-trap.svg": speed_trap,
    "elevator-analogy.svg": elevator_analogy,
    "train-analogy.svg": train_analogy,
    "jobs-analogy.svg": jobs_analogy,
    "area-distance.svg": area_distance,
    "three-graphs.svg": three_graphs,
    "ramp-distance.svg": ramp_distance,
    "triangle-numeric.svg": triangle_numeric,
    "trapezoid-numeric.svg": trapezoid_numeric,
    "time-curve.svg": time_curve,
    "slope-curve.svg": slope_curve,
    "brake-backward.svg": brake_backward,
    "join-graphs.svg": join_graphs,
    "parallel-sequential.svg": parallel_sequential,
    "rotation-dominates.svg": rotation_dominates,
    "inverse-curve.svg": inverse_curve,
    "three-m-controller.svg": three_m_controller,
    "cap-sensitivity.svg": cap_sensitivity,
    "cp12-path.svg": cp12_path,
    "saving-schedules.svg": saving_schedules,
    "timeout-timeline.svg": timeout_timeline,
    "timeout-curve.svg": timeout_curve,
    "world-path.svg": world_path,
    "rotation-path.svg": rotation_path,
    "lead-limit.svg": lead_limit,
    "next-routing.svg": next_routing,
}


# ---------------------------------------------------------------------------
# 24 native .hb-* HTML cards
# ---------------------------------------------------------------------------

_s1 = 0.5 * _a * _ta ** 2

CARDS = {
    "turn-switch.svg": hb_bars(
        "All five switch angles are below 90° (Switch = W²/α)",
        [(lab, math.degrees(0.25 / al), f"{math.degrees(0.25 / al):.2f}°", BLUE)
         for lab, al in [("z full", 0.6273), ("y full", 0.3251), ("x full", 0.2224), ("z ETA .35", 0.2195), ("z balanced", 0.5018)]]
        + [("Required turn", 90.0, "90°", ORANGE)],
        90.0,
        "W = 0.5 rad/s. Every case reaches rate cap and cruises.",
    ),
    "turn-correction.svg": hb_table(
        "Correct 90° turn times with the rate cap",
        ["Case", "Uncapped (s)", "Cap-aware (s)", "Uncapped peak"],
        [[lab, f"{2 * math.sqrt(math.pi / 2 / al):.3f}", f"{math.pi + 0.5 / al:.3f}", f"{math.sqrt(al * math.pi / 2):.3f} rad/s"]
         for lab, al in [("z full", 0.6273), ("y full", 0.3251), ("x full", 0.2224), ("z ETA .35", 0.2195), ("z balanced", 0.5018)]],
        "Uncapped values violate 0.5 rad/s; qualitative ordering holds.",
    ),
    "planner-model-loop.svg": hb_chain(
        "Predict first; execute and measure later",
        [
            ("Cost model", ["Leg est."], BLUE),
            ("Planner", ["Order"], ORANGE),
            ("Control", ["Reference"], BLUE),
            ("Robot", ["Feedback"], GREEN),
        ],
        "Do not confuse an estimate with measured flight or judge results.",
    ),
    "matrix.svg": hb_pair(
        "A 13 × 13 matrix caches ordered leg costs",
        ("169 stored cells", ["13 diagonal cells (zero)", "156 non-self directed pairs"], BLUE),
        ("Compute, then reuse", ["Leg time can be directional", "No flight needed per path"], GREEN),
        "Actual endpoint conventions decide which edges are queried.",
    ),
    "switch-segments.svg": hb_pair(
        "Switch distance is both ramps combined",
        ("Accelerate ramp", [f"{_s1:.6f} m"], BLUE),
        ("Brake ramp", [f"{_s1:.6f} m"], ORANGE),
        f"a = .034, cap = .25 → switch d* = {2*_s1:.6f} m.",
    ),
    "distance-slices.svg": hb_trio(
        "Where the 3 metres come from",
        [
            ("Accelerate", [f"{_s1:.6f} m"], BLUE),
            ("Cruise", [f"{_d - 2*_s1:.6f} m"], GREEN),
            ("Brake", [f"{_s1:.6f} m"], ORANGE),
        ],
        "Total = 3.000 m.",
    ),
    "profile-flow.svg": hb_pair(
        "Choose the branch from d vs d* = v²/a",
        ("d ≤ d*: Triangle", ["T = 2√(d / a)", "Cruise = 0 (at equality too)"], BLUE),
        ("d > d*: Trapezoid", ["T = d/v + v/a", "Hits cap v"], GREEN),
        "Compare distance and switch distance in identical units.",
    ),
    "units.svg": hb_table(
        "One scalar formula, two physical interpretations",
        ["Parameter", "Translation", "Rotation"],
        [
            ["Distance", "d (m)", "θ (rad)"],
            ["Acceleration", "a (m/s²)", "α (rad/s²)"],
            ["Cap", "v (m/s)", "W (rad/s)"],
            ["Time", "T (s)", "T (s)"],
        ],
        "Convert degrees to radians before angular calculations.",
    ),
    "sampler-branches.svg": hb_table(
        "Three interior sampling branches",
        ["Phase", "Position", "Speed", "Accel."],
        [
            ["Accelerate", "½at²", "at", "+a"],
            ["Cruise", "s₁ + vₚ(t − tₐ)", "vₚ", "0"],
            ["Brake", "S − ½a(T − t)²", "a(T − t)", "−a"],
            ["At end", "S", "0", "0"],
        ],
        "Clamp time to [0, T]; each profile uses its own duration.",
    ),
    "join-values.svg": hb_table(
        "Corrected Lab C phase boundaries",
        ["Phase", "Time (s)", "Position (m)", "Speed (m/s)"],
        [
            ["Start", "0", "0", "0"],
            ["Accel → cruise", "7.352941", "0.919118", "0.25"],
            ["Cruise → brake", "12", "2.080882", "0.25"],
            ["End", "19.352941", "3", "0"],
        ],
        "Original notes confused one ramp with combined ramp distance.",
    ),
    "cost-comparison.svg": hb_pair(
        "Two model contracts",
        ("MotionModel", ["Translation + rotation", "+ conditional settle", "+ overhead"], BLUE),
        ("FanModel", ["max(push, turn)", "+ conditional settle", "Full Leg construction"], GREEN),
        "Full Leg may add directional allocation/balance checks.",
    ),
    "inverse-branches.svg": hb_trio(
        "Requested duration T selects the inverse branch",
        [
            ("T ≤ d/v", ["Impossible", "No finite accel."], RED),
            ("d/v < T < 2d/v", ["Trapezoid", "a = v / (T − d/v)"], ORANGE),
            ("T ≥ 2d/v", ["Triangle", "a = 4d / T²"], GREEN),
        ],
        "At T = 2d/v both finite formulas agree.",
    ),
    "calibration-bars.svg": hb_bars(
        "Translation acceleration: nominal vs refit (m/s²)",
        [
            ("Nominal .4 × best", 0.0225, ".0225", BLUE),
            ("E1 reported", 0.014, ".014", ORANGE),
            ("E2 refit", 0.010, ".010", GREEN),
        ],
        0.025,
        "Reported input estimates, not re-measured here.",
    ),
    "direction-capacity.svg": hb_bars(
        "Direction changes the modeled force budget (N)",
        [
            ("Nose", 0.181, ".181 N", BLUE),
            ("Typical", 0.082, ".082 N", GREEN),
            ("Weak dir.", 0.071, ".071 N", ORANGE),
        ],
        0.181,
        "a = ηF/m. Reported model capacities.",
    ),
    "fit-chain.svg": hb_chain(
        "Calibration workflow: do not mistake fit for proof",
        [
            ("Measure", ["Real times"], BLUE),
            ("Fit", ["Inputs"], ORANGE),
            ("Validate", ["New data"], GREEN),
            ("Inspect", ["Margins"], BLUE),
        ],
        "Matching training estimates checks arithmetic, not physical proof.",
    ),
    "switch-table.svg": hb_table(
        "Translation switch distances",
        ["Model", "a (m/s²)", "v (m/s)", "d* (m)"],
        [[lab, str(a0), str(v0), f"{v0*v0/a0:.3f}"]
         for lab, a0, v0 in [("Baseline nominal", 0.0225, 0.2), ("Baseline refit", 0.01, 0.2), ("Fan nose", 0.0338, 0.25), ("Fan typical", 0.0153, 0.25), ("Fan weakest", 0.0132, 0.25)]],
        "Same speed cap does not imply same switch distance.",
    ),
    "braking-cost.svg": hb_bars(
        "At reached speed, stopping distance grows quadratically",
        [
            ("0.25 m/s", 0.25**2 / (2 * 0.0152), "2.056 m", BLUE),
            ("0.30 m/s", 0.30**2 / (2 * 0.0152), "2.961 m", ORANGE),
        ],
        3.0,
        "Symmetric a = 0.0152 m/s². Ratio 1.44× when speed is reached.",
    ),
    "notebook-totals.svg": hb_table(
        "Reconstructed times vs rounded notebook estimates (s)",
        ["CP", "Push", "Turn", "+ settle total", "Logged"],
        [
            ["1", "25.846", "6.584", "35.430", "35.4"],
            ["5", "32.062", "5.424", "40.487", "40.5"],
            ["12", "51.950", "9.584", "64.534", "64.6"],
        ],
        "Baseline refit + 3 s settle.",
    ),
    "saving-waterfall.svg": hb_bars(
        "Conditional decomposition of 17.045 s saving",
        [
            ("Acceleration", 6.541, "6.541 s", BLUE),
            ("Overlap", 9.104, "9.104 s", ORANGE),
            ("Settle", 1.4, "1.400 s", GREEN),
            ("Total", 17.045, "17.045 s", MUTED),
        ],
        17.045,
        "Model decomposition sums up to rounding.",
    ),
    "three-consumers.svg": hb_trio(
        "One model feeds three decisions",
        [
            ("Price legs", ["Route matrix"], BLUE),
            ("Budget check", ["Remaining time"], GREEN),
            ("Timeout", ["Local wait policy"], ORANGE),
        ],
        "Check predictions against actual state and official obligations.",
    ),
    "padding-ledger.svg": hb_chain(
        "Checkpoint overhead in the supplied fan model",
        [
            ("Stillness", ["0.3 s"], BLUE),
            ("Hold", ["~1.0 s"], ORANGE),
            ("Margin", ["0.3 s"], GREEN),
            ("Subtotal", ["1.6 s"], BLUE),
        ],
        "Reported engineering model, not official timing spec.",
    ),
    "goal-factor.svg": hb_bars(
        "Goal leg model comparison: reported factors",
        [
            ("Baseline factor", 1.15, "1.15×", ORANGE),
            ("Fan factor", 1.0, "1.00×", BLUE),
            ("L1 actual/plan", 40.2 / 40.1, "1.0025×", GREEN),
        ],
        1.25,
        "One L1 sample and 1.10–1.20× range do not prove worst-case bounds.",
    ),
    "go-home-ledger.svg": hb_bars(
        "Illustrative remaining-time ledger (limit 300 s)",
        [
            ("Elapsed", 220.0, "220 s", BLUE),
            ("1.05 × candidate (28)", 29.4, "29.4 s", ORANGE),
            ("1.05 × goal (40)", 42.0, "42.0 s", GREEN),
            ("Reserve", 6.0, "6.0 s", MUTED),
            ("Total (margin 2.6 s)", 297.4, "297.4 s", GREEN),
        ],
        300.0,
        "220 + 1.05 × (28 + 40) + 6 = 297.4 s ≤ 300 s.",
    ),
    "ref-pipeline.svg": hb_pair(
        "Two scalar profiles become six reference quantities",
        ("Push stream", ["s, ṡ, s̈ → world mapping", "Outputs: p, v, a"], BLUE),
        ("Turn stream", ["θ, θ̇, θ̈ → axis mapping", "Outputs: q, ω, α"], ORANGE),
        "Combined into reference (p, v, a, q, ω, α); actual state comes from nav.",
    ),
}


TEXT_REPLS = [
    (
        "**Lesson 20 · Master track · 2 hours · Opens Part 5: Planning and motion**",
        "**Lesson 20 · Master track · 2 hours · Opens Part 4: Mission Planning**",
    ),
    (
        "**Next — Module 5.2: TSP and Held–Karp.**",
        "**Next — Module 4.2: TSP and Held–Karp.**",
    ),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m51", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
