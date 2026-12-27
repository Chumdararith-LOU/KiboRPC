#!/usr/bin/env python3
"""Upgrade Module 2.5 (Re-Aiming Geometry) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_arc, svg_bot, svg_box, svg_fview, svg_line, svg_mark, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = Path(__file__).resolve().parents[2]
MD = DOCS / "source/part-02-robot-physics/module-2.5.md"
IMG = DOCS / "source/_static/images/module-2.5"


def _arrow(x: float, y: float, deg: float, r: float, col: str, sw: float = 2.1) -> str:
    t = math.radians(deg)
    return svg_line(x, y, x + r * math.cos(t), y - r * math.sin(t), col, sw, arrow=True)


def _axis_dot(x: float, y: float, col: str = RED, r: float = 5.5) -> str:
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#fff" stroke="{col}" stroke-width="1.5"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.1" fill="{col}"/>'
    )


# ---------------------------------------------------------------------------
# 17 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def camera_analogy():
    body = "".join([
        svg_fview(10, 16, 100, 74, dx=22, rot=0, msize=20),
        svg_fview(120, 16, 100, 74, dx=0, rot=23, msize=20),
        svg_fview(230, 16, 100, 74, dx=0, rot=0, msize=20),
        svg_txt(60, 106, "Off-centre", 10.0, RED, 700, "middle"),
        svg_txt(170, 106, "Tilted", 10.0, ORANGE, 700, "middle"),
        svg_txt(280, 106, "Aligned", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 126, "Judge uses twist, not image horizon detection.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(136, "Aim first, then adjust rotation around the lens", body)


def coordinate_setup():
    body = "".join([
        svg_mark(76, 26, 16, 0),
        svg_txt(76, 14, "Marker m", 10.0, GREEN, 700, "middle"),
        f'<circle cx="76" cy="112" r="10" fill="none" stroke="{MUTED}" stroke-width="1.3"/>',
        svg_bot(116, 112, -90, 11),
        svg_line(76, 100, 76, 38, MUTED, 1.4, arrow=True, dash=True),
        svg_line(112, 100, 81, 38, BLUE, 2.1, arrow=True),
        svg_line(86, 112, 104, 112, ORANGE, 1.5, arrow=True),
        svg_txt(76, 134, "c", 10.0, MUTED, 700, "middle"),
        svg_txt(118, 134, "p", 10.0, BLUE, 700, "middle"),
        svg_txt(50, 72, "nom", 10.0, MUTED, 600, "end"),
        svg_txt(116, 72, "view", 10.0, BLUE, 700),
        svg_box(160, 18, 170, 110, "Example A (world)", "c = (3, 0, 1) m", BLUE),
        svg_txt(245, 90, "m = (3, −0.5, 1) m", 10.0, "currentColor", 500, "middle"),
        svg_txt(245, 106, "p = (3.09, 0, 1) m", 10.0, BLUE, 600, "middle"),
        svg_txt(245, 120, "Same m, new view.", 10.0, GREEN, 600, "middle"),
        svg_txt(170, 150, "Top-down schematic (page up = world −Y).", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(160, "Three points, two sightlines, one marker", body)


def plain_attitude():
    body = "".join([
        svg_mark(64, 28, 16, 0),
        svg_bot(108, 108, -90, 12),
        svg_line(108, 94, 108, 30, MUTED, 1.5, arrow=True, dash=True),
        svg_line(104, 94, 70, 40, BLUE, 2.2, arrow=True),
        svg_arc(108, 94, 28, 90, 122, ORANGE),
        svg_txt(114, 46, "Plain", 10.0, MUTED, 600),
        svg_txt(64, 70, "View", 10.0, BLUE, 700, "end"),
        svg_box(156, 20, 174, 108, "When q = t", "Forward stays fixed.", BLUE),
        svg_txt(243, 88, "Actual view changes.", 10.0, "currentColor", 500, "middle"),
        svg_txt(243, 104, "Centering can grow.", 10.0, ORANGE, 600, "middle"),
        svg_txt(243, 120, "Roll diff = 0°.", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(140, "Keep the target quaternion but move the robot", body)


def leak_triangle():
    body = "".join([
        svg_mark(52, 28, 16, 0),
        svg_txt(52, 14, "Marker", 10.0, GREEN, 700, "middle"),
        svg_line(52, 40, 52, 114, MUTED, 1.6),
        svg_line(52, 114, 118, 114, ORANGE, 1.8),
        svg_line(118, 114, 58, 40, BLUE, 2.2, arrow=True),
        svg_line(118, 114, 118, 66, MUTED, 1.1, dash=True),
        f'<path d="M52 104 H62 V114" fill="none" stroke="{MUTED}" stroke-width="1.2"/>',
        svg_arc(118, 114, 30, 90, 129, ORANGE),
        svg_txt(44, 82, "L=0.5 m", 10.0, MUTED, 600, "end"),
        svg_txt(85, 130, "Side e", 10.0, ORANGE, 700, "middle"),
        svg_txt(124, 86, "θ", 10.2, ORANGE, 700),
        svg_box(156, 18, 174, 110, "9 cm sideways", "tan θ = 0.09 / 0.5", BLUE),
        svg_txt(243, 88, "θ = atan(0.18) = 10.204°", 10.0, RED, 700, "middle"),
        svg_txt(243, 106, "Distance = 0.09 m (Lv3)", 10.0, GREEN, 600, "middle"),
        svg_txt(243, 120, "Centering fails Lv3!", 10.0, RED, 600, "middle"),
    ])
    return svg_wrap(144, "Sideways error forms a right triangle", body)


def leak_chart():
    pts = [(i * 0.5, math.degrees(math.atan((i * 0.5) / 50.0))) for i in range(37)]
    c4 = math.degrees(math.atan(4 / 50))
    c9 = math.degrees(math.atan(9 / 50))
    return svg_plot(
        "Pure lateral displacement → centering at 0.5 m",
        [
            ("atan(e / 0.5 m)", pts, BLUE),
            ("Lv3 limit 10°", [(0, 10), (18, 10)], RED),
        ],
        xmax=18.0,
        ymax=20.0,
        xticks=[0, 4, 9, 14, 18],
        yticks=[0, 5, 10, 15, 20],
        xlab="Sideways displacement (cm)",
        ylab="Centering (°)",
        markers=[(4, c4, GREEN), (9, c9, RED)],
    )


def swing_arrows():
    ox, oy = 74.0, 108.0
    body = "".join([
        _arrow(ox, oy, 90, 68, MUTED, 2.0),
        _arrow(ox, oy, 126, 68, BLUE, 2.2),
        svg_arc(ox, oy, 36, 90, 126, ORANGE),
        _axis_dot(ox, oy, RED, 5.5),
        svg_txt(ox + 7, 36, "u", 10.2, MUTED, 700),
        svg_txt(32, 48, "view", 10.0, BLUE, 700, "end"),
        svg_txt(50, 74, "θ", 10.0, ORANGE, 700),
        svg_txt(ox, 128, "Axis ⟂ plane", 10.0, RED, 700, "middle"),
        svg_box(156, 20, 174, 108, "Construct the swing", "Axis: u × view", BLUE),
        svg_txt(243, 90, "Scalar: 1 + u · view", 10.0, "currentColor", 600, "middle"),
        svg_txt(243, 106, "Normalize → unit q", 10.0, GREEN, 600, "middle"),
        svg_txt(243, 120, "Shortest turn", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(144, "Shortest swing aligns the old forward arrow with the view", body)


def swing_twist_knobs():
    body = "".join([
        svg_fview(10, 16, 100, 74, dx=22, rot=0, msize=20),
        svg_fview(120, 16, 100, 74, dx=0, rot=30, msize=20),
        svg_fview(230, 16, 100, 74, dx=0, rot=0, msize=20),
        svg_txt(60, 106, "Plain target", 10.0, RED, 700, "middle"),
        svg_txt(170, 106, "After swing", 10.0, ORANGE, 700, "middle"),
        svg_txt(280, 106, "Twist fix", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 126, "Twist adjusts tilt without moving the centre.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(136, "Two pointing degrees of freedom + one twist", body)


def twist_pair():
    ox, oy = 32.0, 104.0
    body = "".join([
        svg_line(ox, oy, ox + 102, oy, MUTED, 1.8, arrow=True),
        svg_line(ox, oy, ox + 64, oy - 62, BLUE, 2.2, arrow=True),
        svg_line(ox + 64, oy - 62, ox + 64, oy, MUTED, 1.1, dash=True),
        svg_line(ox, oy, ox + 64, oy, GREEN, 2.8, arrow=True),
        svg_txt(ox + 106, oy + 4, "a", 10.2, MUTED, 700),
        svg_txt(ox + 68, oy - 62, "v", 10.2, BLUE, 700),
        svg_txt(ox + 32, oy + 16, "P = v · a", 10.0, GREEN, 700, "middle"),
        svg_box(156, 20, 174, 104, "Pair (w, P)", "Twist = 2 atan2(P, w)", BLUE),
        svg_txt(243, 92, "P = v · a (unit axis a)", 10.0, "currentColor", 600, "middle"),
        svg_txt(243, 108, "Pair cannot be (0, 0).", 10.0, ORANGE, 600, "middle"),
    ])
    return svg_wrap(138, "The twist metric reads only two quaternion quantities", body)


def lemma_rotation():
    ox, oy, r = 56.0, 106.0, 56.0
    body = "".join([
        f'<circle cx="{ox}" cy="{oy}" r="{r}" fill="none" stroke="{MUTED}" stroke-opacity="0.45" stroke-width="1.2"/>',
        svg_line(ox, oy, ox + 68, oy, MUTED, 1.3, arrow=True),
        svg_line(ox, oy, ox, oy - 68, MUTED, 1.3, arrow=True),
        _arrow(ox, oy, 15, r, BLUE, 2.1),
        _arrow(ox, oy, 35, r, GREEN, 2.2),
        svg_arc(ox, oy, 34, 15, 35, ORANGE),
        svg_txt(ox + 72, oy + 4, "w", 10.0, MUTED, 700),
        svg_txt(ox - 6, oy - 68, "P", 10.0, MUTED, 700, "end"),
        svg_txt(ox + 56, oy - 16, "15°", 10.0, BLUE, 700),
        svg_txt(ox + 44, oy - 40, "25°", 10.0, GREEN, 700),
        svg_box(160, 20, 170, 110, "Add 20° twist", "Initial pair angle: 15°", GREEN),
        svg_txt(245, 90, "Rotate pair by +10°", 10.0, "currentColor", 600, "middle"),
        svg_txt(245, 106, "Final pair angle: 25°", 10.0, GREEN, 700, "middle"),
        svg_txt(245, 122, "Twist: 30° → 50°", 10.0, BLUE, 700, "middle"),
    ])
    return svg_wrap(172, "The (w, P) pair rotates by half the added twist", body)


def fix_axis():
    body = "".join([
        f'<circle cx="76" cy="78" r="28" fill="{BLUE}" fill-opacity="0.14" stroke="{BLUE}" stroke-width="1.5"/>',
        svg_line(76, 124, 76, 20, GREEN, 2.5, arrow=True),
        f'<path d="M46 74 C46 56 106 56 106 74 C106 92 46 92 46 74" fill="none" stroke="{ORANGE}" stroke-width="1.8" marker-end="url(#ao)"/>',
        svg_txt(84, 26, "view=fwd", 10.0, GREEN, 700),
        svg_txt(76, 114, "Roll", 10.0, ORANGE, 700, "middle"),
        svg_box(150, 20, 180, 108, "After the swing", "Forward(qs) = view", GREEN),
        svg_txt(240, 88, "Turn about view axis.", 10.0, "currentColor", 500, "middle"),
        svg_txt(240, 104, "Forward(qf) = view.", 10.0, GREEN, 700, "middle"),
        svg_txt(240, 120, "Centering stays 0°.", 10.0, BLUE, 700, "middle"),
    ])
    return svg_wrap(140, "A vector on the axis cannot move under its own rotation", body)


def example_a_geometry():
    body = "".join([
        svg_mark(64, 26, 15, 0),
        svg_txt(64, 14, "m", 10.0, GREEN, 700, "middle"),
        f'<circle cx="64" cy="112" r="8" fill="none" stroke="{MUTED}" stroke-width="1.3"/>',
        svg_bot(108, 112, -90, 10),
        svg_line(64, 102, 64, 38, MUTED, 1.3, dash=True),
        svg_line(108, 98, 108, 34, MUTED, 1.3, arrow=True, dash=True),
        svg_line(104, 98, 70, 38, BLUE, 2.2, arrow=True),
        svg_line(72, 112, 96, 112, ORANGE, 1.6, arrow=True),
        svg_txt(64, 134, "c", 10.0, MUTED, 700, "middle"),
        svg_txt(108, 134, "p", 10.0, BLUE, 700, "middle"),
        svg_txt(114, 68, "Plain", 10.0, MUTED, 600),
        svg_txt(54, 72, "View", 10.0, BLUE, 700, "end"),
        svg_box(160, 18, 170, 112, "9 cm lateral", "p = (3.09, 0, 1)", BLUE),
        svg_txt(245, 90, "d = 0.090000 m", 10.0, "currentColor", 600, "middle"),
        svg_txt(245, 106, "view = (−.177, −.984, 0)", 10.0, BLUE, 600, "middle"),
        svg_txt(245, 120, "Swing axis = world −Z", 10.0, ORANGE, 600, "middle"),
    ])
    return svg_wrap(148, "Example A: pure sideways error in world XY", body)


def example_b_geometry():
    body = "".join([
        svg_line(34, 108, 122, 108, MUTED, 1.4, arrow=True),
        svg_line(34, 108, 34, 22, MUTED, 1.4, arrow=True),
        svg_line(34, 108, 92, 108, ORANGE, 1.9, arrow=True),
        svg_line(92, 108, 92, 50, ORANGE, 1.9, arrow=True),
        svg_line(34, 108, 92, 50, BLUE, 2.3, arrow=True),
        svg_txt(126, 112, "X", 10.0, MUTED, 700),
        svg_txt(26, 26, "Z", 10.0, MUTED, 700, "end"),
        svg_txt(63, 124, "7 cm", 10.0, ORANGE, 700, "middle"),
        svg_txt(97, 82, "7 cm", 10.0, ORANGE, 700),
        svg_txt(96, 46, "p", 10.0, BLUE, 700),
        svg_txt(26, 120, "c", 10.0, MUTED, 700, "end"),
        svg_box(156, 18, 174, 112, "Offset in X and Z", "e = (.07, 0, .07) m", BLUE),
        svg_txt(243, 88, "d = √(.07²+.07²) = .099 m", 10.0, "currentColor", 600, "middle"),
        svg_txt(243, 104, "Lateral to nominal −Y", 10.0, "currentColor", 500, "middle"),
        svg_txt(243, 120, "Centering = 11.199°", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(144, "Example B: both lateral and vertical displacement", body)


def edge_target():
    cx, cy, r = 212.0, 66.0, 44.0
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GREEN}" fill-opacity="0.14" stroke="{GREEN}" stroke-width="1.5"/>',
        f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{GREEN}"/>',
        svg_line(14, cy, cx - 6, cy, MUTED, 1.4, arrow=True, dash=True),
        svg_bot(42, cy, 0, 12),
        f'<circle cx="{cx-22}" cy="{cy}" r="4.0" fill="{BLUE}"/>',
        svg_line(cx - 22, cy + 16, cx, cy + 16, ORANGE, 1.8, arrow=True),
        svg_txt(42, 42, "Approach", 10.0, MUTED, 600, "middle"),
        svg_txt(cx - 26, cy - 10, "p_cmd", 10.0, BLUE, 700, "middle"),
        svg_txt(cx + 8, cy - 10, "c", 10.0, GREEN, 700),
        svg_txt(cx - 11, cy + 28, "4 cm", 10.0, ORANGE, 700, "middle"),
        svg_txt(cx, 126, "Lv3 zone (10 cm radius)", 10.0, GREEN, 700, "middle"),
        svg_box(266, 28, 66, 76, "Trade-off", "Short leg", BLUE),
        svg_txt(299, 94, "Re-aim!", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(140, "Stop inside the scoring zone rather than at its centre", body)


def edge_limit():
    x0, w = 24.0, 292.0
    x_lim = x0 + w * (4.5 / 5.0)
    x_val = x0 + w * (4.573921 / 5.0)
    body = "".join([
        f'<rect x="{x0}" y="38" width="{w}" height="24" rx="4" fill="{SLATE}" fill-opacity="0.16"/>',
        f'<rect x="{x0}" y="38" width="{x_val-x0:.1f}" height="24" rx="4" fill="{RED}" fill-opacity="0.65"/>',
        svg_line(x_lim, 26, x_lim, 72, GREEN, 2.2),
        svg_txt(x_lim - 4, 22, "4.5° limit", 10.0, GREEN, 700, "end"),
        svg_txt(x_val - 4, 54, "4.574°", 10.0, "#fff", 700, "end"),
        svg_txt(x0, 76, "0°", 10.0, MUTED, 600),
        svg_txt(x0 + w, 76, "5°", 10.0, MUTED, 600, "end"),
        svg_box(16, 88, 148, 44, "Without re-aim", "4.574° > 4.5°", RED),
        svg_box(176, 88, 148, 44, "At re-aimed point", "Ideal = 0°", GREEN),
    ])
    return svg_wrap(144, "4 cm sideways exceeds the 4.5° internal angle limit", body)


def budget_distance():
    x0, w = 24.0, 292.0
    w_plan = w * (4.0 / 8.0)
    w_err = w * (2.4 / 8.0)
    body = "".join([
        f'<rect x="{x0}" y="38" width="{w}" height="28" rx="4" fill="{SLATE}" fill-opacity="0.16"/>',
        f'<rect x="{x0}" y="38" width="{w_plan:.1f}" height="28" rx="4" fill="{BLUE}"/>',
        f'<rect x="{x0+w_plan:.1f}" y="38" width="{w_err:.1f}" height="28" fill="{ORANGE}"/>',
        svg_line(x0 + w, 24, x0 + w, 76, GREEN, 2.2),
        svg_txt(x0 + w, 20, "8 cm report margin", 10.0, GREEN, 700, "end"),
        svg_txt(x0 + w_plan / 2, 56, "4 cm plan", 10.0, "#fff", 700, "middle"),
        svg_txt(x0 + w_plan + w_err / 2, 56, "2.4 cm", 10.0, "#fff", 700, "middle"),
        svg_txt(x0 + w_plan + w_err + (w - w_plan - w_err) / 2, 56, "1.6", 10.0, MUTED, 700, "middle"),
        svg_txt(170, 92, "Worst-case 1D sum: ≤ 6.4 cm inside 8 cm margin.", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(106, "Distance budget: planned shift plus arrival error", body)


def fly_through():
    body = "".join([
        svg_mark(170, 20, 16, 0),
        f'<rect x="74" y="62" width="192" height="50" rx="8" fill="{GREEN}" fill-opacity="0.14" stroke="{GREEN}" stroke-width="1.3"/>',
        svg_line(14, 87, 324, 87, MUTED, 1.4, arrow=True, dash=True),
        svg_bot(102, 87, -45, 10),
        svg_bot(170, 87, -90, 10),
        svg_bot(238, 87, -135, 10),
        svg_line(112, 78, 162, 32, BLUE, 1.8, arrow=True),
        svg_line(170, 74, 170, 32, BLUE, 1.8, arrow=True),
        svg_line(228, 78, 178, 32, BLUE, 1.8, arrow=True),
        svg_txt(170, 128, "Moving position → moving sightline.", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(140, "Conceptual extension: changing sightlines during motion", body)


def glide_example():
    body = "".join([
        svg_mark(82, 22, 16, 0),
        svg_bot(42, 102, -55, 11),
        svg_bot(88, 102, -55, 11),
        svg_line(50, 92, 92, 38, MUTED, 1.3, arrow=True, dash=True),
        svg_line(96, 92, 138, 38, MUTED, 1.3, arrow=True, dash=True),
        svg_line(92, 90, 84, 34, BLUE, 2.2, arrow=True),
        svg_line(46, 122, 84, 122, ORANGE, 1.8, arrow=True),
        svg_txt(65, 136, "2 cm", 10.0, ORANGE, 700, "middle"),
        svg_box(160, 22, 170, 96, "Source E5 CP2", "Speed ≈ 2 cm/s", BLUE),
        svg_txt(245, 86, "Remaining ≈ 2 cm", 10.0, "currentColor", 600, "middle"),
        svg_txt(245, 102, "≈ 1 s constant glide", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(148, "A fixed orientation can drift off aim while moving", body)


SVGS = {
    "camera-analogy.svg": camera_analogy,
    "coordinate-setup.svg": coordinate_setup,
    "plain-attitude.svg": plain_attitude,
    "leak-triangle.svg": leak_triangle,
    "leak-chart.svg": leak_chart,
    "swing-arrows.svg": swing_arrows,
    "swing-twist-knobs.svg": swing_twist_knobs,
    "twist-pair.svg": twist_pair,
    "lemma-rotation.svg": lemma_rotation,
    "fix-axis.svg": fix_axis,
    "example-a-geometry.svg": example_a_geometry,
    "example-b-geometry.svg": example_b_geometry,
    "edge-target.svg": edge_target,
    "edge-limit.svg": edge_limit,
    "budget-distance.svg": budget_distance,
    "fly-through.svg": fly_through,
    "glide-example.svg": glide_example,
}


# ---------------------------------------------------------------------------
# 26 native .hb-* HTML cards
# ---------------------------------------------------------------------------

CARDS = {
    "three-exams.svg": hb_trio(
        "Checkpoint visit: the weakest measured band wins",
        [
            ("Distance", ["9 cm → Lv3", "Within 10 cm"], GREEN),
            ("Centering", ["10.204° → Lv2", "Beyond 10°"], RED),
            ("Roll", ["0° → Lv3", "Same reference"], GREEN),
        ],
        "Overall level = 2. Source example bands only; complete report also checks hold conditions.",
    ),
    "metric-comparison.svg": hb_pair(
        "The judge uses the actual view in both angle metrics",
        ("Centering", ["Angle(forward(q), view)", "Measures pointing", "No roll comparison"], BLUE),
        ("Roll", ["Twist(q, view) − twist(t, view)", "Wrap, then absolute value", "Same axis in both"], GREEN),
        "Distance is a third, independent checkpoint metric.",
    ),
    "swing-proof.svg": hb_chain(
        "The swing acts on world camera direction",
        [
            ("Body +X", ["(1, 0, 0)"], BLUE),
            ("Target t", ["Rotate to u"], MUTED),
            ("Swing s", ["u → view"], ORANGE),
            ("Result", ["Centering = 0"], GREEN),
        ],
        "Composition is s ⊗ t (left multiplication about a world direction).",
    ),
    "lemma-matrix.svg": hb_pair(
        "Why only the projection and scalar matter",
        ("Hamilton product", ["P′ = C P + S w", "w′ = C w − S P", "S = sin(α/2), C = cos(α/2)", "Cross term projects to zero."], BLUE),
        ("Ordinary planar rotation", ["(w′, P′) = R(α/2)(w, P)", "Pair magnitude preserved.", "atan2 advances by α/2.", "Twist advances by α."], GREEN),
        "Valid for a nonzero (w, P) pair and a unit correction axis.",
    ),
    "lemma-numeric.svg": hb_table(
        "Numerical proof: 30° twist + 20° = 50°",
        ["Pair", "w", "P", "Twist"],
        [
            ["Before", "0.965926", "0.258819", "30°"],
            ["After", "0.906308", "0.422618", "50°"],
        ],
        "Both components rotate by 10° in the pair plane; output twist doubles its angle.",
    ),
    "swing-coupling.svg": hb_pair(
        "Perpendicular swing can change both inputs to atan2",
        ("Projection", ["P′ = C P + S D", "D = (k × v) · a", "P′ − P = (C − 1)P + SD", "k is perpendicular to a."], BLUE),
        ("Scalar", ["w′ = C w − S K", "K = k · v", "Twist depends on BOTH", "Compare atan2(P′, w′)."], ORANGE),
        "A determinant-only expression omits a cosine term and the scalar change.",
    ),
    "coupling-conditions.svg": hb_pair(
        "Twist conservation requires collinear nonzero pairs",
        ("Invariant modulo 360°", ["wP′ − Pw′ = 0", "Equiv.: S(wD + PK) = 0", "Both pairs must be nonzero."], GREEN),
        ("Not sufficient generally", ["D = 0 alone", "Projection alone unchanged", "A swing being “just aim”"], RED),
        "Example A is a special case; B and C require evaluating the residual.",
    ),
    "measure-delta.svg": hb_chain(
        "Measure both twists on the same actual view",
        [
            ("Swing qs", ["Twist(qs, view)"], ORANGE),
            ("Target t", ["Twist(t, view)"], BLUE),
            ("Subtract", ["Signed diff"], MUTED),
            ("Wrap", ["δ in [−180°, 180°)"], GREEN),
        ],
        "The reference twist can change when view changes, even if t is constant.",
    ),
    "wrap-delta.svg": hb_pair(
        "350° raw difference → −10° residual",
        ("Raw", ["Actual = 175°", "Reference = −175°", "Difference = +350°"], RED),
        ("Wrapped", ["(350 + 180) mod 360 − 180", "Residual = −10°", "Correction = +10°"], GREEN),
        "Angles differing by 360° represent the same twist.",
    ),
    "fix-sign.svg": hb_pair(
        "The correction always opposes the measured residual",
        ("Example B", ["δ = −7.119°", "Fix = +7.119°", "About actual view"], BLUE),
        ("Example C", ["δ = +5.596°", "Fix = −5.596°", "About actual view"], GREEN),
        "Construct the rotation quaternion in radians; left-multiply onto the swing result.",
    ),
    "two-stage-flow.svg": hb_chain(
        "One closed-form construction, two angular requirements",
        [
            ("Actual view", ["Normalize m − p"], BLUE),
            ("Swing", ["Centering = 0"], ORANGE),
            ("Measure δ", ["Compare twists"], MUTED),
            ("Twist fix", ["Roll = 0"], GREEN),
        ],
        "Final distance from the checkpoint is unchanged; physical execution is separate.",
    ),
    "edge-cases.svg": hb_quad(
        "Valid geometry and numerical guards",
        [
            ("Undefined view", ["p = marker → no direction", "Do not claim a valid aim."], RED),
            ("Opposite directions", ["Choose perpendicular axis", "Check near-opposite residual."], ORANGE),
            ("Degenerate twist", ["w = P = 0 → undefined", "No unique roll constraint."], RED),
            ("Roundoff", ["Normalize and clamp", "Angle tolerance 1e−4°."], GREEN),
        ],
        "The ideal zero proof requires valid, nonsingular inputs.",
    ),
    "example-a-results.svg": hb_table(
        "Example A: the twist fix is identity",
        ["Stage", "Distance", "Centering", "Roll", "Level"],
        [
            ["Plain target", "9.00 cm", "10.204°", "0°", "Lv2"],
            ["After swing", "9.00 cm", "0°", "0°", "Lv3"],
            ["After fix", "9.00 cm", "0°", "0°", "Lv3"],
        ],
        "Ideal geometric zeroes; practical tolerance applies.",
    ),
    "example-b-results.svg": hb_table(
        "Example B: the swing leaves 7.119° roll error",
        ["Stage", "Distance", "Centering", "Roll", "Level"],
        [
            ["Plain target", "9.8995 cm", "11.199°", "0°", "Lv2"],
            ["After swing", "9.8995 cm", "0°", "7.119°", "Lv3"],
            ["After fix", "9.8995 cm", "0°", "0°", "Lv3"],
        ],
        "Swing-only roll margin = 2.881°. Corrected margin = 10°; distance margin ≈ 1.005 mm.",
    ),
    "example-c-reference.svg": hb_pair(
        "Example C: same target quaternion, different reference twist",
        ("Nominal position c", ["view₀ = (0, −1, 0)", "Target t has 30° nominal roll.", "Twist(t, view₀) = 30°"], BLUE),
        ("Actual position p", ["view = (−.177153, −.984183, 0)", "Same target t", "Twist(t, view) = 24.404°"], ORANGE),
        "Plain roll error = 0 because both actual and reference are t about the actual view.",
    ),
    "example-c-results.svg": hb_table(
        "Example C: correct the +5.596° twist residual",
        ["Stage", "Centering", "Twist", "Ref. twist", "Roll error"],
        [
            ["Plain target", "10.204°", "24.404°", "24.404°", "0°"],
            ["After swing", "0°", "30.000°", "24.404°", "5.596°"],
            ["After fix", "0°", "24.404°", "24.404°", "0°"],
        ],
        "Final fix is −5.596° about the actual view; distance remains 9 cm.",
    ),
    "example-comparison.svg": hb_table(
        "Three examples, one construction",
        ["Example", "Plain cen.", "Swing roll", "Signed δ", "Fix angle"],
        [
            ["A: planar", "10.204°", "0°", "0°", "0°"],
            ["B: out of plane", "11.199°", "7.119°", "−7.119°", "+7.119°"],
            ["C: rolled target", "10.204°", "5.596°", "+5.596°", "−5.596°"],
        ],
        "All three finish with ideal centering = 0° and roll = 0°; distance is unchanged.",
    ),
    "code-map.svg": hb_quad(
        "The six lines of aim_from_here reuse earlier modules",
        [
            ("Vectors (2.3)", ["Subtract m − p, normalize", "Dot and cross → shortest arc"], BLUE),
            ("Frames (2.2)", ["Camera body +X to world", "Left rotations use world axes"], ORANGE),
            ("Quaternions (2.4)", ["Compose, normalize, twist", "Axis-angle and wrap"], GREEN),
            ("Scoring (1.2)", ["Centering and roll metrics", "Validate candidate before use"], BLUE),
        ],
        "Constructs an attitude; does not send commands or allocate fan force.",
    ),
    "edge-pipeline.svg": hb_chain(
        "Validate edge candidate before sending motion",
        [
            ("p_cmd", ["≤ 4 cm short"], BLUE),
            ("q_aim", ["Aim from p_cmd"], GREEN),
            ("q_cmd", ["Early Slerp"], ORANGE),
            ("Evaluate", ["Lv3 required"], BLUE),
        ],
        "If the candidate fails, source describes reducing offset or reverting to centre.",
    ),
    "budget-angle.svg": hb_pair(
        "Arrival angle budget is not a guaranteed pass",
        ("View-change estimate", ["Pure lateral at 0.5 m: 2.748°", "At range ≥ 0.46 m:", "asin(.024 / .46) ≤ 2.991°", "Conditional geometric bound"], BLUE),
        ("Pessimistic stacking", ["Candidate centering: 4°", "Arrival attitude: 3.5°", "View change: 2.991°", "= 10.491° > 8° margin"], RED),
        "Check actual measured pose and roll independently.",
    ),
    "aim-repair.svg": hb_chain(
        "Repair attempt near a checkpoint",
        [
            ("Evaluate", ["Not held Lv3"], RED),
            ("Read nav", ["Measured pos"], BLUE),
            ("Aim fix", ["q_fix at nav[0]"], GREEN),
            ("Send move", ["spec.pos + q_fix"], ORANGE),
        ],
        "Commanding spec.position may translate; verify new position, view and metrics.",
    ),
    "fan-vs-jaxa.svg": hb_pair(
        "Why the project can choose different aiming approaches",
        ("Fan mode", ["Typical report error 2–5 mm", "Lateral leak ≈ 0.23–0.57°", "Plain target in source Leg"], GREEN),
        ("JAXA / edge path", ["Deliberate offset up to 4 cm", "Lateral leak ≈ 4.574°", "Re-aim to preserve budget"], BLUE),
        "Source observations, not universal accuracy guarantees for either controller.",
    ),
    "time-savings.svg": hb_bars(
        "Reported offline mean time saved by v1.7",
        [
            ("Easy", 6.0, "6.0 s", BLUE),
            ("Normal", 1.9, "1.9 s", BLUE),
            ("Hard", 4.8, "4.8 s", BLUE),
            ("Very hard", 2.2, "2.2 s", BLUE),
        ],
        6.0,
        "20 offline courses with simulated controller error; values reported in source lesson.",
    ),
    "w4-results.svg": hb_pair(
        "W4: accepted checkpoint reports, but goal is separate",
        ("Checkpoint geometry", ["24 band-3 reports accepted", "Distance 2–5 cm", "Centering ≤ 4.2°", "Roll ≤ 2.6°"], GREEN),
        ("Normal goal loss", ["Count-maximizing planner", "12 s startup against budget", "Aiming and route planning", "are distinct concerns."], RED),
        "Source-reported W4 evidence; no new flight logs or judge tests were executed.",
    ),
    "validation-flow.svg": hb_chain(
        "Check the function across many valid poses",
        [
            ("Valid course", ["Marker + target"], BLUE),
            ("Plain eval", ["Initial grade"], ORANGE),
            ("Apply fix", ["New angles"], GREEN),
            ("Verify", ["Lv3, < 1e−4°"], BLUE),
        ],
        "Source reports 2,000 test poses; offline lesson tests are independent math checks.",
    ),
    "next-module.svg": hb_pair(
        "Next: can the robot reach the desired attitude?",
        ("Geometry (this module)", ["Where should camera point?", "Compute target quaternion", "Ideal scoring metrics"], BLUE),
        ("Dynamics (Module 2.6)", ["Force → acceleration", "Torque and inertia → spin", "Fan lag, braking, integration"], GREEN),
        "Rigid-body equation: Iα = τ − ω × (Iω).",
    ),
}


def main() -> None:
    apply_upgrades(MD, IMG, "m25", SVGS, CARDS, [])


if __name__ == "__main__":
    main()
