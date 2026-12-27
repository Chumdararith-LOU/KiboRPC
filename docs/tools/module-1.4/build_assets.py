#!/usr/bin/env python3
"""Deterministic 340-wide adaptive SVG generator for Module 1.4 — ROS in Plain English.

Generates 15 true geometric/timeline/sequence/architecture diagrams into
docs/source/_static/images/module-3.1/ and validates XML, root <title>,
viewBox width <= 340, and minimum <text> font-size >= 10.0.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parents[2] / "source/_static/images/module-3.1"
STYLE = "<style>:root{color:#28313b}@media(prefers-color-scheme:dark){:root{color:#e6e8ed}}</style>"

BLUE = "#2563eb"
GREEN = "#16a34a"
ORANGE = "#d97706"
RED = "#dc2626"
SLATE = "#64748b"
MUTED = "#9ca3af"


def defs_arrows() -> str:
    items = []
    for name, col in [("ab", BLUE), ("ag", GREEN), ("ao", ORANGE), ("ar", RED), ("am", MUTED), ("as", SLATE)]:
        items.append(
            f'<marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">'
            f'<path d="M0 1 L9 5 L0 9 Z" fill="{col}"/></marker>'
        )
    return "<defs>" + "".join(items) + "</defs>"


def wrap(h: int, title: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 {h}" role="img">'
        f"<title>{title}</title>{STYLE}{defs_arrows()}{body}</svg>\n"
    )


def box(x: float, y: float, w: float, h: float, title: str, sub: str = "", col: str = BLUE, sw: float = 1.4) -> str:
    cy = y + (h / 2 - 2 if sub else h / 2 + 3.5)
    out = (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" '
        f'fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-width="{sw}"/>'
        f'<text x="{x + w / 2:.1f}" y="{cy:.1f}" text-anchor="middle" font-size="10.2" font-weight="600" fill="{col}">{title}</text>'
    )
    if sub:
        out += f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + 12:.1f}" text-anchor="middle" font-size="10" fill="currentColor">{sub}</text>'
    return out


def ros_team() -> str:
    body = "".join([
        box(10, 14, 108, 44, "Navigation", "Estimate pose", GREEN),
        box(222, 14, 108, 44, "Fan ctrl", "Duty commands", BLUE),
        box(10, 126, 108, 44, "Mission", "Plan stops", BLUE),
        box(222, 126, 108, 44, "Judge", "Grade reports", GREEN),
        box(116, 70, 108, 44, "ROS graph", "Typed links", ORANGE),
        f'<path d="M100 58 L138 70" stroke="{GREEN}" stroke-width="1.4" marker-end="url(#ag)"/>',
        f'<path d="M100 126 L138 114" stroke="{BLUE}" stroke-width="1.4" marker-end="url(#ab)"/>',
        f'<path d="M202 70 L240 58" stroke="{BLUE}" stroke-width="1.4" marker-end="url(#ab)"/>',
        f'<path d="M202 114 L240 126" stroke="{GREEN}" stroke-width="1.4" marker-end="url(#ag)"/>',
    ])
    return wrap(184, "Separate programs cooperate through ROS", body)


def topic_broadcast() -> str:
    body = "".join([
        box(8, 52, 86, 46, "Publisher", "Radio", BLUE),
        box(122, 52, 92, 46, "Topic", "/gs/data", ORANGE),
        box(242, 16, 90, 44, "Sub A", "Connected", GREEN),
        box(242, 88, 90, 44, "Sub B", "Connected", GREEN),
        f'<path d="M94 75 L120 75" stroke="{BLUE}" stroke-width="1.8" marker-end="url(#ab)"/>',
        f'<path d="M214 68 L240 42" stroke="{GREEN}" stroke-width="1.5" marker-end="url(#ag)"/>',
        f'<path d="M214 82 L240 106" stroke="{GREEN}" stroke-width="1.5" marker-end="url(#ag)"/>',
    ])
    return wrap(148, "A connected subscriber gets new messages", body)


def event_vs_stream() -> str:
    dots = []
    for i in range(5):
        cx = 112 + i * 50
        fill = "none" if i == 2 else BLUE
        stroke = RED if i == 2 else BLUE
        dots.append(f'<circle cx="{cx}" cy="46" r="8" fill="{fill}" fill-opacity="0.2" stroke="{stroke}" stroke-width="1.8"/>')
        dots.append(f'<text x="{cx}" y="68" text-anchor="middle" font-size="10" fill="currentColor">{i}</text>')
    body = "".join([
        f'<text x="12" y="34" font-size="10.2" font-weight="600" fill="{BLUE}">Nav stream</text>',
        f'<text x="12" y="48" font-size="10" fill="currentColor">(repeating)</text>',
        f'<line x1="100" y1="46" x2="324" y2="46" stroke="{MUTED}" stroke-width="1.3"/>',
        *dots,
        f'<text x="212" y="29" text-anchor="middle" font-size="10" fill="{RED}">missed</text>',
        f'<line x1="12" y1="88" x2="328" y2="88" stroke="{MUTED}" opacity="0.35"/>',
        f'<text x="12" y="114" font-size="10.2" font-weight="600" fill="{RED}">Mission Start</text>',
        f'<text x="12" y="128" font-size="10" fill="currentColor">(one-shot)</text>',
        f'<line x1="100" y1="120" x2="324" y2="120" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="4,3"/>',
        f'<circle cx="112" cy="120" r="8" fill="none" stroke="{RED}" stroke-width="2"/>',
        f'<text x="112" y="143" text-anchor="middle" font-size="10" font-weight="600" fill="{RED}">lost</text>',
        f'<text x="228" y="112" text-anchor="middle" font-size="10.2" font-weight="600" fill="{RED}">No replacement event</text>',
    ])
    return wrap(160, "A lost sample is not the same as a lost event", body)


def service_flow() -> str:
    body = "".join([
        box(10, 34, 96, 54, "Client", "Ask once", BLUE),
        box(234, 34, 96, 54, "Server", "Build reply", GREEN),
        f'<path d="M106 48 L231 48" stroke="{BLUE}" stroke-width="1.7" marker-end="url(#ab)"/>',
        f'<text x="170" y="41" text-anchor="middle" font-size="10" font-weight="600" fill="{BLUE}">Request</text>',
        f'<path d="M234 74 L109 74" stroke="{GREEN}" stroke-width="1.7" marker-end="url(#ag)"/>',
        f'<text x="170" y="90" text-anchor="middle" font-size="10" font-weight="600" fill="{GREEN}">Reply</text>',
        '<text x="170" y="113" text-anchor="middle" font-size="10" fill="currentColor">Caller waits until reply arrives</text>',
    ])
    return wrap(126, "Service: request, wait, reply", body)


def action_five_topics() -> str:
    channels = [
        ("goal", BLUE, True),
        ("cancel", BLUE, True),
        ("status", GREEN, False),
        ("feedback", GREEN, False),
        ("result", GREEN, False),
    ]
    rows = []
    for i, (label, col, to_right) in enumerate(channels):
        y = 32 + i * 32
        mk = "ab" if col == BLUE else "ag"
        if to_right:
            rows.append(f'<path d="M98 {y} L240 {y}" stroke="{col}" stroke-width="1.6" marker-end="url(#{mk})"/>')
        else:
            rows.append(f'<path d="M242 {y} L100 {y}" stroke="{col}" stroke-width="1.6" marker-end="url(#{mk})"/>')
        rows.append(f'<text x="170" y="{y - 6}" text-anchor="middle" font-size="10" font-weight="600" fill="{col}">{label}</text>')
    body = "".join([
        box(10, 14, 88, 166, "Client", "Goal owner", BLUE),
        box(242, 14, 88, 166, "Server", "Execute", GREEN),
        *rows,
    ])
    return wrap(194, "Actionlib uses five named topic channels", body)


def overlap_timeline() -> str:
    ticks = "".join(
        f'<line x1="{16 + i * 6.16:.1f}" y1="106" x2="{16 + i * 6.16:.1f}" y2="132" stroke="{BLUE}" stroke-width="1.2"/>'
        for i in range(50)
    )
    body = "".join([
        f'<text x="14" y="24" font-size="10.2" font-weight="600" fill="{RED}">Service on control thread</text>',
        f'<rect x="14" y="32" width="312" height="28" rx="4" fill="{RED}" fill-opacity="0.16" stroke="{RED}" stroke-width="1.3"/>',
        f'<text x="170" y="50" text-anchor="middle" font-size="10" font-weight="600" fill="{RED}">Waiting — no fresh loop commands</text>',
        f'<text x="14" y="96" font-size="10.2" font-weight="600" fill="{GREEN}">Action + polling (50 ticks)</text>',
        f'<rect x="14" y="104" width="312" height="30" rx="4" fill="{GREEN}" fill-opacity="0.14" stroke="{GREEN}" stroke-width="1.3"/>',
        ticks,
        '<text x="14" y="152" font-size="10" fill="currentColor">0 s</text>',
        '<text x="326" y="152" text-anchor="end" font-size="10" fill="currentColor">1.0 s</text>',
        '<text x="170" y="166" text-anchor="middle" font-size="10" fill="currentColor">50 nominal control-loop opportunities</text>',
    ])
    return wrap(176, "One-second verdict: block or keep controlling", body)


def parameter_board() -> str:
    body = "".join([
        box(8, 36, 88, 50, "Our node", "set_param", BLUE),
        box(116, 30, 108, 62, "Parameter", "/ib2_user/ready", ORANGE),
        box(244, 36, 88, 50, "Platform", "get_param", GREEN),
        f'<path d="M96 61 L114 61" stroke="{BLUE}" stroke-width="1.6" marker-end="url(#ab)"/>',
        f'<path d="M224 61 L242 61" stroke="{GREEN}" stroke-width="1.6" marker-end="url(#ag)"/>',
        '<text x="170" y="114" text-anchor="middle" font-size="10" fill="currentColor">One current flag — not an event history</text>',
    ])
    return wrap(130, "Parameter server: one current value", body)


def master_direct() -> str:
    body = "".join([
        box(106, 12, 128, 44, "ROS Master", "Address directory", ORANGE),
        box(10, 102, 112, 46, "Publisher", "API node", BLUE),
        box(218, 102, 112, 46, "Subscriber", "Judge", GREEN),
        f'<path d="M68 102 L144 58" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#am)"/>',
        f'<path d="M272 102 L196 58" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#am)"/>',
        '<text x="82" y="75" font-size="10" fill="currentColor">register</text>',
        '<text x="220" y="75" font-size="10" fill="currentColor">discover</text>',
        f'<path d="M122 125 L215 125" stroke="{BLUE}" stroke-width="2" marker-end="url(#ab)"/>',
        f'<text x="170" y="117" text-anchor="middle" font-size="10" font-weight="600" fill="{BLUE}">TCPROS data</text>',
    ])
    return wrap(162, "Directory access and payload are different", body)


def connection_lifecycle() -> str:
    xs = [56, 170, 284]
    headers = [("Publisher", BLUE), ("Master", ORANGE), ("Subscriber", GREEN)]
    lines = [
        f'<line x1="{x}" y1="30" x2="{x}" y2="220" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="3,3"/>'
        for x in xs
    ]
    hd = [
        f'<text x="{x}" y="20" text-anchor="middle" font-size="10.2" font-weight="700" fill="{col}">{lbl}</text>'
        for (x, (lbl, col)) in zip(xs, headers)
    ]
    steps = [
        (56, 168, 52, "registerPublisher", BLUE, "ab", 1.4),
        (284, 172, 82, "registerSubscriber", GREEN, "ag", 1.4),
        (170, 282, 112, "Publisher URI(s)", ORANGE, "ao", 1.4),
        (284, 58, 144, "requestTopic", GREEN, "ag", 1.4),
        (56, 282, 174, "Negotiate &amp; headers", BLUE, "ab", 1.4),
        (56, 282, 206, "Direct message data", BLUE, "ab", 2.2),
    ]
    st = []
    for x1, x2, y, lbl, col, mk, sw in steps:
        st.append(f'<path d="M{x1} {y} L{x2} {y}" stroke="{col}" stroke-width="{sw}" marker-end="url(#{mk})"/>')
        st.append(f'<text x="{(x1 + x2) / 2:.1f}" y="{y - 6}" text-anchor="middle" font-size="10" fill="{col}">{lbl}</text>')
    return wrap(232, "TCPROS: registration, negotiation, data", "".join(hd + lines + st))


def e6_timeline() -> str:
    body = "".join([
        f'<line x1="68" y1="68" x2="272" y2="68" stroke="{MUTED}" stroke-width="1.8" stroke-dasharray="4,3"/>',
        f'<circle cx="68" cy="68" r="8" fill="#fff" stroke="{RED}" stroke-width="2.2"/>',
        f'<circle cx="272" cy="68" r="8" fill="{GREEN}" fill-opacity="0.25" stroke="{GREEN}" stroke-width="2.2"/>',
        f'<text x="68" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="{RED}">16:11:18.996</text>',
        f'<text x="68" y="49" text-anchor="middle" font-size="10" fill="currentColor">Start sent</text>',
        f'<text x="272" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="{GREEN}">16:11:22.656</text>',
        f'<text x="272" y="49" text-anchor="middle" font-size="10" fill="currentColor">Judge connects</text>',
        f'<path d="M78 90 L262 90" stroke="{RED}" stroke-width="1.6" marker-end="url(#ar)"/>',
        f'<text x="170" y="110" text-anchor="middle" font-size="10.5" font-weight="700" fill="{RED}">3.660 s gap — no replay</text>',
        '<text x="170" y="128" text-anchor="middle" font-size="10" fill="currentColor">From supplied E6 log timestamps</text>',
    ])
    return wrap(140, "E6: a 3.660-second connection gap", body)


def gate_decision() -> str:
    body = "".join([
        box(94, 8, 152, 38, "Judge registered?", "", ORANGE),
        f'<path d="M132 46 L86 70" stroke="{MUTED}" stroke-width="1.3" marker-end="url(#am)"/>',
        f'<path d="M208 46 L254 70" stroke="{MUTED}" stroke-width="1.3" marker-end="url(#am)"/>',
        f'<text x="94" y="60" font-size="10" font-weight="600" fill="{GREEN}">Yes</text>',
        f'<text x="234" y="60" font-size="10" font-weight="600" fill="{RED}">No</text>',
        box(10, 72, 150, 42, "45 s budget", "Wait for link", GREEN),
        box(180, 72, 150, 42, "5 s fallback", "No judge seen", ORANGE),
        f'<path d="M85 114 L132 132" stroke="{MUTED}" stroke-width="1.3" marker-end="url(#am)"/>',
        f'<path d="M255 114 L208 132" stroke="{MUTED}" stroke-width="1.3" marker-end="url(#am)"/>',
        box(86, 134, 168, 36, "Check live connection", "", BLUE),
        f'<path d="M132 170 L86 186" stroke="{GREEN}" stroke-width="1.4" marker-end="url(#ag)"/>',
        f'<path d="M208 170 L254 186" stroke="{RED}" stroke-width="1.4" marker-end="url(#ar)"/>',
        box(10, 188, 150, 38, "Connected → send", "Snapshot", GREEN),
        box(180, 188, 150, 38, "Deadline → warn", "Fallback", RED),
    ])
    return wrap(236, "Bound the wait, then report the outcome", body)


def latest_consumer() -> str:
    def tx(ms: float) -> float:
        return 84.0 + (ms / 50.0) * 240.0

    pub_a = "".join(f'<circle cx="{tx(m):.1f}" cy="34" r="5" fill="{BLUE}"/>' for m in [0, 20, 40])
    pub_b = "".join(f'<circle cx="{tx(m):.1f}" cy="66" r="4" fill="{ORANGE}"/>' for m in range(2, 50, 5))
    r1 = "".join(f'<circle cx="{tx(m):.1f}" cy="98" r="5.5" fill="{GREEN}"/>' for m in [1, 21, 41])
    r2 = "".join(f'<circle cx="{tx(m):.1f}" cy="130" r="5.5" fill="{RED}"/>' for m in [19, 39])
    ticks = "".join(
        f'<text x="{tx(m):.1f}" y="162" text-anchor="middle" font-size="10" fill="currentColor">{m}</text>'
        for m in [0, 10, 20, 30, 40, 50]
    )
    body = "".join([
        f'<text x="10" y="38" font-size="10" font-weight="600" fill="{BLUE}">Pub A (50 Hz)</text>',
        f'<text x="10" y="70" font-size="10" font-weight="600" fill="{ORANGE}">Pub B (200 Hz)</text>',
        f'<text x="10" y="102" font-size="10" font-weight="600" fill="{GREEN}">Read +1 ms</text>',
        f'<text x="10" y="134" font-size="10" font-weight="600" fill="{RED}">Read +19 ms</text>',
        pub_a, pub_b, r1, r2,
        f'<line x1="84" y1="146" x2="324" y2="146" stroke="{MUTED}" stroke-width="1.3"/>',
        ticks,
        '<text x="204" y="178" text-anchor="middle" font-size="10" fill="currentColor">Time (ms) — phase picks A or B</text>',
    ])
    return wrap(188, "Consumer phase can change which command is read", body)


def queue_one() -> str:
    gen = "".join(
        f'<rect x="{104 + i * 44}" y="20" width="36" height="28" rx="4" fill="{MUTED}" fill-opacity="0.22" stroke="{MUTED}" stroke-width="1.2"/>'
        f'<text x="{122 + i * 44}" y="38" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">{i + 1}</text>'
        for i in range(5)
    )
    cap3 = "".join(
        f'<rect x="{104 + (i + 2) * 44}" y="108" width="36" height="28" rx="4" fill="{GREEN}" fill-opacity="0.2" stroke="{GREEN}" stroke-width="1.3"/>'
        f'<text x="{122 + (i + 2) * 44}" y="126" text-anchor="middle" font-size="10.5" font-weight="700" fill="{GREEN}">{i + 3}</text>'
        for i in range(3)
    )
    body = "".join([
        '<text x="10" y="38" font-size="10.2" font-weight="600" fill="currentColor">Generated</text>',
        gen,
        f'<text x="10" y="82" font-size="10.2" font-weight="600" fill="{BLUE}">Queue = 1</text>',
        f'<rect x="280" y="64" width="36" height="28" rx="4" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="1.4"/>',
        f'<text x="298" y="82" text-anchor="middle" font-size="10.5" font-weight="700" fill="{BLUE}">5</text>',
        f'<text x="10" y="126" font-size="10.2" font-weight="600" fill="{GREEN}">Queue = 3</text>',
        cap3,
    ])
    return wrap(152, "Queue capacity changes which unsent items remain", body)


def two_clocks() -> str:
    body = "".join([
        '<text x="14" y="20" font-size="10.8" font-weight="600" fill="currentColor">100 simulated seconds at RTF 0.36</text>',
        f'<text x="14" y="45" font-size="10" font-weight="600" fill="{BLUE}">Simulated time</text>',
        f'<text x="326" y="45" text-anchor="end" font-size="10" font-weight="700" fill="{BLUE}">100 s</text>',
        f'<rect x="14" y="51" width="312" height="16" rx="3" fill="{MUTED}" opacity="0.18"/>',
        f'<rect x="14" y="51" width="112.3" height="16" rx="3" fill="{BLUE}"/>',
        f'<text x="14" y="92" font-size="10" font-weight="600" fill="{ORANGE}">Wall-clock time</text>',
        f'<text x="326" y="92" text-anchor="end" font-size="10" font-weight="700" fill="{ORANGE}">277.78 s</text>',
        f'<rect x="14" y="98" width="312" height="16" rx="3" fill="{MUTED}" opacity="0.18"/>',
        f'<rect x="14" y="98" width="312" height="16" rx="3" fill="{ORANGE}"/>',
        '<text x="170" y="133" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">Wall / ROS ≈ 2.78×</text>',
    ])
    return wrap(144, "100 simulated seconds at RTF 0.36", body)


def mission_graph() -> str:
    body = "".join([
        box(8, 12, 98, 40, "Start topic", "/ib2_user/start", GREEN),
        box(8, 62, 98, 40, "Nav topic", "pose + vel", GREEN),
        box(122, 30, 96, 52, "/krpc_user", "our node", BLUE, 1.8),
        f'<path d="M106 32 L120 46" stroke="{GREEN}" stroke-width="1.3" marker-end="url(#ag)"/>',
        f'<path d="M106 82 L120 68" stroke="{GREEN}" stroke-width="1.3" marker-end="url(#ag)"/>',
        # Right chain: fsm -> prop -> thr -> Gazebo
        box(234, 12, 96, 36, "fsm", "/ctl/wrench", BLUE),
        box(234, 62, 96, 36, "prop", "/ctl/duty", BLUE),
        box(234, 112, 96, 36, "thr", "fan thrust", BLUE),
        box(234, 162, 96, 36, "Gazebo", "physics", GREEN),
        f'<path d="M218 46 L232 30" stroke="{BLUE}" stroke-width="1.3" marker-end="url(#ab)"/>',
        f'<path d="M282 48 L282 60" stroke="{BLUE}" stroke-width="1.3" marker-end="url(#ab)"/>',
        f'<path d="M282 98 L282 110" stroke="{BLUE}" stroke-width="1.3" marker-end="url(#ab)"/>',
        f'<path d="M282 148 L282 160" stroke="{BLUE}" stroke-width="1.3" marker-end="url(#ab)"/>',
        # Left: ctl_only
        box(8, 128, 98, 46, "ctl_only", "/ctl/command", ORANGE),
        f'<path d="M134 82 L84 126" stroke="{ORANGE}" stroke-width="1.3" marker-end="url(#ao)"/>',
        f'<path d="M57 128 L120 76" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="3,3" marker-end="url(#am)"/>',
        # Center bottom: krpc_api_node -> /gs/data -> judge
        box(106, 152, 116, 46, "krpc_api_node", "services + action", BLUE),
        f'<path d="M170 82 L170 150" stroke="{BLUE}" stroke-width="1.4" marker-end="url(#ab)"/>',
        box(106, 232, 116, 44, "kibo_rpc_judge", "grades + clock", RED),
        f'<path d="M164 198 L164 230" stroke="{RED}" stroke-width="1.8" marker-end="url(#ar)"/>',
        f'<text x="172" y="218" font-size="10" font-weight="600" fill="{RED}">/gs/data (unlatched)</text>',
        '<text x="170" y="290" text-anchor="middle" font-size="10" fill="currentColor">High-level ROS interfaces (not literal rqt_graph)</text>',
    ])
    return wrap(300, "KiboRPC mission communication graph", body)


GENERATORS = {
    "ros-team.svg": ros_team,
    "topic-broadcast.svg": topic_broadcast,
    "event-vs-stream.svg": event_vs_stream,
    "service-flow.svg": service_flow,
    "action-five-topics.svg": action_five_topics,
    "overlap-timeline.svg": overlap_timeline,
    "parameter-board.svg": parameter_board,
    "master-direct.svg": master_direct,
    "connection-lifecycle.svg": connection_lifecycle,
    "e6-timeline.svg": e6_timeline,
    "gate-decision.svg": gate_decision,
    "latest-consumer.svg": latest_consumer,
    "queue-one.svg": queue_one,
    "two-clocks.svg": two_clocks,
    "mission-graph.svg": mission_graph,
}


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
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fname, fn in GENERATORS.items():
        p = OUT_DIR / fname
        p.write_text(fn(), encoding="utf-8")
        validate(p)
        print(f"OK {fname}")
    print(f"Generated and validated {len(GENERATORS)} SVGs in {OUT_DIR}")


if __name__ == "__main__":
    main()
