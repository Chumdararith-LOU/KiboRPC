# Module 1.4 — ROS in Plain English

**Lesson 11 — Radio broadcasts, phone calls, taxi orders, and the missing message that cost an entire mission**

**Part 1: Foundations** · Prerequisites: Modules 1.1–1.3 (references hardware ideas expanded in Part 2) · Suggested study time: 90–120 minutes

## 1. What we are learning today

In Part 2 we learned how to calculate the force and torque that Int-Ball2 needs. We know why its fans must cooperate, why we cannot instantly stop in microgravity, and why saturation can change the direction of a command.

But even a mathematically perfect controller is useless if its command never reaches the fans, or if the judge never receives the signal that tells it to begin grading.

Today we study the communication layer: **ROS 1 (Robot Operating System)**. This project uses ROS 1 APIs such as `rospy`, `rosgraph`, and `actionlib`, not ROS 2 discovery.

By the end you should be able to:

- Explain how nodes, topics, services, actions, parameters, and bags work.
- Distinguish registration from a live connection.
- Read the ROS interfaces in the project files and choose the correct pattern.
- Calculate message rates, control-cycle costs, and simulated versus wall time.
- Explain the E6 failure and W6 publisher investigation.
- Rebuild the mission graph and run a miniature ROS experiment without ROS installed.

Project-specific timings, excerpts and trial observations come from the supplied Module 3.1 source. The teaching models are independent explanations, not new executions of the official simulator or judge.

## 2. ROS is a communication system, not the robot's brain

Imagine a small team. One employee estimates where the robot is. Another chooses its next destination. Another translates force into eight fan duties. A referee determines whether a checkpoint qualifies.

We could combine everything in one enormous program. Instead ROS lets independently running programs exchange typed information, so each can have its own responsibility.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/ros-team.svg" alt="Separate programs cooperate through ROS" loading="lazy"></figure>
```

A **node** is a participant in the ROS graph. Our program is named `/krpc_user`. It coordinates the mission. Other nodes perform navigation, controller, fan and simulator functions.

A **message** is a structured packet. The `WrenchStamped` message includes a header and a wrench (three force and three torque components). It does not magically move the robot: a downstream node must receive it and act.

The source estimates about ten programs in the robot software team, about 25 distinct ROS APIs in the nine files, and roughly 120 lines of fake ROS. These are source-reported approximations, not a new inventory.

## 3. The four patterns: choose the tool that fits

Imagine an office with four different communication systems.

```{raw} html
<div class="hb-grid">
  <div class="hb-panel"><span class="hb-badge blue">Topic · radio</span><p>Publish continuously; connected listeners receive new samples.</p></div>
  <div class="hb-panel"><span class="hb-badge orange">Service · phone</span><p>Request and wait for a single reply.</p></div>
  <div class="hb-panel"><span class="hb-badge green">Action · taxi</span><p>Goal, progress feedback, final result, and cancel.</p></div>
  <div class="hb-panel"><span class="hb-badge">Parameter · noticeboard</span><p>Read or update a shared current value (not streaming).</p></div>
</div>
```

| Pattern | Analogy | Example | Reason |
|---|---|---|---|
| Topic | Radio station | `/ctl/wrench` | Stream fresh commands |
| Service | Phone call | `/mission/get_checkpoints` | Ask for a particular answer |
| Action | Taxi dispatch ticket | `/event/checkpoint_passed` | Track a long job while working |
| Parameter | Noticeboard | `/ib2_user/ready` | Read the current flag |

A parameter is a shared configuration mechanism, not a streaming transport. Calling the parameter server involves a request and can take time; it is not inherently nonblocking.

```{raw} html
<iframe class="m31-frame" title="Choose a ROS communication pattern" src="../_static/interactive/module-3.1/primitive-picker.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

A reusable rule: **stream → topic; ask → service; long job → action; configuration → parameter.** The chosen interface must meet actual requirements. Coordinate important one-off events carefully when the interface cannot be changed.

## 4. Topic: a radio broadcast with no recording by default

```{raw} html
<figure class="m31-figure m31-photo"><img src="../_static/images/module-3.1/photos/radio-studio.jpg" alt="A real radio broadcast studio; a late listener cannot hear a past unrecorded broadcast." loading="lazy"><figcaption>A real radio broadcast studio; a late listener cannot hear a past unrecorded broadcast. Photo: <a href="https://commons.wikimedia.org/wiki/File:Radio_Studio.jpg">Limsj</a> · CC BY-SA 4.0 <a href="https://creativecommons.org/licenses/by-sa/4.0/">license</a>; resized preview.</figcaption></figure>
```

You turn on a radio at 10:01. The presenter made an important announcement at 10:00. You cannot hear that past announcement just because you tuned in later.

That is a normal, unlatched ROS topic.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/topic-broadcast.svg" alt="A connected subscriber gets new messages" loading="lazy"></figure>
```

A publisher sends samples on a named channel. Multiple subscribers can receive messages from all active publishers, subject to connection, queue and processing behavior. A topic is neither a shared variable nor an archive.

Losing an old `/sensor_fusion/navigation` update may be tolerable if another arrives promptly. Losing the only `"Mission Start"` on `/gs/data` is different: there may never be another one.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/event-vs-stream.svg" alt="A lost sample is not the same as a lost event" loading="lazy"></figure>
```

TCPROS provides a reliable ordered byte stream while the connection is working, but does not guarantee that a callback processed a message or that a disconnected or overloaded subscriber saw it. There is no automatic application-level acknowledgement.

## 5. Latching: pin the latest message to the noticeboard

A latched publisher keeps its last published message and sends it to a newcomer when that subscriber connects. It is the latest message per latched publisher, not a history of every message. The publisher must still exist.

```{raw} html
<div class="hb-grid">
  <div class="hb-panel"><span class="hb-badge red">Unlatched publisher</span><p>1. Publish “Start”.<br>2. Subscriber connects later.<br>3. <b>Nothing is replayed.</b></p></div>
  <div class="hb-panel"><span class="hb-badge green">Latched publisher</span><p>1. Publish “State = ready”.<br>2. Subscriber connects later.<br>3. <b>Last state is sent.</b></p></div>
</div>
```

For a static map or configuration state this is convenient. For a one-time "start this mission now" event, replaying an old announcement could cause incorrect semantics unless the receiver handles identity and deduplication. The supplied project says `/gs/data` is unlatched. We cannot simply change the official interface, nor assume repeating the event is safe.

We will experiment with early publish, connection-gated publish, and a hypothetical latched publisher in Lab E.

## 6. Service: a phone call that waits for an answer

```{raw} html
<figure class="m31-figure m31-photo"><img src="../_static/images/module-3.1/photos/telephone.jpg" alt="A real Model 500 desk telephone from 1967, photographed in 2024; analogy for a request and response." loading="lazy"><figcaption>A real Model 500 desk telephone from 1967, photographed in 2024; analogy for a request and response. Photo: <a href="https://commons.wikimedia.org/wiki/File:Model_500_Telephone.jpg">Starbucks Guy</a> · CC BY-SA 4.0 <a href="https://creativecommons.org/licenses/by-sa/4.0/">license</a>; resized preview.</figcaption></figure>
```

Call the course office: "Please give me the list of checkpoints." You wait for the answer, then continue.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/service-flow.svg" alt="Service: request → wait → reply" loading="lazy"></figure>
```

```python
rospy.wait_for_service(name, timeout=WAIT_SERVICE_S)
res = proxy()
```

The first line waits for the service to be available. The second calls it. A 10 s availability wait is not automatically a 10 s response deadline. The production wrapper in `users/catkin_ws/src/krpc_user/scripts/user_template.py` is:

```python
def __call_service(self, name, proxy, retries=3):
    for attempt in range(1, retries + 1):
        try:
            rospy.wait_for_service(name, timeout=WAIT_SERVICE_S)
            res = proxy()
            rospy.loginfo('%s -> success=%s message=%s', name, res.success,
                          res.message if len(res.message) < 200 else res.message[:200] + '...')
            return res
        except Exception as exc:  # rospy.ROSException, ServiceException
            rospy.logwarn('%s attempt %d/%d failed: %s', name, attempt, retries, exc)
            if rospy.is_shutdown():
                break
    return None
```

Notice `range(1, retries + 1)` executes **3 total attempts** (1 initial call plus 2 retries), each bounded by `WAIT_SERVICE_S = 10.0` and exited immediately if `rospy.is_shutdown()` becomes true. Retrying a side-effecting request may be unsafe if the operation succeeded but the response was lost.

At 50 Hz, a control loop should issue a fresh command every:

$$
T=\frac{1}{50}=0.02\ \text{s}=20\ \text{ms}.
$$

If the same thread blocks for 1 s, approximately 50 scheduling opportunities pass without a fresh command. At 3 s, approximately 150 pass. The robot may still be acting on its last command.

Services are not inherently bad for robots: a separate thread could handle a blocking call, or the call can occur outside time-critical motion. But action semantics give our existing loop a suitable job lifecycle.

## 7. Action: a taxi order with a ticket number

```{raw} html
<figure class="m31-figure m31-photo"><img src="../_static/images/module-3.1/photos/taxis.jpg" alt="Taxis lined up in Seattle; analogy for ordering and tracking a long-running job." loading="lazy"><figcaption>Taxis lined up in Seattle; analogy for ordering and tracking a long-running job. Photo: <a href="https://commons.wikimedia.org/wiki/File:Taxis_lining_up.jpg">Jan Tik</a> · CC BY 2.0 <a href="https://creativecommons.org/licenses/by/2.0/">license</a>; resized preview.</figcaption></figure>
```

You request a taxi. You can continue working while the car is coming, check progress, cancel and eventually receive a result.

An action follows the same pattern: send a goal, receive status/feedback, collect a terminal result or request cancellation.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/action-five-topics.svg" alt="Actionlib uses five named topic channels" loading="lazy"></figure>
```

ROS 1 actionlib uses five topics under an action namespace: goal, cancel, status, feedback and result. The library tracks a goal's state. This is not an unconditional delivery guarantee or permanent history: jobs may fail, be rejected, or be preempted.

```python
client.wait_for_server(rospy.Duration(WAIT_ACTION_S))
client.send_goal(goal)
ready = client.wait_for_result(rospy.Duration(0.001))
if ready:
    res = client.get_result()
# If needed, request cancellation:
client.cancel_goal()
```

Sending a goal does not wait for completion. The 1 ms wait is a short ROS-time poll, not literally zero blocking or a hard real-time wall-clock limit. A paused simulation can affect ROS-time waits.

## 8. Why checkpoint overlap works

Source-reported first verdicts take 2.7–3.7 s, while later ones take around 0.8 s. A one-second wait is a useful illustration.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/overlap-timeline.svg" alt="One-second verdict: block or keep controlling?" loading="lazy"></figure>
```

If our 50 Hz loop waits for the verdict for one second, it misses approximately 50 scheduling opportunities. Instead, it can send the action goal, keep updating the control and navigation state, and check the result each cycle.

For a simplified budget using the same time basis:

$$
\frac{1\ \text{ms}}{20\ \text{ms}}\times100=5\%.
$$

That nominally leaves 19 ms for other work if a poll really takes 1 ms. Real callback and scheduling overhead are not included.

```{raw} html
<iframe class="m31-frame" title="Service vs action: control-cycle budget" src="../_static/interactive/module-3.1/loop-budget.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This enables v2.3's overlap feature. But reporting while controlling is not permission to leave a checkpoint before the required judge evaluation. Continue or change motion only when the state machine and competition rules permit it.

## 9. Preemption and cancellation: ask, then verify

Imagine you cancel your taxi because you ordered a different one. You should confirm the first cancellation rather than assume the driver stopped.

```{raw} html
<div class="hb-card"><div class="hb-title">Cancellation is a request, not a completed stop</div><div class="m12-steps"><div class="m12-step"><b class="red">Request</b><br><span class="hb-caption">cancel_goal()</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Wait</b><br><span class="hb-caption">Terminal state</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Verify</b><br><span class="hb-caption">Safe handoff</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">New goal</b><br><span class="hb-caption">Send job</span></div></div></div>
```

The original source reports E2: JAXA's controller checks `isPreemptRequested`. A new goal can preempt the current one under the server policy. However `SimpleActionClient.send_goal` does not itself send a cancellation of a previously tracked goal.

The source describes `keep_pose_release` interfering about 8 ms after the first command and v1.5 retrying. E1 taught another lesson: `cancel_goal()` sends a request and returns while the goal may still be running.

A clean handoff:

1. Request cancellation.
2. Wait for the expected terminal state, with a bounded failure policy.
3. Verify the controller is safe to hand over.
4. Send the next job.

A terminal software state is not automatically proof that physical actuators have stopped. Check the controller's actual contract.

Here are the verbatim action-lifecycle helpers and `/ib2_user/stop` service handler from `users/catkin_ws/src/krpc_user/scripts/user_template.py`:

```python
def __send_move(self, position, quaternion):
    target = PoseStamped()
    target.header.frame_id = 'iss_body'
    target.header.stamp = rospy.Time.now()
    target.pose.position.x, target.pose.position.y, target.pose.position.z = position
    (target.pose.orientation.x, target.pose.orientation.y,
     target.pose.orientation.z, target.pose.orientation.w) = quaternion
    goal = CtlCommandGoal(target=target, type=CtlStatusType(type=CtlStatusType.MOVE_TO_ABSOLUTE_TARGET))
    self.__command.send_goal(goal)
    self.__action_active = True

def __action_done(self):
    """Poll the move action briefly. Returns its result type, or None while running."""
    if not self.__action_active:
        return CtlCommandResult.TERMINATE_SUCCESS
    if self.__command.wait_for_result(rospy.Duration(0.01)):
        self.__action_active = False
        res = self.__command.get_result()
        return res.type if res is not None else CtlCommandResult.TERMINATE_ABORTED
    return None

def __cancel_move(self):
    """Cancel the running move and WAIT until it has really ended (lesson from E1)."""
    if not self.__action_active:
        return True
    self.__command.cancel_goal()
    ok = self.__command.wait_for_result(rospy.Duration(CANCEL_WAIT_S))
    self.__action_active = False
    if not ok:
        rospy.logwarn('cancel did not complete within %.0f s', CANCEL_WAIT_S)
    return ok
```

```python
def __stop_processing(self, request):
    try:
        self.__stop_requested = True
        if self.__fan.active:
            self.__fan.release()
        if self.__action_active:
            self.__command.cancel_goal()
            self.__command.wait_for_result(rospy.Duration(CANCEL_WAIT_S))
            self.__action_active = False
        rospy.loginfo('finish processing')
        return StopProcessingUserNodeResponse(result=StopProcessingUserNodeResponse.SUCCESS)
    except Exception as exc:
        rospy.logerr('stop processing failed: %s', exc)
        return StopProcessingUserNodeResponse(result=StopProcessingUserNodeResponse.ERROR)
```

Notice the exact frame (`'iss_body'`), the command type (`CtlStatusType.MOVE_TO_ABSOLUTE_TARGET`), the 10 ms non-blocking poll (`rospy.Duration(0.01)`), the bounded cancel wait (`CANCEL_WAIT_S = 10.0`), and the mandatory `StopProcessingUserNodeResponse` return values (`SUCCESS = 0`, `ERROR = 255`).

## 10. Parameters and the other tools

```python
rospy.set_param('/ib2_user/ready', True)
```

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/parameter-board.svg" alt="Parameter server: one current value" loading="lazy"></figure>
```

A node can retrieve the current boolean later. The value may outlive the node that set it while the parameter server remains available, so stale readiness is possible. Reset it according to the platform's contract.

Two additional tools are not extra communication primitives:

- **rosbag** records selected messages for later analysis and replay; it cannot record packets it never received.
- **`/rosout`** is the shared ROS log topic.

## 11. Master: the directory, not the message highway

Imagine reception gives you your colleague's extension. After you call the colleague, reception is no longer part of the conversation.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/master-direct.svg" alt="Directory access and payload are different" loading="lazy"></figure>
```

The master maintains registrations of publishers, subscribers and services; it helps with discovery and hosts the parameter server. The actual topic/service payload normally travels directly between the nodes.

If the master dies, established healthy connections may continue as long as they remain established. New discovery, parameter operations and some reconnection paths may fail. The robot as a whole is not guaranteed to keep functioning.

## 12. Registration is not connection

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/connection-lifecycle.svg" alt="TCPROS: registration, negotiation, data" loading="lazy"></figure>
```

In a typical TCPROS connection:

1. A publisher registers its topic and XML-RPC address.
2. A subscriber registers interest. The master returns existing publisher addresses or notifies subscribers of new publishers through publisherUpdate.
3. The **subscriber** contacts the publisher's XML-RPC API using requestTopic to negotiate transport.
4. They connect via TCPROS and exchange headers.
5. The publisher sends message data directly to the subscriber.

The registration order can differ. The master does not itself establish the TCPROS data connection. It does not normally give subscriber addresses to a publisher to make the publisher initiate that connection.

```{raw} html
<div class="hb-grid">
  <div class="hb-panel"><span class="hb-badge red">Registered only</span><p>Master lists the judge.<br>Transport not established.<br><b>Not ready to receive.</b></p></div>
  <div class="hb-panel"><span class="hb-badge green">Registered + connected</span><p>Master lists the judge.<br>Live transport reported.<br><b>Ready at inspection time.</b></p></div>
</div>
```

A directory entry can be correct while the actual connection is not established. That is the dangerous window for a one-off event.

## 13. E6: the broadcast nobody heard

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/e6-timeline.svg" alt="E6: a 3.660-second connection gap" loading="lazy"></figure>
```

According to the supplied E6 log:

- 16:11:18.996: the API node sent "Mission Start" on /gs/data. The judge was registered, but its transport connection was not ready.
- 16:11:22.656: the judge connected.

Subtract the seconds and milliseconds:

$$
22.656-18.996=3.660\ \text{s}.
$$

At a hypothetical 50 events/s on the same time basis, this spans 183 periods. But Mission Start was not a 50 Hz stream: one message was sent, and no replacement arrived automatically.

The source reports 9 of 12 checkpoints at Lv3 and arrival at the goal at 256.3 s, yet a score of zero. No result.json, empty data.log, and a 600 s watchdog. Subsequent reports were rejected as before mission start.

```{raw} html
<div class="hb-grid">
  <div class="hb-panel"><span class="hb-badge green">Physical mission</span><p>9 of 12 checkpoints at Lv3.<br>Goal reached at <b>256.3 s</b>.</p></div>
  <div class="hb-panel"><span class="hb-badge red">Judge state</span><p>Mission Start not received.<br><b>Score 0; no result file.</b></p></div>
</div>
```

Imagine submitting every answer in an examination, only to discover the exam system never registered your session start. Your answers may be excellent, but the system cannot grade them as part of that session.

## 14. Two questions, three XML-RPC operations

```{raw} html
<div class="hb-card"><div class="hb-title">Three API operations answer two readiness questions</div><div class="m12-steps"><div class="m12-step"><b class="orange">getSystemState</b><br><span class="hb-caption">Registered judges</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">lookupNode</b><br><span class="hb-caption">Publisher URI</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">getBusInfo</b><br><span class="hb-caption">Connected peers</span></div></div></div>
```

The v1.4 gate in judge_link.py asks:

- getSystemState(): who registered interest? The returned tables contain publishers, subscribers and services.
- lookupNode(API_NODE): what XML-RPC address belongs to the publisher?
- getBusInfo(caller_id): which actual transport connections does that node report?

```python
master = rosgraph.Master(caller_id)
_, subs, _ = master.getSystemState()
uri = master.lookupNode(API_NODE)
code, msg, rows = ServerProxy(uri).getBusInfo(caller_id)
```

Here we inspect the publisher of /gs/data. The source excerpt uses a name test for registered judges and collects peers on the target topic.

```{raw} html
<div class="hb-card"><div class="hb-title">Transport bus row fields (illustrative)</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">0 · Conn ID</span><p>opaque</p></div><div class="hb-panel"><span class="hb-badge blue">1 · Peer ID</span><p>name / URI</p></div><div class="hb-panel"><span class="hb-badge blue">2 · Direction</span><p>o (outbound)</p></div><div class="hb-panel"><span class="hb-badge blue">3 · Transport</span><p>TCPROS</p></div><div class="hb-panel"><span class="hb-badge blue">4 · Topic</span><p>/gs/data</p></div><div class="hb-panel"><span class="hb-badge green">5 · Connected</span><p>True*</p></div></div><p class="hb-caption">*Connected flag may vary by implementation; additional fields may follow.</p></div>
```

The basic documented fields include connection ID, destination identifier, direction, transport, topic and connected status (where provided); implementations may append data. The destination is not guaranteed to be a node name; it may be an XML-RPC URI or other peer identifier. Verify the actual response and normalize the identifier.

Defensive teaching pseudocode, not a claim about the submission:

```python
# Normalize peer identifiers to known registered node names.
if code != 1:
    return UNKNOWN
connected = {
    peer_name(row[1])
    for row in rows
    if len(row) >= 6
    and row[2] in ('o', 'b')
    and row[4] == '/gs/data'
    and row[5] is True
}
missing = registered_judges - connected
return bool(registered_judges) and not missing
```

If the implementation lacks a connected flag, handle its documented transport status rather than treating every row as ready. The inspection is a transport snapshot, not proof of application-level receipt; a connection can fail after inspection. An application acknowledgement would be needed to confirm processing if the official interface supported one.

The check uses connection bookkeeping, not simulator truth. Use only interfaces and behavior authorized by competition rules.

## 15. The bounded gate: wait intelligently, not forever

If the judge is registered, it may be initializing slowly. Give it a longer chance to connect. If no judge is visible, the source waits more briefly rather than stall a judge-less environment.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/gate-decision.svg" alt="Bound the wait, then report the outcome" loading="lazy"></figure>
```

| Situation | Source policy |
|---|---|
| Judge registered but not connected | Up to 45 s |
| No judge visible or check failed | Short 5 s fallback; verify implementation |
| Every expected judge connected | Announce start |
| Budget expires | Warn and follow source fallback |

If the judge connects after 10 s and registration is immediately visible, a 45 s budget leaves 35 s of headroom. A 60 s delay lies outside that budget.

```{raw} html
<iframe class="m31-frame" title="Experiment: registration versus transport readiness" src="../_static/interactive/module-3.1/gate-simulator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The source reports dry runs at connection delays 0, 3.7, 10 and 30 s scored, while 60 s was lost. The widget uses simplified polling and deadline equality rules; a real boundary is implementation dependent.

## 16. One message starts the judge's clock

```{raw} html
<div class="hb-card"><div class="hb-title">A single received event initializes judge timing</div><div class="m12-steps"><div class="m12-step"><b class="blue">API node</b><br><span class="hb-caption">Send start</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Transport</b><br><span class="hb-caption">Deliver event</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Judge</b><br><span class="hb-caption">Enable mission &amp; clock</span></div></div></div>
```

C1 (2026-12-08), as described in the supplied material, exercised the shipped judge.py with fake ROS. The judge started its mission clock only when the "Mission Start" string arrived on /gs/data. The source also notes commented-out early movement detection. This package has not independently obtained or executed that judge.

Distinguish the platform service response that initiates the mission procedure from actual reception of the event that initializes the judge's measured mission state. A missed start event can leave the judge waiting while the robot moves.

The gate's purpose is to prevent broken runs, not exploit the clock. Follow the competition's actual start, movement and finish rules; lack of an enforcement check is not permission to move early.

## 17. Two publishers: does the faster one win?

Suppose ours sends 50 wrench messages/s and another sends 200. With ideal delivery over one second:

$$
N=50+200=250,
\qquad p_{ours}=\frac{50}{250}=20\%.
$$

$$
p_{other}=\frac{200}{250}=80\%.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">50 + 200 = 250 ideal messages per second</div><div class="m12-barlabel"><span>Our node (50 Hz)</span><b>20%</b></div><div class="m12-track"><div style="background:#2563eb;width:20%"></div></div><div class="m12-barlabel"><span>Other node (200 Hz)</span><b>80%</b></div><div class="m12-track"><div style="background:#d97706;width:80%"></div></div><p class="hb-caption">Message-count ratio is 1 : 4, not time ownership. Assumes ideal delivery.</p></div>
```

That is a 1:4 message-count ratio. At 200 vs 200 Hz, each ideally contributes half. ROS does not choose a topic owner by publication rate. Both streams arrive interleaved, with no global ordering guarantee between publishers.

**Important:** the ratio is a fraction of published (or ideally delivered) samples, not necessarily a fraction of actuation time or commands consumed. A latest-value reader can sample at a fixed rate. Relative phase, queue and arrival times determine which command is active at a particular read.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/latest-consumer.svg" alt="Consumer phase can change which command is read" loading="lazy"></figure>
```

Example: ours at 0, 20, 40 ms; the other at 2, 7, 12, 17, 22, 27, 32, 37 ms. A reader at 1, 21, 41 ms sees ours every time; a reader at 19, 39, 59 ms sees the other every time despite the same ideal 1:4 count ratio.

```{raw} html
<iframe class="m31-frame" title="Two publishers and a latest-value consumer" src="../_static/interactive/module-3.1/publisher-simulator.html" height="900" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The mechanism is plausible. Establishing the cause requires evidence that the second publisher was actually active.

## 18. Why keep only one outgoing wrench in the queue?

Imagine that the robot needs "brake now" but the sender still has unsent "accelerate" commands in its outbox.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/queue-one.svg" alt="Queue capacity changes which unsent items remain" loading="lazy"></figure>
```

```python
self.pub = rospy.Publisher(
    '/ctl/wrench', WrenchStamped, queue_size=1)
```

The asynchronous publisher-side queue is bounded to one waiting item. Under overload, old unsent items can be discarded in favor of newer ones. This does not eliminate transport buffers, packets in flight, subscriber queues, callback delay or every stale command.

In our deliberately simplified model, five commands are generated before a link can accept another. Capacity one keeps command 5. Capacity three keeps 3, 4, 5 and may send the older command first.

```{raw} html
<iframe class="m31-frame" title="What survives in a bounded waiting queue?" src="../_static/interactive/module-3.1/queue-simulator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

A sensible queue helps freshness. It does not guarantee real-time delivery.

## 19. W6: the hypothesis that a publisher table challenged

The source describes a suspicious web-run disturbance. The team considered whether an unexpected node was competing with our wrench stream. The 50-versus-200 calculation made the mechanism plausible.

```{raw} html
<div class="hb-card"><div class="hb-title">W6: hypothesis &rarr; record &rarr; conclusion</div><div class="m12-steps"><div class="m12-step"><b class="orange">Hypothesis</b><br><span class="hb-caption">Rogue publisher</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Probe</b><br><span class="hb-caption">Count callerid</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Evidence</b><br><span class="hb-caption">Two known nodes</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Interpret</b><br><span class="hb-caption">No rogue recorded</span></div></div></div>
```

The investigation used probe_bag.py and publishers.txt. The supplied results show only /krpc_user and /ctl_only as publishers on /ctl/wrench in the observed records. During fan-mode legs /ctl_only was reported silent. Our duty reportedly peaked at 0.975 with no fan-mode saturation.

No recorded rogue third publisher was found. The supplied interpretation instead points to gravity pulses and hand-back while moving (Modules 2.6–2.7). Neither that cause nor the actual bag is independently reproduced here; absence from a recording cannot exclude messages outside its coverage.

**The lesson: test the premise before optimizing for a plausible mechanism.**

```{raw} html
<figure class="m31-figure m31-photo"><img src="../_static/images/module-3.1/photos/onishi-intball2.jpg" alt="JAXA astronaut Takuya Onishi monitors Int-Ball2 in Kibo, 26 March 2025. This is not a photograph of the W6 test." loading="lazy"><figcaption>JAXA astronaut Takuya Onishi monitors Int-Ball2 in Kibo, 26 March 2025. This is not a photograph of the W6 test. Photo: <a href="https://commons.wikimedia.org/wiki/File:Astronaut_Takuya_Onishi_monitors_the_Japanese_Experiment_Module_Internal_Ball_Camera_2_(iss072e859359).jpg">NASA Johnson Space Center, iss072e859359</a> · Public domain (NASA); resized copy.</figcaption></figure>
```

## 20. How rosbag answers “who said that?”

Think of a CCTV archive with a camera identifier on each recorded frame. You can separate footage by camera.

```{raw} html
<div class="hb-grid">
  <div class="hb-panel"><span class="hb-badge blue">Payload</span><p>topic = <code>/ctl/wrench</code><br>time = recorded stamp<br>data = <code>WrenchStamped</code></p></div>
  <div class="hb-panel"><span class="hb-badge green">Connection metadata</span><p>callerid = <code>/krpc_user</code><br>type / connection fields<br>Count (topic, callerid) pairs</p></div>
</div>
```

```python
from collections import Counter
counts = Counter()
for topic, msg, t, hdr in bag.read_messages(
    return_connection_header=True, raw=True
):
    counts[(topic, hdr.get('callerid', '?'))] += 1
```

The connection header is metadata associated with a recorded connection. The callerid field normally identifies the publishing node. Without requesting the header, a standard topic/payload/timestamp read does not directly expose it. Raw mode avoids ordinary message deserialization; it is not necessary for obtaining the header itself.

For a toy capture, not a W6 log, imagine 50 /krpc_user messages and 200 /ctl_only messages on /ctl/wrench. The table contains two keys. The same publisher may also produce other topics, so filter the relevant interval and topic. Keep unknown IDs explicit.

```{raw} html
<iframe class="m31-frame" title="Inspect an illustrative bag count table" src="../_static/interactive/module-3.1/bag-counter.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The recorder's sample is evidence of what it received, not authenticated proof of who operated a node or guaranteed proof of delivery to another subscriber.

## 21. Two clocks: simulation time and real time

When the simulator runs slowly, a real second is not a simulated second.

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/two-clocks.svg" alt="100 simulated seconds at RTF 0.36" loading="lazy"></figure>
```

- rospy.get_time() / rospy.Time.now(): ROS time; if /use_sim_time is enabled and /clock available, this is simulated time. Otherwise ROS time normally follows system time.
- time.time(): wall clock; may jump if system time is adjusted. Use a monotonic clock for elapsed real-time deadlines where appropriate.
- Real-time factor (RTF) = simulated elapsed seconds / wall elapsed seconds.

$$
r=\frac{\Delta t_{sim}}{\Delta t_{wall}},
\qquad \Delta t_{wall}=\frac{\Delta t_{sim}}{r}.
$$

The source observations suggest web RTF ≈ 0.36, local Docker ≈ 0.5. For 100 simulated seconds at constant 0.36 RTF:

$$
100/0.36=277.78\ \text{wall seconds}
=4\ \text{min}\ 37.78\ \text{s}.
$$

A 50 Hz loop scheduled in simulated time corresponds ideally to 18 updates per wall second. The 20 Hz fake navigation stream has a 0.05 simulated-second period.

```{raw} html
<iframe class="m31-frame" title="Convert ROS time and wall time" src="../_static/interactive/module-3.1/clock-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The source observed 22–27 judge samples rather than 30 and suggests mixed clock bases. Sample count alone cannot establish that. If 30 Hz is scheduled in simulated time, a 1 wall-second hold at RTF 0.36 gives 30 × 0.36 ≈ 10.8 samples, not 22–27. Actual hold duration, timestamp basis, sample source and scheduler must be checked. Treat the original explanation as a hypothesis.

The startup probe logs wall/ROS ratio, the reciprocal of RTF when elapsed times are positive. At 0.36 RTF, wall/ROS ≈ 2.78.

## 22. Threading: why the navigation snapshot needs a lock

Imagine a writer changes X and Y while another employee reads them. The reader could combine an older X and newer Y.

```{raw} html
<div class="hb-card"><div class="hb-title">Read and write a coherent navigation snapshot</div><div class="m12-steps"><div class="m12-step"><b class="blue">Nav callback</b><br><span class="hb-caption">Write new data</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Lock + snapshot</b><br><span class="hb-caption">Short critical section</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Control loop</b><br><span class="hb-caption">Read consistent pose</span></div></div><p class="hb-caption">Avoid long blocking work while holding the lock.</p></div>
```

The source describes navigation callbacks, a start callback driving the mission, and a startup-probe daemon. These are three logical concurrent roles, not necessarily the entire thread count: ROS 1 may spawn additional threads.

```python
# Teaching snapshot pattern
with self.__nav_lock:
    self.__nav = new_navigation_snapshot

with self.__nav_lock:
    pose = copy_navigation(self.__nav)
```

Hold the lock briefly when updating/copying a coherent snapshot, not during a long service call. Here are the verbatim navigation callback and snapshot readers from `users/catkin_ws/src/krpc_user/scripts/user_template.py`:

```python
def __callback_nav(self, msg):
    p = msg.pose.pose.position
    o = msg.pose.pose.orientation
    v = msg.twist.linear
    w = msg.twist.angular
    now = rospy.get_time()
    with self.__nav_lock:
        self.__nav = ([p.x, p.y, p.z], [o.x, o.y, o.z, o.w],
                      [v.x, v.y, v.z], [w.x, w.y, w.z])
        self.__nav_stamp = now
        self.__nav_hist.append((now, self.__nav[0], self.__nav[1]))
        while self.__nav_hist and now - self.__nav_hist[0][0] > 2.0:
            self.__nav_hist.popleft()
    if not self.__mission_started:
        self.__fan.note_velocity([v.x, v.y, v.z])     # docked and still: learns the nav velocity bias

def __fan_nav(self):
    with self.__nav_lock:
        if self.__nav is None:
            return None
        return self.__nav[0], self.__nav[1], self.__nav[2], self.__nav[3], self.__nav_stamp

def __pose(self):
    """Latest (position, quaternion, velocity, angular velocity), or None if stale."""
    with self.__nav_lock:
        nav, stamp = self.__nav, self.__nav_stamp
    if nav is None or stamp is None or rospy.get_time() - stamp > NAV_STALE_S:
        return None
    return nav
```

Notice three defensive choices: the lock wraps only the tuple/deque swap, `self.__nav_hist` trims anything older than `2.0 s`, and `__pose()` rejects data older than `NAV_STALE_S = 1.0`. Before Mission Start, `note_velocity()` captures docked samples outside the lock to estimate the navigation velocity bias. The startup probe polls separately every `0.2 s` for up to `180 s`.

## 23. Read the code: our ROS interface map

Verbatim ROS imports and `UserTemplate.__init__()` setup from `users/catkin_ws/src/krpc_user/scripts/user_template.py` (showing the exact message/service types and the three `# DO NOT REMOVE THIS LINE` platform hooks):

```python
import rospy  # noqa: E402
import actionlib  # noqa: E402
from platform_msgs.msg import UserLogic  # noqa: E402
from platform_msgs.srv import StopProcessingUserNode, StopProcessingUserNodeResponse  # noqa: E402
from geometry_msgs.msg import PoseStamped  # noqa: E402
from krpc_ib2_msgs.srv import MissionStart, MissionFinished, CheckPoints  # noqa: E402
from krpc_ib2_msgs.msg import CheckpointPassedAction, CheckpointPassedGoal  # noqa: E402
from ib2_msgs.msg import CtlCommandAction, CtlCommandGoal, CtlCommandResult, CtlStatusType  # noqa: E402
from ib2_msgs.msg import Navigation  # noqa: E402

class UserTemplate:

    def __init__(self):
        rospy.init_node('krpc_user')
        # v1.4.1: logging only. Times when the judge connects to /gs/data.
        self.__probe = startup_probe.StartupProbe(rospy.get_name())

        # Action clients
        self.__command = actionlib.SimpleActionClient('/ctl/command', CtlCommandAction)
        self.__checkpoint_client = actionlib.SimpleActionClient('/event/checkpoint_passed', CheckpointPassedAction)

        # Service clients
        self.__mission_start = rospy.ServiceProxy('/event/mission_start', MissionStart)
        self.__mission_finished = rospy.ServiceProxy('/event/mission_finished', MissionFinished)
        self.__checkpoints = rospy.ServiceProxy('/mission/get_checkpoints', CheckPoints)

        # Navigation (our pose, the same topic the judge reads)
        self.__nav_lock = threading.Lock()
        self.__nav = None
        self.__nav_stamp = None
        self.__nav_hist = deque()
        ...
        self.__fan = fanmode.FanPilot(self.__command, self.__checkpoint_client, self.__fan_nav)
        self.__subscriber_nav = rospy.Subscriber('/sensor_fusion/navigation', Navigation, self.__callback_nav)

        # Subscriber
        self.__subscriber_start = rospy.Subscriber('/ib2_user/start', UserLogic, self.__callback_start)  # DO NOT REMOVE THIS LINE

        # Service server
        self.__stop_processing_server = rospy.Service('/ib2_user/stop', StopProcessingUserNode, self.__stop_processing) # DO NOT REMOVE THIS LINE
        rospy.set_param('/ib2_user/ready', True) # DO NOT REMOVE THIS LINE
        rospy.loginfo('krpc_user %s ready', VERSION)
```

```{raw} html
<div class="hb-grid">
  <div class="hb-panel"><span class="hb-badge blue">Consume topics</span><p><code>/ib2_user/start</code><br><code>/sensor_fusion/navigation</code></p></div>
  <div class="hb-panel"><span class="hb-badge green">Consume actions</span><p><code>/ctl/command</code><br><code>/event/checkpoint_passed</code></p></div>
  <div class="hb-panel"><span class="hb-badge orange">Consume services</span><p><code>get_checkpoints</code>, <code>mission_start</code><br><code>mission_finished</code></p></div>
  <div class="hb-panel"><span class="hb-badge">Offer / write</span><p><code>/ib2_user/stop</code> (service)<br><code>/ib2_user/ready</code> (parameter)</p></div>
</div>
```

| Interface | Our role | If missing |
|---|---|---|
| init_node | Join ROS with name | Node setup fails |
| /ctl/command | Action client | Cannot request official goals |
| /event/checkpoint_passed | Action client | Cannot obtain verdict |
| /event/mission_start | Service client | Cannot initiate normally |
| /event/mission_finished | Service client | Cannot finish normally |
| /mission/get_checkpoints | Service client | No official course data |
| /sensor_fusion/navigation | Subscriber | No navigation; source says 5 s wait abort |
| /ib2_user/start | Subscriber | Mission may never begin |
| /ib2_user/stop | Service server | No clean stop reply |
| /ib2_user/ready | Parameter writer | Platform may not see readiness |

run() calls rospy.spin() to keep the process alive while callbacks dispatch. It does not force all callbacks into one sequential main loop.

Start is a topic because the platform broadcasts the go signal; stop is a service because the platform expects a success/error response. The response is only as meaningful as the cleanup implementation.

## 24. Read the code: fan mode, watchdog and startup probe

```python
self.pub = rospy.Publisher('/ctl/wrench', WrenchStamped,
                           queue_size=1)
self.status_sub = rospy.Subscriber(
    '/ctl/status', CtlStatus, self._on_status)

def _on_status(self, msg):
    self.status = msg.type.type
    self.status_t = rospy.get_time()
```

The wrench topic sends commands. The status topic indicates the controller state. The supplied _watch_status checks at 50 Hz and can re-send STAND_BY if the official controller wakes, with a bounded re-engage budget of eight. Status freshness is important; a status field is not a direct actuator measurement.

```{raw} html
<div class="hb-card"><div class="hb-title">Fan-mode status watchdog</div><div class="m12-steps"><div class="m12-step"><b class="blue">Read status</b><br><span class="hb-caption">/ctl/status</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Check state</b><br><span class="hb-caption">Standby?</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Re-engage</b><br><span class="hb-caption">If permitted</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Bound retry</b><br><span class="hb-caption">Budget: 8</span></div></div><p class="hb-caption">Source-reported control loop checks status at 50 Hz.</p></div>
```

The checkpoint action poll in fanmode.py sends the goal and checks its result with a 1 ms ROS-time timeout. The startup_probe.py daemon observes startup independently and should not block or advance the simulation.

Below are the verbatim wrench publisher and standby watchdog from `users/catkin_ws/src/krpc_user/scripts/fanmode.py`:

```python
def _publish(self, F, T):
    msg = WrenchStamped()
    msg.header.stamp = rospy.Time.now()
    msg.header.frame_id = 'body'
    msg.wrench.force.x, msg.wrench.force.y, msg.wrench.force.z = F
    msg.wrench.torque.x, msg.wrench.torque.y, msg.wrench.torque.z = T
    self.pub.publish(msg)

def _watch_status(self, now):
    if self.status is None or self.status == CtlStatusType.STAND_BY:
        return
    if now - self.last_reengage < REENGAGE_GAP_S:
        return
    self.reengages += 1
    self.last_reengage = now
    rospy.logwarn('fan mode: JAXA controller woke up (status %d); standby again (%d)', self.status, self.reengages)
    if self.reengages > MAX_REENGAGE:
        raise FanAbort('standby keeps being overridden')
    self._ctl_goal(CtlStatusType.STAND_BY)
```

Notice `frame_id = 'body'` on `/ctl/wrench` (publishing in `iss_body` would send forces along the wrong axes whenever the robot turns) and `MAX_REENGAGE = 8`. *(Note: `REENGAGE_GAP_S` is `0.5 s` in v2.6; the live workspace `fanmode.py` tunes it to `0.15 s` in post-v2.6 v2.7 experiments.)*

## 25. Read the code: fake ROS on a laptop

The supplied dry_run.install_fakes replaces the small subset of ROS APIs with Python equivalents.

```python
rospy = types.ModuleType("rospy")
rospy.get_time = lambda: WORLD.t
rospy.Subscriber = lambda topic, typ, cb: (
    WORLD.subs.__setitem__(topic, cb))
rospy.Service = lambda name, typ, cb: (
    WORLD.services.__setitem__("server:" + name, cb))

class Rate:
    def sleep(self):
        WORLD.step(self.dt)

def ros_sleep(_s):
    time.sleep(0.002)
```

```{raw} html
<div class="hb-grid">
  <div class="hb-panel"><span class="hb-badge green">Main Rate.sleep()</span><p>Advance <code>WORLD.t</code> by <code>dt</code>.<br>50 Hz &rarr; 0.02 s / step.<br>100 steps &rarr; 2 s.</p></div>
  <div class="hb-panel"><span class="hb-badge blue">Background rospy.sleep()</span><p>Yield / real sleep only.<br>Does not advance <code>WORLD.t</code>.<br>Probe cannot move the world.</p></div>
</div>
```

At fake 50 Hz, 100 main Rate.sleep() calls advance fake time by 100 × 0.02 = 2 s. Background sleeps let another thread run, but do not step the world. Otherwise the daemon could unexpectedly advance the simulation between control decisions.

The excerpt is not complete ROS emulation. Its topic-keyed dictionary would overwrite a second subscriber callback on the same key unless the full fake handles that elsewhere. Our independent Lab E model demonstrates key semantics without pretending to implement all ROS behavior.

Verbatim `Publisher`, `SimpleActionClient`, and module registration from `users/catkin_ws/src/krpc_user/tests/dry_run.py`:

```python
class Publisher(object):
    def __init__(self, topic, _type, queue_size=1):
        self.topic = topic

    def publish(self, msg):
        if self.topic == "/ctl/wrench":
            f, t = msg.wrench.force, msg.wrench.torque
            WORLD.on_wrench([f.x, f.y, f.z], [t.x, t.y, t.z])
rospy.Publisher = Publisher

def ros_sleep(_s):
    # Background threads (startup probe) poll in real time; they never
    # advance the fake clock, which only the main flow steps.
    if WORLD.shutdown:
        raise ROSInterruptException()
    time.sleep(0.002)
rospy.sleep = ros_sleep
sys.modules["rospy"] = rospy

class SimpleActionClient(object):
    def __init__(self, name, _type):
        self.name = name
        self.cp_result = None

    def send_goal(self, goal):
        if self.name == "/ctl/command":
            WORLD.ctl_goal(goal)
        else:
            ok, message = WORLD.judge_report(goal.checkpoint_id)
            if ok is None:
                self.pending = True
                WORLD.start_eval(goal.checkpoint_id, message, self)
            else:
                self.pending = False
                self.cp_result = Msg(success=ok, message=message)

    def wait_for_result(self, timeout=None):
        if self._done():
            return True
        end = WORLD.t + (timeout.to_sec() if timeout is not None else 1e9)
        while WORLD.t < end and not WORLD.shutdown:
            WORLD.step(World.DT)
            if self._done():
                return True
        return self._done()
```

Because `dry_run.py` populates `sys.modules["rospy"]` and `sys.modules["actionlib"]` **before** importing `user_template.py`, the exact unmodified flight code runs identically on a laptop without ROS installed.

```{raw} html
<iframe class="m31-frame" title="Which sleep advances the fake world?" src="../_static/interactive/module-3.1/fake-clock-simulator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 26. Draw the full mission graph

```{raw} html
<figure class="m31-figure"><img src="../_static/images/module-3.1/mission-graph.svg" alt="KiboRPC mission communication (high-level)" loading="lazy"></figure>
```

1. Start and navigation topics feed our node.
2. Our body-frame wrench streams to fsm at 50 Hz.
3. fsm → /ctl/duty → prop → thr → Gazebo translates commands into motion.
4. /ctl/command provides the official controller action and /ctl/status returns controller status.
5. Requests to krpc_api_node obtain checkpoints, start/finish the mission and report checkpoints through an action.
6. One critical topic edge is krpc_api_node → kibo_rpc_judge on /gs/data.

The source graph is a high-level architecture, not a literal rqt_graph export. Actions expand to five topics and services have request/reply transports; grouping here is deliberate.

## 27. Numerical reference sheet

| Quantity | Value or relationship |
|---|---|
| Our wrench rate | 50 Hz → 20 ms |
| JAXA control rate (source) | ~200 Hz → 5 ms |
| Dry-run nav rate | 20 Hz → 50 ms |
| Judge sampling (source) | ~30 Hz; web 22–27 samples |
| Ideal 50 vs 200 Hz | 250 messages/s; 20% vs 80% |
| E6 connection gap | 3.660 s |
| Gate waits | 45 s / 5 s |
| Probe interval / give-up | 0.2 s / 180 s |
| Service-start latency | up to ~3 s; L1 clocks 225.4 vs 222.3 s differ by 3.1 s |
| Checkpoint verdict | first 2.7–3.7 s; later ~0.8 s (source) |
| RTF | web ~0.36; Docker ~0.5 |
| Poll budget | 1 ms nominal ROS timeout ≈ 5% of 20 ms |

The L1 timer difference is an observation, not proof of a particular service duration or fixed offset. Compare starting events and time bases.

## 28. Practical labs A–F

Complete each lab before opening its solution. The Python exercise requires only the standard library.

### Lab A — Map the ROS surface

From memory list the interfaces, primitive, direction (offer or consume), and what breaks if absent. Check against Section 23 and the actual repository.

```{raw} html
<iframe class="m31-frame" title="Lab A — Interface map" src="../_static/interactive/module-3.1/lab-a.html" height="220" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — Rebuild the graph

Draw the command pipeline and judge path. Mark senders and receivers. Identify the one-off message that can invalidate the run.

```{raw} html
<iframe class="m31-frame" title="Lab B — Graph" src="../_static/interactive/module-3.1/lab-b.html" height="220" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — Choose the pattern

Choose topic, service, action, parameter, or rosbag for: (1) 50 Hz fan commands, (2) fetch checkpoints, (3) grade a checkpoint while controlling, (4) set ready, (5) shutdown with reply, (6) announce mission start, (7) long cancellable pose movement, (8) record messages.

```{raw} html
<iframe class="m31-frame" title="Lab C — Patterns" src="../_static/interactive/module-3.1/lab-c.html" height="220" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — E6 calculation and gate

Compute the gap, explain why registration alone failed, justify the two bounded wait budgets and describe the absent-judge fallback.

```{raw} html
<iframe class="m31-frame" title="Lab D — E6 gate" src="../_static/interactive/module-3.1/lab-d.html" height="220" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E — Reproduce E6 in Python

Run python tools/mini_ros_lab.py from the extracted package. Register then connect a subscriber and verify early loss, gated success, and latching. The model additionally tests multiple publishers, disconnection, counts and arithmetic.

```{raw} html
<iframe class="m31-frame" title="Mini ROS: reproduce the start-message race" src="../_static/interactive/module-3.1/mini-ros.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m31-frame" title="Lab E — Mini ROS" src="../_static/interactive/module-3.1/lab-e.html" height="220" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F — Read the probe

Explain how a bag's connection header enables per-topic publisher counts and what such a report cannot establish.

```{raw} html
<iframe class="m31-frame" title="Lab F — Probe" src="../_static/interactive/module-3.1/lab-f.html" height="220" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 29. Checkpoint quiz

Eight original-objective questions and two review questions about consumer sampling and clocks. Answer each before revealing the solution.

```{raw} html
<iframe class="m31-frame" title="Checkpoint quiz — reveal after answering" src="../_static/interactive/module-3.1/checkpoint-quiz.html" height="1000" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 30. Glossary and further reading

| Term | Meaning |
|---|---|
| Node | Participant in ROS graph |
| Master | Directory, not a payload relay |
| Topic / message | Named stream / typed data |
| Latched | Last sample retained per active latched publisher |
| Service | Request and reply |
| Action | Goal protocol: status, progress, result, cancel |
| Preempt | Stop or replace active goal under server policy |
| Parameter server | Shared current configuration values |
| Queue size | Limit on a specified queue, not all buffers |
| TCPROS | TCP-based ROS 1 transport |
| XML-RPC | Registration/negotiation API mechanism |
| getSystemState | Registration tables |
| getBusInfo | Transport connection information |
| callerid | Publishing node identifier in connection header |
| rosbag | Record/replay selected ROS messages |
| RTF | Simulated elapsed / wall elapsed |
| /rosout | ROS logs |

Technical references for ROS 1 behavior:

- [ROS 1 technical overview (ROS Wiki mirror)](https://ydl.oregonstate.edu/pub/ros/ros_wiki_mirror/ROS%282f%29Technical%2820%29Overview.html)
- [ROS Master API (ROS Wiki mirror)](https://mirrors.osuosl.org/pub/ros/ros_wiki_mirror/ROS%282f%29Master_API.html)
- [ROS Node XML-RPC API (ROS Wiki mirror)](https://ydl.oregonstate.edu/pub/ros/ros_wiki_mirror/ROS%282f%29Slave_API.html)
- [ROS 1 actionlib client source (Noetic)](https://github.com/ros/actionlib/blob/noetic-devel/actionlib/src/actionlib/simple_action_client.py)
- [ROS 1 rospy topics source (Noetic)](https://github.com/ros/ros_comm/blob/noetic-devel/clients/rospy/src/rospy/topics.py)
- [ROS 1 rosbag source (Noetic)](https://github.com/ros/ros_comm/blob/noetic-devel/tools/rosbag/src/rosbag/bag.py)

Exact supplied material is preserved separately in the package for auditing. All photographs are credited underneath and are illustrative, not images from the test runs.

## 31. What comes next

**Module 1.5 — Checkpoint Anatomy and the Three Measurements** (and **Part 2, Module 2.8 — JAXA's Pipeline: From Wrench to Motion** to follow one body-frame wrench through `ctl_only`, its three-second success requirement, and `STAND_BY`).

```{raw} html
<div class="hb-card"><div class="hb-title">Follow the wrench all the way to motion</div><div class="m12-steps"><div class="m12-step"><b class="blue">Our node</b><br><span class="hb-caption">Wrench</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">fsm</b><br><span class="hb-caption">Duty request</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">prop / thr</b><br><span class="hb-caption">Actual thrust</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Gazebo</b><br><span class="hb-caption">Motion</span></div></div></div>
```

When you stop talking on a radio, you do not automatically undo your last instruction. If the fan holds a command until it receives a new one, silence does not mean zero thrust. What is the difference between ceasing publication, publishing zero, and verifying that the actuator actually stopped?

The answer connects ROS communication with the physics from Part 2.
