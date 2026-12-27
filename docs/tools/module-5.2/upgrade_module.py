#!/usr/bin/env python3
"""Upgrade Module 4.2 (TSP & Held-Karp) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from math import factorial, log10
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_bot, svg_box, svg_line, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = HERE.parents[1]
MD = DOCS / "source/part-04-mission-planning/module-4.2.md"
IMG = DOCS / "source/_static/images/module-5.2"


def _cnt(n: int):
    st = n * 2 ** (n - 1)
    tr = st * (n - 1) // 2
    cells = n * 2 ** n
    return st, tr, cells, factorial(n) * (n + 1)


def _path_rows(title: str, rows, caption: str) -> str:
    parts = []
    for i, (names, c, desc) in enumerate(rows):
        y = 30.0 + i * 44.0
        x0, dx = 22.0, 210.0 / max(1, len(names) - 1)
        for k, nm in enumerate(names):
            x = x0 + k * dx
            if k < len(names) - 1:
                parts.append(svg_line(x + 11, y, x + dx - 12, y, c, 1.9, arrow=True))
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10.5" fill="{c}" fill-opacity="0.16" stroke="{c}" stroke-width="1.4"/>')
            parts.append(svg_txt(x, y + 3.5, nm, 10.0, c, 700, "middle"))
        parts.append(svg_txt(254, y + 3.5, desc, 10.0, c, 700))
    by = 30.0 + len(rows) * 44.0
    parts.append(svg_txt(170, by, caption, 10.0, "currentColor", 500, "middle"))
    return svg_wrap(by + 12, title, "".join(parts))


# ---------------------------------------------------------------------------
# 22 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def path_vs_cycle():
    body = "".join([
        f'<rect x="10" y="14" width="152" height="106" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="178" y="14" width="152" height="106" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_txt(86, 28, "Classic cycle", 10.2, BLUE, 700, "middle"),
        svg_line(42, 68, 84, 46, BLUE, 1.8, arrow=True),
        svg_line(92, 46, 130, 72, BLUE, 1.8, arrow=True),
        svg_line(126, 78, 48, 76, BLUE, 1.8, arrow=True),
        *[f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="{BLUE}" stroke-width="1.4"/>' + svg_txt(x, y + 3.5, k, 10.0, BLUE, 700, "middle") for x, y, k in [(38, 72, "S"), (86, 44, "A"), (134, 76, "B")]],
        svg_txt(86, 108, "Return to S", 10.0, BLUE, 600, "middle"),
        svg_txt(254, 28, "Fixed-end path", 10.2, GREEN, 700, "middle"),
        svg_line(198, 72, 232, 50, GREEN, 1.8, arrow=True),
        svg_line(240, 50, 274, 70, GREEN, 1.8, arrow=True),
        svg_line(282, 72, 310, 74, GREEN, 1.8, arrow=True),
        *[f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="{c}" stroke-width="1.4"/>' + svg_txt(x, y + 3.5, k, 10.0, c, 700, "middle") for x, y, k, c in [(194, 74, "S", BLUE), (236, 46, "A", GREEN), (278, 72, "B", GREEN), (316, 74, "G", ORANGE)]],
        svg_txt(254, 108, "Finish at G", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(130, "Round trip versus fixed-end path", body)


def fixed_ends():
    parts = [
        f'<circle cx="24" cy="44" r="12" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="1.5"/>',
        svg_txt(24, 47.5, "S", 10.0, BLUE, 700, "middle"),
        f'<circle cx="316" cy="44" r="12" fill="{ORANGE}" fill-opacity="0.18" stroke="{ORANGE}" stroke-width="1.5"/>',
        svg_txt(316, 47.5, "G", 10.0, ORANGE, 700, "middle"),
        svg_line(36, 44, 48, 44, MUTED, 1.4, arrow=True),
        svg_line(292, 44, 304, 44, MUTED, 1.4, arrow=True),
    ]
    for i in range(11):
        xx = 50 + i * 22
        parts.append(f'<rect x="{xx}" y="30" width="19" height="28" rx="3" fill="{GREEN}" fill-opacity="0.18" stroke="{GREEN}"/>')
        parts.append(svg_txt(xx + 9.5, 48, str(i + 1), 10.0, GREEN, 700, "middle"))
    parts.append(svg_txt(170, 82, "11-bit mask: ordinary stops only", 10.0, GREEN, 700, "middle"))
    parts.append(svg_txt(170, 98, "n + 1 = 12 legs for any complete order.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(112, "Eleven ordinary stops; thirteen total nodes", "".join(parts))


def zigzag():
    pts = {"1": (82, 34), "2": (274, 96), "3": (124, 82), "4": (300, 34), "5": (44, 96)}
    parts = [
        f'<rect x="14" y="14" width="312" height="102" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<path d="M26 36 L70 35 M92 37 L262 93 M262 95 L136 83 M136 78 L288 37 M288 37 L56 93" fill="none" stroke="{RED}" stroke-width="1.8" stroke-dasharray="4,2" marker-end="url(#ar)"/>',
    ]
    for k, (x, y) in pts.items():
        parts.append(f'<circle cx="{x}" cy="{y}" r="10" fill="#fff" stroke="{GREEN}" stroke-width="1.5"/>')
        parts.append(svg_txt(x, y + 3.5, k, 10.0, GREEN, 700, "middle"))
    parts.append(svg_txt(170, 132, "List order can cross the corridor repeatedly.", 10.0, RED, 700, "middle"))
    return svg_wrap(142, "List order can cross a corridor repeatedly", "".join(parts))


def shopping_map():
    parts = [f'<rect x="14" y="14" width="312" height="96" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>']
    for i, nm in enumerate("ABCD"):
        xx = 48 + i * 68
        parts.append(f'<rect x="{xx}" y="28" width="36" height="58" rx="4" fill="{BLUE}" fill-opacity="0.16" stroke="{MUTED}"/>')
        parts.append(svg_txt(xx + 18, 61, nm, 10.5, BLUE, 700, "middle"))
    parts += [
        f'<path d="M28 96 V22 H66 V94 H134 V22 H202 V94 H308" fill="none" stroke="{GREEN}" stroke-width="1.9" marker-end="url(#ag)"/>',
        svg_txt(28, 124, "Entry", 10.0, GREEN, 700, "start"),
        svg_txt(312, 124, "Exit", 10.0, ORANGE, 700, "end"),
    ]
    return svg_wrap(136, "Shopping list versus walking order", "".join(parts))


def greedy_geometry():
    nodes = [(44, "B", "−.5m", GREEN), (92, "S", "0", BLUE), (132, "A", "+.4m", GREEN), (296, "G", "+3m", ORANGE)]
    parts = [svg_line(24, 54, 316, 54, MUTED, 1.5, arrow=True)]
    for x, k, pos, c in nodes:
        parts.append(f'<circle cx="{x}" cy="54" r="10.5" fill="#fff" stroke="{c}" stroke-width="1.6"/>')
        parts.append(svg_txt(x, 57.5, k, 10.0, c, 700, "middle"))
        parts.append(svg_txt(x, 78, pos, 10.0, MUTED, 600, "middle"))
    parts += [
        svg_line(92, 34, 128, 34, BLUE, 1.8, arrow=True),
        svg_txt(112, 26, "0.4", 10.0, BLUE, 700, "middle"),
        svg_line(92, 92, 48, 92, ORANGE, 1.8, arrow=True),
        svg_txt(68, 106, "0.5", 10.0, ORANGE, 700, "middle"),
    ]
    return svg_wrap(118, "Nearest first is not necessarily best overall", "".join(parts))


def greedy_routes():
    return _path_rows(
        "Two feasible orders; one global minimum",
        [(("S", "A", "B", "G"), RED, "78.039 s"), (("S", "B", "A", "G"), GREEN, "74.365 s")],
        "Nearer first stop causes a longer final leg.",
    )


def four_stop_routes():
    return _path_rows(
        "Four-stop counterexample: greedy loses 11.509 s",
        [(("S", "C", "D", "B", "A", "G"), RED, "119.25 s"), (("S", "C", "B", "A", "D", "G"), GREEN, "107.74 s")],
        "All five-leg routes include 15 s settle.",
    )


def permutation_tree():
    parts = [
        svg_box(134, 10, 72, 28, "Start S", "", BLUE),
    ]
    top_x = [60, 170, 280]
    for x, k in zip(top_x, "ABC"):
        parts.append(svg_line(170, 38, x, 56, MUTED, 1.2, arrow=True))
        parts.append(svg_box(x - 28, 56, 56, 26, k, "", GREEN))
    leaves = [(60, 34, "ABC"), (60, 86, "ACB"), (170, 144, "BAC"), (170, 196, "BCA"), (280, 254, "CAB"), (280, 306, "CBA")]
    for px, lx, seq in leaves:
        parts.append(svg_line(px, 82, lx, 102, MUTED, 1.1, arrow=True))
        parts.append(f'<rect x="{lx-22}" y="102" width="44" height="24" rx="4" fill="{BLUE}" fill-opacity="0.14" stroke="{BLUE}"/>')
        parts.append(svg_txt(lx, 118, seq, 10.0, BLUE, 700, "middle"))
    parts.append(svg_txt(170, 144, "3 stops = 6 permutations × 4 edges = 24 lookups.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(154, "Three stops: six leaves in the permutation tree", "".join(parts))


def bitmask_checklist():
    bits = [(3, 1), (2, 0), (1, 1)]
    parts = []
    for i, (k, b) in enumerate(bits):
        xx = 34 + i * 96
        col = GREEN if b else MUTED
        parts.append(f'<rect x="{xx}" y="16" width="80" height="54" rx="6" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-width="1.4"/>')
        parts.append(svg_txt(xx + 40, 40, str(b), 14.0, col, 700, "middle"))
        parts.append(svg_txt(xx + 40, 58, f"Stop {k}", 10.0, "currentColor", 600, "middle"))
    parts += [
        svg_txt(170, 92, "101₂ = 4 + 0 + 1 = 5", 10.5, "currentColor", 700, "middle"),
        svg_txt(170, 110, "Full mask for 3 stops = 111₂ = 7.", 10.0, BLUE, 600, "middle"),
    ]
    return svg_wrap(122, "Binary mask 101 means stops 1 and 3 visited", "".join(parts))


def recurrence_pull():
    body = "".join([
        svg_box(12, 16, 128, 38, "D(AB, A) = 27", "ends at A", BLUE),
        svg_box(12, 72, 128, 38, "D(AB, B) = 22", "ends at B", BLUE),
        svg_line(142, 35, 194, 58, ORANGE, 1.8, arrow=True),
        svg_txt(166, 38, "+18", 10.0, ORANGE, 700, "middle"),
        svg_line(142, 91, 194, 68, GREEN, 1.8, arrow=True),
        svg_txt(166, 94, "+11", 10.0, GREEN, 700, "middle"),
        svg_box(196, 44, 132, 42, "D(ABC, C) = 33", "min(45, 33)", GREEN),
        svg_txt(170, 128, "Compare predecessors entering the same state.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(138, "Pull the minimum from all predecessor states", body)


def mask_dag():
    nodes = [
        (60, 26, "001", BLUE), (170, 26, "010", BLUE), (280, 26, "100", BLUE),
        (60, 74, "011", BLUE), (170, 74, "101", BLUE), (280, 74, "110", BLUE),
        (170, 120, "111", GREEN),
    ]
    edges = [(60, 26, 60, 74), (60, 26, 170, 74), (170, 26, 60, 74), (170, 26, 280, 74), (280, 26, 170, 74), (280, 26, 280, 74), (60, 74, 170, 120), (170, 74, 170, 120), (280, 74, 170, 120)]
    parts = [svg_line(x1, y1 + 12, x2, y2 - 12, MUTED, 1.1, arrow=True) for x1, y1, x2, y2 in edges]
    for x, y, lab, c in nodes:
        parts.append(f'<rect x="{x-28}" y="{y-12}" width="56" height="24" rx="5" fill="{c}" fill-opacity="0.16" stroke="{c}" stroke-width="1.3"/>')
        parts.append(svg_txt(x, y + 3.5, lab, 10.0, c, 700, "middle"))
    parts.append(svg_txt(170, 150, "Setting a bit always increases the mask integer.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(160, "Dependency graph: setting a bit increases the mask", "".join(parts))


def numeric_order():
    parts = []
    for i in range(7):
        xx = 12 + i * 46
        c = GREEN if i == 6 else BLUE
        parts.append(f'<rect x="{xx}" y="18" width="38" height="40" rx="5" fill="{c}" fill-opacity="0.16" stroke="{c}"/>')
        parts.append(svg_txt(xx + 19, 34, str(i + 1), 10.2, c, 700, "middle"))
        parts.append(svg_txt(xx + 19, 50, format(i + 1, "03b"), 10.0, "currentColor", 500, "middle"))
        if i < 6:
            parts.append(svg_line(xx + 38, 38, xx + 45, 38, MUTED, 1.2, arrow=True))
    parts.append(svg_txt(170, 82, "3 (011) has 2 bits; 4 (100) has 1 bit — still valid!", 10.0, "currentColor", 600, "middle"))
    return svg_wrap(96, "Numeric order is topological without sorting by size", "".join(parts))


def example_network():
    pts = {"S": (34, 60), "A": (118, 28), "B": (118, 92), "C": (222, 60), "G": (306, 60)}
    edges = [("S", "A", BLUE, False), ("A", "B", BLUE, False), ("B", "C", BLUE, False), ("C", "G", BLUE, False), ("S", "B", MUTED, True), ("A", "C", MUTED, True)]
    parts = []
    for a, b, c, dsh in edges:
        x1, y1 = pts[a]; x2, y2 = pts[b]
        dd = math.hypot(x2 - x1, y2 - y1)
        parts.append(svg_line(x1 + 11 * (x2 - x1) / dd, y1 + 11 * (y2 - y1) / dd, x2 - 13 * (x2 - x1) / dd, y2 - 13 * (y2 - y1) / dd, c, 1.8 if not dsh else 1.2, arrow=True, dash=dsh))
    for k, (x, y) in pts.items():
        col = BLUE if k == "S" else ORANGE if k == "G" else GREEN
        parts.append(f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" stroke="{col}" stroke-width="1.5"/>')
        parts.append(svg_txt(x, y + 3.5, k, 10.0, col, 700, "middle"))
    parts.append(svg_txt(170, 122, "Selected edges shown; see matrix for all costs.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(132, "Illustrative five-node routing graph", "".join(parts))


def state_competition():
    return _path_rows(
        "Two histories enter the exact same cell (111, C)",
        [(("S", "B", "A", "C"), RED, "45 s"), (("S", "A", "B", "C"), GREEN, "33 s")],
        "Only 33 s survives. Parent pointer = B.",
    )


def optimal_route():
    return _path_rows(
        "Reconstructed optimum: 49 seconds",
        [(("S", "A", "B", "C", "G"), GREEN, "49 s")],
        "10 + 12 + 11 + 16 = 49 seconds.",
    )


def growth_log():
    return svg_plot(
        "Factorial brute force vs exponential DP (log₁₀)",
        [
            ("Brute", [(n, log10(_cnt(n)[3])) for n in range(2, 12)], ORANGE),
            ("DP proxy", [(n, log10(sum(_cnt(n)[1:3]))) for n in range(2, 12)], BLUE),
        ],
        xmax=11.0, ymax=9.0, xticks=[2, 4, 6, 8, 10, 11], yticks=[0, 2, 4, 6, 8],
        xlab="Ordinary stops n", ylab="log₁₀(count)",
    )


def ratio_growth():
    return svg_plot(
        "Proxy advantage grows sharply with n",
        [("log₁₀(ratio)", [(n, log10(_cnt(n)[3] / sum(_cnt(n)[1:3]))) for n in range(4, 12)], GREEN)],
        xmax=11.0, ymax=4.0, xticks=[4, 6, 8, 10, 11], yticks=[0, 1, 2, 3, 4],
        xlab="Ordinary stops n", ylab="log₁₀(ratio)",
    )


def fan_complements():
    pos = [{4, 5, 6, 7}, {1, 2, 6, 7}, {2, 3, 4, 7}, {1, 3, 4, 6}, {2, 3, 5, 6}, {0, 3, 6, 7}]
    cols = ["Fx", "Fy", "Fz", "Tx", "Ty", "Tz"]
    parts = [svg_txt(20, 18, "Fan", 10.0, MUTED, 700, "middle")]
    x0, cw = 40.0, 48.0
    for k, c in enumerate(cols):
        parts.append(svg_txt(x0 + (k + 0.5) * cw, 18, c, 10.0, "currentColor", 700, "middle"))
    for i in range(8):
        yy = 26 + i * 19.0
        parts.append(svg_txt(22, yy + 12.5, str(i), 10.0, MUTED, 600, "middle"))
        for k in range(6):
            p = i in pos[k]
            col = BLUE if p else ORANGE
            parts.append(f'<rect x="{x0 + k*cw + 2:.1f}" y="{yy:.1f}" width="{cw-4:.1f}" height="15.5" rx="2.5" fill="{col}" fill-opacity="0.22" stroke="{col}"/>')
            parts.append(svg_txt(x0 + (k + 0.5) * cw, yy + 11.5, "+" if p else "−", 10.5, col, 700, "middle"))
    parts.append(svg_txt(170, 194, "Blue = WP (+), orange = WM (−). WP + WM = wₖ.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(204, "Six rounded columns: every fan has one sign", "".join(parts))


def range_reflection():
    body = "".join([
        svg_line(22, 34, 318, 34, MUTED, 1.3, arrow=True),
        f'<rect x="74" y="22" width="166" height="22" rx="4" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}"/>',
        svg_txt(157, 36.5, "range = max − min", 10.0, BLUE, 700, "middle"),
        svg_line(22, 80, 318, 80, MUTED, 1.3, arrow=True),
        f'<rect x="100" y="68" width="166" height="22" rx="4" fill="{ORANGE}" fill-opacity="0.22" stroke="{ORANGE}"/>',
        svg_txt(183, 82.5, "same range", 10.0, ORANGE, 700, "middle"),
        svg_txt(74, 16, "min a", 10.0, BLUE, 600),
        svg_txt(240, 16, "max a", 10.0, BLUE, 600, "end"),
        svg_txt(100, 62, "C−max", 10.0, ORANGE, 600),
        svg_txt(266, 62, "C−min", 10.0, ORANGE, 600, "end"),
        svg_txt(170, 108, "Peak normalized load unchanged under inversion.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(120, "Reflection preserves max minus min", body)


def fan_example():
    a = [0, 0.018081, 0.018081, 0, 0.01326, 0.01326, 0.031341, 0.031341]
    C = 0.031341
    x0, x1, y_bot = 36.0, 326.0, 128.0
    step = (x1 - x0) / 8.0
    Y = lambda v: y_bot - (v / C) * 86.0
    parts = [
        f'<rect x="14" y="10" width="10" height="10" rx="2" fill="{BLUE}"/>',
        svg_txt(28, 19, "a(y)", 10.0, "currentColor", 600),
        f'<rect x="120" y="10" width="10" height="10" rx="2" fill="{ORANGE}"/>',
        svg_txt(134, 19, "a(−y) = C − a(y)", 10.0, "currentColor", 600),
        svg_line(x0, Y(C), x1, Y(C), MUTED, 1.0, dash=True),
        svg_txt(x0 - 4, Y(C) + 3.5, ".031", 10.0, MUTED, 500, "end"),
        svg_txt(x0 - 4, y_bot + 3.5, "0", 10.0, MUTED, 500, "end"),
    ]
    for i, q in enumerate(a):
        cx = x0 + (i + 0.5) * step
        parts.append(f'<rect x="{cx-11:.1f}" y="{Y(q):.1f}" width="10" height="{max(1.0, y_bot-Y(q)):.1f}" fill="{BLUE}"/>')
        parts.append(f'<rect x="{cx+1:.1f}" y="{Y(C-q):.1f}" width="10" height="{max(1.0, y_bot-Y(C-q)):.1f}" fill="{ORANGE}"/>')
        parts.append(svg_txt(cx, y_bot + 13, str(i), 10.0, "currentColor", 700, "middle"))
    parts.append(svg_txt(170, 158, "max−min = .031341 N; load = .52235 both ways.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(168, "Mixed wrench fixture: reflected per-fan raw forces", "".join(parts))


def reverse_leg():
    body = "".join([
        svg_bot(42, 54, 0, 12),
        svg_bot(298, 54, 65, 12),
        svg_line(60, 40, 280, 40, BLUE, 2.0, arrow=True),
        svg_line(280, 68, 60, 68, ORANGE, 2.0, arrow=True),
        svg_txt(170, 30, "i → j: dir +u", 10.0, BLUE, 700, "middle"),
        svg_txt(170, 86, "j → i: dir −u", 10.0, ORANGE, 700, "middle"),
        svg_txt(42, 86, "Pose i", 10.0, BLUE, 600, "middle"),
        svg_txt(298, 86, "Pose j", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(100, "Reversing a leg reverses matched directions", body)


def next_subset():
    sel = {0, 2, 3, 6, 9}
    parts = []
    for i in range(11):
        xx = 18 + i * 28
        col = GREEN if i in sel else MUTED
        parts.append(f'<rect x="{xx}" y="20" width="23" height="28" rx="4" fill="{col}" fill-opacity="0.20" stroke="{col}"/>')
        parts.append(svg_txt(xx + 11.5, 38, str(i + 1), 10.0, col, 700, "middle"))
    parts += [
        svg_txt(170, 72, "2¹¹ = 2,048 subsets (including empty).", 10.0, "currentColor", 700, "middle"),
        svg_txt(170, 88, "Reuse prefix states across all subsets.", 10.0, BLUE, 600, "middle"),
    ]
    return svg_wrap(100, "Next lesson: choose a feasible subset", "".join(parts))


SVGS = {
    "path-vs-cycle.svg": path_vs_cycle,
    "fixed-ends.svg": fixed_ends,
    "zigzag.svg": zigzag,
    "shopping-map.svg": shopping_map,
    "greedy-geometry.svg": greedy_geometry,
    "greedy-routes.svg": greedy_routes,
    "four-stop-routes.svg": four_stop_routes,
    "permutation-tree.svg": permutation_tree,
    "bitmask-checklist.svg": bitmask_checklist,
    "recurrence-pull.svg": recurrence_pull,
    "mask-dag.svg": mask_dag,
    "numeric-order.svg": numeric_order,
    "example-network.svg": example_network,
    "state-competition.svg": state_competition,
    "optimal-route.svg": optimal_route,
    "growth-log.svg": growth_log,
    "ratio-growth.svg": ratio_growth,
    "fan-complements.svg": fan_complements,
    "range-reflection.svg": range_reflection,
    "fan-example.svg": fan_example,
    "reverse-leg.svg": reverse_leg,
    "next-subset.svg": next_subset,
}


# ---------------------------------------------------------------------------
# 33 native .hb-* HTML cards
# ---------------------------------------------------------------------------

CARDS = {
    "motion-to-route.svg": hb_chain(
        "First price each leg; then choose the global order",
        [
            ("Motion", ["i → j"], BLUE),
            ("Matrix", ["sec/edge"], BLUE),
            ("Held–Karp", ["Min time"], ORANGE),
            ("Execute", ["Feedback"], GREEN),
        ],
        "The model predicts; the planner chooses; the controller executes.",
    ),
    "notebook-state.svg": hb_table(
        "Notebook stores one minimum per state",
        ["Visited set", "Last", "Min cost", "Prev"],
        [
            ["{A, B, C}", "C", "32 min", "B"],
            ["{A, B, C}", "A", "Other state", "…"],
            ["{A, B}", "B", "Other state", "A"],
        ],
        "Each row is identified by BOTH visited set and last stop.",
    ),
    "dominance.svg": hb_bars(
        "Same state, same future: cheaper prefix wins",
        [
            ("Prefix 32 + future 18", 50.0, "50 min", GREEN),
            ("Prefix 37 + future 18", 55.0, "55 min", ORANGE),
        ],
        55.0,
        "If the future is identical, the 5 min advantage persists.",
    ),
    "state-boundary.svg": hb_pair(
        "When can we discard a prefix?",
        ("State is sufficient", ["Same visited set & last node", "Static additive costs"], GREEN),
        ("History matters", ["Time windows / battery", "Residual velocity / risk", "Augment the state"], ORANGE),
        "A proof about the model is not proof about all real dynamics.",
    ),
    "leg-price.svg": hb_chain(
        "From pose pair to one time cost",
        [
            ("Distance", ["‖pⱼ − pᵢ‖"], BLUE),
            ("Turn", ["θ(qᵢ, qⱼ)"], ORANGE),
            ("Profile", ["Sum / max"], GREEN),
            ("Settle", ["+ per leg"], BLUE),
        ],
        "Fixed attitude costs may distinguish equal-distance legs.",
    ),
    "matrix-cost.svg": hb_table(
        "A cost matrix includes the final edge",
        ["From \\ To", "S", "A", "B", "G"],
        [
            ["S", "—", "cSA", "cSB", "cSG"],
            ["A", "cAS", "—", "cAB", "cAG"],
            ["B", "cBS", "cBA", "—", "cBG"],
            ["G", "cGS", "cGA", "cGB", "—"],
        ],
        "Each route sums only chosen directed edges; diagonal unused.",
    ),
    "greedy-totals.svg": hb_bars(
        "Greedy loses 3.6745 seconds",
        [
            ("S, A, B, G", 78.03935, "78.039 s", RED),
            ("S, B, A, G", 74.364833, "74.365 s", GREEN),
        ],
        80.0,
        "Both include three 3 s settles; difference is 0.8 m travel.",
    ),
    "stop-penalty.svg": hb_bars(
        "Extra rest-to-rest stops cost flight time",
        [
            ("One 2 m leg", 2 * math.sqrt(2 / 0.01), "28.284 s", GREEN),
            ("Two 1 m legs", 40.0, "40.000 s", ORANGE),
        ],
        40.0,
        "Flight alone at a = .010, v = .20 cap.",
    ),
    "state-collapse.svg": hb_pair(
        "Many histories collapse into fewer states",
        ("Brute-force prefixes", ["n = 11: 108,505,111", "All partial permutations"], ORANGE),
        ("DP valid states", ["11,264 states", "Visited set + last"], GREEN),
        "Distinct objects; neither count alone is a runtime benchmark.",
    ),
    "bit-operations.svg": hb_table(
        "Test, add and clear one bit",
        ["Operation", "Binary", "Decimal"],
        [
            ["Mask", "101", "5"],
            ["Test stop 2: AND", "101 & 010 = 000", "0"],
            ["Add stop 2: OR", "101 | 010 = 111", "7"],
            ["Clear set bit: XOR", "111 ^ 010 = 101", "5"],
        ],
        "XOR toggles; clear only if the selected bit is set.",
    ),
    "dp-cell.svg": hb_pair(
        "A valid state has its last inside the visited set",
        ("Valid: (101, C)", ["Visited A and C", "Last C is present", "Can relax to B"], GREEN),
        ("Invalid: (101, B)", ["Last B is absent", "Keep value ∞", "Not reachable"], RED),
        "Mask alone loses location; last alone loses visited set.",
    ),
    "goal-min.svg": hb_table(
        "The final goal edge can change the winner",
        ["Full state", "Prefix", "Goal edge", "Total"],
        [
            ["ABC, A", "43", "25", "68"],
            ["ABC, B", "39", "14", "53"],
            ["ABC, C", "33", "16", "49"],
        ],
        "Minimum 49, last C. Goal appended outside DP.",
    ),
    "push-pull.svg": hb_pair(
        "Two implementations of the same recurrence",
        ("Pull", ["For target (M, last)", "Scan predecessors", "Write minimum"], BLUE),
        ("Push", ["For finite state", "Try unvisited node", "Relax destination"], GREEN),
        "Both exact for static additive costs in topological order.",
    ),
    "example-matrix.svg": hb_table(
        "Five-node example costs (seconds)",
        ["From \\ To", "S", "A", "B", "C", "G"],
        [
            ["S", "0", "10", "15", "20", "30"],
            ["A", "10", "0", "12", "18", "25"],
            ["B", "15", "12", "0", "11", "14"],
            ["C", "20", "18", "11", "0", "16"],
            ["G", "30", "25", "14", "16", "0"],
        ],
        "S↔G = 30 added as unused teaching-matrix entry.",
    ),
    "dp-singletons.svg": hb_table(
        "Base case: singleton masks",
        ["Mask", "A", "B", "C"],
        [
            ["001", "10", "∞", "∞"],
            ["010", "∞", "15", "∞"],
            ["100", "∞", "∞", "20"],
        ],
        "Direct from S; invalid cells remain ∞.",
    ),
    "dp-pairs.svg": hb_table(
        "Size-2 prefixes: different last nodes are distinct states",
        ["Mask", "A", "B", "C"],
        [
            ["011", "27", "22", "∞"],
            ["101", "38", "∞", "28"],
            ["110", "∞", "31", "26"],
        ],
        "Fixed two-node set + last has only one order.",
    ),
    "dp-full.svg": hb_table(
        "Full mask 111: compare predecessor candidates",
        ["Last", "Option 1", "Option 2", "Min"],
        [
            ["A", "31 + 12 = 43", "26 + 18 = 44", "43"],
            ["B", "38 + 12 = 50", "28 + 11 = 39", "39"],
            ["C", "27 + 18 = 45", "22 + 11 = 33", "33"],
        ],
        "Goal edge not yet counted.",
    ),
    "terminal-costs.svg": hb_bars(
        "Complete route cost depends on the final edge",
        [
            ("End at A", 68.0, "68 s", ORANGE),
            ("End at B", 53.0, "53 s", BLUE),
            ("End at C", 49.0, "49 s", GREEN),
        ],
        68.0,
        "Minimum includes the goal leg; winner C.",
    ),
    "parent-walk.svg": hb_chain(
        "Walk backward through parent pointers",
        [
            ("111, C", ["Prev B"], BLUE),
            ("011, B", ["Prev A"], BLUE),
            ("001, A", ["Prev −1"], GREEN),
            ("000", ["Reverse"], ORANGE),
        ],
        "Clear known bit with XOR; C, B, A reverses to A, B, C.",
    ),
    "brute-orders.svg": hb_bars(
        "Brute-force oracle: all six permutations",
        [(k, float(v), f"{v} s", GREEN if v == 49 else BLUE)
         for k, v in [("ABC", 49), ("ACB", 53), ("BAC", 61), ("BCA", 69), ("CAB", 64), ("CBA", 68)]],
        70.0,
        "Confirms minimum of the teaching matrix.",
    ),
    "count-states.svg": hb_chain(
        "Count states by fixing one last node",
        [
            ("Last", ["n choices"], BLUE),
            ("Require", ["Bit = 1"], GREEN),
            ("Others", ["2^(n−1)"], ORANGE),
            ("Total", ["n·2^(n−1)"], BLUE),
        ],
        "For n = 11: 11 × 1,024 = 11,264 valid states.",
    ),
    "count-transitions.svg": hb_chain(
        "Count transitions by fixing two different nodes",
        [
            ("Last", ["n"], BLUE),
            ("Next", ["n−1"], ORANGE),
            ("Others", ["2^(n−2)"], GREEN),
            ("Total", ["n(n−1)2^(n−2)"], BLUE),
        ],
        "For n = 11: 11 × 10 × 512 = 56,320 relaxations.",
    ),
    "count-ledger.svg": hb_table(
        "The n = 11 operation-count ledger",
        ["Quantity", "Count"],
        [
            ["Orders", "39,916,800"],
            ["Brute edge lookups", "479,001,600"],
            ["Valid states", "11,264"],
            ["Attempted relaxations", "56,320"],
            ["Dense cells (one table)", "22,528"],
            ["Simplified DP proxy", "78,848"],
            ["Inner membership checks", "123,904"],
        ],
        "479,001,600 / 78,848 = 6,075× proxy ratio.",
    ),
    "memory-growth.svg": hb_bars(
        "Memory grows beyond the practical Python range (GB)",
        [(f"n = {n}", _cnt(n)[2] * 64 / 1e9, f"{_cnt(n)[2] * 64 / 1e9:.3f} GB", GREEN if n <= 20 else RED if n >= 25 else ORANGE)
         for n in (11, 15, 18, 20, 24, 25)],
        54.0,
        "32 bytes/cell/table × 2 tables; exceeds 32 GB at n = 25.",
    ),
    "matrix-symmetry.svg": hb_pair(
        "Mirror a matrix only after verifying symmetry",
        ("Full 13 × 13", ["169 entries", "Required if directed"], BLUE),
        ("Symmetric upper triangle", ["91 incl. diagonal", "78 off-diagonal"], GREEN),
        "DP works without mirroring.",
    ),
    "complement-proof.svg": hb_chain(
        "Global wrench inversion reflects raw allocations",
        [
            ("Raw aᵢ", ["Pos/neg"], BLUE),
            ("Swap", ["WP ↔ WM"], ORANGE),
            ("Sum", ["wₖ const"], GREEN),
            ("Result", ["C − aᵢ(y)"], BLUE),
        ],
        "C = Σ wₖ |yₖ|. Holds for supplied complement fixture.",
    ),
    "sign-set.svg": hb_table(
        "Four worst-case sign combinations are invariant",
        ["Original", "Global inverse"],
        [
            ["(+F, +T)", "(−F, −T)"],
            ["(+F, −T)", "(−F, +T)"],
            ["(−F, +T)", "(+F, −T)"],
            ["(−F, −T)", "(+F, +T)"],
        ],
        "Set equality does not guarantee real schedule reverses.",
    ),
    "exact-sign-caveat.svg": hb_pair(
        "Exact-sign planning is not automatically asymmetric",
        ("Global inversion", ["load(y) = load(−y)", "Complement identity"], GREEN),
        ("May become asymmetric", ["Relative phase/sign changes", "Direction-dependent limits"], ORANGE),
        "Test actual reversed Leg duration before mirroring.",
    ),
    "solver-pipeline.svg": hb_chain(
        "End-to-end Held–Karp implementation",
        [
            ("Matrix", ["Static"], BLUE),
            ("Init", ["Singletons"], BLUE),
            ("Relax", ["Masks ↑"], ORANGE),
            ("Goal", ["Add edge"], GREEN),
            ("Walk", ["Backtrack"], BLUE),
        ],
        "Check n = 0, ∞, missing route, ties, key mapping.",
    ),
    "oracle-tests.svg": hb_pair(
        "Two independent assertions catch different mistakes",
        ("Re-sum returned path", ["Check all ordinary stops", "Start & goal fixed", "Matches stored total"], BLUE),
        ("Brute force", ["Enumerate small cases", "Compare global optimum", "Include directed cases"], GREEN),
        "Model physics tested separately.",
    ),
    "matrix-work.svg": hb_chain(
        "Separate matrix construction from subset search",
        [
            ("Attitudes", ["9 samp."], BLUE),
            ("Signs", ["4/sweep"], ORANGE),
            ("Sweeps", ["41 toy"], GREEN),
            ("169 edges", ["249,444"], BLUE),
        ],
        "36 × 41 × 169 calls under assumed loop count.",
    ),
    "case-compare.svg": hb_table(
        "Source-reported early mission results",
        ["Run", "Checkpoint report", "Time / goal"],
        [
            ["E1", "2/8", "216.5 s; no goal"],
            ["E2", "8/8 Lv3", "262.9 s; goal"],
            ["E3", "8/10", "Different Hard course"],
        ],
        "Observations, not an isolated routing experiment.",
    ),
    "validation-layers.svg": hb_chain(
        "Separate four kinds of validation evidence",
        [
            ("Proof", ["Static"], GREEN),
            ("Oracle", ["Small n"], BLUE),
            ("Calib.", ["Measured"], ORANGE),
            ("Live", ["Rules"], GREEN),
        ],
        "One route match does not prove global physical optimality.",
    ),
}


TEXT_REPLS = [
    (
        "**Lesson 21 · Master track · 2–2.5 hours · Part 5: Planning and motion**",
        "**Lesson 21 · Master track · 2–2.5 hours · Part 4: Mission Planning**",
    ),
    (
        "**Prerequisites:** Module 5.1 (motion profiles and leg-time model), 2.4 (quaternion angle), 2.7 (allocation weights), 4.3 (startup and clocks).",
        "**Prerequisites:** Module 4.1 (motion profiles and leg-time model), 2.4 (quaternion angle), 2.7 (allocation weights), 1.7 (startup and clocks).",
    ),
    ("Module 5.1 answered:", "Module 4.1 answered:"),
    ("Module 5.1’s baseline MotionModel", "Module 4.1’s baseline MotionModel"),
    (
        "**Next — Module 5.3: Budgets, orienteering and the go-home rule.**",
        "**Next — Module 4.3: Budgets, orienteering and the go-home rule.**",
    ),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m52", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
