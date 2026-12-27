#!/usr/bin/env python3
"""Upgrade Module 2.6 (Rigid-Body Dynamics) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_arc, svg_bot, svg_box, svg_line, svg_mark, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = Path(__file__).resolve().parents[2]
MD = DOCS / "source/part-02-robot-physics/module-2.6.md"
IMG = DOCS / "source/_static/images/module-2.6"


def _axis_dot(x: float, y: float, col: str = BLUE, r: float = 6.0) -> str:
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#fff" stroke="{col}" stroke-width="1.5"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{col}"/>'
    )


def _axis_cross(x: float, y: float, col: str = ORANGE, r: float = 6.0) -> str:
    d = r * 0.52
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#fff" stroke="{col}" stroke-width="1.5"/>'
        f'<path d="M{x-d:.1f} {y-d:.1f} L{x+d:.1f} {y+d:.1f} M{x-d:.1f} {y+d:.1f} L{x+d:.1f} {y-d:.1f}" stroke="{col}" stroke-width="1.5"/>'
    )


# ---------------------------------------------------------------------------
# 17 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def coast():
    body = "".join([
        svg_bot(42, 42, 0, 12),
        svg_line(58, 42, 114, 42, BLUE, 2.2, arrow=True),
        svg_txt(86, 28, "Velocity", 10.0, BLUE, 700, "middle"),
        svg_line(126, 42, 168, 42, MUTED, 1.4, arrow=True, dash=True),
        svg_txt(147, 32, "Later", 10.0, MUTED, 600, "middle"),
        svg_bot(192, 42, 0, 12),
        svg_line(208, 42, 274, 42, BLUE, 2.2, arrow=True),
        svg_txt(242, 28, "Still moving", 10.0, BLUE, 700, "middle"),
        svg_box(12, 74, 152, 50, "Coast (F = 0)", "v stays unchanged", BLUE),
        svg_box(176, 74, 152, 50, "Brake (opposing F)", "v decreases", ORANGE),
        svg_txt(170, 142, "Assumes negligible drag and no disturbance.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(152, "Zero command does not mean zero velocity", body)


def frame_force():
    body = "".join([
        f'<rect x="10" y="12" width="152" height="114" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="178" y="12" width="152" height="114" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        # Left: yaw 0
        svg_bot(62, 76, 0, 13),
        svg_line(62, 76, 132, 76, BLUE, 2.3, arrow=True),
        svg_line(62, 76, 62, 28, MUTED, 1.3, arrow=True),
        svg_txt(136, 90, "+Xw", 10.0, MUTED, 600, "end"),
        svg_txt(68, 34, "+Yw", 10.0, MUTED, 600),
        svg_txt(86, 114, "Yaw 0°: → world X", 10.0, BLUE, 700, "middle"),
        # Right: yaw 90
        svg_bot(234, 82, -90, 13),
        svg_line(234, 82, 234, 24, BLUE, 2.3, arrow=True),
        svg_line(234, 82, 304, 82, MUTED, 1.3, arrow=True),
        svg_txt(308, 96, "+Xw", 10.0, MUTED, 600, "end"),
        svg_txt(242, 32, "+Yw", 10.0, MUTED, 600),
        svg_txt(254, 114, "Yaw 90°: → world Y", 10.0, BLUE, 700, "middle"),
        svg_txt(170, 144, "Nose direction and velocity need not align.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(154, "Same body thrust, different world direction", body)


def newton_motion():
    pts = [(i / 20, 1000 * 0.5 * 0.05 / 3.216 * (i / 20) ** 2) for i in range(41)]
    return svg_plot(
        "Constant thrust from rest: displacement grows as t²",
        [("Position (mm)", pts, BLUE)],
        xmax=2.0,
        ymax=35.0,
        xticks=[0, 0.5, 1.0, 1.5, 2.0],
        yticks=[0, 10, 20, 30],
        xlab="Time (s)",
        ylab="Position (mm)",
        markers=[(1.0, 7.774, GREEN), (2.0, 31.095, ORANGE)],
    )


def rotating_frame():
    body = "".join([
        f'<rect x="10" y="12" width="152" height="118" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="178" y="12" width="152" height="118" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        # Left: body before
        svg_line(72, 86, 126, 86, MUTED, 1.6, arrow=True),
        svg_line(72, 86, 72, 32, MUTED, 1.6, arrow=True),
        svg_line(72, 86, 72, 24, GREEN, 2.3, arrow=True),
        svg_txt(128, 99, "+Xb", 10.0, MUTED, 700, "middle"),
        svg_txt(62, 42, "+Yb", 10.0, MUTED, 700, "end"),
        svg_txt(80, 28, "L", 10.2, GREEN, 700),
        svg_txt(86, 118, "Body before", 10.0, MUTED, 700, "middle"),
        # Right: rotated 45 deg
        svg_line(248, 86, 286, 48, BLUE, 1.7, arrow=True),
        svg_line(248, 86, 210, 48, BLUE, 1.7, arrow=True),
        svg_line(248, 86, 248, 24, GREEN, 2.3, arrow=True),
        svg_txt(292, 54, "+Xb", 10.0, BLUE, 700),
        svg_txt(206, 54, "+Yb", 10.0, BLUE, 700, "end"),
        svg_txt(256, 28, "L", 10.2, GREEN, 700),
        svg_txt(254, 118, "Body +45°", 10.0, BLUE, 700, "middle"),
        svg_txt(170, 148, "World L stays fixed; body components change.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(158, "World arrow fixed; body components change", body)


def gyro_example():
    body = "".join([
        svg_bot(62, 78, -12, 14),
        svg_line(62, 78, 126, 78, BLUE, 2.2, arrow=True),
        svg_line(62, 78, 62, 26, GREEN, 2.2, arrow=True),
        _axis_cross(62, 78, ORANGE, 6.5),
        svg_txt(126, 94, "ωx = 0.5", 10.0, BLUE, 700, "end"),
        svg_txt(70, 32, "ωz = 0.3", 10.0, GREEN, 700),
        svg_txt(76, 118, "+Y gyro; −Y accel.", 10.0, ORANGE, 700, "middle"),
        svg_box(156, 16, 174, 112, "Calculate Y", "gyroY = +0.085155 mN·m", ORANGE),
        svg_txt(243, 88, "αY = −0.006084 rad/s²", 10.0, RED, 600, "middle"),
        svg_txt(243, 104, "Cancel: +0.085155 mN·m", 10.0, GREEN, 700, "middle"),
        svg_txt(243, 118, "Iω = (.0068, 0, .0039)", 10.0, "currentColor", 500, "middle"),
        svg_txt(170, 146, "XZ view: X right, Z up, +Y into page.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(156, "Two-axis spin creates a third-axis acceleration", body)


def racket_axes():
    body = "".join([
        f'<rect x="64" y="88" width="18" height="44" rx="3" fill="{SLATE}"/>',
        f'<ellipse cx="73" cy="54" rx="34" ry="29" fill="{BLUE}" fill-opacity="0.12" stroke="{BLUE}" stroke-width="3.2"/>',
        svg_line(73, 102, 73, 14, GREEN, 2.0, arrow=True),
        svg_line(26, 54, 120, 54, RED, 2.0, arrow=True),
        _axis_dot(73, 54, BLUE, 6.0),
        svg_txt(80, 20, "Length (min)", 10.0, GREEN, 700),
        svg_txt(124, 58, "Width", 10.0, RED, 700),
        svg_box(164, 18, 166, 112, "Middle axis unstable", "Length: min inertia", RED),
        svg_txt(247, 88, "Width: intermediate", 10.0, RED, 700, "middle"),
        svg_txt(247, 104, "Face normal: max", 10.0, BLUE, 600, "middle"),
        svg_txt(247, 120, "Middle spin flips!", 10.0, ORANGE, 600, "middle"),
    ])
    return svg_wrap(144, "Why the middle inertia axis is special", body)


def instability_chart():
    return svg_plot(
        "Growing-mode perturbation at two nose-spin rates",
        [
            ("0.5 rad/s", [(i * 4, math.exp(0.0170014684 * i * 4)) for i in range(31)], RED),
            ("0.05 rad/s", [(i * 4, math.exp(0.00170014684 * i * 4)) for i in range(31)], GREEN),
        ],
        xmax=120.0,
        ymax=8.0,
        xticks=[0, 30, 60, 90, 120],
        yticks=[0, 2, 4, 6, 8],
        xlab="Time (s)",
        ylab="Relative amp.",
    )


def quaternion_step():
    body = "".join([
        svg_bot(58, 72, -16, 14),
        svg_line(58, 72, 124, 72, MUTED, 1.5, arrow=True, dash=True),
        svg_line(58, 72, 120, 52, BLUE, 2.3, arrow=True),
        svg_arc(58, 72, 40, 0, 18, ORANGE),
        svg_txt(108, 48, "Δθ", 10.2, ORANGE, 700),
        svg_box(150, 22, 180, 96, "Finite body increment", "Δθ = |ω|Δt = 0.001 rad", BLUE),
        svg_txt(240, 88, "q_new = norm(q_old ⊗ dq)", 10.0, "currentColor", 600, "middle"),
        svg_txt(240, 104, "0.0573° per 2 ms step", 10.0, GREEN, 600, "middle"),
        svg_txt(170, 136, "Angle enlarged; frozen ω assumed over step.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(146, "A 2 ms update turns only 0.0573° at 0.5 rad/s", body)


def heartbeat():
    x0, x1 = 24.0, 316.0
    dx = (x1 - x0) / 10.0
    parts = [
        svg_txt(24, 24, "Physics step: 2 ms (10 per command)", 10.0, BLUE, 700),
        svg_line(x0, 42, x1, 42, MUTED, 1.4),
    ]
    for i in range(11):
        xx = x0 + i * dx
        parts.append(svg_line(xx, 34, xx, 50, BLUE, 1.6))
        if i % 2 == 0:
            parts.append(svg_txt(xx, 63, f"{i*2}", 10.0, "currentColor", 500, "middle"))
    parts += [
        svg_txt(24, 82, "Contact check: 0, 10, 20 ms", 10.0, ORANGE, 700),
        svg_line(x0, 96, x1, 96, ORANGE, 1.6),
        svg_line(x0, 89, x0, 103, ORANGE, 2.2),
        svg_line((x0 + x1) / 2, 89, (x0 + x1) / 2, 103, ORANGE, 2.2),
        svg_line(x1, 89, x1, 103, ORANGE, 2.2),
        svg_txt(24, 120, "Controller holds command: 0 → 20 ms", 10.0, GREEN, 700),
        svg_line(x0, 132, x1, 132, GREEN, 2.2),
        svg_line(x0, 125, x0, 139, GREEN, 2.2),
        svg_line(x1, 125, x1, 139, GREEN, 2.2),
        svg_txt(170, 154, "Nav delay may span five 20 ms intervals (100 ms).", 10.0, "currentColor", 500, "middle"),
    ]
    return svg_wrap(164, "Ten physics updates per 20 ms command interval", "".join(parts))


def euler_one_step():
    body = "".join([
        svg_line(34, 66, 306, 66, MUTED, 1.8, arrow=True),
        f'<circle cx="66" cy="66" r="6" fill="{RED}"/>',
        f'<circle cx="170" cy="66" r="6" fill="{GREEN}"/>',
        f'<circle cx="274" cy="66" r="6" fill="{BLUE}"/>',
        svg_txt(66, 32, "Explicit", 10.0, RED, 700, "middle"),
        svg_txt(66, 48, "0 mm", 10.0, "currentColor", 600, "middle"),
        svg_txt(170, 32, "Exact", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 48, "0.25 mm", 10.0, "currentColor", 600, "middle"),
        svg_txt(274, 32, "Semi-impl.", 10.0, BLUE, 700, "middle"),
        svg_txt(274, 48, "0.50 mm", 10.0, "currentColor", 600, "middle"),
        svg_txt(170, 96, "All three give v₁ = 0.005 m/s (a = 0.05 m/s²).", 10.0, "currentColor", 700, "middle"),
        svg_txt(170, 114, "Old vs new velocity changes position step.", 10.0, MUTED, 500, "middle"),
    ])
    return svg_wrap(126, "One 0.1 s step from rest: a = 0.05 m/s²", body)


def euler_chart():
    a = 0.05 / 3.216
    return svg_plot(
        "Ten coarse steps: position vs exact solution",
        [
            ("Explicit", [(n / 10, 1000 * a * 0.01 * n * (n - 1) / 2) for n in range(11)], RED),
            ("Exact", [(n / 10, 1000 * 0.5 * a * (n / 10) ** 2) for n in range(11)], GREEN),
            ("Semi-impl.", [(n / 10, 1000 * a * 0.01 * n * (n + 1) / 2) for n in range(11)], BLUE),
        ],
        xmax=1.0,
        ymax=9.0,
        xticks=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
        yticks=[0, 2, 4, 6, 8],
        xlab="Time (s)",
        ylab="Position (mm)",
    )


def fan_lag():
    return svg_plot(
        "Fan response to a 30 mN command (τ = 10 ms)",
        [
            ("Actual force", [(i * 2, 30 * (1 - math.exp(-(i * 2) / 10))) for i in range(26)], BLUE),
            ("Command", [(0, 30), (50, 30)], ORANGE),
        ],
        xmax=50.0,
        ymax=33.0,
        xticks=[0, 10, 20, 30, 40, 50],
        yticks=[0, 10, 20, 30],
        xlab="Time (ms)",
        ylab="Force (mN)",
        markers=[(10, 30 * (1 - math.exp(-1)), GREEN), (30, 30 * (1 - math.exp(-3)), GREEN)],
    )


def noise_pulse():
    vals = [14, -10, 22, -15, 9, -18, 12, -8, 15, -20, 16, -13]
    parts = [
        f'<rect x="12" y="14" width="316" height="62" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_line(22, 48, 318, 48, MUTED, 1.0),
        svg_txt(22, 28, "Random fluctuations around zero", 10.0, BLUE, 700),
    ]
    for i in range(22):
        xx = 28 + i * 13
        parts.append(svg_line(xx, 48, xx, 48 - vals[i % len(vals)], BLUE, 1.6))
    parts += [
        f'<rect x="12" y="88" width="316" height="58" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_line(22, 132, 318, 132, MUTED, 1.0),
        f'<path d="M28 132 V112 H310 V132" fill="{ORANGE}" fill-opacity="0.18" stroke="{ORANGE}" stroke-width="2.0"/>',
        svg_txt(22, 104, "Coherent sustained pulse (one sign)", 10.0, ORANGE, 700),
        svg_txt(170, 162, "Illustrative force histories (not flight logs).", 10.0, "currentColor", 500, "middle"),
    ]
    return svg_wrap(172, "Random taps versus a sustained push", "".join(parts))


def braking_path():
    body = "".join([
        svg_bot(42, 56, 0, 12),
        svg_line(58, 56, 98, 56, BLUE, 2.2, arrow=True),
        svg_txt(78, 38, "v₀", 10.0, BLUE, 700, "middle"),
        svg_bot(170, 56, 0, 11),
        svg_line(186, 56, 212, 56, BLUE, 2.0, arrow=True),
        svg_line(156, 36, 122, 36, ORANGE, 2.2, arrow=True),
        svg_txt(139, 26, "Brake", 10.0, ORANGE, 700, "middle"),
        svg_bot(292, 56, 0, 12),
        svg_txt(292, 34, "v = 0", 10.0, GREEN, 700, "middle"),
        svg_line(42, 92, 292, 92, MUTED, 1.4),
        svg_line(42, 85, 42, 99, MUTED, 1.4),
        svg_line(292, 85, 292, 99, MUTED, 1.4),
        svg_txt(167, 112, "d = v₀² / (2a)", 11.0, "currentColor", 700, "middle"),
        svg_txt(170, 130, "Reaction travel & disturbances are extra.", 10.0, MUTED, 500, "middle"),
    ])
    return svg_wrap(140, "Braking requires both time and distance", body)


def braking_curve():
    a_nose = 0.95 * 0.181 / 3.216
    a_weak = 0.95 * 0.071 / 3.216
    return svg_plot(
        "Stopping distance grows with speed squared",
        [
            ("Nose ±X", [(i * 0.01, (i * 0.01) ** 2 / (2 * a_nose)) for i in range(26)], GREEN),
            ("Weak dir.", [(i * 0.01, (i * 0.01) ** 2 / (2 * a_weak)) for i in range(26)], RED),
        ],
        xmax=0.25,
        ymax=1.6,
        xticks=[0, 0.05, 0.1, 0.15, 0.2, 0.25],
        yticks=[0, 0.4, 0.8, 1.2, 1.6],
        xlab="Initial speed (m/s)",
        ylab="Stop dist. (m)",
        markers=[(0.25, 0.25 ** 2 / (2 * a_nose), GREEN), (0.25, 0.25 ** 2 / (2 * a_weak), RED)],
    )


def w11_path():
    body = "".join([
        f'<rect x="18" y="14" width="304" height="20" rx="4" fill="{SLATE}"/>',
        svg_txt(170, 28, "Station wall", 10.0, "#fff", 700, "middle"),
        svg_bot(52, 96, -25, 11),
        svg_line(66, 96, 266, 96, GREEN, 1.8, arrow=True, dash=True),
        svg_mark(282, 96, 16, 0),
        svg_txt(282, 118, "Goal", 10.0, GREEN, 700, "middle"),
        f'<path d="M58 88 Q106 38 176 54 Q212 58 220 72" fill="none" stroke="{RED}" stroke-width="2.1" marker-end="url(#ar)"/>',
        svg_bot(222, 72, -10, 10),
        f'<path d="M232 76 Q256 82 272 90" fill="none" stroke="{ORANGE}" stroke-width="1.9" stroke-dasharray="3,2" marker-end="url(#ao)"/>',
        svg_txt(136, 48, "Braking slide", 10.0, RED, 700, "middle"),
        svg_txt(256, 70, "Return", 10.0, ORANGE, 700),
        svg_txt(162, 114, "Intended leg", 10.0, GREEN, 600, "middle"),
        svg_txt(170, 138, "Weak-dir. stop distance ≈ 0.69 m (conceptual).", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(148, "W11: the disturbance creates a braking excursion", body)


def contact_diagram():
    body = "".join([
        f'<rect x="18" y="106" width="304" height="22" rx="4" fill="{SLATE}"/>',
        svg_txt(170, 121, "Wall / deck", 10.0, "#fff", 700, "middle"),
        svg_bot(142, 78, 0, 26),
        f'<circle cx="142" cy="105" r="3.5" fill="{ORANGE}"/>',
        svg_line(142, 105, 142, 50, GREEN, 2.2, arrow=True),
        svg_txt(150, 48, "Jₙ upward", 10.0, GREEN, 700),
        svg_line(140, 105, 76, 105, ORANGE, 2.2, arrow=True),
        svg_txt(62, 97, "Jₜ opposes slip", 10.0, ORANGE, 700, "middle"),
        svg_line(142, 78, 224, 78, BLUE, 2.1, arrow=True),
        svg_txt(214, 70, "Slip vel.", 10.0, BLUE, 700, "middle"),
        svg_line(142, 78, 142, 98, RED, 1.8, arrow=True),
        svg_txt(150, 94, "r", 10.0, RED, 700),
        svg_arc(142, 78, 36, 78, 25, ORANGE),
        svg_txt(186, 46, "Spin Δω", 10.0, ORANGE, 700),
        svg_txt(170, 144, "Angular impulse = r × Jₜ (illustrative).", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(154, "A wall graze creates normal and tangential impulses", body)


SVGS = {
    "coast.svg": coast,
    "frame-force.svg": frame_force,
    "newton-motion.svg": newton_motion,
    "rotating-frame.svg": rotating_frame,
    "gyro-example.svg": gyro_example,
    "racket-axes.svg": racket_axes,
    "instability-chart.svg": instability_chart,
    "quaternion-step.svg": quaternion_step,
    "heartbeat.svg": heartbeat,
    "euler-one-step.svg": euler_one_step,
    "euler-chart.svg": euler_chart,
    "fan-lag.svg": fan_lag,
    "noise-pulse.svg": noise_pulse,
    "braking-path.svg": braking_path,
    "braking-curve.svg": braking_curve,
    "w11-path.svg": w11_path,
    "contact-diagram.svg": contact_diagram,
}


# ---------------------------------------------------------------------------
# 21 native .hb-* HTML cards
# ---------------------------------------------------------------------------

CARDS = {
    "module-map.svg": hb_chain(
        "From target to motion and back",
        [
            ("Planner", ["Target, timing"], BLUE),
            ("Controller", ["Req. wrench"], GREEN),
            ("Fans", ["Force + torque"], ORANGE),
            ("Dynamics", ["Update state"], BLUE),
        ],
        "Navigation feeds back the estimated state; geometry alone does not move the robot.",
    ),
    "state.svg": hb_quad(
        "13 stored numbers; 12 independent mechanical values",
        [
            ("World position p", ["3 values · metres"], BLUE),
            ("World velocity v", ["3 values · m/s"], BLUE),
            ("Attitude q", ["4 values · unit quaternion"], ORANGE),
            ("Body angular vel. ω", ["3 values · rad/s"], GREEN),
        ],
        "Fan state, held commands and navigation history are extra simulator state.",
    ),
    "two-laws.svg": hb_pair(
        "Translation and rotation use different resistance",
        ("Newton", ["F = ma", "Mass resists acceleration", "Force / mass → Δv"], BLUE),
        ("Euler rigid-body law", ["τ = Iα + ω × Iω", "Inertia resists spin change", "Torque − coupling → Δω"], GREEN),
        "Quaternion kinematics maps changing body spin into attitude.",
    ),
    "mass-gravity.svg": hb_pair(
        "Mass stress affects thrust, not imposed gravity acceleration",
        ("Nominal mass: 3.216 kg", ["Thrust 0.05 N", "a = 0.015547 m/s²", "Gravity = 0.04353 m/s²"], BLUE),
        ("15% heavier: 3.6984 kg", ["Same thrust 0.05 N", "a = 0.013519 m/s²", "Same gravity = 0.04353 m/s²"], GREEN),
        "Source models gravity as nominal mass × imposed accel, then divides by nominal mass.",
    ),
    "inertia-order.svg": hb_bars(
        "Three principal moments: the nose is intermediate (kg·m²)",
        [
            ("Z · minimum", 0.0130568, "0.01306", GREEN),
            ("X · middle (nose)", 0.0136245, "0.01362", RED),
            ("Y · maximum", 0.0139967, "0.01400", GREEN),
        ],
        0.016,
        "Largest moment exceeds smallest by 7.20%.",
    ),
    "gyro-derivation.svg": hb_chain(
        "Why the cross product appears",
        [
            ("World law", ["dL/dt = τ"], BLUE),
            ("Rotating axes", ["dL/dt + ω × L"], ORANGE),
            ("Body L", ["L = Iω"], BLUE),
            ("Result", ["Iα = τ − ω × Iω"], GREEN),
        ],
        "Both derivatives are compared in the same axes; not an external push.",
    ),
    "gyro-coefficients.svg": hb_table(
        "Torque-free spin coupling comes from inertia differences",
        ["Axis", "Coefficient", "Value"],
        [
            ["X", "(Iy − Iz) / Ix", "+0.068986"],
            ["Y", "(Iz − Ix) / Iy", "−0.040560"],
            ["Z", "(Ix − Iy) / Iz", "−0.028506"],
        ],
        "Remaining factor is the product of the other two body spin components.",
    ),
    "gyro-budget.svg": hb_bars(
        "Gyro torque matters for precision commands (mN·m)",
        [
            ("X cap", 3.03, "3.03", MUTED),
            ("Example |gyro X|", 0.234975, "0.235", RED),
            ("Small command", 0.2, "0.200", ORANGE),
        ],
        3.03,
        "Example gyro term is 7.8% of X cap, 117.5% of a 0.2 mN·m command.",
    ),
    "predictor-comparison.svg": hb_pair(
        "Two numerical methods, one underlying physics",
        ("Simulator: 2 ms", ["Update v, then p with new v", "500 steps per second", "Constant-a lead: 1.12 mm / 20 s"], BLUE),
        ("Predictor: ~20 ms", ["p += v dt + ½ a dt²", "About 5 short rollout steps", "Exact for frozen acceleration"], GREEN),
        "Changing force, body attitude and contact introduce other errors.",
    ),
    "delay-compare.svg": hb_bars(
        "At 2.5 rad/s, navigation lag has 10× the phase cost",
        [
            ("Fan lag: 10 ms", math.degrees(math.atan(0.025)), "1.43°", BLUE),
            ("Nav delay: 100 ms", math.degrees(0.25), "14.32°", ORANGE),
        ],
        15.0,
        "Fan phase = atan(Ωτ); transport delay phase = ΩTd.",
    ),
    "impulse-compare.svg": hb_bars(
        "Three seconds: coherent pulse dominates Δv (mm/s)",
        [
            ("Noise RMS", 0.40875, "0.409", BLUE),
            ("Pulse Δv", 130.597, "130.6", ORANGE),
        ],
        130.597,
        "Ratio ≈ 319.5 under independent fan noise model.",
    ),
    "braking-bars.svg": hb_bars(
        "Stop distance from 0.25 m/s, by force direction",
        [
            ("Nose ±X", 0.58447, "0.584 m", GREEN),
            ("±Z", 0.86713, "0.867 m", BLUE),
            ("±Y", 1.06214, "1.062 m", ORANGE),
            ("Weakest", 1.48999, "1.490 m", RED),
        ],
        1.49,
        "95% force cap, nominal mass, ideal constant opposing acceleration.",
    ),
    "w11-time.svg": hb_bars(
        "21 s observed excess: idealised timing comparison",
        [
            ("Brake", 8.10556, "8.11 s", BLUE),
            ("Return, no stop", 12.49151, "12.49 s", ORANGE),
            ("Return, rest-to-rest", 17.66566, "17.67 s", GREEN),
            ("Observed overrun", 21.0, "21 s", RED),
        ],
        21.0,
        "Brake + two returns = 20.60 s or 25.77 s; actual trajectory can overlap.",
    ),
    "speed-tradeoff.svg": hb_bars(
        "Reported score loss from globally lowering cruise speed",
        [
            ("0.15 m/s", 2.4, "−2.4 pt", ORANGE),
            ("0.12 m/s", 4.8, "−4.8 pt", RED),
        ],
        4.8,
        "Source-reported experiments: lower speeds reduced excursions but slowed other legs.",
    ),
    "contact-budget.svg": hb_bars(
        "Tangential impulse is limited by friction (N·s)",
        [
            ("Needed to stop slip", 0.09539, "0.0954", BLUE),
            ("Friction cap", 0.03216, "0.0322", ORANGE),
            ("Applied magnitude", 0.03216, "0.0322", GREEN),
        ],
        0.09539,
        "Resulting spin increment ≈ 0.237 rad/s (scalar inertia approximation).",
    ),
    "forensic-torque.svg": hb_bars(
        "W10: torque needed greatly exceeds fan commands (mN·m)",
        [
            ("Est. for spin rise", 20.43675, "20.44", RED),
            ("Reported best", 8.19, "8.19", MUTED),
            ("X-axis cap", 3.03, "3.03", BLUE),
            ("Airflow est. cap", 2.7, "2.70", ORANGE),
            ("Logged upper val.", 1.1, "1.10", GREEN),
        ],
        20.43675,
        "Single-axis, near-rest, 0.5 s assumptions; evidence of contact.",
    ),
    "sim-pipeline.svg": hb_quad(
        "Physics loop: held input → new mechanical state",
        [
            ("1. Fans & 2. Forces", ["Lag + noise → body wrench", "Rotate force, add disturbances"], BLUE),
            ("3. Dynamics", ["Newton + Euler", "Compute linear a and angular α"], GREEN),
            ("4. Integrate", ["Update v, p, ω, q", "Normalise attitude quaternion"], GREEN),
            ("5. Contact & 6. History", ["Every 5th step: impulse + fix", "Store delayed nav; next 2 ms"], ORANGE),
        ],
        "Schematic order based on the supplied ib2sim.step excerpts.",
    ),
    "gyro-cancel.svg": hb_pair(
        "Feedforward torque cancels the body coupling",
        ("Desired αy = +0.01", ["Inertial torque: +0.139967 mN·m", "Gyro term: +0.085155 mN·m", "Command: +0.225122 mN·m"], BLUE),
        ("Net torque into Iα", ["0.225122 − 0.085155", "= +0.139967 mN·m", "αy = +0.01 rad/s²"], GREEN),
        "Nominal model, assuming the requested torque is achievable.",
    ),
    "feedback.svg": hb_pair(
        "Feedforward buys speed; feedback corrects tracking error",
        ("Nominal command", ["0.85 / 1.15 = 73.91%", "26.09% accel shortfall", "From stress parameters"], ORANGE),
        ("Feedback", ["Compare target vs measured", "Add corrective acceleration", "Respect actuator limits"], GREEN),
        "Source: 219 s vs 151 s, 8/8 Lv3, goal True, no aborts.",
    ),
    "formula-map.svg": hb_quad(
        "Six equations to remember",
        [
            ("Translate & Rotate", ["a = F / m", "α = I⁻¹(τ − ω × Iω)"], BLUE),
            ("Integrate", ["v′ = v + aΔt", "p′ = p + v′Δt"], GREEN),
            ("Lag & Brake", ["k = 1 − exp(−Δt / τf)", "d = v² / (2a)"], ORANGE),
            ("Contact", ["Δω = I⁻¹(r × J)", "Keep frames & units consistent."], RED),
        ],
        "Summary of the rigid-body dynamics equations used in this module.",
    ),
    "next-module.svg": hb_chain(
        "Next: which eight fan forces deliver this wrench?",
        [
            ("Desired", ["Fx..τz"], BLUE),
            ("Allocator", ["8 fan cmds"], ORANGE),
            ("Limits", ["Saturation"], RED),
            ("Real wrench", ["To dynamics"], GREEN),
        ],
        "Module 2.7: allocation, saturation and force envelope.",
    ),
}


def main() -> None:
    apply_upgrades(MD, IMG, "m26", SVGS, CARDS, [])


if __name__ == "__main__":
    main()
