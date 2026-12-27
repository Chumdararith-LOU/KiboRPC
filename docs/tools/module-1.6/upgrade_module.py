#!/usr/bin/env python3
"""Upgrade Module 1.6 (module-4.2 assets) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_notice, hb_pair, hb_table, hb_trio,
    svg_bot, svg_box, svg_fview, svg_line, svg_plot, svg_timeline, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = Path(__file__).resolve().parents[2]
MD = DOCS / "source/part-01-foundations/module-1.6.md"
IMG = DOCS / "source/_static/images/module-4.2"


def stale_pose():
    body = "".join([
        svg_line(20, 62, 320, 62, MUTED, 1.4, dash=True),
        f'<circle cx="96" cy="62" r="14" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="1.8"/>',
        f'<circle cx="164" cy="62" r="14" fill="{GREEN}" fill-opacity="0.20" stroke="{GREEN}" stroke-width="1.8"/>',
        svg_line(112, 62, 148, 62, ORANGE, 2.0, arrow=True),
        svg_line(276, 30, 276, 94, RED, 1.8, dash=True),
        svg_txt(96, 94, "90 mm obs.", 10.0, BLUE, 700, "middle"),
        svg_txt(164, 34, "92 mm now", 10.0, GREEN, 700, "middle"),
        svg_txt(130, 52, "+2 mm", 10.0, ORANGE, 700, "middle"),
        svg_txt(276, 22, "100 mm limit", 10.0, RED, 700, "middle"),
        svg_txt(150, 120, "20 mm/s × 0.1 s = 2 mm", 10.2, "currentColor", 600, "middle"),
    ])
    return svg_wrap(134, "A stale observation hides 2 mm of drift", body)


def drift_curve():
    return svg_plot(
        "Distance crosses Lv3 before the hold ends",
        [("Outward drift", [(0, 92), (0.3, 98), (1.3, 118)], BLUE), ("Lv3 limit", [(0, 100), (1.5, 100)], RED)],
        1.5, 130, [0, 0.3, 0.5, 1, 1.3, 1.5], [0, 25, 50, 75, 100, 125],
        "Time since report (s)", "Distance (mm)",
        markers=[(0.3, 98, ORANGE), (1.3, 118, RED)],
    )


def burst_frames():
    frames = [(0, 0, 3), (0, 2, 3), (12, 20, 2), (0, 0, 3), (0, 0, 3)]
    parts = []
    for i, (dx, ang, lv) in enumerate(frames):
        x = 6 + i * 66
        col = GREEN if lv == 3 else RED
        parts.append(svg_fview(x, 14, 62, 60, dx, ang, 18))
        parts.append(svg_txt(x + 31, 92, f"F{i+1}", 10.0, "currentColor", 500, "middle"))
        parts.append(svg_txt(x + 31, 106, f"Lv{lv}", 10.0, col, 700, "middle"))
    parts.append(svg_txt(170, 128, "Minimum across burst = Lv2", 10.5, RED, 700, "middle"))
    return svg_wrap(140, "Every sampled frame must pass", "".join(parts))


def margin_envelope():
    cx, cy = 84, 72
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="54" fill="{BLUE}" fill-opacity="0.09" stroke="{BLUE}" stroke-width="1.4"/>',
        f'<circle cx="{cx}" cy="{cy}" r="27" fill="{GREEN}" fill-opacity="0.14" stroke="{GREEN}" stroke-width="1.4"/>',
        f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{GREEN}"/>',
        f'<circle cx="{cx + 26}" cy="{cy}" r="4.5" fill="{ORANGE}"/>',
        svg_txt(cx, 12, "100 mm Lv3", 10.0, BLUE, 700, "middle"),
        svg_txt(cx, 140, "50 mm guard", 10.0, GREEN, 700, "middle"),
        svg_box(164, 24, 166, 94, "Aim at centre", "3 mm → 97 mm spare", ORANGE),
        svg_txt(247, 94, "50 mm → 50 mm spare", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(152, "A bound is not an aiming target", body)


def paired_evaluation():
    body = "".join([
        svg_box(84, 8, 172, 38, "Identical test pose", "Course + nav", BLUE),
        svg_line(138, 46, 86, 68, BLUE, 1.5, arrow=True),
        svg_line(202, 46, 254, 68, BLUE, 1.5, arrow=True),
        svg_box(10, 70, 150, 42, "Permitted referee", "Offline eval", GREEN),
        svg_box(180, 70, 150, 42, "Local scorer", "Offline mirror", ORANGE),
        svg_line(85, 112, 138, 132, MUTED, 1.4, arrow=True),
        svg_line(255, 112, 202, 132, MUTED, 1.4, arrow=True),
        svg_box(84, 134, 172, 36, "Compare outputs", "Discrete + numeric", GREEN),
    ])
    return svg_wrap(178, "Same authorized fixtures, two independent evaluators", body)


def same_band_different_number():
    body = "".join([
        f'<rect x="28" y="42" width="228" height="34" rx="4" fill="{GREEN}" fill-opacity="0.16" stroke="{GREEN}" stroke-width="1.3"/>',
        svg_line(256, 28, 256, 88, RED, 1.8, dash=True),
        f'<circle cx="176" cy="59" r="5" fill="{BLUE}"/>',
        f'<circle cx="248" cy="59" r="5" fill="{ORANGE}"/>',
        svg_line(180, 32, 244, 32, ORANGE, 1.6, arrow=True),
        svg_txt(212, 22, "28 mm gap", 10.0, ORANGE, 700, "middle"),
        svg_txt(256, 102, "100 mm limit", 10.0, RED, 700, "end"),
        svg_txt(176, 92, "71 mm", 10.0, BLUE, 700, "middle"),
        svg_txt(248, 116, "99 mm", 10.0, ORANGE, 700, "middle"),
        svg_txt(78, 63, "Lv3 band", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(128, "Same grade does not prove identical mathematics", body)


def cube_spheres():
    body = "".join([
        f'<polygon points="36,112 126,112 164,84 74,84" fill="{BLUE}" fill-opacity="0.08" stroke="{BLUE}" stroke-width="1"/>',
        f'<polygon points="36,112 36,46 126,46 126,112" fill="{BLUE}" fill-opacity="0.06" stroke="{BLUE}" stroke-width="1"/>',
        f'<polygon points="126,46 164,18 164,84 126,112" fill="{BLUE}" fill-opacity="0.15" stroke="{BLUE}" stroke-width="1"/>',
        f'<circle cx="96" cy="76" r="28" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}" stroke-width="1.3"/>',
        f'<circle cx="96" cy="76" r="10" fill="{ORANGE}" fill-opacity="0.35" stroke="{ORANGE}" stroke-width="1.2"/>',
        svg_txt(96, 130, "Cube side 0.70 m", 10.0, BLUE, 700, "middle"),
        svg_box(184, 30, 146, 86, "Volume ratio", "r=0.10 / 0.30 m", GREEN),
        svg_txt(257, 94, "V_sphere / V_cube", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(144, "Uniform offsets in a 0.7 m cube", body)


def hold_timeline():
    return svg_timeline("Normal report: lag, sample interval, reply", [("Normal", 0.3, 1.3, 1.5)], 2.0, [0, 0.5, 1.0, 1.5, 2.0])


def first_window():
    return svg_timeline("First-report delay shifts the sampling window", [("Normal", 0.3, 1.3, 1.5), ("First", 3.0, 4.0, 4.2)], 4.5, [0, 1, 2, 3, 4])


def pulse_forces():
    body = "".join([
        # Left: fought
        svg_bot(82, 56, 0, 15),
        svg_line(100, 56, 152, 56, RED, 2.2, arrow=True),
        svg_line(64, 56, 22, 56, GREEN, 2.0, arrow=True),
        svg_txt(126, 44, "0.140 N", 10.0, RED, 700, "middle"),
        svg_txt(42, 44, "0.067 N", 10.0, GREEN, 700, "middle"),
        svg_txt(82, 92, "Fought net:", 10.0, "currentColor", 500, "middle"),
        svg_txt(82, 106, "0.07255 N", 10.0, ORANGE, 700, "middle"),
        svg_line(170, 18, 170, 112, MUTED, 1.0, dash=True),
        # Right: unfought
        svg_bot(238, 56, 0, 15),
        svg_line(256, 56, 316, 56, RED, 2.2, arrow=True),
        svg_txt(286, 44, "0.140 N", 10.0, RED, 700, "middle"),
        svg_txt(256, 92, "Unfought net:", 10.0, "currentColor", 500, "middle"),
        svg_txt(256, 106, "0.140 N", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(122, "Disturbance plus available opposing force", body)


def margin_ledger():
    # x maps 0..120 mm -> 62..326 (2.2 px/mm)
    X = lambda mm: 62.0 + mm * 2.15
    parts = [svg_line(X(100), 18, X(100), 104, RED, 1.6, dash=True), svg_txt(X(100), 12, "100 mm", 10.0, RED, 700, "middle")]
    for i, (lab, pulse, end_col) in enumerate([("Fought", 22.107, GREEN), ("Unfought", 42.662, RED)]):
        y = 28 + i * 40
        parts.append(svg_txt(8, y + 17, lab, 10.0, "currentColor", 700))
        cur = 0.0
        for val, col in [(50, BLUE), (1, ORANGE), (13, "#e5a646"), (pulse, end_col)]:
            parts.append(f'<rect x="{X(cur):.1f}" y="{y}" width="{val * 2.15:.1f}" height="24" fill="{col}"/>')
            cur += val
        parts.append(svg_txt(min(332, X(cur) + 4), y + 16, f"{cur:.1f}", 10.0, end_col, 700, "end" if cur > 100 else "start"))
    parts.append(svg_txt(170, 122, "Offset 50 · Age 1 · Hold 13 · Pulse 22 / 43 mm", 10.0, "currentColor", 400, "middle"))
    return svg_wrap(134, "Fought fits; unfought exceeds the position budget", "".join(parts))


def stillness_reset():
    body = "".join([
        f'<rect x="20" y="24" width="102" height="28" rx="4" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}" stroke-width="1.2"/>',
        f'<rect x="122" y="24" width="44" height="28" rx="4" fill="{RED}" fill-opacity="0.22" stroke="{RED}" stroke-width="1.2"/>',
        f'<rect x="166" y="24" width="140" height="28" rx="4" fill="{GREEN}" fill-opacity="0.22" stroke="{GREEN}" stroke-width="1.2"/>',
        svg_txt(71, 42, "All ready", 10.0, GREEN, 700, "middle"),
        svg_txt(144, 42, "Break", 10.0, RED, 700, "middle"),
        svg_txt(236, 42, "All ready again", 10.0, GREEN, 700, "middle"),
        # Timer ramp
        svg_line(20, 96, 320, 96, MUTED, 1.2, arrow=True),
        f'<path d="M20 92 L122 66 L122 92 L166 92 L306 62" fill="none" stroke="{GREEN}" stroke-width="2.0"/>',
        svg_txt(71, 114, "Start", 10.0, "currentColor", 500, "middle"),
        svg_txt(144, 114, "Reset", 10.0, RED, 700, "middle"),
        svg_txt(254, 114, "Dwell ≥ 0.3 s", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(126, "A broken predicate resets the dwell timer", body)


def reference_actual():
    cx, cy = 78, 72
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="50" fill="{BLUE}" fill-opacity="0.10" stroke="{BLUE}" stroke-width="1.4"/>',
        f'<circle cx="{cx}" cy="{cy}" r="25" fill="{GREEN}" fill-opacity="0.16" stroke="{GREEN}" stroke-width="1.4"/>',
        f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="currentColor"/>',
        f'<circle cx="{cx + 25}" cy="{cy}" r="4.5" fill="{GREEN}"/>',
        f'<circle cx="{cx + 54}" cy="{cy}" r="6" fill="{RED}" fill-opacity="0.3" stroke="{RED}" stroke-width="1.5"/>',
        svg_line(cx + 29, cy, cx + 48, cy, RED, 1.7, arrow=True),
        svg_txt(cx, 16, "100 mm", 10.0, BLUE, 700, "middle"),
        svg_txt(cx, 136, "50 mm ref.", 10.0, GREEN, 700, "middle"),
        svg_box(164, 30, 166, 84, "Tracking error", "50 + 57 = 107 mm", RED),
        svg_txt(247, 94, "Actual outside Lv3", 10.0, RED, 600, "middle"),
    ])
    return svg_wrap(148, "The reference can be safe while the robot is not", body)


def fly_through():
    X = lambda mm: 170.0 + mm * 1.25
    body = "".join([
        f'<rect x="{X(-100):.1f}" y="42" width="{200*1.25:.1f}" height="38" rx="4" fill="{GREEN}" fill-opacity="0.15" stroke="{GREEN}" stroke-width="1.3"/>',
        svg_line(X(0), 34, X(0), 90, MUTED, 1.2),
        svg_line(X(-85), 61, X(19), 61, BLUE, 2.4, arrow=True),
        f'<circle cx="{X(-85):.1f}" cy="61" r="4.5" fill="{BLUE}"/>',
        f'<circle cx="{X(-61):.1f}" cy="61" r="4.5" fill="{ORANGE}"/>',
        f'<circle cx="{X(19):.1f}" cy="61" r="4.5" fill="{GREEN}"/>',
        svg_txt(X(-85), 26, "−85 mm", 10.0, BLUE, 700, "middle"),
        svg_txt(X(-61), 98, "Start −61", 10.0, ORANGE, 700, "middle"),
        svg_txt(X(19), 26, "End +19", 10.0, GREEN, 700, "middle"),
        svg_txt(X(-100), 116, "−100", 10.0, "currentColor", 400, "start"),
        svg_txt(X(100), 116, "+100 mm", 10.0, "currentColor", 400, "end"),
        svg_txt(170, 132, "Travel to end: 104 mm at 80 mm/s", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(142, "Moving through the centreline at 80 mm/s", body)


def fly_through_plot():
    return svg_plot(
        "Signed path during the normal hold",
        [("Path (mm)", [(0, -85), (0.3, -61), (1.3, 19), (1.5, 35)], BLUE), ("±100 limit", [(0, 100), (1.5, 100)], RED)],
        1.5, 110, [0, 0.3, 1.0, 1.3, 1.5], [-100, -50, 0, 50, 100],
        "Time since report (s)", "Offset (mm)",
        markers=[(0.3, -61, ORANGE), (1.3, 19, GREEN)], ymin=-110,
    )


def chord_geometry():
    cx, cy, r = 84, 74, 52
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BLUE}" fill-opacity="0.10" stroke="{BLUE}" stroke-width="1.4"/>',
        svg_line(cx - r, cy, cx + r, cy, BLUE, 1.1, dash=True),
        svg_line(cx - 41.6, cy - 31.2, cx + 41.6, cy - 31.2, GREEN, 2.2),
        svg_line(cx, cy, cx, cy - 31.2, ORANGE, 1.8, arrow=True),
        svg_line(cx, cy, cx + 41.6, cy - 31.2, BLUE, 1.4),
        svg_txt(cx + 24, cy - 10, "R", 10.0, BLUE, 700, "middle"),
        svg_txt(cx - 9, cy - 15, "b", 10.0, ORANGE, 700, "end"),
        svg_txt(cx + 22, cy - 38, "h", 10.0, GREEN, 700, "middle"),
        svg_box(164, 24, 166, 94, "Half-width h", "h = √(R² − b²)", GREEN),
        svg_txt(247, 94, "R=100, b=60 → h=80 mm", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(144, "Lateral displacement shortens the valid path", body)


SVG_GENS = {
    "stale-pose.svg": stale_pose,
    "drift-curve.svg": drift_curve,
    "burst-frames.svg": burst_frames,
    "margin-envelope.svg": margin_envelope,
    "paired-evaluation.svg": paired_evaluation,
    "same-band-different-number.svg": same_band_different_number,
    "cube-spheres.svg": cube_spheres,
    "hold-timeline.svg": hold_timeline,
    "first-window.svg": first_window,
    "pulse-forces.svg": pulse_forces,
    "margin-ledger.svg": margin_ledger,
    "stillness-reset.svg": stillness_reset,
    "reference-actual.svg": reference_actual,
    "fly-through.svg": fly_through,
    "fly-through-plot.svg": fly_through_plot,
    "chord-geometry.svg": chord_geometry,
}

HTML_CARDS = {
    "instant-vs-hold.svg": hb_pair("Passing now is not enough",
        ("At report", ["90 mm ≤ 100 mm", "Instant grade: Lv3"], GREEN),
        ("At last sample", ["118 mm > 100 mm", "Hold grade: Lv2"], RED),
        "Illustrative otherwise-perfect pose; the real judge evaluates a later window."),
    "checkpoint-vs-goal.svg": hb_pair("Checkpoint report vs final goal",
        ("Checkpoint report", ["Pose hold + result", "Accepted checkpoint ID"], BLUE),
        ("Final goal", ["Goal pose hold", "All checkpoint IDs present"], GREEN),
        "Goal acceptance and all-perfect bonus are different concepts."),
    "two-guards.svg": hb_pair("Two independent reasons to wait",
        ("Geometry guard", ["90 mm > 50 mm", "Distance not safe"], RED),
        ("Speed guard", ["20 mm/s > 10 mm/s", "Not settled"], RED),
        "Even one failed predicate blocks the illustrated settled-report policy."),
    "three-questions.svg": hb_trio("Before requesting a grade", [
        ("What?", ["scorer.evaluate", "Grade the pose"], BLUE),
        ("When?", ["Lag + hold", "Find sample times"], ORANGE),
        ("Where?", ["Prediction + margins", "Actual future pose"], GREEN),
    ], "Each question is distinct; a local grade is only one input."),
    "mirror-contract.svg": hb_chain("Separate the pose grade from the mission", [
        ("Nav + course", ["Authorized"], BLUE),
        ("Metrics", ["d, cent., roll"], ORANGE),
        ("Classify", ["Grade each"], GREEN),
        ("Minimum", ["Instant level"], GREEN),
    ], "Hold, locking, clock, goal gate, and points are separate."),
    "metric-minimum.svg": hb_table("One weak metric determines the final level", ["Metric", "Measurement", "Level"], [
        ("Distance", "80 mm", "Lv3"),
        ("Centering", "12°", "Lv2"),
        ("Roll", "4°", "Lv3"),
        ("Combined", "Minimum", "Lv2"),
    ], "Illustrative thresholds 100 mm and 10° for Lv3."),
    "four-stubs.svg": hb_chain("Load definitions without bringing up ROS", [
        ("Names", ["sys.modules"], BLUE),
        ("Types", ["Pose, Nav"], GREEN),
        ("Clock", ["Fixed to_sec()"], ORANGE),
        ("runpy", ["Non-main"], BLUE),
    ], "Top-level code still executes: isolate and trust the fixture."),
    "constructor-bypass.svg": hb_pair("Allocate the test object without starting ROS",
        ("Ordinary construction", ["Referee(...)", "Calls __init__", "May start node"], RED),
        ("Offline fixture", ["object.__new__(Referee)", "Inject required fields", "Call selected method"], GREEN),
        "The bypass skips initialization, not all other code."),
    "pose-populations.svg": hb_pair("Exercise both nearby and wild attitudes",
        ("80% near", ["Perturb target q", "World-frame left multiply", "Realistic local errors"], BLUE),
        ("20% wild", ["Normalized Gaussian q", "Broad attitudes", "Stress sign & angle wrap"], ORANGE),
        "Position offsets sampled independently from the stated cube."),
    "coverage-bars.svg": hb_bars("Distance-only coverage of the random offset test", [
        ("Inside 0.10 m", 1.2212, "1.22%", GREEN),
        ("Inside 0.30 m", 32.973, "32.97%", BLUE),
        ("Outside 0.30 m", 67.027, "67.03%", RED),
    ], 100.0, "Overlapping categories: the small sphere is inside the large sphere."),
    "two-test-regimes.svg": hb_pair("Broad equivalence and targeted aiming",
        ("6,480 random poses", ["All levels, including 0", "Discrete AND continuous", "Source-reported result"], BLUE),
        ("Distance-valid poses", ["Recompute aim", "Check centering and roll", "Different coverage goal"], GREEN),
        "Add exact edge cases; finite random tests cannot prove universal equivalence."),
    "sample-reducer.svg": hb_chain("What happens on each judge tick", [
        ("Sample", ["Last nav"], BLUE),
        ("Grade", ["Evaluate pose"], GREEN),
        ("Reduce", ["min(level)"], RED),
        ("Diagnose", ["max d, ang"], ORANGE),
        ("Deliver", ["At fire time"], GREEN),
    ], "Discrete samples, not guaranteed continuous observation."),
    "worst-sample.svg": hb_notice("A later perfect sample cannot undo an earlier demotion", "Samples: Lv3 → Lv3 → Lv2 → Lv3 → Lv3 ⇒ Final = Lv2", RED, "The maximum distance and angle may be observed at different ticks."),
    "angular-ledger.svg": hb_bars("Simple angular ledger: 7.60° < 10°", [
        ("Initial angle bound", 6.0, "6.00°", BLUE),
        ("Bound + drift", 7.6043, "7.60°", GREEN),
        ("Lv3 example limit", 10.0, "10.00°", RED),
    ], 10.0, "Orientation-only drift illustration; sightline changes also affect centering."),
    "spin-risk.svg": hb_pair("Translation may be still while attitude drifts",
        ("Translation", ["Velocity near zero", "Position test passes"], GREEN),
        ("Rotation", ["Angular rate remains", "Roll may drift 14° (reported S6)"], RED),
        "Both linear and angular slow conditions are needed for settled reporting."),
    "report-gate.svg": hb_chain("Source report gate is a conjunction", [
        ("Progress", ["Both axes"], BLUE),
        ("Safe grade", ["50 mm / 6°"], GREEN),
        ("Slow", ["Lin + ang"], ORANGE),
        ("No pending", ["1 request"], BLUE),
        ("Dwell", ["0.3 s"], GREEN),
    ], "Freshness, validity, and all required fields must be verified in production."),
    "pending-state.svg": hb_chain("One request awaiting evaluation", [
        ("Ready", ["Send report"], GREEN),
        ("Pending", ["No duplicate"], ORANGE),
        ("Judge hold", ["Track state"], BLUE),
        ("Verdict", ["Match ID"], GREEN),
    ], "Rejection and completion must follow the supported protocol."),
    "judge-guards.svg": hb_trio("Pre-evaluation request checks", [
        ("Mission", ["Started?", "Not finished?"], BLUE),
        ("Checkpoint", ["Known ID?", "Not already passed?"], ORANGE),
        ("Accepted", ["Begin async hold", "Not yet a grade"], GREEN),
    ], "Illustrative local dry_run guards from supplied source."),
    "goal-gate.svg": hb_pair("Goal acceptance has two prerequisites",
        ("Goal-level check", ["Positive level", "Not outside outer band"], BLUE),
        ("Checkpoint check", ["Every ID in reports", "Presence is not Lv3"], GREEN),
        "All-perfect bonus is a distinct condition; verify actual scoring rules."),
    "overlap-budget.svg": hb_pair("Overlap uses the same initial reference envelope",
        ("Settled report", ["50 mm / 6° guard", "Typical target centre"], GREEN),
        ("Pending reference", ["50 mm / 6° limit", "Actual tracking may differ"], ORANGE),
        "Both limits match in supplied settings; not a guarantee of actual pose."),
    "first-margin.svg": hb_bars("Longer first-report exposure consumes margin", [
        ("Normal drift bound", 64.0, "64 mm", GREEN),
        ("First drift bound", 91.0, "91 mm", ORANGE),
        ("Lv3 limit", 100.0, "100 mm", RED),
    ], 100.0, "Initial 50 mm, speed 10 mm/s, nav age 0.1 s, no pulse."),
    "park-vs-overlap.svg": hb_pair("Two policies while evaluation is pending",
        ("Hold at checkpoint", ["Reference stays near centre", "More distance margin"], GREEN),
        ("Advance reference", ["May save time", "Tracking error eats margin"], ORANGE),
        "The supplied policy disables first-report overlap."),
    "data-boundary.svg": hb_pair("Mission inputs must be authorized",
        ("Allowed per notes", ["Navigation & course data", "Connection bookkeeping", "Verify current rules"], GREEN),
        ("Do not access", ["Hidden simulator truth", "Private disturbance state", "Unauthorized diagnostics"], RED),
        "An observed flag is not an authorization policy."),
    "stop-vs-ramp.svg": hb_bars("Reported worst distance with no pulses", [
        ("Hard stop", 72.0, "72 mm", RED),
        ("Smooth ramp", 27.0, "27 mm", GREEN),
        ("Illustrative Lv3 limit", 100.0, "100 mm", BLUE),
    ], 100.0, "Source-reported maxima; angles 8.2° and 5.8°, not universal bounds."),
    "perfect-run-rates.svg": hb_pair("Reported S9 perfect-run counts (200 each)",
        ("Hold first", ["199 perfect / 200", "1 imperfect (0.5%)", "Baseline"], GREEN),
        ("Overlap first", ["198 perfect / 200", "2 imperfect (1.0%)", "+0.24 pt reported mean"], ORANGE),
        "One extra failure = +0.5 percentage points."),
    "risk-arithmetic.svg": hb_pair("A cost example is not automatically a net mean",
        ("If +0.24 is gross", ["Incremental risk × cost", "0.005 × 59 = 0.295", "Net = −0.055 pt"], ORANGE),
        ("If +0.24 is observed", ["Already includes failures", "Do not subtract again", "Reliability can still reject"], GREEN),
        "Assumes a 59-point conditional failure cost; verify actual score rules."),
    "round-risk.svg": hb_bars("Probability of ≥1 failure in 10 independent runs", [
        ("p = 0.5% per run", 4.889, "4.89%", GREEN),
        ("p = 1.0% per run", 9.562, "9.56%", ORANGE),
    ], 12.0, "Illustrative independent constant-risk model, not a competition prediction."),
    "acceptance-rule.svg": hb_trio("Accept mean improvement only with reliability", [
        ("Mean", ["Higher score"], BLUE),
        ("Reliability", ["No extra imperfect runs", "No extra hand-backs"], ORANGE),
        ("Margins", ["Worst pose acceptable", "Verified constraints"], GREEN),
    ], "All three are required in the source-reported selection policy."),
    "next-link.svg": hb_chain("Registration alone is not application readiness", [
        ("Registered", ["ROS discovery"], BLUE),
        ("Connected", ["Transport up?"], ORANGE),
        ("Mission state", ["Started?"], GREEN),
        ("Report", ["Delivered"], GREEN),
    ], "Module 1.7: distinguish discovery from readiness."),
}

REPLS = [
    ("**Lesson 18 · Master track · 2 hours · Part 4: Scoring and the judge**", "**Lesson 18 · Master track · 2 hours · Part 1: Foundations**"),
    ("## 2. Solve Module 4.1's teaser: predict the last sample", "## 2. Solve Module 1.5's teaser: predict the last sample"),
    ("Module 4.1 covers band parsing", "Module 1.5 covers band parsing"),
    ("## 22. Bridge to Module 4.3 — judge link race and startup", "## 22. Bridge to Module 1.7 — judge link race and startup"),
]


if __name__ == "__main__":
    apply_upgrades(MD, IMG, "m42", SVG_GENS, HTML_CARDS, REPLS)
