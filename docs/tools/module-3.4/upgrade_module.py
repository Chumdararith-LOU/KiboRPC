#!/usr/bin/env python3
"""Upgrade Module 5.1 (Web vs Local) to 340px SVGs + native .hb-* HTML cards."""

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
from web_local_labs import CAPS, MASS, PULSES, force, excursion  # noqa: E402

DOCS = HERE.parents[1]
MD = DOCS / "source/part-05-simulation/module-5.1.md"
IMG = DOCS / "source/_static/images/module-3.4"

_colors = [GREEN, BLUE, ORANGE, RED]
_names = ["Nose X", "Body Z", "Body Y", "Weak diag"]


def _multplot(title: str, series, xmax: float, ymax: float, xticks, yticks, xlab: str, ylab: str, thresholds=()) -> str:
    x0, x1, y_top, y_bot = 42.0, 326.0, 44.0, 174.0
    X = lambda v: x0 + (v / xmax) * (x1 - x0)
    Y = lambda v: y_bot - (v / ymax) * (y_bot - y_top)
    parts = []
    cols = 3
    for k, (lab, _, col) in enumerate(series):
        lx = 12.0 + (k % cols) * 108.0
        ly = 15.0 + (k // cols) * 15.0
        parts.append(f'<path d="M{lx:.1f} {ly} h10" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>')
        parts.append(svg_txt(lx + 14, ly + 3.5, lab, 10.0, "currentColor", 500))
    for v in yticks:
        yy = Y(v)
        parts.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{MUTED}" opacity="0.25"/>')
        parts.append(svg_txt(x0 - 4, yy + 3.5, f"{v:g}", 10.0, "currentColor", 400, "end"))
    for v in xticks:
        xx = X(v)
        parts.append(f'<line x1="{xx:.1f}" y1="{y_top}" x2="{xx:.1f}" y2="{y_bot}" stroke="{MUTED}" opacity="0.16"/>')
        parts.append(svg_txt(xx, y_bot + 13, f"{v:g}", 10.0, "currentColor", 400, "middle"))
    parts.append(f'<path d="M{x0} {y_top} V{y_bot} H{x1}" stroke="currentColor" stroke-width="1.1" fill="none"/>')
    for val, lab, col in thresholds:
        yy = Y(val)
        parts.append(svg_line(x0, yy, x1, yy, col, 1.4, dash=True))
        parts.append(svg_txt(x0 + 4, yy - 4, lab, 10.0, col, 700))
    for _, pts, col in series:
        pd = " ".join(f"{X(px):.1f},{Y(py):.1f}" for px, py in pts)
        parts.append(f'<polyline points="{pd}" fill="none" stroke="{col}" stroke-width="1.9"/>')
    parts.append(svg_txt((x0 + x1) / 2, 204, xlab, 10.0, "currentColor", 500, "middle"))
    parts.append(f'<text x="12" y="{(y_top+y_bot)/2:.1f}" transform="rotate(-90 12 {(y_top+y_bot)/2:.1f})" text-anchor="middle" font-size="10.0" fill="currentColor">{ylab}</text>')
    return svg_wrap(214, title, "".join(parts))


# ---------------------------------------------------------------------------
# 16 crisp 340-wide adaptive SVGs
# ---------------------------------------------------------------------------

def force_balance():
    body = "".join([
        svg_bot(170, 54, 0, 16),
        svg_line(190, 54, 316, 54, RED, 2.5, arrow=True),
        svg_txt(254, 42, "Gravity 140 mN", 10.0, RED, 700, "middle"),
        svg_line(150, 54, 58, 54, BLUE, 2.5, arrow=True),
        svg_txt(100, 42, "Oppose 94.6 mN", 10.0, BLUE, 700, "middle"),
        svg_line(142, 92, 212, 92, ORANGE, 2.4, arrow=True),
        svg_txt(177, 108, "Net +45.38 mN", 10.2, ORANGE, 700, "middle"),
        svg_txt(170, 126, "Body-Y aligned scalar case (95% runtime cap).", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(136, "Opposing force helps even when it is too small", body)


def excursion_curves():
    series = [(n, [(t, excursion(0.14, c, t)[3]) for t in [i * 0.5 for i in range(33)]], co)
              for n, c, co in zip(_names, CAPS, _colors)]
    series.append(("Unopp.", [(i * 0.5, excursion(0.14, 0, i * 0.5)[3]) for i in range(33)], MUTED))
    return _multplot("Displacement grows quadratically during pulse", series, 16.0, 6.0, [0, 4, 8, 12, 16], [0, 2, 4, 6], "Time (s)", "Disp. (m)")


def threshold_crossing():
    series = [(n, [(t, excursion(0.14, c, t)[3]) for t in [i * 0.5 for i in range(33)]], co)
              for n, c, co in zip(_names, CAPS, _colors)][1:]
    return _multplot("Old (1 m) vs new (2 m) tracking thresholds", series, 16.0, 3.2, [0, 4, 8, 12, 16], [0, 1, 2, 3], "Time (s)", "Disp. (m)", [(1.0, "Old 1 m", ORANGE), (2.0, "New 2 m", RED)])


def braking_after_pulse():
    body = "".join([
        svg_line(22, 62, 318, 62, MUTED, 1.4, arrow=True),
        svg_bot(32, 62, 0, 11),
        svg_bot(212, 62, 0, 11),
        svg_bot(304, 62, 0, 11),
        svg_line(46, 36, 198, 36, ORANGE, 2.2, arrow=True),
        svg_txt(122, 26, "1.806 m pulse", 10.0, ORANGE, 700, "middle"),
        svg_line(226, 36, 290, 36, BLUE, 2.2, arrow=True),
        svg_txt(258, 26, "0.866 m", 10.0, BLUE, 700, "middle"),
        svg_txt(32, 88, "Rest", 10.0, MUTED, 600, "middle"),
        svg_txt(212, 88, "Pulse ends", 10.0, RED, 700, "middle"),
        svg_txt(304, 88, "Stop", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 108, "v ≈ 0.226 m/s at end → total ≈ 2.67 m.", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(120, "The end of a pulse is not the end of travel", body)


def kpr_timeline():
    body = "".join([
        svg_line(22, 58, 318, 58, MUTED, 1.5, arrow=True),
        f'<circle cx="44" cy="58" r="4.5" fill="{BLUE}"/>',
        f'<circle cx="148" cy="58" r="4.5" fill="{RED}"/>',
        f'<circle cx="294" cy="58" r="4.5" fill="{GREEN}"/>',
        svg_line(50, 36, 140, 36, ORANGE, 2.0, arrow=True),
        svg_txt(95, 26, "~8 ms", 10.0, ORANGE, 700, "middle"),
        svg_line(156, 36, 286, 36, GREEN, 2.0, arrow=True),
        svg_txt(222, 26, "0.5 s wait", 10.0, GREEN, 700, "middle"),
        svg_txt(44, 78, "Goal 1", 10.0, BLUE, 700, "middle"),
        svg_txt(148, 78, "KPR", 10.0, RED, 700, "middle"),
        svg_txt(294, 78, "Retry", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 102, "Result 1: terminated / aborted (nonlinear scale).", 10.0, RED, 600, "middle"),
    ])
    return svg_wrap(114, "First move is interrupted by a newer action goal", body)


def drag_curve():
    return svg_plot(
        "Drag rises with squared relative air speed",
        [("Square-law", [(i * 0.05, 0.027 * (i * 0.05 / 1.1) ** 2 * 1000) for i in range(23)], BLUE)],
        xmax=1.1, ymax=30.0, xticks=[0, 0.25, 0.5, 0.75, 1.1], yticks=[0, 10, 20, 30],
        xlab="Rel. speed (m/s)", ylab="Drag (mN)",
        markers=[(0.25, 0.027 * (0.25 / 1.1) ** 2 * 1000, ORANGE), (1.1, 27.0, RED)],
    )


def rtf_clocks():
    rows = [
        ("Wall", 1.0, BLUE, "1.00 s"),
        ("Local 0.5", 0.5, GREEN, "0.50 sim-s"),
        ("Web 0.36", 0.36, ORANGE, "0.36 sim-s"),
    ]
    parts = []
    for i, (lab, frac, c, txt) in enumerate(rows):
        y = 18.0 + i * 32.0
        parts.append(svg_txt(10, y + 14, lab, 10.0, "currentColor", 700))
        parts.append(f'<rect x="78" y="{y}" width="244" height="20" rx="4" fill="{SLATE}" fill-opacity="0.14"/>')
        parts.append(f'<rect x="78" y="{y}" width="{244*frac:.1f}" height="20" rx="4" fill="{c}"/>')
        parts.append(svg_txt(78 + 244 * frac / 2 if frac >= 0.45 else 78 + 244 * frac + 6, y + 13.5, txt, 10.0, "#fff" if frac >= 0.45 else c, 700, "middle" if frac >= 0.45 else "start"))
    parts.append(svg_txt(170, 124, "RTF = sim elapsed / wall elapsed.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(134, "One laptop second advances two different simulations", "".join(parts))


def run1_pulses():
    x0, x1 = 34.0, 326.0
    parts = [f'<rect x="{x0}" y="14" width="{x1-x0:.1f}" height="106" rx="4" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.4"/>']
    for t in (0, 60, 120, 180, 240, 300):
        xx = x0 + (x1 - x0) * t / 300.0
        parts.append(svg_line(xx, 14, xx, 120, MUTED, 0.7))
        parts.append(svg_txt(xx, 134, str(t), 10.0, MUTED, 500, "middle"))
    for ax_i, y, col in [(0, 34, BLUE), (1, 67, ORANGE), (2, 100, GREEN)]:
        parts.append(svg_txt(10, y + 3.5, ["gx", "gy", "gz"][ax_i], 10.0, col, 700))
        parts.append(svg_line(x0, y, x1, y, MUTED, 0.9))
        for start, dur, k, val in PULSES:
            if k == ax_i:
                px = x0 + (x1 - x0) * start / 300.0
                dx = max(2.5, (x1 - x0) * dur / 300.0)
                ry = y - 12 if val > 0 else y
                parts.append(f'<rect x="{px:.1f}" y="{ry}" width="{dx:.1f}" height="12" rx="1" fill="{col}"/>')
    parts.append(svg_txt(170, 152, "Time (s): above = +, below = −; width = duration.", 10.0, "currentColor", 500, "middle"))
    return svg_wrap(162, "Nine source-reported pulse plateaus, three axes", "".join(parts))


def pulse_sampling():
    parts = []
    for i in range(5):
        xx = 18 + i * 60
        parts.append(f'<rect x="{xx}" y="20" width="58" height="32" rx="3" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}"/>')
        parts.append(svg_txt(xx + 29, 40, "−.0395", 10.0, BLUE, 700, "middle"))
        parts.append(svg_txt(xx, 66, f"{32+i}.1", 10.0, MUTED, 500, "start"))
    parts += [
        svg_txt(318, 66, "37.1", 10.0, MUTED, 500, "end"),
        svg_line(18, 82, 318, 82, ORANGE, 2.0, arrow=True),
        svg_txt(170, 98, "5 s held plateau (last value held to 37.137 s).", 10.0, ORANGE, 700, "middle"),
    ]
    return svg_wrap(110, "Five held values cover five one-second intervals", "".join(parts))


def five_second_pulse():
    return svg_plot(
        "+Y example: fighting cuts excursion ~3.92×",
        [
            ("Unopposed", [(i * 0.25, 0.5 * 0.039497 * (i * 0.25) ** 2) for i in range(21)], RED),
            ("95% Y cap", [(i * 0.25, excursion(0.039497 * MASS, 0.0996, i * 0.25)[3]) for i in range(21)], BLUE),
        ],
        xmax=5.0, ymax=0.55, xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5],
        xlab="Time (s)", ylab="Disp. (m)",
        markers=[(5.0, 0.4937125, RED), (5.0, excursion(0.039497 * MASS, 0.0996, 5)[3], BLUE)],
    )


def align_clocks():
    body = "".join([
        svg_line(22, 34, 318, 34, MUTED, 1.4, arrow=True),
        svg_line(22, 82, 318, 82, MUTED, 1.4, arrow=True),
        svg_txt(22, 18, "Gravity clock", 10.0, "currentColor", 700),
        svg_txt(22, 68, "Mission clock", 10.0, "currentColor", 700),
        svg_line(92, 34, 92, 82, GREEN, 1.6, dash=True),
        svg_txt(92, 26, "10 s", 10.0, GREEN, 700, "middle"),
        svg_txt(92, 98, "0 s", 10.0, GREEN, 700, "middle"),
        f'<rect x="196" y="22" width="46" height="20" rx="3" fill="{BLUE}" fill-opacity="0.24" stroke="{BLUE}"/>',
        svg_txt(219, 36, "32–37", 10.0, BLUE, 700, "middle"),
        f'<rect x="196" y="70" width="46" height="20" rx="3" fill="{BLUE}" fill-opacity="0.24" stroke="{BLUE}"/>',
        svg_txt(219, 84, "22–27", 10.0, BLUE, 700, "middle"),
        svg_line(219, 42, 219, 70, BLUE, 1.2, dash=True),
        f'<circle cx="304" cy="82" r="4" fill="{RED}"/>',
        svg_txt(304, 98, "37.5s", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(112, "Two time origins must be aligned before causation", body)


def floor_clearance():
    body = "".join([
        f'<rect x="18" y="96" width="304" height="20" rx="3" fill="{SLATE}"/>',
        svg_txt(170, 110, "Deck surface", 10.0, "#fff", 700, "middle"),
        svg_bot(116, 58, 0, 31),
        svg_line(116, 58, 116, 89, BLUE, 1.9, arrow=True),
        svg_txt(78, 76, "R = 100 mm", 10.0, BLUE, 700, "end"),
        svg_line(116, 89, 116, 96, RED, 2.5),
        svg_line(162, 58, 162, 96, MUTED, 1.5),
        svg_txt(172, 68, "Centre h = 104 mm", 10.0, "currentColor", 600),
        svg_txt(172, 88, "Gap = 4 mm", 10.5, RED, 700),
    ])
    return svg_wrap(126, "A tiny skin-to-deck gap changes the problem", body)


def contact_mechanism():
    body = "".join([
        f'<rect x="18" y="94" width="304" height="18" rx="3" fill="{SLATE}"/>',
        svg_bot(58, 38, 0, 14),
        svg_line(58, 54, 58, 88, RED, 2.2, arrow=True),
        svg_txt(58, 18, "Down push", 10.0, RED, 700, "middle"),
        svg_bot(170, 76, 15, 14),
        svg_line(170, 94, 170, 62, GREEN, 2.0, arrow=True),
        svg_txt(170, 48, "Impulse", 10.0, GREEN, 700, "middle"),
        svg_bot(282, 56, -70, 14),
        svg_arc(282, 56, 26, 0, 110, ORANGE),
        svg_txt(282, 22, "Spin!", 10.0, ORANGE, 700, "middle"),
        svg_txt(170, 128, "Conceptual W10 contact-spin mechanism.", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(138, "Downward force can create contact and spin", body)


def phase_replay():
    cols = [BLUE, ORANGE, GREEN, ORANGE, BLUE]
    parts = []
    for i in range(5):
        xx = 20 + i * 60
        parts.append(f'<rect x="{xx}" y="30" width="58" height="30" rx="4" fill="{cols[i]}" fill-opacity="0.22" stroke="{cols[i]}"/>')
        parts.append(svg_txt(xx + 29, 49, f"Seg {i+1}", 10.0, "currentColor", 700, "middle"))
        parts.append(svg_line(xx, 16, xx, 28, BLUE, 1.4, arrow=True))
        parts.append(svg_txt(xx + 12, 14, str(i + 1), 10.0, BLUE, 700))
    parts += [
        f'<path d="M318 45 Q332 82 290 82 H48 Q20 82 20 62" fill="none" stroke="{MUTED}" stroke-width="1.6" marker-end="url(#am)"/>',
        svg_txt(170, 98, "Modulo wraps around the sequence.", 10.0, ORANGE, 700, "middle"),
    ]
    return svg_wrap(110, "Start phase selects where replay enters the sequence", "".join(parts))


def one_vs_three():
    body = "".join([
        f'<rect x="10" y="14" width="152" height="104" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        f'<rect x="178" y="14" width="152" height="104" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-opacity="0.45"/>',
        svg_txt(86, 28, "1-D model", 10.2, ORANGE, 700, "middle"),
        svg_bot(62, 66, 0, 12),
        svg_line(76, 66, 134, 66, ORANGE, 2.3, arrow=True),
        svg_txt(86, 106, "Only one axis", 10.0, MUTED, 600, "middle"),
        svg_txt(254, 28, "3-D recording", 10.2, BLUE, 700, "middle"),
        svg_bot(238, 66, 0, 12),
        svg_line(252, 66, 304, 66, BLUE, 2.2, arrow=True),
        svg_line(238, 52, 238, 34, GREEN, 2.0, arrow=True),
        svg_line(248, 76, 280, 98, RED, 2.0, arrow=True),
        svg_txt(254, 106, "X, Y & Z forces", 10.0, BLUE, 600, "middle"),
    ])
    return svg_wrap(128, "A one-axis model cannot explain every disturbance", body)


def pulse_counting():
    body = "".join([
        f'<path d="M22 76 H86 V26 H254 V76 H318" fill="none" stroke="{BLUE}" stroke-width="2.4"/>',
        svg_line(86, 16, 86, 86, RED, 1.3, dash=True),
        svg_line(254, 16, 254, 86, RED, 1.3, dash=True),
        svg_txt(86, 14, "Rising", 10.0, RED, 700, "middle"),
        svg_txt(254, 14, "Falling", 10.0, RED, 700, "middle"),
        svg_txt(170, 56, "One plateau", 10.2, GREEN, 700, "middle"),
        svg_txt(170, 98, "Two large jumps ≠ two pulses.", 10.0, ORANGE, 700, "middle"),
    ])
    return svg_wrap(110, "Counting jumps is not counting pulses", body)


SVGS = {
    "force-balance.svg": force_balance,
    "excursion-curves.svg": excursion_curves,
    "threshold-crossing.svg": threshold_crossing,
    "braking-after-pulse.svg": braking_after_pulse,
    "kpr-timeline.svg": kpr_timeline,
    "drag-curve.svg": drag_curve,
    "rtf-clocks.svg": rtf_clocks,
    "run1-pulses.svg": run1_pulses,
    "pulse-sampling.svg": pulse_sampling,
    "five-second-pulse.svg": five_second_pulse,
    "align-clocks.svg": align_clocks,
    "floor-clearance.svg": floor_clearance,
    "contact-mechanism.svg": contact_mechanism,
    "phase-replay.svg": phase_replay,
    "one-vs-three.svg": one_vs_three,
    "pulse-counting.svg": pulse_counting,
}


# ---------------------------------------------------------------------------
# 26 native .hb-* HTML cards
# ---------------------------------------------------------------------------

CARDS = {
    "hold-mismatch.svg": hb_bars(
        "Naive clock calculation does not match observations",
        [
            ("Expected at RTF 0.36", 10.8, "10.8", BLUE),
            ("Reported low", 22.0, "22", ORANGE),
            ("Reported high", 27.0, "27", ORANGE),
            ("1 sim-s at 30 Hz", 30.0, "30", GREEN),
        ],
        30.0,
        "Expected intervals vs reported sample counts.",
    ),
    "hold-inference.svg": hb_pair(
        "A possible explanation, not a proven clock",
        ("Observation A", ["22–27 samples at ~30 sim-Hz"], BLUE),
        ("Observation B", ["Verdict after ~0.8 sim-s"], ORANGE),
        "Consistent with 1 wall-s at hold RTF ≈ 0.8.",
    ),
    "local-vs-web.svg": hb_pair(
        "Same modeled robot, different disturbance coverage",
        ("Local Gazebo", ["Judge + mesh + fan pipeline", "No reported web gravity/KPR", "Wind files missing"], BLUE),
        ("Web", ["Gravity changes", "KPR + airflow behavior", "Different RTF"], ORANGE),
        "Do not treat local success as web robustness.",
    ),
    "three-antagonists.svg": hb_trio(
        "Three different types of disturbance",
        [
            ("Gravity", ["External force", "Can overpower fans", "Limit then recover"], RED),
            ("KPR", ["Action preemption", "Changes owner", "Bounded retry"], ORANGE),
            ("Airflow", ["Fluid drag", "Often smaller scale", "Quantify first"], BLUE),
        ],
        "Timing (RTF) is an additional environment difference.",
    ),
    "gravity-frames.svg": hb_pair(
        "Map Gazebo acceleration into ISS coordinates",
        ("Gazebo input (m/s²)", ["gx, gy, gz", "Example gx = −0.039497"], BLUE),
        ("ISS acceleration", ["(−gy, −gx, −gz) × mass", "→ +ISS Y force"], GREEN),
        "Rotate ISS force into body frame before comparing with fan capacity.",
    ),
    "baseline-force.svg": hb_bars(
        "Baseline: component magnitudes vs vector norm (mN)",
        [
            ("ISS |Fx|", 6.7536, "6.75 mN", BLUE),
            ("ISS |Fy|", 7.0752, "7.08 mN", BLUE),
            ("ISS |Fz|", 6.7536, "6.75 mN", BLUE),
            ("Vector length", math.hypot(*force((0.0022, 0.0021, 0.0021))) * 1000, "11.89 mN", ORANGE),
        ],
        12.0,
        "Bars compare component magnitudes and resultant norm.",
    ),
    "pulse-catalogue.svg": hb_bars(
        "101 reported pulses across 15 recordings",
        [
            ("Gazebo X", 39.0, "39", BLUE),
            ("Gazebo Y", 27.0, "27", ORANGE),
            ("Gazebo Z", 35.0, "35", GREEN),
        ],
        40.0,
        "4–11 pulses per run; durations 1–16 s.",
    ),
    "fan-capacity.svg": hb_bars(
        "Pure translation capacity vs peak gravity force (mN)",
        [
            ("Nose ±X", 181.0, "181", GREEN),
            ("Peak component", 141.8256, "141.83", RED),
            ("Body ±Z", 122.0, "122", BLUE),
            ("Body ±Y", 99.6, "99.6", ORANGE),
            ("Weak diagonal", 71.0, "71", MUTED),
        ],
        190.0,
        "Full capacity; torque demand reduces available force.",
    ),
    "excursion-bars.svg": hb_bars(
        "16 s pulse: ideal pulse-end excursion",
        [(n, excursion(0.14, c, 16)[3], f"{excursion(0.14, c, 16)[3]:.3f} m", co) for n, c, co in zip(_names, CAPS, _colors)]
        + [("Unopposed", excursion(0.14, 0, 16)[3], "5.572 m", MUTED)],
        5.6,
        "From rest, constant 0.14 N force, excludes braking slide.",
    ),
    "recovery-loop.svg": hb_chain(
        "Bounded recovery is different from ignoring error",
        [
            ("Detect", ["Big error"], RED),
            ("Brake", ["Fresh nav"], ORANGE),
            ("Assess", ["Space/t"], BLUE),
            ("Return", ["Bounded"], GREEN),
        ],
        "Does not imply guaranteed recovery in all states.",
    ),
    "kpr-paths.svg": hb_pair(
        "One preemption, two control paths",
        ("Stock JAXA", ["Move goal aborted", "Check action result", "Bounded retry"], BLUE),
        ("Custom fan path", ["Possible stock wake-up", "Monitor status", "Bounded standby retry"], ORANGE),
        "Fan re-engagement was offline insurance in the source account.",
    ),
    "kpr-evidence.svg": hb_table(
        "Reported KPR trials: evidence versus insurance",
        ["Run", "First move", "Outcome"],
        [
            ["W1", "6/6 aborted", "6 lost first CP"],
            ["W2", "3/3 aborted", "3 retries succeeded"],
            ["W6/W7 fan", "No wake-up warnings", "Trigger unobserved"],
        ],
        "Small samples do not establish universal probabilities.",
    ),
    "drag-comparison.svg": hb_bars(
        "Cruise drag is small compared with pulse force (mN)",
        [
            ("Cruise drag", 1.3946, "1.395", BLUE),
            ("Gravity baseline", 11.886, "11.89", GREEN),
            ("Planned push ex.", 110.0, "110", ORANGE),
            ("Peak pulse comp.", 141.8256, "141.83", RED),
        ],
        150.0,
        "Common force scale in mN.",
    ),
    "control-rate.svg": hb_bars(
        "50 Hz in simulated time: average wall update rate",
        [
            ("RTF 1.00", 50.0, "50 Hz", GREEN),
            ("RTF 0.50", 25.0, "25 Hz", BLUE),
            ("RTF 0.36", 18.0, "18 Hz", ORANGE),
        ],
        50.0,
        "Assumes loop and simulation clock remain aligned.",
    ),
    "watchdog-budget.svg": hb_bars(
        "A 300 sim-s mission plus 12 sim-s startup (wall s)",
        [
            ("Default watchdog", 600.0, "600 s", RED),
            ("Local r = 0.5 total", 624.0, "624 s", BLUE),
            ("12-min watchdog", 720.0, "720 s", GREEN),
            ("Web r = 0.36 total", 312.0 / 0.36, "867 s", ORANGE),
        ],
        880.0,
        "12 m watchdog gives 96 s slack locally; insufficient at r = 0.36.",
    ),
    "trace-format.svg": hb_table(
        "Each recording row carries time and three axes",
        ["Gravity time", "gx (m/s²)", "gy (m/s²)", "gz (m/s²)"],
        [
            ["32.137", "−0.039497", "≈0.0021", "≈0.0021"],
            ["33.137", "−0.039497", "≈0.0021", "≈0.0021"],
        ],
        "Illustrative rows from the supplied plateau.",
    ),
    "replay-modes.svg": hb_pair(
        "Old synthetic pattern vs recorded replay",
        ("Historic 1-D", ["gx varies; ISS Y force", "Easy & interpretable", "Cannot model Z pulses"], ORANGE),
        ("3-D replay", ["Read gx, gy, gz", "Map axes + scale", "Preserve run identity"], BLUE),
        "Recording sequence is not a single continuous real mission.",
    ),
    "dryrun-pipeline.svg": hb_chain(
        "Dry-run architecture: isolated, adjustable behaviors",
        [
            ("Command", ["Main rate"], BLUE),
            ("Physics", ["Gravity"], GREEN),
            ("KPR", ["Scheduled"], ORANGE),
            ("Judge", ["Hold/lag"], RED),
        ],
        "Background waits must not advance virtual time.",
    ),
    "publisher-evidence.svg": hb_pair(
        "P1: inspect publishers before blaming interference",
        ("Hypothesis", ["Extra node overriding", "/ctl/wrench at 50 Hz"], RED),
        ("Observed in P1", ["/krpc_user & /ctl_only", "ctl_only silent in window", "Extra node disfavored"], GREEN),
        "Bounded by the interval and logs inspected.",
    ),
    "discovery-sequence.svg": hb_chain(
        "From symptom to a disturbance model",
        [
            ("W6", ["174 mN"], RED),
            ("P1 probe", ["Publishers"], BLUE),
            ("/rosout", ["Gravity"], ORANGE),
            ("Model", ["1-D pat."], GREEN),
        ],
        "Source-reported investigation sequence.",
    ),
    "replay-validation.svg": hb_table(
        "S6: reported W10 failure replay",
        ["Measure", "Web", "Offline replay", "Difference"],
        [
            ["Excursion", "0.13 m", "0.13 m", "Same at rounding"],
            ["Attitude change", "60°", "61°", "1°"],
        ],
        "Matching failure signature, not comprehensive validation.",
    ),
    "evidence-workflow.svg": hb_chain(
        "Reproduce before fixing",
        [
            ("Observe", ["Evidence"], BLUE),
            ("Hypothesize", ["Cheap test"], ORANGE),
            ("Model", ["Replay"], RED),
            ("Compare", ["Paired"], GREEN),
        ],
        "Hold out unseen conditions for generalization checks.",
    ),
    "fidelity-ledger.svg": hb_table(
        "Choose the test with the required fidelity",
        ["Layer", "Gravity", "KPR", "Airflow", "Contact", "Judge"],
        [
            ["Offline rules", "—", "—", "—", "—", "Rules"],
            ["Kinematic", "—", "Opt", "—", "—", "Fake"],
            ["ib2sim", "Replay", "Opt", "—", "Model", "Fake"],
            ["Local Gazebo", "—", "—", "—", "Mesh", "Real"],
            ["Web", "Yes", "Yes", "Yes", "Yes", "Real"],
        ],
        "Source environment account.",
    ),
    "test-workflow.svg": hb_chain(
        "Validation layers are complementary",
        [
            ("Offline", ["Rules"], BLUE),
            ("Dry run", ["Logic"], GREEN),
            ("Local", ["Mesh+judge"], ORANGE),
            ("Web", ["Confirm"], RED),
        ],
        "No single run proves universal future success.",
    ),
    "takeaways.svg": hb_trio(
        "Three remedies, plus disciplined timing",
        [
            ("Gravity", ["Authority limits", "Brake / recover"], RED),
            ("KPR", ["Ownership check", "Bounded retry"], ORANGE),
            ("Airflow", ["Model rel. speed", "Quantify impact"], BLUE),
        ],
        "Verify each result in the appropriate layer.",
    ),
    "next-validation.svg": hb_pair(
        "Two validation questions for Module 5.2",
        ("Nominal motion", ["Leg time agreement", "−0.2 to +0.1 s", "Supports nominal fidelity"], BLUE),
        ("Failure dynamics", ["0.13 m vs 0.13 m", "60° vs 61°", "Supports failure replay"], GREEN),
        "Neither alone certifies the full simulator.",
    ),
}


TEXT_REPLS = [
    ("In Module 3.3, we learned that navigation", "In Module 2.9, we learned that navigation"),
    ("Let's answer Module 3.3's teaser before starting.", "Let's answer Module 2.9's teaser before starting."),
    ("Recall from Module 3.2 that a newer action goal", "Recall from Module 2.8 that a newer action goal"),
    ("## 16. Next — Module 3.5: ib2sim.py, our physics twin", "## 16. Next — Module 5.2: ib2sim.py, our physics twin"),
]


def main() -> None:
    apply_upgrades(MD, IMG, "m34", SVGS, CARDS, TEXT_REPLS)


if __name__ == "__main__":
    main()
