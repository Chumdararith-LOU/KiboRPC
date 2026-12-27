# Module 3.8 — Mission Software Architecture

In the last lesson, you learned to stop, and to hand the robot over.

Now you build **the program that owns everything**. It must start, plan, fly, report and clean up. This one module covers 7.1 to 7.5.

In this lesson, you will learn **who does what, who waits for whom, and what happens when something breaks.**

The most important principle of this module is:

> Every problem gets a defined answer, and every wait gets an end.

The notes promise this. You will also find the places where the program does not quite keep it.

```{raw} html
<div class="p7-card"><div class="p7-title">Know which one it is</div><img class="p7-photo" src="../_static/images/part-7/photos/int-ball2-label.jpg" alt="A black and white photograph of an Int-Ball2 robot with a label that reads JEM Camera Robot 2, part number 217017-001, serial number 001." loading="lazy" style="max-width:420px"><p class="p7-caption">An Int-Ball2 with its name label. A surface picture from <a href="https://github.com/jaxa/int-ball2_simulator">JAXA’s public Int-Ball2 simulator</a> (Apache 2.0), resized. No date is given.</p></div>
```

**You need:** Parts 1–2, Modules 3.1–3.7, and Part 4. You will use the planner (Part 4) and the controller (Modules 3.1–3.7) without opening them again.

**Take it in three sittings:** sections 2 to 7, then 8 to 10, then 11 to 16.

**Where the answers come from:** the code and settings come from the lesson notes. We do not have your files. We checked behaviour of ROS in the public source of `rospy` and `actionlib`, and the platform in JAXA's public simulator.

We also built **small models** that copy the branches the notes show. They are **not** `user_template.py` or `fanmode.py`.

Flight results and scores are **reported by the notes** and were not reproduced.

## 1. The problem: a program nobody can rescue

A web run has no keyboard. Nobody can press Ctrl+C for you.

If your program hangs, the run ends with no result. If it crashes while a fan order is out, the fans keep that order.

So the program needs two things. A plan for the good day, and an answer for every bad one.

**Your challenge:** the platform asks your program to stop, in the middle of a fan leg. What is the last thing the fans hear?

Keep your guess. Section 7 gives the answer.

## 2. Meet the six characters

Picture a small mission control room.

```{raw} html
<div class="p7-card"><div class="p7-person"><svg class="p7-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9h16v11H4zM4 9l2-5 4 3 4-4 4 5"/></svg><div><b>1. The Director</b><p>user_template.py: decides, does not fly.</p></div></div><hr><div class="p7-person"><svg class="p7-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h18v12H3zM8 20l4-4 4 4M7 9h7M7 12h4"/></svg><div><b>2. The Whiteboard</b><p>The shared pose, and its lock.</p></div></div><hr><div class="p7-person"><svg class="p7-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/></svg><div><b>3. The Stopwatch</b><p>When the clock starts, and when to go home.</p></div></div><hr><div class="p7-person"><svg class="p7-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11M3 6l1.5 1.5L7 5M3 12l1.5 1.5L7 11M3 18l1.5 1.5L7 17"/></svg><div><b>4. The Checklist</b><p>Abort from any line, clean up at the end.</p></div></div><hr><div class="p7-person"><svg class="p7-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><ellipse cx="12" cy="9" rx="8" ry="3"/><path d="M4 9v8c0 4 16 4 16 0V9M6 3l6 6M18 3l-6 6"/></svg><div><b>5. The Rhythm</b><p>The 50 Hz flying loop.</p></div></div><hr><div class="p7-person"><svg class="p7-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/></svg><div><b>6. The Backup Pilot</b><p>JAXA’s controller, kept ready.</p></div></div></div>
```

**Where the picture stops:** people in a room can see each other and shout. Threads in a program cannot. They only share memory.

## 3. Character 1: The Director

### 3.1 Picture it

The director does not fly. The director decides who flies, and when to quit.

### 3.2 The rule

The program has **three layers**. Each makes a promise to the one above.

```{raw} html
<div class="p7-card"><div class="p7-title">Three layers</div><img class="p7-diagram" src="../_static/images/part-7/layers.svg" alt="Three stacked boxes: user_template owns the mission, fanmode owns one leg, fanctl owns the reference and the wrench. Arrows show trouble passed upward only when needed." loading="lazy"></div>
```

Catch each failure at the lowest layer that can handle it. Pass it up only when it cannot.

### 3.3 Work the cases

`__init__` builds fourteen things. Group them by job.

| Job | What is built |
|---|---|
| join ROS | `init_node('krpc_user')` |
| watch the start | `StartupProbe` |
| fly | `/ctl/command` client, `FanPilot` |
| report | checkpoint client |
| talk to the judge | start, finish and course services |
| listen | nav and start subscribers |
| be stopped | the stop **server** |
| share the pose | lock, pose, time stamp, history |
| say "I am here" | `ready` parameter, version log |

The stop object is a **server**. You offer a phone line. The platform calls it and waits for your answer: `SUCCESS` or `ERROR`.

### 3.4 The surprise

**A log line can be as useful as a label on the hull.** The version line lets you match a run to the code that flew it.

The photo at the top shows the same idea. That label reads "JEM Camera Robot 2", with a part and serial number.

Two things to check in your own file:

- The notes' list shows the subscribers **before** the lock and `FanPilot`. If your code has that order, a message can arrive before they exist.
- JAXA's public platform also listens on `/ib2_user/complete` to learn that you are done. The list has no publisher for it. Your judge may differ.

## 4. Character 2: The Whiteboard

### 4.1 Picture it

One whiteboard shows where the robot is. One person writes. Others read.

### 4.2 The rule: who runs when

Every ROS connection delivers messages on **its own thread**.

```{raw} html
<div class="p7-card"><div class="p7-title">The threads</div><img class="p7-diagram" src="../_static/images/part-7/threads.svg" alt="Five lanes over time. The main thread only waits. The nav thread writes often. The start thread runs the whole mission. The probe runs early. The stop thread runs only when called." loading="lazy"><p class="p7-caption">A sketch. Widths are not measured times.</p></div>
```

The whole mission runs **inside the start callback**. It can block that thread for five minutes. The nav messages still arrive, because they come on another thread.

**A small correction to the source notes:** they say `rospy.spin()` dispatches the callbacks. In `rospy` it only sleeps and waits for shutdown. Each connection's own thread runs its callbacks.

So the four threads in the notes are the ones to think about, not the only ones that exist.

### 4.3 The lock

```python
# Simplified from the source notes
with nav_lock:
    nav = (pos, quat, vel, angvel)
    nav_stamp = now
    hist.append((now, pos, quat))
    while now - hist[0][0] > 2.0:
        hist.popleft()
```

Pose, time and history change **together**. A reader never gets a new pose with an old time.

The tuple is **built new**, never edited. A reader who already holds the old one keeps a clean copy.

There are two doors to read through:

| Door | Gives | On old data |
|---|---|---|
| `__fan_nav` | pose and stamp | `FanPilot` raises at 0.5 s |
| `__pose` | pose only | returns `None` at 1.0 s |

### 4.4 Work the case: is it still?

The test compares the newest pose with one at least 0.5 s older.

$$\sigma_v = \frac{\sqrt{2} \times 0.85}{0.5} = 2.40\ \text{mm/s}$$

Here 0.85 mm is the position noise and 0.5 s the gap.

The limit is 30 mm/s. That is 12.5 times the noise on one axis.

The history keeps 2 s, not 0.5 s. So there is always a sample old enough, even if a message is lost.

### 4.5 The surprise

**The reported speed is biased, so you do not read it.** You work speed out from two positions.

**A small correction to the source notes:** their formula shows a fixed offset in **position** cancelling. The bias is in the reported **velocity**. You avoid it because this test never reads velocity.

## 5. Character 3: The Stopwatch

### 5.1 Picture it

An exam. Sharpen your pencils **before** the clock starts.

### 5.2 The rule: order matters

```{raw} html
<div class="p7-card"><div class="p7-title">The start, in order</div><img class="p7-diagram" src="../_static/images/part-7/startup.svg" alt="Seven steps in order: wait for servers, load the course, wait for the judge, plan, set t0, call mission start, fly. The clock starts at step five." loading="lazy"></div>
```

```python
# Simplified from the source notes
plan = make_plan(course)   # free
t0 = rospy.get_time()      # official
mission_started = True
call(mission_start)
```

Planning costs seconds. Done before `t0`, it costs no mission time.

`t0` is set **before** the call. The judge can only start later than you. Your clock reads ahead, so your stops fire early. That is the safe side.

In run E7, the start took about 12 s. Before v1.8 that was 4% of the 300 s budget.

### 5.3 Work the cases: go home or go on?

Before each checkpoint, ask if the goal is still reachable.

$$t_{now} + pad \times (t_{leg} + g \times t_{goal}) + 6 \le 300$$

| Flying with | pad | goal factor $g$ |
|---|---|---|
| your fan controller | 1.05 | 1.00 |
| JAXA's controller | 1.03 | 1.15 |

The legs are measured from where the robot **really is**. The controller is re-checked every time, because a hand-back makes legs slower.

```{raw} html
<iframe class="p7-frame" title="Go on or go home?" src="../_static/interactive/part-7/gohome.html" height="900" loading="lazy"></iframe>
```

### 5.4 The surprise

**The goal is never skipped by this rule.** It also gets a later hard stop: 294 s, not 285 s. W2-Hard reported its last checkpoint 0.4 s before the old stop.

And once one checkpoint fails the rule, the loop uses `break`. It goes straight home.

## 6. Character 4: The Checklist

### 6.1 Picture it

A pilot's checklist with an abort handle beside every line.

### 6.2 The rule

One function is the handle.

```python
# Simplified from the source notes
if rospy.is_shutdown(): abort
if stop_requested:      abort
if elapsed() > hard_stop: abort
```

```{raw} html
<div class="p7-card"><div class="p7-title">The state machine</div><img class="p7-diagram" src="../_static/images/part-7/checklist.svg" alt="Five stages in a column. Each has a red arrow for an abort or a bug. All routes end in the finally block: release, cancel, announce if needed, finish." loading="lazy"></div>
```

And one block runs on the way out.

```python
finally:
    if fan.active: fan.release()
    cancel_move()
    if not started:
        call(mission_start)
    finish()
```

The third line is clever. If you crash before announcing, you still announce. You get a result file and a log, not a 600 s timeout.

At the end of a good run the order is: **finish, hold, release**. The clock stops when the finish message arrives. So the 2 s hold costs no score.

### 6.3 Work the cases

| What happens | What you get |
|---|---|
| normal end | finish, hold, release |
| hard stop | abort, then `finally` |
| crash before the start call | `finally` announces and finishes |
| goal missing from the course | a zero score with a log |

**A small correction to the source notes:** for a missing goal they say `finally` announces. The flow itself has already announced. `finally` only finishes.

### 6.4 The surprise

**`finally` runs, but that is not the same as "it worked".**

```python
if finished_sent or is_shutdown():
    return
finished_sent = True
call(mission_finished)
```

Read it twice. When ROS is shutting down, nothing is sent. And the flag is set **before** the call. If the call fails, the second `finish()` does nothing.

**A small correction to the source notes:** they say every path ends with the mission finished. These two paths do not.

A safer shape sets the flag only after the call succeeds. Give each step in `finally` its own `try`, so one failure does not skip the rest. Neither change has been run on a robot.

## 7. The stop button

### 7.1 Picture it

Someone shouts "hands off the controls". One person was already mid-push.

### 7.2 The rule

```python
# Simplified from the source notes
stop_requested = True
if fan.active: fan.release()
cancel_move_if_active()
return SUCCESS
```

The handler never sends "finished". The mission thread sees the flag, aborts, and `finally` finishes. One owner, no double send.

### 7.3 Work the case

The handler runs on **its own thread**, while the loop is still flying. The loop only notices at its next check.

```{raw} html
<div class="p7-card"><div class="p7-title">The narrow window</div><img class="p7-diagram" src="../_static/images/part-7/race.svg" alt="Two timelines. The mission thread checks for a stop, then the stop thread sends zeros and KEEP_POSE, then the mission thread still publishes its push order." loading="lazy"><p class="p7-caption">From the code as the notes print it. Not seen on a robot.</p></div>
```

`release()` sends three zeros, then `KEEP_POSE`, then sets `active = False`.

```{raw} html
<iframe class="p7-frame" title="Press stop" src="../_static/interactive/part-7/stopbtn.html" height="1000" loading="lazy"></iframe>
```

### 7.4 The surprise

**One more fan order can leave after the zeros.**

Usually JAXA takes hold and overwrites it. But if `KEEP_POSE` does not take, the old order can stay on the fans. `active` is already `False`, so `finally` sends no zeros.

The window is narrow. The stop must land within one 20 ms cycle, the goal must fail, and the handler must finish first. We forced it with two threads in a model. It has not been seen on a robot.

A fix: publish under a lock, and refuse to publish once stop is requested.

```python
with out_lock:
    if not stop_requested:
        publish(F, T)
```

The handler takes the same lock around `release()`.

**A small correction to the source notes:** they call `__check_abort` the top of every loop. As printed, `engage()` never calls it, and neither does `resolve_pending` with `hold=False`. A stop can wait up to 10 s or 15 s there.

The hand-back brake skips it on purpose. It can keep publishing for up to 12 s after the handler has answered.

## 8. Character 5: The Rhythm

### 8.1 Picture it

A drummer. The same nine beats, fifty times a second.

### 8.2 Taking the sticks: `engage()`

First, learn the speed bias from samples taken while docked. Then ask JAXA's controller to stand by.

```python
# Simplified from the source notes
if status == STAND_BY:
    since = since or now
    if now - since >= 0.5:
        return True
else:
    since = None
```

Four tries of 2.5 s, then give up. The mission then flies on JAXA's controller. You lose speed, not the run.

A watchdog repeats the request if something wakes JAXA. It waits 0.5 s between tries. After more than 8, it hands back for good.

**A small correction to the source notes:** they say 0.5 s means about five confirmations. The loop reads the **last stored** status. One message that is not replaced also passes.

### 8.3 The nine stations

```{raw} html
<div class="p7-card"><div class="p7-title">One cycle</div><img class="p7-diagram" src="../_static/images/part-7/stations.svg" alt="Nine numbered boxes joined by arrows: poll verdict, overlap gate, ramp speed, two clocks, step and publish, progress, counters, settle and report, timeouts." loading="lazy"></div>
```

### 8.4 Two clocks

```python
# Simplified from the source notes
nxt = min(tau + speed*dt, tmax)
ahead = leg.s_at(nxt) - progress
if (leg.d > 0.01 and ahead > 0.10
        and nxt < leg.duration):
    paused += dt      # push waits
else:
    tau = nxt
tau_rot = nxt_rot     # turn never waits
```

`speed` slides between 0 and 1, by at most 0.7 per second. The reference is warped to match: acceleration gets `rate²` plus a `rate_dot` term. The notes report that this cut the error from 0.072 m to 0.027 m.

### 8.5 The surprise

**The push clock only sees how far you lag along the line.**

`progress` is your position projected onto the leg. A sideways miss does not appear in it.

```{raw} html
<div class="p7-card"><div class="p7-title">What the lead limit sees</div><img class="p7-diagram" src="../_static/images/part-7/lead.svg" alt="A dashed leg line with the reference on it and the robot far to one side. Along the line it lags 8 centimetres, sideways it misses by 40 centimetres." loading="lazy"><p class="p7-caption">An example, not flight data.</p></div>
```

```{raw} html
<iframe class="p7-frame" title="What does the clock see?" src="../_static/interactive/part-7/lead.html" height="850" loading="lazy"></iframe>
```

**A small correction to the source notes:** they say position error is bounded by `LEAD_M`. Only the lead **along the leg** is. A sideways miss is limited by the 2 m abort.

### 8.6 When may you report?

Five things must be true together, for 0.3 s:

1. Both clocks are near the end.
2. The verdict mirror says safe.
3. Speed is low.
4. Turn rate is low.
5. No other report is waiting.

Any break restarts the 0.3 s. Speed here comes from **navigation**, not from the prediction.

## 9. The pending verdict

### 9.1 Picture it

You post a letter and keep walking. Later the answer finds you.

### 9.2 The rule

With overlap, you fly on while the judge holds your last report. Each cycle you peek for 1 ms.

| Answer | What happens |
|---|---|
| accepted | store the band |
| rejected | fly back, then restart this leg |
| nothing for 15 s | record 0, carry on |

Never for the goal. Never during a fly-back. Not for the first report.

```python
# Simplified from the source notes
pd, pending = pending, None
if retry_allowed(pd):
    res = visit(pd.spec, wait=True)
    results[pd.id] = res
else:
    results[pd.id] = 0
return visit(spec)   # this leg again
```

Retry is not allowed if the message says `already` (locked) or `not started` (no clock). One retry at most.

### 9.3 Work the cases

```{raw} html
<iframe class="p7-frame" title="The answer comes later" src="../_static/interactive/part-7/verdict.html" height="750" loading="lazy"></iframe>
```

### 9.4 The surprise

**The log can say 3 for a checkpoint the judge refused.**

At overlap you record a provisional 3. The judge's band replaces it later. But look at the fly-back: `pending` is cleared **first**. If the fly-back then aborts before it reports again, no result is stored.

The ladder brakes and re-flies the **current** leg. The refused one stays at 3 in your log, and is not tried again.

Also check: the fly-back shown has no go-home test and uses no recovery.

**A small correction to the source notes:** they say an unanswered report is flown again. An overlapped one is not. It is recorded as 0.

## 10. Character 6: The Backup Pilot

### 10.1 Picture it

The old autopilot. Slower, well known, and kept on board.

### 10.2 The rule

`FAN_MODE = False` gives version 1.8 again. Its visit loop has four ways out:

| Exit | Result |
|---|---|
| Lv3 and still for 1.0 s | report 3 |
| aim fixes used up, still not safe | leave the loop |
| move took too long | cancel, leave the loop |
| after leaving | report the best you have now |

The move deadline is:

$$timeout = \text{clamp}(1.5 \times est + 15,\ 25,\ 100)$$

For the 6.39 m goal leg, est is 61.5 s. The formula gives 107, so the cap of 100 applies.

Three small traps:

- "No action running" is reported as **success**.
- After a cancel you wait up to 10 s, so the old goal cannot fight the new one.
- That wait can time out. The program still marks the action as stopped.

### 10.3 Work the cases: two sets of margins

| | Fan mode | JAXA path |
|---|---|---|
| distance | 5 cm | 8 cm |
| angle | 6° | 8° |
| hold | 0.3 s | 1.0 s |

```{raw} html
<iframe class="p7-frame" title="Aim at the edge" src="../_static/interactive/part-7/margins.html" height="850" loading="lazy"></iframe>
```

### 10.4 The surprise

**The looser margin is there because this path aims off centre.**

**A small correction to the source notes:** they say a 1 to 1.5 cm arrival error would rarely meet a tighter margin. That error is well inside 5 cm. The reason is **edge targeting** ([Module 6.1](../part-06-optimization/module-6.1.md)): the goal is set up to 5 cm from the marker. Add 1.5 cm and 5 cm is no longer enough.

They also say both paths read the bands from the checkpoint. The fan margins are fixed numbers, `SAFE_DIST_M` and `SAFE_ANG_DEG`. The 5.5 excerpt of edge targeting also fixes the radius at 0.10 m. Check what `_safe` does for a checkpoint with tighter bands.

## 11. When things go wrong

### 11.1 Three kinds of trouble

| Trouble | Example | Answer |
|---|---|---|
| recoverable `FanAbort` | off track, not settled | brake, fly the leg again |
| non-recoverable `FanAbort` | old nav, stand-by overridden | hand back to JAXA |
| `MissionAbort` or other | stop, hard stop, a bug | go to `finally` |

```python
# Simplified from the source notes
if exc.recoverable and used < 3:
    used += 1
    if fan.brake_to_rest(check_abort):
        continue
hand_back()
```

The **three recoveries are shared**. A rejected report spends one too. It needs no braking: the robot is already at rest.

### 11.2 Every wait, and its end

| Wait | Limit |
|---|---|
| action server | 10 s |
| each service, 3 tries | 10 s each |
| judge gate | 45 s, or 5 s |
| first navigation fix | 5 s |
| stand-by handshake | 4 × 2.5 s |
| verdict | 15 s |
| brake | 12 s |
| stock move | 25 to 100 s |
| mission | 285 s, goal 294 s |

Deadlines come in three shapes. **Fixed**: start plus limit. **Elastic**: the plan plus the time you had to wait. **Persistent**: true without a break.

### 11.3 How long can the start take?

The notes add it up as 125 s of simulation time.

```{raw} html
<iframe class="p7-frame" title="How long can the start take?" src="../_static/interactive/part-7/startup.html" height="900" loading="lazy"></iframe>
```

**A small correction to the source notes:** in `rospy`, `wait_for_service` counts **wall** seconds, not simulation seconds. If your helper uses it, the two waits of 30 s do not stretch when the simulator is slow.

And a service **call** has no limit at all. If the server takes the request and never answers, the program waits for ever. So the sum is not a true worst case.

Check what `playTime` counts. If it is wall time, 12 minutes at a speed of 0.36 is only 259 simulated seconds.

### 11.4 Logs are part of the program

| Log line | What you learn from it |
|---|---|
| version ready | which code flew |
| `fan -> ... plan 9.1 s` | each leg, to replay it |
| `reported cp` | error, pause time, fan limit |
| `startup timeline` | where the start was slow |
| `go home` | why a checkpoint was skipped |

One trap: `fans at limit %d%%` rounds down. 99 busy cycles in 10,000 print `0%`.

## 12. Before you ship

### 12.1 The Python 3.6 gate

The robot side uses Python 3.6, with no numpy. The notes check each file like this:

```python
ast.parse(src, name,
    feature_version=(3, 6))
```

We ran that check on three Python versions.

| This code | 3.8 | 3.12 | 3.13 |
|---|---|---|---|
| `:=` (walrus) | **passes** | stops | stops |
| `f"{x=}"` | stops | **passes** | **passes** |
| import `dataclasses` | **passes** | **passes** | **passes** |

None of the three can run on 3.6.

**A small correction to the source notes:** the gate does not prove "no f-string `=`, no walrus, no dataclasses". Python's manual calls this option best effort, and gives 3.7 as the lowest version it now supports. Also import every file with a real Python 3.6.

### 12.2 What only reading finds

The notes report four leftovers. None is a bug:

- `best` in `__visit` is written and never read.
- `FanController.scaled` is written and never read.
- One load is worked out twice in `_limit`.
- `FanController.stop()` is never called.

## 13. Case study: one bad moment, five helpers

Run W12, Hard, at 88.4 s. On the way to CP4 the error jumps to 0.44 m and 60°.

```{raw} html
<div class="p7-card"><div class="p7-title">W12, layer by layer</div><img class="p7-diagram" src="../_static/images/part-7/recovery.svg" alt="Six boxes in order: fanctl detects, fanmode classifies and brakes, user_template spends a recovery, a new leg is planned, the report is checked, the clock is checked again." loading="lazy"><p class="p7-caption">As reported by the notes.</p></div>
```

The run ends with 10 of 10 at Lv3 and no hand-back. CP4 is accepted at 0.012 m.

In v2.4, a similar event (W10) meant a hand-back for good. Over 200 runs, the change took hand-backs from 6 to 0 and the mean from 164.1 to 165.0.

$$\frac{0.9 \times 200}{6} = 30$$

That is 30 points for each hand-back avoided. The sum assumes the whole gain came from those six.

Now see the whole program at once.

```{raw} html
<div class="p7-card"><div class="p7-title">The mission in one column</div><div class="p7-flow"><div class="p7-panel"><b>Start signal</b><p class="p7-caption">wait, load, gate, plan</p></div><span class="p7-arrow">↓</span><div class="p7-panel"><b>Official clock</b><p class="p7-caption">announce, then take the fans</p></div><span class="p7-arrow">↓</span><div class="p7-panel"><b>For each checkpoint</b><p class="p7-caption">go home? fly, settle, report</p></div><span class="p7-arrow">↓</span><div class="p7-panel"><b>The goal</b><p class="p7-caption">finish, hold, release</p></div><span class="p7-arrow">↓</span><div class="p7-panel"><b>finally</b><p class="p7-caption">always: clean up and close</p></div></div></div>
```

## 14. Labs

```{raw} html
<iframe class="p7-frame" title="Four short labs" src="../_static/interactive/part-7/labs.html" height="900" loading="lazy"></iframe>
```

## 15. Checkpoint quiz

```{raw} html
<iframe class="p7-frame" title="Checkpoint quiz" src="../_static/interactive/part-7/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 16. Cheat sheet and what's next

| Item | Value |
|---|---|
| nav history | 2 s |
| still test | 0.5 s, 30 mm/s, 8 °/s |
| old data | fan 0.5 s, JAXA 1.0 s |
| hard stops | 285 and 294 s |
| reserve | 6 s |
| loop rate | fan 50 Hz, JAXA 20 Hz |
| engage | 4 tries, 0.5 s stable |
| lead limit | 0.10 m along the leg |
| abort | over 2 m or 60° |
| report hold | 0.3 s, JAXA 1.0 s |
| verdict wait | 15 s |
| recoveries | 3, shared |

**Six habits to keep:**

- Give every wait an end, including service calls.
- Set a "done" flag only after the thing is done.
- Let one thread own the fans.
- Ask what your guard cannot see.
- Test your gate on code it should refuse.
- Write the log for the tool that will read it.

**Module 3.8 is complete.** Module 3.9 asks why each response has the value it does.

**A teaser from the notes:** a "pulse-aware hold" passed every test and was still refused. It cost 1.5 points a run, to prevent a failure worth about 0.1.

You cannot get the failure rate from those two numbers alone. You would need the cost of one failure. But you can say this: the fix pays only if failures become more than **15 times** as common, if it stops all of them.

When you are ready, move on to **Module 3.9**.
