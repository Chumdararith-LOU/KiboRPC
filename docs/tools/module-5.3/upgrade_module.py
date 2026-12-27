#!/usr/bin/env python3
"""Upgrade Module 4.3 (Budgets & Orienteering) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from math import comb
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
MD = DOCS / "source/part-04-mission-planning/module-4.3.md"
IMG = DOCS / "source/_static/images/module-5.3"


def _ledger(title: str, items, limit: float, caption: str) -> str:
    total = sum(v for _, v, _ in items)
    scale = 296.0 / max(total, limit)
    x, y = 22.0, 30.0
    parts = []
    for lab, v, c in items:
        w = max(2.0, v * scale)
        parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="24" fill="{c}"/>')
        if w >= 30:
            parts.append(svg_txt(x + w / 2, y + 15.5, f"{v:g}", 10.0, "#fff", 700, "middle"))
        x += w
    xlim = 22.0 + limit * scale
    parts.append(svg_line(xlim, 20, xlim, 62, RED, 1.8, dash=True))
    parts.append(svg_txt(xlim, 16, f"Limit {limit:g}", 10.0, RED, 700, "end" if xlim > 260 else "middle"))
    for i, (lab, v, c) in enumerate(items):
        xx = 22 + (i % 2) * 158
        yy = 78 + (i // 2) * 18
        parts.append(f'<rect x="{xx}" y="{yy - 8}" width="9" height="9" rx="2" fill="{c}"/>')
        parts.append(svg_txt(xx + 13, yy, f"{lab} = {v:g}s", 10.0, "currentColor", 600))
    by = 78 + ((len(items) + 1) // 2) * 18 + 6
    parts.append(svg_txt(170, by, caption, 10.0, "currentColor", 500, "middle"))
    return svg_wrap(by + 12, title, "".join(parts))


def _path_rows(title: str, rows, caption: str) -> str:
    parts = []
    for i, (names, c, desc) in enumerate(rows):
        y = 28.0 + i * 38.0
        x0, dx = 22.0, 178.0 / max(1, len(names) - 1)
        for k, nm in enumerate(names):
            x = x0 + k * dx
            if k < len(names) - 1:
                parts.append(svg_line(x + 11, y, x + dx - 12, y, c, 1.9, arrow=True))
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10.5" fill="{c}" fill-opacity="0.16" stroke="{c}" stroke-width="1.4"/>')
            parts.append(svg_txt(x, y + 3.5, nm, 10.0, c, 700, "middle"))
        parts.append(svg_txt(218, y + 3.5, desc, 10.0, c, 700))
    by = 28.0 + len(rows) * 38.0 + 4
    parts.append(svg_txt(170, by, caption, 10.0, "currentColor", 500, "middle"))
    return svg_wrap(by + 12, title, "".join(parts))


# ---------------------------------------------------------------------------
# 16 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def fixed_goal():
    parts = [
        f'<circle cx="28" cy="44" r="12" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}" stroke-width="1.5"/>',
        svg_txt(28, 47.5, "S", 10.0, BLUE, 700, "middle"),
        svg_line(40, 44, 62, 44, BLUE, 1.6, arrow=True),
    ]
    for i in range(3):
        xx = 66 + i * 74
        c = GREEN if i != 1 else MUTED
        parts.append(f'<rect x="{xx}" y="28" width="58" height="32" rx="5" fill="{c}" fill-opacity="0.18" stroke="{c}"/>')
        parts.append(svg_txt(xx + 29, 48, str(i + 1), 10.5, c, 700, "middle"))
    parts += [
        svg_line(274, 44, 296, 44, GREEN, 1.6, arrow=True),
        f'<circle cx="312" cy="44" r="12" fill="{ORANGE}" fill-opacity="0.16" stroke="{ORANGE}" stroke-width="1.5"/>',
        svg_txt(312, 47.5, "G", 10.0, ORANGE, 700, "middle"),
        svg_txt(170, 82, "Subset {1, 3}; stop 2 omitted; G stays last.", 10.0, "currentColor", 600, "middle"),
    ]
    return svg_wrap(96, "The goal is fixed; ordinary stops are optional", "".join(parts))


def hiking_branch():
    body = "".join([
        f'<circle cx="38" cy="54" r="14" fill="{GREEN}" fill-opacity="0.16" stroke="{GREEN}" stroke-width="1.5"/>',
        svg_txt(38, 57.5, "Car", 10.0, GREEN, 700, "middle"),
        f'<circle cx="148" cy="54" r="14" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}" stroke-width="1.5"/>',
        svg_txt(148, 57.5, "You", 10.0, BLUE, 700, "middle"),
        f'<circle cx="290" cy="36" r="15" fill="{ORANGE}" fill-opacity="0.16" stroke="{ORANGE}" stroke-width="1.5"/>',
        svg_txt(290, 39.5, "View", 10.0, ORANGE, 700, "middle"),
        svg_line(164, 52, 272, 38, ORANGE, 2.0, arrow=True),
        svg_txt(218, 34, "12 min", 10.0, ORANGE, 700, "middle"),
        f'<path d="M280 50 Q170 108 54 62" fill="none" stroke="{RED}" stroke-width="1.9" stroke-dasharray="4,2" marker-end="url(#ar)"/>',
        svg_txt(170, 96, "15 min return", 10.0, RED, 700, "middle"),
        svg_txt(148, 26, "32 min used", 10.0, BLUE, 700, "middle"),
        svg_txt(170, 122, "32 + 12 + 15 + 4 = 63 > 60 min (skip).", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(134, "At a junction, check the proposed detour", body)


def subset_lattice():
    nodes = {0: (170, 22), 1: (62, 58), 2: (170, 58), 4: (278, 58), 3: (62, 94), 5: (170, 94), 6: (278, 94), 7: (170, 130)}
    parts = []
    for m, (x, y) in nodes.items():
        for k in range(3):
            if not (m & (1 << k)):
                ax, ay = nodes[m | (1 << k)]
                parts.append(svg_line(x, y + 10, ax, ay - 10, MUTED, 1.0, arrow=True))
    for m, (x, y) in nodes.items():
        c = GREEN if m == 7 else BLUE
        parts.append(f'<rect x="{x-24}" y="{y-10}" width="48" height="20" rx="4" fill="{c}" fill-opacity="0.16" stroke="{c}"/>')
        parts.append(svg_txt(x, y + 3.5, f"{m:03b}", 10.0, c, 700, "middle"))
    parts.append(svg_txt(170, 156, "All 8 subsets live in one DP notebook.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(166, "One notebook spans every subset", "".join(parts))


def middle_lattice():
    vals = [comb(11, k) * (k * 2 ** k + (k * (k - 1) * 2 ** (k - 2) if k >= 2 else 0)) for k in range(1, 12)]
    return svg_plot(
        "Repeated solves peak near the middle (k = 8)",
        [("Proxy count", list(zip(range(1, 12), vals)), BLUE)],
        xmax=11.0, ymax=1_000_000.0, xticks=[1, 3, 5, 7, 8, 9, 11], yticks=[0, 250000, 500000, 750000, 1000000],
        xlab="Subset size k", ylab="Proxy",
        markers=[(8, vals[7], ORANGE)],
    )


def go_home_geometry():
    body = "".join([
        svg_bot(42, 48, 0, 12),
        f'<circle cx="170" cy="48" r="12" fill="#fff" stroke="{BLUE}" stroke-width="1.5"/>',
        svg_txt(170, 51.5, "j", 10.0, BLUE, 700, "middle"),
        f'<circle cx="298" cy="48" r="13" fill="{GREEN}" fill-opacity="0.18" stroke="{GREEN}" stroke-width="1.5"/>',
        svg_txt(298, 51.5, "G", 10.0, GREEN, 700, "middle"),
        svg_line(56, 48, 154, 48, BLUE, 2.0, arrow=True),
        svg_line(184, 48, 282, 48, ORANGE, 2.0, arrow=True),
        svg_txt(106, 36, "c(i, j)", 10.0, BLUE, 700, "middle"),
        svg_txt(234, 36, "gf · c(j, G)", 10.0, ORANGE, 700, "middle"),
        svg_txt(42, 76, "i", 10.0, MUTED, 700, "middle"),
        svg_txt(170, 76, "Candidate", 10.0, MUTED, 600, "middle"),
        svg_txt(298, 76, "Goal", 10.0, GREEN, 600, "middle"),
        svg_txt(170, 98, "t + pad × (next + home) + reserve ≤ L", 10.0, "currentColor", 700, "middle"),
    ])
    return svg_wrap(110, "Before leaving i, budget both future legs", body)


def gate_waterfall():
    return _ledger(
        "Worked gate: 280.5025 s fits",
        [("Elapsed", 180, MUTED), ("Next", 41.2, BLUE), ("Goal", 53.3025, ORANGE), ("Reserve", 6, GREEN)],
        300.0,
        "19.4975 s slack; pad = 1.03, gf = 1.15.",
    )


def past_future():
    body = "".join([
        f'<rect x="16" y="24" width="110" height="44" rx="5" fill="{SLATE}" fill-opacity="0.22" stroke="{MUTED}"/>',
        svg_txt(71, 44, "Measured", 10.0, "currentColor", 700, "middle"),
        svg_txt(71, 58, "unpadded", 10.0, MUTED, 600, "middle"),
        f'<rect x="126" y="24" width="198" height="44" rx="5" fill="{BLUE}" fill-opacity="0.20" stroke="{BLUE}"/>',
        svg_txt(225, 44, "Predicted future + home", 10.0, BLUE, 700, "middle"),
        svg_txt(225, 58, "apply pad here", 10.0, BLUE, 600, "middle"),
        svg_line(126, 14, 126, 80, MUTED, 1.8, dash=True),
        svg_txt(126, 94, "Decision time", 10.0, MUTED, 700, "middle"),
    ])
    return svg_wrap(106, "Do not inflate time already spent", body)


def dominance_state():
    body = "".join([
        svg_box(12, 16, 108, 36, "History A", "120 s prefix", GREEN),
        svg_box(12, 66, 108, 36, "History B", "155 s prefix", ORANGE),
        svg_line(122, 34, 150, 52, GREEN, 1.6, arrow=True),
        svg_line(122, 84, 150, 66, ORANGE, 1.6, arrow=True),
        svg_box(152, 38, 86, 42, "Same state", "M, last ℓ", BLUE),
        svg_line(240, 59, 256, 59, BLUE, 1.6, arrow=True),
        svg_box(258, 38, 72, 42, "Same", "future", BLUE),
        svg_txt(170, 118, "Keep A: admits every continuation of B.", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(128, "Two histories, same visited set and last", body)


def prune_flow():
    body = "".join([
        svg_box(10, 34, 88, 42, "State", "t at i", BLUE),
        svg_line(100, 55, 118, 55, BLUE, 1.6, arrow=True),
        svg_box(120, 34, 88, 42, "Gate ≤ L?", "check", ORANGE),
        svg_line(210, 46, 232, 30, GREEN, 1.6, arrow=True),
        svg_line(210, 64, 232, 80, RED, 1.6, arrow=True),
        svg_box(234, 10, 96, 36, "Yes: relax", "store raw t", GREEN),
        svg_box(234, 64, 96, 36, "No: reject", "no entry", RED),
        svg_txt(170, 118, "Another earlier prefix may still reach (M, j).", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(128, "Rejected transition is not inserted", body)


def winning_route():
    return _path_rows(
        "Budgeted optimum: 240 seconds",
        [(("S", "1", "2", "G"), GREEN, "36 pt")],
        "80 + 100 + 60 = 240 s; skip stop 3.",
    )


def live_mismatch():
    body = "".join([
        svg_box(10, 16, 72, 36, "S → 1", "174 ok", GREEN),
        svg_line(84, 34, 96, 34, GREEN, 1.4, arrow=True),
        svg_box(98, 16, 72, 36, "1 → 3", "275 ok", GREEN),
        svg_line(172, 34, 184, 34, GREEN, 1.4, arrow=True),
        svg_box(186, 16, 72, 36, "3 → 2", "312.5 fail", RED),
        svg_line(260, 34, 272, 34, RED, 1.4, dash=True),
        svg_box(274, 16, 56, 36, "2", "skip", MUTED),
        svg_line(222, 54, 222, 74, ORANGE, 1.6, arrow=True),
        svg_box(164, 76, 116, 32, "3 → G: 260 s", "", ORANGE),
        svg_txt(170, 126, "Enforced path S→1→3→G differs from promise.", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(136, "Full plan fails at its third departure", body)


def route_comparison():
    return _path_rows(
        "Same visited count, different finish",
        [(("S", "1", "2", "G"), GREEN, "240 s / 36 pt"), (("S", "1", "3", "G"), ORANGE, "260 s / 34 pt")],
        "Net disadvantage: 20 s and 2 pt.",
    )


def margin_ledger():
    return _ledger(
        "Margin may reject a route without adding a wait",
        [("Raw finish", 240, BLUE), ("Extra pad", 12, ORANGE), ("Reserve", 6, GREEN)],
        300.0,
        "Stage 2 = 258 s ≤ 300 s.",
    )


def margin_step():
    return svg_plot(
        "Modeled best score as reserve increases",
        [("Best score", [(0, 36), (48, 36), (48.01, 29.3333), (132, 29.3333), (132.01, 16.6667), (195, 16.6667)], GREEN)],
        xmax=205.0, ymax=40.0, xticks=[0, 48, 100, 132, 195], yticks=[0, 10, 20, 30, 40],
        xlab="Reserve (s)", ylab="Score",
    )


def ratio_observations():
    x0, x1 = 92.0, 322.0
    X = lambda v: x0 + (x1 - x0) * (v - 0.9) / 0.35
    parts = []
    for y, vals, nm, thr in [
        (36, [0.95, 1.03, 1.03, 0.973, 0.991, 0.974], "Missions", 1.03),
        (82, [1.11, 1.10, 1.20, 1.13, 1.13], "Goal legs", 1.15),
    ]:
        parts.append(svg_txt(10, y + 4, nm, 10.0, "currentColor", 700))
        parts.append(svg_line(x0, y, x1, y, MUTED, 1.3))
        seen = {}
        for v in vals:
            bk = round(v, 2)
            j = seen.get(bk, 0)
            seen[bk] = j + 1
            parts.append(f'<circle cx="{X(v):.1f}" cy="{y - 8 - j*9:.1f}" r="3.6" fill="{BLUE}"/>')
        tx = X(thr)
        parts.append(svg_line(tx, y - 22, tx, y + 8, ORANGE, 1.5, dash=True))
        parts.append(svg_txt(tx, y - 24, f"{thr:g}", 10.0, ORANGE, 700, "middle"))
    for v in (0.90, 1.00, 1.10, 1.20):
        parts.append(svg_txt(X(v), 106, f"{v:.2f}", 10.0, MUTED, 500, "middle"))
    parts.append(svg_txt(170, 124, "Dashed orange = chosen factor.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(134, "Reported ratios and chosen factors", "".join(parts))


def break_continue():
    body = "".join([
        svg_box(10, 42, 74, 38, "At A", "t = 200 s", BLUE),
        svg_line(86, 52, 114, 32, RED, 1.6, arrow=True),
        svg_line(86, 70, 114, 88, GREEN, 1.6, arrow=True),
        svg_box(116, 14, 88, 36, "Cand. B", "311 s: fail", RED),
        svg_box(116, 70, 88, 36, "Later C", "269 s: ok", GREEN),
        svg_line(206, 88, 238, 66, GREEN, 1.6, arrow=True),
        svg_box(240, 42, 88, 38, "Goal", "Return", ORANGE),
        svg_txt(170, 126, "break goes home; continue tries C from A.", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(136, "A later checkpoint might still fit", body)


SVGS = {
    "fixed-goal.svg": fixed_goal,
    "hiking-branch.svg": hiking_branch,
    "subset-lattice.svg": subset_lattice,
    "middle-lattice.svg": middle_lattice,
    "go-home-geometry.svg": go_home_geometry,
    "gate-waterfall.svg": gate_waterfall,
    "past-future.svg": past_future,
    "dominance-state.svg": dominance_state,
    "prune-flow.svg": prune_flow,
    "winning-route.svg": winning_route,
    "live-mismatch.svg": live_mismatch,
    "route-comparison.svg": route_comparison,
    "margin-ledger.svg": margin_ledger,
    "margin-step.svg": margin_step,
    "ratio-observations.svg": ratio_observations,
    "break-continue.svg": break_continue,
}


# ---------------------------------------------------------------------------
# 36 native .hb-* HTML cards
# ---------------------------------------------------------------------------

CARDS = {
    "boundary-overview.svg": hb_pair(
        "All checkpoints versus a feasible subset",
        ("Full route", ["Optimise order of all stops", "300 s may not suffice", "Goal stays last"], ORANGE),
        ("Budgeted route", ["Choose subset and order", "Check remaining budget", "Goal stays last"], GREEN),
        "Orienteering chooses both subset and sequence.",
    ),
    "reported-full.svg": hb_bars(
        "Reported median fastest full-route time (limit 300 s)",
        [
            ("Hard", 317.0, "317 s", ORANGE),
            ("Very hard", 368.0, "368 s", RED),
        ],
        368.0,
        "Source-reported feasibility study; not re-run here.",
    ),
    "fuel-budget.svg": hb_chain(
        "Fuel reserve analogy",
        [
            ("Used", ["Past"], MUTED),
            ("Trip", ["Est."], BLUE),
            ("Return", ["Est."], ORANGE),
            ("Reserve", ["Buffer"], GREEN),
        ],
        "Same budget structure, with fuel instead of seconds.",
    ),
    "promise-enforcement.svg": hb_pair(
        "The promise must match enforcement",
        ("Planner too optimistic", ["Books impossible branch", "Live gate rejects later", "Wasted detour possible"], RED),
        ("Planner too pessimistic", ["Rejects feasible branch", "Leaves score unused"], ORANGE),
        "Shared gate shape aligns planner and live checks.",
    ),
    "score-cliff.svg": hb_bars(
        "Completion cliff at identical 240 s finish",
        [
            ("1 ordinary + G", 24.0, "24 pt", BLUE),
            ("2 ordinary + G", 36.0, "36 pt", BLUE),
            ("All 3 ordinary + G", 84.0, "84 pt", GREEN),
        ],
        84.0,
        "30-pt bonus only at completion (+48 pt jump at M = 1.2).",
    ),
    "selection-change.svg": hb_pair(
        "Same DP states, different terminal selection",
        ("Full-set TSP", ["Inspect mask 111 only", "Add last → G cost", "Choose min finish"], BLUE),
        ("Orienteering", ["Inspect every reachable mask", "Check feasibility", "Choose count or score"], GREEN),
        "No repeated Held–Karp per subset.",
    ),
    "subset-counts.svg": hb_table(
        "Counting the full eleven-stop table",
        ["Quantity", "Formula", "n = 11"],
        [
            ["Subsets incl. empty", "2ⁿ", "2,048"],
            ["Valid states", "n × 2ⁿ⁻¹", "11,264"],
            ["Valid transitions", "n(n−1) × 2ⁿ⁻²", "56,320"],
            ["Dense cells / table", "n × 2ⁿ", "22,528"],
        ],
        "Before feasibility pruning.",
    ),
    "count-comparison.svg": hb_bars(
        "Consistent proxy: reused versus repeated",
        [
            ("One pass", 78848.0, "78,848", BLUE),
            ("Per subset", 3464208.0, "3,464,208", ORANGE),
        ],
        3464208.0,
        "Ratio = 43.94× (dense cells + valid transitions).",
    ),
    "gate-terms.svg": hb_chain(
        "Read the inequality from left to right",
        [
            ("t", ["Prefix"], MUTED),
            ("pad·next", ["Next leg"], BLUE),
            ("pad·home", ["Adj. goal"], ORANGE),
            ("reserve", ["Slack"], GREEN),
        ],
        "Compare sum against deadline L.",
    ),
    "w4-padding.svg": hb_bars(
        "W4 arithmetic: past must remain unpadded (limit 300 s)",
        [
            ("Past + padded future", 314.7, "314.7 s", RED),
            ("Pad everything", 315.3, "315.3 s", ORANGE),
        ],
        315.3,
        "Difference 0.6 s = 5% × 12 s.",
    ),
    "prefix-vs-total.svg": hb_pair(
        "Raw finish is not the departure gate",
        ("Raw estimate", ["100 + 40 + 150 = 290 s", "Inside raw 300 s limit"], GREEN),
        ("With margin", ["100 + 1.05 × 190 + 6", "305.5 s — reject!"], RED),
        "Every ordinary departure needs the escape check.",
    ),
    "dominance-slack.svg": hb_bars(
        "Earlier prefix keeps its 35-second advantage",
        [
            ("A: raw prefix 120 s", 220.5, "220.5 s", GREEN),
            ("B: raw prefix 155 s", 255.5, "255.5 s", ORANGE),
        ],
        300.0,
        "Identical 90 s future, pad 1.05, reserve 6 s.",
    ),
    "state-boundary.svg": hb_pair(
        "Dominance needs a sufficient state",
        ("Works here", ["Fixed costs and margins", "Same mask and last", "Earlier finish no worse"], GREEN),
        ("May fail", ["Battery / time windows", "Residual motion / grade", "History-dependent rewards"], ORANGE),
        "Add missing state rather than assume optimality.",
    ),
    "dp-insertion.svg": hb_chain(
        "Insert only feasible transitions",
        [
            ("Known", ["M, last"], BLUE),
            ("Try j", ["Unvisited"], BLUE),
            ("Gate?", ["≤ L"], ORANGE),
            ("Relax", ["Raw t+c"], GREEN),
        ],
        "Stored elapsed is raw t + c(i, j), not padded total.",
    ),
    "stage-two.svg": hb_pair(
        "Two distinct feasibility horizons",
        ("Stage 1 (per departure)", ["Past/prefix t unpadded", "Pad next & direct goal", "Checked each insertion"], BLUE),
        ("Stage 2 (selection)", ["Keep pre-plan t₀ raw", "Pad all remaining plan", "Checked on final score"], ORANGE),
        "Stage 2 includes the goal factor.",
    ),
    "stage-gap.svg": hb_bars(
        "Raw 285 s finish passes only Stage 1 (limit 300 s)",
        [
            ("Stage 1", 295.25, "295.25 s", GREEN),
            ("Stage 2", 305.25, "305.25 s", RED),
        ],
        305.25,
        "t₀ = 0, tprev = 200, S = 85, p = 1.05, reserve 6 s.",
    ),
    "objectives.svg": hb_pair(
        "Decide what the planner maximizes",
        ("Count planner", ["1st: more ordinary stops", "2nd: earlier raw finish", "Stage 1, gf = 1"], BLUE),
        ("Score planner", ["1st: higher modeled score", "2nd: earlier adj. finish", "Stage 1 + Stage 2"], GREEN),
        "Clarify tie-breaking and empty fallback.",
    ),
    "count-vs-score.svg": hb_bars(
        "Fewer stops can earn a higher score",
        [
            ("A: 1 stop + G, 30 s", 38.0, "38 pt", GREEN),
            ("B: 2 stops + G, 260 s", 34.0, "34 pt", ORANGE),
        ],
        38.0,
        "n = 3, no bonus either way; score picks A over B.",
    ),
    "sparse-table.svg": hb_table(
        "Only reachable DP keys need storage",
        ["Mask", "1", "2", "3"],
        [
            ["001", "80", "—", "—"],
            ["010", "—", "140", "—"],
            ["011", "—", "180", "—"],
            ["100", "—", "—", "120"],
            ["101", "—", "—", "170"],
            ["110", "—", "190", "—"],
            ["111", "—", "—", "—"],
        ],
        "Six feasible entries; dash means absent.",
    ),
    "solver-pipeline.svg": hb_chain(
        "All subsets, one search",
        [
            ("Matrix", ["Seconds"], BLUE),
            ("Gate+DP", ["All masks"], BLUE),
            ("Select", ["Score/cnt"], ORANGE),
            ("Walk", ["+ Goal"], GREEN),
        ],
        "Handle empty ordinary subset & infeasible fallback.",
    ),
    "course-matrix.svg": hb_table(
        "The five-node boundary course (seconds)",
        ["From \\ To", "S", "1", "2", "3", "G"],
        [
            ["S", "0", "80", "140", "120", "100"],
            ["1", "80", "0", "100", "90", "80"],
            ["2", "140", "100", "0", "70", "60"],
            ["3", "120", "90", "70", "0", "90"],
            ["G", "100", "80", "60", "90", "0"],
        ],
        "Static symmetric teaching matrix with settle included.",
    ),
    "full-orders.svg": hb_bars(
        "All six complete orders, including goal",
        [
            ("1–2–3", 340.0, "340 s", ORANGE),
            ("1–3–2", 300.0, "300 s", GREEN),
            ("2–1–3", 420.0, "420 s", RED),
            ("2–3–1", 380.0, "380 s", ORANGE),
            ("3–1–2", 370.0, "370 s", ORANGE),
            ("3–2–1", 370.0, "370 s", ORANGE),
        ],
        420.0,
        "Fastest raw order hits 300 s before pad or reserve.",
    ),
    "singleton-table.svg": hb_table(
        "Initialize the three singleton states",
        ["Mask / last", "Stage 1", "Stored prefix"],
        [
            ["001 / 1", "174 s", "80 s"],
            ["010 / 2", "216 s", "140 s"],
            ["100 / 3", "226.5 s", "120 s"],
        ],
        "Store raw prefix, not gate value.",
    ),
    "pair-gates.svg": hb_bars(
        "Check all six two-stop prefixes (limit 300 s)",
        [
            ("1 → 2", 254.0, "254 s", GREEN),
            ("1 → 3", 275.0, "275 s", GREEN),
            ("2 → 1", 335.0, "335 s", RED),
            ("2 → 3", 314.0, "314 s", RED),
            ("3 → 1", 304.5, "304.5 s", RED),
            ("3 → 2", 262.5, "262.5 s", GREEN),
        ],
        335.0,
        "Survivors: 011/2, 101/3, 110/2.",
    ),
    "triple-pruned.svg": hb_bars(
        "Every reachable triple attempt fails (limit 300 s)",
        [
            ("1, 2 → 3", 354.0, "354 s", RED),
            ("1, 3 → 2", 312.5, "312.5 s", RED),
            ("3, 2 → 1", 385.0, "385 s", RED),
        ],
        385.0,
        "Remaining orders pruned already at pair stage.",
    ),
    "pruned-notebook.svg": hb_table(
        "Six nonempty reachable states",
        ["Mask", "Last", "Raw t", "Parent"],
        [
            ["001", "1", "80", "S"],
            ["010", "2", "140", "S"],
            ["100", "3", "120", "S"],
            ["011", "2", "180", "1"],
            ["101", "3", "170", "1"],
            ["110", "2", "190", "3"],
        ],
        "3 singletons + 3 pairs; no 111 state.",
    ),
    "candidate-scores.svg": hb_bars(
        "Compare feasible candidates by modeled score",
        [
            ("Direct G", 16.6667, "16.67", MUTED),
            ("1 + G", 29.3333, "29.33", BLUE),
            ("2 + G", 26.6667, "26.67", BLUE),
            ("3 + G", 26.0, "26.00", BLUE),
            ("1, 2 + G", 36.0, "36.00", GREEN),
            ("1, 3 + G", 34.0, "34.00", ORANGE),
            ("3, 2 + G", 35.0, "35.00", ORANGE),
        ],
        36.0,
        "Winner: 1, 2 at 240 s finish.",
    ),
    "goal-factor-bars.svg": hb_bars(
        "Budget a raw 50-second goal leg",
        [
            ("Goal factor 1.15", 57.5, "57.5 s", BLUE),
            ("× general pad 1.03", 59.225, "59.225 s", GREEN),
            ("Worst reported ratio 1.20", 60.0, "60 s", ORANGE),
        ],
        60.0,
        "Combined factor trails worst observed by 0.775 s.",
    ),
    "live-flow.svg": hb_chain(
        "Recompute at each ordinary departure",
        [
            ("State", ["Clock+nav"], BLUE),
            ("Model", ["Mode"], BLUE),
            ("Gate", ["Next+G"], ORANGE),
            ("Act", ["Go/home"], GREEN),
        ],
        "Goal handled separately under hard-stop policy.",
    ),
    "nav-correction.svg": hb_bars(
        "Drift changes the live gate decision (limit 300 s)",
        [
            ("Planned pose + t", 270.25, "270.25 s", GREEN),
            ("Measured pose + t", 306.25, "306.25 s", RED),
        ],
        306.25,
        "Elapsed +15 s, next leg +20 s → flips decision.",
    ),
    "model-switch.svg": hb_pair(
        "Hand-back means a new prediction model",
        ("Fan mode (FAN_MODEL)", ["pad 1.05, gf 1.0", "Use current nav"], BLUE),
        ("JAXA mode (MODEL)", ["pad 1.03, gf 1.15", "Recompute; do not reuse"], ORANGE),
        "Source-reported values; verify remaining controller.",
    ),
    "case-e4.svg": hb_chain(
        "E4: planner promised all ordinary stops",
        [
            ("Full order", ["No budget"], BLUE),
            ("Far end", ["Time gone"], ORANGE),
            ("Live", ["Rejects"], RED),
            ("Goal", ["7 / 10"], GREEN),
        ],
        "Conceptual mechanism from source report.",
    ),
    "e4-e5.svg": hb_bars(
        "Reported checkpoint count: E4 versus E5",
        [
            ("E4 unbudgeted", 7.0, "7 / 10", ORANGE),
            ("E5 budget-aware", 9.0, "9 / 10", GREEN),
        ],
        10.0,
        "Finish 244.3 vs 254.9 s (source report).",
    ),
    "w4-ledger.svg": hb_bars(
        "W4 old versus revised replay budgets (limit 300 s)",
        [
            ("Old: startup + margin", 314.7, "314.7 s", RED),
            ("Revised: raw future", 288.22, "288.22 s", GREEN),
            ("Revised: +6 s goal factor", 294.4, "294.4 s", GREEN),
        ],
        314.7,
        "Assumes 40 s raw goal leg and gf = 1.15.",
    ),
    "w4-scores.svg": hb_bars(
        "W4 score arithmetic (illustrative)",
        [
            ("Reported actual 7 CP", 87.3, "87.3 pt", ORANGE),
            ("Replay all 8, F = 280", 117.3333, "117.33", GREEN),
            ("Counterfactual F = 266", 122.4667, "122.47", BLUE),
        ],
        122.4667,
        "Only first value is source-reported actual.",
    ),
    "next-module.svg": hb_chain(
        "Next: select a route by official score (Module 4.4)",
        [
            ("Subset", ["Base pts"], BLUE),
            ("Finish", ["Time ×"], BLUE),
            ("All?", ["+30 bonus"], ORANGE),
            ("Select", ["Max score"], GREEN),
        ],
        "Module 4.4 optimizes expected score directly.",
    ),
}


TEXT_REPLS = [
    (
        "**Lesson 22 · Master track · 2–2.5 hours · Part 5: Planning and motion**",
        "**Lesson 22 · Master track · 2–2.5 hours · Part 4: Mission Planning**",
    ),
    (
        "In Module 5.2, we found the cheapest route",
        "In Module 4.2, we found the cheapest route",
    ),
    (
        "Remember that Module 5.2 distinguished counts",
        "Remember that Module 4.2 distinguished counts",
    ),
    (
        "**Module 5.4 — Score-optimal planning.**",
        "**Module 4.4 — Score-optimal planning.**",
    ),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m53", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
