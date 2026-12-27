# Module 3.9 — Robustness Engineering, Fighting the Web

In the last lesson, you built the program that owns the whole mission.

Now the web simulator attacks it. It shoves the robot, grabs the controls and answers late. This one module covers 8.1 to 8.4.

In this lesson, you will learn **what hits the robot, what physics allows, and which failures you choose to keep.**

The most important principle of this module is:

> You cannot change the environment. You can leave room, respond well, or fail cheaply.

```{raw} html
<div class="p8-card"><div class="p8-title">The robot that gets shoved</div><img class="p8-photo" src="../_static/images/part-8/photos/int-ball2-vents.jpg" alt="A photograph of an Int-Ball2 robot seen from one side, showing a round white vented cap, a port marked COM OUT and dark round openings." loading="lazy" style="max-width:420px"><p class="p8-caption">An Int-Ball2: a vented cap and a port marked COM_OUT. A surface picture from <a href="https://github.com/jaxa/int-ball2_simulator">JAXA’s public Int-Ball2 simulator</a> (Apache 2.0), cropped. No date is given.</p></div>
```

**You need:** Parts 1 to 7.

**Take it in three sittings:** sections 2 to 6, then 7 to 10, then 11 to 16.

**Where the answers come from:** results, logs and settings come from the lesson notes. We checked the fan limits, the drag model and JAXA's fallback controller in JAXA's public simulator.

The public simulator has **no** gravity module and no judge. We did not have your files.

We also built **small models** of the arithmetic. They are **not** `fanctl.py` or `fanmode.py`.

## 1. The problem: an opponent you cannot switch off

Your local simulator is a quiet room. The web is the same room with pranksters in it.

Robustness work asks four questions, in this order.

1. What is hitting us? Measure it.
2. What does physics allow?
3. What can we change, and what must we survive?
4. Is the fix worth more than the failure?

The answers sit in three layers.

```{raw} html
<div class="p8-card"><div class="p8-title">Three layers</div><img class="p8-diagram" src="../_static/images/part-8/layers.svg" alt="Three boxes in order of time. Headroom in the plan before the clock starts, limits and shaping every 20 milliseconds, and recovery only after a failure." loading="lazy"></div>
```

**Your challenge:** a gust pushes sideways for 16 s. The notes say the robot drifts 1.81 m. The abort line is 2 m. Does the robot survive?

Keep your guess. Section 5 gives the answer.

## 2. Meet the six characters

Picture a small town in a storm.

```{raw} html
<div class="p8-card"><div class="p8-person"><svg class="p8-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h11M10 7l5 5-5 5M19 4v16"/></svg><div><b>1. The Shover</b><p>The gravity module: moves the floor.</p></div></div><hr><div class="p8-person"><svg class="p8-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 18h16M6 18l4-9 4 3 3-6M14 4l3 2-2 3"/></svg><div><b>2. The Arm Wrestler</b><p>Physics: who is stronger, and for how long.</p></div></div><hr><div class="p8-person"><svg class="p8-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 7q7-3 14 0-2 5 0 10-7 3-14 0 2-5 0-10z"/></svg><div><b>3. The Cushion</b><p>Headroom: never plan at the limit.</p></div></div><hr><div class="p8-person"><svg class="p8-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="10" cy="10" r="6"/><path d="M15 15l6 6"/></svg><div><b>4. The Detective</b><p>Logs and replays: measure first.</p></div></div><hr><div class="p8-person"><svg class="p8-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8q9 14 18 0M3 8h18M7 8v7M12 8v9M17 8v7"/></svg><div><b>5. The Safety Net</b><p>Recovery: fail cheaply.</p></div></div><hr><div class="p8-person"><svg class="p8-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v16M5 7h14M5 7l-3 6h6zM19 7l-3 6h6zM8 20h8"/></svg><div><b>6. The Accountant</b><p>Is the fix worth its price?</p></div></div></div>
```

**Where the picture stops:** a storm does not care what you do. Here the storm also follows a script, so you can record it and replay it.

## 3. Character 1: The Shover

### 3.1 Picture it

Someone moves the floor under you. Every second, they may move it again.

### 3.2 The rule

`krpc_gravity_module` sets the simulator's gravity each second, on all three axes. The force on the robot is:

$$F = m\,(-g_y,\;-g_x,\;-g_z),\quad m = 3.216\ \text{kg}$$

It has two moods.

| Mood | Size | How often |
|---|---|---|
| Baseline | 11.9 mN, always | the whole run |
| Pulse | up to 0.142 N, for 1 to 16 s | 4 to 11 per run |

### 3.3 Work the cases

The notes count 101 pulses in 15 runs. That is 39 on x, 27 on y and 35 on z.

$$39 + 27 + 35 = 101,\qquad 101 \div 15 = 6.7$$

At about 4 s each, pulses fill roughly 13% of a 200 s mission.

One detail to keep straight. The peak is 0.043 m/s² in the report and 0.0441 in one recording. The gap is under 3%.

The integral can cancel up to 64 mN. That is 5.4 times the baseline, and less than half of the peak pulse.

### 3.4 The surprise

**0.142 N is the peak on one axis, not of the whole push.**

The notes say the three axes change independently. If two or three large pulses overlap, the total is bigger.

**A small correction to the source notes:** the catalogue says "at most 0.142 N". With all three axes at the peak it would be near 0.25 N. The notes do not show how often axes overlap.

## 4. The rest of the gang

### 4.1 The wheel-grabber

`keep_pose_release` sends its own order 8 ms after your first one. The newest order wins, so yours dies.

The cure is a retry, at a cost of about 0.5 s. In fan mode, the program asks for stand-by again.

The fan-mode cure has never been seen to fire on the web. The notes say so. It is insurance.

### 4.2 The draft

Air moves in the module, and it drags the robot.

```{raw} html
<iframe class="p8-frame" title="How hard does the draft pull?" src="../_static/interactive/part-8/air.html" height="800" loading="lazy"></iframe>
```

**A small correction to the source notes:** they get 1.4 mN by scaling 27 mN at 1.1 m/s down to 0.25 m/s by speed squared. But 1.1 m/s is a wind speed. JAXA's public wind data reaches 1.19 m/s, so a parked robot can feel 27 mN.

At 0.25 m/s the public drag table gives 3.8 mN, not 1.4. The table is a straight line up to 0.8 m/s.

So the margin under a peak pulse is about 5 times at worst, not 100. A typical draft of 0.25 m/s is still 37 times smaller. Gravity stays the main enemy.

The web may use other settings.

### 4.3 The slow stopwatch

The web runs at about 0.36 of real speed.

$$300 \div 0.36 = 833\ \text{s} = 13.9\ \text{minutes}$$

**A small correction to the source notes:** they set `playTime=12m` for this reason. But 12 minutes is shorter than 13.9. If `playTime` counts wall time, the web gets only 259 simulated seconds.

The judge's hold is the other puzzle. The notes infer a wall-clock hold from 22 to 27 samples at 30 Hz.

**A small correction to the source notes:** those samples give 0.73 to 0.90 s of simulated time. A 1 s wall-clock hold at speed 0.36 would last only 0.36 s. The numbers do not fit, so treat the hold length as **unknown** and plan for 1.0 s.

```{raw} html
<iframe class="p8-frame" title="Two clocks" src="../_static/interactive/part-8/clock.html" height="700" loading="lazy"></iframe>
```

One more limit on "everything uses simulated time": `rospy.wait_for_service` counts wall seconds.

### 4.4 The wall and the late referee

At the goal, the skin of the robot is about 4 mm from the deck. A graze can spin it at 40° per second.

The judge's first answer takes 2.7 to 3.7 s. Later ones take under 1 s, with a few up to 3.2 s.

### 4.5 The whole gang

| Who | Defence | What is left |
|---|---|---|
| gravity | headroom, brake, recovery | about 8 points a run |
| wheel-grabber | retry | about 0.5 s |
| draft | ignore | small next to a pulse |
| slow clock | simulated-time code | hold length unknown |
| wall | spin gate, recovery | 10 to 21 s a touch |
| late referee | wait 15 s, fly again | none seen since v2.6 |

## 5. Character 2: The Arm Wrestler

### 5.1 Picture it

You arm-wrestle someone stronger. You cannot win. You can lose slowly.

### 5.2 The rule: who is stronger

The fans push harder in some directions than others.

```{raw} html
<div class="p8-card"><div class="p8-title">Who is stronger</div><img class="p8-diagram" src="../_static/images/part-8/polar.svg" alt="Two polar plots from JAXA fan matrices. The blue fan capacity stays inside the dashed pulse circle except in a narrow range toward the nose and the tail." loading="lazy"><p class="p8-caption">Computed from JAXA’s public fan matrices.</p></div>
```

| Direction | Fans | Against 0.142 N |
|---|---|---|
| nose | 0.181 N | you hold |
| up and down (z) | 0.122 N | pulse wins, 1.16× |
| sideways (y) | 0.0996 N | pulse wins, 1.43× |
| weakest | 0.071 N | pulse wins, 2.0× |

All four figures match JAXA's public fan matrices.

The program uses at most 95% of the fans. With that cap, only about **1 direction in 180** can hold a peak pulse. Those lie within 9° of the nose or tail.

### 5.3 Work the case: why noise is harmless

Fan noise is 17 mN, bigger than the baseline. It changes at random, so it mostly cancels.

In 3 s, noise changes your speed by about 0.41 mm/s. A steady pulse changes it by 131 mm/s.

**Size times duration is what hurts.** Think of rain on a roof and one shove on a swing.

### 5.4 The surprise: the pulse ends, you keep moving

The notes work out the drift for a 16 s pulse of 0.14 N. Sideways it is 1.81 m, inside 2 m.

That is the drift when the pulse **ends**. The robot is still moving at 0.23 m/s. Braking takes another 0.87 m.

```{raw} html
<div class="p8-card"><div class="p8-title">Drift plus slide</div><img class="p8-diagram" src="../_static/images/part-8/excursion.svg" alt="Bars for three directions. Up and down totals 1.16 metres. Sideways is 1.81 metres during the pulse plus 0.87 braking, 2.67 in all, past the 2 metre abort. The nose holds." loading="lazy"><p class="p8-caption">Best case for a 95% cap. No walls, delay or baseline.</p></div>
```

$$1.81 + 0.87 = 2.67\ \text{m} > 2\ \text{m}$$

**A small correction to the source notes:** they say sideways "survives, just". It does not. The 2 m abort trips while the robot is braking. With the target standing still, no controller capped at 95% could stay inside.

The longest 0.14 N pulse that stays within 2 m is about 21 s on z, 14 s on y and 9 s in the weakest direction.

So `TRACK_POS_FAIL_M = 2.0` does not cover a 16 s sideways pulse. Recovery has to.

```{raw} html
<iframe class="p8-frame" title="Shove the robot" src="../_static/interactive/part-8/shove.html" height="900" loading="lazy"></iframe>
```

### 5.5 The braking wall

With no pulse, stopping takes $d = v^2 / 2a$. No code can shorten it at the same cap.

```{raw} html
<iframe class="p8-frame" title="The braking wall" src="../_static/interactive/part-8/brake.html" height="700" loading="lazy"></iframe>
```

From full cruise, 0.25 m/s, the weakest direction needs 11.9 s. That is where `BRAKE_MAX_S = 12` comes from.

**A small correction to the source notes:** a robot can be faster than cruise after a long pulse. After 16 s in the weakest direction it moves at 0.36 m/s, and stopping needs 17 s.

The notes also rebuild one slow run, W11, as 8.1 s to stop from 0.17 m/s and a 0.69 m slide.

**A small correction to the source notes:** 0.17 m/s is the cruise speed, not the speed a pulse adds. A fought 3 s pulse adds about 0.07 m/s. So the 21 s is a plausible story, not a proven minimum.

## 6. Character 3: The Cushion

### 6.1 Picture it

You do not drive a truck at its load limit. You keep some spare.

### 6.2 The rule: a ladder of limits

```{raw} html
<div class="p8-card"><div class="p8-title">The ladder of limits</div><img class="p8-diagram" src="../_static/images/part-8/caps.svg" alt="Bars for each limit: seed push 0.6, seed turn 0.35, part ceiling 0.8, joint plan load 0.8, turn share 0.57 and the run-time maximum 0.95." loading="lazy"></div>
```

| Limit | Value | Its job |
|---|---|---|
| starting guess | 0.6 push, 0.35 turn | first try, before balancing |
| part ceiling | 0.8, 0.8 | one part of a leg |
| `PLAN_LOAD` | 0.80 | push and turn together |
| `LOAD_MAX` | 0.95 | never ask a fan for more |
| turn share | 0.57 | the turn cannot starve the push |

### 6.3 Work the cases

**Why 0.95?** The overload rule fires when 4 or more fans are asked for more than the maximum. Then it sets four fans to full and switches the others off.

At 95% load, the busiest fan's duty is:

$$\sqrt{0.95} = 0.9747$$

The probe reports a peak of 0.9750 in clean runs.

**Why 0.80 in the plan?** The 15 points up to 0.95 are for corrections. A 3 cm error already asks for 139 mN, more than the sideways fans give.

**Why is turn capped?** The push clock can wait. The turn clock never does.

The push keeps at least 0.38 of the fans. In the weakest direction that is 27 mN, 2.3 times the baseline.

### 6.4 The surprise

**Holding station is only promised against the baseline.**

**A small correction to the source notes:** they say the position loop can "always hold station". It can against 11.9 mN. It cannot against a pulse.

## 7. When margin costs points

A reserve takes no time. It costs nothing until it makes you skip a checkpoint.

Run W4 charged startup to the budget and kept a 15 s reserve:

$$12 + 1.05 \times 274 + 15 = 314.7 > 300$$

So checkpoint 11 was skipped. The reported route finished with 62 s to spare.

The fix counted from Mission Start, with less padding:

$$1.03 \times 274 + 6 = 288.2 \le 300$$

Then the team tried margins on both sides.

| Variant | Reported result | Choice |
|---|---|---|
| `PLAN_LOAD` 0.75 | +6.7 pt, no fewer failures | no |
| `PLAN_LOAD` 0.80 | +8.0 pt | **kept** |
| `PLAN_LOAD` 0.85 | −0.09 pt | no |
| turn cap 0.6 | same | no |
| top speed 0.30 | −0.25 pt, more contact | no |
| top speed 0.15 / 0.12 | −2.4 / −4.8 pt, all runs perfect | no |

**A small correction to the source notes:** the rows seem to use different starting points. If 0.85 were measured from the same one as 0.80, it would be 8 points worse. The balanced-legs notes ([Module 6.3](../part-06-optimization/module-6.3.md)) also use +6.7 for 0.80 itself. Run 0.75, 0.80 and 0.85 in one paired batch.

The last row is the lesson. **Slower was safer, and still worse**, because every leg took longer.

## 8. Character 4: The Detective

### 8.1 Picture it

A good detective counts first, and accuses later.

### 8.2 The rule: five steps

```{raw} html
<div class="p8-card"><div class="p8-title">Five steps</div><img class="p8-diagram" src="../_static/images/part-8/forensics.svg" alt="Five boxes in order: disprove the cheap idea with a count, find the adversary in the logs, model it, let the model fail, and replay a real failure before fixing it." loading="lazy"></div>
```

### 8.3 Work the cases

**Kill the cheap idea.** Was a hidden node also driving the fans? Count who published what:

```python
# Simplified from the source notes
rows = bag.read_messages(
    return_connection_header=True,
    raw=True)
for topic, msg, t, hdr in rows:
    who = hdr.get('callerid', '?')
    counts[(topic, who)] += 1
```

Only two nodes ever published, and one was silent in flight. The idea died, at no web cost.

**Find the real one.** The log showed the gravity module re-setting gravity every second.

**Model it.** The first model had one axis. It still took Very hard from 3 of 10 perfect to 10 of 10 offline.

**Let the model fail.** Run W10 sank and spun. One axis could not explain it. The full log showed a 0.131 N push downward.

### 8.4 Who spun the robot?

Gravity acts at the centre of mass. So it can push, but it **cannot turn**.

```{raw} html
<div class="p8-card"><div class="p8-title">The line-up</div><img class="p8-diagram" src="../_static/images/part-8/suspects.svg" alt="Six suspects. Gravity, the fans at logged and full strength, the JAXA controller and airflow are ruled out. A knock on the wall remains." loading="lazy"><p class="p8-caption">Values from the notes.</p></div>
```

Stopping a 0.75 rad/s spin in 0.5 s needs about 20 mN·m. The logged fan torque was 0.2 to 1.1. Only a knock against something fits.

**A small correction to the source notes:** they compare the sink with the 4 mm gap at the **goal**. W10 sank 0.146 m, which is impossible with a 4 mm gap. Use the gap where W10 happened.

### 8.5 The replay

The team replayed W10's own gravity recording in the local twin. The web spun 60°. The twin spun 61°.

**A small correction to the source notes:** the recording was W10's own, and the wall model was added to explain W10. So it is a good explanation, not an independent test. The notes also give the sink as 0.146 m in one place and 0.13 m in another.

### 8.6 The surprise

**The flight program never reads the gravity values, though it could see them.**

The team uses them only to build the offline twin.

**A small correction to the source notes:** they say reading gravity in flight would set the judge's `Illegal` flag. The evidence shows only which topic sets it. It does not show that anything publishes there when you read a log. Keep the rule because it is fair.

## 9. Character 5: The Safety Net

### 9.1 Picture it

An acrobat falls. The net does not stop the fall. It stops it from ending the show.

### 9.2 The rule: which faults to retry

| Fault | Retry? | What happens |
|---|---|---|
| over 2 m or 60° off | yes | brake, fly again |
| paused over 40 s | yes | brake, fly again |
| not settled in time | yes | brake, fly again |
| report refused or unanswered | yes | fly again |
| old navigation data | **no** | brake, hand back |
| stand-by overridden over 8 times | **no** | brake, hand back |
| stop or hard time limit | no | clean up |

**Path and verdict faults can be retried. Sensor and control faults cannot.**

### 9.3 Two brakes

One brake keeps fan mode. The other hands the robot to JAXA.

| `brake_to_rest` | `brake_and_release` |
|---|---|
| waits until the spin is small | does not |
| checks for stop each cycle | does not: leaving must finish |
| keeps JAXA quiet | lets JAXA take over |
| old data is an error | old data ends the brake |
| says if it worked | always releases |

### 9.4 Why only one brake waits for the spin

A new fan leg assumes the robot starts at rest. Left-over spin turns it while the loop fights back.

$$\Delta\theta \approx \frac{\omega^2}{2\alpha}$$

```{raw} html
<iframe class="p8-frame" title="Left-over spin" src="../_static/interactive/part-8/spin.html" height="700" loading="lazy"></iframe>
```

At 0.05 rad/s the drift is under 0.6°. Near 0.163 rad/s about x it reaches the 6° settle gate.

JAXA's controller is more relaxed. Its public settings ask for 3 s within 0.10 m and 0.5 rad, about 29°.

Turning orders also push nothing sideways. In JAXA's fan matrix, pure $T_z$ uses four fans whose pushes cancel.

### 9.5 The surprise

**Use the prediction to steer. Use the raw measurement to commit.**

Reports and new flights wait for the measured spin, not the predicted one.

**A small correction to the source notes:** they say raw spin under 0.05 means true spin under 0.0275. About x, the fans can shed only 0.013 rad/s in 0.1 s. So the safe bound there is nearer 0.037.

The notes' z figures also imply a slightly smaller inertia than JAXA's controller file uses. The difference is about 4%.

## 10. One budget and the clock

You get three recoveries per mission. Refused reports and aborts **share** them.

```{raw} html
<div class="p8-card"><div class="p8-title">The recovery ladder</div><img class="p8-diagram" src="../_static/images/part-8/ladder.svg" alt="A failed leg is retried after a gentle brake if the fault allows and budget is left. Otherwise, or if that brake fails, the robot is braked and handed to JAXA." loading="lazy"></div>
```

A failed gentle brake falls through to the hand-over brake. That can mean 24 s of braking.

The reported proofs are good. In W11, the brake stopped motion in 1.9 s and the goal was reached, with no hand-back.

Over 200 runs, hand-backs went from 6 to 0. The mean rose from 164.1 to 165.0 points.

$$6 \div 200 = 3\%$$

$$0.9 \div 0.03 = 30\ \text{points each}$$

That last step assumes the whole gain came from those six.

**The surprise: the clock is not a perfect outer guard.**

**A small correction to the source notes:** they say the go-home rule and hard stops bound the worst case. Module 3.8 found gaps. The hand-over brake does not check them, and `engage()` and one verdict wait do not either.

## 11. The late referee

The old limit was 6 s. A slow first answer counted as a failure. Then the whole mission went to the slow controller.

$$148\ \text{s} \rightarrow 281\ \text{s}$$

Version 2.6 made two changes. It waits 15 s, and it flies a refused report again in fan mode.

$$15 \div 3.7 \approx 4$$

A wait should come from measurements. 15 s is four times the worst first answer, and 5% of the mission.

```python
# Simplified from the source notes
retry = (reports <= REPORT_RETRIES
         and 'already' not in msg
         and 'not started' not in msg)
if retry:
    report_t = None
```

`already` means the checkpoint is locked. `not started` means the judge never heard Mission Start. Neither can be won.

**The surprise: an overlapped report is different.** Module 3.8 found that an unanswered one is recorded as 0 and **not** flown again.

**A small correction to the source notes:** they give the web's first answer as 2.7 to 3.7 s here, and as 0.9 to 3.0 s in the risk table. Check which logs each uses.

## 12. Character 6: The Accountant

### 12.1 Picture it

Insurance that costs more than the loss is a bad buy.

### 12.2 The rule

A fix pays only if the expected loss is bigger than its price.

$$p \times C > \text{cost}$$

### 12.3 Case one: wait for calm before reporting

This fix was perfect on the test set. It cost 1.5 points per run.

With a failure worth 55 points, break-even is 1 failure in 37 runs. The notes observed 1 in 200.

$$0.005 \times 55 = 0.275,\qquad 0.275 - 1.5 \approx -1.2$$

```{raw} html
<iframe class="p8-frame" title="Is the fix worth it?" src="../_static/interactive/part-8/worth.html" height="800" loading="lazy"></iframe>
```

**A small correction to the source notes:** they call 1 in 200 "6 to 12 times too rare". It is 5.4 times. And if it was one failure in 200 runs, a 95% range still reaches 1 in 36. That is just past break-even. Rejecting is still the best estimate, but not a certain one.

### 12.4 Case two: fly on during the first report

This gained 0.24 points on average, with 198 of 200 runs perfect instead of 199.

The notes subtract the extra failures again: $0.24 - 0.295 = -0.055$.

**A small correction to the source notes:** a mean over all 200 runs already includes the failed ones. Do not count them twice. On expectation it gains 0.24.

The reason to reject it is **risk**. Over a 10-run round, the chance of a bad run grows from about 5% to 10%. One 59-point hole costs the average 5.9 points.

Also, one run in 200 is too little to prove the rates differ.

### 12.5 The acceptance rule

Adopt a change only if all three hold.

1. The mean is higher.
2. There are no more bad runs or hand-backs.
3. The worst position stays inside the top band.

A mean-only rule would have adopted the second fix, not the first.

### 12.6 The risk register

Each risk gets one of three labels: **mitigated**, **accepted** or **unknown**.

| Risk | How often | Label |
|---|---|---|
| official rules differ from practice | not known | unknown |
| pulse during the first hold | about 1 in 200 | accepted |
| wall contact | 1 in 6 offline, 3 of 12 web | mitigated |
| weak fans | not seen | accepted |
| very slow judge | not seen | accepted |
| over 3 recoveries | not seen in v2.6 | accepted |

## 13. Rules, and the new evidence

### 13.1 Questions only the organiser can answer

The notes list six, with a deadline of 20 January 2027, 12:00 JST. That is 03:00 UTC.

1. Which levels make up the 10 official runs?
2. Do they use the same gravity, airflow and wheel-grabber?
3. Is the hold 1.0 s, in simulated or wall time?
4. Do the 5 minutes start at Mission Start or at undock?
5. What are the two lower grades worth?
6. May the real robot's fans be driven directly in the final?

Check the date in your guidebook. We did not find it on JAXA's public pages.

### 13.2 Early start

The notes report that the judge does not detect movement before Mission Start. Using that could be worth 7.5 to 10 points on Very hard.

**The submission does not use it.** The rulebook says to start at undock. A rule that is not enforced is still a rule, and a referee can cancel a run.

### 13.3 The new controller, v5.0

It scored 181.42, 207.89 and 221.23 on the three levels, from three web runs.

The notes report 937 solves with no failures, and tracking within 5 mm.

**A small correction to the source notes:** they say it re-solves about every 7 ms. 7 to 9 ms is how long **one** solve takes. 937 solves in 383 s of judge time is about 2.4 per second.

**A small correction to the source notes:** they also compare its stopping distance, 4.4 m, with the 2 m abort. The abort measures distance from the plan. A planned stop can be long and still track well.

It absorbed pushes up to 94 mN. That is within what the fans can fight sideways. No controller can hold still against a push bigger than its fans.

The notes are honest about one gap: the web probe has not been run.

### 13.4 Flying through

The fly-through reports while still moving. In calm air it is faster.

```{raw} html
<div class="p8-card"><div class="p8-title">Calm is not the test</div><img class="p8-diagram" src="../_static/images/part-8/flythrough.svg" alt="Paired bars per level. Version 2.6 scores 157.9, 175.9 and 187.6. The fly-through scores 159.0, 172.7 and 185.6, lower on Hard and Very hard." loading="lazy"><p class="p8-caption">Scores as reported. The runs may not share all settings.</p></div>
```

Under the recorded gravity it scored less than v2.6 on Hard and Very hard. It needed 27 recoveries in 15 runs.

A moving report has less spare room than a parked one.

**A small correction to the source notes:** two of those runs show 4 recoveries, more than the limit of 3. The notes do not say the limit was raised. The v2.6 zero-abort baseline also ran with contact off, so compare only runs with the same flags.

**A small correction to the source notes:** the comparison table gives v2.6 a disturbed mean of 165.0. That is from another benchmark. The per-level table averages 173.8 for v2.6 and 172.4 for the fly-through.

### 13.5 The surprise

**A faster program in calm air can be a worse program in a storm.**

A number without its settings and its checks is a claim, not proof.

## 14. Labs

```{raw} html
<iframe class="p8-frame" title="Four short labs" src="../_static/interactive/part-8/labs.html" height="900" loading="lazy"></iframe>
```

## 15. Checkpoint quiz

```{raw} html
<iframe class="p8-frame" title="Checkpoint quiz" src="../_static/interactive/part-8/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 16. Cheat sheet and what's next

| Word | Meaning |
|---|---|
| headroom | the gap between what you ask and what the fans can give |
| excursion | how far you are pushed before you come back |
| braking wall | $d = v^2/2a$ |
| hand-back | JAXA's controller flies the rest |
| accepted risk | cheaper to live with than to fix |
| reported / verified | our log says it / the probe confirms it |

```{raw} html
<div class="p8-card"><div class="p8-title">Eleven rules</div><ol class="p8-rules"><li>List the enemy before the defence.</li><li>Kill the cheap idea with a count.</li><li>Ask what physics allows.</li><li>Leave room in the plan.</li><li>Test each margin on both sides.</li><li>Price a fix against the expected loss.</li><li>Retry what can be retried.</li><li>Give every wait an end.</li><li>Replay the failure before you fix it.</li><li>Record the settings and the checks.</li><li>Not every loophole is for using.</li></ol></div>
```

**Part 3 is complete.** Next is **Part 4 — Mission Planning** (and [Module 5.4](../part-05-simulation/module-5.4.md) builds the test tools used in this analysis).

**A teaser from the notes:** `localization_history.txt` has no timestamps, only about 190 pose lines per second. How can you get a clock back from it, and what must you assume?

When you are ready, move on to **Part 4 — Mission Planning**.
