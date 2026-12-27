# Lesson 30 — Module 6.6: Prediction — Flying on 0.1-Second-Old Senses

In the last lesson, you made a leg finish **sooner**.

A faster robot has a new problem. Its position report is **old**. By the time you read it, the robot has moved.

In this one, you will learn **how the controller fills that gap from its own memory.**

The most important principle of this module is:

> Do not guess the world. Replay your own commands, exactly as you sent them.

```{raw} html
<div class="m66-card"><div class="m66-title">A real free-flying robot</div><img class="m66-photo" src="../_static/images/module-6.6/photos/atmos-free-flyer.jpg" alt="A real photograph of a tall floating robot on a shiny black floor, made of three clear round plates with blue air tubes, thrusters, wiring, a small camera and a gripper arm with a yellow rubber duck on top." loading="lazy" style="max-width:420px"><p class="m66-caption">A free-flyer of the ATMOS testbed at KTH’s Space Robotics Laboratory. It floats on air and steers with thrusters. The testbed’s <a href="https://arxiv.org/abs/2501.16973">paper</a> says motion capture measures where the robots are. Any measurement like that takes time to arrive. Photo from the <a href="https://github.com/DISCOWER/w3_atmos/blob/main/figures/platform.jpg">ATMOS website repository</a> (GPL-3.0).</p></div>
```

**You need:** Modules 3.2 (hold the last command), 3.3 (sensor errors), 6.2 (the control law) and 6.4 (the fan limit).

**Where the numbers come from:** the code excerpts and settings come from the lesson notes. We recomputed their arithmetic and checked some settings in JAXA's public simulator.

We also built a **toy loop**: one direction of flight, with delay, fan lag and the control law. It is **not** your `ib2sim.py`.

Flight results and scores are **reported by the notes** and were not reproduced.

## 1. The problem: you steer from an old photo

The position report is about **0.1 s late**. At cruise, the robot moves 0.25 m every second.

$$0.25 \times 0.1 = 0.025\ \text{m} = 25\ \text{mm}$$

The report needs the robot within 50 mm. So this is **half the margin**, while moving.

```{raw} html
<div class="m66-card"><div class="m66-title">Old news</div><img class="m66-diagram" src="../_static/images/module-6.6/late-photo.svg" alt="A dashed circle shows the reported place and a solid circle, 25 millimetres ahead, shows where the robot really is." loading="lazy"></div>
```

**Your challenge:** the controller cannot make the report arrive sooner. How can it still know where the robot is **now**?

Keep your guess. Section 5 gives the answer.

## 2. Meet the six characters

You walk in the dark. You last saw the room a moment ago. But you know every step you took since.

```{raw} html
<div class="m66-card"><div class="m66-person"><svg class="m66-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7h4l2-3h6l2 3h4v13H3z"/><circle cx="12" cy="13" r="4"/></svg><div><b>1. The Late Photo</b><p>Shows where you were.</p></div></div><hr><div class="m66-person"><svg class="m66-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h13v18H6a2 2 0 010-4h13M9 7h7M9 11h7"/></svg><div><b>2. The Diary</b><p>Every order, with its time.</p></div></div><hr><div class="m66-person"><svg class="m66-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12a8 8 0 108-8H8M8 1L5 4l3 3M10 9l6 3-6 3z"/></svg><div><b>3. The Replay</b><p>Walks the diary up to now.</p></div></div><hr><div class="m66-person"><svg class="m66-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h16M5 15l10-10 4 4-10 10H5z"/></svg><div><b>4. The Honest Entry</b><p>Writes what was sent.</p></div></div><hr><div class="m66-person"><svg class="m66-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zM4 4l16 16"/></svg><div><b>5. The Blind Spots</b><p>What the diary cannot know.</p></div></div><hr><div class="m66-person"><svg class="m66-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z"/></svg><div><b>6. The Raw Guard</b><p>Checks safety without guesses.</p></div></div></div>
```

**Where the picture stops:** your steps are only what you **meant** to do. A push from someone else is not in your memory.

## 3. Character 1: The Late Photo

### 3.1 Picture it

A friend sends a photo of the bus. When you see it, the bus has already left that spot.

### 3.2 The rule

$$\Delta p = v\,\tau + \tfrac12 a\,\tau^2 \qquad \Delta\theta \approx \omega\,\tau$$

$\tau$ is the delay. $v$ is speed, $a$ acceleration and $\omega$ turn rate.

### 3.3 Work the cases

With $\tau = 0.1$ s:

| Motion | Error | Share of margin |
|---|---|---|
| cruise, 0.25 m/s | 25.0 mm | 50% of 50 mm |
| still speeding up, 0.034 m/s² | 25.17 mm | 50% |
| turning at 0.5 rad/s | 2.86° | 48% of 6° |
| parked | 0 mm | 0% |

**A small correction to the source notes:** they call 25.17 mm the error at cruise. Cruise means $a = 0$, so it is 25.0 mm. The extra 0.17 mm belongs to speeding up.

**Delay also costs phase.** The loop reacts to old news, so it reacts late.

| Loop | Notes: at $\omega_n$ | At the crossover |
|---|---|---|
| position | 6.9° | **12.9°** |
| turning | 14.3° | **26.9°** |

The **crossover** is the frequency where the loop's gain is 1. That is where delay matters for stability.

```{raw} html
<div class="m66-card"><div class="m66-title">Delay also costs phase</div><img class="m66-diagram" src="../_static/images/module-6.6/phase.svg" alt="Bars of phase lost. Position loop: 6.9 degrees in the notes against 12.9 at the crossover. Turning loop: 14.3 against 26.9." loading="lazy"></div>
```

**A small correction to the source notes:** they use $\omega_n$. The crossover is almost twice as high, so the cost is almost double. The delay alone still leaves room: 61° and 47° of phase.

```{raw} html
<iframe class="m66-frame" title="What the delay costs" src="../_static/interactive/module-6.6/delay.html" height="900" loading="lazy"></iframe>
```

### 3.4 The surprise

**A parked robot does not care about the delay.**

Old news about a still robot is still true. In the toy loop, three seconds after a leg, the error is under 0.3 mm with or without prediction.

So the 25 mm is a **moving** error. It matters for tracking, more than for a report made at rest.

## 4. Character 2: The Diary

### 4.1 Picture it

You write down each order as you give it, with the time.

### 4.2 The rule

```python
# Simplified from the source notes
self.cmd_hist.append((now, a_real, al_real))
t_nav = now - NAV_DELAY
while hist and hist[0][0] < t_nav - 0.2:
    hist.popleft()      # forget old pages
```

`a_real` is the acceleration in the **world**. `al_real` is the turn acceleration in the robot's **own** frame. Each matches the loop that reads it.

The diary starts reading at `t_nav`: the moment the report is **assumed** to describe.

### 4.3 Work the cases

| Question | Answer |
|---|---|
| Orders inside 0.1 s at 50 Hz | about 5 |
| Orders kept (0.1 + 0.2 s) | about 15 |
| Longest a command is held | 20 ms |

```{raw} html
<div class="m66-card"><div class="m66-title">What the replay reads</div><img class="m66-diagram" src="../_static/images/module-6.6/diary.svg" alt="A row of command blocks, 20 milliseconds each. A line marks now minus 0.1 seconds. Blocks after it, including the one straddling it, are used." loading="lazy"></div>
```

### 4.4 The surprise

**The first order you need was written before the window starts.**

It was still being held at `t_nav`. So you keep older pages, and clip the first one with `t_beg = max(tc, t_nav)`.

**A small correction to the source notes:** they also say the 0.2 s slack covers a pose that is older than 0.1 s. It cannot. `t_nav` is always `now - 0.1`, however old the pose really is.

## 5. Character 3: The Replay

### 5.1 Picture it

Start at the old photo. Do each step in your diary again. You arrive at now.

### 5.2 The rule

Each order is held until the next one. This is the **zero-order hold** from Module 3.2.

```python
# Simplified from the source notes
for i, entry in enumerate(hist):
    tc, a_w, al_b = entry
    t_end = next_time(i) or now
    t_beg = max(tc, t_nav)
    if t_end <= t_beg:
        continue
    dt = t_end - t_beg
    p = p + v*dt + 0.5*a_w*dt*dt
    v = v + a_w*dt
    q = q * turn(w, |w|*dt)  # own frame
    w = w + al_b*dt
```

This answers the challenge. You do not need a newer report. You **rebuild** the missing 0.1 s.

### 5.3 Work the cases

Speed 0.20 m/s at `t_nav`. Five orders of 0.034 m/s², 20 ms each.

| After | Speed (m/s) | Moved (mm) |
|---|---|---|
| 0 ms | 0.2000 | 0.00 |
| 20 ms | 0.2007 | 4.01 |
| 60 ms | 0.2020 | 12.06 |
| 100 ms | 0.2034 | 20.17 |

```{raw} html
<div class="m66-card"><div class="m66-title">Rebuilding the gap</div><img class="m66-diagram" src="../_static/images/module-6.6/staircase.svg" alt="Distance moved against time. The replayed line rises in five steps of 20 milliseconds to 20.2 millimetres. The raw report stays at zero." loading="lazy"><p class="m66-caption">From 0.20 m/s, five orders of 0.034 m/s².</p></div>
```

```{raw} html
<iframe class="m66-frame" title="Replay the diary" src="../_static/interactive/module-6.6/replay.html" height="800" loading="lazy"></iframe>
```

**Bias first, then replay.** The speed sensor reads about 7 mm/s wrong. Remove that **before** the replay. Otherwise the position picks up $0.00706 \times 0.1 = 0.7$ mm.

**A small correction to the source notes:** they say no later step can remove that 0.7 mm. It can, by also subtracting $b\tau$ from the position. Subtracting first is simply cleaner.

### 5.4 The surprise

**Two shortcuts cost almost nothing.**

| Shortcut | Size |
|---|---|
| drop $\tfrac12 a\,\Delta t^2$ from position | 0.034 mm per window |
| the turn uses the rate at the start of each step | 0.006° per step |

The code keeps the first term, since it is free. It accepts the second.

A side note: `dt = min(0.1, now - t_last)` in the notes protects the **integral** term from a clock jump. It is not part of the replay.

## 6. Character 4: The Honest Entry

### 6.1 Picture it

You asked for a big step. Your legs managed a small one. Write down the small one.

### 6.2 The rule

```python
# Simplified from the source notes
F, T = self._limit(F, T)  # fit fans
a_real = rotate(q, F) / MASS
al_real = (T - gyro) / INERTIA
```

This answers last lesson's question. The wish is bigger than what was sent, so a diary of wishes runs **ahead** of the robot.

The gyro part is the twist that cancels the spinning-top effect. It does not speed up the turn, so take it out.

### 6.3 Work the cases

You wish for 0.05 m/s². The limit allows 0.03.

$$\Delta v = 0.02 \times 0.1 = 2\ \text{mm/s}$$

$$2.16 \times 0.002 = 0.0043\ \text{m/s}^2$$

That is 14% of the 0.03 you have.

```{raw} html
<div class="m66-card"><div class="m66-title">Sent or wished?</div><img class="m66-diagram" src="../_static/images/module-6.6/wish.svg" alt="Three cases. Deep in the limit both diaries send the same 0.022. Leaving the limit they send 0.0135 and 0.0092. Braking they send minus 0.0115 and minus 0.0158." loading="lazy"><p class="m66-caption">Present order, computed with each diary.</p></div>
```

```{raw} html
<iframe class="m66-frame" title="Wish or command?" src="../_static/interactive/module-6.6/wish.html" height="900" loading="lazy"></iframe>
```

The gyro term is at most $0.069 \times \omega_y\,\omega_z$.

| Turn | Worst gyro term | Speed error in 0.1 s |
|---|---|---|
| notes: $\omega_y = \omega_z = 0.5$ | 0.0172 rad/s² | 0.099 °/s |
| total rate 0.5 rad/s | 0.0086 rad/s² | 0.049 °/s |

**A small correction to the source notes:** their worst case has a total turn rate of 0.71 rad/s. The plan caps the total at 0.5.

### 6.4 The surprise

**While the fans are maxed out, a wrong diary changes nothing.**

The output is the limit either way. In the toy loop we tried 360 recoveries with each diary.

| | Sent orders | Wished orders |
|---|---|---|
| speed error, 0.5 m case, 200 Hz reports | 0.2 mm/s | 16 mm/s |
| difference in overshoot, all 360 | — | under 0.1 mm |
| difference in settle time, all 360 | — | under 0.01 s |

**A small correction to the source notes:** they say a 41 mm/s error can flip the correction near the target. But 41 mm/s needs a huge command, far from the target. Near the target, commands are small, so the error is small.

Also, the error does not always have the same sign. While **braking**, the order points backwards, so the sign flips.

Still record what you sent. It is two lines, and it is the truth.

## 7. Character 5: The Blind Spots

### 7.1 Picture it

Your diary has your steps. It has no line for the person who bumped you.

### 7.2 The rule

| Not in the diary | Error | Size in 0.1 s |
|---|---|---|
| fan lag, 10 ms | $a\,\tau_f\,\tau$ | 0.034 mm |
| a 0.14 N push | $\tfrac12 (F/m)\,\tau^2$ | 0.22 mm |
| fan noise | averages out | small |
| pose waiting to be used | $v \times$ the gap between reports | **up to 12.5 mm** |

The last one assumes reports come every 0.05 s (20 Hz), as the notes say. The code treats every pose as exactly 0.1 s old. A pose that arrived 40 ms ago is really 0.14 s old.

```{raw} html
<div class="m66-card"><div class="m66-title">The waiting pose</div><img class="m66-diagram" src="../_static/images/module-6.6/age.svg" alt="A step line of pose age with 20 hertz reports and 50 hertz control. It moves between 100 and 140 milliseconds, above the assumed 100." loading="lazy"><p class="m66-caption">Reports at 20 Hz, control at 50 Hz, both starting together.</p></div>
```

### 7.3 Work the cases

The correction is 25.17 mm. Compare it with what is left.

| Left over | Ratio |
|---|---|
| fan lag, 0.034 mm | 740 to 1 |
| push, 0.22 mm | 115 to 1 |
| waiting pose, 12.5 mm | **2 to 1** |

```{raw} html
<div class="m66-card"><div class="m66-title">The residual ledger</div><img class="m66-diagram" src="../_static/images/module-6.6/ledger.svg" alt="Bars in millimetres: 25.2 to correct, then left over 12.5 from the waiting pose, 0.22 from a push and 0.034 from fan lag." loading="lazy"></div>
```

```{raw} html
<iframe class="m66-frame" title="The blind spots" src="../_static/interactive/module-6.6/ledger.html" height="900" loading="lazy"></iframe>
```

**A small correction to the source notes:** they say the waiting pose beats fan lag about 50 times. It is about 370 times (50 is nearer the push). Their "100 to 1" and "740 to 1" summaries also leave the biggest item out.

The notes also say feedback absorbs it. Feedback cannot fix an error in **what it measures**. It does no harm at rest, because it is zero there.

### 7.4 The surprise

**The size of this error depends on your simulator's report rate.**

In JAXA's public simulator, the settings give a 0.1 s delay and reports at **200 Hz**, not 20 Hz. Then the gap is 5 ms: at most 1.25 mm.

That simulator also stamps each pose with the time it was **true**. So the notes' fix would work there:

$$t_{nav} = \text{header stamp}$$

That replaces `now - 0.1`.

There is a second way. The notes say the code saves each pose's **arrival** time. `arrival - 0.1` also removes the waiting, if the true delay is 0.1 s.

**Check both in your own setup:** the report rate, and what your stamp means. A stamp taken at sending time would need the 0.1 s taken off.

## 8. Character 6: The Raw Guard

### 8.1 Picture it

A guard does not trust your diary. He looks at the last photo himself.

### 8.2 The rule

```python
# Simplified from the source notes
dp = distance(nav[0], p)  # raw
da = angle(nav[2], q)
if (dp > TRACK_POS_FAIL_M
        or da > TRACK_ATT_FAIL_DEG):
    raise FanAbort('tracking error')
```

The control law uses the **replayed** pose. The safety check uses the **raw** one.

```{raw} html
<div class="m66-card"><div class="m66-title">Two readers, one report</div><img class="m66-diagram" src="../_static/images/module-6.6/guard.svg" alt="The raw report splits two ways. One path is replayed and used for control. The other goes straight to the abort check." loading="lazy"></div>
```

### 8.3 Work the cases

| If the replay is… | Control | Abort check |
|---|---|---|
| right | tracks well | sees the real, slightly old pose |
| badly wrong | tracks badly | **still** sees the drift |

### 8.4 The surprise

**The guard's picture includes the delay.**

At cruise, a perfectly flown robot looks about 25 mm behind the plan to this check. The abort limit must leave room for that.

## 9. Test it yourself: the toy loop

### 9.1 What it is

A 3 m leg in one direction. The notes' gains. A 0.1 s delay and 10 ms fan lag. No noise, no integral term.

### 9.2 What it showed

Largest distance from the plan during the leg:

| Controller | Reports at 20 Hz | Reports at 200 Hz |
|---|---|---|
| no prediction | 31.8 mm | 26.5 mm |
| replay from `now - 0.1` | 5.5 mm | 0.3 mm |
| replay from the stamp | 0.3 mm | 0.3 mm |

```{raw} html
<div class="m66-card"><div class="m66-title">Our toy loop</div><img class="m66-diagram" src="../_static/images/module-6.6/loop-compare.svg" alt="Three lines of distance from the plan over a 3 metre leg. Without prediction it reaches about 30 millimetres, with replay about 5, and with the time stamp under 1." loading="lazy"><p class="m66-caption">A toy, not your simulator.</p></div>
```

```{raw} html
<iframe class="m66-frame" title="Fly the toy loop" src="../_static/interactive/module-6.6/loop.html" height="900" loading="lazy"></iframe>
```

### 9.3 The surprise

**At 20 Hz, one line makes the toy 16 times better. At 200 Hz, it changes nothing.**

So measure the report rate first.

## 10. Case study: three lies to the robot

### 10.1 What the notes report

The test made three things false, and told the controller nothing:

- the robot is 15% heavier,
- each fan pushes 15% less,
- the report is 0.2 s late, not 0.1 s.

| Metric | Reported |
|---|---|
| Time | 219.0 s (normal 151.4 s) |
| Score | 139.7 pt (normal 164.5) |
| Checkpoints | 8/8 Lv3, goal reached, no aborts |
| Worst pose the judge saw | 0.052 m, 5.0° |

Both scores match $110 \times (1 + \text{time left}/300)$. The loss is all time.

### 10.2 Reading the estimate

The true acceleration is $0.85/1.15 = 0.739$ of the computed one.

**A small correction to the source notes:** that is 26% **less** than computed. It means the computed value is 35% **too big**.

The notes add 6.2 mm (weak fans) and 25 mm (extra delay) to get 31 mm.

**A small correction to the source notes:** three things are off.

- The weak fans weaken the spring too: $0.034 \times 0.261 / (0.739 \times 1.44) = 8.3$ mm.
- That part happens only while speeding up or braking, not at cruise.
- The 52 mm was at a **hold**. A parked robot has neither error, so the estimate cannot explain it.

### 10.3 What prediction itself added

The test never switched prediction off. The toy can (20 Hz reports):

| Toy case | With prediction | Without |
|---|---|---|
| all true | 5.5 mm | 31.8 mm |
| weak fans only | 12.8 mm | 30.7 mm |
| extra delay only | 32.2 mm | 58.6 mm |
| all three | 31.7 mm | 55.4 mm |

```{raw} html
<div class="m66-card"><div class="m66-title">Three lies, with and without replay</div><img class="m66-diagram" src="../_static/images/module-6.6/lies.svg" alt="Four pairs of bars. With replay against without: all true 5.5 and 31.8, weak fans 12.8 and 30.7, extra delay 32.2 and 58.6, all three 31.7 and 55.4 millimetres." loading="lazy"><p class="m66-caption">A toy, not your simulator. Reports at 20 Hz.</p></div>
```

**Even a wrong replay helped.** The errors also do not simply add up.

### 10.4 What the test shows

The run was slower but still correct. That supports the design: **prediction buys accuracy, feedback keeps you safe.**

It is one run. It does not prove the layering for every fault.

The notes also report older tests: fine up to 30 mN pushes, 0.2 s delay, 20 Hz control and 8% more mass. It broke at 50 mN, then handed control back.

## 11. The code, in order

1. Read the report. Subtract the speed bias.
2. Drop diary pages older than `t_nav - 0.2`.
3. Replay from `t_nav` to `now`.
4. Run the control law with the replayed `p`, `v`, `q`, `w`.
5. Limit the order to fit the fans.
6. Write the **limited** order in the diary.

`brake()` does steps 5 and 6 the same way. A diary that is right only while cruising would fail at the handover.

The predictor also copies the lists it is given, so it never changes the caller's report.

The integral is tested on the replayed position. When the fans are maxed out, it stops **growing**. Its stored value still acts.

## 12. All together

```{raw} html
<div class="m66-card"><div class="m66-title">One control tick</div><div class="m66-flow"><div class="m66-panel"><b>1. Old report</b><p class="m66-caption">position, speed, attitude, turn rate</p></div><span class="m66-arrow">↓</span><div class="m66-panel"><b>2. Remove the bias</b><p class="m66-caption">the known speed offset</p></div><span class="m66-arrow">↓</span><div class="m66-panel"><b>3. Replay</b><p class="m66-caption">every order since t_nav</p></div><span class="m66-arrow">↓</span><div class="m66-panel"><b>4. Control law</b><p class="m66-caption">compare with the plan at now</p></div><span class="m66-arrow">↓</span><div class="m66-panel"><b>5. Limit</b><p class="m66-caption">fit the fans</p></div><span class="m66-arrow">↓</span><div class="m66-panel"><b>6. Write it down</b><p class="m66-caption">the limited order</p></div></div></div>
```

**The whole module in one line:**

$$\text{now} = \text{old report} + \text{my orders since}$$

## 13. Labs

```{raw} html
<iframe class="m66-frame" title="Four short labs" src="../_static/interactive/module-6.6/labs.html" height="900" loading="lazy"></iframe>
```

## 14. Checkpoint quiz

```{raw} html
<iframe class="m66-frame" title="Checkpoint quiz" src="../_static/interactive/module-6.6/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 15. Cheat sheet

**Rules**

1. Remove the bias, then replay.
2. Hold each order until the next one.
3. Write the order you **sent**, after the limit.
4. Take the gyro part out of the turn.
5. Abort checks read the raw pose.
6. Know your report rate and your time stamp.

**Numbers**

| Name | Value |
|---|---|
| Delay | 0.1 s |
| Error at cruise | 25 mm, 2.86° at 0.5 rad/s |
| Diary kept | 0.3 s |
| Fan lag left over | 0.034 mm |
| Push left over | 0.22 mm |
| Waiting pose | up to 12.5 mm at 20 Hz |

**Glossary**

| Word | Meaning |
|---|---|
| Prediction | filling the gap with your own orders |
| Zero-order hold | an order stays until the next one |
| `cmd_hist` | the diary of sent orders |
| Saturation | fans at their limit |
| Header stamp | the time written on a message |
| Crossover | where the loop's gain is 1 |

## 16. What's next

**Module 6.7 — The wrench computation, line by line.**

You now have a fast plan, a present-time position and a control law. Next, they become the one function that runs 50 times a second.

**A question to carry with you:** `_limit` sets the **twist** first, then shrinks the force to fit. Why does turning go first? What would a report cost if it were the other way round?

When you are ready, say **"next"** and we begin Module 6.7.
