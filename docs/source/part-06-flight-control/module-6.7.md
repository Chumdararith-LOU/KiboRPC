# Lesson 31 — Module 6.7: The Wrench Computation, Line by Line

In the last lesson, you rebuilt **where the robot is now**.

Now you turn that into an order for the fans. It takes one function, `wrench()`, run every 20 ms.

In this lesson, you will learn **how that function works, and who wins when the fans cannot do everything.**

The most important principle of this module is:

> Ask for what you want. Send only what fits. Write down what you sent.

```{raw} html
<div class="m67-card"><div class="m67-title">The fans at the end of the line</div><img class="m67-photo" src="../_static/images/module-6.7/photos/int-ball2-fan-side.jpg" alt="A photograph of the white and black ball-shaped Int-Ball2 robot seen from one side, with four round fan grilles in its black panels, a blue light ring and two small lenses." loading="lazy" style="max-width:360px"><p class="m67-caption">One side of an Int-Ball2, with four of its eight fan openings. Everything in this lesson ends up as an order to those fans. A surface picture from the 3D model in <a href="https://github.com/jaxa/int-ball2_simulator">JAXA’s public simulator</a> (Apache 2.0). No date is given.</p></div>
```

**You need:** Modules 2.2 (frames), 2.7 (fan load), 6.2 (the control law), 6.4 (the fan limit) and 6.6 (prediction).

**Where the numbers come from:** the code and settings come from the lesson notes. We recomputed their arithmetic with the fan layout from JAXA's public simulator.

We also rebuilt `wrench()` and `_limit()` in a **toy**: the notes' gains and limits, a 10 ms fan lag, no delay, no noise and no trim. It is **not** your `fanctl.py`.

Flight results and scores are **reported by the notes** and were not reproduced.

## 1. The problem: six numbers, fifty times a second

The function takes three things: the time, the navigation report and the target.

It returns six numbers: three for **force** and three for **torque**.

The fans are small. A robot only 3 cm off its line, sideways, already asks for more than they can give.

**Your challenge:** the fans cannot push and turn as hard as asked. Which one should lose?

Keep your guess. Section 7 gives the answer.

## 2. Meet the six characters

Picture a sound engineer at a mixing desk. The speakers have a limit.

```{raw} html
<div class="m67-card"><div class="m67-person"><svg class="m67-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 17h18M5 17v-5h4v5M11 17V8h4v9M17 17v-6h3v6"/><circle cx="7" cy="20" r="1.5"/><circle cx="17" cy="20" r="1.5"/></svg><div><b>1. The Assembly Line</b><p>Twelve jobs in a fixed order.</p></div></div><hr><div class="m67-person"><svg class="m67-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 18a8 8 0 1116 0M12 18l4-6"/><circle cx="12" cy="18" r="1.5"/></svg><div><b>2. The Speed Governor</b><p>Caps how fast you head back.</p></div></div><hr><div class="m67-person"><svg class="m67-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 12V5M5 21l2-2M19 21l-2-2"/></svg><div><b>3. The Trim Knob</b><p>Slowly removes a steady push.</p></div></div><hr><div class="m67-person"><svg class="m67-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h14l-4-4M20 17H6l4 4"/></svg><div><b>4. The Translator</b><p>Puts everything in one frame.</p></div></div><hr><div class="m67-person"><svg class="m67-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h18M6 20v-9M12 20v-9M18 20v-9"/></svg><div><b>5. The Master Limiter</b><p>Decides who loses.</p></div></div><hr><div class="m67-person"><svg class="m67-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h13v18H6a2 2 0 010-4h13M9 7h7M9 11h7"/></svg><div><b>6. The Logbook</b><p>Writes what was sent.</p></div></div></div>
```

**Where the picture stops:** a quiet backing track harms nobody. A slow push does cost time, and time costs points.

## 3. Character 1: The Assembly Line

### 3.1 Picture it

A car moves down a line. Each station does one job, and the order matters.

### 3.2 The rule

| # | Station | Gives |
|---|---|---|
| 1 | remove the speed bias | honest speed |
| 2 | predict 0.1 s | present state |
| 3 | read the target | where to be |
| 4 | limit the time step | safe `dt` |
| 5 | integrate (guarded) | steady trim |
| 6 | approach speed, capped | `vc` |
| 7 | add it up | `a_cmd` |
| 8 | attitude error | turn needed |
| 9 | turn speed, capped | `al_cmd` |
| 10 | cancel the spin effect | torque |
| 11 | to body frame, limit | what fits |
| 12 | record what was sent | diary |

```{raw} html
<div class="m67-card"><div class="m67-title">The line in four parts</div><div class="m67-flow"><div class="m67-panel"><b>Stations 1–4</b><p class="m67-caption">clean the inputs</p></div><span class="m67-arrow">↓</span><div class="m67-panel"><b>Stations 5–7</b><p class="m67-caption">decide the push</p></div><span class="m67-arrow">↓</span><div class="m67-panel"><b>Stations 8–10</b><p class="m67-caption">decide the turn</p></div><span class="m67-arrow">↓</span><div class="m67-panel"><b>Stations 11–12</b><p class="m67-caption">fit, then record</p></div></div></div>
```

### 3.3 Work the cases

```python
# Simplified from the source notes
p0, v0, q0, w0 = nav
v0 = v0 - self.vel_bias
p, v, q, w = self._predict(
    now, p0, v0, q0, w0)
dt = max(0.0, min(0.1, now - t_last))
```

| If the clock… | `dt` becomes | Why |
|---|---|---|
| ticks normally | 0.02 s | normal |
| pauses 2 s | 0.1 s | no giant jump in the integral |
| steps back | 0 | no negative step |

### 3.4 The surprise

**After station 2, every `p`, `v`, `q`, `w` is a prediction.**

The raw report is not used again inside this function.

## 4. Character 2: The Speed Governor

### 4.1 Picture it

A car park has a speed limit. It does not matter how late you are.

### 4.2 The rule

The code first picks an **approach speed**, then caps it, then matches it.

$$v_c = \tfrac{k_p}{k_d}\,e = 0.667\,e$$

$$a_{cmd} = a_r + k_d\,(v_r + v_c - v) + c$$

$e$ is the position error, $v_r$ and $a_r$ come from the target, and $c$ is the integral trim.

With no cap, this is exactly the usual form:

$$a_{cmd} = a_r + k_p e + k_d (v_r - v) + c$$

The cap is the point of writing it this way. You can limit a **speed**.

**A small correction to the source notes:** they also say this form avoids a "derivative kick". The two forms are equal, so they behave the same. There is no kick because the code uses measured speeds.

### 4.3 Work the cases

The cap is `return_speed`. It never goes below 6 cm/s.

| Error | $v_c$ asked | Cap | Cap acts? |
|---|---|---|---|
| 3 cm | 2.0 cm/s | 6 cm/s | no |
| 9 cm | 6.0 cm/s | 6 cm/s | just starts |
| 17.5 cm | 11.7 cm/s | 6 cm/s | yes |
| 50 cm | 33.3 cm/s | 10.8 cm/s | yes |
| 1.65 m (sideways) | 110 cm/s | 20 cm/s | yes, top speed |

```{raw} html
<div class="m67-card"><div class="m67-title">Where the cap bites</div><img class="m67-diagram" src="../_static/images/module-6.7/cap.svg" alt="Speed against error. The asked speed rises in a straight line. The cap is flat at 6 centimetres per second, then curves up. The used speed follows the lower of the two, leaving the asked line at 9 centimetres." loading="lazy"><p class="m67-caption">Sideways error. The cap curve uses RET_ETA = 0.4.</p></div>
```

### 4.4 The surprise

**The cap is a far-away speed limit. It does nothing up close.**

In the toy, a robot starts 50 cm off and returns:

| | With cap | Without cap |
|---|---|---|
| top speed | 8.8 cm/s | 13.2 cm/s |
| overshoot | 0.1 mm | **111 mm** |
| within 5 cm after | 7.5 s | 11.2 s |

```{raw} html
<div class="m67-card"><div class="m67-title">Coming home from 50 cm</div><img class="m67-diagram" src="../_static/images/module-6.7/recover.svg" alt="Error against time from 50 centimetres. With the cap the line settles on zero. Without it the line dips to about minus 11 centimetres before returning." loading="lazy"><p class="m67-caption">Toy, not your simulator.</p></div>
```

```{raw} html
<iframe class="m67-frame" title="The speed cap" src="../_static/interactive/module-6.7/cap.html" height="900" loading="lazy"></iframe>
```

**A small correction to the source notes:** they say the cap only matters within about 3.75 cm, and is "not a far-field speed limiter". It is the reverse. Below 9 cm no cap acts. Above 9 cm it limits the speed.

Why the mix-up? A far error does **ask** for more push than the fans have. But once the robot reaches the capped speed, the push needed is small again.

## 5. Character 3: The Trim Knob

### 5.1 Picture it

A steady hum is in the room. You turn one knob slowly until it is gone.

### 5.2 The rule

```python
# Simplified from the source notes
if not self.limited and dist < 0.05:
    self.integ += error * dt
corr = KI * self.integ
if norm(corr) > I_MAX:
    k = I_MAX / norm(corr)
    self.integ *= k
    corr *= k
```

| Guard | Stops |
|---|---|
| fans not maxed out | storing error you cannot act on |
| closer than 5 cm | a big excursion filling the knob |
| ceiling 0.02 m/s² | the knob growing without end |

### 5.3 Work the cases

| Question | Answer |
|---|---|
| ceiling as a force | 64.3 mN |
| steady disturbance (notes) | 11.9 mN, 0.0037 m/s² |
| ceiling ÷ need | 5.4 times |
| ceiling ÷ a 140 mN push | 0.46 |
| time to learn it, at 1 cm error | 0.92 s |

```{raw} html
<div class="m67-card"><div class="m67-title">How the trim fills</div><img class="m67-diagram" src="../_static/images/module-6.7/integral.svg" alt="Trim against time. It rises in a straight line, passes the needed 0.0037 after about 0.9 seconds, and stops flat at the ceiling of 0.02 after 5 seconds." loading="lazy"><p class="m67-caption">A steady 1 cm error, held for illustration.</p></div>
```

```{raw} html
<iframe class="m67-frame" title="The trim knob" src="../_static/interactive/module-6.7/trim.html" height="800" loading="lazy"></iframe>
```

### 5.4 The surprise

**The code limits the stored value, not only the output.**

So when the disturbance goes away, the trim can turn back at once.

**A small correction to the source notes:** they call this "back-calculation". That name means another method, which feeds the cut-off part back through a gain. This one simply clamps the stored integral.

The `limited` flag is set at the **end** of the function. So station 5 reads it one cycle (20 ms) late. That is harmless.

## 6. Character 4: The Translator

### 6.1 Picture it

Your friend says "left". Whose left? Yours or theirs?

### 6.2 The rule

```python
# Simplified from the source notes
e = rotvec(conj(q) * qr)  # own frame
wr_b = rot(conj(q), rot(qr, wr))
wc = KPA / KDA * e        # then cap
al = alr + KDA * (wr_b + wc - w)
```

The target's turn rate is given in the **target's** frame. To use it, go to the world, then back to the robot.

| Quantity | Frame |
|---|---|
| position, speed, target push | world |
| turn rate from navigation | body |
| target turn rate and acceleration | target's body |
| torque | body |
| force to the fans | body |
| force in the diary | world |

### 6.3 Work the cases

The robot is 30° off. The target turns at 0.5 rad/s. You skip the conversion:

$$2 \times 0.5 \times \sin 15^\circ = 0.259\ \text{rad/s}$$

$$4.5 \times 0.259 = 1.165\ \text{rad/s}^2$$

That false order is 2.3 times the largest planned turn order.

| Where the 30° error is | False order |
|---|---|
| across the turn axis | up to 1.17 rad/s² |
| along the turn axis | **none** |

```{raw} html
<div class="m67-card"><div class="m67-title">Two frames, two arrows</div><img class="m67-diagram" src="../_static/images/module-6.7/frames.svg" alt="Two arrows of equal length from the robot, 30 degrees apart. One is the converted turn rate, one is the unconverted one. The gap between their tips is the false order." loading="lazy"></div>
```

```{raw} html
<iframe class="m67-frame" title="Whose frame?" src="../_static/interactive/module-6.7/frames.html" height="900" loading="lazy"></iframe>
```

Station 10 adds a torque, $\omega \times I\omega$. It cancels the spinning-top effect.

| Turn | Worst extra torque |
|---|---|
| notes: 0.5 rad/s on two axes | 0.235 mN·m |
| total turn rate 0.5 rad/s | 0.117 mN·m |

**A small correction to the source notes:** their worst case turns at 0.71 rad/s in total. The plan caps the total at 0.5.

### 6.4 The surprise

**One quantity is never translated.**

`wr` is converted. `alr`, the target's turn acceleration, is added as it is.

With a 30° error and 0.5 rad/s² across it, that is 0.26 rad/s² of false order. With a 1° error it is under 0.01.

**A finding in the source notes' code:** a one-line fix is to convert `alr` like `wr`. Check your own `fanctl.py` first.

## 7. Character 5: The Master Limiter

### 7.1 Picture it

The singer and the band are both too loud. The engineer protects the singer first, up to a point.

### 7.2 The rule

```python
# Simplified from the source notes
if load(F, T) <= 0.95:
    return F, T           # usual case
if load(0, T) > 0.57:     # 60% of 0.95
    T = T * 0.57 / load(0, T)
lo, hi = 0.0, 1.0
for _ in range(20):       # halve 20 times
    mid = (lo + hi) / 2
    if load(F * mid, T) <= 0.95:
        lo = mid
    else:
        hi = mid
return F * lo, T
```

**Load** is the busiest fan's share of its limit.

### 7.3 Work the cases

Why turn first? The push target **waits** for a slow robot. The turn target never waits.

So the answer to the challenge: **the push loses.**

We flew three limiters in the toy. The robot turns 90° while it is 50 cm off line.

| Limiter | Worst heading error |
|---|---|
| turn may keep 60% (the code) | 7° |
| mirror: push may keep 60% | 19° |
| push keeps all it wants | **79°**, past the 60° abort |

For a 180° turn: 6°, 14° and 152°.

```{raw} html
<div class="m67-card"><div class="m67-title">Who may lose?</div><img class="m67-diagram" src="../_static/images/module-6.7/reverse.svg" alt="Three bars of worst heading error: 7 degrees with the code, 19 with a mirrored limiter, 79 when the push takes everything, past the 60 degree abort line." loading="lazy"><p class="m67-caption">Toy, not your simulator.</p></div>
```

```{raw} html
<iframe class="m67-frame" title="The master limiter" src="../_static/interactive/module-6.7/limiter.html" height="900" loading="lazy"></iframe>
```

**The push still keeps at least 38%.** That is 27 mN even in the weakest direction, or 2.3 times the steady disturbance. We checked this holds with JAXA's fan layout.

**A small correction to the source notes:** reversing the order does not always starve the turn. A mirrored limiter still leaves the turn 38%. The disaster needs a push with **no** ceiling.

**A small correction to the source notes:** their table says a turn held to 30% torque is 90° off after 3 s. That needs the target to speed up for all 3 s. It stops speeding up at 0.5 rad/s, after 1 s.

In the toy, the error at 3 s was **33°**. It is still serious: on a 180° turn it later reached **72°**, past the 60° abort.

### 7.4 The surprise

**Asking for a little more can give you a lot less.**

With no push at all, ask for more and more torque:

| Asked load | Torque sent |
|---|---|
| 0.949 | 7.77 mN·m |
| 0.951 | **4.67 mN·m** |

Once the limiter runs, any turn load above 0.57 is cut to 0.57. It does so even if the push needs nothing.

```{raw} html
<div class="m67-card"><div class="m67-title">More asked, less sent</div><img class="m67-diagram" src="../_static/images/module-6.7/jump.svg" alt="Torque sent against asked load. It climbs to 7.77 at a load of 0.95, then drops straight down to 4.67 and stays flat." loading="lazy"><p class="m67-caption">Turn only, about the z axis.</p></div>
```

In the toy, a 90° turn at rest lost under 0.1 s to this. So it is a quirk, not a fault to fear.

## 8. Character 6: The Logbook

### 8.1 Picture it

A pilot writes down what the plane did, not what was hoped.

### 8.2 The rule

```python
# Simplified from the source notes
a_real = rot(q, F) / MASS  # world
al_real = (T - gyro) / INERTIA
cmd_hist.append((now, a_real, al_real))
```

`F` here is **after** the limiter. It turns back to the world frame, because the position replay works there.

### 8.3 Work the cases

| Written by `wrench` | Read by |
|---|---|
| `t_last` | next `dt` |
| `integ` | next cycle |
| `last_load` | the trace line |
| `limited` | integral gate, a counter |
| `scaled` | **nothing** |
| `cmd_hist` | the predictor |

`brake()` runs the same line, but only damps: no target, no spring, no trim.

### 8.4 The surprise

**"Fans at limit 0%" does not mean never.**

The log uses whole-number division: `100 * limited // cycles`. With 99 limited cycles in 10,000, it prints 0%.

## 9. Three cycles by hand

### 9.1 Cycle A: 3 cm off sideways, at rest

| Step | Sum | Result |
|---|---|---|
| approach speed | $0.667 \times 0.03$ | 0.020 m/s |
| acceleration | $2.16 \times 0.020$ | 0.0432 m/s² |
| force | $3.216 \times 0.0432$ | 139 mN |
| load | 139 ÷ 99.6 | 1.40 |
| sent | $0.95 \times 99.6$ | **94.6 mN** |

**3 cm is already past the fans' limit.** From rest, it starts at 2.0 cm.

### 9.2 Cycle B: 50 cm off

| Step | Result |
|---|---|
| asked speed | 0.333 m/s |
| capped speed | 0.108 m/s |
| force asked | 749 mN |
| force sent | 94.6 mN |

### 9.3 Cycle C: 90° off, holding

| Step | Sum | Result |
|---|---|---|
| asked turn speed | $1.389 \times 1.571$ | 2.18 rad/s |
| capped | `WC_MAX` | 0.200 rad/s |
| turn order | $4.5 \times 0.2$ | 0.900 rad/s² |
| torque | $0.01306 \times 0.9$ | 11.75 mN·m |
| load | 11.75 ÷ 8.19 | 1.43 |
| sent | $0.57 \times 8.19$ | **4.67 mN·m** |

```{raw} html
<div class="m67-card"><div class="m67-title">Three cycles</div><img class="m67-diagram" src="../_static/images/module-6.7/cycles.svg" alt="Pairs of bars. Cycle A asks 139 and sends 94.6 millinewtons. Cycle B asks 749 and sends 94.6. Cycle C asks 11.75 and sends 4.67 millinewton metres." loading="lazy"><p class="m67-caption">The two force rows share a scale. Torque has its own.</p></div>
```

```{raw} html
<iframe class="m67-frame" title="One cycle by machine" src="../_static/interactive/module-6.7/cycle.html" height="950" loading="lazy"></iframe>
```

## 10. Case study: one limit, two outcomes

### 10.1 The shove (run W6)

The notes report this. The controller handed back a **moving** robot to JAXA's controller.

That controller asked for a big braking push. Its rule then ran four fans full and switched four off.

We checked that rule in JAXA's public code earlier in this course.

### 10.2 The three answers

| Setting | What it does |
|---|---|
| `PLAN_LOAD = 0.80` | the plan stays below the limit |
| `LOAD_MAX = 0.95` | our orders never fill a fan |
| brake, then hand back | JAXA gets a still robot |

### 10.3 The later runs (W12)

| Reported | Value |
|---|---|
| overload rows | 0 |
| peak fan duty | 0.9750 |

Fan duty is the square root of load: $\sqrt{0.95} = 0.9747$. The reported peak sits at that ceiling.

So "95%" is 95% of a fan's **force**, or 97.5% of its duty.

**The lesson:** you cannot change another team's safety rule. You can make sure you never trigger it.

## 11. The code, in order

1. Remove the speed bias, then predict.
2. Read the target and set `dt`.
3. Update the integral, if its guards allow.
4. Pick the approach speed and cap it.
5. Add target, correction and trim.
6. Do the same for turning, in the body frame.
7. Add the spin-effect torque.
8. Turn the force into the body frame.
9. Limit: turn first, then push.
10. Write down what was sent.

## 12. All together

```{raw} html
<div class="m67-card"><div class="m67-title">One control cycle</div><div class="m67-flow"><div class="m67-panel"><b>Want</b><p class="m67-caption">target plus corrections</p></div><span class="m67-arrow">↓</span><div class="m67-panel"><b>Cap</b><p class="m67-caption">approach speed and turn speed</p></div><span class="m67-arrow">↓</span><div class="m67-panel"><b>Fit</b><p class="m67-caption">turn first, then push</p></div><span class="m67-arrow">↓</span><div class="m67-panel"><b>Record</b><p class="m67-caption">what was really sent</p></div></div></div>
```

**The whole module in one line:**

$$\text{want} \rightarrow \text{cap} \rightarrow \text{fit} \rightarrow \text{record}$$

## 13. Labs

```{raw} html
<iframe class="m67-frame" title="Four short labs" src="../_static/interactive/module-6.7/labs.html" height="900" loading="lazy"></iframe>
```

## 14. Checkpoint quiz

```{raw} html
<iframe class="m67-frame" title="Checkpoint quiz" src="../_static/interactive/module-6.7/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 15. Cheat sheet

**Rules**

1. Order matters: bias, predict, decide, limit, record.
2. Cap speeds, not only forces.
3. Clamp the stored integral.
4. Convert every target quantity to the robot's frame.
5. When the fans are full, the turn goes first.
6. Record what was sent.

**Numbers**

| Name | Value |
|---|---|
| Position gains | 1.44 and 2.16 |
| Turn gains | 6.25 and 4.5 |
| Speed cap | 6 to 20 cm/s |
| Turn speed cap | 0.2 rad/s |
| Trim ceiling | 0.02 m/s² |
| Load ceiling | 0.95 |
| Turn share | 0.57 |

**Glossary**

| Word | Meaning |
|---|---|
| Wrench | force plus torque |
| Load | busiest fan's share of its limit |
| Approach speed | speed the loop wants toward the target |
| Anti-windup | stopping the integral storing too much |
| Torque priority | cut the push before the turn |

**Check which robot you fly.** The notes' inertias match JAXA's older model file, with 3.216 kg. The public simulator now loads a newer one: 3.324 kg.

## 16. What's next

**Module 6.8 — The return-speed braking curve.**

You saw the cap stop an overshoot. Next you derive it, and see why `RET_ETA = 0.4` and `RET_VMAX = 0.20` were chosen.

**A question to carry with you:** a bolder return (65% braking, 0.25 m/s) once failed. The curve promises a stop 3 cm short. How can going faster break that promise?

When you are ready, say **"next"** and we begin Module 6.8.
