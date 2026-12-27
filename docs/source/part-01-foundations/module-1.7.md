# Module 1.7 — The Judge Link Race and Startup Engineering

**Lesson 19 · Master track · 2 hours · Closes Part 1: Foundations**

Imagine a robot that follows its planned route, reaches several checkpoints and returns to its goal, yet the judge never recognizes that its mission began. No amount of accurate motion can repair a start event that the judge never received.

**Prerequisites:** Modules 1.4 (ROS topics, services/actions and registration), 1.5–1.6 (pose grades and hold), and Part 5, Module 5.1 (simulation time and RTF).

**Files:** judge_link.py, startup_probe.py, user_template.py and dry_run.py. This is a teaching refinement of the original Lesson 19 source notes. The project repository, official rulebook version, raw logs, judge code and course files are not included. Project-specific findings (E6/E7/W1/W2/L1/C1/W13) are source-reported, not independently reproduced. Python and browser activities use synthetic data; no live mission or judge is contacted.

**By the end:** distinguish registration from connection and application readiness; trace the XML-RPC queries and adaptive wait; explain the observer's two clocks; calculate startup and deadline margins; test delayed startup offline; compare reported performance responsibly.

## 1. Answer Module 1.6's teaser

In the source-reported W1 Very hard trial the judge was registered at −2.4 s relative to the start signal. The gate confirmed readiness at +1.8 s.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/w1-timeline.svg" alt="W1: register, start signal, gate confirms" loading="lazy"></figure>
```

$$
1.8-(-2.4)=4.2\ \text{s}.
$$

This is the interval between **observations**, not a measured 4.2-second handshake. Our own main flow first waits for the controller and checkpoint action servers, then retrieves the course. The connection may form in parallel; the gate can only confirm it when it runs and a successful poll sees it. A 5 Hz poll gives a nominal 0.2 s spacing, not a guaranteed upper latency if RPC or scheduler stalls.

W2 supplies a useful contrast: the notes say the judge already connected 0.5–7.5 s before the signal; gate confirmation was still around +1.9–2.0 s. The reported log says the course caused the wait. That illustrates prerequisites dominating these observations; not proof that every run is dominated by them.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/w2-timeline.svg" alt="W2: judge may be ready long before the gate" loading="lazy"></figure>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Observed time is not exact transition time</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Physical state</span><p>Handshake may complete<br>between polls</p></div><div class="hb-panel"><span class="hb-badge blue">Observed state</span><p>Next successful query<br>records first evidence</p></div></div><p class="hb-caption">A main-flow prerequisite may postpone the first eligible query.</p></div>
```

A registration-only gate could pass at its first query while the transport is absent. It would not necessarily run at the start signal, because prerequisites precede it; the timestamp difference alone cannot prove when the robot could have sent the event. It does prove why **registration alone is insufficient**.

```{raw} html
<iframe class="m43-frame" title="Compare registration, connection and gate observations" src="../_static/interactive/module-4.3/timeline-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 2. Why startup is a race, not a checklist

A distributed robot has several processes evolving independently. Our sequence does not establish when another process is ready.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/five-participants.svg" alt="Architecture diagram showing the five independent ROS participants in a mission run" loading="lazy"></figure>
```

| Participant | Role in the supplied architecture |
|---|---|
| /krpc_user | Mission orchestration and planning. |
| ROS master | Directory of node and topic registration. |
| /krpc_api_node | Relays supported mission events onto /gs/data. |
| /kibo_rpc_judge | Consumes the start event and evaluates mission reports. |
| /ctl_only + physics | Controller and simulated dynamics. |

When /ib2_user/start arrives, the user node eventually calls /event/mission_start. The API publishes a Mission Start event. Under the described unlatched topic, a later subscriber does not automatically receive this past message. If the judge misses it, later reports may be rejected even when pose grades would be excellent.

```{raw} html
<div class="hb-card"><div class="hb-title">A supported call becomes a topic event</div><div class="m12-steps"><div class="m12-step"><b class="blue">Start sig.</b><br><span class="hb-caption">Notified</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">User flow</b><br><span class="hb-caption">Prereqs</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Service</b><br><span class="hb-caption">API relay</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Topic</b><br><span class="hb-caption">/gs/data</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Judge</b><br><span class="hb-caption">Start</span></div></div><p class="hb-caption">Service, topic transport, and application processing are separate steps.</p></div>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Readiness is layered, not a single boolean</div><div class="m12-steps"><div class="m12-step"><b class="blue">Registered</b><br><span class="hb-caption">Directory</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Connected</b><br><span class="hb-caption">Transport</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Event sent</b><br><span class="hb-caption">Publish</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Processed</b><br><span class="hb-caption">App state</span></div></div><p class="hb-caption">Each layer is distinct. A transport snapshot is not an app acknowledgment.</p></div>
```

A directory listing is not a working connection; a working connection is not a processed application event; a processed start is not evidence that all subsequent requests will succeed. These are distinct readiness layers.

## 3. Three analogies: directory, route and receipt

**Wedding invitation.** Someone already has a name in your address book but their mailbox is not installed. Sending the invitation now does not guarantee that they receive it. Real postal services can store and retry mail, so this is only an analogy for an unlatched event stream where no replay is promised.

```{raw} html
<figure class="m43-figure m43-photo"><img src="../_static/images/module-4.3/photos/mailbox.jpg" alt="A real mailbox in southern New Hampshire, 29 July 2017. Analogy for directory and delivery; not ROS evidence." loading="lazy"><figcaption>A real mailbox in southern New Hampshire, 29 July 2017. Analogy for directory and delivery; not ROS evidence. Photo: <a href="https://commons.wikimedia.org/wiki/File:U.S._Mail_Box.jpg">Khrystinasnell</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized preview.</figcaption></figure>
```
```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/mail-analogy.svg" alt="Address known ≠ invitation received" loading="lazy"></figure>
```

**Reception desk.** The master knows the address of a registered participant. It does not certify the communication route. The sender's local transport information, such as a connection manifest, supplies more evidence.

**Network switch.** A connected cable indicates a link in the network. Even if the link is active, the receiving application can be stopped, overloaded or unable to process the message. The same distinction holds for a ROS connection.

```{raw} html
<figure class="m43-figure m43-photo"><img src="../_static/images/module-4.3/photos/ethernet-switch.jpg" alt="A real Ethernet switch, 19 January 2011. Networking analogy, not Int-Ball2 hardware." loading="lazy"><figcaption>A real Ethernet switch, 19 January 2011. Networking analogy, not Int-Ball2 hardware. Photo: <a href="https://commons.wikimedia.org/wiki/File:EthernetSwitch.jpg">Raysonho @ Open Grid Scheduler / Grid Engine</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized preview.</figcaption></figure>
```
```{raw} html
<div class="hb-card"><div class="hb-title">A working link is not processed data</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Transport evidence</span><p>Connected peer / topic<br>Snapshot of local state</p></div><div class="hb-panel"><span class="hb-badge green">Application evidence</span><p>Judge accepted event<br>Protocol acknowledgment<br>Correct mission state</p></div></div><p class="hb-caption">Even a TCP connection may disconnect before the receiver processes an event.</p></div>
```

**Observer with a notebook.** The startup probe begins before the start signal and records the first time it sees each event. The gate makes a decision later. The observer can see negative offsets the gate cannot see on its own.

## 4. Correct the ROS 1 connection lifecycle

The original lesson reverses some call directions. In normal ROS 1 TCPROS, the **subscriber** requests the topic from the publisher and initiates the transport connection; data then flows publisher → subscriber. For the already-running API publisher case, an illustrative lifecycle is:

1. Judge subscriber calls the master to register its interest in /gs/data. The master can now list that subscriber.
2. The subscriber receives publisher URI(s) from registration or later publisherUpdate notifications (sent to the subscriber).
3. Judge calls API publisher requestTopic to negotiate TCPROS; API supplies transport settings.
4. Judge connects to the API TCP endpoint and exchanges connection headers. Publisher-side bus info may now show the connection.
5. API publishes the event to the judge over the established transport.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/handshake-sequence.svg" alt="Correct ROS 1 TCPROS connection direction" loading="lazy"></figure>
```
```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/danger-window.svg" alt="Registration may precede a usable connection" loading="lazy"></figure>
```

The master handles discovery, not ordinary message forwarding. The direction of connection establishment and data delivery are different. The diagram is the ordinary ROS 1 sequence, not a packet trace of E6. See the ROS 1 [Technical Overview](https://musicbrainz.osuosl.org/pub/ros/ros_wiki_mirror/ROS%282f%29Technical%2820%29Overview.html).

## 5. Reconstruct E6 from two reported log timestamps

The source reports:

~~~text
krpc_api_node  16:11:18.996  published Mission Start
kibo_rpc_judge 16:11:22.656  connected to /gs/data
judge          reports rejected: received before mission start
~~~

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/e6-timeline.svg" alt="E6: publication precedes connection" loading="lazy"></figure>
```

Calculate the difference by using seconds within the minute:

$$
22.656-18.996=3.660\ \text{s}.
$$

The event was observed before the reported connection. The source says result.json was absent, data.log empty, and the run reached a 600 s watchdog. The robot reportedly performed 9 of 12 at Lv3 and reached goal at 256.3 s. Calling this a *perfect* flight would overstate the evidence. The issue was not merely a bad waypoint: the start state was missing and the judge rejected later requests.

```{raw} html
<div class="hb-card"><div class="hb-title">How one missed start can invalidate later scoring</div><div class="m12-steps"><div class="m12-step"><b class="red">Early event</b><br><span class="hb-caption">Unlatched</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">No receipt</b><br><span class="hb-caption">Not started</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Reports</b><br><span class="hb-caption">Rejected</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">No result</b><br><span class="hb-caption">Watchdog</span></div></div><p class="hb-caption">Source-reported mechanism; 9 of 12 at Lv3 was not a perfect flight.</p></div>
```

In E5, by contrast, the judge reportedly connected ~6 s before Mission Start. Same architecture, different relative process timing. A race is a timing-dependent failure mechanism; it is still a software correctness defect to make a one-shot event depend on an unverified connection.

## 6. Compare E7: a successful margin

Reported E7:

~~~text
judge connected 16:35:42.705
API announced   16:35:48.044
~~~

$$
48.044-42.705=5.339\ \text{s}.
$$

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/e7-timeline.svg" alt="E7: connection observed before publication" loading="lazy"></figure>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Same event, different ordering</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">E6</span><p>Publish 3.660 s before link<br>Start not recognized<br>Result absent</p></div><div class="hb-panel"><span class="hb-badge green">E7</span><p>Link 5.339 s before publish<br>Positive observed margin<br>Normal finish</p></div></div><p class="hb-caption">Timestamp order is evidence of a race, not a full distributed trace.</p></div>
```
```{raw} html
<iframe class="m43-frame" title="Subtract log times in the same minute" src="../_static/interactive/module-4.3/timestamp-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This is a positive connection-to-publication margin for the reported run. It is not a formal guarantee of delivery in every run. The notes also give 8.9 s from signal to judge confirmation, then about 3 s for service/announcement (~11.9 s, rounded to 12); verify whether intervals share a clock and what endpoint each log describes.

## 7. Two XML-RPC endpoints, three calls

XML-RPC is a remote method-call mechanism. The first two methods query the **directory**; the third queries the API node **itself**.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/xmlrpc-endpoints.svg" alt="Two endpoints, three XML-RPC calls" loading="lazy"></figure>
```

| Call | Endpoint | Information |
|---|---|---|
| master.getSystemState() | ROS master | Registered publishers, subscribers, services. |
| master.lookupNode('/krpc_api_node') | ROS master | Publisher node XML-RPC URI (not its TCPROS data port). |
| ServerProxy(uri).getBusInfo(caller_id) | API node XML-RPC | Transport connection metadata local to that node. |

ROS 1's raw Master API returns triples (status code, message, data). rosgraph.Master's wrapper unwraps successful responses to get the state or URI. The node's raw getBusInfo call returns the triple. Do not confuse the two return shapes.

```{raw} html
<div class="hb-card"><div class="hb-title">Raw RPC vs rosgraph wrapper</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Raw endpoint</span><p>(code, message, data)<br>Check success status</p></div><div class="hb-panel"><span class="hb-badge green">rosgraph.Master</span><p>Returns unwrapped data<br>Raises on failure</p></div></div><p class="hb-caption">Source uses wrapper for master and raw XML-RPC for node.</p></div>
```

Complete verbatim `judge_listening(caller_id)` from `users/catkin_ws/src/krpc_user/scripts/judge_link.py` (including Python 2/3 XML-RPC import compatibility):

~~~python
try:
    from xmlrpc.client import ServerProxy  # Python 3
except ImportError:  # pragma: no cover
    from xmlrpclib import ServerProxy  # Python 2

import rosgraph

TOPIC = '/gs/data'
API_NODE = '/krpc_api_node'


def judge_listening(caller_id):
    """Returns (ready, judge_seen, detail).

    ready is True when every /gs/data subscriber whose name contains "judge"
    has a live connection from krpc_api_node. judge_seen is True when such a
    subscriber is registered with the master (so waiting is worth it).
    Raises on ROS/XML-RPC errors.
    """
    master = rosgraph.Master(caller_id)
    _, subs, _ = master.getSystemState()
    listeners = []
    for topic, nodes in subs:
        if topic == TOPIC:
            listeners = list(nodes)
    judges = [n for n in listeners if 'judge' in n.lower()]
    if not judges:
        return False, False, 'no judge subscribed to %s yet (subscribers: %s)' % (TOPIC, listeners)
    code, _msg, bus = ServerProxy(master.lookupNode(API_NODE)).getBusInfo(caller_id)
    if code != 1:
        return False, True, 'getBusInfo failed'
    connected = set()
    for entry in bus:
        # rospy: [connection id, peer node, direction, transport, topic, connected, info]
        if len(entry) > 4 and entry[4] == TOPIC:
            connected.add(entry[1])
    missing = [n for n in judges if n not in connected]
    if missing:
        return False, True, 'judge not connected yet: %s' % missing
    return True, True, 'judge connected: %s' % judges
~~~

The source uses the API as the stable known publisher, compares registered judge names to peer metadata, and ignores the flight recorder by name. Reading only the recorder's transport would not prove the judge is present. Details of the remaining return logic are not supplied; the expected intent is readiness when no required judge is missing.

## 8. Parse the bus row carefully

The supplied fake uses:

~~~python
[2, "/kibo_rpc_judge", "o", "TCPROS", "/gs/data", True]
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">An illustrative publisher bus row</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Index</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Field</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Value</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">[0]</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">ID</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">2</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">[1]</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Peer</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">/kibo_rpc_judge</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">[2]</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Direction</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">o</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">[3]</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Transport</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">TCPROS</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">[4]</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Topic</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">/gs/data</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">[5]</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Connected</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">True</td></tr></tbody></table></div><p class="hb-caption">Fixture schema. Real node API representation can vary.</p></div>
```

Index 0 connection ID; 1 destination; 2 direction; 3 transport; 4 topic; 5 connected flag. Some implementations provide additional fields. The standard ROS 1 node API documents destination as a URI and implementation differences for the connected flag; the supplied fixture uses a node name. Verify real endpoint output and normalize identities rather than assume strings always match. See [ROS Master API](https://mirrors.osuosl.org/pub/ros/ros_wiki_mirror/ROS%282f%29Master_API.html) and [ROS Node/Slave API](https://rsync.osuosl.org/pub/ros/ros_wiki_mirror/ROS%282f%29Slave_API.html).

The shown set comprehension tests only length and topic. It does **not** check direction or connected flag. It can therefore falsely count an inbound row, a disconnected row or unrelated node identity as evidence. In a defensive *teaching* parser for the fixture's six-field schema, require a known judge peer, correct topic, outgoing/bidirectional direction and an explicit true connected flag. Use the documented actual implementation rather than impose a fixture schema on all ROS client libraries. Missing/ambiguous status should produce unconfirmed evidence, not a positive assertion.

```{raw} html
<div class="hb-card"><div class="hb-title">Defensive filter for the six-field teaching schema</div><div class="m12-steps"><div class="m12-step"><b class="blue">Shape</b><br><span class="hb-caption">6 fields</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Identity</b><br><span class="hb-caption">Judge</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Topic</b><br><span class="hb-caption">/gs/data</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Direction</b><br><span class="hb-caption">o or b</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Status</b><br><span class="hb-caption">True</span></div></div><p class="hb-caption">Unknown schema/identity must stay unconfirmed.</p></div>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Why matching only topic and name is not enough</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Peer</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Dir.</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Conn.</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Strict evidence</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">/judge</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">o</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">True</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">PASS</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">/judge</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">i</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">True</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-red);font-weight:700;">FAIL</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">/judge</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">o</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">False</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-red);font-weight:700;">FAIL</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">/recorder</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">o</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">True</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Not judge</td></tr></tbody></table></div><p class="hb-caption">Assumes /gs/data for all rows; six-field fixture schema.</p></div>
```
```{raw} html
<iframe class="m43-frame" title="Compare the supplied filter and defensive fixture predicate" src="../_static/interactive/module-4.3/bus-calculator.html" height="1350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Requiring **all** judge-named subscribers to be connected guards against a missing required grader, but a passive node whose name contains 'judge' could block for 45 s. A verified configuration of expected judge identities is stronger than heuristic names. And a snapshot does not guarantee the connection remains up between query and send, or the message is consumed. A supported app acknowledgment is stronger evidence if the API provides one.

## 9. The adaptive 45/5 wait

The source's gate combines a readiness check with a policy for incomplete evidence:

~~~python
t0 = rospy.get_time()
rate = rospy.Rate(5.0)
while True:
    self.__check_abort()
    try:
        ready, judge_seen, detail = judge_link.judge_listening(rospy.get_name())
    except Exception as exc:
        ready, judge_seen, detail = False, False, 'check failed: %s' % exc
    if judge_seen:
        self.__probe.mark('judge subscribed')
    if ready:
        self.__probe.mark('judge connected')
        return True
    limit = JUDGE_WAIT_S if judge_seen else NO_JUDGE_WAIT_S
    if rospy.get_time() - t0 >= limit:
        break
    rate.sleep()
# warn and return False
~~~

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/adaptive-flow.svg" alt="Gate evaluates readiness before timeout" loading="lazy"></figure>
```

When registered but not connected, limit=45 s. When no matching registered judge is seen, limit=5 s. Ready returns immediately. Stop requests/hard stops can abort. The limits are measured from **the same gate-entry t0**, not reset after a registration. Recompute on every poll.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/adaptive-deadline.svg" alt="Registration at 4 s extends deadline to 45 s" loading="lazy"></figure>
```

Example: enter t=0. At t=4 the judge appears, changing the deadline from t=5 to t=45; at t=20 it connects. Gate returns at t≈20. If the check instead throws at t=10, the wrapper sets judge_seen=False; elapsed 10≥5, so it times out right then (not at t=15). A returned non-success bus code with judge_seen=True is different and retains 45 s.

```{raw} html
<div class="hb-card"><div class="hb-title">Two failure paths have different deadlines</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">Bus status non-success</span><p>Judge was seen<br>ready = False<br>Limit remains 45 s</p></div><div class="hb-panel"><span class="hb-badge red">Thrown query exception</span><p>Wrapper sets seen = False<br>At t = 10: 10 ≥ 5<br>Immediate unconfirmed return</p></div></div><p class="hb-caption">Source policy can shorten wait on a transient exception.</p></div>
```
```{raw} html
<iframe class="m43-frame" title="Trace the adaptive 45/5 timeout" src="../_static/interactive/module-4.3/adaptive-calculator.html" height="1350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

If a judge first registers just after the five-second timeout, it may be missed entirely. If the judge is visible on the exact deadline poll before timeout check, readiness wins in the shown loop. Polling and the test order matter.

## 10. Failure taxonomy and behavior under uncertainty

| Observation | seen | ready | Nominal limit |
|---|---|---|---:|
| No judge registered | false | false | 5 s |
| Registered, not connected | true | false | 45 s |
| Connected evidence | true | true | return |
| Bus code non-success | true | false | 45 s |
| Exception during query | false | false | 5 s |
| Stop/abort | — | — | abort |

```{raw} html
<div class="hb-card"><div class="hb-title">Adaptive policy uses current evidence</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Condition</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Seen</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Ready</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Limit</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">No registration</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">False</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">False</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5 s</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Registered, no link</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">True</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">False</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">45 s</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Connected</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">True</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">True</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Return</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Bus non-success</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">True</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">False</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">45 s</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Exception</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">False</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">False</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5 s</td></tr></tbody></table></div><p class="hb-caption">Hard stop or explicit abort is separate.</p></div>
```

The source describes a best-effort warning then proceeding if evidence is unavailable. It is not proof that a start will be delivered, and does not permit motion before valid start under actual rules. A service could succeed even if introspection happens to fail; however an unreadable connection state must not silently become success. Explicitly separate query failure, transport evidence, supported service result and confirmed mission state.

```{raw} html
<div class="hb-card"><div class="hb-title">Inspect failed evidence without pretending it is success</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">Abort</span><p>No permitted attempt<br>No score opportunity<br>May be safest</p></div><div class="hb-panel"><span class="hb-badge blue">Permitted attempt</span><p>Only under rule contract<br>Unknown delivery risk<br>Require start validity</p></div></div><p class="hb-caption">A best-effort return is not permission to move before a required start.</p></div>
```

The source argues that aborting means zero scoring while proceeding may allow success if a fault was only in introspection. That depends on risk, mission safety, startup protocol and official rules. In a hypothetical benign policy where a correctly permitted attempt succeeds with probability p and earns S, while a failed attempt costs C in equivalent units, E=pS−(1−p)C. It is not universally dominant to proceed: a nonzero failed-attempt cost, unsafe state or invalid start can reverse the decision. Do not move on an unconfirmed required start.

```{raw} html
<iframe class="m43-frame" title="Hypothetical attempt vs abort under uncertainty" src="../_static/interactive/module-4.3/decision-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 11. Nominal bounded wait is not a wall-clock guarantee

The loop uses rospy.get_time() and rospy.Rate, which depend on the ROS clock when simulation time is enabled. If /clock pauses or does not arrive, elapsed sim time may stall and rate.sleep may block. XML-RPC calls can also block; the elapsed comparison isn't evaluated until a call returns.

```{raw} html
<div class="hb-card"><div class="hb-title">Sim-time deadline is not a wall watchdog</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Nominal 45 s</span><p>Polls return promptly<br>ROS clock advances<br>Elapsed can reach limit</p></div><div class="hb-panel"><span class="hb-badge red">Blocked or paused</span><p>RPC call hangs<br>Simulation clock stalls<br>Loop may not reach check</p></div></div><p class="hb-caption">Separate monotonic wall limit and per-call timeouts are needed.</p></div>
```

A robust design (if authorized to change it) needs a separate monotonic wall watchdog, per-call I/O deadlines, cancellation/cleanup and a documented handling path for failed start. If hysteresis remembers a registered judge across transient errors, still cap total elapsed time from entry. The supplied code does not show these protections. Do not label it deadlock-proof.

Also, judge registration, transport state and event delivery are not atomic. A confirmed connection could disappear during planning or sending. A re-check close to send time and application-level acknowledgment through an approved API reduce this uncertainty. Never invent new official messages or repeat start events without an idempotence contract.

```{raw} html
<div class="hb-card"><div class="hb-title">Time-of-check to time-of-use gap</div><div class="m12-steps"><div class="m12-step"><b class="green">Check</b><br><span class="hb-caption">Connected</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Plan</b><br><span class="hb-caption">Time passes</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Disconnect</b><br><span class="hb-caption">Possible</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Send</b><br><span class="hb-caption">No receipt?</span></div></div><p class="hb-caption">Recheck near send and use supported app acknowledgment where available.</p></div>
```

## 12. Observer versus actor: the separate startup probe

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/probe-vs-gate.svg" alt="Observer begins before the start signal" loading="lazy"></figure>
```

| Property | Gate | Probe |
|---|---|---|
| Purpose | Decide whether to wait/return | Record first observed milestones |
| Starts | After servers/course | Node launch |
| Polling | 5 Hz nominal ROS time | 0.2 s nominal (verify time source) |
| Deadline | 45/5 sim s | reported 180 wall s |
| Thread | Main flow | Daemon |
| Negative offsets | Not before its own start | Can observe before signal |

Source excerpt:

~~~python
self.__t_launch = (rospy.get_time(), time.time())
def mark(self, label):
    with self.__lock:
        if label not in self.__labels:
            self.__labels.add(label)
            self.__events.append(
                (rospy.get_time(), time.time(), label))
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">First observation recorded once per label</div><div class="m12-steps"><div class="m12-step"><b class="green">Poll 1</b><br><span class="hb-caption">Seen — RECORD</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Poll 2</b><br><span class="hb-caption">Already logged</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Poll 3</b><br><span class="hb-caption">Skip</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Poll 4</b><br><span class="hb-caption">Skip</span></div></div><p class="hb-caption">Stores label, ROS, and wall time once; later drop/reconnect is not logged.</p></div>
```

The lock protects the labels/events while both readers interact. Only first observations are recorded; a later disconnection will not necessarily appear in this one-shot summary. For production debugging, add a bounded transition log if appropriate.

Here are the verbatim daemon polling loop and timeline formatter from `users/catkin_ws/src/krpc_user/scripts/startup_probe.py` (`POLL_S = 0.2`, `GIVE_UP_S = 180.0`):

~~~python
def __run(self):
    while not self.__done and not rospy.is_shutdown():
        if time.time() - self.__t_launch[1] > GIVE_UP_S:
            break
        try:
            ready, seen, detail = judge_link.judge_listening(self.__caller_id)
        except Exception as exc:
            ready, seen, detail = False, False, 'check failed: %s' % exc
            self.__errors += 1
        self.__polls += 1
        with self.__lock:
            if self.__first_detail is None:
                self.__first_detail = detail
            self.__last_detail = detail
        if seen:
            self.mark('judge subscribed')
        if ready:
            self.mark('judge connected')
            with self.__lock:
                if 'start signal' in self.__labels:
                    break       # everything we need is recorded
        try:
            rospy.sleep(POLL_S)
        except rospy.ROSInterruptException:
            break

def summary(self):
    """One log line: the start-up timeline relative to the start signal."""
    with self.__lock:
        events = list(self.__events)
        first_check, last_check = self.__first_detail, self.__last_detail
    ref = self.__t_launch
    for e in events:
        if e[2] == 'start signal':
            ref = e[:2]
    parts = ['node launch %+.1f' % (self.__t_launch[0] - ref[0])]
    for r, _w, label in sorted(events):
        parts.append('%s %+.1f' % (label, r - ref[0]))
    last = events[-1] if events else ref
    ros_span = last[0] - self.__t_launch[0]
    wall_span = last[1] - self.__t_launch[1]
    ratio = wall_span / ros_span if ros_span > 0.5 else float('nan')
    missing = [x for x in ('judge subscribed', 'judge connected')
               if x not in self.__labels]
    text = 'startup timeline (s from start signal): ' + ', '.join(parts)
    text += ' | wall/ros %.2f' % ratio
    if missing:
        text += ' | never seen: %s' % ', '.join(missing)
    text += ' | polls %d, errors %d | first check: %s | last check: %s' % (
        self.__polls, self.__errors, first_check, last_check)
    return text
~~~

The source says the probe exits after both ready and start-signal label, or at 180 wall seconds. It can still poll between signal and later readiness; daemon threads do not by themselves guarantee blocking RPC calls exit. Include polls, errors, first/last check and never-seen labels. This distinguishes failed observation from observed absence; neither proves what happened between polls.

```{raw} html
<div class="hb-card"><div class="hb-title">Make slow startup distinguishable from failed observation</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Poll count</span><p>How often checked</p></div><div class="hb-panel"><span class="hb-badge red">Error count</span><p>How often failed</p></div><div class="hb-panel"><span class="hb-badge orange">Never seen</span><p>Evidence absent<br>Not proof of absence</p></div></div><p class="hb-caption">Record first/last check detail and both clocks without hidden state.</p></div>
```

## 13. Two clocks, one timeline

```{raw} html
<figure class="m43-figure m43-photo"><img src="../_static/images/module-4.3/photos/stopwatch.jpg" alt="A real mechanical stopwatch, 7 October 2007. Analogy for independent elapsed timers." loading="lazy"><figcaption>A real mechanical stopwatch, 7 October 2007. Analogy for independent elapsed timers. Photo: <a href="https://commons.wikimedia.org/wiki/File:Stoppuhr.jpg">Ulfbastel</a> · Public domain (author dedication).</figcaption></figure>
```

Wall time measures real elapsed time; ROS time can advance slower than wall time, pause or jump. Before /clock is active under simulated time, some timestamps can remain at zero. Wall timestamps preserve order when ROS timestamps coincide; for measuring durations use monotonic wall time rather than time.time(), which can be adjusted by the OS.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/clock-compression.svg" alt="Before simulated clock arrives, wall time still advances" loading="lazy"></figure>
```

Real-time factor:

$$
RTF=\frac{\Delta t_{sim}}{\Delta t_{wall}},\qquad
\Delta t_{wall}=\frac{\Delta t_{sim}}{RTF}.
$$

When RTF=.36, 45 sim seconds costs 125 wall seconds; 5 sim seconds costs 13.889 wall seconds. A 180 wall-second probe budget corresponds to about 64.8 sim seconds **if RTF remains constant**. Ratio wall/sim =2.7778, close to the source's ~2.8. If sim span ≤.5 s, the probe's source-reported ratio returns NaN to avoid unstable ratios; a paused clock makes conversion invalid.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/rtf-graph.svg" alt="At RTF 0.36 the simulator advances slowly" loading="lazy"></figure>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Nominal wait cost at RTF 0.36</div><div class="m12-barlabel"><span>5 sim seconds</span><b>13.89 s</b></div><div class="m12-track"><div style="background:#d97706;width:7.72%"></div></div><div class="m12-barlabel"><span>45 sim seconds</span><b>125 s</b></div><div class="m12-track"><div style="background:#2563eb;width:69.44%"></div></div><div class="m12-barlabel"><span>Probe wall budget</span><b>180 s</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">180 s wall ≈ 64.8 sim s only if RTF is constant.</p></div>
```
```{raw} html
<iframe class="m43-frame" title="Convert simulation and wall time" src="../_static/interactive/module-4.3/clock-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Because each reader polls, observed times are intervals/upper bounds on transition detection, not exact physical event times. At nominal 5 Hz, polls separated by .2 s have detection quantization roughly 0–.2 s in the ideal same-clock/no-delay model. With service time, pauses, scheduling or different clock bases, errors may be larger.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/poll-quantization.svg" alt="A transition between polls is seen later" loading="lazy"></figure>
```
```{raw} html
<iframe class="m43-frame" title="Ideal detection granularity" src="../_static/interactive/module-4.3/poll-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 14. Startup clock restart: what changed in v1.8?

The full startup sequence inside `UserTemplate.__run_user_flow()` (`users/catkin_ws/src/krpc_user/scripts/user_template.py`) shows how the readiness gate, planning, clock restart, and probe summary fit together:

~~~python
self.__t0 = rospy.get_time()
self.__probe.mark('start signal')
started = False
try:
    # v1.4: get everything ready BEFORE announcing Mission Start (E6).
    if not self.__command.wait_for_server(rospy.Duration(WAIT_ACTION_S)):
        rospy.logerr('/ctl/command server not available')
    if not self.__checkpoint_client.wait_for_server(rospy.Duration(WAIT_ACTION_S)):
        rospy.logwarn('/event/checkpoint_passed server not available yet')
    self.__probe.mark('servers ready')
    course = self.__load_course()
    self.__probe.mark('course loaded')
    self.__wait_for_judge()
    self.__probe.mark('gate passed')
    plan = self.__plan(course) if course is not None else None
    self.__probe.mark('mission_start call')
    # v1.8: the official clock (web scorer: Mission Start -> Mission Finish) starts here.
    rospy.loginfo('[%6.1f s] start-up took %.1f s; mission clock restarts at Mission Start',
                  self.__elapsed(), self.__elapsed())
    self.__t0 = rospy.get_time()
    self.__mission_started = True
    res = self.__call_service('/event/mission_start', self.__mission_start)
    self.__probe.mark('mission_start returned')
    started = True
    rospy.loginfo('[%6.1f s] %s', self.__elapsed(), self.__probe.summary())
    self.__probe.stop()
    ...
~~~

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/clock-restart.svg" alt="Separate startup from the modeled mission clock" loading="lazy"></figure>
```

That does not directly set the judge's clock. The source reports the judge stamps arrival of the appropriate mission start event. If rules and implementation measure mission time from that valid event, pre-announcement setup is not charged to that particular timer. It **still consumes wall time and may consume physical/runtime/playTime budget**. Current rulebook and official interpretation govern when mission time should start; do not delay announcement to hide movement or other scored activity.

Old modeled timer: with 300 sim seconds budget, a 12 s preflight expense uses 12/300=4%; 45 s uses 15%. Under the reported new timer setup, those particular preflight tasks occur before measured mission time. The notes report W4's 12 s coincided with a 40-point checkpoint loss; causation, course specifics and actual score need evidence.

```{raw} html
<div class="hb-card"><div class="hb-title">Old 300 s timer: preflight time consumes budget</div><div class="m12-barlabel"><span>12 s setup</span><b>4%</b></div><div class="m12-track"><div style="background:#d97706;width:4.00%"></div></div><div class="m12-barlabel"><span>45 s wait</span><b>15%</b></div><div class="m12-track"><div style="background:#dc2626;width:15.00%"></div></div><div class="m12-barlabel"><span>Budget</span><b>100%</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><p class="hb-caption">Under source-reported later timer, setup still costs wall time.</p></div>
```
```{raw} html
<iframe class="m43-frame" title="Old timer preflight expense vs reported local restart" src="../_static/interactive/module-4.3/budget-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This illustrates why a more generous readiness wait can become affordable in score-clock terms, while still needing explicit wall limits and preserving all required procedures.

## 15. Hard stops and clock offset: two stopwatches starting at different instants

The notes report L1: local timer 225.4 s, judge timer 222.3 s. Their difference is

$$
225.4-222.3=3.1\ \text{s}.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Two durations at the same comparison instant</div><div class="m12-barlabel"><span>Local timer (3.1 s lead)</span><b>225.4 s</b></div><div class="m12-track"><div style="background:#2563eb;width:93.92%"></div></div><div class="m12-barlabel"><span>Judge timer</span><b>222.3 s</b></div><div class="m12-track"><div style="background:#16a34a;width:92.62%"></div></div><p class="hb-caption">If same rate and comparison time, local origin was 3.1 s earlier.</p></div>
```

If both durations refer to the same instant and clock rate, local t0 preceded judge t0 by about 3.1 s. This is consistent with service/relay latency, not independent proof of the entire service delay. With a constant 3.1 s lead, local hard stop 285 → judge 281.9 and local goal hard stop 294 → judge 290.9, nominal margins to 300: 18.1 and 9.1 s. Without any lead they still leave 15 and 6 s.

```{raw} html
<div class="hb-card"><div class="hb-title">Nominal judge timeline at local hard stops</div><div class="m12-barlabel"><span>Local hard stop 285</span><b>281.9 s</b></div><div class="m12-track"><div style="background:#2563eb;width:93.97%"></div></div><div class="m12-barlabel"><span>Goal hard stop 294</span><b>290.9 s</b></div><div class="m12-track"><div style="background:#d97706;width:96.97%"></div></div><div class="m12-barlabel"><span>Judge deadline</span><b>300 s</b></div><div class="m12-track"><div style="background:#dc2626;width:100.00%"></div></div><p class="hb-caption">Assumes 3.1 s local lead, same rate, no jumps.</p></div>
```
```{raw} html
<iframe class="m43-frame" title="Compare local and judge elapsed timers" src="../_static/interactive/module-4.3/hardstop-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

These are conservative only if the time offset is nonnegative, clocks/measurements remain consistent and the remaining margin covers commands, braking, finish and hold requirements. A clock jump or different timing contract changes the result.

## 16. Order what you control, and inspect failures honestly

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/startup-order.svg" alt="Order the main flow; probe runs independently" loading="lazy"></figure>
```

The source's intended flow:
- Node launches probe; start signal establishes provisional clock.
- Wait /ctl/command action server (reported ≤10 s).
- Wait /event/checkpoint_passed action server (reported ≤10 s).
- Retrieve course via /mission/get_checkpoints.
- Confirm judge readiness best effort (45/5).
- Plan route with t_start=0.0 for the modeled mission clock.
- Set local timer near supported mission_start, confirm actual start in accordance with protocol, then begin permitted movement.

Server waits, course RPC, planning and gate are different latency contributions, some overlapping with independent judge startup. The two 10 s bounds plus gate limit do not prove a total bound if course/service/plan can block. For example if two servers each cost 4 s, course 2 s, gate .8 s, plan .2 s, service 3 s, serial preflight/announcement total=14 s.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/critical-path.svg" alt="Parallel readiness can overlap serial prerequisites" loading="lazy"></figure>
```
```{raw} html
<iframe class="m43-frame" title="Serial main-flow latency and independent judge link" src="../_static/interactive/module-4.3/startup-calculator.html" height="1350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Source finally excerpt:

~~~python
finally:
    if self.__fan.active:
        self.__fan.release()
    self.__cancel_move()
    if not started:
        self.__call_service('/event/mission_start',
                            self.__mission_start)
    self.__finish()
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">Cleanup intent on exceptional exits</div><div class="m12-steps"><div class="m12-step"><b class="blue">Release fan</b><br><span class="hb-caption">If active</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Cancel move</b><br><span class="hb-caption">Stop ctrl</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Start state</b><br><span class="hb-caption">Verify remote</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Finish</b><br><span class="hb-caption">Protocol</span></div></div><p class="hb-caption">Protect independent cleanup steps; do not fake or duplicate control events.</p></div>
```

It aims to release control, cancel motion and ensure a result even after exceptions. But a failed cleanup statement can skip subsequent statements; a service called after a crash could be rejected or duplicated if the remote committed but local state did not update. No result is guaranteed. Preserve original exception, independently protect necessary cleanup, track confirmed versus uncertain mission state, and follow supported idempotent recovery/finish policy. Never fabricate a mission start or result message solely to force scoring.

## 17. Offline fake: turn a timing race into a reproducible test

The source dry_run fake keeps the judge registered throughout but adds a connection at simulated threshold:

~~~python
WORLD.judge_connect_at = 1.0 + judge_delay
# start signal t = 1 s
# fake getSystemState always includes judge and recorder
# fake getBusInfo includes recorder and adds judge at connect_at
def start():
    if WORLD.t < WORLD.judge_connect_at:
        WORLD.lost_start = True
    elif WORLD.mission_start is None:
        WORLD.mission_start = WORLD.t
~~~

Verbatim `rosgraph.Master` and `xmlrpc.client.ServerProxy` stubs from `users/catkin_ws/src/krpc_user/tests/dry_run.py`:

~~~python
rosgraph = types.ModuleType("rosgraph")

class Master(object):
    def __init__(self, caller):
        pass

    def getSystemState(self):
        return ([], [["/gs/data", ["/krpc_flight_recorder", "/kibo_rpc_judge"]]], [])

    def lookupNode(self, name):
        return "http://fake-api:1"
rosgraph.Master = Master
sys.modules["rosgraph"] = rosgraph

import xmlrpc.client

class FakeProxy(object):
    def __init__(self, uri):
        pass

    def getBusInfo(self, caller):
        bus = [[1, "/krpc_flight_recorder", "o", "TCPROS", "/gs/data", True]]
        if WORLD.t >= WORLD.judge_connect_at:
            bus.append([2, "/kibo_rpc_judge", "o", "TCPROS", "/gs/data", True])
        return 1, "bus info", bus
xmlrpc.client.ServerProxy = FakeProxy
rospy.get_name = lambda: "/krpc_user"
~~~

Because `getSystemState()` always lists `/kibo_rpc_judge` while `getBusInfo()` only adds its TCPROS row once `WORLD.t >= WORLD.judge_connect_at`, the test exercises the exact `E6` race condition (`registered != connected`) without running ROS.

```{raw} html
<div class="hb-card"><div class="hb-title">Synthetic world separates registration and link</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Fake master</span><p>Judge: listed throughout<br>Recorder: listed<br>No real ROS</p></div><div class="hb-panel"><span class="hb-badge green">Fake publisher</span><p>Recorder always connected<br>Judge appears at t_conn<br>Too-early start marked lost</p></div></div><p class="hb-caption">Absolute connect_at = start signal + judge_delay.</p></div>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Synthetic delay sweep, registration present at entry</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Delay (s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Gate return (s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Evidence</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Toy event</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Ready</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Delivered</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">3.7</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3.8</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Ready</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Delivered</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">10</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Ready</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Delivered</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">30</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">30</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Ready</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Delivered</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">60</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">45</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-red);font-weight:700;">Timeout</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-red);font-weight:700;">Lost</td></tr></tbody></table></div><p class="hb-caption">Ideal 0.2 s polls, immediate send, no prerequisites.</p></div>
```

The fixed start signal is an absolute world time, while the gate's elapsed limit begins after prerequisites. Thus judge_delay is not automatically equal to gate wait. If gate begins later than connection, wait=0. If registration is always present, 45-second limit applies. In a simple fake beginning at signal with immediate start on gate return: delay=0,3.7,10,30 deliver with ideal 0.2 s polls (3.7 rounds up to 3.8); 60 timeout and event is lost. Real pipeline adds prerequisites, plan and send latency.

```{raw} html
<iframe class="m43-frame" title="Synthetic unlatched race comparison" src="../_static/interactive/module-4.3/race-calculator.html" height="1350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The source reports offline those delays scored except 60; forced failures used 5 s. E7 ran normally, W1/W2 gave probe evidence. Our independent synthetic labs validate only simplified delivery state, not flight score, levels, goal or actual service behavior.

## 18. A stronger test includes counterexamples and the latching distinction

```{raw} html
<div class="hb-card"><div class="hb-title">45-second gap rule alone is false</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">Late registration</span><p>Register at 6 s<br>Connect at 7 s<br>Already returned at 5 s</p></div><div class="hb-panel"><span class="hb-badge red">Late connection</span><p>Register at 4 s<br>Connect at 48 s<br>Total deadline 45 s</p></div></div><p class="hb-caption">Even with a small gap, total gate policy may time out.</p></div>
```

A registration-only gate may send into a gap; an ideal two-question gate with stable endpoints and instant calls avoids it **if** registration is observed before the 5 s cap, the gate observes connectivity by the 45 s deadline measured from gate entry, and endpoints survive until send. The claim 'never loses for connection−registration ≤45 s' is too broad. Counterexample: registration at t=6, connection at t=7; initial no-judge branch already timed out at 5. Another: registration at 4, connection at 48, gap 44 but the 45 s total deadline expires first.

In a toy topic, a latched publisher stores its last message for new subscribers. This can replay one missed event, not necessarily a sequence of old messages. Publishing another event overwrites the latched state, and replaying control events can create duplicate/stale effects.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/latch-vs-event.svg" alt="Replay semantics can change the toy result" loading="lazy"></figure>
```
```{raw} html
<iframe class="m43-frame" title="Synthetic event replay semantics" src="../_static/interactive/module-4.3/latch-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Use latching for intentional durable last-state semantics in your own protocol. Do not modify or assume official /gs/data behavior. A stateful startup handshake or acknowledged idempotent event (where supported) is preferable when event delivery matters. The lab demonstrates this only on synthetic messages.

## 19. Score comparisons, honest evidence and rule compliance

```{raw} html
<div class="hb-card"><div class="hb-title">Illustrative score math for a valid run</div><div class="m12-steps"><div class="m12-step"><b class="blue">Base pts</b><br><span class="hb-caption">B</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Time left</b><br><span class="hb-caption">300 − T</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Multiplier</b><br><span class="hb-caption">1 + (300−T)/300</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Score</b><br><span class="hb-caption">B × mult.</span></div></div><p class="hb-caption">Formula from source; verify actual rules/grade for each run.</p></div>
```

The notes use an illustrative v1.2 time multiplier $1+(300-T)/300$ for a valid run with base points B:

$$
S=B\left(1+\frac{300-T}{300}\right).
$$

For E6's source-reported 9 Lv3 with assumed 90 base, no goal, 256.3 s, illustrative counterfactual = 90(1+43.7/300)=103.11 pt. This applies a later formula to an older run, not a logged lost score.

Reported W13 Very hard v5.0 scored 221.23 at 157.54 s; KSR score 226.2 at 147.6 s. Conditional on identical 150 base points and the specified multiplier, these reproduce as 150(1+142.46/300)=221.23 and 150(1+152.4/300)=226.2. Time slope is −150/300=−0.5 pt/s. Gap=4.97 points and measured finish-time gap=9.94 s. Score arithmetic is consistent, but it does not establish how a competitor flew or when it started.

```{raw} html
<div class="hb-card"><div class="hb-title">Reported Very hard performance, identical assumed base</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Run</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Time (s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Points</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">W13 v5.0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">157.54</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">221.23</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">KSR</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">147.60</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">226.20</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Difference</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">9.94</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">4.97</td></tr></tbody></table></div><p class="hb-caption">Assumed base 150 and 300 s formula. Arithmetic does not identify cause.</p></div>
```
```{raw} html
<iframe class="m43-frame" title="Compare two valid-run example scores" src="../_static/interactive/module-4.3/score-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The notes discuss a hypothetical timing discrepancy and explicitly reject exploiting it. Their earlier 'most of the gap' claim is overstated: against 197.7 pt the gap from 226.2 is 28.5 pt; a hypothetical 10-point difference is 35.1%, not most. For the separate source-reported v2.6→KSR 38.06-point gap, the same 10-point comparison is 26.3%; the actual v2.6 raw result is not supplied. The W13 4.97-point residual is simply equivalent to 9.94 s at the assumed slope. It is not evidence of a specific timing manipulation.

```{raw} html
<div class="hb-card"><div class="hb-title">10 points is less than half of either earlier gap</div><div class="m12-barlabel"><span>Gap against 197.7</span><b>28.5 pt</b></div><div class="m12-track"><div style="background:#2563eb;width:71.25%"></div></div><div class="m12-barlabel"><span>Reported v2.6 gap</span><b>38.06 pt</b></div><div class="m12-track"><div style="background:#2563eb;width:95.15%"></div></div><div class="m12-barlabel"><span>Comparison amount</span><b>10 pt</b></div><div class="m12-track"><div style="background:#d97706;width:25.00%"></div></div><p class="hb-caption">10/28.5 = 35.1%; 10/38.06 = 26.3%. Reported residual v5.0 gap is 4.97 pt.</p></div>
```

Mechanical detectability does not equal authorization. The source quotes C1 observations about start and enable logic in a shipped judge version, not a current universal enforcement result. Follow official rules, announce/confirm start as required before moving, do not access hidden state or intentionally change the measured interval. Submit timing ambiguity to JAXA for clarification. Evaluate improvements using permitted planning, controller and route refinements. No lab performs or simulates an early-motion exploit.

```{raw} html
<div class="hb-card"><div class="hb-title">Performance engineering must preserve permitted timing</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Valid improvement</span><p>Route and control<br>Supported readiness<br>Account for scored time</p></div><div class="hb-panel"><span class="hb-badge red">Not permission</span><p>A missing check<br>A score correlation<br>A hidden simulator detail</p></div></div><p class="hb-caption">Seek organizer clarification before permitted movement.</p></div>
```

## 20. Six practical labs (offline)

Run from extracted package root:

~~~bash
python tools/startup_labs.py
~~~

This script uses a synthetic master, bus endpoint, simulated clocks and unlatched/latched toy event channels. It does not load ROS or send any live messages.

**Lab A — Reproduce and rescue the race.** Sweep 0,3.7,10,30,60 s delay from gate entry, with registration at 0. Record gate wait, reason and delivered/lost. The original notes suggest running authorized tests/dry_run.py in the project; if available compare actual duration/levels/goal/score there, not in this standalone fixture.

```{raw} html
<iframe class="m43-frame" title="Lab A — Reproduce the timing race" src="../_static/interactive/module-4.3/lab-a.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab B — Timestamp arithmetic.** Calculate E6 gap, E7 margin, illustrative E6 score and L1 local/judge offset.

```{raw} html
<iframe class="m43-frame" title="Lab B — Timestamp arithmetic" src="../_static/interactive/module-4.3/lab-b.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab C — Registered vs connected.** Draw the corrected subscriber-driven connection lifecycle. Explain W1 4.2 s interval and W2's observed gate delay despite pre-existing connection.

```{raw} html
<iframe class="m43-frame" title="Lab C — Registered vs connected" src="../_static/interactive/module-4.3/lab-c.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab D — Adaptive wait.** Judge registers t=4, connects t=20; then force a thrown query at t=10. Convert 45 sim seconds at RTF=.36 to wall time.

```{raw} html
<iframe class="m43-frame" title="Lab D — Adaptive wait" src="../_static/interactive/module-4.3/lab-d.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab E — Test the toy event channel.** Compare registration-only, two-question gate and a single-message latch. Construct late registration and late connection counterexamples. Verify disconnected/wrong-direction bus rows do not satisfy the defensive teaching predicate.

```{raw} html
<iframe class="m43-frame" title="Lab E — Synthetic event and parser" src="../_static/interactive/module-4.3/lab-e.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab F — Responsible score arithmetic.** Reproduce W13/KSR figures conditional on base 150; compute gaps and conversion. Correct the earlier fraction claim. Distinguish correlation, opportunity assessment and permission.

```{raw} html
<iframe class="m43-frame" title="Lab F — Responsible score arithmetic" src="../_static/interactive/module-4.3/lab-f.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 21. Checkpoint quiz

Test your understanding before revealing the answers.

```{raw} html
<iframe class="m43-frame" title="Checkpoint quiz — explain before revealing" src="../_static/interactive/module-4.3/checkpoint-quiz.html" height="1600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 22. Running glossary and bridge to Part 2 & Part 4

| Term | Meaning |
|---|---|
| Startup race | Different independent process readiness order. |
| Registration | Master directory listing. |
| Transport connection | Peer-to-peer link metadata, not processed-event acknowledgment. |
| XML-RPC URI | Address of node/master method-call endpoint. |
| getBusInfo | Node-local transport metadata snapshot. |
| Adaptive wait | Deadline policy based on current evidence, measured from gate entry. |
| Probe | Observer of first-seen milestones. |
| RTF | Simulation duration / wall duration. |
| Clock offset | Difference between elapsed timers with different origins, if same rate. |
| Latching | Replay of publisher's latest retained item to new connection, where enabled. |
| Best-effort gate | Evidence-based wait that may return unconfirmed; not proof of delivery. |
| Monotonic watchdog | Independent duration bound that does not depend on advancing sim clock. |

**Part 1 complete:** what the judge grades, when it samples and how to confirm readiness before authorized startup.

**Next — Part 2 (Robot Physics, starting with Module 2.1)** for the hardware beneath these rules, or **Part 4, Module 4.1 (Motion Models and the Bang-Coast-Bang Profile)** for trajectory timing. The robot must travel 3 m from rest to rest, with acceleration .034 m/s² and speed limit .25 m/s. Does a triangular velocity profile hit the cap? Derive the switch distance from $v_{max}$ and $a$. Hint: each acceleration/braking segment needs $v_{max}^2/(2a)$, so the switch is $v_{max}^2/a$. Compare the two feasible profiles.

```{raw} html
<figure class="m43-figure"><img src="../_static/images/module-4.3/next-profile.svg" alt="Next: accelerate, coast, brake" loading="lazy"></figure>
```

The supplied lesson reports project-specific findings; for ROS transport details consult the linked ROS 1 documentation mirrors in sections 4 and 8. For competition-specific permission use the authoritative current organizer rules.
