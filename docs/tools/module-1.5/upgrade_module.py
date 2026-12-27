#!/usr/bin/env python3
"""Upgrade Module 1.5 (module-4.1 assets) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bands, hb_bars, hb_chain, hb_pair, hb_quad, hb_table, hb_trio,
    svg_arc, svg_bot, svg_box, svg_fview, svg_line, svg_mark, svg_plot, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = Path(__file__).resolve().parents[2]
MD = DOCS / "source/part-01-foundations/module-1.5.md"
IMG = DOCS / "source/_static/images/module-4.1"


def camera_comparison():
    body = "".join([
        svg_fview(10, 14, 100, 74, 0, 0, 26),
        svg_fview(120, 14, 100, 74, 24, 0, 26),
        svg_fview(230, 14, 100, 74, 0, 25, 26),
        svg_txt(60, 106, "Centered", 10.0, GREEN, 700, "middle"),
        svg_txt(60, 119, "& aligned", 10.0, GREEN, 400, "middle"),
        svg_txt(170, 106, "Off-center", 10.0, ORANGE, 700, "middle"),
        svg_txt(280, 106, "Centered", 10.0, RED, 700, "middle"),
        svg_txt(280, 119, "but tilted", 10.0, RED, 400, "middle"),
    ])
    return svg_wrap(130, "A centered target can still have the wrong roll", body)


def checkpoint_geometry():
    body = "".join([
        f'<rect x="296" y="18" width="16" height="122" rx="2" fill="{MUTED}" opacity="0.35"/>',
        svg_mark(296, 76, 26),
        f'<circle cx="96" cy="76" r="32" fill="none" stroke="{BLUE}" stroke-width="1.3" stroke-dasharray="4,3"/>',
        f'<circle cx="96" cy="76" r="2.5" fill="{BLUE}"/>',
        svg_bot(96, 76, 0, 13),
        svg_bot(146, 108, -9, 11),
        svg_line(96, 76, 282, 76, MUTED, 1.1, dash=True),
        svg_line(96, 76, 146, 108, ORANGE, 1.5, arrow=True),
        svg_line(146, 108, 282, 78, GREEN, 1.8, arrow=True),
        svg_txt(96, 36, "Desired hover c", 10.0, BLUE, 700, "middle"),
        svg_txt(146, 136, "Actual centre p", 10.0, ORANGE, 600, "middle"),
        svg_txt(272, 48, "Marker m", 10.0, GREEN, 700, "end"),
        svg_txt(222, 112, "Sightline m − p", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(152, "Hover at c; aim toward the marker m", body)


def distance_vector():
    grid = "".join(svg_line(x, 18, x, 128, MUTED, 0.5) for x in range(28, 300, 28))
    grid += "".join(svg_line(28, y, 280, y, MUTED, 0.5) for y in range(18, 129, 28))
    body = "".join([
        f'<g opacity="0.28">{grid}</g>',
        f'<circle cx="98" cy="84" r="30" fill="none" stroke="{GREEN}" stroke-width="1.5"/>',
        f'<circle cx="98" cy="84" r="3.5" fill="{GREEN}"/>',
        svg_bot(174, 48, 0, 12),
        svg_line(98, 84, 174, 48, ORANGE, 1.8, arrow=True),
        svg_mark(296, 76, 26),
        svg_txt(98, 128, "Target c", 10.0, GREEN, 700, "middle"),
        svg_txt(174, 28, "Actual p", 10.0, BLUE, 700, "middle"),
        svg_txt(154, 86, "d = ‖p − c‖", 10.0, ORANGE, 700, "middle"),
        svg_txt(296, 108, "Marker m", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(142, "Measure distance to the hover centre, not the marker", body)


def distance_triangle():
    body = "".join([
        svg_line(58, 112, 232, 112, BLUE, 2.2, arrow=True),
        svg_line(232, 112, 232, 28, GREEN, 2.2, arrow=True),
        svg_line(58, 112, 232, 28, ORANGE, 2.2, arrow=True),
        f'<circle cx="58" cy="112" r="3.5" fill="{BLUE}"/>',
        f'<circle cx="232" cy="28" r="3.5" fill="{ORANGE}"/>',
        svg_txt(145, 130, "3 cm along X", 10.0, BLUE, 700, "middle"),
        svg_txt(240, 74, "4 cm along Y", 10.0, GREEN, 700, "start"),
        svg_txt(122, 60, "5 cm direct", 10.2, ORANGE, 700, "end"),
        svg_txt(170, 148, "√(0.03² + 0.04²) = 0.05 m", 10.5, "currentColor", 600, "middle"),
    ])
    return svg_wrap(158, "A 3-4-5 cm right triangle", body)


def distance_3d():
    body = "".join([
        f'<polygon points="44,116 142,116 196,86 98,86" fill="{BLUE}" fill-opacity="0.09" stroke="{BLUE}" stroke-width="1"/>',
        f'<polygon points="44,116 44,44 142,44 142,116" fill="{BLUE}" fill-opacity="0.07" stroke="{BLUE}" stroke-width="1"/>',
        f'<polygon points="142,44 196,14 196,86 142,116" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}" stroke-width="1"/>',
        svg_line(44, 116, 196, 14, ORANGE, 2.2, arrow=True),
        svg_txt(93, 132, "6 cm", 10.0, BLUE, 700, "middle"),
        svg_txt(180, 108, "6 cm", 10.0, BLUE, 700, "start"),
        svg_txt(37, 82, "6 cm", 10.0, BLUE, 700, "end"),
        svg_box(212, 34, 118, 76, "3D length", "√3×6 = 10.39 cm", RED),
        svg_txt(271, 128, "Outside 10 cm sphere", 10.0, RED, 600, "middle"),
    ])
    return svg_wrap(144, "Three individually small axis errors can exceed the sphere", body)


def centering_vectors():
    body = "".join([
        svg_bot(48, 86, 0, 15),
        svg_line(48, 86, 286, 86, BLUE, 2.2, arrow=True),
        svg_line(48, 86, 286, 36, GREEN, 2.0, arrow=True),
        svg_mark(304, 34, 24),
        svg_arc(48, 86, 76, 0, 12, ORANGE),
        svg_txt(136, 76, "θc", 10.5, ORANGE, 700, "start"),
        svg_txt(196, 106, "Camera forward f", 10.0, BLUE, 700, "middle"),
        svg_txt(186, 44, "Line of sight v", 10.0, GREEN, 700, "middle"),
        svg_txt(48, 122, "Robot p", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(136, "Centering is the angle between two unit vectors", body)


def dot_angle():
    panels = [(0, "0°", "dot = +1", GREEN), (90, "90°", "dot = 0", ORANGE), (180, "180°", "dot = −1", RED)]
    parts = []
    for i, (ang, deg_s, dot_s, col) in enumerate(panels):
        x = 8 + i * 110
        cx, cy, L = x + 52, 54, 30
        rad = math.radians(ang)
        parts.append(f'<rect x="{x}" y="10" width="104" height="106" rx="6" fill="{col}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>')
        parts.append(svg_line(cx, cy, cx + L, cy, BLUE, 2.0, arrow=True))
        parts.append(svg_line(cx, cy, cx + L * math.cos(rad), cy - L * math.sin(rad), GREEN, 2.0, arrow=True))
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="currentColor"/>')
        parts.append(svg_txt(cx, 92, deg_s, 10.5, col, 700, "middle"))
        parts.append(svg_txt(cx, 107, dot_s, 10.0, "currentColor", 500, "middle"))
    return svg_wrap(126, "The dot product encodes the angle", "".join(parts))


def drift_aim():
    body = "".join([
        f'<rect x="296" y="18" width="14" height="114" rx="2" fill="{MUTED}" opacity="0.35"/>',
        svg_mark(296, 40, 22),
        f'<circle cx="62" cy="40" r="3" fill="{GREEN}"/>',
        svg_bot(62, 104, 0, 12),
        svg_line(62, 40, 290, 40, MUTED, 1.1, dash=True),
        svg_line(62, 104, 290, 104, BLUE, 2.0, arrow=True),
        svg_line(62, 104, 286, 42, GREEN, 2.0, arrow=True),
        svg_line(62, 40, 62, 104, ORANGE, 1.4),
        svg_arc(62, 104, 62, 0, 15, ORANGE),
        svg_txt(34, 76, "9 cm", 10.0, ORANGE, 700, "middle"),
        svg_txt(176, 30, "50 cm axial distance", 10.0, "currentColor", 500, "middle"),
        svg_txt(136, 94, "10.2°", 10.2, ORANGE, 700, "start"),
        svg_txt(196, 122, "Nominal camera ray", 10.0, BLUE, 600, "middle"),
    ])
    return svg_wrap(138, "A 9 cm lateral drift makes the nominal aim miss", body)


def centering_curve():
    pts = [(i / 100.0, math.degrees(math.atan2(i / 100.0, 0.5))) for i in range(21)]
    return svg_plot(
        "Short standoff amplifies angular error",
        [("0.50 m range", pts, BLUE), ("10° Lv3 limit", [(0, 10), (0.2, 10)], RED)],
        0.2, 25, [0, 0.05, 0.10, 0.15, 0.20], [0, 5, 10, 15, 20, 25],
        "Lateral offset (m)", "Centering (°)",
        markers=[(0.09, math.degrees(math.atan2(0.09, 0.5)), ORANGE)],
    )


def roll_comparison():
    body = "".join([
        svg_fview(16, 14, 126, 86, 0, 0, 28),
        svg_fview(198, 14, 126, 86, 0, 25, 28),
        svg_line(146, 57, 194, 57, ORANGE, 2.0, arrow=True),
        svg_txt(170, 46, "+25°", 10.2, ORANGE, 700, "middle"),
        svg_txt(79, 118, "Reference aligned", 10.0, GREEN, 700, "middle"),
        svg_txt(261, 118, "Same centre, rolled", 10.0, RED, 700, "middle"),
    ])
    return svg_wrap(130, "Rotation about the sightline changes roll, not aim", body)


def twist_projection():
    body = "".join([
        svg_line(46, 100, 184, 100, MUTED, 1.4, arrow=True),
        svg_line(46, 100, 46, 20, MUTED, 1.4, arrow=True),
        svg_line(46, 100, 154, 34, BLUE, 2.2, arrow=True),
        svg_line(154, 34, 154, 100, MUTED, 1.2, dash=True),
        svg_line(46, 100, 154, 100, GREEN, 2.6, arrow=True),
        svg_txt(158, 28, "v_q", 10.2, BLUE, 700, "start"),
        svg_txt(102, 118, "v_q · view", 10.0, GREEN, 700, "middle"),
        svg_box(198, 30, 132, 72, "Twist angle", "2 atan2(proj, w)", ORANGE),
        svg_txt(264, 118, "Convert to degrees", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(134, "Project quaternion vector part onto sight axis", body)


def wrap_circle():
    cx, cy, r = 96, 76, 52
    body = "".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MUTED}" stroke-width="1.3"/>',
        svg_line(cx, cy, cx + r, cy, MUTED, 1.0, dash=True),
        svg_line(cx, cy, cx + r * math.cos(math.radians(8)), cy + r * math.sin(math.radians(8)), BLUE, 1.8, arrow=True),
        svg_line(cx, cy, cx + r * math.cos(math.radians(8)), cy - r * math.sin(math.radians(8)), GREEN, 1.8, arrow=True),
        svg_txt(cx + r + 8, cy - 8, "1°", 10.2, GREEN, 700, "start"),
        svg_txt(cx + r + 8, cy + 16, "359°", 10.2, BLUE, 700, "start"),
        svg_txt(cx, 144, "Shortest gap = 2°", 10.2, ORANGE, 700, "middle"),
        svg_box(204, 30, 126, 86, "Wrap first", "358° → −2° → 2°", GREEN),
    ])
    return svg_wrap(156, "359° and 1° are close on a circle", body)


def aim_correction():
    body = "".join([
        # Left: old aim misses
        f'<rect x="142" y="16" width="10" height="90" rx="1" fill="{MUTED}" opacity="0.35"/>',
        svg_mark(142, 34, 18),
        svg_bot(32, 88, 0, 12),
        svg_line(32, 88, 138, 88, RED, 1.8, arrow=True),
        svg_line(32, 88, 134, 38, MUTED, 1.1, dash=True),
        svg_txt(84, 122, "Old aim misses", 10.0, RED, 700, "middle"),
        # Right: corrected aim
        f'<rect x="310" y="16" width="10" height="90" rx="1" fill="{MUTED}" opacity="0.35"/>',
        svg_mark(310, 34, 18),
        svg_bot(200, 88, -22, 12),
        svg_line(200, 88, 302, 38, GREEN, 2.0, arrow=True),
        svg_txt(254, 122, "Corrected aim", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(136, "Recompute the pointing direction from the actual pose", body)


def evaluate_flow():
    body = "".join([
        svg_box(94, 8, 152, 38, "Always distance", "d → classify", BLUE),
        svg_line(170, 46, 170, 62, MUTED, 1.3, arrow=True),
        svg_box(82, 64, 176, 38, "Attitude condition?", "flag & target_q", ORANGE),
        svg_line(82, 83, 62, 114, MUTED, 1.3, arrow=True),
        svg_line(258, 83, 278, 114, MUTED, 1.3, arrow=True),
        svg_box(10, 116, 146, 38, "No → dist only", "Skip angles", BLUE),
        svg_box(184, 116, 146, 38, "Yes → angles", "Compute c, r", GREEN),
        svg_line(83, 154, 132, 174, MUTED, 1.2, arrow=True),
        svg_line(257, 154, 208, 174, MUTED, 1.2, arrow=True),
        svg_box(76, 176, 188, 32, "Minimum of added levels", "", GREEN),
    ])
    return svg_wrap(218, "Evaluate a checkpoint with participating metrics", body)


def next_hold():
    body = "".join([
        svg_line(22, 62, 318, 62, MUTED, 1.4, dash=True),
        svg_line(46, 48, 46, 76, BLUE, 2.2),
        svg_line(118, 48, 118, 76, ORANGE, 2.2),
        svg_line(296, 48, 296, 76, RED, 2.2),
        svg_txt(46, 26, "90 mm", 10.0, BLUE, 700, "middle"),
        svg_txt(46, 39, "est.", 10.0, BLUE, 400, "middle"),
        svg_txt(118, 26, "92 mm", 10.0, ORANGE, 700, "middle"),
        svg_txt(118, 39, "now", 10.0, ORANGE, 400, "middle"),
        svg_txt(296, 26, "100 mm", 10.0, RED, 700, "middle"),
        svg_txt(296, 39, "limit", 10.0, RED, 400, "middle"),
        svg_line(48, 92, 116, 92, ORANGE, 1.6, arrow=True),
        svg_txt(82, 108, "2 mm", 10.0, ORANGE, 700, "middle"),
        svg_line(120, 92, 294, 92, GREEN, 1.6, arrow=True),
        svg_txt(207, 108, "8 mm remaining", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 128, "At 20 mm/s: 0.4 s to boundary", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(140, "A delayed position estimate consumes remaining margin", body)


SVG_GENS = {
    "camera-comparison.svg": camera_comparison,
    "checkpoint-geometry.svg": checkpoint_geometry,
    "distance-vector.svg": distance_vector,
    "distance-triangle.svg": distance_triangle,
    "distance-3d.svg": distance_3d,
    "centering-vectors.svg": centering_vectors,
    "dot-angle.svg": dot_angle,
    "drift-aim.svg": drift_aim,
    "centering-curve.svg": centering_curve,
    "roll-comparison.svg": roll_comparison,
    "twist-projection.svg": twist_projection,
    "wrap-circle.svg": wrap_circle,
    "aim-correction.svg": aim_correction,
    "evaluate-flow.svg": evaluate_flow,
    "next-hold.svg": next_hold,
}

HTML_CARDS = {
    "three-exams.svg": hb_trio("One checkpoint, three separate tests", [
        ("Distance", ["Hover centre error", "Metres", "Not marker distance"], BLUE),
        ("Centering", ["Camera points at target", "Degrees", "Forward vs sightline"], GREEN),
        ("Roll", ["Twist about sightline", "Degrees", "Reference alignment"], ORANGE),
    ], "The final grade depends on every required metric."),
    "json-anatomy.svg": hb_quad("Read checkpoint fields as physical quantities", [
        ("checkpoint_id", ["Identify checkpoint to report", "position → desired centre c"], BLUE),
        ("marker_pose", ["position → visual target m", "Not hover point"], GREEN),
        ("score_bands", ["Distance threshold / level", "Units: m"], ORANGE),
        ("attitude", ["quaternion → q*", "centering_bands, roll_bands (deg)"], BLUE),
    ], "Illustrative schema matching the supplied excerpt; verify exact serialization."),
    "rubric-envelope.svg": hb_chain("Course service supplies geometry and grading rubric", [
        ("Mission API", ["Checkpoint list"], BLUE),
        ("Course loader", ["Resolve fields"], ORANGE),
        ("Spec", ["c, m, q* + bands"], GREEN),
        ("Scorer", ["Estimated pose"], BLUE),
        ("Grade", ["Minimum"], GREEN),
    ], "Do not hard-code official thresholds from the teaching defaults."),
    "distance-bands.svg": hb_bands("Default illustrative distance thresholds", [".10", ".20", ".30"], ["Lv3", "Lv2", "Lv1", "0"], "metres", "Threshold endpoints belong to the band on their left; failure extends beyond 0.30 m."),
    "angle-bands.svg": hb_bands("Default illustrative angular thresholds", ["10", "20", "30"], ["Lv3", "Lv2", "Lv1", "0"], "degrees", "Used separately for centering and roll in examples; actual course bands may differ."),
    "quaternion-roll.svg": hb_pair("Pure roll around +X: subtract target twist",
        ("Actual +25°", ["q = (0.976296, 0.216440, 0, 0)", "twist = 25°"], BLUE),
        ("Target +5°", ["q* = (0.999048, 0.043619, 0, 0)", "twist = 5°"], GREEN),
        "Roll error = |wrap(25° − 5°)| = 20° (wxyz convention)."),
    "wrap-examples.svg": hb_table("A half-open interval of signed angles", ["Input (°)", "Wrapped (°)", "Interpretation"], [
        ("350", "−10", "10° backward"),
        ("−190", "170", "170° forward"),
        ("180", "−180", "Boundary convention"),
        ("−358", "2", "Two degrees forward"),
    ], "Wrap to [−180°, 180°), then take magnitude for roll error."),
    "pose-flow.svg": hb_chain("From a reported pose to three geometric measurements", [
        ("p and c", ["Euclidean norm"], BLUE),
        ("q and m−p", ["Forward dot view"], GREEN),
        ("q and q*", ["Twists + wrap"], ORANGE),
        ("Bands", ["Classify each"], BLUE),
        ("Final", ["Minimum"], GREEN),
    ], "All coordinates in a consistent frame; angular metrics assume valid inputs."),
    "weakest-link.svg": hb_trio("The lowest participating grade determines the result", [
        ("Distance", ["Lv3"], GREEN),
        ("Centering", ["Lv2 → sets Final"], ORANGE),
        ("Roll", ["Lv3"], GREEN),
    ], "Final = Lv2. Not an average; raising an already higher grade may not change the result."),
    "weakest-chain.svg": hb_chain("A chain is limited by its weakest required link", [
        ("Distance", ["Lv3"], GREEN),
        ("Roll", ["Lv0 — broken link"], RED),
        ("Centering", ["Lv3"], GREEN),
        ("Final", ["Minimum = 0"], RED),
    ], "A failed required metric is not rescued by two perfect ones."),
    "scenario-table.svg": hb_table("Five pose scenarios under the illustrative rubric", ["State", "D", "C", "R", "Final"], [
        ("A — perfect", "3", "3", "3", "Lv3"),
        ("B — drift", "2", "3", "3", "Lv2"),
        ("C — nominal aim", "3", "2", "3", "Lv2"),
        ("D — bad roll", "3", "3", "1", "Lv1"),
        ("E — failed roll", "3", "3", "0", "0"),
    ], "Grades only; point conversion requires a separate authorized rule table."),
    "aim-pipeline.svg": hb_chain("Ideal geometric aim-from-here construction", [
        ("Current est.", ["p_est"], BLUE),
        ("Sight axis", ["normalize m−p"], GREEN),
        ("Point", ["+X → sight"], BLUE),
        ("Twist", ["Match q* twist"], ORANGE),
        ("Command", ["Desired q"], GREEN),
    ], "Requires nonsingular twists, consistent conventions, visibility, and tracking."),
    "aim-caveat.svg": hb_pair("Ideal geometry is not guaranteed actual performance",
        ("Ideal reference", ["Point exactly at marker", "Match desired twist", "Distance unchanged"], GREEN),
        ("Actual robot", ["Delayed noisy nav", "Finite tracking error", "Limits and disturbances"], ORANGE),
        "Local estimated grade is not necessarily the judge grade."),
    "alias-map.svg": hb_pair("Threshold aliases depend on the metric",
        ("Distance key: radius", ["radius → margin → distance", "threshold is not a fallback", "Example: 0.10 m"], BLUE),
        ("Angular key: angle", ["angle → margin → threshold", "distance is not a fallback", "Example: 10°"], GREEN),
        "Level aliases: level → score → point → points."),
    "alias-cascade.svg": hb_pair("A key with None is different from an absent key",
        ("Absent radius", ['{"margin": 0.2}', "Fallback → 0.2", "Conversion succeeds"], GREEN),
        ("Present radius = None", ['{"radius": null, "margin": 0.2}', "get returns None", "float(None) raises TypeError"], RED),
        "The source skips that row; strict parsing should diagnose invalid/conflicting aliases."),
    "parser-pipeline.svg": hb_chain("The supplied _bands function", [
        ("List?", ["Nonlist → []"], BLUE),
        ("Object?", ["Skip other rows"], ORANGE),
        ("Aliases", ["Choose fields"], GREEN),
        ("Convert", ["float, int"], BLUE),
        ("Sort", ["Ascending t"], GREEN),
    ], "TypeError/ValueError caught; not complete schema validation."),
    "sorted-bands.svg": hb_pair("Sort numeric thresholds before classifying",
        ("Unsorted input", ["(0.20, Lv2)", "(0.10, Lv3)", "(0.30, Lv1)"], ORANGE),
        ("Ascending thresholds", ["(0.10, Lv3)", "(0.20, Lv2)", "(0.30, Lv1)"], GREEN),
        "For x = 0.15 m, first threshold ≥ x is 0.20 → Lv2."),
    "parser-edge-cases.svg": hb_trio("Conversion success does not guarantee a valid rubric", [
        ("Nonfinite", ['float("nan") accepted', 'float("inf") accepted', "int(inf) can raise"], RED),
        ("Coercion", ["int(2.9) → 2", "int(True) → 1", "Negative values"], ORANGE),
        ("Structure", ["Duplicate thresholds", "Conflicting aliases", "Missing band"], BLUE),
    ], "Validate finiteness, integral level, and actual schema."),
    "strict-parser.svg": hb_chain("A safer teaching validation policy", [
        ("Shape", ["List of objects"], BLUE),
        ("Aliases", ["Check conflict"], ORANGE),
        ("Types", ["Finite / legal"], GREEN),
        ("Order", ["Unique / monotone"], BLUE),
        ("Outcome", ["Valid or error"], RED),
    ], "Teaching contract requires Lv3/2/1; official schema may differ."),
    "spec-fields.svg": hb_pair("CheckpointSpec normalizes fields into a model",
        ("Geometry", ["id via aliases", "position → c", "marker_position → m", "target_q → reference"], BLUE),
        ("Scoring rubric", ["distance_bands", "centering_bands", "roll_bands", "Keep metric ownership explicit"], GREEN),
        "Normalize quaternion and types only after validating dimensions and units."),
    "fallback-behavior.svg": hb_pair("The source uses different fallback behavior by metric",
        ("Distance", ["Empty parse list", "→ DEFAULT_DISTANCE_BANDS", "Default explicitly applied"], BLUE),
        ("Centering / roll", ["Empty parse list stays empty", "DEFAULT_ANGLE_BANDS declared", "But not used here"], ORANGE),
        "Missing required angular bands must not silently improve an official score."),
    "participating-metrics.svg": hb_pair("Missing data can falsely raise a local grade",
        ("All required bands", ["Distance Lv3", "Centering Lv2", "Roll Lv3 → Final Lv2"], GREEN),
        ("Centering omitted", ["Distance Lv3", "No centering grade added", "Roll Lv3 → Final Lv3"], RED),
        "Illustration of source conditional aggregation, not an authorized bypass."),
    "two-contracts.svg": hb_pair("Action result and judge grade answer different questions",
        ("Movement controller", ["Did the action settle?", "Reported: 0.10 m / 0.5 rad", "Reported hold 3 s"], BLUE),
        ("Checkpoint judge", ["Distance, centering, roll", "Per-checkpoint grade bands", "Required evaluation hold"], GREEN),
        "Source-reported controller values; orientation metrics may differ."),
    "success-gap.svg": hb_bars("Reported controller angle versus illustrative Lv3 angle", [
        ("Lv3 individual threshold", 10.0, "10.00°", GREEN),
        ("Controller tolerance (0.5 rad)", 0.5 * 180 / math.pi, "28.65°", ORANGE),
    ], 30.0, "0.5 rad = 28.648°; magnitude comparison, not proof of identical metric."),
    "e5-evidence.svg": hb_pair("E5 CP5: reported result and unresolved detail",
        ("Source-reported", ["Move SUCCESS", "Distance 0.08 m", "Attitude error ~22°", "Judge: Lv2"], BLUE),
        ("Needs verification", ["22° as individual metric", "Default bands → Lv1", "Total angle may differ", "Read actual payload + logs"], ORANGE),
        "Establishes a mismatch of contracts, not the exact metric or root cause."),
    "report-flow.svg": hb_chain("A movement result is only the beginning of verification", [
        ("Move result", ["SUCCESS"], BLUE),
        ("Evaluate", ["Current nav"], ORANGE),
        ("Correct", ["If grade low"], RED),
        ("Stabilize", ["Required hold"], GREEN),
        ("Report", ["Verified"], GREEN),
    ], "Use actual rule and safety criteria; no timer or action-result shortcut."),
}

REPLS = [
    ("**Lesson 17 · Master track · 90–120 minutes · Start of Part 4**", "**Lesson 17 · Master track · 90–120 minutes · Part 1: Foundations**"),
    ("**Prerequisites:** Modules 2.3–2.5 (vectors, quaternions, aiming) and 3.1 (ROS services).", "**Prerequisites:** Module 1.4 (ROS services) and Part 2, Modules 2.3–2.5 (vectors, quaternions, aiming)."),
    ("skin-to-wall clearance (Module 3.6).", "skin-to-wall clearance (Part 5, Module 5.3)."),
    ("## 18. Next — Module 4.2: the mirror judge and the hold", "## 18. Next — Module 1.6: the mirror judge and the hold"),
    ("Bring that arithmetic to Module 4.2.", "Bring that arithmetic to Module 1.6."),
]


if __name__ == "__main__":
    apply_upgrades(MD, IMG, "m41", SVG_GENS, HTML_CARDS, REPLS)
