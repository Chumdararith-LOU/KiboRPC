#!/usr/bin/env python3
"""Upgrade Module 5.2 (ib2sim.py Physics Twin) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_arc, svg_bot, svg_box, svg_line, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = HERE.parents[1]
MD = DOCS / "source/part-05-simulation/module-5.2.md"
IMG = DOCS / "source/_static/images/module-3.5"


# ---------------------------------------------------------------------------
# 22 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def two_rooms():
    body = "".join([
        f'<rect x="12" y="16" width="124" height="92" rx="6" fill="{BLUE}" fill-opacity="0.10" stroke="{BLUE}"/>',
        svg_txt(74, 32, "Truth room", 10.2, BLUE, 700, "middle"),
        svg_bot(74, 62, 0, 14),
        svg_txt(74, 96, "Actual robot", 10.0, BLUE, 600, "middle"),
        f'<rect x="204" y="16" width="124" height="92" rx="6" fill="{GREEN}" fill-opacity="0.10" stroke="{GREEN}"/>',
        svg_txt(266, 32, "Controller room", 10.2, GREEN, 700, "middle"),
        svg_box(218, 44, 96, 40, "Navigation", "old + noisy", GREEN),
        svg_line(138, 48, 200, 48, ORANGE, 1.9, arrow=True),
        svg_txt(170, 40, "nav()", 10.0, ORANGE, 700, "middle"),
        svg_line(200, 76, 138, 76, BLUE, 1.9, arrow=True),
        svg_txt(170, 92, "command()", 10.0, BLUE, 700, "middle"),
    ])
    return svg_wrap(120, "Two rooms linked by an instrument channel", body)


def feedback_loop():
    body = "".join([
        svg_box(10, 14, 96, 38, "Truth state", "p, v, q, ω", BLUE),
        svg_box(122, 14, 96, 38, "History→nav", "delay+bias", ORANGE),
        svg_box(234, 14, 96, 38, "Controller", "wrench", GREEN),
        svg_line(108, 33, 120, 33, MUTED, 1.4, arrow=True),
        svg_line(220, 33, 232, 33, MUTED, 1.4, arrow=True),
        svg_line(282, 54, 282, 74, MUTED, 1.4, arrow=True),
        svg_box(234, 76, 96, 38, "Allocation", "cliff+hold", GREEN),
        svg_box(122, 76, 96, 38, "Fan model", "lag+noise", ORANGE),
        svg_box(10, 76, 96, 38, "Physics tick", "contact", BLUE),
        svg_line(232, 95, 220, 95, MUTED, 1.4, arrow=True),
        svg_line(120, 95, 108, 95, MUTED, 1.4, arrow=True),
        svg_line(58, 74, 58, 54, BLUE, 1.4, arrow=True),
    ])
    return svg_wrap(128, "One closed-loop simulation cycle", body)


def nav_lag():
    body = "".join([
        svg_bot(62, 50, 0, 15),
        svg_bot(278, 50, 0, 15),
        svg_line(84, 50, 256, 50, ORANGE, 2.4, arrow=True),
        svg_txt(170, 38, "25 mm", 10.6, ORANGE, 700, "middle"),
        svg_txt(62, 82, "Reported", 10.0, MUTED, 600, "middle"),
        svg_txt(278, 82, "Actual now", 10.0, BLUE, 600, "middle"),
        svg_txt(170, 102, "0.25 m/s × 0.1 s = 0.025 m.", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(114, "At 0.25 m/s, 100 ms corresponds to 25 mm", body)


def bias_noise():
    body = "".join([
        svg_line(22, 58, 318, 58, MUTED, 1.4, arrow=True),
        svg_line(224, 24, 224, 82, BLUE, 1.7, dash=True),
        svg_line(134, 24, 134, 82, ORANGE, 1.7, dash=True),
        svg_txt(224, 96, "Truth", 10.0, BLUE, 700, "middle"),
        svg_txt(134, 96, "Biased mean", 10.0, ORANGE, 700, "middle"),
        *[f'<circle cx="{134+dx}" cy="{58+dy}" r="3.2" fill="{ORANGE}"/>' for dx, dy in [(-42, -8), (-24, 6), (-10, -10), (0, 5), (14, -6), (26, 9), (44, 0)]],
        svg_line(224, 30, 138, 30, ORANGE, 2.0, arrow=True),
        svg_txt(180, 22, "bias", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(108, "Bias shifts the mean; noise scatters readings", body)


def three_clocks():
    rows = [("Physics", 20, BLUE, "2 ms"), ("Contact", 4, ORANGE, "10 ms"), ("Control", 2, GREEN, "20 ms")]
    parts = []
    for i, (t, n, c, per) in enumerate(rows):
        y = 28.0 + i * 32.0
        parts.append(svg_txt(10, y + 4, t, 10.0, "currentColor", 700))
        parts.append(svg_line(72, y, 276, y, MUTED, 1.2))
        for j in range(n + 1):
            xx = 72 + j * 204.0 / n
            parts.append(svg_line(xx, y - 6, xx, y + 6, c, 1.4))
        parts.append(svg_txt(330, y + 4, per, 10.0, c, 700, "end"))
    parts.append(svg_txt(170, 118, "Window: 40 ms (500 / 100 / 50 Hz).", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(128, "Three update frequencies, one simulation clock", "".join(parts))


def zoh_steps():
    return svg_plot(
        "Commands are held between updates",
        [("Fan target", [(0, 20), (20, 20), (20, 50), (40, 50), (40, 30), (60, 30)], BLUE)],
        xmax=60.0, ymax=60.0, xticks=[0, 20, 40, 60], yticks=[0, 20, 40, 60],
        xlab="Time (ms)", ylab="Target (mN)",
    )


def fan_response():
    return svg_plot(
        "50 mN step input with τ = 10 ms",
        [
            ("Target", [(0, 50), (40, 50)], BLUE),
            ("Lagged", [(t * 2, 50 * (1 - math.exp(-(t * 2) / 10))) for t in range(21)], ORANGE),
        ],
        xmax=40.0, ymax=60.0, xticks=[0, 10, 20, 30, 40], yticks=[0, 20, 40, 60],
        xlab="Time (ms)", ylab="Force (mN)",
        markers=[(10, 50 * (1 - math.exp(-1)), ORANGE), (20, 50 * (1 - math.exp(-2)), ORANGE)],
    )


def cliff():
    vals = [78, 72, 68, 64, 52, 40, 26, 14]
    x0, x1, y_bot, ymax = 34.0, 326.0, 134.0, 84.0
    step = (x1 - x0) / 8.0
    Y = lambda v: y_bot - (v / ymax) * 92.0
    parts = [
        f'<rect x="14" y="10" width="10" height="10" rx="2" fill="{BLUE}"/>',
        svg_txt(28, 19, "Raw request", 10.0, "currentColor", 600),
        f'<rect x="150" y="10" width="10" height="10" rx="2" fill="{ORANGE}"/>',
        svg_txt(164, 19, "Cliff output", 10.0, "currentColor", 600),
        svg_line(x0, Y(60), x1, Y(60), RED, 1.3, dash=True),
        svg_txt(x1, Y(60) - 4, "60 mN", 10.0, RED, 700, "end"),
    ]
    for i, v in enumerate(vals):
        cx = x0 + (i + 0.5) * step
        out = 60 if i < 4 else 0
        parts.append(f'<rect x="{cx-11:.1f}" y="{Y(v):.1f}" width="10" height="{y_bot-Y(v):.1f}" fill="{BLUE}"/>')
        parts.append(f'<rect x="{cx+1:.1f}" y="{Y(out):.1f}" width="10" height="{max(1.0, y_bot-Y(out)):.1f}" fill="{ORANGE}"/>')
        parts.append(svg_txt(cx, y_bot + 13, str(i + 1), 10.0, "currentColor", 700, "middle"))
    parts.append(svg_txt(170, 162, "4+ fans > 60 mN → top 4 full, rest 0.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(172, "Illustrative four-fan cliff (> 60 mN)", "".join(parts))


def frames_force():
    body = "".join([
        svg_bot(68, 62, -45, 16),
        svg_line(68, 62, 118, 42, ORANGE, 2.2, arrow=True),
        svg_txt(68, 102, "Body F, T", 10.0, BLUE, 700, "middle"),
        svg_line(132, 62, 204, 62, MUTED, 1.8, arrow=True),
        svg_txt(168, 50, "R(q)", 10.2, ORANGE, 700, "middle"),
        svg_bot(268, 62, -45, 16),
        svg_line(268, 62, 318, 42, ORANGE, 2.2, arrow=True),
        svg_txt(268, 102, "World F", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(118, "Convert forces into a consistent frame", body)


def euler_trajectories():
    a, h = 0.056, 0.1
    return svg_plot(
        "Position curves at 100 ms steps (a = 0.056 m/s²)",
        [
            ("Explicit", [(j * h, 0.5 * a * (j * h) ** 2 - 0.5 * a * h * j * h) for j in range(21)], ORANGE),
            ("Exact", [(j * h, 0.5 * a * (j * h) ** 2) for j in range(21)], GREEN),
            ("Semi-impl.", [(j * h, 0.5 * a * (j * h) ** 2 + 0.5 * a * h * j * h) for j in range(21)], BLUE),
        ],
        xmax=2.0, ymax=0.12, xticks=[0, 0.5, 1.0, 1.5, 2.0], yticks=[0, 0.04, 0.08, 0.12],
        xlab="Time (s)", ylab="Pos. (m)",
    )


def rotation_step():
    body = "".join([
        svg_bot(62, 50, 0, 14),
        svg_bot(278, 50, -25, 14),
        svg_line(84, 50, 256, 50, MUTED, 1.8, arrow=True),
        svg_txt(170, 38, "q × Δq(ω, h)", 10.2, BLUE, 700, "middle"),
        svg_txt(62, 82, "Old q", 10.0, MUTED, 600, "middle"),
        svg_txt(278, 82, "New q", 10.0, BLUE, 700, "middle"),
        svg_txt(170, 102, "0.5 rad/s × 2 ms = 0.0573°.", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(114, "Right-multiply by the small body-frame rotation", body)


def contact_normal():
    body = "".join([
        f'<rect x="14" y="88" width="312" height="18" rx="3" fill="{SLATE}"/>',
        svg_txt(170, 101, "Rigid surface", 10.0, "#fff", 700, "middle"),
        f'<circle cx="80" cy="68" r="24" fill="{BLUE}" fill-opacity="0.20" stroke="{BLUE}" stroke-width="1.6"/>',
        svg_line(110, 68, 110, 38, GREEN, 2.0, arrow=True),
        svg_txt(116, 42, "n", 10.0, GREEN, 700),
        svg_txt(80, 26, "Penetration", 10.0, RED, 700, "middle"),
        svg_line(146, 62, 198, 62, GREEN, 1.8, arrow=True),
        svg_txt(172, 52, "project", 10.0, GREEN, 700, "middle"),
        f'<circle cx="260" cy="64" r="24" fill="{BLUE}" fill-opacity="0.20" stroke="{BLUE}" stroke-width="1.6"/>',
        svg_txt(260, 26, "Corrected", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(116, "Project out, then remove inward normal velocity", body)


def contact_slip():
    body = "".join([
        f'<rect x="16" y="88" width="308" height="16" rx="3" fill="{SLATE}"/>',
        f'<circle cx="170" cy="60" r="28" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="1.6"/>',
        f'<circle cx="170" cy="88" r="3.2" fill="{RED}"/>',
        svg_line(170, 60, 250, 60, BLUE, 2.1, arrow=True),
        svg_txt(244, 50, "v centre", 10.0, BLUE, 700, "middle"),
        svg_line(170, 88, 252, 88, ORANGE, 2.0, arrow=True),
        svg_txt(248, 80, "slip", 10.0, ORANGE, 700, "middle"),
        svg_line(170, 88, 92, 88, RED, 2.0, arrow=True),
        svg_txt(96, 80, "friction J", 10.0, RED, 700, "middle"),
        svg_line(170, 88, 170, 24, GREEN, 1.8, arrow=True),
        svg_txt(180, 28, "n", 10.0, GREEN, 700),
    ])
    return svg_wrap(114, "Impulse at a point changes translation and rotation", body)


def grid_diagonal():
    body = "".join([
        f'<polygon points="48,46 132,46 132,116 48,116" fill="{BLUE}" fill-opacity="0.08" stroke="{BLUE}"/>',
        f'<polygon points="48,46 84,18 168,18 132,46" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}"/>',
        f'<polygon points="132,46 168,18 168,88 132,116" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}"/>',
        svg_line(48, 116, 108, 67, MUTED, 1.2, dash=True),
        svg_line(108, 67, 168, 18, ORANGE, 2.2, arrow=True),
        f'<circle cx="108" cy="67" r="3.5" fill="{RED}"/>',
        svg_txt(90, 132, "4 cm cube", 10.0, BLUE, 700, "middle"),
        svg_box(188, 28, 142, 82, "Centre → corner", "√3 × 4 / 2", ORANGE),
        svg_txt(259, 96, "= 3.464 cm", 10.5, ORANGE, 700, "middle"),
    ])
    return svg_wrap(144, "Worst-case distance to nearest node in a 4 cm cube", body)


def gate_margin():
    x0, w = 24.0, 292.0
    X = lambda m: x0 + w * (m - 0.08) / 0.12
    body = "".join([
        svg_line(x0, 56, x0 + w, 56, MUTED, 1.5, arrow=True),
        svg_line(X(0.10), 38, X(0.10), 72, RED, 2.2),
        svg_line(X(0.145359), 38, X(0.145359), 72, GREEN, 2.2),
        svg_line(X(0.18), 38, X(0.18), 72, BLUE, 2.2),
        svg_txt(X(0.10), 28, "100 mm", 10.0, RED, 700, "middle"),
        svg_txt(X(0.145359), 28, "145.4", 10.0, GREEN, 700, "middle"),
        svg_txt(X(0.18), 28, "180 mm", 10.0, BLUE, 700, "middle"),
        svg_txt((X(0.10) + X(0.145359)) / 2, 88, "45.4 mm margin", 10.0, GREEN, 700, "middle"),
        svg_txt((X(0.145359) + X(0.18)) / 2, 102, "34.6 err", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(114, "A conservative coarse-grid gate", body)


def cache_motion():
    body = "".join([
        svg_line(22, 54, 318, 54, MUTED, 1.4, arrow=True),
        f'<circle cx="58" cy="54" r="7" fill="{BLUE}"/>',
        f'<circle cx="158" cy="54" r="7" fill="{GREEN}"/>',
        f'<circle cx="272" cy="54" r="7" fill="{ORANGE}"/>',
        svg_line(218, 22, 218, 86, RED, 1.8, dash=True),
        svg_txt(218, 16, "4 mm limit", 10.0, RED, 700, "middle"),
        svg_txt(58, 78, "Anchor 0", 10.0, BLUE, 600, "middle"),
        svg_txt(158, 78, "+2.5 mm", 10.0, GREEN, 700, "middle"),
        svg_txt(272, 78, "+5 mm", 10.0, ORANGE, 700, "middle"),
        svg_txt(158, 96, "Reuse", 10.0, GREEN, 600, "middle"),
        svg_txt(272, 96, "Refresh", 10.0, ORANGE, 600, "middle"),
    ])
    return svg_wrap(108, "Cache displacement is measured from the anchor", body)


def replay_chain():
    items = [("Run 1", BLUE), ("Run 2", GREEN), ("Run 3", ORANGE), ("…", MUTED), ("Run 15", BLUE)]
    parts = []
    for i, (lab, c) in enumerate(items):
        xx = 18 + i * 62
        parts.append(f'<rect x="{xx}" y="20" width="56" height="32" rx="4" fill="{c}"/>')
        parts.append(svg_txt(xx + 28, 40, lab, 10.0, "#fff", 700, "middle"))
    parts += [
        f'<path d="M294 54 V78 H46 V54" fill="none" stroke="{ORANGE}" stroke-width="1.8" marker-end="url(#ao)"/>',
        svg_txt(170, 72, "wrap to index 0 (mod N)", 10.0, ORANGE, 700, "middle"),
    ]
    return svg_wrap(92, "Flatten separate runs into one looping array", "".join(parts))


def gravity_phases():
    x0, w = 22.0, 296.0
    cols = [BLUE, GREEN, ORANGE, BLUE, GREEN]
    parts = [f'<rect x="{x0}" y="30" width="{w}" height="24" rx="4" fill="{SLATE}" fill-opacity="0.16"/>']
    for i in range(5):
        xx = x0 + w * i / 5.0
        parts.append(f'<rect x="{xx:.1f}" y="30" width="{w*220/3300:.1f}" height="24" rx="2" fill="{cols[i]}"/>')
        parts.append(svg_txt(xx, 22, str(i * 660), 10.0, "currentColor", 600, "middle"))
    parts += [
        svg_txt(x0 + w, 22, "3300", 10.0, MUTED, 600, "end"),
        svg_txt(170, 76, "Each window = 220 samples (6.67%).", 10.0, "currentColor", 600, "middle"),
    ]
    return svg_wrap(90, "Five starting phases across a 3,300-sample chain", "".join(parts))


def junction_risk():
    cols = [BLUE, GREEN, ORANGE, BLUE]
    parts = []
    for i in range(4):
        xx = 18 + i * 76
        parts.append(f'<rect x="{xx}" y="20" width="74" height="26" rx="3" fill="{cols[i]}"/>')
        parts.append(svg_txt(xx + 37, 37, f"Run {i+1}", 10.0, "#fff", 700, "middle"))
    for i in range(1, 4):
        xx = 18 + i * 76 - 1
        parts.append(svg_line(xx, 12, xx, 72, RED, 1.5, dash=True))
    parts += [
        f'<rect x="64" y="54" width="60" height="16" rx="3" fill="{ORANGE}" fill-opacity="0.32" stroke="{ORANGE}"/>',
        svg_txt(170, 88, "1 join: 6.64%  ·  Any of 15 joins: 99.55%", 10.0, RED, 700, "middle"),
    ]
    return svg_wrap(102, "Crossing one join versus any join", "".join(parts))


def w10_chain():
    body = "".join([
        f'<rect x="16" y="92" width="308" height="16" rx="3" fill="{SLATE}"/>',
        svg_txt(284, 104, "Deck", 10.0, "#fff", 700, "middle"),
        svg_bot(52, 34, 0, 13),
        svg_line(52, 48, 52, 74, RED, 2.2, arrow=True),
        svg_txt(62, 62, "pulse", 10.0, RED, 700),
        svg_bot(166, 76, -35, 13),
        f'<path d="M68 42 Q122 44 152 64" fill="none" stroke="{ORANGE}" stroke-width="1.8" marker-end="url(#ao)"/>',
        svg_arc(166, 76, 22, 115, 350, RED),
        svg_bot(278, 38, -55, 13),
        f'<path d="M180 66 Q224 38 262 38" fill="none" stroke="{BLUE}" stroke-width="1.8" marker-end="url(#ab)"/>',
        svg_txt(278, 66, "spin/abort", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(118, "Proposed W10 causal chain", body)


def bias_learning():
    body = "".join([
        svg_line(22, 54, 318, 54, MUTED, 1.4, arrow=True),
        f'<circle cx="110" cy="54" r="14" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="1.5"/>',
        f'<circle cx="228" cy="54" r="14" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}" stroke-width="1.5"/>',
        svg_line(128, 54, 210, 54, ORANGE, 2.0, arrow=True),
        svg_txt(169, 44, "≈10.6 mm", 10.0, ORANGE, 700, "middle"),
        svg_txt(110, 84, "Uncorrected", 10.0, BLUE, 600, "middle"),
        svg_txt(228, 84, "Bias-corrected", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(98, "Velocity bias creates a steady PD offset", body)


def next_transform():
    body = "".join([
        f'<rect x="12" y="16" width="118" height="84" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_line(40, 74, 86, 74, BLUE, 1.7, arrow=True),
        svg_line(40, 74, 40, 32, BLUE, 1.7, arrow=True),
        f'<circle cx="52" cy="40" r="4" fill="{ORANGE}"/>',
        svg_txt(66, 94, "Mesh frame", 10.0, BLUE, 700, "middle"),
        svg_line(134, 58, 204, 58, MUTED, 1.8, arrow=True),
        svg_txt(170, 48, "Fit R, t", 10.2, ORANGE, 700, "middle"),
        f'<rect x="210" y="16" width="118" height="84" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_line(276, 62, 276, 86, BLUE, 1.7, arrow=True),
        svg_line(276, 62, 232, 62, BLUE, 1.7, arrow=True),
        f'<circle cx="290" cy="40" r="4" fill="{GREEN}"/>',
        svg_txt(269, 94, "Station frame", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(112, "Next: recover the station frame from markers", body)


SVGS = {
    "two-rooms.svg": two_rooms,
    "feedback-loop.svg": feedback_loop,
    "nav-lag.svg": nav_lag,
    "bias-noise.svg": bias_noise,
    "three-clocks.svg": three_clocks,
    "zoh-steps.svg": zoh_steps,
    "fan-response.svg": fan_response,
    "cliff.svg": cliff,
    "frames-force.svg": frames_force,
    "euler-trajectories.svg": euler_trajectories,
    "rotation-step.svg": rotation_step,
    "contact-normal.svg": contact_normal,
    "contact-slip.svg": contact_slip,
    "grid-diagonal.svg": grid_diagonal,
    "gate-margin.svg": gate_margin,
    "cache-motion.svg": cache_motion,
    "replay-chain.svg": replay_chain,
    "gravity-phases.svg": gravity_phases,
    "junction-risk.svg": junction_risk,
    "w10-chain.svg": w10_chain,
    "bias-learning.svg": bias_learning,
    "next-transform.svg": next_transform,
}


# ---------------------------------------------------------------------------
# 25 native .hb-* HTML cards
# ---------------------------------------------------------------------------

_me = 1 / (1 / 3.216 + 0.01 / 0.013559333)

CARDS = {
    "three-worlds.svg": hb_trio(
        "Choose the test layer for the question",
        [
            ("Physics twin", ["Fast, repeatable", "Many seeds"], GREEN),
            ("Local Gazebo", ["Packaged ROS + judge", "Env differs"], BLUE),
            ("Web simulator", ["Competition context", "Limited tickets"], ORANGE),
        ],
        "These three test layers complement each other.",
    ),
    "training-logic.svg": hb_chain(
        "Use a simulator like a flight instructor",
        [
            ("Calibrate", ["Nominal"], BLUE),
            ("Challenge", ["Failures"], ORANGE),
            ("Compare", ["Recovery"], GREEN),
            ("Validate", ["External"], RED),
        ],
        "Training evidence ≠ operational certification.",
    ),
    "validation-compare.svg": hb_pair(
        "Two different kinds of validation",
        ("Nominal timing", ["6.6 m leg", "Plan 40.1 s; actual 40.2 s", "One measured quantity"], BLUE),
        ("W10 anomaly replay", ["Web: 0.13 m / 60°", "Twin: 0.13 m / 61°", "Both: abort"], GREEN),
        "Retrospective comparison (n = 1).",
    ),
    "fan-arrays.svg": hb_pair(
        "One target array, one lagged-force array",
        ("cmd_f[0..7]", ["Eight commanded forces", "Held until next command", "After saturation"], BLUE),
        ("fan[0..7]", ["Eight internal states", "Update every physics tick", "Noise applied after"], ORANGE),
        "Each fan tracks its own held target.",
    ),
    "allocation-flow.svg": hb_chain(
        "Wrench request to eight realized fan forces",
        [
            ("Allocate", ["F, T → 8"], BLUE),
            ("Count", ["Over-cap"], ORANGE),
            ("Saturate", ["Cliff"], RED),
            ("Hold", ["cmd_f"], GREEN),
            ("Realize", ["Lag+noise"], BLUE),
        ],
        "Shared allocation function is a critical dependency.",
    ),
    "mass-gravity.svg": hb_pair(
        "Doubling mass changes thrust accel, not gravity",
        ("Nominal: 3.216 kg", ["64.32 mN / 3.216 kg", "Thrust: 0.020 m/s²", "Gravity: 0.030 m/s²"], BLUE),
        ("Double: 6.432 kg", ["64.32 mN / 6.432 kg", "Thrust: 0.010 m/s²", "Gravity: 0.030 m/s²"], GREEN),
        "Independent stress multipliers.",
    ),
    "euler-order.svg": hb_pair(
        "Which velocity is used to update position?",
        ("Explicit Euler", ["p ← p + old v × h", "v ← v + a × h", "Lags for positive a"], ORANGE),
        ("Semi-implicit Euler", ["v ← v + a × h", "p ← p + new v × h", "Leads for positive a"], BLUE),
        "Same velocity update under constant a.",
    ),
    "euler-errors.svg": hb_bars(
        "Position lead over 20 seconds (a = 0.056 m/s²)",
        [
            ("2 ms physics step", 1.12, "1.12 mm", GREEN),
            ("100 ms step", 56.0, "56 mm", ORANGE),
            ("Lv3 radius (ref)", 100.0, "100 mm", BLUE),
        ],
        100.0,
        "Signed lead for positive constant acceleration.",
    ),
    "effective-mass.svg": hb_bars(
        "Effective contact mass vs physical mass (kg)",
        [
            ("Physical mass m", 3.216, "3.216 kg", BLUE),
            ("Contact m_eff", _me, f"{_me:.3f} kg", ORANGE),
        ],
        3.216,
        "Translation + spin reduce effective contact inertia.",
    ),
    "impulse-path.svg": hb_pair(
        "Size J = min(μJn, m_eff × slip), then apply to both states",
        ("Translation", ["Δv = J / full mass"], BLUE),
        ("Rotation", ["Δω = I⁻¹ × body angular impulse"], GREEN),
        "m_eff sizes J; real m and I update the state.",
    ),
    "impulse-caps.svg": hb_bars(
        "Friction example: smaller allowable impulse wins (N·s)",
        [
            ("μ × Jn", 0.03216, "0.03216", ORANGE),
            ("m_eff × slip", 0.1 * _me, "0.0954", BLUE),
            ("Chosen Jt", 0.03216, "0.03216", GREEN),
        ],
        0.11,
        "μ = 0.5, 0.02 m/s approach, 0.10 m/s slip.",
    ),
    "contact-threshold.svg": hb_pair(
        "A 0.75 rad/s change needs both limits to allow J",
        ("Normal impulse limit", ["Approach ≥ 0.06324 m/s", "At μ = 0.5, J ≈ 0.10170 N·s"], BLUE),
        ("Slip limit", ["Slip ≥ 0.1066 m/s", "0.10 m/s is insufficient"], ORANGE),
        "Mean-inertia approximation.",
    ),
    "geometry-tiers.svg": hb_chain(
        "Fast collision query decision",
        [
            ("Grid", ["4 cm"], GREEN),
            ("Cache", [">4 mm?"], ORANGE),
            ("Exact", ["Mesh"], BLUE),
            ("Plane", ["r − d"], RED),
        ],
        "Valid cache bypasses exact mesh query.",
    ),
    "disturbance-scale.svg": hb_bars(
        "Magnitude scale of disturbance forces (mN)",
        [
            ("Constant default", 2.0, "2 mN", BLUE),
            ("Web baseline norm", 11.886, "11.9 mN", ORANGE),
            ("6× constant", 12.0, "12 mN", GREEN),
            ("15× constant", 30.0, "30 mN", GREEN),
            ("Breaking-point test", 50.0, "50 mN", MUTED),
            ("Peak component", 141.8256, "141.8 mN", RED),
        ],
        150.0,
        "Norm and peak component are distinct statistics.",
    ),
    "gravity-modes.svg": hb_pair(
        "Historic synthetic vs recorded replay",
        ("Synthetic --gravity1d", ["Five idealized X pulses", "Regression mode"], ORANGE),
        ("Recorded --gravity", ["15 three-axis traces", "Flatten + wrap via --gstart"], BLUE),
        "Read the mode before interpreting the start parameter.",
    ),
    "constructor.svg": hb_trio(
        "Initialize state, disturbances and measurements",
        [
            ("Plant", ["Mass, I, DT", "8 fans + history"], BLUE),
            ("Disturbance", ["World F", "Body T"], ORANGE),
            ("Navigation", ["Bias + noise", "Delay history"], GREEN),
        ],
        "Verify copy semantics, clocks, RNG seed and startup.",
    ),
    "stress-knobs.svg": hb_trio(
        "Instructor fault panel: three physical stress knobs",
        [
            ("mass_k", ["Increase inertia", "Lower thrust accel"], BLUE),
            ("fan_k", ["Weaken jets", "Less force"], ORANGE),
            ("gravity_scale", ["Scale pulse", "More disturb."], RED),
        ],
        "nav_delay separately stresses the measurement channel.",
    ),
    "step-flow.svg": hb_quad(
        "The inner 2 ms integration sequence",
        [
            ("1. Fans & 2. Wrench", ["Lag + noise", "Sum & rotate force"], BLUE),
            ("3. Acceleration", ["Newton + Euler"], ORANGE),
            ("4. Integrate", ["v, p, ω, q"], ORANGE),
            ("5. Contacts & 6. Clock", ["Every 5th tick", "Store truth snapshot"], GREEN),
        ],
        "History records the updated physical state.",
    ),
    "contact-flow.svg": hb_chain(
        "Collision handler from query to logged result",
        [
            ("Gate", ["Coarse"], BLUE),
            ("Surface", ["Cache"], BLUE),
            ("Project", ["Depth"], ORANGE),
            ("Impulse", ["N+slip"], RED),
            ("Log", ["t,d,vn,ω"], GREEN),
        ],
        "Returns early when outside or separating.",
    ),
    "handover.svg": hb_pair(
        "dry_run switches between two control modes",
        ("Wrench mode", ["Physics owns time", "Plant integrates", "Judge sees nav"], BLUE),
        ("Kinematic mode", ["Shadow pose", "Zero v and ω", "Judge sees truth"], ORANGE),
        "Inspect state and clock continuity at handover.",
    ),
    "fidelity-ledger.svg": hb_pair(
        "Know the model boundary before trusting a result",
        ("Represented", ["6-DOF rigid body", "Fan lag, alloc, noise", "Delayed nav + replay + contact"], GREEN),
        ("Missing / approximate", ["Airflow, power, jitter", "Real JAXA dynamics", "Attitude bias / static mesh"], ORANGE),
        "Use the ledger to pick independent experiments.",
    ),
    "case-timeline.svg": hb_quad(
        "How the model evolved after web failures",
        [
            ("L1 → W6", ["Nominal calibration", "Web handbacks"], BLUE),
            ("P1 → S8/W13", ["Synthetic pulses", "Second controller"], ORANGE),
            ("v2.5 / v2.6", ["Paired recovery tests"], GREEN),
            ("W10 / S6", ["3-axis + contact replay"], RED),
        ],
        "Source project narrative.",
    ),
    "p1-improvement.svg": hb_bars(
        "Reported perfect runs, before and after pulse work",
        [
            ("Before", 3.0, "3 / 10", ORANGE),
            ("After", 10.0, "10 / 10", GREEN),
        ],
        10.0,
        "Small-sample offline experiment.",
    ),
    "paired-tests.svg": hb_pair(
        "Compare controllers under matched test inputs",
        ("Controller A", ["Same seed, course, phase", "Record score & failures"], BLUE),
        ("Controller B", ["Same exact flags", "Different policy"], GREEN),
        "Contact-on and --nocontact answer different questions.",
    ),
    "provenance.svg": hb_pair(
        "Reported results are not yet independently checked",
        ("W13 self-report", ["203.51 points", "0 / 937 failed solves", "Absorbed 92, 94 mN pulses"], BLUE),
        ("Independent cross-check", ["Align rosbag + clock", "/rosout + duty.csv", "Probe pending"], ORANGE),
        "W13 states Docker was stopped during analysis.",
    ),
}


TEXT_REPLS = [
    ("This is also the answer to Module 3.4's teaser.", "This is also the answer to Module 5.1's teaser."),
    ("use Module 3.6's geometry audit.", "use Module 5.3's geometry audit."),
    ("Module 3.4 showed why a constant disturbance", "Module 5.1 showed why a constant disturbance"),
    ("## 16. What's next — Module 3.6", "## 16. What's next — Module 5.3"),
    ("reworks the supplied Module 3.5 text", "reworks the supplied source lesson text"),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m35", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
