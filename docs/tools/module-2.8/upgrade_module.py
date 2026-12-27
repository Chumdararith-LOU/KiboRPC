#!/usr/bin/env python3
"""Upgrade Module 2.8 (JAXA's Pipeline) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "module-3.2"))

from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_arc, svg_bot, svg_box, svg_line, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)
from pipeline_labs import trace, rotating, phases  # noqa: E402

DOCS = HERE.parents[1]
MD = DOCS / "source/part-02-robot-physics/module-2.8.md"
IMG = DOCS / "source/_static/images/module-3.2"


# ---------------------------------------------------------------------------
# 18 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def held_command():
    parts = [svg_txt(12, 24, "Msgs:", 10.0, "currentColor", 700)]
    for i in range(4):
        xx = 52 + i * 42
        parts.append(f'<rect x="{xx}" y="10" width="36" height="20" rx="4" fill="{BLUE}"/>')
        parts.append(svg_txt(xx + 18, 23.5, "50mN", 10.0, "#fff", 700, "middle"))
    parts += [
        svg_line(52, 56, 326, 56, MUTED, 1.3, arrow=True),
        f'<path d="M52 56 V70 H326" fill="none" stroke="{BLUE}" stroke-width="2.2"/>',
        svg_txt(190, 66, "Held target stays 50 mN", 10.0, BLUE, 700, "middle"),
        svg_line(214, 10, 214, 96, RED, 1.5, dash=True),
        svg_txt(220, 24, "Silence", 10.0, RED, 700),
        svg_txt(12, 104, "Zero:", 10.0, GREEN, 700),
        f'<path d="M52 94 H214 V112 H326" fill="none" stroke="{GREEN}" stroke-width="2.2"/>',
        svg_txt(270, 107, "0 target", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 132, "Stopping publication keeps the last target.", 10.0, "currentColor", 500, "middle"),
    ]
    return svg_wrap(142, "Stopping publication does not erase the last target", "".join(parts))


def straight_drift():
    body = "".join([
        f'<rect x="18" y="34" width="304" height="44" rx="5" fill="{SLATE}" fill-opacity="0.10" stroke="{MUTED}" stroke-width="1.2"/>',
        f'<rect x="18" y="30" width="6" height="52" fill="{MUTED}"/>',
        f'<rect x="316" y="30" width="6" height="52" fill="{MUTED}"/>',
        svg_bot(42, 56, 0, 11),
        svg_line(56, 56, 120, 56, BLUE, 2.2, arrow=True),
        svg_txt(88, 46, "0.05 N", 10.0, BLUE, 700, "middle"),
        svg_line(42, 92, 314, 92, MUTED, 1.3, arrow=True),
        svg_txt(170, 106, "7 m centre-to-boundary distance", 10.0, "currentColor", 600, "middle"),
        svg_txt(170, 24, "v₀ = 0, a = 0.01555 m/s² → t ≈ 30.008 s", 10.0, BLUE, 700, "middle"),
    ])
    return svg_wrap(118, "A held force can cross a corridor from rest", body)


def rotating_drift():
    pts = [rotating(0.05, 3.216, 0.3, i * 0.2)[:2] for i in range(301)]
    x0, y0 = 26.0, 118.0
    scale = 88.0
    pstr = " ".join(f"{x0 + y * scale:.1f},{y0 - x * scale:.1f}" for x, y in pts)
    last_x, last_y = pts[-1]
    parts = [
        f'<rect x="16" y="14" width="308" height="122" rx="5" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_line(x0, y0, 316, y0, MUTED, 1.2, arrow=True),
        svg_line(x0, y0, x0, 26, MUTED, 1.2, arrow=True),
        svg_txt(316, 30, "+Y drift", 10.0, MUTED, 600, "end"),
        svg_txt(32, 30, "+X", 10.0, MUTED, 600),
    ]
    for j in range(4):
        xx = x0 + j * scale
        if xx <= 316:
            parts.append(svg_line(xx, y0 - 3, xx, y0 + 3, MUTED, 1.1))
            parts.append(svg_txt(xx, y0 + 14, f"{j}m", 10.0, MUTED, 500, "middle"))
    parts += [
        f'<polyline points="{pstr}" fill="none" stroke="{BLUE}" stroke-width="2.0"/>',
        f'<circle cx="{x0}" cy="{y0}" r="3.5" fill="{GREEN}"/>',
        f'<circle cx="{x0 + last_y * scale:.1f}" cy="{y0 - last_x * scale:.1f}" r="4.0" fill="{RED}"/>',
        svg_txt(x0 + last_y * scale - 6, y0 - last_x * scale - 8, "60 s", 10.0, RED, 700, "end"),
        svg_txt(170, 152, "Radius 0.173 m · mean drift 0.0518 m/s.", 10.0, "currentColor", 600, "middle"),
    ]
    return svg_wrap(162, "Rotating body force produces a cycloidal drift", "".join(parts))


def full_graph():
    body = "".join([
        svg_box(12, 14, 118, 36, "/krpc_user", "50 Hz wrench", BLUE),
        svg_box(210, 14, 118, 36, "ctl_only", "~200 Hz active", ORANGE),
        svg_line(71, 50, 142, 68, BLUE, 1.5, arrow=True),
        svg_line(269, 50, 198, 68, ORANGE, 1.5, arrow=True),
        svg_box(112, 70, 116, 36, "fsm", "alloc + protect", BLUE),
        svg_line(170, 106, 170, 122, BLUE, 1.5, arrow=True),
        svg_box(112, 124, 116, 34, "prop", "8 duty vals", ORANGE),
        svg_line(170, 158, 170, 174, ORANGE, 1.5, arrow=True),
        svg_box(112, 176, 116, 36, "thr plugin", "cap+lag+noise", GREEN),
        svg_line(170, 212, 170, 228, GREEN, 1.5, arrow=True),
        svg_box(112, 230, 116, 36, "Gazebo", "2 ms rigid body", BLUE),
        svg_line(112, 248, 92, 248, GREEN, 1.5, arrow=True),
        svg_box(12, 230, 78, 36, "sensor", "delay nav", GREEN),
        f'<path d="M51 230 V58 H58 V50" fill="none" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="3,2" marker-end="url(#ag)"/>',
        svg_box(240, 124, 88, 60, "Side API", "/ctl/cmd", ORANGE),
        svg_txt(284, 174, "/ctl/status", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(278, "Signal path and competing controller", body)


def duty_curve():
    return svg_plot(
        "Fan target force is quadratic in duty",
        [("Target force", [(i / 40, 60 * (i / 40) ** 2) for i in range(41)], BLUE)],
        xmax=1.0,
        ymax=60.0,
        xticks=[0, 0.25, 0.5, 0.75, 1.0],
        yticks=[0, 15, 30, 45, 60],
        xlab="Duty fraction",
        ylab="Force (mN)",
        markers=[(0.5, 15.0, GREEN), (0.974679, 57.0, ORANGE)],
    )


def lag_curve():
    return svg_plot(
        "One step: force closes the remaining gap",
        [
            ("Rise", [(i * 2, 100 * (1 - math.exp(-(i * 2) / 10))) for i in range(31)], BLUE),
            ("Decay", [(i * 2, 100 * math.exp(-(i * 2) / 10)) for i in range(31)], ORANGE),
        ],
        xmax=60.0,
        ymax=100.0,
        xticks=[0, 10, 20, 30, 40, 50, 60],
        yticks=[0, 25, 50, 75, 100],
        xlab="Time (ms)",
        ylab="Fraction (%)",
        markers=[(20, 86.466, GREEN), (20, 13.534, RED)],
    )


def noise_scale():
    body = "".join([
        svg_line(24, 62, 316, 62, MUTED, 1.4, arrow=True),
        f'<rect x="110" y="38" width="120" height="28" rx="4" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="1.3"/>',
        svg_line(170, 26, 170, 72, BLUE, 2.0),
        svg_txt(170, 20, "Nominal 40 mN", 10.2, BLUE, 700, "middle"),
        svg_txt(170, 56, "±1σ (8 mN)", 10.0, BLUE, 700, "middle"),
        svg_txt(110, 82, "32", 10.0, MUTED, 600, "middle"),
        svg_txt(170, 82, "40", 10.0, MUTED, 600, "middle"),
        svg_txt(230, 82, "48", 10.0, MUTED, 600, "middle"),
        svg_txt(170, 104, "≈68% within ±1σ (not a hard bound).", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(116, "20% noise means standard deviation, not a bound", body)


def body_wrench():
    parts = [svg_bot(76, 68, 0, 24)]
    for i in range(8):
        ang = i * math.pi / 4
        x1 = 76 + 24 * math.cos(ang)
        y1 = 68 - 24 * math.sin(ang)
        ln = 12 - 5 * math.cos(ang)
        x2 = x1 - ln * math.cos(ang)
        y2 = y1 + ln * math.sin(ang)
        parts.append(svg_line(x1, y1, x2, y2, BLUE, 1.5, arrow=True))
    parts += [
        svg_line(86, 68, 148, 68, GREEN, 2.6, arrow=True),
        svg_txt(132, 58, "Net F", 10.0, GREEN, 700, "middle"),
        svg_box(164, 22, 166, 92, "Sum each fan", "F = Σ fᵢ VECᵢ", BLUE),
        svg_txt(247, 84, "T = Σ fᵢ ARMᵢ", 10.0, "currentColor", 600, "middle"),
        svg_txt(247, 100, "Torque about CG", 10.0, GREEN, 600, "middle"),
        svg_txt(170, 130, "Schematic sum of eight fan contributions.", 10.0, "currentColor", 500, "middle"),
    ]
    return svg_wrap(140, "Eight individual fans combine to a body wrench", "".join(parts))


def feedback_delay():
    body = "".join([
        svg_bot(62, 50, 0, 15),
        svg_bot(276, 50, 0, 15),
        svg_line(84, 50, 254, 50, ORANGE, 2.4, arrow=True),
        svg_txt(170, 38, "2.5 cm (0.025 m)", 10.5, ORANGE, 700, "middle"),
        svg_txt(62, 82, "Reported 0.1 s ago", 10.0, MUTED, 600, "middle"),
        svg_txt(276, 82, "Now @ 0.25 m/s", 10.0, BLUE, 600, "middle"),
    ])
    return svg_wrap(98, "A late position is not the current position", body)


def zoh_staircase():
    return svg_plot(
        "50 Hz sampling creates a held staircase",
        [
            ("Continuous", [(0, 0), (80, 40)], MUTED),
            ("Held target", [(0, 0), (20, 0), (20, 10), (40, 10), (40, 20), (60, 20), (60, 30), (80, 30), (80, 40)], BLUE),
        ],
        xmax=80.0,
        ymax=40.0,
        xticks=[0, 20, 40, 60, 80],
        yticks=[0, 10, 20, 30, 40],
        xlab="Time (ms)",
        ylab="Target (mN)",
    )


def success_bands():
    x0, w = 24.0, 292.0
    X = lambda d: x0 + w * d / 30.0
    body = "".join([
        f'<rect x="{x0}" y="30" width="{X(28.65)-x0:.1f}" height="24" rx="4" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}"/>',
        f'<rect x="{x0}" y="30" width="{X(10)-x0:.1f}" height="24" rx="4" fill="{GREEN}" fill-opacity="0.32" stroke="{GREEN}"/>',
        svg_txt((x0 + X(10)) / 2, 46, "Lv3 ≤10°", 10.0, GREEN, 700, "middle"),
        svg_txt((X(10) + X(28.65)) / 2, 46, "Stock ≤28.65°", 10.0, BLUE, 700, "middle"),
        svg_line(x0, 66, x0 + w, 66, MUTED, 1.3),
        *[svg_txt(X(d), 80, f"{d}°", 10.0, MUTED, 600, "middle") for d in (0, 10, 20, 30)],
        f'<circle cx="{X(20):.1f}" cy="66" r="4.5" fill="{RED}"/>',
        svg_txt(X(20), 100, "20° passes stock, fails Lv3!", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(114, "Stock success angle is not a Lv3 angle", body)


def translate_then_turn():
    body = "".join([
        svg_bot(42, 62, -90, 13),
        svg_line(60, 62, 186, 62, BLUE, 2.2, arrow=True),
        svg_txt(124, 48, "Translate (+Y facing)", 10.0, BLUE, 700, "middle"),
        svg_bot(204, 62, -90, 13),
        svg_arc(204, 62, 26, 90, 0, ORANGE),
        svg_bot(288, 62, 0, 13),
        svg_txt(288, 92, "Then turn", 10.0, ORANGE, 700, "middle"),
        svg_txt(42, 92, "Start", 10.0, MUTED, 600, "middle"),
    ])
    return svg_wrap(106, "Translation before turning can be off-nose", body)


_y_tr = (0.06, 0, 0, 0, 0, 0.001)
_f_tr, _d_tr, _w_tr, _wt_tr, _acc_tr = trace(_y_tr)


def trace_forces():
    x0, x1, y_bot, ymax = 36.0, 326.0, 138.0, 30.0
    step = (x1 - x0) / 8.0
    Y = lambda v: y_bot - (v / ymax) * 98.0
    parts = [
        f'<rect x="14" y="10" width="10" height="10" rx="2" fill="{BLUE}"/>',
        svg_txt(28, 19, "X force share", 10.0, "currentColor", 600),
        f'<rect x="160" y="10" width="10" height="10" rx="2" fill="{GREEN}"/>',
        svg_txt(174, 19, "Z torque share", 10.0, "currentColor", 600),
    ]
    for tv in (0, 10, 20, 30):
        yy = Y(tv)
        parts.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{MUTED}" opacity="0.22"/>')
        parts.append(svg_txt(x0 - 4, yy + 3.5, str(tv), 10.0, "currentColor", 400, "end"))
    for j, val in enumerate(_f_tr):
        cx = x0 + (j + 0.5) * step
        b0 = 0.019889144538059702 if j >= 4 else 0.0
        b1 = max(0.0, val - b0)
        parts.append(f'<rect x="{cx-10:.1f}" y="{Y(b0*1000):.1f}" width="20" height="{max(0.5, y_bot-Y(b0*1000)):.1f}" fill="{BLUE}"/>')
        parts.append(f'<rect x="{cx-10:.1f}" y="{Y(val*1000):.1f}" width="20" height="{max(0.5, Y(b0*1000)-Y(val*1000)):.1f}" fill="{GREEN}"/>')
        parts.append(svg_txt(cx, y_bot + 13, str(j), 10.0, "currentColor", 700, "middle"))
    parts.append(f'<line x1="{x0}" y1="{y_bot}" x2="{x1}" y2="{y_bot}" stroke="currentColor" stroke-width="1.1"/>')
    parts.append(svg_txt(170, 168, "Peak 27.21 mN; load 0.454 (mN).", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(178, "Worked trace: X force and Z torque shares (mN)", "".join(parts))


def trace_duty():
    x0, x1, y_bot = 36.0, 326.0, 128.0
    step = (x1 - x0) / 8.0
    Y = lambda v: y_bot - v * 92.0
    parts = [
        svg_line(x0, Y(1.0), x1, Y(1.0), RED, 1.3, dash=True),
        svg_txt(x0 - 4, Y(1.0) + 3.5, "1.0", 10.0, RED, 600, "end"),
        svg_txt(x0 - 4, Y(0.0) + 3.5, "0", 10.0, MUTED, 500, "end"),
    ]
    for j, v in enumerate(_d_tr):
        cx = x0 + (j + 0.5) * step
        parts.append(f'<rect x="{cx-10:.1f}" y="{Y(v):.1f}" width="20" height="{max(1.0, y_bot-Y(v)):.1f}" rx="2" fill="{BLUE}"/>')
        parts.append(svg_txt(cx, y_bot + 13, str(j), 10.0, "currentColor", 700, "middle"))
        if v > 0.05:
            parts.append(svg_txt(cx, Y(v) - 4, f"{v:.2f}", 10.0, "currentColor", 600, "middle"))
    parts.append(svg_txt(170, 158, "All < 1.0, so protection does not alter targets.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(168, "Eight duty fractions in the worked trace", "".join(parts))


def cg_torque():
    body = "".join([
        f'<circle cx="72" cy="70" r="38" fill="{BLUE}" fill-opacity="0.12" stroke="{BLUE}" stroke-width="1.6"/>',
        f'<circle cx="72" cy="70" r="2.5" fill="{MUTED}"/>',
        f'<circle cx="88" cy="58" r="3.5" fill="{RED}"/>',
        svg_line(72, 70, 88, 58, ORANGE, 1.9, arrow=True),
        svg_line(88, 58, 148, 58, BLUE, 2.3, arrow=True),
        svg_txt(72, 86, "Centre", 10.0, MUTED, 600, "middle"),
        svg_txt(94, 52, "CG", 10.0, RED, 700),
        svg_txt(144, 50, "F", 10.2, BLUE, 700, "end"),
        svg_box(164, 18, 166, 108, "Torque about CG", "Tx = 0", GREEN),
        svg_txt(247, 86, "Ty = −0.01494 mN·m", 10.0, "currentColor", 500, "middle"),
        svg_txt(247, 102, "Tz = 1.08178 mN·m", 10.0, "currentColor", 600, "middle"),
        svg_txt(247, 118, "Tcg = Tcentre − CG × F", 10.0, ORANGE, 600, "middle"),
    ])
    return svg_wrap(138, "Torque reference shift creates a small residue", body)


def trace_rotate():
    body = "".join([
        svg_line(26, 98, 72, 98, MUTED, 1.3, arrow=True),
        svg_line(26, 98, 26, 52, MUTED, 1.3, arrow=True),
        svg_txt(74, 102, "Xw", 10.0, MUTED, 600),
        svg_txt(26, 44, "Yw", 10.0, MUTED, 600, "middle"),
        svg_bot(116, 86, -90, 15),
        svg_line(116, 68, 116, 20, BLUE, 2.5, arrow=True),
        svg_txt(126, 30, "60 mN", 10.0, BLUE, 700),
        svg_txt(116, 118, "Yaw +90°", 10.0, "currentColor", 700, "middle"),
        svg_box(184, 24, 146, 86, "World accel.", "ax = 0, az = 0", GREEN),
        svg_txt(257, 90, "ay = 0.01866 m/s²", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(132, "Facing world +Y: body +X maps to world +Y", body)


def engage_stability():
    x0, x1 = 44.0, 296.0
    parts = [
        svg_line(24, 62, 316, 62, MUTED, 1.3, arrow=True),
        svg_line(34, 62, 34, 28, ORANGE, 1.6),
        svg_txt(34, 20, "Req", 10.0, ORANGE, 700, "middle"),
        f'<rect x="{x0}" y="38" width="{x1-x0:.1f}" height="20" rx="4" fill="{GREEN}" fill-opacity="0.24" stroke="{GREEN}"/>',
        svg_txt(170, 52, "Stable 0.5 s interval", 10.0, GREEN, 700, "middle"),
    ]
    for i in range(6):
        xx = x0 + i * (x1 - x0) / 5.0
        parts.append(f'<circle cx="{xx:.1f}" cy="62" r="3.5" fill="{GREEN}"/>')
        parts.append(svg_txt(xx, 78, f"{i*0.1:.1f}", 10.0, MUTED, 600, "middle"))
    parts.append(svg_txt(170, 98, "Five 0.1 s intervals; six endpoints shown.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(110, "Engage: observe standby over an interval", "".join(parts))


def judge_branch():
    body = "".join([
        svg_box(10, 44, 86, 48, "/krpc_user", "ctrl + client", BLUE),
        svg_line(98, 56, 126, 36, GREEN, 1.6, arrow=True),
        svg_line(98, 80, 126, 98, ORANGE, 1.6, arrow=True),
        svg_box(128, 12, 92, 42, "Fan pipe", "wrench→move", GREEN),
        svg_box(128, 76, 92, 42, "API node", "CP action", ORANGE),
        svg_line(222, 97, 244, 97, ORANGE, 1.6, arrow=True),
        svg_box(246, 76, 84, 42, "Judge", "sample nav", GREEN),
        f'<path d="M288 118 V136 H53 V94" fill="none" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="3,2" marker-end="url(#ag)"/>',
        svg_txt(170, 132, "Result after evaluation", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(148, "Reporting and fan control run on separate branches", body)


SVGS = {
    "held-command.svg": held_command,
    "straight-drift.svg": straight_drift,
    "rotating-drift.svg": rotating_drift,
    "full-graph.svg": full_graph,
    "duty-curve.svg": duty_curve,
    "lag-curve.svg": lag_curve,
    "noise-scale.svg": noise_scale,
    "body-wrench.svg": body_wrench,
    "feedback-delay.svg": feedback_delay,
    "zoh-staircase.svg": zoh_staircase,
    "success-bands.svg": success_bands,
    "translate-then-turn.svg": translate_then_turn,
    "trace-forces.svg": trace_forces,
    "trace-duty.svg": trace_duty,
    "cg-torque.svg": cg_torque,
    "trace-rotate.svg": trace_rotate,
    "engage-stability.svg": engage_stability,
    "judge-branch.svg": judge_branch,
}


# ---------------------------------------------------------------------------
# 19 native .hb-* HTML cards
# ---------------------------------------------------------------------------

_ph = phases(2.5, 50, 0.1, 0.01)

CARDS = {
    "zero-release.svg": hb_chain(
        "A controlled release has more than one step",
        [
            ("Zero 1", ["Send"], BLUE),
            ("Zero 2", ["Repeat"], BLUE),
            ("Zero 3", ["Repeat"], BLUE),
            ("KEEP_POSE", ["Holder"], GREEN),
        ],
        "Repetition is not acknowledgment. Verify ownership and state.",
    ),
    "pipeline.svg": hb_chain(
        "The five-stage command and feedback pipeline",
        [
            ("fsm", ["Alloc"], BLUE),
            ("prop", ["Forward"], ORANGE),
            ("thr", ["Lag/noise"], GREEN),
            ("Gazebo", ["Integrate"], BLUE),
            ("Nav", ["Feedback"], GREEN),
        ],
        "The controller uses feedback on the next update; force is not pose.",
    ),
    "kitchen-map.svg": hb_quad(
        "Restaurant analogy: order, execute, inspect",
        [
            ("Ticket → pass", ["Our wrench → fsm → prop"], BLUE),
            ("Cooks → dish", ["thr → actual Gazebo motion"], GREEN),
            ("Critic", ["sensor_fusion → delayed report"], ORANGE),
            ("Head chef", ["ctl_only: another source"], RED),
        ],
        "Analogy only, not literal robot architecture.",
    ),
    "allocation-flow.svg": hb_chain(
        "fsm: distribute and remove common demand",
        [
            ("Wrench", ["6 signed"], BLUE),
            ("Split", ["WP / WM"], BLUE),
            ("Sub. min", ["8 mags"], GREEN),
            ("Load", ["max / 60mN"], ORANGE),
        ],
        "Balance equations use geometric-centre torque reference.",
    ),
    "cliff.svg": hb_pair(
        "Protection has two unlike regimes",
        ("0–3 demands > 60 mN", ["Clip excess individually", "Other demands remain"], BLUE),
        ("4+ demands > 60 mN", ["Top four at 60 mN", "Other four shut off"], RED),
        "Exactly 60 mN is not above the modeled threshold.",
    ),
    "pass-through.svg": hb_chain(
        "prop forwards the eight duty targets",
        [
            ("fsm", ["Publish duty"], BLUE),
            ("prop", ["Forward"], ORANGE),
            ("thr", ["Use target"], GREEN),
        ],
        "Pass-through is source model behavior; scheduling can add delay.",
    ),
    "thr-stages.svg": hb_chain(
        "Thr target and realization are different",
        [
            ("Convert", ["0.06 × d²"], BLUE),
            ("Cap", ["≤ 60 mN"], ORANGE),
            ("Lag", ["τ = 10 ms"], GREEN),
            ("Noise", ["σ = 0.2 f"], RED),
        ],
        "Noise follows lag in the supplied model.",
    ),
    "phase-bars.svg": hb_bars(
        "50 Hz phase cost at ω = 2.5 rad/s",
        [
            ("Navigation delay", _ph[0], "14.324°", RED),
            ("Zero-order hold", _ph[1], "1.432°", BLUE),
            ("Fan lag", _ph[2], "1.432°", GREEN),
            ("Total", sum(_ph), "17.188°", ORANGE),
        ],
        18.0,
        "At 100 Hz total ≈ 16.472° (saving ≈ 0.716°). Not a stability proof.",
    ),
    "predictor.svg": hb_chain(
        "Predict current state by replaying held intervals",
        [
            ("Reported", ["t = 0"], ORANGE),
            ("Slice 1", ["+.02, 40ms"], BLUE),
            ("Slice 2", ["−.01, 60ms"], GREEN),
            ("Now", ["t = 100ms"], BLUE),
        ],
        "Ideal example: p = 0.046 mm, v = 0.2 mm/s.",
    ),
    "goal-modes.svg": hb_table(
        "Stock controller: standby plus four other modes",
        ["Value", "Name", "Function"],
        [
            ["0", "STAND_BY", "Quiet after zero"],
            ["10", "KEEP_POSE", "Hold target pose"],
            ["20", "STOP_MOVING", "Stop/brake mode"],
            ["30", "MOVE_TO_RELATIVE_TARGET", "Relative target"],
            ["40", "MOVE_TO_ABSOLUTE_TARGET", "ISS/world target"],
        ],
        "Source-reported semantics; verify exact controller contract.",
    ),
    "result-codes.svg": hb_table(
        "Action result codes (source-reported)",
        ["Value", "Result", "Interpretation"],
        [
            ["0", "SUCCESS", "Completed per stock criteria"],
            ["1", "ABORTED", "Terminated without success"],
            ["2", "TIME_OUT", "Exceeded goal budget"],
            ["3", "INVALID_NAV", "Navigation invalid/stale"],
            ["4", "INVALID_CMD", "Invalid request"],
        ],
        "Match names and numerical constants in project message types.",
    ),
    "direction-budget.svg": hb_bars(
        "Same mass, different directional acceleration (m/s²)",
        [
            ("Nose: 0.181 N × 40%", 0.4 * 0.181 / 3.216, "0.02251", BLUE),
            ("Typical: 0.082 N × 40%", 0.4 * 0.082 / 3.216, "0.01020", GREEN),
        ],
        0.024,
        "Representative direction is not a universal stock capacity.",
    ),
    "frame-boundaries.svg": hb_pair(
        "Different commands use different coordinate frames",
        ("Wrench publisher", ["frame_id = body", "Force & torque in robot axes"], BLUE),
        ("Stock pose goal", ["frame_id = iss_body", "Absolute target in ISS/world"], GREEN),
        "Verify actual transform and message conventions.",
    ),
    "watchdog-budget.svg": hb_pair(
        "Rate-limited re-engage: eight permitted requests",
        ("Permitted retries (1–8)", ["At least 0.5 s between requests", "Bounded recovery budget"], BLUE),
        ("Ninth eligible wake", ["Abort mission takeover", "Prevents infinite fighting"], RED),
        "Illustrative sequence; actual observation times vary.",
    ),
    "handover-sequence.svg": hb_chain(
        "Engage, control, brake, release",
        [
            ("Engage", ["Standby ok"], BLUE),
            ("Control", ["50Hz wr."], GREEN),
            ("Brake", ["v<.02, .5s"], ORANGE),
            ("Zero", ["3×"], BLUE),
            ("Release", ["KEEP_POSE"], GREEN),
        ],
        "Source policy; verify spin, pose, status and clearance.",
    ),
    "kpr-timeline.svg": hb_pair(
        "Source W1: goal replaced shortly after first command",
        ("t = 0 ms", ["User goal sent", "Stock begins executing"], BLUE),
        ("t = 8 ms", ["Other goal replaces it", "Action preemption → result 1"], RED),
        "Illustrative relative timing from source report.",
    ),
    "w1-w2.svg": hb_pair(
        "Bounded retry changed the reported W1/W2 outcome",
        ("W1: six of six", ["First move aborted", "Skipped first checkpoint"], RED),
        ("W2: three of three", ["First move aborted", "Retry succeeded"], GREEN),
        "Source report: 0.5 s retry gap.",
    ),
    "w10-w12.svg": hb_pair(
        "Reported saturation evidence: W10 vs W12",
        ("W10 Normal", ["0.56 s saturation", "After stock hand-back"], RED),
        ("W12: three runs", ["0 overload counts", "Peak duty 0.9750"], GREEN),
        "Source observations; not a universal never-saturates claim.",
    ),
    "next-module.svg": hb_chain(
        "Next: follow the feedback path (Module 2.9)",
        [
            ("Robot", ["True state"], BLUE),
            ("Sensors", ["Estimate"], GREEN),
            ("ROS nav", ["Delay+bias"], ORANGE),
            ("Predictor", ["Est. now"], BLUE),
        ],
        "At rest, a nonzero reported velocity signals systematic bias.",
    ),
}


TEXT_REPLS = [
    (
        "**Part 3 — ROS and JAXA's pipeline** · Prerequisites: Modules 2.6, 2.7 and 3.1",
        "**Part 2 — Robot Physics** · Prerequisites: Modules 1.4, 2.6 and 2.7",
    ),
    (
        "In Module 3.1, we learned how ROS transports a message.",
        "In Module 1.4, we learned how ROS transports a message.",
    ),
    (
        "supplied Module 3.2, not new measurements",
        "supplied source lesson, not new measurements",
    ),
    (
        "## 2. Answer to Module 3.1: silence is not stop",
        "## 2. Answer to Module 1.4: silence is not stop",
    ),
    (
        "As in Module 3.1, ROS does not arbitrate publishers.",
        "As in Module 1.4, ROS does not arbitrate publishers.",
    ),
    (
        "Module 3.1 showed that ROS time and wall time can differ.",
        "Module 1.4 showed that ROS time and wall time can differ.",
    ),
    (
        "learn docked velocity bias (Module 3.3).",
        "learn docked velocity bias (Module 2.9).",
    ),
    (
        "**Next: Module 3.3 — Navigation: the robot's delayed, biased senses.**",
        "**Next: Module 2.9 — Navigation: the robot's delayed, biased senses.**",
    ),
    (
        "The original supplied Module 3.2 is preserved separately.",
        "The original source lesson is preserved separately.",
    ),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m32", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
