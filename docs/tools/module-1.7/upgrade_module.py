#!/usr/bin/env python3
"""Upgrade Module 1.7 (module-4.3 assets) to 340px SVGs + native .hb-* HTML cards."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hb_assets import (  # noqa: E402
    BLUE, GREEN, ORANGE, RED, SLATE, MUTED,
    hb_bars, hb_chain, hb_pair, hb_table, hb_trio,
    svg_box, svg_line, svg_plot, svg_timeaxis, svg_txt, svg_wrap,
    apply_upgrades,
)

DOCS = Path(__file__).resolve().parents[2]
MD = DOCS / "source/part-01-foundations/module-1.7.md"
IMG = DOCS / "source/_static/images/module-4.3"


def w1_timeline():
    return svg_timeaxis("W1: register, start signal, gate confirms", -3.0, 2.4, [(-2.4, "Judge reg.", BLUE), (0.0, "Start sig.", ORANGE), (1.8, "Gate ok", GREEN)])


def w2_timeline():
    body = "".join([
        svg_line(20, 72, 320, 72, MUTED, 1.5, dash=True),
        f'<rect x="44" y="58" width="166" height="28" rx="4" fill="{GREEN}" fill-opacity="0.20" stroke="{GREEN}" stroke-width="1.3"/>',
        svg_line(218, 36, 218, 108, ORANGE, 1.8),
        svg_line(282, 36, 282, 108, BLUE, 1.8),
        svg_txt(127, 48, "Reported link window", 10.0, GREEN, 700, "middle"),
        svg_txt(44, 102, "−7.5 s", 10.0, GREEN, 600, "start"),
        svg_txt(206, 102, "−0.5 s", 10.0, GREEN, 600, "end"),
        svg_txt(218, 26, "0 s", 10.0, ORANGE, 700, "middle"),
        svg_txt(282, 26, "+1.9–2.0 s", 10.0, BLUE, 700, "middle"),
        svg_txt(218, 122, "Signal", 10.0, ORANGE, 600, "middle"),
        svg_txt(282, 122, "Gate pass", 10.0, BLUE, 600, "middle"),
    ])
    return svg_wrap(136, "W2: judge may be ready long before the gate", body)


def five_participants():
    body = "".join([
        svg_box(106, 10, 128, 38, "ROS master", "Directory", BLUE),
        svg_box(8, 72, 98, 42, "User node", "/krpc_user", BLUE),
        svg_box(121, 72, 98, 42, "API node", "Event relay", ORANGE),
        svg_box(234, 72, 98, 42, "Judge", "Evaluator", GREEN),
        svg_box(110, 138, 120, 38, "Ctrl + physics", "Motion", BLUE),
        svg_line(138, 48, 66, 70, MUTED, 1.2, arrow=True),
        svg_line(170, 48, 170, 70, MUTED, 1.2, arrow=True),
        svg_line(202, 48, 274, 70, MUTED, 1.2, arrow=True),
        svg_line(106, 93, 119, 93, ORANGE, 1.5, arrow=True),
        svg_line(219, 93, 232, 93, GREEN, 1.5, arrow=True),
        svg_line(58, 114, 108, 152, BLUE, 1.4, arrow=True),
    ])
    return svg_wrap(188, "Five independent participants", body)


def mail_analogy():
    body = "".join([
        svg_box(8, 26, 98, 52, "Address book", "Registered", BLUE),
        svg_line(106, 52, 121, 52, MUTED, 1.5, arrow=True),
        svg_box(123, 26, 94, 52, "Route closed", "Not yet open", ORANGE),
        svg_line(217, 52, 232, 52, RED, 1.5, arrow=True, dash=True),
        svg_box(234, 26, 98, 52, "Mailbox", "No receipt", RED),
        svg_txt(170, 102, "One-shot event may not be replayed", 10.2, RED, 700, "middle"),
    ])
    return svg_wrap(118, "Address known does not mean invitation received", body)


def handshake_sequence():
    xs = [56, 170, 284]
    hd = [
        svg_txt(56, 18, "Judge (sub)", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 18, "Master", 10.0, BLUE, 700, "middle"),
        svg_txt(284, 18, "API (pub)", 10.0, ORANGE, 700, "middle"),
    ]
    lines = [svg_line(x, 26, x, 218, MUTED, 1.1, dash=True) for x in xs]
    steps = [
        (56, 168, 48, "registerSubscriber", GREEN),
        (170, 58, 78, "Publisher URI(s)", BLUE),
        (56, 282, 110, "requestTopic", GREEN),
        (284, 58, 140, "TCP endpoint", ORANGE),
        (56, 282, 172, "Connect + headers", GREEN),
        (284, 58, 204, "Mission Start", ORANGE),
    ]
    st = []
    for x1, x2, y, lbl, col in steps:
        st.append(svg_line(x1, y, x2, y, col, 1.8 if y == 204 else 1.4, arrow=True))
        st.append(svg_txt((x1 + x2) / 2, y - 6, lbl, 10.0, col, 600, "middle"))
    return svg_wrap(228, "Correct ROS 1 TCPROS connection direction", "".join(hd + lines + st))


def danger_window():
    body = "".join([
        svg_line(20, 62, 320, 62, MUTED, 1.4, dash=True),
        f'<rect x="44" y="42" width="184" height="40" rx="3" fill="{RED}" fill-opacity="0.18" stroke="{RED}" stroke-width="1.2"/>',
        f'<rect x="228" y="42" width="76" height="40" rx="3" fill="{GREEN}" fill-opacity="0.18" stroke="{GREEN}" stroke-width="1.2"/>',
        svg_txt(44, 30, "Registered", 10.0, BLUE, 700, "start"),
        svg_txt(228, 30, "Connected", 10.0, GREEN, 700, "middle"),
        svg_txt(136, 66, "Risk: send too early", 10.0, RED, 700, "middle"),
        svg_txt(266, 66, "Link up", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 106, "Do not infer readiness from directory listing", 10.0, "currentColor", 500, "middle"),
    ])
    return svg_wrap(120, "Registration may precede a usable connection", body)


def e6_timeline():
    return svg_timeaxis("E6: publication precedes connection", -0.4, 4.1, [(0.0, "Pub 16:11:18.996", RED), (3.66, "Link 16:11:22.656", GREEN)])


def e7_timeline():
    return svg_timeaxis("E7: connection observed before publication", -0.4, 5.8, [(0.0, "Link 16:35:42.705", GREEN), (5.339, "Pub 16:35:48.044", BLUE)])


def xmlrpc_endpoints():
    body = "".join([
        svg_box(8, 36, 104, 48, "Mission user", "Caller ID", BLUE),
        svg_box(196, 12, 134, 48, "ROS master", "Directory API", BLUE),
        svg_box(196, 84, 134, 48, "API publisher", "Node RPC API", GREEN),
        svg_line(112, 48, 194, 30, BLUE, 1.5, arrow=True),
        svg_txt(152, 26, "getSystemState", 10.0, BLUE, 600, "middle"),
        svg_line(112, 62, 194, 44, BLUE, 1.5, arrow=True),
        svg_txt(152, 66, "lookupNode", 10.0, BLUE, 600, "middle"),
        svg_line(60, 84, 60, 108, MUTED, 1.3),
        svg_line(60, 108, 194, 108, GREEN, 1.6, arrow=True),
        svg_txt(126, 124, "getBusInfo(uri)", 10.0, GREEN, 700, "middle"),
    ])
    return svg_wrap(142, "Two endpoints, three XML-RPC calls", body)


def adaptive_flow():
    body = "".join([
        svg_box(84, 8, 172, 34, "Poll evidence", "Check abort first", BLUE),
        svg_line(170, 42, 170, 56, MUTED, 1.3, arrow=True),
        svg_box(84, 58, 126, 34, "Ready?", "Link confirmed", GREEN),
        svg_line(210, 75, 232, 75, GREEN, 1.5, arrow=True),
        svg_box(234, 58, 96, 34, "Return ready", "", GREEN),
        svg_line(147, 92, 147, 108, MUTED, 1.3, arrow=True),
        svg_box(64, 110, 176, 36, "Choose limit", "Seen: 45s · else: 5s", ORANGE),
        svg_line(152, 146, 152, 162, MUTED, 1.3, arrow=True),
        svg_box(64, 164, 176, 36, "Elapsed ≥ limit?", "Yes: warn / return", RED),
        f'<path d="M64 182 L26 182 L26 25 L82 25" fill="none" stroke="{BLUE}" stroke-width="1.3" marker-end="url(#ab)"/>',
        svg_txt(30, 106, "No", 10.0, BLUE, 700, "start"),
    ])
    return svg_wrap(212, "Gate evaluates readiness before timeout", body)


def adaptive_deadline():
    X = lambda t: 44.0 + (t / 45.0) * 280.0
    body = "".join([
        svg_line(44, 118, 324, 118, MUTED, 1.3, arrow=True),
        svg_line(44, 24, 44, 118, MUTED, 1.3),
        f'<path d="M{X(0):.1f} 102 H{X(4):.1f} V34 H{X(45):.1f}" fill="none" stroke="{GREEN}" stroke-width="2.2"/>',
        svg_line(X(20), 118, X(20), 34, BLUE, 1.4, dash=True),
        f'<circle cx="{X(20):.1f}" cy="34" r="3.8" fill="{BLUE}"/>',
        svg_txt(X(20), 22, "Connect 20 s", 10.0, BLUE, 700, "middle"),
        svg_txt(38, 106, "5 s", 10.0, ORANGE, 700, "end"),
        svg_txt(38, 38, "45 s", 10.0, GREEN, 700, "end"),
        svg_txt(X(4), 134, "4 s", 10.0, ORANGE, 700, "middle"),
        svg_txt(X(20), 134, "20 s", 10.0, BLUE, 700, "middle"),
        svg_txt(X(45), 134, "45 s", 10.0, "currentColor", 500, "end"),
    ])
    return svg_wrap(146, "Registration at 4 s extends deadline to 45 s", body)


def probe_vs_gate():
    body = "".join([
        svg_line(18, 46, 152, 46, BLUE, 2.2, arrow=True),
        svg_txt(20, 32, "Launch · Probe polls", 10.0, BLUE, 700, "start"),
        svg_line(156, 16, 156, 108, ORANGE, 1.6, dash=True),
        svg_txt(156, 12, "Start sig.", 10.0, ORANGE, 700, "middle"),
        svg_line(158, 78, 322, 78, GREEN, 2.2, arrow=True),
        svg_txt(164, 66, "Prereqs + Gate polls", 10.0, GREEN, 700, "start"),
        svg_txt(80, 118, "− offsets", 10.0, BLUE, 600, "middle"),
        svg_txt(244, 118, "+ offsets", 10.0, GREEN, 600, "middle"),
    ])
    return svg_wrap(130, "Observer begins before the start signal", body)


def clock_compression():
    xs = [68, 144, 220, 296]
    parts = [
        svg_line(60, 36, 314, 36, MUTED, 1.3, arrow=True),
        svg_line(60, 98, 314, 98, MUTED, 1.3, arrow=True),
        svg_txt(12, 40, "Wall", 10.2, BLUE, 700),
        svg_txt(12, 102, "ROS", 10.2, ORANGE, 700),
    ]
    for i, x in enumerate(xs):
        parts.append(f'<circle cx="{x}" cy="36" r="4.5" fill="{BLUE}"/>')
        parts.append(svg_txt(x, 22, f"{i} s", 10.0, BLUE, 700, "middle"))
        parts.append(svg_line(x, 41, xs[0] if i < 3 else xs[3], 93, MUTED, 1.0, dash=True))
    parts.append(f'<circle cx="{xs[0]}" cy="98" r="5" fill="{ORANGE}"/>')
    parts.append(svg_txt(xs[0] + 10, 118, "t = 0 × 3", 10.0, ORANGE, 700, "start"))
    parts.append(f'<circle cx="{xs[3]}" cy="98" r="5" fill="{GREEN}"/>')
    parts.append(svg_txt(xs[3], 118, "Started", 10.0, GREEN, 700, "end"))
    return svg_wrap(132, "Before simulated clock arrives, wall time still advances", "".join(parts))


def rtf_graph():
    return svg_plot(
        "At RTF 0.36 the simulator advances slowly",
        [("RTF 1.0", [(0, 0), (125, 125)], MUTED), ("RTF 0.36", [(0, 0), (125, 45)], BLUE)],
        125, 125, [0, 25, 50, 75, 100, 125], [0, 25, 45, 75, 100, 125],
        "Wall time (s)", "Sim time (s)", markers=[(125, 45, GREEN)],
    )


def poll_quantization():
    body = "".join([
        svg_line(20, 66, 320, 66, MUTED, 1.4, dash=True),
        *[svg_line(40 + i * 65, 50, 40 + i * 65, 82, BLUE, 1.5) + svg_txt(40 + i * 65, 98, f"{i*0.2:.1f}s", 10.0, BLUE, 600, "middle") for i in range(5)],
        f'<circle cx="133" cy="66" r="4.8" fill="{ORANGE}"/>',
        svg_txt(133, 30, "Link 0.2875 s", 10.0, ORANGE, 700, "middle"),
        f'<circle cx="170" cy="66" r="4.8" fill="{GREEN}"/>',
        svg_txt(218, 46, "Seen next poll", 10.0, GREEN, 700, "middle"),
        svg_txt(170, 122, "Detection lag ≈ 0.1125 s", 10.2, "currentColor", 600, "middle"),
    ])
    return svg_wrap(134, "A transition between polls is seen later", body)


def clock_restart():
    body = "".join([
        f'<rect x="20" y="42" width="122" height="32" rx="4" fill="{ORANGE}" fill-opacity="0.18" stroke="{ORANGE}" stroke-width="1.3"/>',
        f'<rect x="142" y="42" width="178" height="32" rx="4" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="1.3"/>',
        svg_line(142, 22, 142, 92, GREEN, 1.8, dash=True),
        svg_txt(81, 62, "Prereqs / plan", 10.0, ORANGE, 700, "middle"),
        svg_txt(231, 62, "Measured mission", 10.0, BLUE, 700, "middle"),
        svg_txt(142, 16, "Start event", 10.0, GREEN, 700, "middle"),
        svg_txt(20, 96, "Signal", 10.0, ORANGE, 600, "start"),
        svg_txt(142, 108, "Local t0", 10.0, GREEN, 600, "middle"),
        svg_txt(320, 96, "Finish", 10.0, BLUE, 600, "end"),
    ])
    return svg_wrap(122, "Separate startup from the modeled mission clock", body)


def startup_order():
    body = "".join([
        svg_box(8, 10, 98, 38, "Start sig.", "Clock", BLUE),
        svg_line(106, 29, 119, 29, MUTED, 1.3, arrow=True),
        svg_box(121, 10, 98, 38, "Ctrl srv", "≤ 10 s", ORANGE),
        svg_line(219, 29, 232, 29, MUTED, 1.3, arrow=True),
        svg_box(234, 10, 98, 38, "Report srv", "≤ 10 s", ORANGE),
        svg_line(283, 48, 283, 66, MUTED, 1.3, arrow=True),
        svg_box(234, 68, 98, 38, "Get course", "Service", BLUE),
        svg_line(234, 87, 221, 87, MUTED, 1.3, arrow=True),
        svg_box(121, 68, 98, 38, "Judge gate", "45 / 5 s", GREEN),
        svg_line(121, 87, 108, 87, MUTED, 1.3, arrow=True),
        svg_box(8, 68, 98, 38, "Plan route", "t_start=0", BLUE),
        svg_line(57, 106, 57, 124, MUTED, 1.3, arrow=True),
        svg_box(8, 126, 98, 38, "Local t0", "Reset", BLUE),
        svg_line(106, 145, 119, 145, MUTED, 1.3, arrow=True),
        svg_box(121, 126, 98, 38, "Start srv", "Verify", GREEN),
        svg_line(219, 145, 232, 145, MUTED, 1.3, arrow=True),
        svg_box(234, 126, 98, 38, "Fly!", "Valid start", GREEN),
        svg_box(8, 178, 324, 28, "Probe runs concurrently from launch", "", BLUE),
    ])
    return svg_wrap(216, "Order the main flow; probe runs independently", body)


def critical_path():
    # Total 14 s across 308 px (22 px/s)
    segs = [(0, 4, BLUE, "Ctrl 4s"), (4, 4, ORANGE, "Rep 4s"), (8, 2, GREEN, "2s"), (10, 0.8, BLUE, ""), (10.8, 0.2, MUTED, ""), (11, 3, GREEN, "Srv 3s")]
    x0, k = 16.0, 22.0
    parts = [
        svg_box(16, 14, 308, 28, "Judge may connect independently", "", BLUE),
    ]
    for s, d, col, lbl in segs:
        parts.append(f'<rect x="{x0 + s*k:.1f}" y="58" width="{max(2.0, d*k - 1):.1f}" height="32" rx="3" fill="{col}"/>')
        if lbl:
            parts.append(svg_txt(x0 + (s + d/2)*k, 78, lbl, 10.0, "#fff", 700, "middle"))
    parts.append(svg_txt(170, 112, "Example serial total = 14 s (gate 0.8 s, plan 0.2 s)", 10.0, "currentColor", 600, "middle"))
    return svg_wrap(126, "Parallel readiness can overlap serial prerequisites", "".join(parts))


def latch_vs_event():
    body = "".join([
        # Unlatched row
        svg_box(8, 12, 96, 40, "Send t=0", "No sub", BLUE),
        svg_line(104, 32, 119, 32, MUTED, 1.3, arrow=True),
        svg_box(121, 12, 98, 40, "Unlatched", "Not kept", RED),
        svg_line(219, 32, 234, 32, RED, 1.3, arrow=True),
        svg_box(236, 12, 96, 40, "Link t=2", "Missed!", RED),
        # Latched row
        svg_box(8, 72, 96, 40, "Send t=0", "No sub", BLUE),
        svg_line(104, 92, 119, 92, MUTED, 1.3, arrow=True),
        svg_box(121, 72, 98, 40, "Latched", "Keeps last", GREEN),
        svg_line(219, 92, 234, 92, GREEN, 1.3, arrow=True),
        svg_box(236, 72, 96, 40, "Link t=2", "Replayed", GREEN),
    ])
    return svg_wrap(124, "Replay semantics can change the toy result", body)


def next_profile():
    return svg_plot(
        "Next: accelerate, coast, brake",
        [("Trapezoid", [(0, 0), (1.0, 1.0), (2.6, 1.0), (3.6, 0)], BLUE), ("Triangular", [(0, 0), (1.8, 0.72), (3.6, 0)], ORANGE)],
        3.6, 1.15, [0, 1.0, 2.6, 3.6], [0, 0.5, 1.0],
        "Time", "Speed (norm.)",
    )


SVG_GENS = {
    "w1-timeline.svg": w1_timeline,
    "w2-timeline.svg": w2_timeline,
    "five-participants.svg": five_participants,
    "mail-analogy.svg": mail_analogy,
    "handshake-sequence.svg": handshake_sequence,
    "danger-window.svg": danger_window,
    "e6-timeline.svg": e6_timeline,
    "e7-timeline.svg": e7_timeline,
    "xmlrpc-endpoints.svg": xmlrpc_endpoints,
    "adaptive-flow.svg": adaptive_flow,
    "adaptive-deadline.svg": adaptive_deadline,
    "probe-vs-gate.svg": probe_vs_gate,
    "clock-compression.svg": clock_compression,
    "rtf-graph.svg": rtf_graph,
    "poll-quantization.svg": poll_quantization,
    "clock-restart.svg": clock_restart,
    "startup-order.svg": startup_order,
    "critical-path.svg": critical_path,
    "latch-vs-event.svg": latch_vs_event,
    "next-profile.svg": next_profile,
}

HTML_CARDS = {
    "observation-vs-transition.svg": hb_pair("Observed time is not exact transition time",
        ("Physical state", ["Handshake may complete", "between polls"], GREEN),
        ("Observed state", ["Next successful query", "records first evidence"], BLUE),
        "A main-flow prerequisite may postpone the first eligible query."),
    "event-flow.svg": hb_chain("A supported call becomes a topic event", [
        ("Start sig.", ["Notified"], BLUE),
        ("User flow", ["Prereqs"], ORANGE),
        ("Service", ["API relay"], BLUE),
        ("Topic", ["/gs/data"], GREEN),
        ("Judge", ["Start"], GREEN),
    ], "Service, topic transport, and application processing are separate steps."),
    "readiness-states.svg": hb_chain("Readiness is layered, not a single boolean", [
        ("Registered", ["Directory"], BLUE),
        ("Connected", ["Transport"], ORANGE),
        ("Event sent", ["Publish"], BLUE),
        ("Processed", ["App state"], GREEN),
    ], "Each layer is distinct. A transport snapshot is not an app acknowledgment."),
    "transport-vs-app.svg": hb_pair("A working link is not processed data",
        ("Transport evidence", ["Connected peer / topic", "Snapshot of local state"], BLUE),
        ("Application evidence", ["Judge accepted event", "Protocol acknowledgment", "Correct mission state"], GREEN),
        "Even a TCP connection may disconnect before the receiver processes an event."),
    "e6-fault-chain.svg": hb_chain("How one missed start can invalidate later scoring", [
        ("Early event", ["Unlatched"], RED),
        ("No receipt", ["Not started"], RED),
        ("Reports", ["Rejected"], ORANGE),
        ("No result", ["Watchdog"], RED),
    ], "Source-reported mechanism; 9 of 12 at Lv3 was not a perfect flight."),
    "e6-e7-comparison.svg": hb_pair("Same event, different ordering",
        ("E6", ["Publish 3.660 s before link", "Start not recognized", "Result absent"], RED),
        ("E7", ["Link 5.339 s before publish", "Positive observed margin", "Normal finish"], GREEN),
        "Timestamp order is evidence of a race, not a full distributed trace."),
    "rpc-return-shapes.svg": hb_pair("Raw RPC vs rosgraph wrapper",
        ("Raw endpoint", ["(code, message, data)", "Check success status"], BLUE),
        ("rosgraph.Master", ["Returns unwrapped data", "Raises on failure"], GREEN),
        "Source uses wrapper for master and raw XML-RPC for node."),
    "bus-row.svg": hb_table("An illustrative publisher bus row", ["Index", "Field", "Value"], [
        ("[0]", "ID", "2"),
        ("[1]", "Peer", "/kibo_rpc_judge"),
        ("[2]", "Direction", "o"),
        ("[3]", "Transport", "TCPROS"),
        ("[4]", "Topic", "/gs/data"),
        ("[5]", "Connected", "True"),
    ], "Fixture schema. Real node API representation can vary."),
    "bus-filter.svg": hb_chain("Defensive filter for the six-field teaching schema", [
        ("Shape", ["6 fields"], BLUE),
        ("Identity", ["Judge"], BLUE),
        ("Topic", ["/gs/data"], ORANGE),
        ("Direction", ["o or b"], ORANGE),
        ("Status", ["True"], GREEN),
    ], "Unknown schema/identity must stay unconfirmed."),
    "bus-counterexamples.svg": hb_table("Why matching only topic and name is not enough", ["Peer", "Dir.", "Conn.", "Strict evidence"], [
        ("/judge", "o", "True", "PASS"),
        ("/judge", "i", "True", "FAIL"),
        ("/judge", "o", "False", "FAIL"),
        ("/recorder", "o", "True", "Not judge"),
    ], "Assumes /gs/data for all rows; six-field fixture schema."),
    "exception-vs-code.svg": hb_pair("Two failure paths have different deadlines",
        ("Bus status non-success", ["Judge was seen", "ready = False", "Limit remains 45 s"], ORANGE),
        ("Thrown query exception", ["Wrapper sets seen = False", "At t = 10: 10 ≥ 5", "Immediate unconfirmed return"], RED),
        "Source policy can shorten wait on a transient exception."),
    "wait-cases.svg": hb_table("Adaptive policy uses current evidence", ["Condition", "Seen", "Ready", "Limit"], [
        ("No registration", "False", "False", "5 s"),
        ("Registered, no link", "True", "False", "45 s"),
        ("Connected", "True", "True", "Return"),
        ("Bus non-success", "True", "False", "45 s"),
        ("Exception", "False", "False", "5 s"),
    ], "Hard stop or explicit abort is separate."),
    "decision-options.svg": hb_pair("Inspect failed evidence without pretending it is success",
        ("Abort", ["No permitted attempt", "No score opportunity", "May be safest"], ORANGE),
        ("Permitted attempt", ["Only under rule contract", "Unknown delivery risk", "Require start validity"], BLUE),
        "A best-effort return is not permission to move before a required start."),
    "bounded-vs-blocked.svg": hb_pair("Sim-time deadline is not a wall watchdog",
        ("Nominal 45 s", ["Polls return promptly", "ROS clock advances", "Elapsed can reach limit"], GREEN),
        ("Blocked or paused", ["RPC call hangs", "Simulation clock stalls", "Loop may not reach check"], RED),
        "Separate monotonic wall limit and per-call timeouts are needed."),
    "race-after-check.svg": hb_chain("Time-of-check to time-of-use gap", [
        ("Check", ["Connected"], GREEN),
        ("Plan", ["Time passes"], ORANGE),
        ("Disconnect", ["Possible"], RED),
        ("Send", ["No receipt?"], RED),
    ], "Recheck near send and use supported app acknowledgment where available."),
    "first-occurrence.svg": hb_chain("First observation recorded once per label", [
        ("Poll 1", ["Seen — RECORD"], GREEN),
        ("Poll 2", ["Already logged"], BLUE),
        ("Poll 3", ["Skip"], BLUE),
        ("Poll 4", ["Skip"], BLUE),
    ], "Stores label, ROS, and wall time once; later drop/reconnect is not logged."),
    "probe-diagnostics.svg": hb_trio("Make slow startup distinguishable from failed observation", [
        ("Poll count", ["How often checked"], BLUE),
        ("Error count", ["How often failed"], RED),
        ("Never seen", ["Evidence absent", "Not proof of absence"], ORANGE),
    ], "Record first/last check detail and both clocks without hidden state."),
    "wall-budget.svg": hb_bars("Nominal wait cost at RTF 0.36", [
        ("5 sim seconds", 5 / 0.36, "13.89 s", ORANGE),
        ("45 sim seconds", 45 / 0.36, "125 s", BLUE),
        ("Probe wall budget", 180.0, "180 s", GREEN),
    ], 180.0, "180 s wall ≈ 64.8 sim s only if RTF is constant."),
    "startup-cost-bars.svg": hb_bars("Old 300 s timer: preflight time consumes budget", [
        ("12 s setup", 12.0, "4%", ORANGE),
        ("45 s wait", 45.0, "15%", RED),
        ("Budget", 300.0, "100%", BLUE),
    ], 300.0, "Under source-reported later timer, setup still costs wall time."),
    "clock-offset.svg": hb_bars("Two durations at the same comparison instant", [
        ("Local timer (3.1 s lead)", 225.4, "225.4 s", BLUE),
        ("Judge timer", 222.3, "222.3 s", GREEN),
    ], 240.0, "If same rate and comparison time, local origin was 3.1 s earlier."),
    "hard-stops.svg": hb_bars("Nominal judge timeline at local hard stops", [
        ("Local hard stop 285", 281.9, "281.9 s", BLUE),
        ("Goal hard stop 294", 290.9, "290.9 s", ORANGE),
        ("Judge deadline", 300.0, "300 s", RED),
    ], 300.0, "Assumes 3.1 s local lead, same rate, no jumps."),
    "cleanup-flow.svg": hb_chain("Cleanup intent on exceptional exits", [
        ("Release fan", ["If active"], BLUE),
        ("Cancel move", ["Stop ctrl"], ORANGE),
        ("Start state", ["Verify remote"], GREEN),
        ("Finish", ["Protocol"], BLUE),
    ], "Protect independent cleanup steps; do not fake or duplicate control events."),
    "fake-world.svg": hb_pair("Synthetic world separates registration and link",
        ("Fake master", ["Judge: listed throughout", "Recorder: listed", "No real ROS"], BLUE),
        ("Fake publisher", ["Recorder always connected", "Judge appears at t_conn", "Too-early start marked lost"], GREEN),
        "Absolute connect_at = start signal + judge_delay."),
    "race-test-matrix.svg": hb_table("Synthetic delay sweep, registration present at entry", ["Delay (s)", "Gate return (s)", "Evidence", "Toy event"], [
        ("0", "0", "Ready", "Delivered"),
        ("3.7", "3.8", "Ready", "Delivered"),
        ("10", "10", "Ready", "Delivered"),
        ("30", "30", "Ready", "Delivered"),
        ("60", "45", "Timeout", "Lost"),
    ], "Ideal 0.2 s polls, immediate send, no prerequisites."),
    "counterexample-tests.svg": hb_pair("45-second gap rule alone is false",
        ("Late registration", ["Register at 6 s", "Connect at 7 s", "Already returned at 5 s"], RED),
        ("Late connection", ["Register at 4 s", "Connect at 48 s", "Total deadline 45 s"], RED),
        "Even with a small gap, total gate policy may time out."),
    "score-formula.svg": hb_chain("Illustrative score math for a valid run", [
        ("Base pts", ["B"], BLUE),
        ("Time left", ["300 − T"], ORANGE),
        ("Multiplier", ["1 + (300−T)/300"], GREEN),
        ("Score", ["B × mult."], GREEN),
    ], "Formula from source; verify actual rules/grade for each run."),
    "performance-comparison.svg": hb_table("Reported Very hard performance, identical assumed base", ["Run", "Time (s)", "Points"], [
        ("W13 v5.0", "157.54", "221.23"),
        ("KSR", "147.60", "226.20"),
        ("Difference", "9.94", "4.97"),
    ], "Assumed base 150 and 300 s formula. Arithmetic does not identify cause."),
    "gap-comparison.svg": hb_bars("10 points is less than half of either earlier gap", [
        ("Gap against 197.7", 28.5, "28.5 pt", BLUE),
        ("Reported v2.6 gap", 38.06, "38.06 pt", BLUE),
        ("Comparison amount", 10.0, "10 pt", ORANGE),
    ], 40.0, "10/28.5 = 35.1%; 10/38.06 = 26.3%. Reported residual v5.0 gap is 4.97 pt."),
    "rules-boundary.svg": hb_pair("Performance engineering must preserve permitted timing",
        ("Valid improvement", ["Route and control", "Supported readiness", "Account for scored time"], GREEN),
        ("Not permission", ["A missing check", "A score correlation", "A hidden simulator detail"], RED),
        "Seek organizer clarification before permitted movement."),
}

REPLS = [
    ("**Lesson 19 · Master track · 2 hours · Closes Part 4**", "**Lesson 19 · Master track · 2 hours · Closes Part 1: Foundations**"),
    ("**Prerequisites:** Module 3.1 (ROS topics, services/actions and registration), 3.4 (simulation time and RTF), 4.1–4.2 (pose grades and hold).", "**Prerequisites:** Modules 1.4 (ROS topics, services/actions and registration), 1.5–1.6 (pose grades and hold), and Part 5, Module 5.1 (simulation time and RTF)."),
    ("## 1. Answer Module 4.2's teaser", "## 1. Answer Module 1.6's teaser"),
    ("## 22. Running glossary and bridge to Part 5", "## 22. Running glossary and bridge to Part 2 & Part 4"),
    ("**Part 4 complete:**", "**Part 1 complete:**"),
    ("**Next — Module 5.1: Motion models and the bang-coast-bang profile.**", "**Next — Part 2 (Robot Physics, starting with Module 2.1)** for the hardware beneath these rules, or **Part 4, Module 4.1 (Motion Models and the Bang-Coast-Bang Profile)** for trajectory timing."),
]


if __name__ == "__main__":
    apply_upgrades(MD, IMG, "m43", SVG_GENS, HTML_CARDS, REPLS)
