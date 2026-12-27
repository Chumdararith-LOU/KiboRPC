#!/usr/bin/env python3
"""Upgrade Module 5.3 (Station Geometry & Contact Physics) to 340px SVGs + native .hb-* HTML cards."""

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
MD = DOCS / "source/part-05-simulation/module-5.3.md"
IMG = DOCS / "source/_static/images/module-3.6"

_m = 3.216
_r = 0.1
_IN = (0.0136245 + 0.0139967 + 0.0130568) / 3.0
_me = 1.0 / (1.0 / _m + _r * _r / _IN)


def _impact(vn: float, slip: float, mu: float = 0.5):
    j = min(mu * _m * vn, _me * slip)
    return j, j / _m, _r * j / _IN, slip - j / _me


def _floor(y: float = 88.0) -> str:
    return (
        f'<rect x="14" y="{y:.1f}" width="312" height="16" rx="3" fill="{SLATE}"/>'
        + svg_txt(284, y + 12, "Surface", 10.0, "#fff", 700, "middle")
    )


# ---------------------------------------------------------------------------
# 31 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def clearance():
    body = "".join([
        _floor(96),
        f'<circle cx="144" cy="56" r="32" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="1.6"/>',
        f'<circle cx="144" cy="56" r="2.8" fill="{BLUE}"/>',
        svg_line(144, 56, 144, 96, MUTED, 1.2, dash=True),
        svg_line(88, 56, 88, 96, BLUE, 1.5),
        svg_txt(82, 78, "d = 104 mm", 10.0, BLUE, 700, "end"),
        svg_line(198, 56, 198, 88, GREEN, 1.5),
        svg_txt(206, 72, "r = 100 mm", 10.0, GREEN, 700),
        svg_line(198, 88, 198, 96, ORANGE, 2.2),
        svg_txt(206, 94, "gap = 4 mm", 10.0, ORANGE, 700),
        svg_txt(170, 128, "Skin gap = d − r (4 mm enlarged).", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(138, "Centre distance is not the skin gap", body)


def mesh_surface():
    body = "".join([
        f'<polygon points="30,96 28,24 146,24 168,96" fill="{BLUE}" fill-opacity="0.12" stroke="{BLUE}" stroke-width="1.5"/>',
        svg_line(28, 24, 96, 62, BLUE, 1.0),
        svg_line(30, 96, 96, 62, BLUE, 1.0),
        svg_line(146, 24, 96, 62, BLUE, 1.0),
        svg_line(168, 96, 96, 62, BLUE, 1.0),
        f'<circle cx="96" cy="62" r="3" fill="{ORANGE}"/>',
        f'<circle cx="242" cy="48" r="7" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}"/>',
        svg_line(234, 50, 148, 66, GREEN, 2.0, arrow=True),
        f'<circle cx="148" cy="66" r="3.2" fill="{GREEN}"/>',
        svg_txt(242, 32, "Query centre", 10.0, BLUE, 700, "middle"),
        svg_txt(248, 78, "Nearest point", 10.0, GREEN, 700, "middle"),
        svg_txt(248, 92, "inside triangle", 10.0, MUTED, 500, "middle"),
    ])
    return svg_wrap(112, "A mesh describes surfaces with triangle faces", body)


def mesh_query():
    body = "".join([
        f'<polygon points="36,92 128,30 248,92" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}" stroke-width="1.6"/>',
        f'<circle cx="144" cy="60" r="3.2" fill="{GREEN}"/>',
        f'<circle cx="144" cy="20" r="4.2" fill="{ORANGE}"/>',
        svg_line(144, 24, 144, 56, GREEN, 2.0, arrow=True),
        svg_line(144, 22, 130, 29, RED, 1.3, dash=True),
        svg_txt(154, 24, "query point", 10.0, ORANGE, 700),
        svg_txt(154, 64, "nearest face pt", 10.0, GREEN, 700),
        svg_txt(144, 108, "Triangle surface", 10.0, BLUE, 700, "middle"),
    ])
    return svg_wrap(120, "Closest point is not necessarily closest vertex", body)


def marker_fit():
    body = "".join([
        f'<rect x="12" y="16" width="122" height="90" rx="5" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="206" y="16" width="122" height="90" rx="5" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_line(28, 92, 68, 92, BLUE, 1.5, arrow=True),
        svg_line(28, 92, 28, 52, BLUE, 1.5, arrow=True),
        svg_line(222, 92, 262, 92, GREEN, 1.5, arrow=True),
        svg_line(222, 92, 222, 52, GREEN, 1.5, arrow=True),
        *[f'<circle cx="{x}" cy="{y}" r="4.2" fill="{c}"/>' + svg_txt(x + 7, y - 4, t, 10.0, c, 700)
          for x, y, c, t in [(44, 42, BLUE, "A"), (90, 32, ORANGE, "B"), (104, 72, GREEN, "C"), (252, 34, BLUE, "A"), (292, 46, ORANGE, "B"), (286, 80, GREEN, "C")]],
        svg_line(138, 60, 200, 60, MUTED, 1.8, arrow=True),
        svg_txt(170, 50, "s, R, t", 10.2, "currentColor", 700, "middle"),
    ])
    return svg_wrap(118, "Fit a common set of markers in two frames", body)


def fit_residuals():
    rows = [("Marker A", -0.09), ("Marker B", -0.11), ("Marker C", -0.10)]
    parts = []
    for i, (t, dx) in enumerate(rows):
        y = 28 + i * 28
        parts.append(svg_txt(10, y + 3.5, t, 10.0, "currentColor", 700))
        parts.append(svg_line(88, y, 276, y, MUTED, 1.0))
        parts.append(f'<circle cx="192" cy="{y}" r="3.5" fill="{BLUE}"/>')
        ex = 192 + dx * 720
        parts.append(f'<circle cx="{ex:.1f}" cy="{y}" r="4.0" fill="{ORANGE}"/>')
        parts.append(svg_line(188, y, ex + 5, y, ORANGE, 1.8, arrow=True))
        parts.append(svg_txt(330, y + 3.5, f"{dx:+.2f} m", 10.0, ORANGE, 700, "end"))
    parts.append(svg_txt(170, 114, "Mean residual = −0.10 m → fitted x translation.", 10.0, GREEN, 700, "middle"))
    return svg_wrap(126, "Fit translation using the average residual", "".join(parts))


def scale_example():
    body = "".join([
        svg_line(34, 34, 270, 34, BLUE, 2.8),
        svg_line(34, 26, 34, 42, BLUE, 1.6),
        svg_line(270, 26, 270, 42, BLUE, 1.6),
        svg_txt(152, 22, "2.0000 m", 10.2, BLUE, 700, "middle"),
        svg_line(34, 72, 290, 72, ORANGE, 2.8),
        svg_line(34, 64, 34, 80, ORANGE, 1.6),
        svg_line(290, 64, 290, 80, ORANGE, 1.6),
        svg_txt(162, 60, "2.1716 m (+8.58%)", 10.2, ORANGE, 700, "middle"),
    ])
    return svg_wrap(94, "8.58% scale enlargement of a 2 m separation", body)


def rotation_90():
    body = "".join([
        svg_line(66, 76, 126, 76, ORANGE, 2.4, arrow=True),
        svg_line(66, 76, 66, 24, BLUE, 1.5, arrow=True),
        svg_txt(76, 98, "Before: +X", 10.0, BLUE, 700, "middle"),
        svg_line(142, 62, 198, 62, MUTED, 1.8, arrow=True),
        svg_txt(170, 50, "+90° Z", 10.2, ORANGE, 700, "middle"),
        svg_line(252, 76, 310, 76, GREEN, 1.5, arrow=True),
        svg_line(252, 76, 252, 20, ORANGE, 2.4, arrow=True),
        svg_txt(264, 98, "After: +Y", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(112, "Combined Rz(+90°) maps X to Y and Y to −X", body)


def distance_field():
    cols = ["#dbeafe", "#dcfce7", "#fef3c7", "#fee2e2", "#ffedd5"]
    parts = []
    for j in range(5):
        for i in range(8):
            xx = 22 + i * 37
            yy = 16 + j * 22
            parts.append(f'<rect x="{xx}" y="{yy}" width="35" height="20" rx="2" fill="{cols[j]}" stroke="#94a3b8" stroke-width="0.6"/>')
            parts.append(svg_txt(xx + 17.5, yy + 13.5, str((5 - j) * 4), 10.0, "#1e293b", 600, "middle"))
    parts.append(f'<rect x="22" y="128" width="294" height="5" rx="2" fill="{SLATE}"/>')
    parts.append(svg_txt(170, 148, "2D slice (cm): distance decreases toward wall.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(158, "A distance field stores numbers at spatial nodes", "".join(parts))


def grid_box():
    body = "".join([
        f'<polygon points="48,46 218,46 266,24 96,24" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}"/>',
        f'<polygon points="48,96 48,46 218,46 218,96" fill="{BLUE}" fill-opacity="0.08" stroke="{BLUE}"/>',
        f'<polygon points="218,46 266,24 266,74 218,96" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}"/>',
        svg_line(48, 96, 218, 96, BLUE, 2.0, arrow=True),
        svg_line(48, 96, 48, 46, GREEN, 2.0, arrow=True),
        svg_line(218, 96, 266, 74, ORANGE, 2.0, arrow=True),
        svg_txt(133, 114, "X: 8.2 m", 10.0, BLUE, 700, "middle"),
        svg_txt(40, 72, "Z 2.8", 10.0, GREEN, 700, "end"),
        svg_txt(274, 88, "Y 2.6", 10.0, ORANGE, 700),
        svg_txt(170, 132, "Step 4 cm · x[−.4, 7.8] y[−1.3, 1.3] z[−.6, 2.2]", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(142, "Station distance grid coverage (schematic)", body)


def lipschitz_proof():
    body = "".join([
        _floor(92),
        f'<circle cx="72" cy="34" r="4.2" fill="{ORANGE}"/>',
        f'<circle cx="192" cy="58" r="4.2" fill="{BLUE}"/>',
        f'<circle cx="192" cy="92" r="3.6" fill="{GREEN}"/>',
        svg_line(76, 35, 186, 56, ORANGE, 2.0, arrow=True),
        svg_line(192, 62, 192, 88, BLUE, 2.0, arrow=True),
        svg_line(76, 37, 186, 89, MUTED, 1.3, dash=True),
        svg_txt(72, 24, "p", 10.0, ORANGE, 700, "middle"),
        svg_txt(198, 56, "q", 10.0, BLUE, 700),
        svg_txt(200, 88, "c_q", 10.0, GREEN, 700),
        svg_txt(126, 34, "‖p−q‖", 10.0, ORANGE, 700, "middle"),
        svg_txt(202, 74, "d(q)", 10.0, BLUE, 700),
        svg_txt(170, 122, "Triangle inequality: d(p) ≤ ‖p−q‖ + d(q).", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(132, "Distance change is bounded by how far you move", body)


def cell_diagonal():
    body = "".join([
        f'<polygon points="48,46 132,46 132,116 48,116" fill="{BLUE}" fill-opacity="0.08" stroke="{BLUE}"/>',
        f'<polygon points="48,46 84,18 168,18 132,46" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}"/>',
        f'<polygon points="132,46 168,18 168,88 132,116" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}"/>',
        svg_line(48, 116, 108, 67, MUTED, 1.2, dash=True),
        svg_line(108, 67, 168, 18, ORANGE, 2.2, arrow=True),
        f'<circle cx="108" cy="67" r="3.5" fill="{RED}"/>',
        svg_txt(90, 132, "4 cm", 10.0, BLUE, 700, "middle"),
        svg_box(188, 28, 142, 82, "Half diagonal", "√3 × 4 / 2", ORANGE),
        svg_txt(259, 96, "= 3.464 cm", 10.5, ORANGE, 700, "middle"),
    ])
    return svg_wrap(144, "Worst-case nearest-node distance in a 4 cm cube", body)


def node_error():
    body = "".join([
        svg_line(22, 54, 318, 54, MUTED, 1.4, arrow=True),
        svg_line(88, 54, 252, 54, ORANGE, 3.0),
        svg_line(88, 44, 88, 64, ORANGE, 1.8),
        svg_line(252, 44, 252, 64, ORANGE, 1.8),
        f'<circle cx="170" cy="54" r="4.5" fill="{BLUE}"/>',
        svg_txt(170, 34, "coarse(p)", 10.2, BLUE, 700, "middle"),
        svg_txt(88, 80, "−34.64 mm", 10.0, ORANGE, 700, "middle"),
        svg_txt(252, 80, "+34.64 mm", 10.0, ORANGE, 700, "middle"),
        svg_txt(170, 100, "True distance lies inside this interval.", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(112, "The node sample bounds the exact query distance", body)


def plane_update():
    body = "".join([
        _floor(92),
        f'<circle cx="88" cy="50" r="22" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        f'<circle cx="222" cy="60" r="22" fill="{ORANGE}" fill-opacity="0.18" stroke="{ORANGE}"/>',
        svg_line(88, 50, 222, 60, MUTED, 1.5, arrow=True),
        svg_line(88, 50, 88, 92, BLUE, 1.2, dash=True),
        svg_line(222, 60, 222, 92, ORANGE, 1.2, dash=True),
        svg_line(288, 92, 288, 48, GREEN, 2.0, arrow=True),
        svg_txt(88, 22, "anchor p_c", 10.0, BLUE, 700, "middle"),
        svg_txt(222, 30, "new p", 10.0, ORANGE, 700, "middle"),
        svg_txt(296, 62, "n", 10.0, GREEN, 700),
        svg_txt(170, 122, "d = d_c + (p − p_c) · n", 10.2, "currentColor", 700, "middle"),
    ])
    return svg_wrap(134, "Cache a flat wall plane and update by dot product", body)


def curvature():
    body = "".join([
        svg_line(28, 34, 312, 34, MUTED, 1.3, dash=True),
        f'<path d="M52 86 Q170 4 288 86" fill="none" stroke="{BLUE}" stroke-width="2.4"/>',
        f'<circle cx="170" cy="45" r="3.2" fill="{BLUE}"/>',
        svg_line(170, 34, 248, 34, ORANGE, 2.0, arrow=True),
        svg_line(248, 34, 248, 62, RED, 2.0, arrow=True),
        svg_txt(208, 24, "offset δ", 10.0, ORANGE, 700, "middle"),
        svg_txt(256, 52, "sagitta", 10.0, RED, 700),
        svg_txt(170, 108, "(4 mm)² / (2 × 100 mm) ≈ 0.08 mm.", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(120, "A tangent approximation to a smooth circular patch", body)


def corner_cache():
    body = "".join([
        f'<rect x="24" y="90" width="292" height="16" rx="3" fill="{SLATE}"/>',
        f'<rect x="24" y="18" width="16" height="88" rx="3" fill="{SLATE}"/>',
        f'<circle cx="72" cy="56" r="18" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        f'<circle cx="80" cy="74" r="15" fill="{ORANGE}" fill-opacity="0.22" stroke="{ORANGE}"/>',
        svg_line(72, 56, 42, 56, BLUE, 1.8, arrow=True),
        svg_line(80, 74, 80, 90, ORANGE, 1.8, arrow=True),
        svg_txt(124, 42, "Old face: vertical", 10.0, BLUE, 700),
        svg_txt(124, 70, "New face: floor", 10.0, ORANGE, 700),
        svg_txt(170, 124, "Cached normal may jump near a corner.", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(134, "A small move near an edge can change the face", body)


def cache_timing():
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
    return svg_wrap(108, "Refresh relative to the last exact query anchor", body)


def normal_vector():
    body = "".join([
        _floor(90),
        f'<circle cx="132" cy="30" r="4.5" fill="{BLUE}"/>',
        f'<circle cx="132" cy="90" r="4.0" fill="{ORANGE}"/>',
        svg_line(132, 86, 132, 36, GREEN, 2.3, arrow=True),
        svg_txt(144, 32, "p (centre)", 10.0, BLUE, 700),
        svg_txt(144, 84, "c (closest)", 10.0, ORANGE, 700),
        svg_txt(144, 60, "n = (p − c) / ‖p − c‖", 10.0, GREEN, 700),
    ])
    return svg_wrap(114, "Normal candidate points from surface to centre", body)


def projection():
    body = "".join([
        _floor(88),
        f'<circle cx="76" cy="68" r="24" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_txt(76, 26, "d < r", 10.0, RED, 700, "middle"),
        svg_line(110, 68, 110, 36, GREEN, 2.0, arrow=True),
        svg_txt(116, 40, "n", 10.0, GREEN, 700),
        svg_line(142, 62, 198, 62, MUTED, 1.8, arrow=True),
        f'<circle cx="260" cy="64" r="24" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_txt(260, 26, "d = r", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 120, "Project centre out by depth × n.", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(130, "Move the centre out of penetration", body)


def side_crossing():
    body = "".join([
        f'<rect x="160" y="14" width="18" height="88" rx="2" fill="{SLATE}"/>',
        f'<rect x="178" y="14" width="144" height="88" rx="2" fill="{RED}" fill-opacity="0.10"/>',
        f'<circle cx="88" cy="58" r="14" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}"/>',
        f'<circle cx="246" cy="58" r="14" fill="{RED}" fill-opacity="0.24" stroke="{RED}"/>',
        svg_line(158, 58, 106, 58, BLUE, 2.1, arrow=True),
        svg_line(180, 58, 228, 58, RED, 2.1, arrow=True),
        svg_txt(88, 28, "Free space", 10.0, BLUE, 700, "middle"),
        svg_txt(250, 28, "Wrong side", 10.0, RED, 700, "middle"),
        svg_txt(88, 92, "n outward", 10.0, BLUE, 600, "middle"),
        svg_txt(250, 92, "n deeper in!", 10.0, RED, 600, "middle"),
    ])
    return svg_wrap(114, "Unsigned distance cannot distinguish the two sides", body)


def normal_impulse():
    body = "".join([
        _floor(88),
        f'<circle cx="78" cy="60" r="22" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_line(78, 60, 78, 86, RED, 2.1, arrow=True),
        svg_line(78, 60, 126, 60, BLUE, 2.1, arrow=True),
        svg_txt(78, 24, "Approach", 10.0, RED, 700, "middle"),
        svg_line(146, 54, 194, 54, MUTED, 1.8, arrow=True),
        svg_txt(170, 44, "Jn", 10.0, ORANGE, 700, "middle"),
        f'<circle cx="256" cy="60" r="22" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_line(256, 60, 304, 60, BLUE, 2.1, arrow=True),
        svg_txt(256, 24, "No inward v", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(114, "Inelastic normal response removes inward velocity", body)


def slip_velocity():
    body = "".join([
        _floor(90),
        f'<circle cx="170" cy="62" r="28" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        f'<circle cx="170" cy="90" r="3" fill="{RED}"/>',
        svg_line(170, 62, 250, 62, BLUE, 2.1, arrow=True),
        svg_txt(244, 50, "v centre", 10.0, BLUE, 700, "middle"),
        svg_line(170, 90, 96, 90, GREEN, 2.1, arrow=True),
        svg_txt(106, 80, "rim", 10.0, GREEN, 700, "middle"),
        svg_line(170, 90, 232, 90, ORANGE, 2.1, arrow=True),
        svg_txt(234, 80, "net slip", 10.0, ORANGE, 700, "middle"),
        svg_arc(170, 62, 18, 200, 20, GREEN),
    ])
    return svg_wrap(114, "Slip combines translation and rim motion", body)


def angular_impulse():
    body = "".join([
        _floor(90),
        f'<circle cx="170" cy="62" r="28" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_line(170, 62, 170, 90, BLUE, 1.8, arrow=True),
        svg_txt(178, 78, "r_w", 10.0, BLUE, 700),
        svg_line(170, 90, 74, 90, RED, 2.4, arrow=True),
        svg_txt(84, 80, "J_t", 10.0, RED, 700, "middle"),
        svg_arc(170, 62, 20, 200, 20, GREEN),
        svg_txt(170, 22, "Δω", 10.0, GREEN, 700, "middle"),
        svg_txt(254, 48, "ΔL = r_w × J_t", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(114, "An off-centre impulse creates angular momentum", body)


def regime_map():
    return svg_plot(
        "Contact regimes for μ = 0.5",
        [("Boundary", [(0, 0), (0.2, _me / (0.5 * _m) * 0.2)], RED)],
        xmax=0.2, ymax=0.15, xticks=[0, 0.05, 0.1, 0.15, 0.2], yticks=[0, 0.05, 0.1, 0.15],
        xlab="Slip speed (m/s)", ylab="Normal v (m/s)",
        markers=[(0.1, 0.1, GREEN), (0.1, 0.02, ORANGE)],
    )


def rolling_check():
    body = "".join([
        _floor(88),
        f'<circle cx="170" cy="60" r="28" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_line(170, 60, 252, 60, BLUE, 2.1, arrow=True),
        svg_txt(248, 48, "+0.0703 m/s", 10.0, BLUE, 700, "middle"),
        svg_line(170, 88, 88, 88, ORANGE, 2.1, arrow=True),
        svg_txt(94, 78, "−0.0703 m/s", 10.0, ORANGE, 700, "middle"),
        svg_arc(170, 60, 18, 200, 20, GREEN),
        svg_txt(170, 118, "Net contact slip = 0 m/s (rolling).", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(128, "After impact, rim motion can cancel centre speed", body)


def friction_sweep():
    return svg_plot(
        "Spin saturates once slip can be stopped",
        [
            ("vn = 0.10", [(i * 0.05, _impact(0.1, 0.1, i * 0.05)[2]) for i in range(21)], BLUE),
            ("vn = 0.02", [(i * 0.05, _impact(0.02, 0.1, i * 0.05)[2]) for i in range(21)], ORANGE),
        ],
        xmax=1.0, ymax=0.8, xticks=[0, 0.25, 0.5, 0.75, 1.0], yticks=[0, 0.2, 0.4, 0.6, 0.8],
        xlab="Friction μ", ylab="Δω (rad/s)",
    )


def gravity_torque():
    body = "".join([
        f'<circle cx="82" cy="52" r="24" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        f'<circle cx="82" cy="52" r="3" fill="{BLUE}"/>',
        svg_line(82, 52, 82, 92, RED, 2.3, arrow=True),
        svg_txt(96, 86, "mg", 10.0, RED, 700),
        svg_txt(82, 20, "Through CG", 10.0, BLUE, 700, "middle"),
        svg_txt(82, 108, "Direct T = 0", 10.0, GREEN, 700, "middle"),
        f'<circle cx="248" cy="52" r="24" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_line(248, 52, 248, 76, BLUE, 1.3, dash=True),
        svg_line(248, 76, 192, 76, ORANGE, 2.3, arrow=True),
        svg_arc(248, 52, 16, 200, 20, GREEN),
        svg_txt(196, 68, "J_t", 10.0, ORANGE, 700, "middle"),
        svg_txt(248, 20, "Contact arm", 10.0, GREEN, 700, "middle"),
        svg_txt(248, 108, "ΔL ≠ 0", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(120, "Uniform gravity acts through the centre of mass", body)


def two_clearances():
    body = "".join([
        _floor(96),
        f'<circle cx="88" cy="70" r="24" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_txt(88, 16, "§7: h = 104 mm", 10.0, RED, 700, "middle"),
        svg_txt(88, 30, "gap = 4 mm", 10.0, ORANGE, 700, "middle"),
        f'<circle cx="248" cy="46" r="24" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_line(248, 70, 248, 96, GREEN, 1.8),
        svg_txt(248, 16, "§3: h = 210 mm", 10.0, GREEN, 700, "middle"),
        svg_txt(260, 84, "110 mm", 10.0, GREEN, 700),
    ])
    return svg_wrap(122, "Two reported clearances imply different heights", body)


def pulse_forces():
    body = "".join([
        f'<circle cx="170" cy="54" r="20" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>',
        svg_line(170, 54, 170, 106, RED, 2.5, arrow=True),
        svg_txt(182, 92, "Down 131 mN", 10.0, RED, 700),
        svg_line(170, 54, 170, 18, GREEN, 2.5, arrow=True),
        svg_txt(182, 26, "Oppose 115.9", 10.0, GREEN, 700),
        svg_line(110, 44, 110, 74, ORANGE, 2.3, arrow=True),
        svg_txt(102, 62, "Net 15.1 mN", 10.0, ORANGE, 700, "end"),
    ])
    return svg_wrap(118, "Fought pulse leaves a smaller downward net force", body)


def sink_graph():
    a = 0.0151 / _m
    au = 0.131 / _m
    return svg_plot(
        "Ideal free-flight downward displacement",
        [
            ("Fought", [(i * 0.1, 1000 * 0.5 * a * (i * 0.1) ** 2) for i in range(31)], BLUE),
            ("Unopp.", [(i * 0.1, 1000 * 0.5 * au * (i * 0.1) ** 2) for i in range(31)], ORANGE),
            ("110 mm", [(0, 110), (3, 110)], RED),
        ],
        xmax=3.0, ymax=200.0, xticks=[0, 1, 2, 3], yticks=[0, 50, 100, 150, 200],
        xlab="Time (s)", ylab="Sink (mm)",
    )


def w10_event():
    body = "".join([
        _floor(90),
        svg_bot(52, 34, 0, 13),
        svg_line(52, 48, 52, 74, RED, 2.2, arrow=True),
        svg_txt(62, 62, "pulse", 10.0, RED, 700),
        svg_bot(166, 76, -25, 13),
        f'<path d="M68 42 Q122 44 152 64" fill="none" stroke="{ORANGE}" stroke-width="1.8" marker-end="url(#ao)"/>',
        svg_arc(166, 76, 22, 115, 350, RED),
        svg_bot(278, 38, -55, 13),
        f'<path d="M180 66 Q224 38 262 38" fill="none" stroke="{BLUE}" stroke-width="1.8" marker-end="url(#ab)"/>',
        svg_txt(278, 66, "spin/abort", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(116, "Hypothesized W10 sequence near the deck", body)


def lookup_index():
    x0, dx = 48.0, 82.0
    parts = [svg_line(22, 56, 318, 56, MUTED, 1.4, arrow=True)]
    for i in range(4):
        xx = x0 + i * dx
        parts.append(svg_line(xx, 46, xx, 66, BLUE, 1.8))
        parts.append(svg_txt(xx, 80, f"{-0.04 + i*0.04:.2f}", 10.0, BLUE, 700, "middle"))
    px = x0 + (0.053 + 0.04) / 0.04 * dx
    parts += [
        f'<circle cx="{px:.1f}" cy="56" r="4.2" fill="{ORANGE}"/>',
        svg_txt(px, 34, "p = 0.053 m", 10.0, ORANGE, 700, "middle"),
        svg_txt(170, 102, "Rounded index = 11 → x = 0.040 m.", 10.0, GREEN, 700, "middle"),
    ]
    return svg_wrap(114, "Round to the nearest aligned x node", "".join(parts))


SVGS = {
    "clearance.svg": clearance,
    "mesh-surface.svg": mesh_surface,
    "mesh-query.svg": mesh_query,
    "marker-fit.svg": marker_fit,
    "fit-residuals.svg": fit_residuals,
    "scale-example.svg": scale_example,
    "rotation-90.svg": rotation_90,
    "distance-field.svg": distance_field,
    "grid-box.svg": grid_box,
    "lipschitz-proof.svg": lipschitz_proof,
    "cell-diagonal.svg": cell_diagonal,
    "node-error.svg": node_error,
    "plane-update.svg": plane_update,
    "curvature.svg": curvature,
    "corner-cache.svg": corner_cache,
    "cache-timing.svg": cache_timing,
    "normal-vector.svg": normal_vector,
    "projection.svg": projection,
    "side-crossing.svg": side_crossing,
    "normal-impulse.svg": normal_impulse,
    "slip-velocity.svg": slip_velocity,
    "angular-impulse.svg": angular_impulse,
    "regime-map.svg": regime_map,
    "rolling-check.svg": rolling_check,
    "friction-sweep.svg": friction_sweep,
    "gravity-torque.svg": gravity_torque,
    "two-clearances.svg": two_clearances,
    "pulse-forces.svg": pulse_forces,
    "sink-graph.svg": sink_graph,
    "w10-event.svg": w10_event,
    "lookup-index.svg": lookup_index,
}


# ---------------------------------------------------------------------------
# 25 native .hb-* HTML cards
# ---------------------------------------------------------------------------

_j_h, _, _, _ = _impact(0.1, 0.1)
_j_l, _, _, _ = _impact(0.02, 0.1)
_a_f = 0.0151 / _m
_a_u = 0.131 / _m

CARDS = {
    "three-questions.svg": hb_trio(
        "Three questions about the nearest surface",
        [
            ("Distance d", ["Centre to surface", "Scalar in metres"], BLUE),
            ("Normal n", ["Unit vector away", "Needed for impulse"], GREEN),
            ("Skin gap d − r", ["Sphere r = 0.1 m", "Negative → overlap"], ORANGE),
        ],
        "Assumes an outside-side nearest surface.",
    ),
    "parking-analogy.svg": hb_trio(
        "Screen first, investigate only when necessary",
        [
            ("Far away", ["Coarse grid", "Skip exact query"], GREEN),
            ("Getting close", ["Exact mesh query", "Cache anchor"], ORANGE),
            ("Small move", ["Plane estimate", "Refresh after 4 mm"], BLUE),
        ],
        "Grid screen carries a conditional mathematical bound.",
    ),
    "transform-stages.svg": hb_chain(
        "Mesh to station coordinate chain",
        [
            ("Vertex", ["mesh"], BLUE),
            ("Scale", ["1.0858"], ORANGE),
            ("Pose", ["D+t_u"], BLUE),
            ("Frame", ["M+t_o"], GREEN),
            ("Station", ["iss_body"], GREEN),
        ],
        "Order matters when combining scale, rotation and translation.",
    ),
    "right-handed.svg": hb_pair(
        "Determinant distinguishes rotation from reflection",
        ("D = diag(−1, 1, −1)", ["Two axis flips", "det D = +1 (180° about Y)"], BLUE),
        ("M: swap + negate", ["Swap X/Y; negate all", "det M = +1 (180° about 1,−1,0)"], GREEN),
        "Product is a proper rotation; positive scale preserves orientation.",
    ),
    "transform-worked.svg": hb_quad(
        "Worked vertex: (1, 2, 0.5)",
        [
            ("Scale & apply D", ["(−1.0858, 2.1716, −0.5429)"], BLUE),
            ("Model translation", ["(9.8501, −0.1649, 4.3077)"], ORANGE),
            ("Composite R + scale", ["(−2.1716, 1.0858, 0.5429)"], BLUE),
            ("Station point", ["(−3.3117, 1.0858, 1.3359)"], GREEN),
        ],
        "Both routes agree to rounding.",
    ),
    "point-vs-normal.svg": hb_pair(
        "A point and a normal need different transforms",
        ("Point p", ["Scale displacement", "Rotate", "Add translation"], BLUE),
        ("Unit normal n", ["Rotate normal", "Normalize", "No translation"], GREEN),
        "Positive uniform scale; nonuniform needs inverse-transpose.",
    ),
    "grid-count.svg": hb_trio(
        "From axis lengths to cache size",
        [
            ("Node counts", ["206 × 66 × 71", "965,316 samples"], BLUE),
            ("Float32 bytes", ["3,861,264 B", "3.682 MiB"], ORANGE),
            ("Query batches", ["20,000 / batch", "49 batches total"], GREEN),
        ],
        "Raw array size only.",
    ),
    "two-gates.svg": hb_pair(
        "Two conservative gates, two different margins",
        ("Contact gate: 180 mm", ["180 − 34.64 = 145.36 mm", "Minus 100 mm radius", "Min skin gap 45.36 mm"], BLUE),
        ("Clearance gate: 220 mm", ["220 − 34.64 = 185.36 mm", "Minus 100 mm radius", "Min skin gap 85.36 mm"], GREEN),
        "Valid in-grid exact samples on outside-side geometry.",
    ),
    "effective-mass.svg": hb_bars(
        "Contact-point effective mass vs actual mass (kg)",
        [
            ("Actual mass", _m, "3.216 kg", BLUE),
            ("Effective mass", _me, f"{_me:.3f} kg", ORANGE),
        ],
        _m,
        "Translation and spin both respond at the contact point.",
    ),
    "friction-regimes.svg": hb_pair(
        "The smaller of two impulse caps wins",
        ("Friction-limited", ["μJn < m_eff × slip", "Residual slip remains"], ORANGE),
        ("Slip-stopping", ["μJn ≥ m_eff × slip", "Zero modeled slip"], GREEN),
        "Scalar model; equal at boundary.",
    ),
    "impulse-frames.svg": hb_pair(
        "Use world angular impulse, then rotate into body",
        ("World contact", ["ΔL_w = r_w × J_t", "Translate by J_t / m"], BLUE),
        ("Body angular update", ["ΔL_b = R(q)ᵀ ΔL_w", "Δω_i = ΔL_b,i / I_i"], GREEN),
        "Mean inertia sizes J; diagonal inertia updates ω.",
    ),
    "heavy-impact.svg": hb_bars(
        "0.10 m/s approach: slip-stopping is smaller (N·s)",
        [
            ("Coulomb μJn", 0.1608, "0.16080", BLUE),
            ("Slip-stopping cap", _j_h, f"{_j_h:.5f}", ORANGE),
            ("Chosen impulse", _j_h, f"{_j_h:.5f}", GREEN),
        ],
        0.17,
        "μ = 0.5; angular change ≈ 0.7034 rad/s.",
    ),
    "light-impact.svg": hb_bars(
        "0.02 m/s approach: friction is smaller (N·s)",
        [
            ("Coulomb μJn", _j_l, f"{_j_l:.5f}", ORANGE),
            ("Slip-stopping cap", _me * 0.1, f"{_me*0.1:.5f}", BLUE),
            ("Chosen impulse", _j_l, f"{_j_l:.5f}", GREEN),
        ],
        0.11,
        "Δω ≈ 0.2372 rad/s; remaining slip ≈ 0.0663 m/s.",
    ),
    "torque-comparison.svg": hb_bars(
        "Torque demand for 0.75 rad/s in 0.5 s (mN·m)",
        [
            ("Logged fan high", 1.1, "1.1", MUTED),
            ("Full X authority", 3.03, "3.03", BLUE),
            ("Full Z authority", 8.19, "8.19", GREEN),
            ("Required about X", 20.43675, "20.44", RED),
            ("Airflow estimate", 0.14, "0.14", ORANGE),
        ],
        22.0,
        "Same-axis demand assumption.",
    ),
    "contact-vs-torque.svg": hb_pair(
        "A large contact impulse can produce spin",
        ("Direct torque", ["20.44 mN·m × 0.5 s", "≈ 0.01022 N·m·s"], BLUE),
        ("Tangential contact", ["0.1 m × 0.1017 N·s", "≈ 0.01017 N·m·s"], ORANGE),
        "Angular momentum comparison (mean I vs Ix).",
    ),
    "braking-time.svg": hb_bars(
        "Ideal brake time from 0.75 rad/s",
        [
            ("X axis", 0.0136245 * 0.75 / 0.00303, "3.37 s", BLUE),
            ("Reported W11 brake", 1.9, "1.90 s", ORANGE),
            ("Z axis", 0.0130568 * 0.75 / 0.00819, "1.20 s", GREEN),
        ],
        3.5,
        "Different axes and initial conditions.",
    ),
    "closure-bars.svg": hb_bars(
        "Time to close reported gaps from rest",
        [
            ("Fought, 4 mm", math.sqrt(0.008 / _a_f), "1.31 s", BLUE),
            ("Fought, 110 mm", math.sqrt(0.22 / _a_f), "6.85 s", RED),
            ("Unopp., 4 mm", math.sqrt(0.008 / _a_u), "0.44 s", GREEN),
            ("Unopp., 110 mm", math.sqrt(0.22 / _a_u), "2.32 s", ORANGE),
            ("Pulse duration", 3.0, "3.00 s", MUTED),
        ],
        7.0,
        "Fought 3 s pulse closes 4 mm, not 110 mm.",
    ),
    "impact-speed-check.svg": hb_bars(
        "4 mm gap: impact speed vs separate example (m/s)",
        [
            ("Fought model", math.sqrt(0.008 * _a_f), "0.0061", BLUE),
            ("Unopposed model", math.sqrt(0.008 * _a_u), "0.0181", ORANGE),
            ("Separate example", 0.1, "0.1000", RED),
        ],
        0.1,
        "0.1 m/s approach is not implied by the fought pulse.",
    ),
    "evidence-chain.svg": hb_chain(
        "Evidence for the proposed mechanism",
        [
            ("Logs", ["Pulse+att."], BLUE),
            ("Geom.", ["Gap"], ORANGE),
            ("Mech.", ["Impulse"], GREEN),
            ("Replay", [".13m/61°"], BLUE),
            ("Audit", ["Raw logs"], RED),
        ],
        "Web signature: 0.13 m / 60° (retrospective n = 1).",
    ),
    "recovery-loop.svg": hb_chain(
        "Reported v2.5 recovery concept",
        [
            ("Detect", ["Error"], RED),
            ("Brake", ["Spin"], ORANGE),
            ("Check", ["|ω|<.05"], GREEN),
            ("Re-fly", ["Goal"], BLUE),
            ("Verify", ["Pose"], GREEN),
        ],
        "Reported W11 success is case evidence.",
    ),
    "mesh-load.svg": hb_chain(
        "Build the exact geometry query once",
        [
            ("Path", ["JPM_DAE"], BLUE),
            ("Load", ["Tris"], BLUE),
            ("Transform", ["s,MD,t"], ORANGE),
            ("Trimesh", ["Build"], GREEN),
            ("Query", ["Prox."], GREEN),
        ],
        "Verify scene transforms, units and topology.",
    ),
    "cache-build.svg": hb_chain(
        "Distance-cache lifecycle",
        [
            ("Check", ["ID+shape"], ORANGE),
            ("Grid", ["Nodes"], BLUE),
            ("Batch", ["Exact"], BLUE),
            ("Persist", ["+meta"], GREEN),
            ("Verify", ["Spots"], RED),
        ],
        "Hardened lifecycle validates cache identity.",
    ),
    "contact-pipeline.svg": hb_chain(
        "From distance screen to angular-rate log",
        [
            ("Coarse", [">0.18"], BLUE),
            ("Exact", ["d, n"], BLUE),
            ("Project", ["d × n"], ORANGE),
            ("Impulse", ["N+slip"], RED),
            ("Log", ["t,d,vn,ω"], GREEN),
        ],
        "Use correct-side normal.",
    ),
    "hardening.svg": hb_pair(
        "Prioritize correctness of geometry before optimizing",
        ("Guard the model", ["Reject outside-grid input", "Validate free-space side", "Invalidate corner cache"], RED),
        ("Guard the artifact", ["Hash mesh + transform", "Validate shape / finite vals", "Exact spot checks"], GREEN),
        "Run targeted regressions after changing behavior.",
    ),
    "next-lesson.svg": hb_trio(
        "Next: Part 5.4 forensics & Module 1.5 judge metrics",
        [
            ("Distance", ["Position tol."], BLUE),
            ("Centering", ["Pointing tol."], GREEN),
            ("Roll", ["Twist tol."], ORANGE),
        ],
        "Check actual schema, units and rules.",
    ),
}


TEXT_REPLS = [
    (
        "**Lesson 16 · Master track · Approximately 2 hours · End of Part 3**",
        "**Lesson 16 · Master track · Approximately 2 hours · Part 5 — Simulation**",
    ),
    ("used in Module 3.5: station.py", "used in Module 5.2: station.py"),
    ("gravity mapping (Module 3.4).", "gravity mapping (Module 5.1)."),
    (
        "## 19. Part 3 complete — next: Part 4",
        "## 19. Next — Module 5.4: Testing, Simulation and Forensic Tools",
    ),
    (
        "**Module 4.1 — Checkpoint anatomy and the three measurements, formally.**",
        "**Module 1.5 — Checkpoint anatomy and the three measurements** (and next in Part 5: **Module 5.4 — Testing, Simulation and Forensic Tools**).",
    ),
    ("from the supplied Module 3.6 notes.", "from the supplied source lesson notes."),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m36", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
