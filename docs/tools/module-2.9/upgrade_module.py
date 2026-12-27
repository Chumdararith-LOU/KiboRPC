#!/usr/bin/env python3
"""Upgrade Module 2.9 (Navigation) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "module-3.3"))

from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_arc, svg_bot, svg_box, svg_line, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)
from navigation_labs import hover, BV, BP, norm  # noqa: E402

DOCS = HERE.parents[1]
MD = DOCS / "source/part-02-robot-physics/module-2.9.md"
IMG = DOCS / "source/_static/images/module-3.3"


# ---------------------------------------------------------------------------
# 23 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def phantom_speed():
    body = "".join([
        f'<rect x="12" y="16" width="142" height="94" rx="6" fill="{SLATE}" fill-opacity="0.10" stroke="{MUTED}"/>',
        f'<rect x="14" y="88" width="138" height="10" rx="2" fill="{MUTED}"/>',
        svg_bot(83, 66, 0, 15),
        svg_txt(83, 32, "Docked (real)", 10.0, GREEN, 700, "middle"),
        svg_txt(83, 124, "True speed: 0 mm/s", 10.0, GREEN, 700, "middle"),
        svg_box(166, 16, 162, 94, "Nav reports", "(−5.6, −4.3, +0.24)", BLUE),
        svg_txt(247, 84, "|v| = 7.06 mm/s", 10.2, RED, 700, "middle"),
        svg_txt(247, 100, "Bias, not motion", 10.0, MUTED, 500, "middle"),
    ])
    return svg_wrap(136, "Stationary robot, nonzero measurement", body)


def three_errors():
    specs = [("Delay", BLUE), ("Bias", ORANGE), ("Noise", RED)]
    parts = []
    for i, (t, c) in enumerate(specs):
        x = 10 + i * 110
        cx = x + 50
        parts.append(f'<rect x="{x}" y="14" width="100" height="108" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>')
        parts.append(svg_txt(cx, 30, t, 10.5, c, 700, "middle"))
        parts.append(svg_line(x + 10, 68, x + 90, 68, MUTED, 1.1))
        parts.append(f'<circle cx="{cx+6}" cy="68" r="6" fill="{GREEN}"/>')
        if i == 0:
            parts.append(f'<circle cx="{cx-22}" cy="68" r="5.5" fill="{BLUE}" fill-opacity="0.3" stroke="{BLUE}"/>')
            parts.append(svg_line(cx - 14, 68, cx - 2, 68, BLUE, 1.8, arrow=True))
            parts.append(svg_txt(cx, 106, "Advance old", 10.0, BLUE, 600, "middle"))
        elif i == 1:
            parts.append(f'<circle cx="{cx-16}" cy="54" r="5.5" fill="{ORANGE}" fill-opacity="0.3" stroke="{ORANGE}"/>')
            parts.append(svg_line(cx - 11, 58, cx, 64, ORANGE, 1.8, arrow=True))
            parts.append(svg_txt(cx, 106, "Est. offset", 10.0, ORANGE, 600, "middle"))
        else:
            for dx, dy in [(-16, 10), (14, 14), (16, -12), (-10, -14), (2, 7)]:
                parts.append(f'<circle cx="{cx+6+dx}" cy="{68+dy}" r="2.8" fill="{RED}" fill-opacity="0.75"/>')
            parts.append(svg_txt(cx, 106, "Average", 10.0, RED, 600, "middle"))
    parts.append(svg_txt(170, 140, "Green = truth. Each error needs a different fix.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(150, "Different errors need different treatments", "".join(parts))


def delay_distance():
    body = "".join([
        svg_bot(62, 50, 0, 15),
        svg_bot(278, 50, 0, 15),
        svg_line(84, 50, 256, 50, ORANGE, 2.4, arrow=True),
        svg_txt(170, 38, "25 mm", 10.8, ORANGE, 700, "middle"),
        svg_txt(62, 82, "Reported", 10.0, MUTED, 600, "middle"),
        svg_txt(278, 82, "Current", 10.0, BLUE, 600, "middle"),
        svg_txt(170, 102, "0.25 m/s × 0.1 s = 0.025 m (25.17 mm w/ accel).", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(114, "At cruise, 0.1 s of delay means 2.5 cm", body)


def history_buffer():
    x0, x1 = 22.0, 318.0
    xs = x0 + (x1 - x0) * (50.0 / 150.0)
    parts = [
        f'<rect x="{x0}" y="22" width="{xs-x0:.1f}" height="24" rx="3" fill="{ORANGE}" fill-opacity="0.24" stroke="{ORANGE}"/>',
        svg_txt((x0 + xs) / 2, 38, "50 ms slack", 10.0, ORANGE, 700, "middle"),
        f'<rect x="{xs}" y="22" width="{x1-xs:.1f}" height="24" rx="3" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}"/>',
        svg_txt((xs + x1) / 2, 38, "100 ms delay", 10.0, BLUE, 700, "middle"),
        svg_line(x0, 62, x1, 62, MUTED, 1.5, arrow=True),
        svg_line(x0, 50, x0, 72, MUTED, 1.5),
        svg_line(xs, 48, xs, 74, BLUE, 2.0),
        svg_line(x1, 50, x1, 72, MUTED, 1.5),
        svg_txt(x0, 88, "t−150 ms", 10.0, MUTED, 600, "start"),
        svg_txt(xs, 88, "t−100 ms", 10.0, BLUE, 700, "middle"),
        svg_txt(x1, 88, "t now", 10.0, "currentColor", 700, "end"),
        svg_txt(170, 108, "75 intervals of 2 ms (up to 76 records).", 10.0, "currentColor", 500, "middle"),
    ]
    return svg_wrap(118, "Keep a rolling history, then look back 100 ms", "".join(parts))


def publication_age():
    body = "".join([
        svg_line(22, 62, 318, 62, MUTED, 1.5, arrow=True),
        svg_line(40, 38, 224, 38, BLUE, 2.4, arrow=True),
        svg_txt(132, 28, "100 ms modeled age", 10.0, BLUE, 700, "middle"),
        svg_line(228, 38, 304, 38, ORANGE, 2.4, arrow=True),
        svg_txt(268, 28, "Reuse age", 10.0, ORANGE, 700, "middle"),
        f'<circle cx="40" cy="62" r="4" fill="{BLUE}"/>',
        f'<circle cx="226" cy="62" r="4" fill="{GREEN}"/>',
        f'<circle cx="304" cy="62" r="4" fill="{ORANGE}"/>',
        svg_txt(40, 78, "Pose t", 10.0, BLUE, 600, "middle"),
        svg_txt(226, 78, "Arrival", 10.0, GREEN, 600, "middle"),
        svg_txt(304, 78, "Use", 10.0, ORANGE, 600, "middle"),
        svg_txt(170, 100, "Extra 50 ms at 0.25 m/s ≈ 12.5 mm.", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(112, "A message can be reused before the next arrival", body)


def sample_mean():
    vals = [-5.0, -6.2, -5.5, -4.8, -6.5]
    x0, x1 = 36.0, 304.0
    Y = lambda v: 64 - (v + 5.6) * 26.0
    parts = [
        f'<rect x="20" y="18" width="300" height="90" rx="5" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_line(24, Y(-5.6), 316, Y(-5.6), GREEN, 1.8, dash=True),
        svg_txt(312, Y(-5.6) - 6, "Mean −5.6", 10.0, GREEN, 700, "end"),
    ]
    for i, v in enumerate(vals):
        xx = x0 + i * (x1 - x0) / 4.0
        parts.append(f'<circle cx="{xx:.1f}" cy="{Y(v):.1f}" r="4.5" fill="{BLUE}"/>')
        parts.append(svg_txt(xx, Y(v) - 8, f"{v:g}", 10.0, BLUE, 700, "middle"))
        parts.append(svg_txt(xx, 100, f"S{i+1}", 10.0, MUTED, 600, "middle"))
    parts.append(svg_txt(170, 126, "Five noisy samples around fixed bias (mm/s).", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(136, "Five noisy samples around a fixed bias", "".join(parts))


def averaging_curve():
    return svg_plot(
        "Independent sample mean gets more precise",
        [("Per-axis SE", [(n, 1.5 / math.sqrt(n)) for n in range(1, 201, 5)] + [(200, 1.5 / math.sqrt(200))], BLUE)],
        xmax=200.0,
        ymax=1.5,
        xticks=[0, 50, 100, 150, 200],
        yticks=[0, 0.3, 0.6, 0.9, 1.2, 1.5],
        xlab="Samples N",
        ylab="SE (mm/s)",
        markers=[(10, 1.5 / math.sqrt(10), ORANGE), (100, 0.15, GREEN), (200, 1.5 / math.sqrt(200), GREEN)],
    )


def calibration_queue():
    body = "".join([
        f'<rect x="16" y="22" width="150" height="36" rx="5" fill="{SLATE}" fill-opacity="0.14" stroke="{MUTED}"/>',
        svg_txt(91, 44, "Older (keep ≤200)", 10.0, "currentColor", 600, "middle"),
        f'<rect x="174" y="22" width="150" height="36" rx="5" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_txt(249, 44, "Latest up to 100", 10.0, BLUE, 700, "middle"),
        svg_line(249, 58, 249, 78, BLUE, 1.8, arrow=True),
        svg_box(174, 80, 150, 34, "Learn if N ≥ 10", "", GREEN),
        svg_txt(91, 98, "Drop oldest >200", 10.0, MUTED, 600, "middle"),
        svg_txt(170, 130, "At 20 Hz, 100 samples span 4.95 s.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(140, "Keep 200 samples; learn from latest at most 100", body)


def frame_bias():
    body = "".join([
        f'<rect x="10" y="14" width="152" height="106" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="178" y="14" width="152" height="106" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_bot(66, 68, 0, 13),
        svg_line(66, 68, 128, 68, RED, 2.3, arrow=True),
        svg_line(66, 68, 66, 26, BLUE, 1.6, arrow=True),
        svg_txt(130, 82, "+Xb", 10.0, RED, 700, "end"),
        svg_txt(86, 108, "Yaw 0°: +X body", 10.0, RED, 700, "middle"),
        svg_bot(234, 68, -90, 13),
        svg_line(234, 68, 296, 68, RED, 2.3, arrow=True),
        svg_line(234, 68, 234, 26, BLUE, 1.6, arrow=True),
        svg_txt(296, 82, "−Yb", 10.0, RED, 700, "end"),
        svg_txt(254, 108, "Yaw +90°: −Y body", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(130, "A world-fixed bias changes body components on yaw", body)


def pass_through():
    body = "".join([
        f'<circle cx="152" cy="58" r="36" fill="{GREEN}" fill-opacity="0.14" stroke="{GREEN}" stroke-width="1.4"/>',
        f'<circle cx="152" cy="58" r="2.8" fill="{GREEN}"/>',
        svg_line(22, 58, 314, 58, BLUE, 1.6, arrow=True, dash=True),
        svg_bot(152, 58, 0, 11),
        svg_bot(212, 58, 0, 11),
        svg_line(164, 38, 200, 38, ORANGE, 2.0, arrow=True),
        svg_txt(182, 28, "20 mm / 1 s", 10.0, ORANGE, 700, "middle"),
        svg_txt(152, 108, "Checkpoint centre", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(120, "Passing the checkpoint is not being still", body)


def pose_difference():
    body = "".join([
        svg_line(22, 30, 318, 30, MUTED, 1.3, arrow=True),
        f'<circle cx="96" cy="30" r="4.5" fill="{GREEN}"/>',
        f'<circle cx="240" cy="30" r="4.5" fill="{GREEN}"/>',
        svg_txt(96, 18, "True 100", 10.0, GREEN, 700, "middle"),
        svg_txt(240, 18, "True 110", 10.0, GREEN, 700, "middle"),
        svg_line(22, 68, 318, 68, MUTED, 1.3, arrow=True),
        f'<circle cx="72" cy="68" r="4.5" fill="{BLUE}"/>',
        f'<circle cx="216" cy="68" r="4.5" fill="{BLUE}"/>',
        svg_txt(72, 56, "97.9", 10.0, BLUE, 700, "middle"),
        svg_txt(216, 56, "107.9", 10.0, BLUE, 700, "middle"),
        svg_line(78, 86, 210, 86, ORANGE, 2.0, arrow=True),
        svg_txt(144, 104, "Diff = 10 mm (bias −2.1 cancels)", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(116, "Constant position bias cancels in a difference", body)


def window_noise():
    dts = [i / 1000 for i in range(40, 501, 10)]
    return svg_plot(
        "Shorter pose windows amplify measurement noise",
        [
            ("Per-axis SD", [(d, math.sqrt(2) * 0.85 / d) for d in dts], BLUE),
            ("30 mm/s limit", [(0, 30), (0.5, 30)], RED),
        ],
        xmax=0.5,
        ymax=35.0,
        xticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5],
        yticks=[0, 10, 20, 30],
        xlab="Window Δ (s)",
        ylab="SD (mm/s)",
        markers=[(0.05, 24.0416, ORANGE), (0.1, 12.0208, ORANGE), (0.5, 2.4042, GREEN)],
    )


def component_vs_norm():
    body = "".join([
        f'<rect x="10" y="14" width="152" height="96" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="178" y="14" width="152" height="96" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_line(22, 82, 150, 82, MUTED, 1.1),
        svg_line(86, 30, 86, 86, MUTED, 1.0),
        f'<path d="M24 81 Q56 80 68 58 Q86 24 104 58 Q116 80 148 81" fill="none" stroke="{BLUE}" stroke-width="2.0"/>',
        svg_txt(86, 100, "Signed: mean 0", 10.0, BLUE, 700, "middle"),
        svg_line(190, 82, 318, 82, MUTED, 1.1),
        svg_line(198, 30, 198, 86, MUTED, 1.0),
        f'<path d="M198 81 Q208 79 224 52 Q242 26 260 56 Q284 80 316 81" fill="none" stroke="{GREEN}" stroke-width="2.0"/>',
        svg_txt(254, 100, "Speed: mean > 0", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(120, "Signed components cancel; speeds remain nonnegative", body)


def predictor_timeline():
    body = "".join([
        f'<rect x="24" y="24" width="112" height="24" rx="4" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}"/>',
        svg_txt(80, 40, "a₁ = +34, 40ms", 10.0, BLUE, 700, "middle"),
        f'<rect x="136" y="24" width="176" height="24" rx="4" fill="{ORANGE}" fill-opacity="0.22" stroke="{ORANGE}"/>',
        svg_txt(224, 40, "a₂ = −20, 60ms", 10.0, ORANGE, 700, "middle"),
        svg_line(18, 62, 322, 62, MUTED, 1.5, arrow=True),
        f'<circle cx="24" cy="62" r="4" fill="{BLUE}"/>',
        f'<circle cx="136" cy="62" r="4" fill="{ORANGE}"/>',
        f'<circle cx="312" cy="62" r="4" fill="{GREEN}"/>',
        svg_txt(24, 78, "0.900", 10.0, BLUE, 600, "middle"),
        svg_txt(136, 78, "0.940", 10.0, ORANGE, 600, "middle"),
        svg_txt(312, 78, "1.000 s", 10.0, GREEN, 700, "end"),
        svg_txt(170, 98, "Replay 100 ms total across two segments.", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(110, "Advance delayed state using recorded commands", body)


def interval_clipping():
    body = "".join([
        f'<rect x="18" y="20" width="150" height="24" rx="4" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}"/>',
        svg_txt(93, 36, "Command 1 active", 10.0, BLUE, 600, "middle"),
        f'<rect x="168" y="20" width="154" height="24" rx="4" fill="{ORANGE}" fill-opacity="0.16" stroke="{ORANGE}"/>',
        svg_txt(245, 36, "Command 2 active", 10.0, ORANGE, 600, "middle"),
        f'<rect x="86" y="54" width="82" height="24" rx="4" fill="{BLUE}" fill-opacity="0.45"/>',
        svg_txt(127, 70, "Part C1", 10.0, "#fff", 700, "middle"),
        f'<rect x="168" y="54" width="122" height="24" rx="4" fill="{ORANGE}" fill-opacity="0.45"/>',
        svg_txt(229, 70, "Part C2", 10.0, "#fff", 700, "middle"),
        svg_line(86, 12, 86, 90, GREEN, 1.8, dash=True),
        svg_line(290, 12, 290, 90, GREEN, 1.8, dash=True),
        svg_txt(86, 102, "t_nav", 10.0, GREEN, 700, "middle"),
        svg_txt(290, 102, "now", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(114, "Integrate only the intersection with the replay window", body)


def quaternion_update():
    body = "".join([
        svg_bot(62, 58, 0, 15),
        svg_line(78, 58, 118, 58, BLUE, 2.2, arrow=True),
        svg_arc(62, 58, 28, 0, 62, ORANGE),
        svg_txt(62, 90, "Old q", 10.0, BLUE, 700, "middle"),
        svg_line(130, 58, 210, 58, ORANGE, 2.4, arrow=True),
        svg_txt(170, 44, "q ⊗ Δq_body", 10.0, ORANGE, 700, "middle"),
        svg_bot(264, 58, -62, 15),
        svg_line(272, 42, 290, 16, BLUE, 2.2, arrow=True),
        svg_txt(264, 90, "Norm. new q", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(104, "Body-frame rotation increment goes on the right", body)


def fan_lag():
    return svg_plot(
        "A first-order fan cannot jump to target immediately",
        [
            ("Ideal a", [(0, 0.034), (0.1, 0.034)], BLUE),
            ("Lagged step", [(t / 1000, 0.034 * (1 - math.exp(-t / 10))) for t in range(0, 101, 4)], ORANGE),
        ],
        xmax=0.1,
        ymax=0.04,
        xticks=[0, 0.025, 0.05, 0.075, 0.1],
        yticks=[0, 0.01, 0.02, 0.03, 0.04],
        xlab="Elapsed (s)",
        ylab="Accel. (m/s²)",
    )


def pd_balance():
    body = "".join([
        svg_line(22, 62, 318, 62, MUTED, 1.4, arrow=True),
        f'<circle cx="222" cy="62" r="4.5" fill="{GREEN}"/>',
        svg_bot(116, 62, 0, 14),
        svg_line(116, 36, 52, 36, RED, 2.4, arrow=True),
        svg_txt(80, 26, "−kd b", 10.0, RED, 700, "middle"),
        svg_line(116, 36, 180, 36, GREEN, 2.4, arrow=True),
        svg_txt(154, 26, "kp e", 10.0, GREEN, 700, "middle"),
        svg_line(124, 86, 214, 86, ORANGE, 1.8, arrow=True),
        svg_txt(169, 102, "10.60 mm", 10.0, ORANGE, 700, "middle"),
        svg_txt(222, 82, "Target", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(114, "At equilibrium the position term balances the bias", body)


_p = hover()
_p0 = hover(norm(BV))


def pd_response():
    return svg_plot(
        "PD hover: displacement magnitude after start",
        [
            ("Uncalibrated", [(t, abs(x)) for t, x, v in _p[::4]], RED),
            ("Calibrated", [(t, abs(x)) for t, x, v in _p0[::4]], GREEN),
        ],
        xmax=10.0,
        ymax=12.0,
        xticks=[0, 2, 4, 6, 8, 10],
        yticks=[0, 3, 6, 9, 12],
        xlab="Time (s)",
        ylab="Offset (mm)",
    )


def integral_cost():
    return svg_plot(
        "Illustrative integral correction at fixed error",
        [
            ("Fixed ramp", [(0, 0), (3.6, 0.0152593), (4.7, 0.0199219)], BLUE),
            ("Needed", [(0, 0.0152593), (4.7, 0.0152593)], ORANGE),
            ("Cap", [(0, 0.02), (4.7, 0.02)], RED),
        ],
        xmax=4.7,
        ymax=0.025,
        xticks=[0, 1, 2, 3, 3.6, 4.7],
        yticks=[0, 0.005, 0.01, 0.015, 0.02, 0.025],
        xlab="Time (s)",
        ylab="Accel. (m/s²)",
    )


def judge_boundary():
    body = "".join([
        f'<rect x="22" y="42" width="234" height="30" rx="4" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}"/>',
        svg_line(256, 28, 256, 84, RED, 2.0, dash=True),
        svg_txt(256, 22, "50 mm limit", 10.0, RED, 700, "middle"),
        f'<circle cx="22" cy="57" r="4" fill="{GREEN}"/>',
        svg_txt(22, 86, "Target", 10.0, GREEN, 700, "start"),
        f'<circle cx="244" cy="57" r="4.5" fill="{BLUE}"/>',
        f'<circle cx="272" cy="57" r="4.5" fill="{RED}"/>',
        svg_txt(206, 36, "True 49", 10.0, BLUE, 700, "middle"),
        svg_txt(292, 90, "Rep. 51.8", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(104, "A small reported offset can change a threshold result", body)


def e5_glide():
    body = "".join([
        f'<circle cx="276" cy="54" r="28" fill="{GREEN}" fill-opacity="0.16" stroke="{GREEN}" stroke-width="1.4"/>',
        f'<circle cx="276" cy="54" r="3" fill="{GREEN}"/>',
        svg_bot(58, 54, 0, 14),
        svg_line(78, 54, 240, 54, ORANGE, 2.2, arrow=True, dash=True),
        svg_txt(160, 38, "Last 20 mm @ ~20 mm/s", 10.0, ORANGE, 700, "middle"),
        svg_txt(160, 78, "≈ 1 s constant glide", 10.0, BLUE, 600, "middle"),
        svg_txt(276, 96, "CP2", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(108, "E5 CP2: actual movement is not calibration bias", body)


def lab_pd():
    eq = 1.5 * norm(BV)
    return svg_plot(
        "Lab E: displacement magnitude & equilibrium",
        [
            ("No cal.", [(t, abs(x)) for t, x, v in _p[::4]], RED),
            ("Exact sub.", [(t, abs(x)) for t, x, v in _p0[::4]], GREEN),
            ("PD eq.", [(0, eq), (10, eq)], ORANGE),
        ],
        xmax=10.0,
        ymax=12.0,
        xticks=[0, 2, 4, 6, 8, 10],
        yticks=[0, 3, 6, 9, 12],
        xlab="Time (s)",
        ylab="Offset (mm)",
    )


SVGS = {
    "phantom-speed.svg": phantom_speed,
    "three-errors.svg": three_errors,
    "delay-distance.svg": delay_distance,
    "history-buffer.svg": history_buffer,
    "publication-age.svg": publication_age,
    "sample-mean.svg": sample_mean,
    "averaging-curve.svg": averaging_curve,
    "calibration-queue.svg": calibration_queue,
    "frame-bias.svg": frame_bias,
    "pass-through.svg": pass_through,
    "pose-difference.svg": pose_difference,
    "window-noise.svg": window_noise,
    "component-vs-norm.svg": component_vs_norm,
    "predictor-timeline.svg": predictor_timeline,
    "interval-clipping.svg": interval_clipping,
    "quaternion-update.svg": quaternion_update,
    "fan-lag.svg": fan_lag,
    "pd-balance.svg": pd_balance,
    "pd-response.svg": pd_response,
    "integral-cost.svg": integral_cost,
    "judge-boundary.svg": judge_boundary,
    "e5-glide.svg": e5_glide,
    "lab-pd.svg": lab_pd,
}


# ---------------------------------------------------------------------------
# 20 native .hb-* HTML cards
# ---------------------------------------------------------------------------

CARDS = {
    "nav-message.svg": hb_quad(
        "One navigation message carries four quantities",
        [
            ("Position p", ["World X, Y, Z · metres"], BLUE),
            ("Attitude q", ["Quaternion · body → world"], ORANGE),
            ("Linear vel. v", ["World X, Y, Z · m/s"], GREEN),
            ("Angular vel. ω", ["Body X, Y, Z · rad/s"], RED),
        ],
        "Frame convention follows the supplied project snapshot.",
    ),
    "feedback-loop.svg": hb_chain(
        "The information returns to the controller",
        [
            ("Navigation", ["Pose + twist"], BLUE),
            ("Controller", ["Predict + fix"], GREEN),
            ("Fan pipe", ["Motion"], ORANGE),
            ("Physics", ["New state"], RED),
        ],
        "New state becomes the next navigation observation.",
    ),
    "error-model.svg": hb_chain(
        "How a reported position or velocity is built",
        [
            ("Past state", ["t − 0.1 s"], BLUE),
            ("Add bias", ["Fixed vec."], ORANGE),
            ("Add noise", ["Random"], RED),
            ("Nav msg", ["Reported"], GREEN),
        ],
        "Quaternion: delayed, without modeled random attitude error.",
    ),
    "bias-vectors.svg": hb_pair(
        "Bias components and lengths",
        ("Velocity bias (mm/s)", ["X = −5.60, Y = −4.30, Z = +0.24", "Length = 7.0645 mm/s"], BLUE),
        ("Position bias (mm)", ["X = −2.10, Y = −1.80, Z = −0.07", "Length = 2.7667 mm"], ORANGE),
        "Length = square root of sum of squared components.",
    ),
    "delay-margins.svg": hb_bars(
        "Motion over 100 ms vs internal margins",
        [
            ("Position (50 mm)", 50.34, "50.34%", BLUE),
            ("Attitude (6°)", 47.75, "47.75%", ORANGE),
        ],
        100.0,
        "Full bar = 100% of each internal tolerance.",
    ),
    "identifiability.svg": hb_trio(
        "Three possibilities produce the same +3 mm/s reading",
        [
            ("Moving", ["True: +3", "Bias: 0", "Read: +3"], BLUE),
            ("Moving diff.", ["True: +8", "Bias: −5", "Read: +3"], ORANGE),
            ("Stationary", ["True: 0", "Bias: +3", "Read: +3"], GREEN),
        ],
        "Known stationary truth separates the two unknowns.",
    ),
    "dock-calibration.svg": hb_chain(
        "The dock gives a known stationary reference",
        [
            ("Docked", ["True v = 0"], GREEN),
            ("Read v", ["Bias+noise"], BLUE),
            ("Average", ["Est. bias"], ORANGE),
            ("Subtract", ["Fixed v"], GREEN),
        ],
        "Robot must actually be stationary during sampling.",
    ),
    "stillness-paths.svg": hb_pair(
        "Two measurements of slow motion",
        ("Fan path", ["Bias-subtracted velocity norm", "Linear < 10 mm/s", "Angular < 0.02 rad/s"], BLUE),
        ("JAXA path", ["Reported pose diff / dt", "Linear < 30 mm/s", "Angle/dt threshold (unspecified)"], GREEN),
        "JAXA angular limit numeric value is not supplied.",
    ),
    "replay-segments.svg": hb_table(
        "Compute each segment using its own acceleration",
        ["Segment", "Duration", "End p (mm)", "End v (mm/s)"],
        [
            ["Initial", "0 ms", "0", "250"],
            ["a₁ = +34", "40 ms", "10.0272", "251.36"],
            ["a₂ = −20", "60 ms", "25.0728", "250.16"],
        ],
        "Acceleration in mm/s²; position relative to start.",
    ),
    "command-history.svg": hb_chain(
        "Remember feasible commands, not wishful requests",
        [
            ("PD req", ["Desired"], BLUE),
            ("Limiter", ["Feasible"], ORANGE),
            ("Model", ["a, α"], GREEN),
            ("cmd_hist", ["t, a, α"], BLUE),
        ],
        "Command-derived acceleration is not measured realized acceleration.",
    ),
    "correction-order.svg": hb_chain(
        "Calibration precedes time extrapolation",
        [
            ("Delayed", ["p,v,q,ω"], BLUE),
            ("Sub. bias", ["v − b̂"], ORANGE),
            ("Replay", ["History"], GREEN),
            ("Control", ["Est. now"], BLUE),
        ],
        "Velocity calibration does not automatically remove position bias.",
    ),
    "residual-scale.svg": hb_bars(
        "Example displacement scales (mm)",
        [
            ("Motion corrected", 25.17, "25.17", BLUE),
            ("Pulse residual", 0.21766, "0.218", RED),
            ("Fan lag residual", 0.03060, "0.031", ORANGE),
        ],
        25.17,
        "Linear scale; lag/pulse values are illustrative, not worst-case bounds.",
    ),
    "phantom-force.svg": hb_bars(
        "Sensor bias becomes a force command (mN)",
        [
            ("Baseline disturbance", 7.0, "7 mN", GREEN),
            ("Phantom command", 49.07, "49 mN", RED),
        ],
        55.0,
        "m × kd × |bv|; unwanted force points opposite bias.",
    ),
    "judge-branches.svg": hb_pair(
        "Same topic, two different jobs",
        ("Controller", ["Correct velocity; predict", "Choose safe commands"], GREEN),
        ("Scorer / judge", ["Use reported p and q", "Evaluate applicable rules"], ORANGE),
        "Same navigation message does not guarantee identical timing or verdicts.",
    ),
    "staleness-timeline.svg": hb_trio(
        "Three receipt-age gates serve different layers",
        [
            ("0.5 s — fan path", ["Missing / stale → FanAbort"], RED),
            ("1.0 s — template", ["Pose helper returns None"], ORANGE),
            ("10 s — stock guard", ["INVALID_NAV (source E2)"], BLUE),
        ],
        "Separate policies; not a safety guarantee up to each timeout.",
    ),
    "stale-distance.svg": hb_bars(
        "At cruise (0.25 m/s), 0.5 s of missing receipts matters",
        [
            ("Internal margin", 50.0, "50 mm", GREEN),
            ("Lv3 radius ex.", 100.0, "100 mm", BLUE),
            ("0.5 s travel", 125.0, "125 mm", RED),
        ],
        125.0,
        "Last pose may already be older when received.",
    ),
    "code-chain.svg": hb_chain(
        "Trace the source observation and correction chain",
        [
            ("ib2sim", ["Delay+bias"], BLUE),
            ("Callback", ["Dock samp."], GREEN),
            ("fanmode", ["Freshness"], ORANGE),
            ("fanctl", ["Sub.+pred."], BLUE),
        ],
        "dry_run also stores reported pose for judge-style assessment.",
    ),
    "l1-comparison.svg": hb_table(
        "L1 learned bias: source observations (mm/s)",
        ["Sample", "X (mm/s)", "Y (mm/s)", "Z (mm/s)"],
        [
            ["Nominal", "−5.6", "−4.3", "+0.24"],
            ["L1 run 1", "−7.6", "−4.6", "+1.1"],
            ["L1 run 2", "−5.5", "−3.9", "−1.4"],
        ],
        "Reported in the supplied lesson; not independently reproduced.",
    ),
    "takeaways.svg": hb_trio(
        "Choose a different remedy for each error",
        [
            ("Delay", ["Old data", "Replay to now"], BLUE),
            ("Bias", ["Fixed offset", "Calibrate"], ORANGE),
            ("Noise", ["Random jitter", "Average / filter"], GREEN),
        ],
        "Estimated current state is still not ground truth.",
    ),
    "clock-teaser.svg": hb_bars(
        "One second and 30 Hz: which clocks? (samples)",
        [
            ("Wall hold, sim-rate", 10.8, "10.8", BLUE),
            ("Sim hold, sim-rate", 30.0, "30", GREEN),
            ("Sim hold, wall-rate", 30.0 / 0.36, "83.3", ORANGE),
        ],
        85.0,
        "RTF = 0.36; nominal intervals, not observed judge counts.",
    ),
}


TEXT_REPLS = [
    ("comparison from Module 3.2: at comparison frequency", "comparison from Module 2.8: at comparison frequency"),
    ("## 19. Next: Module 3.4 — web versus local", "## 19. Next: Part 3 — Control Systems (and Module 5.1 — Web vs. Local)"),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m33", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
