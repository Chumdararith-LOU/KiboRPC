#!/usr/bin/env python3
"""Upgrade Module 2.7 (Fan System & Allocation) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_arc, svg_bot, svg_box, svg_line, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)
from fan_labs import (  # noqa: E402
    SIGNS, POS, CENTRE, PLUS, MINUS,
    allocate_raw, allocate, saturate, wrench, load,
)

DOCS = HERE.parents[1]
MD = DOCS / "source/part-02-robot-physics/module-2.7.md"
IMG = DOCS / "source/_static/images/module-2.7"


def _fanset(selected, y=22.0, values=None, col=BLUE) -> str:
    x0, step, bw = 14.0, 39.5, 35.5
    parts = []
    for j in range(8):
        xx = x0 + j * step
        on = j in selected
        fill = col if on else SLATE
        fop = "0.88" if on else "0.14"
        tcol = "#fff" if on else "currentColor"
        parts.append(
            f'<rect x="{xx:.1f}" y="{y:.1f}" width="{bw:.1f}" height="28" rx="4" '
            f'fill="{fill}" fill-opacity="{fop}" stroke="{col if on else MUTED}" stroke-width="1.2"/>'
        )
        parts.append(svg_txt(xx + bw / 2, y + 18, str(j), 10.5, tcol, 700, "middle"))
        if values is not None:
            parts.append(svg_txt(xx + bw / 2, y + 43, str(values[j]), 10.0, "currentColor", 600, "middle"))
    return "".join(parts)


def _groupbars(title: str, first, second, l1: str, l2: str, ymax: float, caption: str = "") -> str:
    x0, x1, y_top, y_bot = 36.0, 326.0, 36.0, 152.0
    step = (x1 - x0) / 8.0
    Y = lambda v: y_bot - (v / ymax) * (y_bot - y_top)
    parts = [
        f'<rect x="14" y="10" width="10" height="10" rx="2" fill="{BLUE}"/>',
        svg_txt(28, 19, l1, 10.0, "currentColor", 600),
        f'<rect x="164" y="10" width="10" height="10" rx="2" fill="{GREEN}"/>',
        svg_txt(178, 19, l2, 10.0, "currentColor", 600),
    ]
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        tv = ymax * frac
        yy = Y(tv)
        parts.append(f'<line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{MUTED}" opacity="0.25"/>')
        parts.append(svg_txt(x0 - 4, yy + 3.5, f"{tv:g}", 10.0, "currentColor", 400, "end"))
    for j, (a, b) in enumerate(zip(first, second)):
        cx = x0 + (j + 0.5) * step
        bw = 11.5
        ha = max(1.0, y_bot - Y(a))
        hb = max(1.0, y_bot - Y(b))
        parts.append(f'<rect x="{cx - bw - 1:.1f}" y="{Y(a):.1f}" width="{bw:.1f}" height="{ha:.1f}" rx="1.5" fill="{BLUE}"/>')
        parts.append(f'<rect x="{cx + 1:.1f}" y="{Y(b):.1f}" width="{bw:.1f}" height="{hb:.1f}" rx="1.5" fill="{GREEN}"/>')
        parts.append(svg_txt(cx, y_bot + 13, str(j), 10.0, "currentColor", 700, "middle"))
    parts.append(f'<line x1="{x0:.1f}" y1="{y_bot:.1f}" x2="{x1:.1f}" y2="{y_bot:.1f}" stroke="currentColor" stroke-width="1.1"/>')
    if caption:
        parts.append(svg_txt(170, 182, caption, 10.0, "currentColor", 500, "middle"))
    return svg_wrap(194 if caption else 174, title, "".join(parts))


# ---------------------------------------------------------------------------
# 17 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def one_way():
    body = "".join([
        f'<rect x="10" y="14" width="152" height="106" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="178" y="14" width="152" height="106" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_bot(58, 62, 0, 14),
        svg_line(76, 62, 138, 62, BLUE, 2.4, arrow=True),
        svg_txt(106, 42, "Positive", 10.0, BLUE, 700, "middle"),
        svg_txt(86, 102, "0 ≤ f ≤ 60 mN", 10.0, "currentColor", 700, "middle"),
        svg_bot(282, 62, 180, 14),
        svg_line(264, 62, 202, 62, GREEN, 2.4, arrow=True),
        svg_txt(234, 42, "Opposite", 10.0, GREEN, 700, "middle"),
        svg_txt(254, 102, "No neg. thrust", 10.0, "currentColor", 700, "middle"),
        svg_txt(170, 138, "Reverse direction uses another fan set.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(148, "Fans provide nonnegative thrust in fixed directions", body)


def geometry():
    coords = []
    for p in POS:
        s = [1 if x > 0 else -1 for x in p]
        coords.append((86 + 34 * s[0] + 24 * s[1], 74 - 13 * s[0] + 10 * s[1] - 28 * s[2]))
    parts = []
    for i in range(8):
        for j in range(i + 1, 8):
            if sum(a != b for a, b in zip(SIGNS[i], SIGNS[j])) == 1:
                parts.append(svg_line(*coords[i], *coords[j], MUTED, 1.1, dash=True))
    for i, (x, y) in enumerate(coords):
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8.5" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="1.3"/>')
        parts.append(svg_txt(x, y + 3.5, str(i), 10.0, BLUE, 700, "middle"))
    parts += [
        svg_box(168, 16, 162, 114, "Body coordinates", "POS (m): .045, .070, .0555", BLUE),
        svg_txt(249, 88, "VEC: .754, .415, .509", 10.0, "currentColor", 600, "middle"),
        svg_txt(249, 106, "Opposite POS / VEC", 10.0, "currentColor", 500, "middle"),
        svg_txt(249, 120, "signs per corner", 10.0, MUTED, 500, "middle"),
        svg_txt(170, 148, "Schematic 8-corner sign layout (not literal cube).", 10.0, "currentColor", 500, "middle"),
    ]
    return svg_wrap(158, "Coordinate sign layout (not a literal cubical robot)", "".join(parts))


def arm_geometry():
    body = "".join([
        f'<circle cx="76" cy="76" r="42" fill="{BLUE}" fill-opacity="0.12" stroke="{BLUE}" stroke-width="1.6"/>',
        f'<circle cx="76" cy="76" r="2.5" fill="{MUTED}"/>',
        f'<circle cx="86" cy="72" r="3.5" fill="{RED}"/>',
        svg_line(86, 72, 118, 38, ORANGE, 2.1, arrow=True),
        f'<circle cx="118" cy="38" r="4.5" fill="{ORANGE}"/>',
        svg_line(118, 38, 96, 62, BLUE, 2.4, arrow=True),
        svg_txt(122, 30, "Fan 0", 10.0, ORANGE, 700, "middle"),
        svg_txt(80, 92, "CG", 10.0, RED, 700, "middle"),
        svg_txt(94, 52, "r", 10.0, ORANGE, 700),
        svg_txt(128, 70, "Force", 10.0, BLUE, 700),
        svg_box(164, 18, 166, 110, "Compute moment", "r = POS − CG", GREEN),
        svg_txt(247, 88, "ARM = r × VEC", 10.0, "currentColor", 600, "middle"),
        svg_txt(247, 104, "Torque = f · ARM", 10.0, "currentColor", 600, "middle"),
        svg_txt(247, 120, "Sum over all 8 fans", 10.0, GREEN, 600, "middle"),
        svg_txt(170, 144, "ARM = torque per unit force (units: m).", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(154, "One fan creates both force and torque", body)


def force_column():
    body = "".join([
        _fanset({4, 5, 6, 7}, y=18, values=["0", "0", "0", "0", "16.6", "16.6", "16.6", "16.6"], col=BLUE),
        svg_line(170, 86, 316, 86, BLUE, 2.6, arrow=True),
        svg_txt(242, 78, "4a × f = 50 mN", 10.2, BLUE, 700, "middle"),
        svg_txt(170, 108, "Labels: individual fan thrust (mN) for +0.05 N.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(120, "Pure +X: four equal pushes add on X", body)


def torque_column():
    body = "".join([
        _fanset({0, 3, 6, 7}, y=18, values=["7.33", "0", "0", "7.33", "0", "0", "7.33", "7.33"], col=GREEN),
        svg_txt(170, 88, "4 × 0.03413 m × 7.326 mN = 1.00 mN·m", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 106, "Antipodal forces cancel; Z moments add.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(118, "Pure +Z torque: antipodal forces cancel, moments add", body)


def column_heatmap():
    labels = ["+Fx", "−Fx", "+Fy", "−Fy", "+Fz", "−Fz", "+Tx", "−Tx", "+Ty", "−Ty", "+Tz", "−Tz"]
    parts = []
    x0, pitch = 44.0, 24.0
    for j, lab in enumerate(labels):
        yy = 14 if j % 2 == 0 else 28
        parts.append(svg_txt(x0 + j * pitch + 10.5, yy, lab, 10.0, "currentColor", 700, "middle"))
    for i in range(8):
        ry = 36 + i * 19.0
        parts.append(svg_txt(38, ry + 13, f"F{i}", 10.0, MUTED, 600, "end"))
        for j in range(12):
            active = i in (PLUS[j // 2] if j % 2 == 0 else MINUS[j // 2])
            col = (BLUE if j < 6 else GREEN) if active else SLATE
            op = "0.86" if active else "0.14"
            parts.append(
                f'<rect x="{x0 + j * pitch:.1f}" y="{ry:.1f}" width="21" height="15.5" rx="2.5" '
                f'fill="{col}" fill-opacity="{op}"/>'
            )
    parts.append(svg_txt(170, 206, "Blue: force shares · Green: torque shares (6/row).", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(216, "The 12 signed allocation columns", "".join(parts))


def sign_example():
    body = "".join([
        _fanset({0, 1, 2, 3, 6, 7}, y=18, values=["16.6", "28.6", "28.6", "16.6", "0", "0", "12.1", "12.1"], col=BLUE),
        svg_txt(170, 86, "−X: fans 0,1,2,3  |  +Y: fans 1,2,6,7", 10.0, "currentColor", 700, "middle"),
        svg_txt(170, 104, "Fans 1 & 2 sum both contributions (mN).", 10.0, BLUE, 600, "middle"),
    ])
    return svg_wrap(116, "Add the contributions: −X and +Y", body)


def antipodal():
    pairs = [(0, 7), (1, 4), (2, 5), (3, 6)]
    parts = []
    for i, (a, b) in enumerate(pairs):
        px = 10 + i * 81.5
        cx = px + 38.0
        parts.append(f'<rect x="{px:.1f}" y="16" width="76" height="92" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>')
        parts.append(svg_txt(cx, 32, f"F{a} ↔ F{b}", 10.0, "currentColor", 700, "middle"))
        parts.append(f'<circle cx="{cx-16:.1f}" cy="54" r="9" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="1.3"/>')
        parts.append(f'<circle cx="{cx+16:.1f}" cy="54" r="9" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}" stroke-width="1.3"/>')
        parts.append(svg_txt(cx - 16, 57.5, str(a), 10.0, BLUE, 700, "middle"))
        parts.append(svg_txt(cx + 16, 57.5, str(b), 10.0, GREEN, 700, "middle"))
        parts.append(svg_line(cx - 22, 78, cx + 18, 78, BLUE, 2.0, arrow=True))
        parts.append(svg_line(cx + 22, 92, cx - 18, 92, GREEN, 2.0, arrow=True))
    parts.append(svg_txt(170, 128, "Each pair has VECᵢ + VECⱼ = 0; all 8 sum to zero.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(138, "Opposite fan directions cancel in pairs", "".join(parts))


_y_ex = (0.03, 0.02, 0.02, 0.0005, 0.0005, 0.0005)
_raw_ex = allocate_raw(_y_ex)
_f_ex = allocate(_y_ex)

_v_ex = (0.1, 0.1, 0, 0, 0, 0)
_fv_ex = allocate(_v_ex)
_sv_ex = saturate(_fv_ex)


def common_bars():
    return _groupbars(
        "Remove 3.663 mN from every fan",
        [1000 * x for x in _raw_ex],
        [1000 * x for x in _f_ex],
        "Raw allocation",
        "After shift",
        50.0,
        "Peak 42.2 → 38.5 mN; total 208.0 → 178.7 mN.",
    )


def pwm_curve():
    return svg_plot(
        "Thrust is quadratic in duty (not linear)",
        [("Thrust (mN)", [(i / 40, 60 * (i / 40) ** 2) for i in range(41)], BLUE)],
        xmax=1.0,
        ymax=60.0,
        xticks=[0, 0.25, 0.5, 0.75, 1.0],
        yticks=[0, 15, 30, 45, 60],
        xlab="Duty fraction",
        ylab="Force (mN)",
        markers=[(0.5, 15.0, GREEN), (math.sqrt(0.95), 57.0, ORANGE)],
    )


def veer_bars():
    return _groupbars(
        "Mixed command: four fans hit the protection cliff",
        [1000 * x for x in _fv_ex],
        [1000 * x for x in _sv_ex],
        "Requested",
        "Protected",
        100.0,
        "Survivors 1, 2, 6, 7. Fans 4 & 5 drop out.",
    )


def veer_vector():
    ox, oy = 46.0, 118.0
    body = "".join([
        svg_line(ox, oy, ox + 98, oy, MUTED, 1.4, arrow=True),
        svg_line(ox, oy, ox, oy - 98, MUTED, 1.4, arrow=True),
        svg_line(ox, oy, ox + 66, oy - 66, BLUE, 2.3, arrow=True),
        svg_line(ox, oy, ox, oy - 66, GREEN, 2.5, arrow=True),
        svg_arc(ox, oy, 38, 45, 90, ORANGE),
        svg_txt(ox + 100, oy + 12, "+Xb", 10.0, MUTED, 700, "end"),
        svg_txt(ox - 6, oy - 92, "+Yb", 10.0, MUTED, 700, "end"),
        svg_txt(ox + 70, oy - 66, "Req", 10.0, BLUE, 700),
        svg_txt(ox + 14, oy - 50, "45°", 10.0, ORANGE, 700),
        svg_txt(ox + 6, oy - 72, "Prot.", 10.0, GREEN, 700),
        svg_box(164, 18, 166, 114, "What changed?", "X: 100 → 0 mN", RED),
        svg_txt(247, 88, "Y: 100 → 99.55 mN", 10.0, GREEN, 600, "middle"),
        svg_txt(247, 104, "100% forward force lost", 10.0, RED, 700, "middle"),
        svg_txt(247, 120, "Protected command only", 10.0, MUTED, 500, "middle"),
    ])
    return svg_wrap(144, "Requested diagonal force → protected sideways force", body)


def cliff_curve():
    scl = 0.06 / _fv_ex[1]
    samples = sorted(set([i / 50 for i in range(63)] + [scl - 1e-7, scl + 1e-7]))
    data = [(s, wrench(saturate([x * s for x in _fv_ex]))) for s in samples]
    return svg_plot(
        "Mixing X and Y: forward component collapses",
        [
            ("Req Fx", [(s, 100 * s) for s in samples], MUTED),
            ("Prot Fx", [(s, 1000 * r[0]) for s, r in data], RED),
            ("Prot Fy", [(s, 1000 * r[1]) for s, r in data], GREEN),
        ],
        xmax=1.25,
        ymax=130.0,
        xticks=[0, 0.25, 0.5, 0.75, 1.0, 1.25],
        yticks=[0, 30, 60, 90, 120],
        xlab="Common multiplier s",
        ylab="Force (mN)",
    )


def load_gauge():
    x0, w = 24.0, 292.0
    w80, w95 = w * 0.80, w * 0.95
    body = "".join([
        f'<rect x="{x0}" y="42" width="{w80:.1f}" height="28" rx="4" fill="{GREEN}" fill-opacity="0.72"/>',
        f'<rect x="{x0+w80:.1f}" y="42" width="{w95-w80:.1f}" height="28" fill="{ORANGE}" fill-opacity="0.78"/>',
        f'<rect x="{x0+w95:.1f}" y="42" width="{w-w95:.1f}" height="28" rx="2" fill="{RED}" fill-opacity="0.78"/>',
        svg_txt(x0 + w80 / 2, 60, "Plan ≤ 0.80", 10.2, "#fff", 700, "middle"),
        svg_line(x0 + w80, 32, x0 + w80, 78, GREEN, 1.8),
        svg_line(x0 + w95, 26, x0 + w95, 84, ORANGE, 1.8),
        svg_line(x0 + w, 26, x0 + w, 78, RED, 1.8),
        svg_txt(x0 + w80, 92, "48 mN", 10.0, GREEN, 700, "middle"),
        svg_txt(x0 + w95, 22, "57", 10.0, ORANGE, 700, "middle"),
        svg_txt(x0 + w, 22, "60", 10.0, RED, 700, "end"),
        svg_txt(170, 114, "Maximum allocated fan demand / 60 mN.", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(126, "Budget bands: plan 80%, limit 95%, full 100%", body)


def cg_bias():
    body = "".join([
        f'<circle cx="72" cy="70" r="40" fill="{BLUE}" fill-opacity="0.12" stroke="{BLUE}" stroke-width="1.6"/>',
        f'<circle cx="72" cy="70" r="2.8" fill="{MUTED}"/>',
        f'<circle cx="88" cy="58" r="3.6" fill="{RED}"/>',
        svg_line(72, 70, 88, 58, ORANGE, 2.0, arrow=True),
        svg_line(72, 70, 146, 70, BLUE, 2.4, arrow=True),
        svg_txt(72, 86, "Centre", 10.0, MUTED, 600, "middle"),
        svg_txt(94, 52, "CG", 10.0, RED, 700),
        svg_txt(144, 62, "F", 10.2, BLUE, 700, "end"),
        svg_box(164, 18, 166, 102, "Reference change", "Tcg = Tcentre − CG × F", ORANGE),
        svg_txt(247, 88, "Pure F adds torque bias", 10.0, "currentColor", 500, "middle"),
        svg_txt(247, 104, "Pure T (F=0): no bias", 10.0, GREEN, 600, "middle"),
        svg_txt(170, 134, "Offset enlarged; |CG| ≈ 2.034 mm.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(144, "Moving the torque reference introduces a cross-product term", body)


def homogeneity():
    return svg_plot(
        "Load grows linearly along a fixed wrench direction",
        [
            ("Example A", [(i * 0.1, load(_y_ex) * i * 0.1) for i in range(21)], GREEN),
            ("Veer ex.", [(i * 0.1, load(_v_ex) * i * 0.1) for i in range(21)], BLUE),
        ],
        xmax=2.0,
        ymax=3.2,
        xticks=[0, 0.5, 1.0, 1.5, 2.0],
        yticks=[0, 0.8, 1.6, 2.4, 3.2],
        xlab="Positive multiplier",
        ylab="Load",
    )


def force_envelope():
    cx, cy = 94.0, 76.0
    dx, dy = 72.0, 39.6
    pts = f"{cx+dx:.1f},{cy:.1f} {cx:.1f},{cy-dy:.1f} {cx-dx:.1f},{cy:.1f} {cx:.1f},{cy+dy:.1f}"
    body = "".join([
        svg_line(14, cy, 174, cy, MUTED, 1.1, dash=True),
        svg_line(cx, 18, cx, 132, MUTED, 1.1, dash=True),
        f'<polygon points="{pts}" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="2.0"/>',
        svg_line(cx, cy, cx + 26, cy - 26, GREEN, 2.0, arrow=True),
        svg_txt(174, cy + 12, "Fx", 10.0, MUTED, 700, "end"),
        svg_txt(cx + 5, 22, "Fy", 10.0, MUTED, 700),
        svg_txt(cx + dx, cy - 6, "181", 10.0, BLUE, 700, "end"),
        svg_txt(cx - 5, cy - dy - 4, "99.6", 10.0, BLUE, 700, "end"),
        svg_txt(cx + 30, cy - 26, "45°", 10.0, GREEN, 700),
        svg_box(188, 16, 142, 114, "Capacity (N)", "+X: 0.181003", BLUE),
        svg_txt(259, 86, "+Y: 0.099552", 10.0, "currentColor", 500, "middle"),
        svg_txt(259, 102, "XY diag: 0.090831", 10.0, "currentColor", 500, "middle"),
        svg_txt(259, 118, "3D weak: 0.070992", 10.0, RED, 700, "middle"),
        svg_txt(170, 148, "Pure-force XY slice (mN), centre torque = 0.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(158, "Pure-force allocator envelope: XY slice", body)


SVGS = {
    "one-way.svg": one_way,
    "geometry.svg": geometry,
    "arm-geometry.svg": arm_geometry,
    "force-column.svg": force_column,
    "torque-column.svg": torque_column,
    "column-heatmap.svg": column_heatmap,
    "sign-example.svg": sign_example,
    "antipodal.svg": antipodal,
    "common-bars.svg": common_bars,
    "pwm-curve.svg": pwm_curve,
    "veer-bars.svg": veer_bars,
    "veer-vector.svg": veer_vector,
    "cliff-curve.svg": cliff_curve,
    "load-gauge.svg": load_gauge,
    "cg-bias.svg": cg_bias,
    "homogeneity.svg": homogeneity,
    "force-envelope.svg": force_envelope,
}


# ---------------------------------------------------------------------------
# 23 native .hb-* HTML cards
# ---------------------------------------------------------------------------

CARDS = {
    "wrench-eight.svg": hb_pair(
        "Six requested components → eight fan magnitudes",
        ("Body wrench (6)", ["Fx, Fy, Fz (N)", "Tx, Ty, Tz (N·m)"], BLUE),
        ("Fan magnitudes (8)", ["f0, f1, f2, f3", "f4, f5, f6, f7", "0 ≤ fᵢ ≤ 0.06 N"], GREEN),
        "Allocation maps six signed demands to eight nonnegative magnitudes.",
    ),
    "pipeline.svg": hb_chain(
        "From desired wrench to robot acceleration",
        [
            ("Allocate", ["Sign tables"], BLUE),
            ("Shift", ["Sub. min"], GREEN),
            ("Duty", ["Sqrt"], ORANGE),
            ("Protect", ["Clip / top 4"], RED),
            ("Realise", ["Lag + noise"], BLUE),
        ],
        "The final body wrench enters the equations of motion in Module 2.6.",
    ),
    "direction-table.svg": hb_table(
        "Directions: all eight sign combinations",
        ["Fan", "VEC x", "VEC y", "VEC z", "POS signs"],
        [
            [str(j), *("+" if v > 0 else "−" for v in s), "".join("−" if v > 0 else "+" for v in s)]
            for j, s in enumerate(SIGNS)
        ],
        "a = .754180, b = .414799, c = .509072. POS signs opposite to VEC signs.",
    ),
    "matrix.svg": hb_trio(
        "Six rows × eight columns: A f = wrench",
        [
            ("Matrix A (6×8)", ["Each column is one", "fan's unit wrench."], BLUE),
            ("Vector f (8×1)", ["f0..f7 (N)", "0 ≤ fᵢ ≤ 0.06"], ORANGE),
            ("Wrench (6×1)", ["Fx, Fy, Fz, Tx, Ty, Tz", "Rank 6 → nullity 2"], GREEN),
        ],
        "Two null-space directions allow shifting fan magnitudes with zero net wrench.",
    ),
    "anisotropy.svg": hb_bars(
        "50 mN request: peak fan effort differs by direction",
        [
            ("+X", 16.574, "16.57 mN", BLUE),
            ("+Y", 30.135, "30.14 mN", ORANGE),
            ("+Z", 24.554, "24.55 mN", GREEN),
        ],
        60.0,
        "60 mN per-fan cap; Y costs 1.82× the peak demand of X.",
    ),
    "torque-cap.svg": hb_bars(
        "Different moment arms create different torque caps (mN·m)",
        [
            ("X torque", 3.027283, "3.03", ORANGE),
            ("Y torque", 4.547706, "4.55", BLUE),
            ("Z torque", 8.190399, "8.19", GREEN),
        ],
        8.190399,
        "Pure torque caps at 60 mN on the selected four fans.",
    ),
    "sign-split.svg": hb_chain(
        "A negative command never needs a negative fan magnitude",
        [
            ("Signed y", ["Fx = −50 mN"], ORANGE),
            ("Split", ["y⁺=0, y⁻=50"], BLUE),
            ("Select WM", ["Fans 0–3"], GREEN),
            ("Output", ["16.57 mN ea"], BLUE),
        ],
        "Positive/negative parts multiply nonnegative column weights.",
    ),
    "torque-cancellation.svg": hb_table(
        "Centre moment coefficients also sum to zero (m)",
        ["Fan", "X (m)", "Y (m)", "Z (m)"],
        [
            [str(j), *(f"{v:+.6f}" for v in CENTRE[j])]
            for j in range(4)
        ] + [["Sum", "0.000000", "0.000000", "0.000000"]],
        "Opposite corner repeats the cross product; CG force term cancels too.",
    ),
    "null-groups.svg": hb_pair(
        "Two independent wrench-free directions",
        ("All ones", ["[+1, +1, +1, +1, +1, +1, +1, +1]", "Common shift; maps to zero wrench."], BLUE),
        ("Alternating parity", ["[−1, +1, −1, +1, −1, +1, −1, +1]", "Second null vector in the model."], GREEN),
        "Adding any scalar multiple leaves force and torque unchanged.",
    ),
    "example-contributions.svg": hb_pair(
        "Example A: fan 6 receives five contributions",
        ("Force shares", ["Fx: 9.945 mN", "Fy: 12.054 mN", "Fz: 0 mN"], BLUE),
        ("Torque shares", ["Tx: 9.910 mN", "Ty: 6.597 mN", "Tz: 3.663 mN", "Total: 42.168 mN"], GREEN),
        "All five nonzero per-unit weight shares add directly.",
    ),
    "common-balance.svg": hb_pair(
        "Both X groups lose the same amount",
        ("Before shift", ["+X group: 123.869 mN", "−X group: 84.091 mN", "Diff: 39.778 mN"], BLUE),
        ("After shift", ["+X group: 109.218 mN", "−X group: 69.439 mN", "Diff: 39.778 mN"], GREEN),
        "Subtracting 4 × 3.663 mN cancels in the difference; Fx stays 30 mN.",
    ),
    "regimes.svg": hb_pair(
        "Two regimes, one discontinuous rule",
        ("0–3 requests > 60 mN", ["Clip each over-limit fan only.", "Other fans keep their values."], BLUE),
        ("4+ requests > 60 mN", ["Top four forced to 60 mN.", "Other four switched OFF (0)."], RED),
        "Exactly 60 mN does not count as over the limit.",
    ),
    "pure-vs-mixed.svg": hb_pair(
        "Pure overload keeps direction; mixed overload may not",
        ("Pure +X", ["Req: (200, 0, 0) mN", "Prot: (181.00, 0, 0) mN", "Same direction, smaller scale"], GREEN),
        ("Mixed +X/+Y", ["Req: (100, 100, 0) mN", "Prot: (0, 99.55, 0) mN", "Forward force drops to zero"], RED),
        "Both trigger the four-fan rule; surviving fan directions differ.",
    ),
    "planning-samples.svg": hb_quad(
        "Nine attitude samples × four sign cases = 36 evaluations",
        [
            ("+F, +T", ["Sampled at 9 leg attitudes"], BLUE),
            ("+F, −T", ["Sampled at 9 leg attitudes"], GREEN),
            ("−F, +T", ["Sampled at 9 leg attitudes"], ORANGE),
            ("−F, −T", ["Sampled at 9 leg attitudes"], RED),
        ],
        "Worst evaluated allocation guides planning; sampling is not a continuous proof.",
    ),
    "limiter.svg": hb_chain(
        "Torque-first runtime guard",
        [
            ("Torque only", ["Compute load"], BLUE),
            ("Cap torque", ["≤ 0.57"], ORANGE),
            ("Hold torque", ["Bisect F scale"], GREEN),
            ("Check output", ["≤ 0.95"], BLUE),
        ],
        "Final allocation check prevents commanded saturation.",
    ),
    "code-flow.svg": hb_chain(
        "One wrench goes through the simulator",
        [
            ("allocate", ["WP/WM − min"], BLUE),
            ("load", ["Peak / FMAX"], ORANGE),
            ("saturate", ["Protection"], RED),
            ("wrench_of", ["Sum F and T"], GREEN),
        ],
        "Force rotates to world; torque stays body (Module 2.6).",
    ),
    "w6-signature.svg": hb_bars(
        "W6 source-reported push vs predicted four-fan signature",
        [
            ("Predicted +X", 181.003, "181.0 mN", BLUE),
            ("Inferred extra +X", 174.0, "174 mN", ORANGE),
        ],
        181.003,
        "Difference ≈ 7 mN (3.87%); supports the handoff hypothesis.",
    ),
    "handback.svg": hb_pair(
        "Release only after the robot has stabilised",
        ("Moving handoff", ["Residual linear/angular speed", "Receiver requests strong brake", "Protection can distort wrench"], RED),
        ("Brake then release", ["Keep guarded command authority", "Verify rest & spin contract", "Hand back once stabilised"], GREEN),
        "Conceptual control contract; verify thresholds against project code.",
    ),
    "case-results.svg": hb_trio(
        "Reported redesign outcomes",
        [
            ("Offline v2.0", ["3/10 perfect", "7 hand-backs"], RED),
            ("Offline v2.1", ["10/10 perfect", "0 hand-backs"], GREEN),
            ("Web W7 onward", ["30/30 Lv3", "0 hand-backs", "W12: 0 overload rows"], BLUE),
        ],
        "Source-reported results; not re-run inside this docs package.",
    ),
    "lab-f-method.svg": hb_chain(
        "Find the first 10% distortion boundary",
        [
            ("Normalize", ["Load = 1"], BLUE),
            ("Breakpoints", ["60 mN cross"], ORANGE),
            ("Measure", ["CG error"], GREEN),
            ("First cross", ["Bisect cliff"], BLUE),
        ],
        "Zero error at load ≤ 1; watch for discontinuous cliffs.",
    ),
    "lab-f-results.svg": hb_trio(
        "5,000 seeded directions: first >10% distortion (load)",
        [
            ("Minimum", ["1.02490", "No crossing below 1"], GREEN),
            ("Median", ["1.11329", "Model-specific"], BLUE),
            ("Maximum", ["1.15970", "34 cliff intervals"], ORANGE),
        ],
        "Not a reason to exceed the 0.95 runtime load cap.",
    ),
    "formula-map.svg": hb_quad(
        "Six allocation relationships to remember",
        [
            ("Allocate & Shift", ["fraw = WP y⁺ + WM y⁻", "f = fraw − min(fraw)"], BLUE),
            ("Duty & Load", ["d = √(f / 0.06)", "load = max(f) / 0.06"], ORANGE),
            ("Cap", ["1 / load(unit dir.)"], GREEN),
            ("CG torque", ["Tcg = Tcentre − CG × F"], RED),
        ],
        "Respect units, reference axes and final command limits.",
    ),
    "next-module.svg": hb_chain(
        "Next: JAXA's pipeline & ROS transport (Module 2.8)",
        [
            ("Wrench", ["Allocated F, T"], BLUE),
            ("ROS (1.4)", ["Topics/actions"], ORANGE),
            ("Pipeline (2.8)", ["fsm→prop→thr"], GREEN),
            ("Dynamics", ["Real motion"], BLUE),
        ],
        "Building on Module 1.4 (ROS), Module 2.8 traces every stage from wrench to motion.",
    ),
}


TEXT_REPLS = [
    ("## 31. Part 2 complete — where are we going next?", "## 31. Where are we going next?"),
    (
        "Part 3 opens **Module 3.1 — ROS in Plain English**.",
        "Building on **Module 1.4 — ROS in Plain English**, we move next to **Module 2.8 — JAXA's Pipeline: From Wrench to Motion**.",
    ),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m27", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
