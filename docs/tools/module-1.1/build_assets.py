#!/usr/bin/env python3
"""Deterministic SVG asset generator for Module 1.1 — What is Kibo-RPC?

Generates 8 compact 340-wide adaptive (light/dark via currentColor) SVGs
into docs/source/_static/images/module-1.1/ and validates every output.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parents[2] / "source/_static/images/module-1.1"
STYLE = "<style>:root{color:#28313b}@media(prefers-color-scheme:dark){:root{color:#e6e8ed}}</style>"

BLUE = "#2563eb"
GREEN = "#16a34a"
ORANGE = "#d97706"
RED = "#dc2626"
SLATE = "#64748b"
MUTED = "#9ca3af"


def svg_wrap(height: int, title: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 {height}" role="img">'
        f"<title>{title}</title>{STYLE}{body}</svg>\n"
    )


def checkpoint_geometry() -> str:
    body = "".join([
        # Kibo wall on right
        f'<rect x="292" y="18" width="14" height="130" rx="2" fill="{MUTED}" opacity="0.35"/>',
        f'<line x1="292" y1="18" x2="292" y2="148" stroke="currentColor" stroke-width="1.6"/>',
        # AR marker square on wall
        f'<rect x="285" y="64" width="9" height="36" rx="1.5" fill="currentColor"/>',
        f'<rect x="287" y="70" width="5" height="24" fill="#fff" opacity="0.85"/>',
        f'<text x="300" y="160" text-anchor="middle" font-size="10" fill="currentColor">Wall</text>',
        f'<text x="278" y="42" text-anchor="end" font-size="10" font-weight="600" fill="currentColor">AR marker</text>',
        f'<line x1="262" y1="46" x2="285" y2="68" stroke="currentColor" stroke-width="0.9" opacity="0.7"/>',
        # Camera FOV cone aimed at marker
        f'<polygon points="145,82 285,62 285,102" fill="{BLUE}" opacity="0.14"/>',
        f'<line x1="145" y1="82" x2="285" y2="62" stroke="{BLUE}" stroke-width="1" stroke-dasharray="3,3" opacity="0.75"/>',
        f'<line x1="145" y1="82" x2="285" y2="102" stroke="{BLUE}" stroke-width="1" stroke-dasharray="3,3" opacity="0.75"/>',
        # Centering angle note
        f'<path d="M196 74.5 A52 52 0 0 1 196 89.5" fill="none" stroke="{GREEN}" stroke-width="1.5"/>',
        f'<text x="215" y="114" text-anchor="middle" font-size="10" fill="{GREEN}">aim ≤ 10°</text>',
        # Lv3 target zone (green dashed circle)
        f'<circle cx="130" cy="82" r="32" fill="{GREEN}" fill-opacity="0.10" stroke="{GREEN}" stroke-width="1.6" stroke-dasharray="4,3"/>',
        f'<text x="130" y="39" text-anchor="middle" font-size="10" font-weight="600" fill="{GREEN}">Lv3: ≤ 10 cm</text>',
        # Robot body (blue ball)
        f'<circle cx="122" cy="82" r="20" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="2"/>',
        f'<rect x="137" y="75" width="7" height="14" rx="1.5" fill="{BLUE}"/>',
        f'<circle cx="122" cy="82" r="2.5" fill="{BLUE}"/>',
        f'<text x="72" y="128" text-anchor="middle" font-size="10.5" font-weight="600" fill="{BLUE}">Int-Ball2</text>',
        f'<text x="72" y="142" text-anchor="middle" font-size="10" fill="currentColor">(20 cm ball)</text>',
        # 0.5 m standoff dimension arrow
        f'<line x1="130" y1="134" x2="290" y2="134" stroke="currentColor" stroke-width="1.2"/>',
        f'<path d="M135 130 L129 134 L135 138 M285 130 L291 134 L285 138" fill="none" stroke="currentColor" stroke-width="1.2"/>',
        f'<text x="210" y="150" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">0.5 m standoff</text>',
    ])
    return svg_wrap(170, "Int-Ball2 hovering 0.5 m from an AR wall marker inside the Lv3 checkpoint zone", body)


def safe_area() -> str:
    # Map x in [0.2, 7.0] -> [44, 322]; z in [0.0, 1.68] -> [136, 36]
    def px(x: float) -> float:
        return 44.0 + ((x - 0.2) / 6.8) * 278.0

    def pz(z: float) -> float:
        return 136.0 - (z / 1.68) * 100.0

    # Illustrative checkpoints inside safe corridor
    cps = [(2.1, 0.95, "CP"), (3.9, 1.25, "CP"), (5.4, 0.65, "CP")]
    cp_svg = "".join(
        f'<circle cx="{px(x):.1f}" cy="{pz(z):.1f}" r="5.5" fill="{BLUE}"/>'
        f'<text x="{px(x):.1f}" y="{pz(z) - 10:.1f}" text-anchor="middle" font-size="10" fill="{BLUE}">{lbl}</text>'
        for x, z, lbl in cps
    )
    gx, gz = px(6.55), pz(0.21)
    dx, dz = px(0.2), pz(0.0)
    body = "".join([
        # Header
        '<text x="183" y="18" text-anchor="middle" font-size="11" font-weight="600" fill="currentColor">Kibo safe corridor (side view, illustrative)</text>',
        # Corridor dashed box
        f'<rect x="{px(0.2):.1f}" y="{pz(1.68):.1f}" width="{px(7.0)-px(0.2):.1f}" height="{pz(0.0)-pz(1.68):.1f}" '
        f'fill="{BLUE}" fill-opacity="0.05" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="5,3"/>',
        # Axes
        f'<line x1="44" y1="136" x2="322" y2="136" stroke="currentColor" stroke-width="1.3"/>',
        f'<line x1="44" y1="36" x2="44" y2="136" stroke="currentColor" stroke-width="1.3"/>',
        # Axis ticks
        '<text x="44" y="150" text-anchor="middle" font-size="10" fill="currentColor">0.2</text>',
        f'<text x="{px(3.6):.1f}" y="150" text-anchor="middle" font-size="10" fill="currentColor">3.6</text>',
        '<text x="322" y="150" text-anchor="middle" font-size="10" fill="currentColor">7.0</text>',
        '<text x="183" y="167" text-anchor="middle" font-size="10" fill="currentColor">x position along corridor (m)</text>',
        '<text x="38" y="139" text-anchor="end" font-size="10" fill="currentColor">0.0</text>',
        '<text x="38" y="40" text-anchor="end" font-size="10" fill="currentColor">1.7</text>',
        '<text x="13" y="86" transform="rotate(-90 13 86)" text-anchor="middle" font-size="10" fill="currentColor">z (m)</text>',
        # Width note inside top
        f'<text x="183" y="50" text-anchor="middle" font-size="10" fill="currentColor" opacity="0.72">~7.0 m × 1.6 m × 1.7 m (y: −0.8 to 0.85 m)</text>',
        # Dock
        f'<rect x="{dx - 4:.1f}" y="{dz - 14:.1f}" width="12" height="14" rx="2" fill="{SLATE}"/>',
        f'<text x="{dx + 14:.1f}" y="{dz - 5:.1f}" text-anchor="start" font-size="10" font-weight="600" fill="currentColor">Dock</text>',
        # Checkpoints
        cp_svg,
        # Goal near deck with clearance warning
        f'<circle cx="{gx:.1f}" cy="{gz:.1f}" r="6.5" fill="{GREEN}"/>',
        f'<text x="{gx - 8:.1f}" y="{gz - 12:.1f}" text-anchor="end" font-size="10" font-weight="600" fill="{GREEN}">Goal</text>',
        f'<line x1="{gx:.1f}" y1="{gz + 6.5:.1f}" x2="{gx:.1f}" y2="136" stroke="{RED}" stroke-width="2"/>',
        f'<text x="{gx - 10:.1f}" y="128" text-anchor="end" font-size="10" font-weight="600" fill="{RED}">~11 cm to deck</text>',
    ])
    return svg_wrap(180, "Safe-area corridor side view showing dock, illustrative checkpoints, and goal deck clearance", body)


def robot_specifications() -> str:
    # Horizontal bars on 0..0.20 N scale -> x in [12, 316] (width 304)
    rows = [
        ("Nose push (±x) — 0.181 N (0.056 m/s²)", 0.181, BLUE),
        ("Web gravity pulse — 0.140 N (shove)", 0.140, RED),
        ("Weakest diagonal — 0.071 N (0.022 m/s²)", 0.071, ORANGE),
        ("One fan max — 0.060 N (~6 g weight)", 0.060, SLATE),
    ]
    parts = [
        '<text x="12" y="18" font-size="11" font-weight="600" fill="currentColor">Force scale (N) — why small pulses matter</text>',
    ]
    x0, wmax, scale = 12.0, 304.0, 0.20
    # Grid ticks
    for val in [0.0, 0.05, 0.10, 0.15, 0.20]:
        xx = x0 + (val / scale) * wmax
        parts.append(f'<line x1="{xx:.1f}" y1="28" x2="{xx:.1f}" y2="156" stroke="{MUTED}" opacity="0.28"/>')
        parts.append(f'<text x="{xx:.1f}" y="170" text-anchor="middle" font-size="10" fill="currentColor">{val:.2f}</text>')
    y = 34
    for label, val, col in rows:
        bw = (val / scale) * wmax
        parts.append(f'<text x="12" y="{y + 10}" font-size="10" fill="currentColor">{label}</text>')
        parts.append(f'<rect x="{x0:.1f}" y="{y + 14}" width="{wmax:.1f}" height="12" rx="3" fill="{MUTED}" opacity="0.18"/>')
        parts.append(f'<rect x="{x0:.1f}" y="{y + 14}" width="{bw:.1f}" height="12" rx="3" fill="{col}"/>')
        y += 31
    return svg_wrap(180, "Comparison of Int-Ball2 thrust magnitudes against a 0.14 N web gravity pulse", "".join(parts))


def score_versus_time() -> str:
    x0, x1 = 42.0, 324.0
    y_top, y_bot = 42.0, 176.0

    def sx(t: float) -> float:
        return x0 + (t / 300.0) * (x1 - x0)

    def sy(score: float) -> float:
        return y_bot - (score / 300.0) * (y_bot - y_top)

    parts = []
    for lx, tx, col, label in [
        (16, 32, BLUE, "Normal (8)"),
        (106, 122, ORANGE, "Hard (10)"),
        (190, 206, GREEN, "Very hard (12)"),
    ]:
        parts.append(f'<path d="M{lx} 16 h12" stroke="{col}" stroke-width="2.5" stroke-linecap="round"/>')
        parts.append(f'<text x="{tx}" y="19.5" font-size="10" fill="currentColor">{label}</text>')

    for val in [0, 60, 120, 180, 240, 300]:
        yy = sy(val)
        parts.append(f'<path d="M{x0:.1f} {yy:.1f} H{x1:.1f}" stroke="{MUTED}" opacity=".28"/>')
        parts.append(f'<text x="36" y="{yy + 3.5:.1f}" text-anchor="end" font-size="10" fill="currentColor">{val}</text>')

    times = [0, 60, 120, 180, 240, 300]
    for t in times:
        parts.append(f'<text x="{sx(t):.1f}" y="191" text-anchor="middle" font-size="10" fill="currentColor">{t}</text>')

    parts.append(f'<path d="M{x0:.1f} {y_top:.1f} V{y_bot:.1f} H{x1:.1f}" stroke="currentColor" stroke-width="1.2" fill="none"/>')
    parts.append('<text x="183" y="210" text-anchor="middle" font-size="10.5" fill="currentColor">Mission duration (s)</text>')
    parts.append('<text x="12" y="109" transform="rotate(-90 12 109)" text-anchor="middle" font-size="10.5" fill="currentColor">Score (pt)</text>')

    for col, vals in [
        (BLUE, [220, 198, 176, 154, 132, 110]),
        (ORANGE, [260, 234, 208, 182, 156, 130]),
        (GREEN, [300, 270, 240, 210, 180, 150]),
    ]:
        pts = " ".join(f"{sx(t):.1f},{sy(v):.1f}" for t, v in zip(times, vals))
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.4"/>')
        for t, v in zip(times, vals):
            parts.append(f'<circle cx="{sx(t):.1f}" cy="{sy(v):.1f}" r="2.8" fill="{col}"><title>{t} s: {v} points</title></circle>')

    return svg_wrap(220, "Score curves for perfect Normal, Hard, and Very hard runs from 0 to 300 seconds", "".join(parts))


def w12_time_budget() -> str:
    rows = [
        ("Normal (8/8 Lv3)", 158.16, "158.2 s · 53% · 162.0 pt", BLUE),
        ("Hard (10/10 Lv3)", 200.81, "200.8 s · 67% · 173.0 pt", ORANGE),
        ("Very hard (12/12 Lv3)", 223.72, "223.7 s · 75% · 188.1 pt", GREEN),
    ]
    x0, wmax = 14.0, 298.0
    parts = [
        '<text x="14" y="18" font-size="11" font-weight="600" fill="currentColor">W12 (v2.6) time used out of 300 s budget</text>',
        f'<line x1="{x0 + wmax:.1f}" y1="28" x2="{x0 + wmax:.1f}" y2="140" stroke="{RED}" stroke-width="1.4" stroke-dasharray="4,3"/>',
        f'<text x="{x0 + wmax:.1f}" y="155" text-anchor="end" font-size="10" font-weight="600" fill="{RED}">300 s limit</text>',
        '<text x="14" y="155" font-size="10" fill="currentColor">0 s</text>',
    ]
    y = 32
    for label, sec, summary, col in rows:
        bw = (sec / 300.0) * wmax
        parts.append(f'<text x="14" y="{y + 10}" font-size="10" font-weight="600" fill="currentColor">{label}</text>')
        parts.append(f'<text x="306" y="{y + 10}" text-anchor="end" font-size="10" fill="currentColor">{summary}</text>')
        parts.append(f'<rect x="{x0:.1f}" y="{y + 15}" width="{wmax:.1f}" height="14" rx="3" fill="{MUTED}" opacity="0.18"/>')
        parts.append(f'<rect x="{x0:.1f}" y="{y + 15}" width="{bw:.1f}" height="14" rx="3" fill="{col}"/>')
        y += 36
    return svg_wrap(165, "W12 v2.6 elapsed times compared against the 300-second mission limit", "".join(parts))


def competition_funnel() -> str:
    stages = [
        (24, 292, BLUE, "1. Local Gazebo", "Free, unlimited homework"),
        (44, 252, ORANGE, "2. JAXA Web Sim", "~120 tickets/mo, noisy pulses"),
        (64, 212, RED, "3. Preliminary Round", "10 official ranking runs"),
        (84, 172, GREEN, "4. ISS Final", "Real Int-Ball2 (conditional)"),
    ]
    parts = [
        '<text x="170" y="17" text-anchor="middle" font-size="11" font-weight="600" fill="currentColor">The four-stage competition funnel</text>',
    ]
    y = 26
    for i, (x, w, col, title, sub) in enumerate(stages):
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="6" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-width="1.4"/>'
        )
        parts.append(
            f'<text x="170" y="{y + 14}" text-anchor="middle" font-size="10.5" font-weight="600" fill="{col}">{title}</text>'
        )
        parts.append(
            f'<text x="170" y="{y + 27}" text-anchor="middle" font-size="10" fill="currentColor">{sub}</text>'
        )
        if i < len(stages) - 1:
            parts.append(f'<line x1="170" y1="{y + 34}" x2="170" y2="{y + 42}" stroke="currentColor" stroke-width="1.3"/>')
            parts.append(f'<path d="M166 {y + 38} L170 {y + 43} L174 {y + 38}" fill="none" stroke="currentColor" stroke-width="1.3"/>')
        y += 43
    return svg_wrap(200, "Four-stage competition funnel from local Gazebo to conditional ISS final", "".join(parts))


def ros_interfaces() -> str:
    body = "".join([
        # Judge box (top center)
        f'<rect x="92" y="10" width="156" height="42" rx="6" fill="{ORANGE}" fill-opacity="0.12" stroke="{ORANGE}" stroke-width="1.4"/>',
        f'<text x="170" y="27" text-anchor="middle" font-size="10.5" font-weight="600" fill="{ORANGE}">Judge (referee)</text>',
        '<text x="170" y="42" text-anchor="middle" font-size="10" fill="currentColor">/mission/* · /event/*</text>',
        # Arrow Judge <-> krpc_user
        f'<line x1="170" y1="52" x2="170" y2="82" stroke="currentColor" stroke-width="1.3"/>',
        '<path d="M166 57 L170 52 L174 57 M166 77 L170 82 L174 77" fill="none" stroke="currentColor" stroke-width="1.2"/>',
        # Center node: krpc_user
        f'<rect x="122" y="82" width="96" height="48" rx="8" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="1.8"/>',
        f'<text x="170" y="103" text-anchor="middle" font-size="11" font-weight="700" fill="{BLUE}">krpc_user</text>',
        '<text x="170" y="118" text-anchor="middle" font-size="10" fill="currentColor">our node</text>',
        # Left box: Eyes (navigation)
        f'<rect x="8" y="82" width="94" height="48" rx="6" fill="{SLATE}" fill-opacity="0.12" stroke="{SLATE}" stroke-width="1.3"/>',
        '<text x="55" y="100" text-anchor="middle" font-size="10" font-weight="600" fill="currentColor">Eyes (nav)</text>',
        '<text x="55" y="114" text-anchor="middle" font-size="10" fill="currentColor">0.1 s delay</text>',
        # Arrow Eyes -> krpc_user
        f'<line x1="102" y1="106" x2="121" y2="106" stroke="currentColor" stroke-width="1.3"/>',
        '<path d="M116 102 L122 106 L116 110" fill="none" stroke="currentColor" stroke-width="1.2"/>',
        '<text x="170" y="148" text-anchor="middle" font-size="10" fill="currentColor">Two alternative hands (choose one path):</text>',
        # Bottom left: Hand #1
        f'<rect x="10" y="156" width="148" height="42" rx="6" fill="{SLATE}" fill-opacity="0.10" stroke="{SLATE}" stroke-width="1.3"/>',
        '<text x="84" y="173" text-anchor="middle" font-size="10" font-weight="600" fill="currentColor">Hand #1 · /ctl/command</text>',
        '<text x="84" y="188" text-anchor="middle" font-size="10" fill="currentColor">JAXA autopilot (Phase 1)</text>',
        # Bottom right: Hand #2
        f'<rect x="182" y="156" width="148" height="42" rx="6" fill="{GREEN}" fill-opacity="0.12" stroke="{GREEN}" stroke-width="1.4"/>',
        f'<text x="256" y="173" text-anchor="middle" font-size="10" font-weight="600" fill="{GREEN}">Hand #2 · /ctl/wrench</text>',
        '<text x="256" y="188" text-anchor="middle" font-size="10" fill="currentColor">Direct 8 fans (Phase 2)</text>',
        # Arrows krpc_user -> Hands
        '<line x1="145" y1="130" x2="95" y2="155" stroke="currentColor" stroke-width="1.2" opacity="0.75"/>',
        '<line x1="195" y1="130" x2="245" y2="155" stroke="currentColor" stroke-width="1.2" opacity="0.75"/>',
    ])
    return svg_wrap(206, "ROS interfaces connecting krpc_user to the judge, navigation topic, and two control paths", body)


def score_evolution() -> str:
    rows = [
        ("E1 baseline (2/8, local*)", 25.6, "~25.6 pt", RED),
        ("W0 other team (8/8, 262 s)", 123.8, "~123.8 pt", ORANGE),
        ("W2-N our v1.5 (8/8, 256 s)", 126.1, "126.1 pt", BLUE),
        ("W12-N our v2.6 (8/8, 158 s)", 162.0, "162.0 pt", GREEN),
    ]
    x0, wmax, scale = 14.0, 304.0, 180.0
    parts = [
        '<text x="14" y="18" font-size="11" font-weight="600" fill="currentColor">Normal-course score evolution (0–180 pt)</text>',
    ]
    for val in [0, 60, 120, 180]:
        xx = x0 + (val / scale) * wmax
        parts.append(f'<line x1="{xx:.1f}" y1="28" x2="{xx:.1f}" y2="152" stroke="{MUTED}" opacity="0.28"/>')
        parts.append(f'<text x="{xx:.1f}" y="166" text-anchor="middle" font-size="10" fill="currentColor">{val}</text>')
    y = 32
    for label, pts, txt, col in rows:
        bw = (pts / scale) * wmax
        parts.append(f'<text x="14" y="{y + 10}" font-size="10" fill="currentColor">{label}</text>')
        parts.append(f'<text x="318" y="{y + 10}" text-anchor="end" font-size="10" font-weight="600" fill="{col}">{txt}</text>')
        parts.append(f'<rect x="{x0:.1f}" y="{y + 14}" width="{wmax:.1f}" height="11" rx="3" fill="{MUTED}" opacity="0.18"/>')
        parts.append(f'<rect x="{x0:.1f}" y="{y + 14}" width="{bw:.1f}" height="11" rx="3" fill="{col}"/>')
        y += 30
    return svg_wrap(174, "Historical Normal-course score evolution from E1 baseline to W12 v2.6", "".join(parts))


GENERATORS = {
    "checkpoint-geometry.svg": checkpoint_geometry,
    "safe-area.svg": safe_area,
    "robot-specifications.svg": robot_specifications,
    "score-versus-time.svg": score_versus_time,
    "w12-time-budget.svg": w12_time_budget,
    "competition-funnel.svg": competition_funnel,
    "ros-interfaces.svg": ros_interfaces,
    "score-evolution.svg": score_evolution,
}


def validate_svg(path: Path) -> None:
    tree = ET.parse(path)
    root = tree.getroot()
    titles = [c for c in list(root) if c.tag.endswith("title") and (c.text or "").strip()]
    assert titles, f"{path.name}: missing root <title>"
    vb = root.attrib["viewBox"].split()
    vb_w = float(vb[2])
    assert vb_w <= 340.0, f"{path.name}: viewBox width {vb_w} > 340"
    sizes = []
    for el in root.iter():
        if el.tag.endswith(("text", "tspan")) and "font-size" in el.attrib:
            sizes.append(float(re.match(r"[0-9.]+", el.attrib["font-size"]).group(0)))
    assert sizes and min(sizes) >= 10.0, f"{path.name}: min font-size {min(sizes) if sizes else None} < 10.0"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, fn in GENERATORS.items():
        out = OUT_DIR / name
        out.write_text(fn(), encoding="utf-8")
        validate_svg(out)
        print(f"OK {name} ({out.stat().st_size} bytes)")
    print(f"Generated and validated {len(GENERATORS)} SVGs in {OUT_DIR}")


if __name__ == "__main__":
    main()
