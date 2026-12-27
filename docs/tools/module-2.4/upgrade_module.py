#!/usr/bin/env python3
"""Upgrade Module 2.4 (Quaternions) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_trio,
    svg_arc, svg_bot, svg_box, svg_fview, svg_line, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = Path(__file__).resolve().parents[2]
MD = DOCS / "source/part-02-robot-physics/module-2.4.md"
IMG = DOCS / "source/_static/images/module-2.4"


def _arrow(x: float, y: float, deg: float, r: float, col: str, sw: float = 2.1) -> str:
    t = math.radians(deg)
    return svg_line(x, y, x + r * math.cos(t), y - r * math.sin(t), col, sw, arrow=True)


def _axis_dot(x: float, y: float, col: str = RED, r: float = 6.0) -> str:
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#fff" stroke="{col}" stroke-width="1.5"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{col}"/>'
    )


def _grid_box(x: float, y: float, w: float, h: float) -> str:
    parts = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45" stroke-width="1.0"/>']
    for gx in range(int(x) + 28, int(x + w), 28):
        parts.append(f'<line x1="{gx}" y1="{y+4:.1f}" x2="{gx}" y2="{y+h-4:.1f}" stroke="{MUTED}" stroke-opacity="0.18" stroke-width="0.8"/>')
    for gy in range(int(y) + 28, int(y + h), 28):
        parts.append(f'<line x1="{x+4:.1f}" y1="{gy}" x2="{x+w-4:.1f}" y2="{gy}" stroke="{MUTED}" stroke-opacity="0.18" stroke-width="0.8"/>')
    return "".join(parts)


# ---------------------------------------------------------------------------
# 20 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def position_attitude():
    body = "".join([
        _grid_box(10, 12, 152, 118),
        _grid_box(178, 12, 152, 118),
        svg_txt(86, 28, "Pos (1, 2, 3) m", 10.0, "currentColor", 700, "middle"),
        svg_txt(254, 28, "Pos (1, 2, 3) m", 10.0, "currentColor", 700, "middle"),
        svg_bot(76, 74, 0, 13),
        _arrow(76, 74, 0, 40, BLUE, 2.1),
        svg_bot(254, 82, -90, 13),
        _arrow(254, 82, 90, 34, BLUE, 2.1),
        svg_txt(86, 118, "Camera +X", 10.0, BLUE, 700, "middle"),
        svg_txt(254, 118, "Camera +Y", 10.0, BLUE, 700, "middle"),
        svg_txt(170, 146, "Only attitude changes; position stays fixed.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(156, "Same position does not mean same orientation", body)


def rotation_invariants():
    body = "".join([
        _grid_box(10, 12, 152, 126),
        _grid_box(178, 12, 152, 126),
        svg_txt(86, 27, "Before: |v| = 5", 10.0, "currentColor", 700, "middle"),
        svg_txt(254, 27, "After: |Rv| = 5", 10.0, "currentColor", 700, "middle"),
        # Left: origin (58, 112), v=(3,4) -> (+42,-56), +X -> (+56,0)
        svg_line(58, 112, 100, 56, BLUE, 2.2, arrow=True),
        svg_line(58, 112, 114, 112, GREEN, 2.0, arrow=True),
        svg_txt(104, 52, "(3, 4)", 10.0, BLUE, 700),
        svg_txt(116, 124, "+X", 10.0, GREEN, 700, "middle"),
        # Right: origin (268, 112), Rv=(-4,3) -> (-56,-42), +X -> (0,-56)
        svg_line(268, 112, 212, 70, BLUE, 2.2, arrow=True),
        svg_line(268, 112, 268, 56, GREEN, 2.0, arrow=True),
        svg_txt(206, 62, "(−4, 3)", 10.0, BLUE, 700, "middle"),
        svg_txt(274, 56, "+X'", 10.0, GREEN, 700),
        svg_txt(170, 154, "Both vector and +X rotate by +90°.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(164, "A proper rotation preserves lengths and angles", body)


def gimbal_lock():
    body = "".join([
        _grid_box(10, 12, 146, 136),
        svg_line(82, 122, 82, 30, BLUE, 2.4, arrow=True),
        svg_line(82, 46, 82, 134, RED, 2.2, arrow=True),
        f'<circle cx="82" cy="82" r="18" fill="{BLUE}" fill-opacity="0.16" stroke="{MUTED}" stroke-width="1.3"/>',
        svg_arc(82, 82, 27, 25, 155, ORANGE),
        svg_txt(82, 25, "Axes aligned", 10.0, "currentColor", 700, "middle"),
        svg_txt(94, 48, "Yaw +Z", 10.0, BLUE, 700),
        svg_txt(94, 128, "Roll −Z", 10.0, RED, 700),
        svg_box(168, 20, 162, 54, "Case A: same pose", "30° / 90° / 10°", BLUE),
        svg_box(168, 86, 162, 54, "Case B: same pose", "50° / 90° / 30°", GREEN),
        svg_txt(170, 162, "Both have yaw − roll = 20° at pitch 90°.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(172, "Pitch +90°: yaw and roll share an axis line", body)


def angle_wrap():
    cx, cy, r = 90.0, 82.0, 48.0
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MUTED}" stroke-opacity="0.5" stroke-width="1.3"/>',
        svg_line(cx, cy, cx - r, cy - 3, BLUE, 1.8, arrow=True),
        svg_line(cx, cy, cx - r, cy + 3, GREEN, 1.8, arrow=True),
        svg_arc(cx, cy, 38, 173, -173, RED),
        svg_arc(cx, cy, 56, 170, 190, GREEN),
        svg_txt(35, 58, "+179°", 10.0, BLUE, 700, "middle"),
        svg_txt(35, 114, "−179°", 10.0, GREEN, 700, "middle"),
        svg_txt(126, 86, "0°", 10.0, MUTED, 600),
        svg_box(168, 22, 162, 52, "Naive route", "Via 0°: −358°", RED),
        svg_box(168, 88, 162, 52, "Shortest route", "Cross ±180°: +2°", GREEN),
        svg_txt(170, 158, "Endpoints sit only 2° apart on the circle.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(168, "179° to −179°: take the short route", body)


def axis_angle():
    body = "".join([
        f'<circle cx="88" cy="78" r="44" fill="{BLUE}" fill-opacity="0.14" stroke="{BLUE}" stroke-width="1.5"/>',
        svg_line(88, 134, 88, 20, RED, 2.2, arrow=True),
        f'<path d="M52 72 C52 50 124 50 124 72 C124 92 52 92 52 72" fill="none" stroke="{ORANGE}" stroke-width="1.8" marker-end="url(#ao)"/>',
        svg_txt(98, 26, "+Z axis", 10.0, RED, 700),
        svg_txt(88, 106, "Turn θ", 10.2, ORANGE, 700, "middle"),
        svg_box(162, 18, 168, 118, "Normalize the axis", "Raw (0, 0, 5), len 5", BLUE),
        svg_txt(246, 98, "Unit û = (0, 0, 1)", 10.0, "currentColor", 600, "middle"),
        svg_txt(246, 116, "Choose θ = 90°", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 154, "Right-hand rule: +Z turns +X toward +Y.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(164, "Axis direction + angle amount", body)


def double_cover():
    cx, cy, r = 90.0, 82.0, 48.0
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MUTED}" stroke-opacity="0.5" stroke-width="1.3"/>',
        svg_arc(cx, cy, r, 0, 179, BLUE),
        svg_arc(cx, cy, r, 180, 359, GREEN),
        f'<circle cx="{cx+r}" cy="{cy}" r="4" fill="{BLUE}"/>',
        f'<circle cx="{cx}" cy="{cy-r}" r="4" fill="{ORANGE}"/>',
        f'<circle cx="{cx-r}" cy="{cy}" r="4" fill="{RED}"/>',
        f'<circle cx="{cx}" cy="{cy+r}" r="4" fill="{ORANGE}"/>',
        svg_txt(cx + r, cy - 10, "0°/720°", 10.0, BLUE, 700, "middle"),
        svg_txt(cx, cy - r - 8, "180°", 10.0, ORANGE, 700, "middle"),
        svg_txt(cx - r - 4, cy + 4, "360°", 10.0, RED, 700, "end"),
        svg_txt(cx, cy + r + 14, "540°", 10.0, ORANGE, 700, "middle"),
        svg_box(168, 22, 162, 114, "Same attitude", "0°: [0,0,0, 1]", BLUE),
        svg_txt(249, 92, "360°: [0,0,0,−1]", 10.0, RED, 600, "middle"),
        svg_txt(249, 108, "720°: [0,0,0, 1]", 10.0, GREEN, 600, "middle"),
        svg_txt(249, 124, "q and −q match", 10.0, "currentColor", 700, "middle"),
        svg_txt(170, 162, "(w, z) slice of S³; turn = 2 × slice angle.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(172, "Continuous Z turn: 360° flips sign, 720° returns", body)


def normalization():
    cx, cy, r = 74.0, 96.0, 44.0
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MUTED}" stroke-opacity="0.55" stroke-width="1.3"/>',
        svg_line(cx, cy, cx + 31, cy - 31, BLUE, 2.1, arrow=True),
        svg_line(cx, cy, cx + 48, cy - 48, RED, 1.9, arrow=True),
        f'<circle cx="{cx+31}" cy="{cy-31}" r="3.6" fill="{BLUE}"/>',
        f'<circle cx="{cx+48}" cy="{cy-48}" r="3.6" fill="{RED}"/>',
        svg_txt(116, 40, "Norm > 1", 10.0, RED, 700, "middle"),
        svg_txt(110, 82, "Unit", 10.0, BLUE, 700),
        svg_box(156, 26, 174, 104, "Example: norm 1.02", "Divide all by 1.02", GREEN),
        svg_txt(243, 94, "Before: scale 1.0404", 10.0, RED, 600, "middle"),
        svg_txt(243, 112, "After: scale 1.0000", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 152, "2D slice of the 4D unit quaternion sphere.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(162, "Normalize to bring the quaternion back to unit length", body)


def two_turns():
    items = [
        (56.0, 0.0, "Start +X"),
        (170.0, 90.0, "1st: +Y"),
        (284.0, 180.0, "2nd: −X"),
    ]
    parts = []
    for x, ang, lab in items:
        parts.append(svg_bot(x, 56, -ang, 14))
        parts.append(_arrow(x, 56, ang, 34, BLUE, 2.0))
        parts.append(svg_txt(x, 104, lab, 10.0, "currentColor", 700, "middle"))
    parts.append(svg_line(98, 56, 126, 56, MUTED, 1.8, arrow=True))
    parts.append(svg_line(212, 56, 240, 56, MUTED, 1.8, arrow=True))
    parts.append(svg_txt(170, 126, "[0, 0, s, c] ⊗ [0, 0, s, c] = [0, 0, 1, 0]", 10.0, BLUE, 600, "middle"))
    return svg_wrap(138, "Two Z90 turns make Z180", "".join(parts))


def sandwich_worked():
    cols = [
        (58.0, 0.0, "Input", "[1,0,0,0]", BLUE),
        (170.0, 45.0, "Left only", "[c,s,0,0]", ORANGE),
        (282.0, 90.0, "Sandwich", "[0,1,0,0]", GREEN),
    ]
    parts = []
    for x, ang, lab, val, col in cols:
        parts.append(f'<rect x="{x-48:.1f}" y="12" width="96" height="106" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>')
        parts.append(svg_txt(x, 28, lab, 10.2, col, 700, "middle"))
        parts.append(_arrow(x - 12 if ang == 0 else x - 10, 74, ang, 32, col, 2.2))
        parts.append(svg_txt(x, 108, val, 10.0, "currentColor", 600, "middle"))
    parts.append(svg_txt(170, 136, "Left product turns 45°; sandwich finishes 90°.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(146, "A single product is not a full vector rotation", "".join(parts))


def rodrigues():
    cx, cy, r = 74.0, 80.0, 46.0
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MUTED}" stroke-opacity="0.5" stroke-width="1.3"/>',
        svg_line(cx, cy, cx + 42, cy, MUTED, 1.9, arrow=True),
        svg_line(cx, cy, cx + 30, cy - 30, GREEN, 2.3, arrow=True),
        svg_arc(cx, cy, 24, 0, 45, ORANGE),
        _axis_dot(cx, cy, RED, 6),
        svg_txt(cx + 46, cy + 4, "v⊥", 10.0, MUTED, 700),
        svg_txt(cx + 34, cy - 32, "v′⊥", 10.0, GREEN, 700),
        svg_txt(cx, 142, "Axis û out of plane", 10.0, RED, 700, "middle"),
        svg_box(156, 20, 174, 114, "Three terms (θ = 45°)", "v cosθ + (û×v) sinθ", BLUE),
        svg_txt(243, 94, "+ û(û·v)(1 − cosθ)", 10.0, "currentColor", 600, "middle"),
        svg_txt(243, 114, "Double-angle form", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(154, "Rodrigues: parallel component stays, perpendicular turns", body)


def attitude_distance():
    cx, cy, r = 68.0, 102.0, 48.0
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MUTED}" stroke-opacity="0.5" stroke-width="1.3"/>',
        svg_line(cx, cy, cx + r, cy, BLUE, 2.1, arrow=True),
        svg_line(cx, cy, cx + 34, cy - 34, GREEN, 2.1, arrow=True),
        svg_arc(cx, cy, 30, 0, 45, ORANGE),
        svg_txt(cx + r + 5, cy + 4, "a", 10.2, BLUE, 700),
        svg_txt(cx + 38, cy - 36, "b", 10.2, GREEN, 700),
        svg_txt(cx + 35, cy - 11, "45°", 10.0, ORANGE, 700),
        svg_box(148, 22, 182, 118, "Z90 from identity", "dot = √2/2 → 45° in 4D", BLUE),
        svg_txt(239, 98, "Physical = 2 × 45° = 90°", 10.0, GREEN, 700, "middle"),
        svg_txt(239, 116, "Use |a · b| for q ≡ −q", 10.0, "currentColor", 500, "middle"),
        svg_txt(170, 162, "Quaternion arc angle is half the physical turn.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(172, "Quaternion arc angle is half the physical attitude distance", body)


def rotation_vector():
    body = "".join([
        svg_line(36, 104, 36, 26, BLUE, 2.8, arrow=True),
        svg_txt(46, 34, "+Z", 10.2, BLUE, 700),
        svg_txt(46, 66, "1.5708 rad", 10.0, "currentColor", 600),
        svg_txt(46, 82, "(Z90°)", 10.0, MUTED, 500),
        svg_line(136, 40, 136, 104, RED, 2.8, arrow=True),
        svg_txt(146, 102, "−Z", 10.2, RED, 700),
        svg_txt(146, 66, "0.1745 rad", 10.0, "currentColor", 600),
        svg_txt(146, 82, "(−10°)", 10.0, MUTED, 500),
        svg_box(224, 24, 106, 86, "Z350°", "Shortest: −10°", ORANGE),
        svg_txt(277, 94, "(0, 0, −0.1745)", 10.0, "currentColor", 500, "middle"),
        svg_txt(170, 130, "Lengths illustrative; rotvec = axis × radians.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(140, "Rotation vector = axis × shortest angle", body)


def arc_chord():
    cx, cy, r = 64.0, 118.0, 62.0
    bx, by = cx + r * math.cos(math.radians(85)), cy - r * math.sin(math.radians(85))
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MUTED}" stroke-opacity="0.45" stroke-width="1.2"/>',
        svg_line(cx, cy, cx + r, cy, MUTED, 1.1),
        svg_line(cx, cy, bx, by, MUTED, 1.1),
        svg_line(cx + r, cy, bx, by, RED, 1.9),
        svg_arc(cx, cy, r, 0, 85, BLUE),
        f'<circle cx="{cx+r}" cy="{cy}" r="3.6" fill="{GREEN}"/>',
        f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="3.6" fill="{GREEN}"/>',
        svg_txt(cx + r + 6, cy + 4, "a", 10.2, GREEN, 700),
        svg_txt(bx + 7, by + 2, "b", 10.2, GREEN, 700),
        svg_txt(94, 80, "Chord", 10.0, RED, 700),
        svg_txt(116, 62, "Arc", 10.0, BLUE, 700),
        svg_box(164, 26, 166, 98, "Nlerp vs Slerp", "Nlerp projects chord", BLUE),
        svg_txt(247, 94, "back to unit sphere.", 10.0, "currentColor", 500, "middle"),
        svg_txt(247, 110, "Slerp = equal arc steps.", 10.0, GREEN, 600, "middle"),
        svg_txt(170, 198, "2D great-circle plane through a and b.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(208, "Interpolate on the arc, not along the chord", body)


def slerp_derivation():
    ox, oy = 46.0, 114.0
    bx, by = ox + 66.0, oy - 66.0
    body = "".join([
        svg_line(ox, oy, ox + 96, oy, BLUE, 2.2, arrow=True),
        svg_line(ox, oy, ox, oy - 88, GREEN, 2.2, arrow=True),
        svg_line(ox, oy, bx, by, ORANGE, 2.3, arrow=True),
        svg_line(bx, by, bx, oy, MUTED, 1.1, dash=True),
        svg_line(bx, by, ox, by, MUTED, 1.1, dash=True),
        svg_arc(ox, oy, 28, 0, 45, ORANGE),
        svg_txt(ox + 100, oy + 4, "a", 10.2, BLUE, 700),
        svg_txt(ox - 10, oy - 82, "p", 10.2, GREEN, 700, "end"),
        svg_txt(bx + 6, by - 2, "b", 10.2, ORANGE, 700),
        svg_txt(ox + 33, oy + 14, "cos Θ", 10.0, BLUE, 700, "middle"),
        svg_txt(ox - 6, oy - 33, "sin Θ", 10.0, GREEN, 700, "end"),
        svg_box(164, 22, 166, 108, "Great-circle point", "b = a cosΘ + p sinΘ", BLUE),
        svg_txt(247, 94, "q(f) = a cos(fΘ)", 10.0, "currentColor", 600, "middle"),
        svg_txt(247, 110, "+ p sin(fΘ)", 10.0, "currentColor", 600, "middle"),
        svg_txt(170, 148, "Physical turn from a equals 2fΘ.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(158, "Decompose b into components along a and p", body)


def _nangle(f: float) -> float:
    return math.degrees(2 * math.atan2(f * math.sin(math.radians(85)), 1 - f + f * math.cos(math.radians(85))))


def slerp_progress():
    return svg_plot(
        "170° turn: angle versus interpolation fraction",
        [
            ("Slerp (constant)", [(i / 40, 170 * i / 40) for i in range(41)], BLUE),
            ("Nlerp (curved)", [(i / 40, _nangle(i / 40)) for i in range(41)], ORANGE),
        ],
        xmax=1.0,
        ymax=170.0,
        xticks=[0, 0.25, 0.5, 0.75, 1.0],
        yticks=[0, 42.5, 85, 127.5, 170],
        xlab="Fraction f",
        ylab="Angle (°)",
    )


def shortest_arc():
    ox, oy = 56.0, 108.0
    body = "".join([
        svg_line(ox, oy, ox + 74, oy, BLUE, 2.2, arrow=True),
        svg_line(ox, oy, ox, oy - 74, GREEN, 2.2, arrow=True),
        svg_arc(ox, oy, 34, 0, 90, ORANGE),
        _axis_dot(ox, oy, RED, 5.5),
        svg_txt(ox + 78, oy + 4, "u=+X", 10.0, BLUE, 700),
        svg_txt(ox + 8, oy - 70, "v=+Y", 10.0, GREEN, 700),
        svg_txt(ox + 28, oy - 24, "90°", 10.0, ORANGE, 700),
        svg_box(164, 20, 166, 106, "Cross and dot", "u × v = (0, 0, 1)", BLUE),
        svg_txt(247, 90, "1 + u · v = 1", 10.0, "currentColor", 600, "middle"),
        svg_txt(247, 106, "Norm [0,0,1,1] → Z90", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 144, "Cross gives axis; dot gives angle info.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(154, "Build a shortest turn from two directions", body)


def aim_roll():
    body = "".join([
        svg_fview(18, 22, 142, 92, dx=0, rot=0, msize=24),
        svg_fview(180, 22, 142, 92, dx=0, rot=30, msize=24),
        svg_txt(89, 132, "Centred and level", 10.0, GREEN, 700, "middle"),
        svg_txt(251, 132, "Centred but tilted", 10.0, RED, 700, "middle"),
        svg_txt(170, 150, "Conceptual camera frames; twist changes roll.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(160, "Aim and roll measure different things", body)


def twist_projection():
    ox, oy = 32.0, 104.0
    body = "".join([
        svg_line(ox, oy, ox + 104, oy, MUTED, 1.8, arrow=True),
        svg_line(ox, oy, ox + 66, oy - 64, BLUE, 2.2, arrow=True),
        svg_line(ox + 66, oy - 64, ox + 66, oy, MUTED, 1.1, dash=True),
        svg_line(ox, oy, ox + 66, oy, GREEN, 2.8, arrow=True),
        svg_txt(ox + 108, oy + 4, "â", 10.2, MUTED, 700),
        svg_txt(ox + 70, oy - 66, "v_q", 10.0, BLUE, 700),
        svg_txt(ox + 33, oy + 16, "v_q · â", 10.0, GREEN, 700, "middle"),
        svg_box(160, 22, 170, 102, "Twist formula", "2 atan2(v_q · â, w_q)", BLUE),
        svg_txt(245, 92, "Unit â, unit q, w ≥ 0", 10.0, "currentColor", 600, "middle"),
        svg_txt(245, 108, "(0, 0) → undefined", 10.0, ORANGE, 600, "middle"),
        svg_txt(170, 142, "Project quaternion vector part onto view axis.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(152, "Project the quaternion vector part onto the chosen axis", body)


def judge_evidence():
    body = "".join([
        svg_box(10, 46, 76, 48, "Pos + q", "input", BLUE),
        svg_line(88, 60, 114, 42, MUTED, 1.5, arrow=True),
        svg_line(88, 80, 114, 98, MUTED, 1.5, arrow=True),
        svg_box(116, 16, 104, 48, "Local scorer", "eval pose", BLUE),
        svg_box(116, 76, 104, 48, "judge.py", "ROS stub", GREEN),
        svg_line(222, 40, 244, 58, MUTED, 1.5, arrow=True),
        svg_line(222, 100, 244, 82, MUTED, 1.5, arrow=True),
        svg_box(246, 26, 84, 88, "Compare", "0 mismatch", ORANGE),
        svg_txt(288, 96, "< 1e−6°", 10.0, "currentColor", 600, "middle"),
        svg_txt(170, 144, "Source reports agreement; not rerun here.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(154, "One pose, two implementations, two checks", body)


def next_module():
    body = "".join([
        f'<circle cx="72" cy="40" r="11" fill="none" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="3,2"/>',
        svg_bot(72, 92, 0, 12),
        f'<circle cx="272" cy="40" r="9" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}" stroke-width="1.6"/>',
        svg_line(84, 40, 260, 40, MUTED, 1.4, arrow=True, dash=True),
        svg_line(84, 88, 260, 44, BLUE, 2.2, arrow=True),
        svg_arc(72, 92, 34, 4, 24, ORANGE),
        svg_txt(72, 20, "Nominal", 10.0, MUTED, 700, "middle"),
        svg_txt(72, 118, "Actual pos", 10.0, BLUE, 700, "middle"),
        svg_txt(272, 20, "Marker", 10.0, GREEN, 700, "middle"),
        svg_txt(180, 78, "Actual view line", 10.0, BLUE, 700, "middle"),
        svg_txt(170, 138, "Swing to view; twist about view (Module 2.5).", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(148, "Re-aim from actual position, then correct twist", body)


SVGS = {
    "position-attitude.svg": position_attitude,
    "rotation-invariants.svg": rotation_invariants,
    "gimbal-lock.svg": gimbal_lock,
    "angle-wrap.svg": angle_wrap,
    "axis-angle.svg": axis_angle,
    "double-cover.svg": double_cover,
    "normalization.svg": normalization,
    "two-turns.svg": two_turns,
    "sandwich-worked.svg": sandwich_worked,
    "rodrigues.svg": rodrigues,
    "attitude-distance.svg": attitude_distance,
    "rotation-vector.svg": rotation_vector,
    "arc-chord.svg": arc_chord,
    "slerp-derivation.svg": slerp_derivation,
    "slerp-progress.svg": slerp_progress,
    "shortest-arc.svg": shortest_arc,
    "aim-roll.svg": aim_roll,
    "twist-projection.svg": twist_projection,
    "judge-evidence.svg": judge_evidence,
    "next-module.svg": next_module,
}


# ---------------------------------------------------------------------------
# 21 native .hb-* HTML cards
# ---------------------------------------------------------------------------

CARDS = {
    "representations.svg": hb_trio(
        "Three descriptions of the same Z90 turn",
        [
            ("Euler angles", ["Yaw = 90°", "Pitch = roll = 0°", "Ordered turns"], ORANGE),
            ("Axis–angle", ["Axis = (0, 0, 1)", "Angle = 90°", "One fixed line"], GREEN),
            ("Quaternion", ["[0, 0, .707, .707]", "XYZW, unit norm", "Four numbers"], BLUE),
        ],
        "All three represent the same physical orientation.",
    ),
    "quaternion-recipe.svg": hb_trio(
        "From axis and angle to XYZW",
        [
            ("Vector part", ["û sin(θ/2)", "(0, 0, 1) × sin 45°"], BLUE),
            ("Scalar part", ["cos(θ/2)", "cos 45° = √2 / 2"], GREEN),
            ("Result (XYZW)", ["[0, 0, .7071, .7071]", "Half-angle 45° for 90° turn"], ORANGE),
        ],
        "The physical angle is 90°; sine and cosine use 45°.",
    ),
    "unit-quaternion.svg": hb_quad(
        "One constraint leaves three degrees of freedom: x² + y² + z² + w² = 1",
        [
            ("x", ["0"], BLUE),
            ("y", ["0"], BLUE),
            ("z", ["0.7071"], BLUE),
            ("w", ["0.7071"], GREEN),
        ],
        "Example: Z90 (rounded values shown). Exact squared sum = 1.",
    ),
    "hamilton-product.svg": hb_pair(
        "Hamilton product uses dot and cross products",
        ("Vector part", ["wₐ b + wᵦ a + a × b", "3 vector components", "Cross gives order sensitivity."], BLUE),
        ("Scalar part", ["wₐ wᵦ − a · b", "1 scalar component", "Dot is symmetric."], GREEN),
        "All components refer to quaternion vector/scalar parts, not position.",
    ),
    "composition-order.svg": hb_pair(
        "Same factors, different order, different output",
        ("X90 then Z90", ["Start +Y → +Z → +Z", "qz ⊗ qx = [.5, .5, .5, .5]", "Angle 120°"], BLUE),
        ("Z90 then X90", ["Start +Y → −X → −X", "qx ⊗ qz = [.5, −.5, .5, .5]", "Angle 120°"], ORANGE),
        "The two composite orientations differ by a shortest angle of 120°.",
    ),
    "inverse.svg": hb_chain(
        "Conjugate undoes a unit rotation",
        [
            ("Body +X", ["(1, 0, 0)"], BLUE),
            ("Apply q", ["Z90"], ORANGE),
            ("World +Y", ["(0, 1, 0)"], GREEN),
            ("Apply q*", ["Z−90"], ORANGE),
            ("Body +X", ["(1, 0, 0)"], BLUE),
        ],
        "For a nonunit q, the inverse is q* / ‖q‖².",
    ),
    "sandwich-flow.svg": hb_chain(
        "The complete quaternion sandwich",
        [
            ("Embed", ["(vx, vy, vz, 0)"], BLUE),
            ("Left product", ["q ⊗ ṽ"], ORANGE),
            ("Right product", ["(q ⊗ ṽ) ⊗ q*"], GREEN),
            ("Extract", ["(x, y, z)"], BLUE),
        ],
        "The scalar part of the final pure-vector quaternion cancels.",
    ),
    "left-right.svg": hb_pair(
        "Incremental turn about body X or world X",
        ("Right: q0 ⊗ qx", ["Initial nose: world +Y", "Roll about own nose", "Final nose: world +Y"], GREEN),
        ("Left: qx ⊗ q0", ["Initial nose: world +Y", "Turn about fixed world +X", "Final nose: world +Z"], BLUE),
        "q0 is Z90; increment is X90. Side of multiplication selects the frame.",
    ),
    "controller-error.svg": hb_chain(
        "From current/reference attitude to body torque",
        [
            ("Current q", ["Body → world"], BLUE),
            ("Relative dq", ["q* ⊗ qr"], ORANGE),
            ("rotvec", ["Axis × radians"], GREEN),
            ("Controller", ["Torque request"], BLUE),
        ],
        "Use body angular error and rate feedback; actual allocation imposes limits.",
    ),
    "slerp-fallback.svg": hb_pair(
        "Near-parallel guard prevents tiny denominator",
        ("General arc (d ≤ 0.9995)", ["Use spherical sine weights", "Exact constant arc progress"], BLUE),
        ("Tiny arc (d > 0.9995)", ["Use normalized linear blend", "Approximate arc progress"], GREEN),
        "At the switch threshold, the physical angle is about 3.624°.",
    ),
    "slerp-speed.svg": hb_bars(
        "Per-second nlerp angular progress, 4-second 170° turn",
        [
            ("0 to 1 s", _nangle(0.25), "35.77°", ORANGE),
            ("1 to 2 s", 85 - _nangle(0.25), "49.23°", ORANGE),
            ("2 to 3 s", _nangle(0.75) - 85, "49.23°", ORANGE),
            ("3 to 4 s", 170 - _nangle(0.75), "35.77°", ORANGE),
            ("Slerp: every second", 42.5, "42.50°", BLUE),
        ],
        50.0,
        "For f = t/4. Nlerp moves fastest in the middle; Slerp is constant.",
    ),
    "arc-opposite.svg": hb_pair(
        "Shortest-arc edge cases",
        ("Same direction (u = v)", ["Cross = 0, dot = +1", "Returns identity"], GREEN),
        ("Opposite directions (u = −v)", ["Cross = 0, dot = −1", "Choose perpendicular axis"], ORANGE),
        "Zero-length directions are invalid; normalize valid inputs first.",
    ),
    "twist-example.svg": hb_trio(
        "View −Y: twist survives a perpendicular swing",
        [
            ("Roll 30°", ["Projection .258819", "Scalar .965926", "Twist 30°"], BLUE),
            ("Swing 40°", ["Projection 0", "Scalar .939693", "Twist 0°"], ORANGE),
            ("Swing ⊗ roll", ["Projection .243210", "Scalar .907673", "Twist 30°"], GREEN),
        ],
        "Projection and scalar scale by the same cos 20° factor.",
    ),
    "roll-wrap.svg": hb_pair(
        "350° difference means −10° after wrapping",
        ("Unwrapped", ["175° − (−175°)", "Raw = 350°"], RED),
        ("Wrapped", ["(350 + 180) mod 360 − 180", "−10° → |10°|"], GREEN),
        "Compute both twists about the same chosen view axis.",
    ),
    "numerical-guards.svg": hb_quad(
        "Four common failures and their guards",
        [
            ("Double cover", ["Flip sign or take absolute dot."], BLUE),
            ("Norm drift", ["Normalize; handle invalid zero."], GREEN),
            ("acos precision", ["Clamp domain; set tolerance."], ORANGE),
            ("Nearly parallel", ["Nlerp avoids tiny sine divisor."], RED),
        ],
        "Also handle opposite directions and degenerate twist explicitly.",
    ),
    "precision.svg": hb_pair(
        "Floating-point error is not physical aiming error",
        ("Dot roundoff", ["d ≈ 1 − 10⁻¹⁶", "acos(d) ≈ 1.4 × 10⁻⁸ rad", "Physical angle ≈ 1.6 × 10⁻⁶°"], ORANGE),
        ("Reported test tolerance", ["Centering < 0.0001°", "Roll < 0.0001°", "Do not compare floats to zero."], BLUE),
        "Near d = 1, acos is sensitive; near d = 0, it is well conditioned.",
    ),
    "code-map.svg": hb_quad(
        "Quaternion operations across the project",
        [
            ("geometry.py", ["Construct · multiply · normalize", "Rotate · distance · twist · Slerp"], BLUE),
            ("planner / fanctl.Leg", ["Relative axis + angle", "Reference attitude profile"], GREEN),
            ("fanctl.wrench / ib2sim", ["Body rotation vector", "Integrate angular rate"], ORANGE),
            ("scorer / fanmode", ["Centering and roll", "Tracking error / abort"], RED),
        ],
        "Conceptual grouping of functions named in the source lesson.",
    ),
    "leg-reference.svg": hb_chain(
        "Build the rotational reference through a leg",
        [
            ("q0, q1", ["Start / end"], BLUE),
            ("dq", ["q0* ⊗ q1"], ORANGE),
            ("Axis + angle", ["Shortest sign"], GREEN),
            ("Profile th(t)", ["Accel / brake"], ORANGE),
            ("q(t)", ["q0 ⊗ incr"], BLUE),
        ],
        "The increment is expressed in the initial body frame.",
    ),
    "angular-update.svg": hb_chain(
        "Integrate body angular velocity for one time step",
        [
            ("ω body", ["0, 0, .2 rad/s"], BLUE),
            ("Δt", ["0.1 s"], ORANGE),
            ("θ = |ω|Δt", ["0.02 rad"], GREEN),
            ("dq", ["Z 1.1459°"], ORANGE),
            ("q ← q ⊗ dq", ["Normalize"], BLUE),
        ],
        "Right-multiply because angular velocity is in current body axes.",
    ),
    "judge-count.svg": hb_quad(
        "Correction: 6,480 poses — not 43,000+",
        [
            ("Easy", ["6 checkpoints"], BLUE),
            ("Normal", ["8 checkpoints"], BLUE),
            ("Hard", ["10 checkpoints"], BLUE),
            ("Very hard", ["12 checkpoints"], BLUE),
        ],
        "(6 + 8 + 10 + 12) × 3 cycles = 108; 108 × 60 = 6,480 poses.",
    ),
    "judge-sampling.svg": hb_pair(
        "Two randomized pose populations",
        ("80% near-target (expected)", ["World perturbation up to 45°"], BLUE),
        ("20% fully random", ["4 Gaussian values, normalize"], ORANGE),
        "Probabilities, not exact realized sample counts.",
    ),
}


def main() -> None:
    apply_upgrades(MD, IMG, "m24", SVGS, CARDS, [])


if __name__ == "__main__":
    main()
