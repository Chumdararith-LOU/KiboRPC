#!/usr/bin/env python3
"""Upgrade Module 4.4 (Score-Optimal Planning) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_box, svg_line, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = HERE.parents[1]
MD = DOCS / "source/part-04-mission-planning/module-4.4.md"
IMG = DOCS / "source/_static/images/module-5.4"


def _ledger(title: str, items, limit: float, caption: str) -> str:
    total = sum(v for _, v, _ in items)
    scale = 296.0 / max(total, limit)
    x, y = 22.0, 30.0
    parts = []
    for lab, v, c in items:
        w = max(2.0, v * scale)
        parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="24" fill="{c}"/>')
        if w >= 28:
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


def _crossing(title: str, A: float, base: float, tie: float, caption: str) -> str:
    x0, x1, y_top, y_bot = 38.0, 326.0, 34.0, 152.0
    X = lambda t: x0 + (x1 - x0) * t / 380.0
    Y = lambda s: y_bot - (s / 230.0) * (y_bot - y_top)
    parts = [
        f'<rect x="{x0}" y="{y_top}" width="{X(300)-x0:.1f}" height="{y_bot-y_top:.1f}" fill="{GREEN}" fill-opacity="0.10"/>',
        f'<rect x="{X(300):.1f}" y="{y_top}" width="{x1-X(300):.1f}" height="{y_bot-y_top:.1f}" fill="{RED}" fill-opacity="0.10"/>',
        svg_txt((x0 + X(300)) / 2, y_top - 6, "Valid ≤ 300 s", 10.0, GREEN, 700, "middle"),
        svg_txt((X(300) + x1) / 2, y_top - 6, "> 300", 10.0, RED, 700, "middle"),
        svg_line(X(300), y_top, X(300), y_bot, RED, 1.5, dash=True),
        svg_line(x0, Y(A), x1, Y(A), BLUE, 2.0),
        svg_line(X(0), Y(2 * base), X(300), Y(base), GREEN, 2.1),
        svg_line(X(300), Y(base), X(380), Y(base * (2 - 380 / 300)), RED, 1.8, dash=True),
        f'<circle cx="{X(tie):.1f}" cy="{Y(A):.1f}" r="4.0" fill="{ORANGE}"/>',
        svg_txt(min(x1 - 4, X(tie) - 4), Y(A) - 8, f"{tie:.1f}s", 10.0, ORANGE, 700, "end"),
    ]
    for t in (0, 100, 200, 300, 380):
        parts.append(svg_txt(X(t), y_bot + 13, str(t), 10.0, MUTED, 500, "middle"))
    for v in (0, 100, 200):
        parts.append(svg_txt(x0 - 4, Y(v) + 3.5, str(v), 10.0, MUTED, 500, "end"))
    parts.append(svg_txt(170, 184, caption, 10.0, "currentColor", 500, "middle"))
    return svg_wrap(194, title, "".join(parts))


# ---------------------------------------------------------------------------
# 16 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def bonus_unlock():
    body = "".join([
        f'<rect x="18" y="28" width="174" height="32" rx="4" fill="{BLUE}"/>',
        svg_txt(105, 48, "7 photos = USD 70", 10.0, "#fff", 700, "middle"),
        f'<rect x="194" y="28" width="38" height="32" rx="2" fill="{GREEN}"/>',
        svg_txt(213, 48, "+10", 10.0, "#fff", 700, "middle"),
        f'<rect x="234" y="28" width="88" height="32" rx="4" fill="{ORANGE}"/>',
        svg_txt(278, 48, "+30 bonus", 10.0, "#fff", 700, "middle"),
        svg_txt(170, 82, "Complete portfolio: USD 110 base.", 10.2, GREEN, 700, "middle"),
        svg_txt(170, 98, "Final stop unlocks marginal +USD 40.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(110, "Final required photo unlocks the bonus", body)


def count_layout():
    parts = [
        f'<circle cx="24" cy="42" r="11" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}" stroke-width="1.4"/>',
        svg_txt(24, 45.5, "S", 10.0, BLUE, 700, "middle"),
        svg_line(35, 42, 46, 42, BLUE, 1.4, arrow=True),
    ]
    for i in range(7):
        xx = 48 + i * 33
        parts.append(f'<rect x="{xx}" y="28" width="28" height="28" rx="4" fill="{GREEN}" fill-opacity="0.18" stroke="{GREEN}"/>')
        parts.append(svg_txt(xx + 14, 46, str(i + 1), 10.0, GREEN, 700, "middle"))
    parts += [
        svg_line(279, 42, 299, 42, GREEN, 1.6, arrow=True),
        f'<circle cx="314" cy="42" r="12" fill="{ORANGE}" fill-opacity="0.18" stroke="{ORANGE}" stroke-width="1.5"/>',
        svg_txt(314, 45.5, "G", 10.0, ORANGE, 700, "middle"),
        svg_txt(170, 78, "n = 7 ordinary  |  N = 8 total including G", 10.0, "currentColor", 700, "middle"),
    ]
    return svg_wrap(92, "The fixed goal counts only if it qualifies", "".join(parts))


def multiplier_line():
    return svg_plot(
        "Valid multiplier decreases from 2 to 1",
        [("M(T)", [(0, 2.0), (150, 1.5), (300, 1.0)], BLUE)],
        xmax=300.0, ymax=2.0, xticks=[0, 75, 150, 225, 300], yticks=[0, 0.5, 1.0, 1.5, 2.0],
        xlab="Finish T (s)", ylab="Multiplier",
        markers=[(150, 1.5, ORANGE), (300, 1.0, GREEN)],
    )


def score_lines():
    return svg_plot(
        "Score decreases linearly at fixed base",
        [
            ("Base 70", [(0, 140), (300, 70)], BLUE),
            ("Base 110", [(0, 220), (300, 110)], GREEN),
        ],
        xmax=300.0, ymax=240.0, xticks=[0, 60, 120, 180, 240, 300], yticks=[0, 60, 120, 180, 240],
        xlab="Finish T (s)", ylab="Score",
    )


def tie_outside():
    return _crossing("Tie is outside the allowed finish domain", 93.333333, 110.0, 345.454545, "B wins for all valid finishes ≤ 300 s.")


def tie_inside():
    return _crossing("A real score crossing within the time limit", 126.0, 110.0, 256.363636, "Complete route wins before 256.36 s.")


def chain_course():
    xs = [24 + i * 39 for i in range(8)]
    parts = []
    for i, x in enumerate(xs):
        c = BLUE if i == 0 else GREEN
        if i < 7:
            ec = BLUE if i < 6 else ORANGE
            parts.append(svg_line(x + 10, 36, xs[i + 1] - 11, 36, ec, 1.6, arrow=True))
            parts.append(svg_txt((x + xs[i + 1]) / 2, 22, "5" if i < 6 else "210", 10.0, ec, 700, "middle"))
        parts.append(f'<circle cx="{x}" cy="36" r="9.5" fill="#fff" stroke="{c}" stroke-width="1.4"/>')
        parts.append(svg_txt(x, 39.5, "S" if i == 0 else str(i), 10.0, c, 700, "middle"))
    parts += [
        f'<circle cx="308" cy="96" r="11" fill="{ORANGE}" fill-opacity="0.16" stroke="{ORANGE}" stroke-width="1.5"/>',
        svg_txt(308, 99.5, "G", 10.0, ORANGE, 700, "middle"),
        f'<path d="M{xs[6]} 46 Q272 86 296 94" fill="none" stroke="{GREEN}" stroke-width="1.6" marker-end="url(#ag)"/>',
        svg_txt(262, 86, "30 s", 10.0, GREEN, 700, "middle"),
        svg_line(xs[7], 46, 304, 84, ORANGE, 1.6, arrow=True),
        svg_txt(314, 68, "40", 10.0, ORANGE, 700),
        svg_txt(140, 96, "Partial 60 s  ·  Full 280 s", 10.0, "currentColor", 700, "middle"),
    ]
    return svg_wrap(120, "Directed teaching course: two eligible choices", "".join(parts))


def full_at_deadline():
    return svg_plot(
        "One-missing threshold vs total count N",
        [("Threshold (s)", [(n, 300 * (2 - (n + 3) / (n - 1))) for n in range(5, 13)], BLUE)],
        xmax=12.0, ymax=200.0, xticks=[5, 6, 7, 8, 9, 10, 11, 12], yticks=[0, 50, 100, 150, 200],
        xlab="Total N", ylab="Threshold (s)",
        markers=[(8, 128.5714286, ORANGE)],
    )


def dual_ledger():
    return _ledger(
        "Stage 2 gate for expected finish 268 s",
        [("Elapsed", 12, MUTED), ("Ordinary", 216.3, BLUE), ("Goal", 47.38, ORANGE), ("Reserve", 6, GREEN)],
        300.0,
        "Score uses 268 s; gate is 281.68 s (slack 18.32 s).",
    )


def ulp_scale():
    X = lambda v: 94.0 + 226.0 * (math.log10(v) + 15.0) / 7.0
    rows = [
        (26, "ULP @ 165", math.ulp(165), BLUE),
        (56, "Gap", 165 - 164.99999999996334, ORANGE),
        (86, "Epsilon", 1e-9, GREEN),
    ]
    parts = [svg_line(X(10 ** k), 12, X(10 ** k), 98, MUTED, 0.7, dash=True) for k in range(-15, -7)]
    for k in (-15, -13, -11, -9):
        parts.append(svg_txt(X(10 ** k), 112, f"1e{k}", 10.0, MUTED, 500, "middle"))
    for y, lab, val, col in rows:
        parts.append(svg_txt(10, y + 4, lab, 10.0, "currentColor", 700))
        parts.append(svg_line(94, y, X(val), y, col, 2.8))
        parts.append(f'<circle cx="{X(val):.1f}" cy="{y}" r="4.0" fill="{col}"/>')
    parts.append(svg_txt(170, 128, "Log scale (pt); gap ≈ 1,290 ULPs << ε.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(138, "Tolerance is much larger than float spacing", "".join(parts))


def epsilon_band():
    body = "".join([
        f'<rect x="14" y="26" width="96" height="36" rx="4" fill="{RED}" fill-opacity="0.20" stroke="{RED}"/>',
        f'<rect x="112" y="26" width="116" height="36" fill="{BLUE}" fill-opacity="0.20" stroke="{BLUE}"/>',
        f'<rect x="230" y="26" width="96" height="36" rx="4" fill="{GREEN}" fill-opacity="0.20" stroke="{GREEN}"/>',
        svg_txt(62, 48, "Reject", 10.0, RED, 700, "middle"),
        svg_txt(170, 48, "Tie: earlier T", 10.0, BLUE, 700, "middle"),
        svg_txt(278, 48, "New wins", 10.0, GREEN, 700, "middle"),
        svg_txt(112, 78, "−ε", 10.0, BLUE, 700, "middle"),
        svg_txt(170, 78, "0", 10.0, "currentColor", 700, "middle"),
        svg_txt(228, 78, "+ε", 10.0, BLUE, 700, "middle"),
        svg_txt(170, 98, "ε = 10⁻⁹ points (candidate − incumbent).", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(110, "Absolute epsilon band around incumbent", body)


def epsilon_chain():
    body = "".join([
        svg_box(12, 20, 92, 46, "A (100 s)", "100.0", GREEN),
        svg_line(106, 43, 122, 43, BLUE, 1.6, arrow=True),
        svg_box(124, 20, 92, 46, "B (90 s)", "−0.7e−9", BLUE),
        svg_line(218, 43, 234, 43, ORANGE, 1.6, arrow=True),
        svg_box(236, 20, 92, 46, "C (80 s)", "−1.4e−9", ORANGE),
        svg_txt(170, 88, "Each step ≤ ε, yet C drifts > ε below A.", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(102, "Pairwise epsilon chaining can drift", body)


def global_band():
    body = "".join([
        f'<rect x="16" y="26" width="174" height="32" rx="4" fill="{GREEN}" fill-opacity="0.20" stroke="{GREEN}"/>',
        f'<rect x="192" y="26" width="132" height="32" rx="4" fill="{RED}" fill-opacity="0.20" stroke="{RED}"/>',
        svg_txt(103, 18, "Eligible band (max − ε)", 10.0, GREEN, 700, "middle"),
        svg_txt(258, 18, "Outside band", 10.0, RED, 700, "middle"),
        f'<circle cx="44" cy="42" r="10" fill="{GREEN}"/>',
        svg_txt(44, 45.5, "A", 10.0, "#fff", 700, "middle"),
        f'<circle cx="154" cy="42" r="10" fill="{BLUE}"/>',
        svg_txt(154, 45.5, "B", 10.0, "#fff", 700, "middle"),
        f'<circle cx="260" cy="42" r="10" fill="{RED}"/>',
        svg_txt(260, 45.5, "C", 10.0, "#fff", 700, "middle"),
        svg_txt(170, 78, "Pick earliest finish B inside global max − ε.", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(90, "Global tolerance band avoids sequential drift", body)


def w4_old():
    return _ledger(
        "W4 old whole-plan arithmetic",
        [("Offset", 12, MUTED), ("Future", 287.7, BLUE), ("Reserve", 15, ORANGE)],
        300.0,
        "314.7 > 300 s; rejects modeled full plan.",
    )


def w4_new():
    return _ledger(
        "Revised modeled full route fits Stage 2",
        [("Raw future", 282.22, BLUE), ("+6s adj.", 6.18, ORANGE), ("Reserve", 6, GREEN)],
        300.0,
        "Gate 294.4 s; slack 5.6 s (F ≈ 280 s).",
    )


def edge_teaser():
    x0, w = 24.0, 292.0
    X = lambda m: x0 + w * m / 0.12
    body = "".join([
        f'<rect x="{x0}" y="28" width="{X(0.10)-x0:.1f}" height="28" rx="4" fill="{GREEN}" fill-opacity="0.20" stroke="{GREEN}"/>',
        f'<rect x="{X(0.10):.1f}" y="28" width="{X(0.12)-X(0.10):.1f}" height="28" rx="2" fill="{RED}" fill-opacity="0.20" stroke="{RED}"/>',
        svg_line(X(0.10), 18, X(0.10), 68, RED, 1.8, dash=True),
        f'<circle cx="{X(0.06):.1f}" cy="42" r="5" fill="{BLUE}"/>',
        f'<circle cx="{X(0.08):.1f}" cy="42" r="4.5" fill="{GREEN}"/>',
        f'<circle cx="{X(0.11):.1f}" cy="42" r="4.5" fill="{RED}"/>',
        svg_txt(X(0.06), 18, "Target .06", 10.0, BLUE, 700, "middle"),
        svg_txt(X(0.08), 76, ".08 ok", 10.0, GREEN, 700, "middle"),
        svg_txt(X(0.11), 76, ".11 out", 10.0, RED, 700, "middle"),
        svg_txt(x0, 96, "0", 10.0, MUTED, 600),
        svg_txt(X(0.10), 96, "0.10 m limit", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(108, "Target offset and outward position error", body)


SVGS = {
    "bonus-unlock.svg": bonus_unlock,
    "count-layout.svg": count_layout,
    "multiplier-line.svg": multiplier_line,
    "score-lines.svg": score_lines,
    "tie-outside.svg": tie_outside,
    "tie-inside.svg": tie_inside,
    "chain-course.svg": chain_course,
    "full-at-deadline.svg": full_at_deadline,
    "dual-ledger.svg": dual_ledger,
    "ulp-scale.svg": ulp_scale,
    "epsilon-band.svg": epsilon_band,
    "epsilon-chain.svg": epsilon_chain,
    "global-band.svg": global_band,
    "w4-old.svg": w4_old,
    "w4-new.svg": w4_new,
    "edge-teaser.svg": edge_teaser,
}


# ---------------------------------------------------------------------------
# 37 native .hb-* HTML cards (NOTE: USD instead of $ to avoid raw_html_math!)
# ---------------------------------------------------------------------------

CARDS = {
    "module-pipeline.svg": hb_chain(
        "From leg cost to expected score",
        [
            ("4.1 motion", ["Leg est."], BLUE),
            ("4.2 routing", ["Held–Karp"], BLUE),
            ("4.3 budget", ["Prune"], ORANGE),
            ("4.4 score", ["Maximize"], GREEN),
        ],
        "Feasibility and objective are distinct.",
    ),
    "proxy-vs-objective.svg": hb_pair(
        "Count is a proxy; score is the objective",
        ("Count first", ["Most ordinary stops", "Earliest finish on tie", "Higher count always wins"], BLUE),
        ("Score first", ["Base + bonus points", "× time multiplier", "Earlier finish on tie"], GREEN),
        "Policies may select different eligible routes.",
    ),
    "lex-order.svg": hb_table(
        "Lexicographic comparison: count then finish",
        ["Route", "Ordinary count", "Finish", "Rank"],
        [
            ["A", "5", "100 s", "3"],
            ["B", "6", "260 s", "2"],
            ["C", "6", "240 s", "1"],
        ],
        "C beats B on finish and A on count.",
    ),
    "photo-money.svg": hb_bars(
        "The complete portfolio pays more (analogy in USD)",
        [
            ("7 photos × 1.20", 84.0, "USD 84", ORANGE),
            ("8 photos + bonus × 1.10", 121.0, "USD 121", GREEN),
        ],
        121.0,
        "Full portfolio pays USD 37 more despite finishing later.",
    ),
    "reverse-money.svg": hb_bars(
        "Sometimes the smaller portfolio wins (analogy in USD)",
        [
            ("7 photos × 1.80", 126.0, "USD 126", GREEN),
            ("8 photos + bonus × 1.0667", 117.3333, "USD 117.33", ORANGE),
        ],
        126.0,
        "Count-first picks 8; score-first picks 7.",
    ),
    "count-conventions.svg": hb_table(
        "Do not mix the two counting conventions",
        ["Interpretation", "Ordinary n", "Total N", "Complete base"],
        [
            ["W4 arithmetic", "7", "8", "110 pt"],
            ["Literal source Lab A", "8", "9", "120 pt"],
        ],
        "10 pt per qualified checkpoint + 30 pt completion bonus.",
    ),
    "score-anatomy.svg": hb_chain(
        "Score = base points × time multiplier",
        [
            ("Count", ["10(k+1)"], BLUE),
            ("Bonus", ["+30 all"], ORANGE),
            ("Factor", ["2−T/300"], GREEN),
            ("Score", ["B × M"], GREEN),
        ],
        "Goal must qualify; valid finish T ≤ 300 s.",
    ),
    "base-cliff.svg": hb_bars(
        "Base points jump at completion (N = 8)",
        [
            ("5 total", 50.0, "50", BLUE),
            ("6 total", 60.0, "60", BLUE),
            ("7 total", 70.0, "70", BLUE),
            ("8 total", 110.0, "110", GREEN),
        ],
        110.0,
        "Last stop adds 40 base points; others add 10.",
    ),
    "fixed-time-cliff.svg": hb_bars(
        "Same 240 s finish, different qualified count (M = 1.2)",
        [
            ("6 total", 72.0, "72 pt", BLUE),
            ("7 total", 84.0, "84 pt", BLUE),
            ("8 total", 132.0, "132 pt", GREEN),
        ],
        132.0,
        "Last required stop adds 48 modeled points at M = 1.2.",
    ),
    "seconds-worth.svg": hb_bars(
        "Saving ten seconds on the same route",
        [
            ("Base 70", 2.33333, "+2.333 pt", BLUE),
            ("Base 110", 3.66667, "+3.667 pt", GREEN),
        ],
        3.66667,
        "Same checkpoints; both finish times valid.",
    ),
    "lab-a-routes.svg": hb_pair(
        "Main example: eight total required",
        ("A: partial", ["7 total passed", "Finish 200 s", "Base 70"], BLUE),
        ("B: full", ["8 total passed", "Finish 240 s", "Base 110"], GREEN),
        "Both include a qualifying goal.",
    ),
    "lab-a-score.svg": hb_bars(
        "Main example: B wins by 38.6667 points",
        [
            ("A: 70 × 1.3333", 93.33333, "93.33", BLUE),
            ("B: 110 × 1.2", 132.0, "132.00", GREEN),
        ],
        132.0,
        "Eight total including goal.",
    ),
    "literal-lab-a.svg": hb_bars(
        "Literal nine-total interpretation",
        [
            ("A: 8 passed, 200 s", 106.6667, "106.67", BLUE),
            ("B: 9 passed, 240 s", 144.0, "144.00", GREEN),
        ],
        144.0,
        "B wins by 37.3333; tie at 333.333 s (invalid).",
    ),
    "tie-domains.svg": hb_trio(
        "Interpret a computed crossing time",
        [
            ("Below 0", ["B never beats A", "on valid domain"], RED),
            ("0 to 300 s", ["B wins earlier", "A wins later"], BLUE),
            ("Above 300 s", ["B wins everywhere", "on valid domain"], GREEN),
        ],
        "Feasibility may narrow the interval further.",
    ),
    "count-counterexample.svg": hb_bars(
        "Counterexample: fewer passed, higher score",
        [
            ("A: 7 total, 60 s", 126.0, "126.00", GREEN),
            ("B: 8 total, 280 s", 117.33333, "117.33", ORANGE),
        ],
        126.0,
        "Both pass Stage 2 (p = 1.03, reserve 6 s). A wins by 8.67 pt.",
    ),
    "detour-ledger.svg": hb_pair(
        "Extra reward versus extra time penalty",
        ("Gain", ["ΔB × old multiplier", "Completion may add 40", "Evaluated at old finish"], GREEN),
        ("Cost", ["New base × ΔT / limit", "Paid on new base", "Larger base → steeper slope"], ORANGE),
        "Net score change = reward − extra time cost.",
    ),
    "detour-budget.svg": hb_bars(
        "Maximum additional time for fixed reward gain",
        [
            ("Old 200 s, tie allowance", 145.4545, "145.45 s", GREEN),
            ("Old 200 s, raw left", 100.0, "100 s", BLUE),
            ("Old 60 s, tie allowance", 196.3636, "196.36 s", ORANGE),
        ],
        196.3636,
        "Base 70 → 110. Margin gates may tighten further.",
    ),
    "two-lenses.svg": hb_pair(
        "First admit, then rank",
        ("Feasibility", ["Padded remaining plan", "Reserve & goal factor", "Reject over limit"], ORANGE),
        ("Expected value", ["Unpadded expected finish", "Base × time factor", "Pick highest score"], GREEN),
        "Stage 1 and Stage 2 must both pass.",
    ),
    "gate-vs-score.svg": hb_chain(
        "One expected finish, two downstream uses",
        [
            ("Raw t", ["Elapsed"], MUTED),
            ("+ gf·goal", ["Leg"], BLUE),
            ("Exp. F", ["Score"], GREEN),
            ("Gate", ["Pad+res"], ORANGE),
        ],
        "Stage 2 pads F − t₀, not already elapsed t₀.",
    ),
    "goal-factor.svg": hb_bars(
        "Goal-specific inflation belongs in F",
        [
            ("Raw goal leg", 40.0, "40 s", BLUE),
            ("Adjusted 1.15 × 40", 46.0, "46 s", ORANGE),
        ],
        46.0,
        "Adds 6 s to expected finish; pad/reserve filter separately.",
    ),
    "padding-flip.svg": hb_table(
        "Wrongly scoring gate time can reverse rank",
        ["Route", "F", "Gate", "Expected score", "Gate-as-time"],
        [
            ["A partial", "110", "119.30", "114.333", "112.163"],
            ["B complete", "285", "299.55", "115.500", "110.165"],
        ],
        "Correct expected objective picks B; padded score picks A.",
    ),
    "notebook-selection.svg": hb_pair(
        "Same subset notebook, new final decision",
        ("DP population", ["Stage 1 checks each leg", "Keep min raw prefix", "Store parent pointer"], BLUE),
        ("Terminal choice", ["Add adjusted home", "Stage 2 checks full plan", "Compare expected score"], GREEN),
        "No repeated searches required.",
    ),
    "dominance-score.svg": hb_bars(
        "Earlier time dominates within the same state",
        [
            ("Same base 70, F = 160", 102.6667, "102.67", GREEN),
            ("Same base 70, F = 195", 94.5, "94.50", ORANGE),
        ],
        102.6667,
        "Same mask & last, identical future → earlier raw wins.",
    ),
    "code-flow.svg": hb_chain(
        "Selection over every reachable terminal state",
        [
            ("State", ["M, last, t"], BLUE),
            ("+ home", ["Exp. F"], BLUE),
            ("Stage 2", ["≤ L?"], ORANGE),
            ("Compare", ["Best"], GREEN),
        ],
        "Parent reconstruction follows the winning state.",
    ),
    "choice-tuple.svg": hb_quad(
        "Store four values in the winning tuple",
        [
            ("score", ["Primary objective"], BLUE),
            ("finish", ["Tie-breaker"], BLUE),
            ("mask", ["Visited set (backtrack)"], MUTED),
            ("last", ["Final stop (backtrack)"], MUTED),
        ],
        "mask and last reconstruct the route.",
    ),
    "candidate-table.svg": hb_table(
        "Boundary fixture: selection across masks",
        ["Ordinary set", "F (s)", "Stage 2", "Score"],
        [
            ["Empty", "100", "111", "16.667"],
            ["1", "160", "174", "29.333"],
            ["2", "200", "216", "26.667"],
            ["3", "210", "226.5", "26.000"],
            ["1, 2", "240", "258", "36.000"],
            ["1, 3", "260", "279", "34.000"],
            ["3, 2", "250", "268.5", "35.000"],
        ],
        "Goal factor 1, p = 1.05, reserve 6, t₀ = 0.",
    ),
    "selection-best.svg": hb_bars(
        "Highest eligible score wins",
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
        "Select 1, 2 at 240 s.",
    ),
    "float-zoom.svg": hb_pair(
        "Two near-equal times yield distinct floats",
        ("Route A", ["150.0000000000 s", "165.0 points", "Earlier finish"], GREEN),
        ("Route B", ["150.0000000001 s", "164.99999999996334", "Later finish"], BLUE),
        "Analytic gap ≈ 3.667 × 10⁻¹¹, not zero.",
    ),
    "tie-decision.svg": hb_chain(
        "Pairwise comparison as written in the source",
        [
            ("Δs > ε?", ["Update"], GREEN),
            ("|Δs| ≤ ε?", ["No: keep"], ORANGE),
            ("T < Tbest?", ["Update"], BLUE),
            ("Else", ["Retain"], MUTED),
        ],
        "Do not treat epsilon as exact float equality.",
    ),
    "empty-subset.svg": hb_pair(
        "Zero ordinary stops: two different bases",
        ("n > 0", ["One assumed goal pass", "No completion bonus", "Base 10, F100 → 16.67"], BLUE),
        ("n = 0", ["All required qualified", "Completion bonus applies", "Base 40, F100 → 66.67"], GREEN),
        "Goal must actually qualify.",
    ),
    "home-risk.svg": hb_bars(
        "Direct home can still exceed the deadline (limit 300 s)",
        [
            ("Expected finish w/ gf", 313.0, "313 s", RED),
            ("Whole gate w/ pad + res", 319.69, "319.69 s", RED),
        ],
        319.69,
        "Elapsed 290, raw goal 20, gf 1.15, pad 1.03, reserve 6.",
    ),
    "w4-clock-only.svg": hb_bars(
        "Changing only clock origin buys 12 s (limit 300 s)",
        [
            ("Old offset 12", 314.7, "314.7 s", RED),
            ("Offset 0", 302.7, "302.7 s", RED),
        ],
        314.7,
        "Clock-only still fails: 302.7 > 300 s.",
    ),
    "w4-spare.svg": hb_bars(
        "Spare time depends on clock origin",
        [
            ("300 − 225.8", 74.2, "74.2 s", BLUE),
            ("Minus startup 12", 62.2, "62.2 s", ORANGE),
            ("Source reported", 62.0, "≈62 s", MUTED),
        ],
        74.2,
        "Reconciliation only; verify actual timestamps.",
    ),
    "w4-steps.svg": hb_bars(
        "Separate clock and margin changes (limit 300 s)",
        [
            ("Old offset + margins", 314.7, "314.7 s", RED),
            ("Clock-only", 302.7, "302.7 s", RED),
            ("New pad/res, raw goal", 288.22, "288.22 s", GREEN),
            ("New + adj. goal", 294.4, "294.4 s", GREEN),
        ],
        314.7,
        "Individual arithmetic scenarios from rounded source inputs.",
    ),
    "w4-score.svg": hb_bars(
        "Reported actual versus modeled replay",
        [
            ("Reported 7 total", 87.3, "87.30", ORANGE),
            ("Modeled all 8 @ 280 s", 117.333333, "117.33", GREEN),
        ],
        117.333333,
        "Difference ≈ 30.03 pt (expected, not re-measured).",
    ),
    "macro-micro.svg": hb_chain(
        "Planning and control form different layers",
        [
            ("Objective", ["Subset"], GREEN),
            ("Route", ["Matrix"], BLUE),
            ("Control", ["Motion"], ORANGE),
            ("Judge", ["Reports"], GREEN),
        ],
        "Controller change can shift assumed costs and margins.",
    ),
    "next-module.svg": hb_chain(
        "Next: target the checkpoint safely (Module 6.1)",
        [
            ("Plan", ["Stops"], BLUE),
            ("Target", ["Aim"], BLUE),
            ("Margin", ["Buffer"], ORANGE),
            ("Pass", ["Lv3"], GREEN),
        ],
        "Module 6.1 covers edge targeting and tolerance; Part 5 covers Simulation.",
    ),
}


TEXT_REPLS = [
    (
        "**Lesson 23 · Master track · 90–120 minutes · Part 5: Planning and motion**",
        "**Lesson 23 · Master track · 90–120 minutes · Part 4: Mission Planning**",
    ),
    (
        "Module 5.2 computed optimal fixed-subset routes using Held–Karp. Module 5.3 added a time budget and the go-home rule. Module 5.4 changes final selection",
        "Module 4.2 computed optimal fixed-subset routes using Held–Karp. Module 4.3 added a time budget and the go-home rule. Module 4.4 changes final selection",
    ),
    (
        "**Module 5.5 — Edge targeting and tolerance study.**",
        "**Module 6.1 — Edge targeting and tolerance study** (and next in sequence: **Part 5 — Simulation**).",
    ),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m54", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
