#!/usr/bin/env python3
"""Upgrade Module 2.3 (Vector Math) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_trio,
    svg_arc, svg_bot, svg_box, svg_line, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = Path(__file__).resolve().parents[2]
MD = DOCS / "source/part-02-robot-physics/module-2.3.md"
IMG = DOCS / "source/_static/images/module-2.3"


def vector_addition():
    body = "".join([
        svg_line(44, 108, 178, 108, BLUE, 2.2, arrow=True),
        svg_line(178, 108, 178, 28, GREEN, 2.2, arrow=True),
        svg_line(44, 108, 178, 28, ORANGE, 2.4, arrow=True),
        svg_txt(111, 126, "3 m east", 10.0, BLUE, 700, "middle"),
        svg_txt(186, 70, "4 m north", 10.0, GREEN, 700, "start"),
        svg_txt(94, 58, "5 m sum", 10.2, ORANGE, 700, "end"),
        svg_box(248, 34, 82, 68, "Tip-to-tail", "3²+4² = 5²", ORANGE),
    ])
    return svg_wrap(140, "Tip-to-tail addition: 3 m east + 4 m north", body)


def vector_subtraction():
    body = "".join([
        svg_bot(44, 52, 0, 12),
        f'<circle cx="152" cy="86" r="12" fill="{GREEN}" fill-opacity="0.18" stroke="{GREEN}" stroke-width="1.5"/>',
        svg_line(58, 56, 138, 82, ORANGE, 2.2, arrow=True),
        svg_txt(44, 28, "Robot p", 10.0, BLUE, 700, "middle"),
        svg_txt(152, 114, "Target c", 10.0, GREEN, 700, "middle"),
        svg_txt(106, 56, "e = c − p", 10.2, ORANGE, 700, "middle"),
        svg_box(188, 22, 142, 86, "e = (2, −0.3, 0.2)", "c = (3.2, 0.1, 1.0)", ORANGE),
        svg_txt(259, 92, "p = (1.2, 0.4, 0.8)", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(128, "Subtract position from target to get the error arrow", body)


def vector_scaling():
    body = "".join([
        svg_line(110, 74, 162, 48, BLUE, 2.0, arrow=True),
        svg_line(110, 74, 214, 22, GREEN, 2.2, arrow=True),
        svg_line(110, 74, 136, 61, ORANGE, 1.8, arrow=True),
        svg_line(110, 74, 58, 100, RED, 2.0, arrow=True),
        svg_txt(166, 52, "a", 10.0, BLUE, 700),
        svg_txt(218, 26, "2a", 10.0, GREEN, 700),
        svg_txt(136, 78, "0.5a", 10.0, ORANGE, 700),
        svg_txt(54, 114, "−a", 10.0, RED, 700, "end"),
        svg_box(242, 46, 88, 56, "0·a = (0,0,0)", "No dir.", MUTED),
    ])
    return svg_wrap(128, "Scaling stretches, shrinks or reverses a vector", body)


def norm_triangle():
    body = "".join([
        svg_line(46, 108, 136, 108, MUTED, 2.0),
        svg_line(136, 108, 136, 28, MUTED, 2.0),
        svg_line(46, 108, 136, 28, BLUE, 2.4, arrow=True),
        svg_txt(91, 124, "3 m", 10.2, "currentColor", 700, "middle"),
        svg_txt(144, 72, "4 m", 10.2, "currentColor", 700, "start"),
        svg_txt(76, 60, "5 m", 10.5, BLUE, 700, "end"),
        svg_box(190, 26, 140, 82, "3D norm", "√(x² + y² + z²)", BLUE),
        svg_txt(260, 92, "Always ≥ 0", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(136, "Pythagoras measures the arrow length", body)


def unit_vector():
    body = "".join([
        svg_line(34, 108, 112, 26, BLUE, 2.2, arrow=True),
        svg_line(34, 108, 52, 89, ORANGE, 2.8, arrow=True),
        svg_txt(116, 30, "(3, 4)", 10.0, BLUE, 700),
        svg_txt(62, 92, "unit", 10.0, ORANGE, 700),
        svg_box(176, 18, 154, 42, "Normalize", "(3,4,0)/5 = (0.6,0.8,0)", ORANGE),
        svg_box(176, 70, 154, 42, "Scale to 0.25", "(0.15, 0.20, 0)", GREEN),
    ])
    return svg_wrap(128, "Normalize, then choose any desired magnitude", body)


def position_prediction():
    body = "".join([
        svg_bot(42, 58, 0, 13),
        svg_line(60, 58, 118, 58, BLUE, 2.2, arrow=True),
        svg_bot(138, 58, 0, 13),
        svg_txt(42, 86, "Reported", 10.0, "currentColor", 500, "middle"),
        svg_txt(138, 86, "Predicted", 10.0, GREEN, 700, "middle"),
        svg_txt(90, 44, "v × 0.1 s", 10.0, BLUE, 700, "middle"),
        svg_box(180, 20, 150, 86, "World coords", "p̂ = (1.02, .49, .805) m", GREEN),
        svg_txt(255, 92, "Constant v assumed", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(118, "Predict position by adding velocity × time", body)


def dot_shadow():
    body = "".join([
        svg_line(34, 106, 174, 106, MUTED, 1.4, arrow=True),
        svg_line(34, 106, 86, 26, BLUE, 2.2, arrow=True),
        svg_line(86, 26, 86, 106, MUTED, 1.2, dash=True),
        svg_line(34, 106, 86, 106, GREEN, 2.8, arrow=True),
        svg_arc(34, 106, 28, 0, 60, ORANGE),
        svg_txt(68, 96, "60°", 10.0, ORANGE, 700),
        svg_txt(62, 124, "5 N", 10.0, GREEN, 700, "middle"),
        svg_txt(92, 66, "8.66 N", 10.0, "currentColor", 500),
        svg_txt(52, 52, "10 N", 10.0, BLUE, 700, "end"),
        svg_box(192, 26, 138, 80, "10 cos 60° = 5 N", "Projection along path", GREEN),
    ])
    return svg_wrap(138, "The dot with a unit direction is a signed shadow", body)


def dot_signs():
    items = [("Positive", 28, 18, "Forward", GREEN), ("Zero", 0, 26, "90°", BLUE), ("Negative", -28, 18, "Backward", RED)]
    parts = []
    for i, (lab, dx, dy, sub, col) in enumerate(items):
        x = 8 + i * 110
        cx, cy = x + 52, 66
        parts.append(f'<rect x="{x}" y="12" width="104" height="104" rx="6" fill="{col}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>')
        parts.append(svg_txt(cx, 28, lab, 10.2, col, 700, "middle"))
        parts.append(svg_line(cx, cy, cx + 34, cy, MUTED, 1.4, arrow=True))
        parts.append(svg_line(cx, cy, cx + dx, cy - dy, col, 2.2, arrow=True))
        parts.append(svg_txt(cx, 104, sub, 10.0, "currentColor", 500, "middle"))
    return svg_wrap(126, "Sign of the dot product tells us alignment", "".join(parts))


def dot_angle():
    body = "".join([
        svg_line(34, 108, 152, 108, MUTED, 1.3, arrow=True),
        svg_line(34, 108, 126, 62, BLUE, 2.2, arrow=True),
        svg_line(34, 108, 72, 24, GREEN, 2.2, arrow=True),
        svg_arc(34, 108, 38, 27, 66, ORANGE),
        svg_txt(80, 74, "45°", 10.2, ORANGE, 700),
        svg_txt(130, 62, "a=(2,1)", 10.0, BLUE, 700),
        svg_txt(76, 28, "b=(1,3)", 10.0, GREEN, 700),
        svg_box(190, 22, 140, 86, "cos θ = 5 / √50", "≈ 0.7071 → 45°", ORANGE),
    ])
    return svg_wrap(128, "From components to the angle", body)


def clamp_guard():
    body = "".join([
        svg_line(24, 58, 316, 58, MUTED, 1.3),
        f'<rect x="54" y="48" width="212" height="20" rx="4" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}" stroke-width="1.3"/>',
        svg_txt(54, 84, "−1", 10.0, "currentColor", 700, "middle"),
        svg_txt(266, 84, "+1", 10.0, "currentColor", 700, "middle"),
        f'<circle cx="292" cy="58" r="5" fill="{RED}"/>',
        svg_txt(292, 34, "1.0000000002", 10.0, RED, 700, "end"),
        svg_txt(160, 62, "Valid acos domain", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 108, "Clamp tiny round-off to ±1 before acos", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(122, "Clamp a normalized dot before inverse cosine", body)


def centering_geometry():
    body = "".join([
        svg_bot(116, 30, 90, 12),
        svg_line(116, 44, 116, 112, BLUE, 2.0, arrow=True),
        f'<circle cx="88" cy="112" r="5" fill="{GREEN}"/>',
        svg_line(116, 30, 88, 112, GREEN, 2.0, arrow=True),
        svg_txt(126, 62, "10.2°", 10.2, ORANGE, 700),
        svg_txt(54, 116, "Marker", 10.0, GREEN, 700, "middle"),
        svg_txt(126, 98, "0.50 m", 10.0, "currentColor", 500),
        svg_box(188, 22, 142, 92, "f · unit = 0.9842", "acos → 10.204°", ORANGE),
        svg_txt(259, 98, "Lateral offset 9 cm", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(130, "The camera is near the marker but not centered", body)


def leg_progress():
    body = "".join([
        svg_line(24, 86, 316, 86, BLUE, 2.4, arrow=True),
        svg_bot(170, 34, 0, 11),
        svg_line(170, 46, 170, 86, ORANGE, 1.8, arrow=True, dash=True),
        f'<circle cx="170" cy="86" r="4" fill="{GREEN}"/>',
        svg_txt(24, 104, "Start", 10.0, "currentColor", 600, "start"),
        svg_txt(316, 104, "End", 10.0, GREEN, 700, "end"),
        svg_txt(178, 66, "5 cm cross", 10.0, ORANGE, 700),
        svg_txt(170, 124, "Progress = 1.58 m of 3.16 m", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(136, "Projection ignores the cross-track component", body)


def lead_limit():
    body = "".join([
        svg_line(22, 66, 318, 66, MUTED, 1.4, dash=True),
        f'<circle cx="76" cy="66" r="5" fill="{BLUE}"/>',
        f'<circle cx="192" cy="66" r="5" fill="{GREEN}"/>',
        f'<circle cx="268" cy="66" r="5" fill="{RED}"/>',
        svg_line(76, 40, 266, 40, RED, 1.6, arrow=True),
        svg_txt(170, 30, "15 cm requested", 10.0, RED, 700, "middle"),
        svg_line(76, 92, 190, 92, GREEN, 1.6, arrow=True),
        svg_txt(134, 108, "10 cm cap", 10.0, GREEN, 700, "middle"),
        svg_txt(76, 82, "1.50 m", 10.0, BLUE, 600, "middle"),
        svg_txt(268, 82, "1.65 m", 10.0, RED, 600, "middle"),
    ])
    return svg_wrap(122, "Limit reference lead using projected distance", body)


def lever_arm():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Near bolt", 10.2, "currentColor", 700, "middle"),
        f'<rect x="26" y="60" width="120" height="8" rx="2" fill="{MUTED}" opacity="0.5"/>',
        f'<circle cx="30" cy="64" r="5" fill="currentColor"/>',
        svg_line(54, 98, 54, 72, RED, 2.0, arrow=True),
        svg_txt(86, 114, "Small r", 10.0, "currentColor", 600, "middle"),
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{GREEN}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Far from bolt", 10.2, GREEN, 700, "middle"),
        f'<rect x="194" y="60" width="120" height="8" rx="2" fill="{MUTED}" opacity="0.5"/>',
        f'<circle cx="198" cy="64" r="5" fill="currentColor"/>',
        svg_line(302, 98, 302, 72, RED, 2.0, arrow=True),
        svg_txt(254, 114, "More torque", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(138, "The same force creates more torque farther from the pivot", body)


def cross_axis():
    body = "".join([
        svg_line(66, 94, 152, 94, BLUE, 2.2, arrow=True),
        svg_line(66, 94, 66, 22, GREEN, 2.2, arrow=True),
        f'<circle cx="66" cy="94" r="10" fill="#fff" stroke="{ORANGE}" stroke-width="1.8"/>',
        f'<circle cx="66" cy="94" r="3" fill="{ORANGE}"/>',
        svg_arc(66, 94, 32, 0, 90, ORANGE),
        svg_txt(154, 98, "+X", 10.0, BLUE, 700),
        svg_txt(76, 26, "+Y", 10.0, GREEN, 700),
        svg_txt(66, 122, "+Z out of page", 10.0, ORANGE, 700, "middle"),
        svg_box(192, 24, 138, 80, "Right-hand rule", "a × b = (0, 0, 1)", ORANGE),
    ])
    return svg_wrap(134, "Right-hand rule: +X × +Y = +Z", body)


def cross_area():
    body = "".join([
        f'<polygon points="34,104 128,104 166,38 72,38" fill="{GREEN}" fill-opacity="0.18" stroke="{GREEN}" stroke-width="1.4"/>',
        svg_line(34, 104, 128, 104, BLUE, 2.2, arrow=True),
        svg_line(34, 104, 72, 38, ORANGE, 2.2, arrow=True),
        svg_txt(81, 122, "Base |a|", 10.0, BLUE, 700, "middle"),
        svg_txt(44, 66, "b", 10.0, ORANGE, 700, "end"),
        svg_box(190, 26, 140, 80, "Area = |a||b|sinθ", "Max at 90° · 0 at 0°", GREEN),
    ])
    return svg_wrap(136, "Cross magnitude equals the parallelogram area", body)


def cross_order():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{GREEN}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "a × b = +Z", 10.2, GREEN, 700, "middle"),
        svg_line(58, 78, 118, 78, BLUE, 2.0, arrow=True),
        svg_line(58, 78, 58, 38, GREEN, 2.0, arrow=True),
        f'<circle cx="58" cy="78" r="8" fill="#fff" stroke="{ORANGE}" stroke-width="1.6"/><circle cx="58" cy="78" r="2.5" fill="{ORANGE}"/>',
        svg_txt(86, 112, "Out of page", 10.0, ORANGE, 600, "middle"),
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{RED}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "b × a = −Z", 10.2, RED, 700, "middle"),
        svg_line(226, 78, 286, 78, BLUE, 2.0, arrow=True),
        svg_line(226, 78, 226, 38, GREEN, 2.0, arrow=True),
        f'<circle cx="226" cy="78" r="8" fill="#fff" stroke="{RED}" stroke-width="1.6"/>',
        svg_line(222, 74, 230, 82, RED, 1.4), svg_line(222, 82, 230, 74, RED, 1.4),
        svg_txt(254, 112, "Into page", 10.0, RED, 600, "middle"),
    ])
    return svg_wrap(138, "Reversing the cross-product order reverses the axis", body)


def dot_cross_graph():
    cos_pts = [(d, math.cos(math.radians(d))) for d in range(0, 181, 5)]
    sin_pts = [(d, math.sin(math.radians(d))) for d in range(0, 181, 5)]
    return svg_plot(
        "Dot and cross for unit vectors",
        [("Dot = cos θ", cos_pts, BLUE), ("Cross = sin θ", sin_pts, ORANGE)],
        180, 1.1, [0, 45, 90, 135, 180], [-1, 0, 1],
        "Angle θ (degrees)", "Value", ymin=-1.1,
    )


def fan_geometry():
    body = "".join([
        f'<circle cx="88" cy="74" r="46" fill="{BLUE}" fill-opacity="0.10" stroke="{BLUE}" stroke-width="1.4"/>',
        f'<circle cx="94" cy="68" r="3.5" fill="{RED}"/>',
        svg_line(94, 68, 128, 40, ORANGE, 1.8, arrow=True),
        svg_line(128, 40, 102, 54, BLUE, 2.0, arrow=True),
        svg_txt(132, 34, "Fan 0", 10.0, ORANGE, 700),
        svg_txt(88, 136, "r₀ = POS₀ − CG", 10.0, "currentColor", 600, "middle"),
        svg_box(188, 22, 142, 92, "ARM₀ = r₀ × VEC₀", "Lever arm from CG", BLUE),
    ])
    return svg_wrap(148, "Fan torque uses the lever arm from the centre of mass", body)


def fan0_torque():
    # Signed bars around x=170 (scale 48 px per mN*m)
    rows = [("X", -0.721, BLUE), ("Y", -1.171, GREEN), ("Z", 2.023, ORANGE)]
    parts = [svg_line(170, 18, 170, 114, MUTED, 1.4), svg_txt(170, 128, "0 mN·m", 10.0, "currentColor", 600, "middle")]
    for i, (lab, v, col) in enumerate(rows):
        y = 26 + i * 30
        bw = abs(v) * 44
        bx = 170 if v >= 0 else 170 - bw
        parts.append(svg_txt(16, y + 14, lab, 10.2, "currentColor", 700))
        parts.append(f'<rect x="{bx:.1f}" y="{y}" width="{bw:.1f}" height="18" rx="3" fill="{col}"/>')
        tx = bx + bw + 5 if v >= 0 else bx - 5
        parts.append(svg_txt(tx, y + 13, f"{v:+.3f}", 10.0, col, 700, "start" if v >= 0 else "end"))
    return svg_wrap(138, "Fan 0 torque components at 0.06 N", "".join(parts))


def opposite_fans():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{GREEN}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "r × F = +Z", 10.2, GREEN, 700, "middle"),
        svg_line(46, 78, 114, 78, BLUE, 2.0, arrow=True),
        svg_line(114, 78, 114, 42, RED, 2.0, arrow=True),
        svg_txt(86, 112, "Same +Z torque", 10.0, GREEN, 600, "middle"),
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{GREEN}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "(−r) × (−F) = +Z", 10.2, GREEN, 700, "middle"),
        svg_line(294, 62, 226, 62, BLUE, 2.0, arrow=True),
        svg_line(226, 62, 226, 98, RED, 2.0, arrow=True),
        svg_txt(254, 112, "Same +Z torque", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(138, "Reverse both inputs and the cross product keeps its sign", body)


def contact_slip():
    body = "".join([
        f'<rect x="16" y="20" width="16" height="100" rx="2" fill="{SLATE}"/>',
        svg_txt(24, 14, "Wall", 10.0, "currentColor", 600, "middle"),
        svg_line(86, 106, 148, 106, MUTED, 1.5, arrow=True),
        svg_line(86, 106, 56, 38, BLUE, 2.2, arrow=True),
        svg_line(86, 106, 56, 106, RED, 1.8, arrow=True),
        svg_line(86, 106, 86, 38, GREEN, 2.0, arrow=True),
        svg_txt(52, 34, "vc", 10.0, BLUE, 700, "end"),
        svg_txt(94, 48, "vt (slip)", 10.0, GREEN, 700),
        svg_box(188, 28, 142, 76, "vt · n = 0", "Normal part removed", GREEN),
    ])
    return svg_wrap(132, "Subtract the wall-normal velocity to isolate slip", body)


def shortest_arc():
    body = "".join([
        svg_bot(68, 92, 0, 12),
        svg_line(68, 92, 148, 92, BLUE, 2.2, arrow=True),
        svg_line(68, 92, 68, 24, GREEN, 2.2, arrow=True),
        svg_arc(68, 92, 36, 0, 90, ORANGE),
        svg_txt(110, 62, "90°", 10.2, ORANGE, 700),
        svg_txt(148, 108, "u = +X", 10.0, BLUE, 700, "end"),
        svg_txt(76, 30, "v = +Y", 10.0, GREEN, 700),
        svg_box(190, 24, 140, 86, "u × v = (0,0,1)", "q ≈ [0, 0, .707, .707]", ORANGE),
    ])
    return svg_wrap(128, "Cross gives the swing axis; dot gives the angle", body)


SVG_GENS = {
    "vector-addition.svg": vector_addition,
    "vector-subtraction.svg": vector_subtraction,
    "vector-scaling.svg": vector_scaling,
    "norm-triangle.svg": norm_triangle,
    "unit-vector.svg": unit_vector,
    "position-prediction.svg": position_prediction,
    "dot-shadow.svg": dot_shadow,
    "dot-signs.svg": dot_signs,
    "dot-angle.svg": dot_angle,
    "clamp-guard.svg": clamp_guard,
    "centering-geometry.svg": centering_geometry,
    "leg-progress.svg": leg_progress,
    "lead-limit.svg": lead_limit,
    "lever-arm.svg": lever_arm,
    "cross-axis.svg": cross_axis,
    "cross-area.svg": cross_area,
    "cross-order.svg": cross_order,
    "dot-cross-graph.svg": dot_cross_graph,
    "fan-geometry.svg": fan_geometry,
    "fan0-torque.svg": fan0_torque,
    "opposite-fans.svg": opposite_fans,
    "contact-slip.svg": contact_slip,
    "shortest-arc.svg": shortest_arc,
}

HTML_CARDS = {
    "scalar-vector.svg": hb_pair("Scalar vs vector",
        ("Scalar", ["Magnitude only", "e.g. mass 3.216 kg, speed 0.25 m/s"], BLUE),
        ("Vector", ["Magnitude + direction", "e.g. velocity, force, position"], GREEN)),
    "frame-reminder.svg": hb_pair("Same force, different coordinate descriptions",
        ("Body frame", ["(0.05, 0, 0) N"], ORANGE),
        ("World frame (90° yaw)", ["(0, 0.05, 0) N"], BLUE),
        "Magnitude and physical arrow never change."),
    "operation-map.svg": hb_trio("Seven tools and their output types", [
        ("Add / sub / scale", ["Vector → vector"], BLUE),
        ("Norm / dot", ["Vector → scalar"], GREEN),
        ("Unit / cross", ["Vector → vector"], ORANGE),
    ], "Match units and frames before combining."),
    "centering-steps.svg": hb_chain("From positions to camera centering angle", [
        ("Subtract", ["marker − robot"], BLUE),
        ("Normalize", ["unit view"], ORANGE),
        ("Dot", ["f · u = 0.9842"], GREEN),
        ("acos", ["10.204°"], GREEN),
    ], "Source assigns Lv2 to this example."),
    "fan0-steps.svg": hb_trio("Fan 0 cross product (r₀ × VEC₀)", [
        ("X component", ["−0.012023 m"], BLUE),
        ("Y component", ["−0.019519 m"], GREEN),
        ("Z component", ["+0.033716 m"], ORANGE),
    ], "Multiply ARM (m) by fan force (N) to get torque (N·m)."),
    "torque-capacity.svg": hb_bars("Reported pure-axis torque capacity", [
        ("X: 4 selected fans", 3.027, "3.027 mN·m", BLUE),
        ("Y: 4 selected fans", 4.548, "4.548 mN·m", GREEN),
        ("Z: 4 selected fans", 8.190, "8.190 mN·m", ORANGE),
    ], 8.2, "Same fan limit; different projected torque arms."),
    "turn-compare.svg": hb_pair("Torque affects angular acceleration and turn time",
        ("X-axis turn", ["τ = 3.027 mN·m", "α ≈ 0.2222 rad/s²", "90° ideal turn ≈ 5.32 s"], BLUE),
        ("Z-axis turn", ["τ = 8.190 mN·m", "α ≈ 0.6273 rad/s²", "90° ideal turn ≈ 3.16 s"], GREEN),
        "Rest-to-rest symmetric turn: time ∝ 1/√α."),
    "mission-map.svg": hb_trio("One small vector library, many mission tasks", [
        ("Position / error", ["Predict: p + v·dt", "Error: c − p, norm"], BLUE),
        ("Align / progress", ["Centering: dot + acos", "Leg progress: dot"], GREEN),
        ("Torque / contact", ["Fan torque: r × F", "Slip: remove normal"], ORANGE),
    ]),
    "mental-model.svg": hb_trio("Six primitive operations and normalization", [
        ("Move", ["Add / subtract", "Scale, norm, unit"], BLUE),
        ("Align", ["Dot, projection", "Angle via acos"], GREEN),
        ("Turn", ["Cross, lever arm", "Right-hand rule"], ORANGE),
    ]),
    "next-quaternion.svg": hb_chain("Next: why a 90° turn has four numbers", [
        ("Axis", ["(0, 0, 1)"], BLUE),
        ("Angle", ["90° (dot + acos)"], GREEN),
        ("Quaternion", ["[0, 0, .7071, .7071]"], ORANGE),
    ], "Module 2.4 explains quaternion construction and composition."),
}

if __name__ == "__main__":
    apply_upgrades(MD, IMG, "m23", SVG_GENS, HTML_CARDS, [])
