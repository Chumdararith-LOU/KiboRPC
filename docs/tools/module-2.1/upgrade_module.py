#!/usr/bin/env python3
"""Upgrade Module 2.1 (Int-Ball2 Hardware) to 340px SVGs + native .hb-* HTML cards.

PRESERVES docs/source/_static/images/module-2.1/fan-geometry.svg untouched!
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_pair, hb_quad,
    svg_arc, svg_bot, svg_box, svg_line, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = Path(__file__).resolve().parents[2]
MD = DOCS / "source/part-02-robot-physics/module-2.1.md"
IMG = DOCS / "source/_static/images/module-2.1"


def robot_hardware():
    body = "".join([
        f'<circle cx="96" cy="76" r="46" fill="{BLUE}" fill-opacity="0.14" stroke="{BLUE}" stroke-width="2"/>',
        f'<rect x="135" y="64" width="12" height="24" rx="2" fill="{BLUE}"/>',
        svg_line(96, 76, 170, 76, BLUE, 2.0, arrow=True),
        svg_txt(174, 79, "+X cam", 10.0, BLUE, 700, "start"),
        # 8 schematic fan corner dots
        *[f'<circle cx="{96 + dx}" cy="{76 + dy}" r="3.5" fill="{ORANGE}"/>' for dx in (-26, 26) for dy in (-26, 26)],
        svg_txt(96, 138, "20 cm diameter · 8 fans", 10.0, "currentColor", 600, "middle"),
        svg_box(196, 14, 134, 34, "Mass: 3.216 kg", "~3.2 L water", BLUE),
        svg_box(196, 56, 134, 34, "1 fan: 0.06 N", "~6 g weight", ORANGE),
        svg_box(196, 98, 134, 34, "Best / weak", "0.181 / 0.071 N", GREEN),
    ])
    return svg_wrap(150, "Int-Ball2 modeled hardware specifications", body)


def translation_rotation():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Translation", 10.5, BLUE, 700, "middle"),
        svg_bot(42, 72, 0, 14),
        svg_bot(130, 72, 0, 14),
        svg_line(64, 72, 108, 72, BLUE, 2.0, arrow=True),
        svg_txt(86, 114, "Centre shifts", 10.0, "currentColor", 500, "middle"),
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{ORANGE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Rotation", 10.5, ORANGE, 700, "middle"),
        svg_bot(254, 72, -90, 14),
        svg_arc(254, 72, 26, 200, 70, ORANGE),
        svg_txt(254, 114, "Heading turns", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(138, "Two different kinds of motion", body)


def mass_weight():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="122" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "On Earth", 10.5, "currentColor", 700, "middle"),
        svg_txt(86, 46, "m = 3.216 kg", 10.0, BLUE, 700, "middle"),
        svg_bot(86, 74, 0, 13),
        svg_line(86, 90, 86, 120, RED, 2.2, arrow=True),
        svg_txt(94, 112, "31.55 N", 10.0, RED, 700, "start"),
        f'<rect x="176" y="14" width="156" height="122" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Inside ISS", 10.5, "currentColor", 700, "middle"),
        svg_txt(254, 46, "m = 3.216 kg", 10.0, BLUE, 700, "middle"),
        svg_bot(254, 74, 0, 13),
        svg_line(254, 90, 254, 118, MUTED, 1.4, arrow=True, dash=True),
        svg_txt(254, 130, "Shared free fall", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(146, "Mass stays the same in orbital free fall", body)


def coast_brake():
    body = "".join([
        svg_txt(12, 22, "Fans off: ideal coasting", 10.2, BLUE, 700),
        *[svg_bot(x, 46, 0, 11) + svg_line(x + 15, 46, x + 36, 46, BLUE, 1.8, arrow=True) for x in (40, 130, 220)],
        svg_txt(296, 50, "same v", 10.0, BLUE, 600, "middle"),
        svg_line(12, 74, 328, 74, MUTED, 0.9),
        svg_txt(12, 96, "Opposing thrust: braking", 10.2, RED, 700),
        svg_bot(62, 120, 0, 11),
        svg_line(46, 120, 18, 120, RED, 1.8, arrow=True),
        svg_line(77, 120, 102, 120, BLUE, 1.8, arrow=True),
        svg_bot(148, 120, 0, 11),
        svg_line(132, 120, 108, 120, RED, 1.8, arrow=True),
        svg_line(163, 120, 174, 120, BLUE, 1.8, arrow=True),
        svg_bot(208, 120, 0, 11),
        svg_txt(274, 116, "Stopped", 10.2, GREEN, 700, "middle"),
        svg_txt(274, 130, "v = 0", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(144, "Fans off is not the same as braking", body)


def fan_vector():
    body = "".join([
        f'<circle cx="64" cy="108" r="3" fill="currentColor"/>',
        svg_line(64, 108, 174, 108, BLUE, 1.7, arrow=True),
        svg_line(64, 108, 22, 130, GREEN, 1.7, arrow=True),
        svg_line(64, 108, 64, 24, ORANGE, 1.7, arrow=True),
        svg_line(64, 108, 150, 38, RED, 2.4, arrow=True),
        svg_line(150, 38, 150, 102, MUTED, 1.1, dash=True),
        svg_txt(176, 111, "+X", 10.0, BLUE, 700, "start"),
        svg_txt(18, 144, "+Y", 10.0, GREEN, 700, "start"),
        svg_txt(54, 22, "+Z", 10.0, ORANGE, 700, "end"),
        svg_txt(110, 56, "0.06 N", 10.0, RED, 700, "end"),
        svg_box(198, 20, 132, 34, "X = 0.04525 N", "", BLUE),
        svg_box(198, 60, 132, 34, "Y = 0.02489 N", "", GREEN),
        svg_box(198, 100, 132, 34, "Z = 0.03054 N", "", ORANGE),
    ])
    return svg_wrap(152, "One diagonal force, three components", body)


def fan_cancellation():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "4 diagonal fans", 10.2, "currentColor", 700, "middle"),
        svg_line(34, 86, 76, 52, BLUE, 2.0, arrow=True),
        svg_line(34, 52, 76, 86, BLUE, 2.0, arrow=True),
        svg_line(94, 86, 136, 52, GREEN, 2.0, arrow=True),
        svg_line(94, 52, 136, 86, GREEN, 2.0, arrow=True),
        svg_txt(86, 112, "Y & Z cancel", 10.0, "currentColor", 500, "middle"),
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Net push (+X)", 10.2, BLUE, 700, "middle"),
        svg_bot(212, 70, 0, 14),
        svg_line(232, 70, 312, 70, BLUE, 2.8, arrow=True),
        svg_txt(272, 54, "4 × 0.06 × a", 10.0, BLUE, 600, "middle"),
        svg_txt(254, 112, "0.181 N pure +X", 10.2, BLUE, 700, "middle"),
    ])
    return svg_wrap(138, "Four fans combine into a pure +X force", body)


def car_stopping_distance():
    body = "".join([
        svg_txt(14, 22, "Car stopping distance = reaction + braking", 10.5, "currentColor", 700),
        f'<rect x="14" y="38" width="84" height="28" rx="4" fill="{ORANGE}" fill-opacity="0.25" stroke="{ORANGE}" stroke-width="1.3"/>',
        f'<rect x="98" y="38" width="228" height="28" rx="4" fill="{RED}" fill-opacity="0.22" stroke="{RED}" stroke-width="1.3"/>',
        svg_txt(56, 56, "Reaction", 10.0, ORANGE, 700, "middle"),
        svg_txt(212, 56, "Braking (grows with v²)", 10.0, RED, 700, "middle"),
        svg_line(14, 82, 326, 82, MUTED, 1.4, arrow=True),
        svg_txt(56, 98, "v · t_delay", 10.0, ORANGE, 600, "middle"),
        svg_txt(212, 98, "v² / (2a)", 10.0, RED, 600, "middle"),
        svg_txt(170, 120, "Double speed → 4× braking distance", 10.2, "currentColor", 700, "middle"),
    ])
    return svg_wrap(134, "Reaction distance and braking distance analogy", body)


def accel_brake_graph():
    return svg_plot(
        "Acceleration and braking are mirror images",
        [("Accelerate", [(0, 0), (4.44, 0.25)], BLUE), ("Brake", [(4.44, 0.25), (8.88, 0)], ORANGE)],
        9.0, 0.28, [0, 4.44, 8.88], [0, 0.125, 0.25],
        "Time (s)", "Speed (m/s)", markers=[(4.44, 0.25, GREEN)],
    )


def speed_squared():
    pts = [(v, v * v / (2 * 0.05628)) for v in [i * 0.01 for i in range(41)]]
    return svg_plot(
        "Stopping distance grows with speed squared",
        [("Nose braking (a = 0.0563)", pts, BLUE)],
        0.4, 1.5, [0, 0.1, 0.2, 0.3, 0.4], [0, 0.5, 1.0, 1.5],
        "Speed (m/s)", "Distance (m)",
        markers=[(0.25, 0.25**2 / (2 * 0.05628), ORANGE), (0.4, 0.4**2 / (2 * 0.05628), RED)],
    )


def door_torque():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Near hinge", 10.2, "currentColor", 700, "middle"),
        f'<rect x="26" y="56" width="120" height="10" rx="2" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="1.2"/>',
        f'<circle cx="30" cy="61" r="4.5" fill="currentColor"/>',
        svg_line(52, 96, 52, 70, RED, 2.0, arrow=True),
        svg_txt(86, 114, "Small r → weak τ", 10.0, RED, 600, "middle"),
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{GREEN}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Far from hinge", 10.2, "currentColor", 700, "middle"),
        f'<rect x="194" y="56" width="120" height="10" rx="2" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="1.2"/>',
        f'<circle cx="198" cy="61" r="4.5" fill="currentColor"/>',
        svg_line(304, 96, 304, 70, RED, 2.0, arrow=True),
        svg_txt(254, 114, "Large r → strong τ", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(138, "Same push, different turning effect", body)


def inertia_distribution():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "5 cm from axis", 10.2, BLUE, 700, "middle"),
        svg_line(60, 68, 112, 68, MUTED, 3.0),
        f'<circle cx="60" cy="68" r="10" fill="{BLUE}" fill-opacity="0.25" stroke="{BLUE}" stroke-width="1.5"/>',
        f'<circle cx="112" cy="68" r="10" fill="{BLUE}" fill-opacity="0.25" stroke="{BLUE}" stroke-width="1.5"/>',
        f'<circle cx="86" cy="68" r="3" fill="currentColor"/>',
        svg_txt(86, 112, "I = 0.0025 kg·m²", 10.0, BLUE, 700, "middle"),
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{ORANGE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "10 cm from axis", 10.2, ORANGE, 700, "middle"),
        svg_line(202, 68, 306, 68, MUTED, 3.0),
        f'<circle cx="202" cy="68" r="10" fill="{ORANGE}" fill-opacity="0.25" stroke="{ORANGE}" stroke-width="1.5"/>',
        f'<circle cx="306" cy="68" r="10" fill="{ORANGE}" fill-opacity="0.25" stroke="{ORANGE}" stroke-width="1.5"/>',
        f'<circle cx="254" cy="68" r="3" fill="currentColor"/>',
        svg_txt(254, 112, "I = 0.0100 kg·m² (4×)", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(138, "Same mass, four times the inertia", body)


def centre_of_mass():
    body = "".join([
        f'<circle cx="90" cy="74" r="46" fill="{BLUE}" fill-opacity="0.10" stroke="{BLUE}" stroke-width="1.5"/>',
        f'<circle cx="90" cy="74" r="3.5" fill="{MUTED}"/>',
        f'<circle cx="102" cy="64" r="4" fill="{RED}"/>',
        svg_line(90, 74, 102, 64, RED, 1.3),
        svg_line(102, 64, 134, 42, MUTED, 1.6, arrow=True),
        svg_line(134, 42, 162, 68, BLUE, 2.0, arrow=True),
        svg_txt(90, 134, "Geometric centre vs CG", 10.0, "currentColor", 500, "middle"),
        svg_box(188, 24, 142, 92, "CG offset", "Δ ≈ 2.03 mm", RED),
        svg_txt(259, 98, "r = POS − CG", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(148, "Torque is measured about the centre of mass", body)


def three_metre_leg():
    return svg_plot(
        "Ideal 3 m leg: two velocity profiles",
        [("Measured (0.010)", [(0, 0), (17.3, 0.173), (34.6, 0)], ORANGE), ("Nose cap (0.056)", [(0, 0), (4.44, 0.25), (12.0, 0.25), (16.44, 0)], BLUE)],
        36, 0.28, [0, 10, 20, 30, 36], [0, 0.1, 0.2, 0.25],
        "Time (s)", "Speed (m/s)",
    )


def w11_slide():
    return svg_plot(
        "W11 slide: braking from 0.25 m/s",
        [("Ideal stop (0.72 m)", [(0, 0), (2, 0.28), (5.5, 0.72)], ORANGE), ("Lv3 edge (0.10 m)", [(0, 0.10), (6, 0.10)], RED)],
        6, 0.85, [0, 2, 4, 6], [0, 0.25, 0.5, 0.75],
        "Time (s)", "Excursion (m)", markers=[(5.5, 0.72, RED)],
    )


def w11_phases():
    body = "".join([
        f'<rect x="14" y="14" width="312" height="22" rx="3" fill="{MUTED}" opacity="0.28"/>',
        svg_txt(170, 29, "Station wall", 10.0, "currentColor", 600, "middle"),
        svg_bot(42, 74, 0, 11),
        svg_bot(178, 58, 0, 11),
        f'<path d="M54 74 Q112 36 166 58" fill="none" stroke="{RED}" stroke-width="2.0" marker-end="url(#ar)"/>',
        f'<path d="M190 58 Q254 64 258 100" fill="none" stroke="{ORANGE}" stroke-width="2.0" marker-end="url(#ao)"/>',
        f'<path d="M42 86 V108 H244" fill="none" stroke="{GREEN}" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#ag)"/>',
        f'<circle cx="258" cy="108" r="10" fill="{GREEN}" fill-opacity="0.2" stroke="{GREEN}" stroke-width="1.4"/>',
        svg_txt(110, 48, "Pulse", 10.0, RED, 700, "middle"),
        svg_txt(214, 90, "Brake & return", 10.0, ORANGE, 600, "middle"),
        svg_txt(130, 126, "Intended path", 10.0, GREEN, 600, "middle"),
        svg_txt(288, 112, "Goal", 10.0, GREEN, 700, "start"),
    ])
    return svg_wrap(138, "The stop is only part of the time loss", body)


def navigation_delay():
    body = "".join([
        svg_line(22, 66, 318, 66, MUTED, 1.4, dash=True),
        svg_bot(92, 66, 0, 13),
        svg_bot(222, 66, 0, 13),
        svg_line(110, 42, 206, 42, ORANGE, 1.8, arrow=True),
        svg_txt(158, 32, "2.5 cm ahead", 10.2, ORANGE, 700, "middle"),
        svg_txt(92, 98, "Reported", 10.0, BLUE, 700, "middle"),
        svg_txt(92, 111, "(t − 0.1 s)", 10.0, "currentColor", 400, "middle"),
        svg_txt(222, 98, "Actual now", 10.0, GREEN, 700, "middle"),
        svg_txt(222, 111, "(0.25 m/s)", 10.0, "currentColor", 400, "middle"),
    ])
    return svg_wrap(128, "2.5 cm navigation delay at 0.25 m/s", body)


def control_feedback_loop():
    body = "".join([
        svg_box(12, 18, 92, 42, "Planner", "Target pose", BLUE),
        svg_line(104, 39, 121, 39, MUTED, 1.4, arrow=True),
        svg_box(123, 18, 94, 42, "Controller", "Error → F, τ", ORANGE),
        svg_line(217, 39, 234, 39, MUTED, 1.4, arrow=True),
        svg_box(236, 18, 92, 42, "Fans + ISS", "Physics", GREEN),
        f'<path d="M282 60 V106 H224" fill="none" stroke="{MUTED}" stroke-width="1.4" marker-end="url(#am)"/>',
        svg_box(106, 86, 116, 40, "Navigation", "Delayed & biased", BLUE),
        f'<path d="M106 106 H58 V62" fill="none" stroke="{BLUE}" stroke-width="1.4" marker-end="url(#ab)"/>',
        svg_txt(170, 142, "Closed loop corrects drift every cycle", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(154, "Closed-loop feedback control diagram", body)


def body_frame_rotation():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Before 90° turn", 10.2, "currentColor", 700, "middle"),
        svg_bot(70, 74, 0, 14),
        svg_line(88, 74, 144, 74, BLUE, 2.2, arrow=True),
        svg_txt(116, 62, "+Xb", 10.0, BLUE, 700, "middle"),
        svg_txt(86, 114, "Strong push → right", 10.0, "currentColor", 500, "middle"),
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "After 90° turn", 10.2, BLUE, 700, "middle"),
        svg_bot(254, 86, -90, 14),
        svg_line(254, 68, 254, 36, BLUE, 2.2, arrow=True),
        svg_txt(272, 50, "+Xb", 10.0, BLUE, 700, "start"),
        svg_txt(254, 114, "Strong push → up", 10.0, BLUE, 600, "middle"),
    ])
    return svg_wrap(138, "Forward direction rotates with the body frame", body)


SVG_GENS = {
    "robot-hardware.svg": robot_hardware,
    "translation-rotation.svg": translation_rotation,
    "mass-weight.svg": mass_weight,
    "coast-brake.svg": coast_brake,
    "fan-vector.svg": fan_vector,
    "fan-cancellation.svg": fan_cancellation,
    "car-stopping-distance.svg": car_stopping_distance,
    "accel-brake-graph.svg": accel_brake_graph,
    "speed-squared.svg": speed_squared,
    "door-torque.svg": door_torque,
    "inertia-distribution.svg": inertia_distribution,
    "centre-of-mass.svg": centre_of_mass,
    "three-metre-leg.svg": three_metre_leg,
    "w11-slide.svg": w11_slide,
    "w11-phases.svg": w11_phases,
    "navigation-delay.svg": navigation_delay,
    "control-feedback-loop.svg": control_feedback_loop,
    "body-frame-rotation.svg": body_frame_rotation,
}

HTML_CARDS = {
    "force-scale.svg": hb_bars("How small are the fan forces?", [
        ("One fan", 0.06, "0.06 N (6.1 g)", BLUE),
        ("Best net push", 0.181, "0.181 N (18.5 g)", GREEN),
        ("8 fans (scalar sum)", 0.48, "0.48 N (48.9 g)", ORANGE),
    ], 0.48, "Earth-weight equivalents shown in parentheses."),
    "thrust-envelope.svg": hb_bars("Maximum net force by direction", [
        ("Nose ±X", 0.181, "0.181 N", BLUE),
        ("±Z", 0.1222, "0.122 N", GREEN),
        ("Sideways ±Y", 0.0996, "0.100 N", ORANGE),
        ("Weakest diagonal", 0.071, "0.071 N", RED),
    ], 0.181, "2.55× ratio between strongest and weakest direction."),
    "acceleration-compare.svg": hb_bars("Same mass, different acceleration (m = 3.216 kg)", [
        ("Nose X", 0.05628, "0.0563 m/s²", BLUE),
        ("Z", 0.03794, "0.0379 m/s²", GREEN),
        ("Y", 0.03097, "0.0310 m/s²", GREEN),
        ("Weak diagonal", 0.02208, "0.0221 m/s²", ORANGE),
    ], 0.05628, "Ideal full translational cap."),
    "braking-distance.svg": hb_bars("Stopping distance from 0.25 m/s", [
        ("Nose X", 0.555, "0.555 m", GREEN),
        ("Z", 0.824, "0.824 m", BLUE),
        ("Y", 1.009, "1.009 m", ORANGE),
        ("Weakest diagonal", 1.415, "1.415 m", RED),
    ], 1.45, "d_stop = v² / (2a). Same speed, 2.55× longer stop."),
    "braking-force-budget.svg": hb_bars("Force required to stop from 0.25 m/s in 1 s", [
        ("Required for 1 s stop", 0.804, "0.804 N (impossible)", RED),
        ("Best nose push", 0.181, "0.181 N", BLUE),
        ("Weakest diagonal", 0.071, "0.071 N", ORANGE),
    ], 0.82, "Needs 4.44× more thrust than the strongest axis."),
    "rotation-axis.svg": hb_bars("Ideal 90° rest-to-rest turn time by axis", [
        ("Z (yaw)", 3.16, "3.16 s", GREEN),
        ("Y (pitch)", 4.40, "4.40 s", BLUE),
        ("X (roll)", 5.32, "5.32 s", ORANGE),
    ], 5.5, "Full single-axis torque, triangular profile."),
    "turn-times.svg": hb_bars("Turn times: full axes and Z torque shares", [
        ("X full", 5.32, "5.32 s", ORANGE),
        ("Y full", 4.40, "4.40 s", GREEN),
        ("Z full", 3.16, "3.16 s", BLUE),
        ("Z at 35%", 5.35, "5.35 s", ORANGE),
        ("Z at 80%", 3.54, "3.54 s", BLUE),
    ], 5.5, "Rest-to-rest triangular profiles."),
    "acceleration-ladder.svg": hb_bars("Measured vs modeled planning accelerations", [
        ("Full nose cap (X)", 0.0563, "0.0563 m/s²", BLUE),
        ("planner.MotionModel default", 0.0225, "0.0225 m/s²", ORANGE),
        ("Measured override (MODEL)", 0.010, "0.0100 m/s²", GREEN),
    ], 0.06, "Evidence over defaults (Module 1.3 principle)."),
    "disturbance-budget.svg": hb_bars("A disturbance can overpower weak braking", [
        ("Airflow (up to)", 0.027, "0.027 N", GREEN),
        ("Weak fan capacity", 0.071, "0.071 N", BLUE),
        ("Gravity pulse (approx. max)", 0.14, "0.140 N", RED),
        ("Nose fan capacity", 0.181, "0.181 N", BLUE),
    ], 0.181, "Magnitude comparison; net force depends on direction."),
    "sensor-bias.svg": hb_pair("Learn the offset when true motion is zero",
        ("Docked and still", ["True v ≈ 0", "Reading ≠ 0", "Average readings to estimate bias"], BLUE),
        ("While flying", ["Measured velocity", "− estimated bias", "Corrected velocity estimate"], GREEN),
        "Bias correction helps but does not remove every error."),
    "complete-model.svg": hb_quad("Four physical constraints the planner must respect", [
        ("Limited thrust", ["Acceleration and braking take time."], BLUE),
        ("Direction-dependent muscles", ["Orientation changes force capability."], ORANGE),
        ("Delayed estimates", ["Predict position and subtract bias."], GREEN),
        ("Disturbances", ["Leave margin for forces and torque."], RED),
    ], "A feasible trajectory respects the physical model, not just coordinates."),
}

if __name__ == "__main__":
    apply_upgrades(MD, IMG, "m21", SVG_GENS, HTML_CARDS, [])
