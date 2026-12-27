#!/usr/bin/env python3
"""Upgrade Module 2.2 (Coordinate Frames) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_quad, hb_trio,
    svg_arc, svg_bot, svg_box, svg_line, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = Path(__file__).resolve().parents[2]
MD = DOCS / "source/part-02-robot-physics/module-2.2.md"
IMG = DOCS / "source/_static/images/module-2.2"


def axes(x: float, y: float, deg: float, L: float, col: str, sub: str) -> str:
    t = math.radians(deg)
    ax, ay = x + L * math.cos(t), y - L * math.sin(t)
    bx, by = x - L * math.sin(t), y - L * math.cos(t)
    return (
        svg_line(x, y, ax, ay, col, 1.6, arrow=True)
        + svg_line(x, y, bx, by, col, 1.6, arrow=True)
        + svg_txt(ax + (8 if ax >= x else -8), ay + (4 if ay >= y else -4), "+X" + sub, 10.0, col, 700, "middle")
        + svg_txt(bx + (8 if bx > x else -8), by + (4 if by > y else -4), "+Y" + sub, 10.0, col, 700, "middle")
    )


def forward_turn():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="118" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Facing +X", 10.2, "currentColor", 700, "middle"),
        axes(36, 108, 0, 26, MUTED, "w"),
        svg_bot(92, 80, 0, 12),
        svg_line(108, 80, 146, 80, BLUE, 2.0, arrow=True),
        f'<rect x="176" y="14" width="156" height="118" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Turned 90°", 10.2, BLUE, 700, "middle"),
        axes(204, 108, 0, 26, MUTED, "w"),
        svg_bot(262, 86, -90, 12),
        svg_line(262, 70, 262, 42, BLUE, 2.0, arrow=True),
    ])
    return svg_wrap(142, "Forward changes; the station axes do not", body)


def coordinate_ruler():
    body = "".join([
        axes(80, 106, 0, 62, BLUE, ""),
        f'<circle cx="80" cy="106" r="4" fill="{ORANGE}"/>',
        svg_txt(80, 124, "Origin (0, 0, 0)", 10.0, ORANGE, 700, "middle"),
        svg_box(188, 28, 142, 76, "A frame needs:", "Origin + 3 axes", BLUE),
        svg_txt(259, 92, "Right-handed", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(136, "A frame has an origin and three axis directions", body)


def point_vector():
    body = "".join([
        svg_line(34, 96, 136, 46, BLUE, 2.2, arrow=True),
        svg_line(188, 96, 290, 46, GREEN, 2.2, arrow=True),
        svg_txt(84, 58, "Same arrow", 10.0, BLUE, 700, "middle"),
        svg_txt(238, 58, "Same arrow", 10.0, GREEN, 700, "middle"),
        svg_txt(84, 118, "Origin A", 10.0, "currentColor", 500, "middle"),
        svg_txt(238, 118, "Origin B", 10.0, "currentColor", 500, "middle"),
        svg_txt(170, 136, "New origin shifts points, not free vectors", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(146, "A new origin changes position, not a free vector", body)


def world_frame():
    body = "".join([
        axes(52, 104, 0, 44, GREEN, "w"),
        f'<circle cx="242" cy="48" r="10" fill="{GREEN}" fill-opacity="0.2" stroke="{GREEN}" stroke-width="1.6"/>',
        svg_txt(242, 30, "Checkpoint", 10.0, GREEN, 700, "middle"),
        svg_line(52, 104, 232, 51, GREEN, 1.8, arrow=True, dash=True),
        svg_txt(170, 96, "Fixed to station (iss_body)", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(132, "The station axes define the destination", body)


def body_frame():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Heading 0°", 10.2, "currentColor", 700, "middle"),
        svg_bot(76, 80, 0, 13),
        axes(76, 80, 0, 28, BLUE, "b"),
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Heading 90°", 10.2, BLUE, 700, "middle"),
        svg_bot(254, 84, -90, 13),
        axes(254, 84, 90, 28, BLUE, "b"),
    ])
    return svg_wrap(138, "The body frame rotates with the camera", body)


def one_arrow_two_rulers():
    body = "".join([
        axes(40, 108, 0, 26, MUTED, "w"),
        axes(116, 108, 90, 38, ORANGE, "b"),
        svg_line(116, 108, 116, 36, BLUE, 2.6, arrow=True),
        svg_txt(126, 46, "Same F", 10.0, BLUE, 700, "start"),
        svg_box(190, 22, 140, 40, "Body frame", "(0.05, 0, 0) N", ORANGE),
        svg_box(190, 74, 140, 40, "World frame", "(0, 0.05, 0) N", BLUE),
    ])
    return svg_wrap(132, "One physical arrow has two coordinate descriptions", body)


def ship_map():
    body = "".join([
        axes(42, 104, 0, 32, MUTED, ""),
        svg_txt(80, 108, "E", 10.0, "currentColor", 600),
        f'<polygon points="104,64 164,64 182,76 164,88 104,88" fill="{BLUE}" fill-opacity="0.2" stroke="{BLUE}" stroke-width="1.5"/>',
        svg_line(142, 64, 142, 24, GREEN, 2.0, arrow=True),
        svg_txt(142, 16, "Port / N", 10.0, GREEN, 700, "middle"),
        svg_line(142, 88, 142, 116, ORANGE, 1.8, arrow=True),
        svg_txt(142, 128, "Starboard / S", 10.0, ORANGE, 600, "middle"),
        svg_box(204, 30, 126, 78, "Map says N", "Go port (not bow)", GREEN),
    ])
    return svg_wrap(138, "Map north is the port side of an east-facing ship", body)


def projections():
    body = "".join([
        axes(36, 108, 0, 68, MUTED, ""),
        svg_line(36, 108, 134, 52, BLUE, 2.4, arrow=True),
        svg_line(134, 52, 134, 108, MUTED, 1.2, dash=True),
        svg_arc(36, 108, 34, 0, 30, ORANGE),
        svg_txt(78, 99, "30°", 10.0, ORANGE, 700, "start"),
        svg_txt(86, 124, "cos = 0.866", 10.0, BLUE, 600, "middle"),
        svg_txt(140, 82, "sin = 0.5", 10.0, BLUE, 600, "start"),
        svg_box(204, 32, 126, 72, "Unit length", "√(0.866²+0.5²)=1", BLUE),
    ])
    return svg_wrap(136, "Resolve a unit vector at 30° into X and Y", body)


def forty_five():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="118" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Body (0.06, 0.02)", 10.0, BLUE, 700, "middle"),
        axes(36, 106, 0, 44, MUTED, ""),
        svg_line(36, 106, 108, 82, BLUE, 2.2, arrow=True),
        svg_line(108, 82, 108, 106, MUTED, 1.1, dash=True),
        svg_txt(86, 124, "|F| ≈ 0.0632 N", 10.0, "currentColor", 500, "middle"),
        f'<rect x="176" y="14" width="156" height="118" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "World (0.028, 0.057)", 10.0, BLUE, 700, "middle"),
        axes(204, 106, 0, 44, MUTED, ""),
        svg_line(204, 106, 238, 40, BLUE, 2.2, arrow=True),
        svg_line(238, 40, 238, 106, MUTED, 1.1, dash=True),
        svg_txt(254, 124, "|F| ≈ 0.0632 N", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(142, "A 45° yaw changes components, not force magnitude", body)


def inverse_push():
    body = "".join([
        svg_bot(76, 76, -90, 14),
        axes(34, 114, 0, 22, MUTED, "w"),
        axes(76, 76, 90, 32, ORANGE, "b"),
        svg_line(92, 76, 160, 76, GREEN, 2.4, arrow=True),
        svg_txt(126, 62, "World +X", 10.0, GREEN, 700, "middle"),
        svg_box(184, 24, 146, 88, "Inverse yaw −90°", "Body (0, −0.05, 0) N", GREEN),
        svg_txt(257, 94, "Same physical push", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(134, "World +X becomes body −Y at 90° yaw", body)


def rotation_axes():
    specs = [("Roll (X)", BLUE, 28, 0), ("Pitch (Y)", GREEN, 18, -18), ("Yaw (Z)", ORANGE, 0, -24)]
    parts = []
    for i, (lab, col, dx, dy) in enumerate(specs):
        x = 8 + i * 110
        cx, cy = x + 52, 68
        parts.append(f'<rect x="{x}" y="12" width="104" height="106" rx="6" fill="{col}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>')
        parts.append(svg_txt(cx, 28, lab, 10.2, col, 700, "middle"))
        parts.append(svg_bot(cx, cy, 0, 12))
        parts.append(svg_line(cx - dx, cy - dy, cx + dx, cy + dy, col, 1.8, arrow=True))
    return svg_wrap(128, "A robot can turn about three different axes", "".join(parts))


def inertia_frame():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="118" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Before yaw", 10.2, "currentColor", 700, "middle"),
        f'<ellipse cx="86" cy="76" rx="34" ry="26" fill="none" stroke="{BLUE}" stroke-width="1.8"/>',
        svg_bot(86, 76, 0, 11),
        f'<rect x="176" y="14" width="156" height="118" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "After 90° yaw", 10.2, BLUE, 700, "middle"),
        f'<ellipse cx="254" cy="76" rx="26" ry="34" fill="none" stroke="{BLUE}" stroke-width="1.8"/>',
        svg_bot(254, 76, -90, 11),
    ])
    return svg_wrap(142, "Mass distribution stays fixed relative to body axes", body)


def angular_trap():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="120" rx="6" fill="{GREEN}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Correct: τ −Y", 10.0, GREEN, 700, "middle"),
        svg_bot(86, 74, -90, 12),
        svg_line(86, 60, 86, 40, GREEN, 2.0, arrow=True),
        svg_line(86, 88, 86, 112, BLUE, 2.0, arrow=True),
        svg_txt(106, 52, "ω +Y", 10.0, GREEN, 700),
        svg_txt(106, 108, "τ −Y", 10.0, BLUE, 700),
        f'<rect x="176" y="14" width="156" height="120" rx="6" fill="{RED}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Wrong: τ −X", 10.0, RED, 700, "middle"),
        svg_bot(254, 74, -90, 12),
        svg_line(254, 60, 254, 40, GREEN, 2.0, arrow=True),
        svg_line(240, 74, 206, 74, RED, 2.0, arrow=True),
        svg_txt(272, 52, "ω +Y", 10.0, GREEN, 700),
        svg_txt(214, 96, "τ −X", 10.0, RED, 700),
    ])
    return svg_wrap(144, "Brake the actual angular velocity axis", body)


def half_turn_axis():
    body = "".join([
        axes(88, 76, 0, 44, MUTED, ""),
        svg_line(46, 34, 130, 118, BLUE, 2.2),
        svg_line(46, 118, 130, 34, ORANGE, 1.8, arrow=True),
        svg_txt(88, 22, "Fixed: (1, −1, 0)", 10.0, BLUE, 700, "middle"),
        svg_txt(88, 134, "Reverses: (1, 1, 0)", 10.0, ORANGE, 600, "middle"),
        svg_box(188, 24, 142, 92, "180° half-turn", "+Z becomes −Z", BLUE),
        svg_txt(259, 98, "Apply twice → I", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(146, "The 180° rotation leaves one diagonal axis fixed", body)


def deck_clearance():
    body = "".join([
        f'<rect x="16" y="104" width="160" height="16" rx="2" fill="{SLATE}"/>',
        svg_txt(96, 116, "Station deck", 10.0, "#fff", 700, "middle"),
        f'<circle cx="96" cy="64" r="34" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="1.8"/>',
        svg_line(96, 98, 96, 104, RED, 2.6),
        svg_txt(144, 96, "4 mm gap", 10.0, RED, 700, "middle"),
        svg_box(190, 22, 140, 96, "Clearance", "0.104 − 0.100 = 4 mm", RED),
        svg_txt(260, 98, "3 s pulse = 46× gap", 10.0, "currentColor", 600, "middle"),
    ])
    return svg_wrap(134, "Only 4 mm of nominal skin-to-deck clearance", body)


def mesh_registration():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="114" rx="6" fill="{SLATE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Model coords", 10.2, "currentColor", 700, "middle"),
        f'<rect x="46" y="48" width="80" height="54" rx="3" fill="{BLUE}" fill-opacity="0.14" stroke="{BLUE}" stroke-width="1.2"/>',
        f'<circle cx="54" cy="56" r="4" fill="{ORANGE}"/><circle cx="118" cy="56" r="4" fill="{GREEN}"/><circle cx="54" cy="94" r="4" fill="{BLUE}"/>',
        f'<rect x="176" y="14" width="156" height="114" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Station coords", 10.2, BLUE, 700, "middle"),
        f'<g transform="translate(254 76) rotate(-25)"><rect x="-40" y="-27" width="80" height="54" rx="3" fill="{BLUE}" fill-opacity="0.14" stroke="{BLUE}" stroke-width="1.2"/>'
        f'<circle cx="-32" cy="-19" r="4" fill="{ORANGE}"/><circle cx="32" cy="-19" r="4" fill="{GREEN}"/><circle cx="-32" cy="19" r="4" fill="{BLUE}"/></g>',
    ])
    return svg_wrap(138, "Register model frames using corresponding markers", body)


def next_vector_math():
    body = "".join([
        f'<rect x="8" y="14" width="156" height="118" rx="6" fill="{ORANGE}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(86, 30, "Cross: r × F", 10.2, ORANGE, 700, "middle"),
        f'<circle cx="48" cy="86" r="4" fill="currentColor"/>',
        svg_line(48, 86, 118, 86, MUTED, 2.0, arrow=True),
        svg_line(118, 86, 118, 46, RED, 2.0, arrow=True),
        svg_txt(86, 114, "Torque", 10.0, ORANGE, 600, "middle"),
        f'<rect x="176" y="14" width="156" height="118" rx="6" fill="{GREEN}" fill-opacity="0.06" stroke="{MUTED}" stroke-width="1"/>',
        svg_txt(254, 30, "Dot: a · b", 10.2, GREEN, 700, "middle"),
        svg_line(204, 92, 304, 92, MUTED, 1.5, arrow=True),
        svg_line(204, 92, 268, 50, BLUE, 2.0, arrow=True),
        svg_line(204, 92, 268, 92, GREEN, 2.4, arrow=True),
        svg_txt(254, 114, "Projection", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(142, "Next: vector products explain torque and alignment", body)


SVG_GENS = {
    "forward-turn.svg": forward_turn,
    "coordinate-ruler.svg": coordinate_ruler,
    "point-vector.svg": point_vector,
    "world-frame.svg": world_frame,
    "body-frame.svg": body_frame,
    "one-arrow-two-rulers.svg": one_arrow_two_rulers,
    "ship-map.svg": ship_map,
    "projections.svg": projections,
    "forty-five.svg": forty_five,
    "inverse-push.svg": inverse_push,
    "rotation-axes.svg": rotation_axes,
    "inertia-frame.svg": inertia_frame,
    "angular-trap.svg": angular_trap,
    "half-turn-axis.svg": half_turn_axis,
    "deck-clearance.svg": deck_clearance,
    "mesh-registration.svg": mesh_registration,
    "next-vector-math.svg": next_vector_math,
}

HTML_CARDS = {
    "three-frames.svg": hb_chain("Three different coordinate systems", [
        ("Gazebo", ["Gravity log", "(gx, gy, gz)"], ORANGE),
        ("ISS / world", ["Station axes", "(−gy, −gx, −gz)"], GREEN),
        ("Robot / body", ["Camera & fans", "Attitude q"], BLUE),
    ], "Gazebo ↔ ISS is fixed; ISS ↔ body changes with attitude."),
    "half-angle.svg": hb_chain("Build a unit quaternion from axis and angle", [
        ("Axis", ["n = (0, 0, 1)"], BLUE),
        ("Half angle", ["θ = 90° → θ/2 = 45°"], ORANGE),
        ("Quaternion", ["[0, 0, .7071, .7071]"], GREEN),
    ], "Physical turn remains 90°, not 45°."),
    "quaternion-sandwich.svg": hb_chain("Quaternion rotation is a sandwich product", [
        ("q", ["Body → world"], BLUE),
        ("v", ["[vx, vy, vz, 0]"], GREEN),
        ("q*", ["Conjugate"], ORANGE),
    ], "Multiply q ⊗ v ⊗ q* in that order and keep the vector part."),
    "sandwich-worked.svg": hb_chain("The 90° quaternion multiplication, step by step", [
        ("Input v", ["[.05, 0, 0, 0]"], BLUE),
        ("q ⊗ v", ["[.05c, .05c, 0, 0]"], ORANGE),
        ("× q*", ["[0, .1c², 0, 0]"], ORANGE),
        ("World", ["[0, .05, 0] N"], GREEN),
    ], "c = √2/2. Scalar part returns to 0."),
    "conjugate-round-trip.svg": hb_chain("The conjugate returns the original vector", [
        ("Body", ["(.05, 0, 0) N"], BLUE),
        ("q → world", ["(0, .05, 0) N"], GREEN),
        ("q* → body", ["(.05, 0, 0) N"], BLUE),
    ], "For a unit quaternion, q ⊗ q* = identity."),
    "frame-cheatsheet.svg": hb_trio("Where do the most important quantities live?", [
        ("World / ISS", ["Position, checkpoints", "Linear velocity", "Gravity push"], GREEN),
        ("Robot body", ["Force and torque", "Fan VEC / POS / ARM", "Inertia tensor"], BLUE),
        ("Gazebo", ["Raw gravity log", "Fixed matrix M", "Not the robot frame"], ORANGE),
    ], "Attitude q is the body-to-world dictionary."),
    "axis-map.svg": hb_trio("Gazebo axes → station axes", [
        ("Gazebo +X", ["→ ISS −Y"], BLUE),
        ("Gazebo +Y", ["→ ISS −X"], GREEN),
        ("Gazebo +Z", ["→ ISS −Z"], ORANGE),
    ], "(gx, gy, gz) → (−gy, −gx, −gz); multiply by mass for force."),
    "rotation-reflection.svg": hb_chain("Why swap plus negate is a proper rotation", [
        ("Swap X, Y", ["det = −1"], ORANGE),
        ("Negate 3 axes", ["det = −1"], ORANGE),
        ("Combine", ["det = +1 (rotation)"], GREEN),
    ], "Determinants multiply: (−1)(−1) = +1."),
    "gravity-examples.svg": hb_quad("Four gravity readings, four mapped forces", [
        ("g = (+.0441, 0, 0)", ["F = (0, −.142, 0) N", "ISS −Y"], ORANGE),
        ("g = (0, −.0408, 0)", ["F = (+.131, 0, 0) N", "ISS +X"], GREEN),
        ("g = (0, 0, +.0408)", ["F = (0, 0, −.131) N", "ISS −Z (deck push)"], RED),
        ("g = (0, 0, −.04)", ["F = (0, 0, +.129) N", "ISS +Z (upward)"], BLUE),
    ], "Mass 3.216 kg; scale 1."),
    "capacity-compare.svg": hb_bars("Disturbance vs opposing axis capacity", [
        ("ISS −Y pulse", 0.1418, "0.142 N (cap 0.100 N)", RED),
        ("ISS +X pulse", 0.1312, "0.131 N (cap 0.181 N)", GREEN),
        ("ISS −Z pulse", 0.1312, "0.131 N (cap 0.122 N)", RED),
        ("ISS +Z pulse", 0.1286, "0.129 N (cap 0.122 N)", RED),
    ], 0.181, "Aligned body/world axes only."),
    "log-blindness.svg": hb_pair("An X-only investigation can miss a Z pulse",
        ("Incomplete view", ["gx = 0.0000", "Conclusion: 'no disturbance'"], RED),
        ("Full 3-axis view", ["gx = 0.0000, gy = 0.0000", "gz = +0.0408"], GREEN),
        "Always inspect all three axes."),
    "w10-forensics.svg": hb_chain("How W10 found the missed axis", [
        ("Observe", ["Sinks & spins"], RED),
        ("Convert", ["Body → world"], BLUE),
        ("Inspect", ["All 3 axes"], ORANGE),
        ("Replay", ["Web vs offline"], GREEN),
    ], "Convert to one frame before comparing."),
    "spin-torque.svg": hb_bars("Torque scale in the spin-up illustration", [
        ("Fan Z torque cap", 8.19, "8.19 mN·m", BLUE),
        ("0.5 s spin-up", 19.5, "19.5 mN·m", ORANGE),
    ], 19.5, "I = 0.013 kg·m², Δω = 0.75 rad/s, Δt = 0.5 s."),
    "w10-replay.svg": hb_pair("Reported web and offline comparison",
        ("Web comparison", ["Displacement: ≈ 0.13 m", "Attitude change: ≈ 60°"], BLUE),
        ("Offline replay", ["Displacement: ≈ 0.13 m", "Attitude change: ≈ 61°"], GREEN),
        "Reported source figures."),
    "wrench-boundaries.svg": hb_chain("One wrench crosses multiple frame boundaries", [
        ("World PD", ["a_cmd"], GREEN),
        ("World F", ["m × a_cmd"], GREEN),
        ("Body F", ["q* → fans"], BLUE),
        ("Sim step", ["q → world"], GREEN),
    ], "Target frame_id = iss_body; wrench frame_id = body."),
    "reference-rate.svg": hb_chain("Reference body and current body can differ", [
        ("Ref. body", ["wr = (.2,0,0)"], BLUE),
        ("World", ["(0, .2, 0)"], GREEN),
        ("Cur. body", ["(0, .2, 0)"], ORANGE),
    ], "Convert through world to compare angular velocities."),
    "frame-rules.svg": hb_quad("Four checks before combining any vectors", [
        ("1. Label frame", ["world, body, or Gazebo"], BLUE),
        ("2. Convert", ["q / q* or fixed M"], GREEN),
        ("3. Sanity check", ["90° turn, magnitude, round trip"], ORANGE),
        ("4. All 3 axes", ["Sync attitude & logs"], RED),
    ], "Never add vectors from different coordinate systems."),
    "mental-model.svg": hb_trio("The station decides where; the body decides how", [
        ("World", ["Checkpoints & path", "Linear motion", "PD reference"], GREEN),
        ("Body", ["Fan allocation", "Torque & spin", "Inertia tensor"], BLUE),
        ("Gazebo", ["Gravity reading", "M: swap + negate", "Convert to world"], ORANGE),
    ], "q and q* link world and body."),
}

if __name__ == "__main__":
    apply_upgrades(MD, IMG, "m22", SVG_GENS, HTML_CARDS, [])
