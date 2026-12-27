# Module 3.6 — The Return-Speed Braking Curve

In the last lesson, you followed one order through `wrench()`. The Speed Governor capped how fast the robot heads back.

Now you build that cap. It is one function, `return_speed`.

In this lesson, you will learn **how fast you may come back, and what that promise assumes.**

The most important principle of this module is:

> Never plan to brake harder than you are sure you can.

```{raw} html
<div class="m68-card"><div class="m68-title">What lies past the line</div><img class="m68-photo" src="../_static/images/module-6.8/photos/kibo-racks.jpg" alt="A photograph of two equipment rack fronts inside the Japanese Kibo module: one with a screen, switches and cables, and one holding a blue bag of strapped white packages." loading="lazy" style="max-width:460px"><p class="m68-caption">Two rack fronts inside Kibo, the Japanese module where Int-Ball2 flies. Flying past a line matters in a room with walls. A surface picture from NASA’s <a href="https://github.com/nasa/astrobee_media">Astrobee simulator media</a>, used under <a href="https://www.nasa.gov/multimedia/guidelines/index.html">NASA’s media guidelines</a>. Cropped. No date is given.</p></div>
```

**You need:** Modules 2.6 ($d = v^2/2a$), 2.7 (fan load), 3.4 (pulses), 6.2 (`VC_MAX`) and 6.7 (turn first).

**Where the numbers come from:** the code and settings come from the lesson notes. We recomputed their arithmetic with the fan layout from JAXA's public simulator.

We also built a **toy**: one line of travel, the notes' gains and settings, a 10 ms fan lag, no delay, noise or trim. It is **not** your `fanctl.py`.

Flight results and scores are **reported by the notes** and were not reproduced.

## 1. The problem: come back fast, not past

A pulse shoves the robot half a metre off its line.

The old rule was to return at 6 cm/s, always. The notes report about 28 s lost that way on Normal.

A faster fixed cap has its own problem. The robot arrives fast and flies past.

**Your challenge:** a team assumed stronger braking, 65% instead of 40%. How can that end in flying past?

Keep your guess. Section 7 gives the answer.

## 2. Meet the six characters

Picture a car rolling toward a red light.

```{raw} html
<div class="m68-card"><div class="m68-person"><svg class="m68-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4v16h16M5 18c1-7 6-11 14-12"/></svg><div><b>1. The Stopping Chart</b><p>How fast you may go at each distance.</p></div></div><hr><div class="m68-person"><svg class="m68-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v18M12 5h7l2 2.5-2 2.5h-7M12 12H5l-2 2.5L5 17h7"/></svg><div><b>2. The Three Signs</b><p>Ceiling, curve and floor.</p></div></div><hr><div class="m68-person"><svg class="m68-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 13l3 0 3 7 4-16h8"/></svg><div><b>3. The Square Root</b><p>Why the curve has that shape.</p></div></div><hr><div class="m68-person"><svg class="m68-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 3v9l7 6"/></svg><div><b>4. The Brake Budget</b><p>What the fans will really give.</p></div></div><hr><div class="m68-person"><svg class="m68-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h13M12 8l4 4-4 4M19 5v14"/><circle cx="22" cy="12" r="1"/></svg><div><b>5. The Overshoot</b><p>What happens if the chart lies.</p></div></div><hr><div class="m68-person"><svg class="m68-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21V6l2-3 2 3v15M16 21V6l2-3 2 3v15M2 10h20M2 16h20"/></svg><div><b>6. The Fence</b><p>The abort line at 2 m.</p></div></div></div>
```

**Where the picture stops:** a car brakes with its brakes. This robot brakes with the same fans that turn it.

## 3. Character 1: The Stopping Chart

### 3.1 Picture it

A road sign says how fast you may go and still stop in time. The closer the light, the lower the number.

### 3.2 The rule

Stopping from speed $v$ takes $v^2/2a$. Turn that around:

$$v = \sqrt{2a\,(d - m)}$$

$d$ is the distance to the line. $m$ is a 3 cm reserve. $a$ is the braking you **assume**:

$$a = \texttt{RET_ETA} \times \frac{\text{force cap}}{\text{mass}}$$

```python
# Simplified from the source notes
if RET_ETA <= 0 or d <= 0.03:
    return VC_MAX            # 0.06
u_b = rot(conj(q), e / d)    # body
a = RET_ETA * force_cap(u_b) / MASS
v = sqrt(2 * a * (d - 0.03))
return max(0.06, min(0.20, v))
```

`RET_ETA <= 0` is a **kill switch**. It gives back the old fixed cap, so you can compare them fairly.

The cap limits only the correction speed `vc`. The target's own speed, its push and the trim are untouched. The arrow is shortened, never bent.

### 3.3 Work the cases

The return is sideways. The fans can push 99.6 mN that way.

| Distance | Speed asked | Cap |
|---|---|---|
| 15 cm | 10.0 cm/s | 6 cm/s |
| 42 cm | 28.0 cm/s | 9.8 cm/s |
| 56 cm | 37.3 cm/s | 11.5 cm/s |
| 1.00 m | 66.7 cm/s | 15.5 cm/s |
| 2.00 m | 133 cm/s | 20 cm/s |

The fans are fixed to the body. So when the robot turns, the cap changes. At 1 m it is 20 cm/s nose-first, 15.5 sideways and 13.1 in the weakest direction.

```{raw} html
<div class="m68-card"><div class="m68-title">The braking curve</div><img class="m68-diagram" src="../_static/images/module-6.8/curve.svg" alt="Speed cap against distance for three directions. Each is flat at 6 near the line, then rises in a curve. Nose first reaches the ceiling of 20 first, at 92 centimetres." loading="lazy"><p class="m68-caption">RET_ETA 0.4, ceiling 0.20 m/s.</p></div>
```

```{raw} html
<iframe class="m68-frame" title="The stopping chart" src="../_static/interactive/module-6.8/curve.html" height="900" loading="lazy"></iframe>
```

### 3.4 The surprise

**The robot does not ride this curve all the way in.**

Near the line, other rules take over.

## 4. Character 2: The Three Signs

### 4.1 Picture it

A motorway limit, then an exit curve, then a crawl through the car park.

### 4.2 The rule

| Distance | Who decides | Speed |
|---|---|---|
| far | ceiling, `RET_VMAX` | 20 cm/s |
| middle | the curve | shrinks as you close |
| near | floor, `VC_MAX` | at most 6 cm/s |
| under 9 cm | the plain spring | 0.667 × distance |

$$d_{floor} = m + \frac{0.06^2}{2a}, \qquad d_{ceil} = m + \frac{0.20^2}{2a}$$

### 4.3 Work the cases

| Direction | Curve starts | Ceiling starts |
|---|---|---|
| weakest | 23 cm | 2.30 m |
| sideways | 18 cm | 1.65 m |
| up or down | 15 cm | 1.35 m |
| nose first | 11 cm | 92 cm |

In the weakest direction the ceiling **never acts**. It would start beyond the 2 m abort line.

```{raw} html
<div class="m68-card"><div class="m68-title">Four zones</div><img class="m68-diagram" src="../_static/images/module-6.8/zones.svg" alt="Four horizontal strips, one per direction, from the line to 2 metres. Each starts with the spring up to 9 centimetres, then the floor, the curve and, except in the weakest direction, the ceiling." loading="lazy"><p class="m68-caption">Computed from JAXA’s fan layout.</p></div>
```

### 4.4 The surprise

**The curve is a middle-distance rule.** Inside 11 to 23 cm, the floor decides.

**A small correction to the source notes:** they draw three zones, with 6 cm/s all the way to the line. Below 9 cm there is a fourth. The spring asks for less than 6 cm/s, so it slows the robot gently.

## 5. Character 3: The Square Root

### 5.1 Picture it

One driver slows in step with the distance left. Another brakes evenly the whole way.

### 5.2 The rule

A straight-line rule, $v = kd$, needs braking of $k^2 d$. The farther out you are, the harder it asks.

| Distance | Braking the straight line needs |
|---|---|
| 10 cm | 0.044 m/s² |
| 1 m | 0.444 m/s² |
| most the fans give, sideways | 0.029 m/s² |

This uses $k = 0.667$. At 1 m it asks 15 times too much.

The square root asks for the **same** braking everywhere. It also reaches the 3 cm mark in a finite time:

$$T = \sqrt{\frac{2\,(d_0 - m)}{a}}$$

**A small correction to the source notes:** they call the square root the only shape that obeys the limit and arrives. It is not the only one. A slow constant crawl does both. The square root's merit is **the most speed** for a fixed braking.

The control loop keeps up well. In the weakest direction it trails the curve by only 4.1 mm/s.

### 5.3 Work the cases

Weakest direction, turn quiet. Time to get back within 5 cm, in the toy:

| Start | Old cap | With curve | Saved |
|---|---|---|---|
| 0.56 m | 10.0 s | 9.3 s | 0.8 s |
| 1.00 m | 17.4 s | 13.7 s | 3.6 s |

The notes' formula gives savings of 1.3 s and 4.7 s. They call it an upper bound, and the toy agrees.

```{raw} html
<div class="m68-card"><div class="m68-title">Straight line or square root</div><img class="m68-diagram" src="../_static/images/module-6.8/ramps.svg" alt="Braking needed against distance. The straight-line rule climbs steadily to 0.44. The square root stays flat at 0.012, below the most the fans can give, 0.029." loading="lazy"><p class="m68-caption">The straight line here is the spring’s own ratio.</p></div>
```

```{raw} html
<iframe class="m68-frame" title="Old cap against the curve" src="../_static/interactive/module-6.8/race.html" height="850" loading="lazy"></iframe>
```

### 5.4 The surprise

**15 cm off sideways, the new code is no faster than the old one.** Both are on the 6 cm/s floor.

## 6. Character 4: The Brake Budget

### 6.1 Picture it

A family pays the rent first. Food gets what is left.

### 6.2 The rule

A fan may work up to 0.95 of its limit. The turn may take 0.57 first. The push keeps at least 0.38.

The curve assumes 0.40. Compare the two:

$$R = \frac{\text{assumed braking}}{\text{real braking}}$$

$R$ above 1 means the chart promises too much.

| Turn demand | Push share | $R$ at 0.40 | $R$ at 0.65 |
|---|---|---|---|
| quiet | 0.95 | 0.42 | 0.68 |
| full | 0.38 | **1.05** | **1.71** |

### 6.3 Work the cases

We checked the 0.38 with JAXA's fan layout.

| Direction | Push left with a full turn |
|---|---|
| nose, sideways, up-down | exactly 0.38 |
| weakest | about 0.45 or more |

```{raw} html
<div class="m68-card"><div class="m68-title">The brake budget</div><img class="m68-diagram" src="../_static/images/module-6.8/budget.svg" alt="Four bars. Real push share is 0.95 with a quiet turn and 0.38 with a full turn. The curve assumed 0.40, or 0.65 in the rejected version." loading="lazy"></div>
```

```{raw} html
<iframe class="m68-frame" title="The brake budget" src="../_static/interactive/module-6.8/budget.html" height="750" loading="lazy"></iframe>
```

### 6.4 The surprise

**The 0.40 is only 5% bolder than the worst case.**

The notes themselves call this link a strong inference, not a documented reason.

The budget does not save you **during** a pulse. A full turn leaves about 32 mN in the weakest direction. The pulse is 140 mN.

## 7. Character 5: The Overshoot

### 7.1 Picture it

The sign assumed a dry road. The road is wet.

### 7.2 The rule

The notes give the distance flown past the line as:

$$(R - 1)\,d - R\,m$$

It assumes you are **already at the curve's speed** when you are $d$ away.

Start from rest instead, and speed up with the same weak push:

$$\frac{(R - 1)\,d - 2R\,m}{1 + R}$$

### 7.3 Work the cases

The 0.65 setting, a full turn all the way, 1 m out:

| How the robot starts | Past the line |
|---|---|
| already at curve speed | 66 cm |
| from rest (formula) | 22 cm |
| from rest (toy) | 24 cm |

So here is the answer to the challenge. The curve asked for braking the fans could not give. The robot stayed too fast, too long.

**A small correction to the source notes:** 66 cm at 1 m, and 1.37 m at 2 m, need a robot already flying at full curve speed there. One that starts from rest goes about 24 cm and 51 cm past.

Now all the settings, sideways, full turn, from rest:

| Start | 0.40 | 0.65 | Old cap |
|---|---|---|---|
| 56 cm | 7 cm | 12 cm | 7 cm |
| 1 m | 7 cm | 24 cm | 7 cm |
| 2 m | 8 cm | 51 cm | 7 cm |

**A small correction to the source notes:** they say 0.40 stops short out to 0.6 m and goes at most 7 cm past at 2 m, "inside the report margin". 7 cm is **outside** the 5 cm margin. It is inside the 10 cm Lv3 band.

```{raw} html
<div class="m68-card"><div class="m68-title">Coming home with a full turn</div><img class="m68-diagram" src="../_static/images/module-6.8/overshoot.svg" alt="Distance to the line against time from 1 metre. The 0.40 setting dips 7 centimetres past the line. The 0.65 setting dips 24 centimetres past before coming back." loading="lazy"><p class="m68-caption">Toy, sideways, from rest at 1 m. The extreme case.</p></div>
```

```{raw} html
<iframe class="m68-frame" title="When the chart lies" src="../_static/interactive/module-6.8/overshoot.html" height="950" loading="lazy"></iframe>
```

### 7.4 The surprise

**With a full turn, even the old code goes 7 cm past.**

The cause is the floor, not the curve. From 6 cm/s, this weak push needs 15 cm to stop. The spring only starts slowing at 9 cm.

This is the extreme case. It needs a full turn **while braking**. In our 3D toy, we added a 90° turn error and a spin. The turn settled first. Neither setting went even 1 cm past.

## 8. Character 6: The Fence

### 8.1 Picture it

A fence at the field's edge. Cross it and the game stops.

### 8.2 The rule

The abort line is `TRACK_POS_FAIL_M = 2.0`. It moved out from 1 m together with the curve.

A wider fence with the old 6 cm/s cap would mean a long walk back: 30 s from 1.8 m.

**A small correction to the source notes:** they say the robot would then time out. 30 s is inside the 60 s of extra time. It is slow, but not a failure by itself.

### 8.3 Work the cases

A steady 140 mN pulse for 16 s, fought as hard as the fans can:

| Direction | Notes' distance | Toy, farthest |
|---|---|---|
| up or down | 0.96 m | 1.33 m |
| sideways | 1.81 m | **2.82 m** |
| weakest | 2.89 m | 6.09 m |

The toy figures ignore walls.

**A small correction to the source notes:** their distances are where the robot is **when the pulse ends**. It is still moving out, sideways at 23 cm/s. Stopping adds almost a metre.

This holds if the pulse is a steady 140 mN for all 16 s, which gives the notes' three numbers. Check the pulse shape in [Module 5.1](../part-05-simulation/module-5.1.md).

```{raw} html
<div class="m68-card"><div class="m68-title">After the pulse</div><img class="m68-diagram" src="../_static/images/module-6.8/pulse.svg" alt="Distance against time. Sideways, the robot is at 1.9 metres when the 16 second pulse ends and drifts on to 2.8 metres, past the 2 metre abort line. Up or down peaks at 1.3 metres." loading="lazy"><p class="m68-caption">Toy. A steady 140 mN for 16 s. No walls.</p></div>
```

```{raw} html
<iframe class="m68-frame" title="After the pulse" src="../_static/interactive/module-6.8/pulse.html" height="950" loading="lazy"></iframe>
```

### 8.4 The surprise

**So 2 m does not cover the sideways case.** In the toy, the abort trips at 16.4 s.

## 9. Three returns by hand

### 9.1 Return A: 56 cm sideways, turn quiet

| Step | Sum | Result |
|---|---|---|
| assumed braking | $0.4 \times 0.0996 / 3.216$ | 0.01239 m/s² |
| curve speed | $\sqrt{2 \times 0.01239 \times 0.53}$ | 11.5 cm/s |
| speed asked | $0.667 \times 0.56$ | 37.3 cm/s |
| used | the smaller | **11.5 cm/s** |

### 9.2 Return B: 1 m sideways

| Step | Result |
|---|---|
| curve speed | 15.5 cm/s |
| speed asked | 66.7 cm/s |
| back within 5 cm, old | 17.0 s |
| back within 5 cm, curve | 11.9 s |

### 9.3 Return C: the 0.65 setting, full turn, 1 m

| Step | Result |
|---|---|
| assumed braking | 0.0201 m/s² |
| real braking | 0.0118 m/s² |
| $R$ | 1.71 |
| curve speed | 19.8 cm/s |
| stop needs, at that speed | 1.66 m |
| past the line | **66 cm** |

This is the "already at speed" case.

## 10. Case study: 28 seconds, then a proof

### 10.1 The measurement (run W7)

The notes report a perfect sweep. But Normal took 201.4 s against a 178 s plan.

| Leg | Max error | Return at 6 cm/s | Logged loss |
|---|---|---|---|
| CP6 | 15 cm | 2.5 s | 8.8 s |
| CP8 | 42 cm | 7.0 s | 10.3 s |
| CP5 | 56 cm | 9.3 s | 8.8 s |

**A small correction to the source notes:** they say the gap between the last two columns is time spent fighting the pulse. For CP5 the loss is **smaller** than the return, so the columns do not line up that way.

For these three legs, the toy says the curve saves only this much in total:

| Direction | Saved |
|---|---|
| weakest | 1.0 s |
| sideways | 2.2 s |
| up or down | 3.0 s |
| nose first | 4.8 s |

So expect a few seconds back, not 28.

### 10.2 The test (runs S2 and S3)

The notes report a gain of **+1.2 points**, with 200 of 200 runs perfect against 199 before. That is about 3.3 s.

### 10.3 The live run (W8)

A pulse moved the robot 78.5 cm. It came back cleanly, with no overshoot.

**A small correction to the source notes:** they say the formula predicted this, with 1 cm. That formula is for a full turn and a robot already at speed. With a quiet turn the toy goes under 1 mm past. With a full turn, 7 cm. A clean return fits a quiet turn. It does not test the formula.

### 10.4 The rejected variant

The bolder 0.65 and 0.25 cost 85 points in one Very hard run.

The team's rule: a better average **and** no more failures.

## 11. The code, in order

1. Find the error $e$ and its length $d$.
2. Switched off, or within 3 cm? Use 6 cm/s.
3. Turn the direction into the body frame.
4. Look up what the fans can push that way.
5. Take 0.4 of it, divided by mass.
6. Apply the curve. Keep it between 6 and 20 cm/s.
7. In `wrench`, shorten `vc` if it is over the cap.

It costs one `fans.load` per cycle. The limiter can use over 20 in one cycle.

## 12. All together

```{raw} html
<div class="m68-card"><div class="m68-title">One call of return_speed</div><div class="m68-flow"><div class="m68-panel"><b>Distance</b><p class="m68-caption">how far from the line</p></div><span class="m68-arrow">↓</span><div class="m68-panel"><b>Capacity</b><p class="m68-caption">what the fans can push that way</p></div><span class="m68-arrow">↓</span><div class="m68-panel"><b>Curve</b><p class="m68-caption">speed you can still stop from</p></div><span class="m68-arrow">↓</span><div class="m68-panel"><b>Clamp</b><p class="m68-caption">keep it between 6 and 20 cm/s</p></div></div></div>
```

**The whole module in one line:**

$$\text{distance} \rightarrow \text{capacity} \rightarrow \text{curve} \rightarrow \text{clamp}$$

| The curve does not cover | What handles it |
|---|---|
| late reports, up to 1 cm at 20 cm/s | feedback |
| fan lag, 2 mm | feedback |
| a pulse stronger than the fans | abort and recovery |
| the last few centimetres | floor, spring and settle gate |

The late-report figure assumes a report every 0.05 s. Check your own rate.

## 13. Labs

```{raw} html
<iframe class="m68-frame" title="Four short labs" src="../_static/interactive/module-6.8/labs.html" height="900" loading="lazy"></iframe>
```

## 14. Checkpoint quiz

```{raw} html
<iframe class="m68-frame" title="Checkpoint quiz" src="../_static/interactive/module-6.8/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 15. Cheat sheet

**Rules**

1. Cap speed by distance, not by one number.
2. Assume no more braking than the fans will really give.
3. The floor and spring rule the final approach.
4. A pulse's distance is not over when the pulse is.
5. Keep a change only if nothing new fails.

**Numbers**

| Name | Value |
|---|---|
| `RET_ETA` | 0.4 |
| `RET_VMAX` | 20 cm/s |
| `VC_MAX` | 6 cm/s |
| `RET_MARGIN_M` | 3 cm |
| Push share, full turn | 0.38 |
| Abort line | 2.0 m |

**Glossary**

| Word | Meaning |
|---|---|
| Braking curve | allowed speed for each distance |
| Assumed braking | what the curve promises |
| Real braking | what the limiter leaves |
| $R$ | assumed divided by real |
| Floor, ceiling | the lowest and highest cap |
| Overshoot | distance flown past the line |

**Check which robot you fly.** The notes use 3.216 kg. JAXA's public simulator now loads 3.324 kg, which changes the braking a little.

## 16. What's next

**Module 3.7 — Braking and handover.**

The curve brings the robot back to its target. Next you learn what happens when it must stop completely.

**A question to carry with you:** `brake_to_rest` waits for low speed **and** low spin. `brake_and_release` checks only speed. Why does one need the spin check and not the other?

When you are ready, move on to **Module 3.7**.
