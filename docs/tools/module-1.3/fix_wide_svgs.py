#!/usr/bin/env python3
"""Regenerate Module 1.3's two remaining >340px SVGs at viewBox width 340."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parents[2] / "source/_static/images/module-1.3"
STYLE = "<style>:root{color:#28313b}@media(prefers-color-scheme:dark){:root{color:#e6e8ed}}</style>"

BLUE = "#2563eb"
GREEN = "#16a34a"
ORANGE = "#d97706"
SLATE = "#64748b"
MUTED = "#9ca3af"


def make_w12_scores() -> str:
    # Plot y: 0 -> 168, 200 -> 28 (height 140)
    def sy(val: float) -> float:
        return 168.0 - (val / 200.0) * 140.0

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 205" role="img">',
        "<title>W12 — Audited competition scores</title>",
        STYLE,
    ]
    for tick in [0, 40, 80, 120, 160, 200]:
        yy = sy(tick)
        parts.append(f'<line x1="42" y1="{yy:.1f}" x2="326" y2="{yy:.1f}" stroke="{MUTED}" opacity="0.28"/>')
        parts.append(f'<text x="36" y="{yy + 3.5:.1f}" text-anchor="end" font-size="10" fill="currentColor">{tick}</text>')

    parts.append('<path d="M42 28 V168 H326" stroke="currentColor" stroke-width="1.2" fill="none"/>')

    bars = [
        ("Normal", 162.01, 66, 56),
        ("Hard", 172.98, 156, 56),
        ("Very Hard", 188.14, 246, 56),
    ]
    for label, val, bx, bw in bars:
        top = sy(val)
        bh = 168.0 - top
        cx = bx + bw / 2.0
        parts.append(f'<rect x="{bx}" y="{top:.1f}" width="{bw}" height="{bh:.1f}" rx="3" fill="{BLUE}"/>')
        parts.append(
            f'<text x="{cx:.1f}" y="{top - 6:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{BLUE}">{val:.2f} pt</text>'
        )
        parts.append(f'<text x="{cx:.1f}" y="186" text-anchor="middle" font-size="10.5" fill="currentColor">{label}</text>')

    parts.append("</svg>\n")
    return "".join(parts)


def make_dependency_graph() -> str:
    # 9 nodes matching original Graphviz DAG exactly
    nodes = {
        "U":  (22, 12, 136, 28, "user_template.py", BLUE),
        "SP": (184, 12, 134, 28, "startup_probe.py", SLATE),
        "FM": (16, 70, 96, 28, "fanmode.py", ORANGE),
        "J":  (204, 70, 114, 28, "judge_link.py", SLATE),
        "FC": (10, 128, 82, 28, "fanctl.py", ORANGE),
        "S":  (104, 128, 82, 28, "scorer.py", SLATE),
        "P":  (198, 128, 90, 28, "planner.py", SLATE),
        "F":  (18, 188, 84, 28, "fans.py", GREEN),
        "G":  (136, 188, 110, 28, "geometry.py", GREEN),
    }

    def edge(d: str) -> str:
        return f'<path d="{d}" fill="none" stroke="{MUTED}" stroke-width="1.35" marker-end="url(#arr)"/>'

    # All 13 directed edges from original Graphviz dependency-graph.svg:
    # U->FM, U->P, U->S, U->J, U->G, FM->FC, FM->S, FM->G, FC->G, FC->F, S->G, P->G, SP->J
    edges = [
        # U -> FM
        "M74 40 L64 68",
        # U -> S (between FM and J)
        "M120 40 L142 126",
        # U -> P (diagonal right past J left)
        "M140 40 L186 96 L228 126",
        # U -> J
        "M158 32 L214 68",
        # U -> G (routed neatly down the right corridor at x=306)
        "M158 26 L170 26 L170 54 L326 54 L326 202 L248 202",
        # SP -> J
        "M258 40 L258 68",
        # FM -> FC
        "M52 98 L52 126",
        # FM -> S
        "M86 98 L124 126",
        # FM -> G (routed neatly between FC and S)
        "M96 98 L96 168 L156 187",
        # FC -> F
        "M52 156 L52 186",
        # FC -> G
        "M74 156 L138 187",
        # S -> G
        "M152 156 L176 186",
        # P -> G
        "M238 156 L212 186",
    ]

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 232" role="img">',
        "<title>Module dependency graph across the Kibo-RPC codebase</title>",
        STYLE,
        "<defs>"
        f'<marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">'
        f'<path d="M0 1 L9 5 L0 9 Z" fill="{MUTED}"/></marker>'
        "</defs>",
    ]

    for d in edges:
        parts.append(edge(d))

    for _, (x, y, w, h, label, col) in nodes.items():
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-width="1.35"/>'
        )
        parts.append(
            f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + 3.5:.1f}" text-anchor="middle" '
            f'font-size="10" font-weight="600" fill="currentColor">{label}</text>'
        )

    parts.append("</svg>\n")
    return "".join(parts)


def validate(path: Path) -> None:
    root = ET.parse(path).getroot()
    titles = [c for c in list(root) if c.tag.endswith("title") and (c.text or "").strip()]
    assert titles, f"{path.name}: missing root <title>"
    vb_w = float(root.attrib["viewBox"].split()[2])
    assert vb_w <= 340.0, f"{path.name}: viewBox width {vb_w} > 340"
    sizes = [
        float(re.match(r"[0-9.]+", el.attrib["font-size"]).group(0))
        for el in root.iter()
        if el.tag.endswith(("text", "tspan")) and "font-size" in el.attrib
    ]
    assert sizes and min(sizes) >= 10.0, f"{path.name}: min font {min(sizes)} < 10.0"


def main() -> None:
    for fname, fn in [("w12-scores.svg", make_w12_scores), ("dependency-graph.svg", make_dependency_graph)]:
        p = OUT_DIR / fname
        p.write_text(fn(), encoding="utf-8")
        validate(p)
        print(f"OK {fname} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
