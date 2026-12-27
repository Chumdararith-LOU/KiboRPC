# Lesson 28 — Module 6.4: Fan-Aware Planning — Caps, Sampling, Joint Scaling

In the last lesson, you built a `Leg`: one straight slide plus one turn.

But a shape is not yet a plan. **Can the fans really fly it?**

In this one, you will learn **how the planner checks, before anything moves.**

The most important principle of this module is:

> Promise only what the fans can do at their weakest moment.

```{raw} html
<div class="m64-card"><div class="m64-title">A plan has to work for a real machine</div><img class="m64-photo" src="../_static/images/module-6.4/photos/astrobee-overhead.jpg" alt="A real photograph looking straight down on a test floor. A white and black free-flying robot with a small gripper arm sits at the left, near stacked cardboard boxes. Green and purple computer graphics are drawn over the edges of the picture." loading="lazy"><p class="m64-caption">A real camera looks down on a test floor. A free-flying Astrobee robot (left, gripper arm out) is near stacked boxes. The coloured bands are computer graphics drawn on top. Astrobee has different fans from the robot in this lesson. The source gives no date or place. From <a href="https://github.com/nasa/astrobee/blob/master/doc/images/mobility/overhead_cropped.png">NASA’s Astrobee repository</a> (Apache 2.0).</p></div>
```

**You need:** Modules 2.7 (fans), 5.1 (speed up, cruise, brake), 5.2 (table symmetry) and 6.3 (the `Leg`).

**Where the numbers come from:** the code excerpts and settings come from the lesson notes. We rebuilt the planner from them to check the arithmetic.

The fan layout comes from JAXA's public simulator. With it, the rebuild gives the notes' own capacity table.

The rebuild is **not** your `fanctl.py`. Flight results are **reported by the notes** and were not reproduced.

## 1. The problem: a shape is not a plan

A leg must answer three questions before it may fly.

```{raw} html
<div class="m64-card"><div class="m64-title">Three questions before a leg may fly</div><div class="m64-flow"><div class="m64-panel"><b>1. How hard can they push?</b><p class="m64-caption">along this line, at every attitude</p></div><span class="m64-arrow">↓</span><div class="m64-panel"><b>2. How hard can they twist?</b><p class="m64-caption">about this axis</p></div><span class="m64-arrow">↓</span><div class="m64-panel"><b>3. Both at once?</b><p class="m64-caption">if not, shrink both</p></div></div></div>
```

**Capacity** means the most the fans can give in one direction. No fan may pass its limit of 60 mN.

What if you ask for more? JAXA's simulator has a rule for it.

| Fans over 60 mN | What the simulator does |
|---|---|
| 1 to 3 | cuts those fans to 60 mN |
| 4 or more | top four go full, **the rest switch off** |

We call the second row **the cliff**. You get a push you never asked for.

**Your challenge:** the robot slides along x and turns 180°. A planner looks only at the start and the end. How hard does it really work the busiest fan?

Keep your guess. Section 9 gives the answer.

## 2. Meet the six characters

A swimmer pushes off the wall and spins at the same time.

```{raw} html
<div class="m64-card"><div class="m64-person"><svg class="m64-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h18v8H3zM7 8v4M11 8v4M15 8v4M19 8v4"/></svg><div><b>1. The Ruler</b><p>One look gives the exact limit.</p></div></div><hr><div class="m64-person"><svg class="m64-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 12l6-6M18 10V6h-4"/></svg><div><b>2. The Weakest Stroke</b><p>The direction where the fans are poorest.</p></div></div><hr><div class="m64-person"><svg class="m64-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7h4l2-2h6l2 2h4v12H3z"/><circle cx="12" cy="13" r="4"/></svg><div><b>3. The Nine Snapshots</b><p>Looks at the whole turn.</p></div></div><hr><div class="m64-person"><svg class="m64-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12a8 8 0 11-3-6M17 2v4h-4"/></svg><div><b>4. The Stand-in Inertia</b><p>How hard this axis is to spin.</p></div></div><hr><div class="m64-person"><svg class="m64-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 7h6M9 4v6M14 17h6M5 19L19 5"/></svg><div><b>5. The Four Signs</b><p>Speeding up and braking, both ways.</p></div></div><hr><div class="m64-person"><svg class="m64-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 13l4-4M9 2h6"/></svg><div><b>6. The Dimmer</b><p>Turns push and twist down together.</p></div></div></div>
```

The push direction is fixed **in the pool**. Her hands turn **with her body**.

So her stroke is strong at one moment and weak at another.

**Where the picture stops:** a swimmer has two arms. The robot has eight fans, and each can only blow one way.

## 3. Character 1: The Ruler

### 3.1 Picture it

A recipe for two people. For four, you double every line.

### 3.2 The rule

Ask for twice the push. Every fan works twice as hard.

$$\text{load}(s\,F,\ s\,T) = s \cdot \text{load}(F, T)$$

**Load** is the busiest fan's share of its limit. 100% means full.

It works because all three steps of the allocator scale:

| Allocator step | Ask twice as much |
|---|---|
| split into plus and minus parts | both parts double |
| add up each fan's share | each sum doubles |
| remove the part all fans share | that part doubles too |

So try **one newton**. Read the load. Then divide.

$$\text{capacity}(u) = \frac{1}{\text{load}(u, 0)}$$

```python
# Simplified from the source notes
def force_cap(u):
    l = fans.load(u, [0, 0, 0])
    return 1.0 / l if l > 1e-12 else 1.0

def torque_cap(axis):
    l = fans.load([0, 0, 0], axis)
    return 1.0 / l if l > 1e-12 else 1.0
```

### 3.3 Work the cases

One newton along x puts 0.3315 N on the busiest fan.

| Ask for | Busiest fan, per unit | Capacity | Verdict |
|---|---|---|---|
| push x (nose) | 0.3315 | 181.0 mN | **Strongest** |
| push y | 0.6027 | 99.6 mN | **Weakest axis** |
| push z | 0.4911 | 122.2 mN | **Middle** |
| twist x | 19.82 | 3.03 mN·m | **Weakest axis** |
| twist y | 13.19 | 4.55 mN·m | **Middle** |
| twist z | 7.33 | 8.19 mN·m | **Strongest** |

The unit is one newton, or one newton-metre.

```{raw} html
<div class="m64-card"><div class="m64-title">Ask twice, work twice</div><img class="m64-diagram" src="../_static/images/module-6.4/linear-load.svg" alt="Three straight lines from zero, one for each body axis, rising with the push asked. They cross the 100 percent limit at 99.6 millinewtons for y, 122 for z and 181 for x." loading="lazy"><p class="m64-caption">Computed with the rebuild.</p></div>
```

### 3.4 The surprise

**One calculation gives the exact answer. No search.**

It looks like a rough estimate. It is not. It is exact.

### 3.5 The guard

No direction means no load. Then the code returns 1.0 instead of dividing by zero.

## 4. Character 2: The Weakest Stroke

### 4.1 Picture it

Eight people carry a table. Hold it wrong and one of them takes the worst share.

### 4.2 The rule

Each fan helps with some of x, y and z.

```{raw} html
<div class="m64-card"><div class="m64-title">Who helps with what</div><img class="m64-diagram" src="../_static/images/module-6.4/fan-table.svg" alt="A table of eight fans numbered 0 to 7 against the three push directions. A filled dot means the fan helps. Fan 0 helps with none; fan 7 helps with all of x, y and z and is outlined in red." loading="lazy"><p class="m64-caption">For a negative direction, the other fans of each pair help.</p></div>
```

Point the push into the corner where x, y and z are all positive. One fan gets **all three**. Its share is:

$$\text{share} = 0.3315\,u_x + 0.6027\,u_y + 0.4911\,u_z$$

It is largest when you point the same way as those three numbers.

$$\sqrt{0.3315^2 + 0.6027^2 + 0.4911^2} = 0.8452$$

$$\text{weakest capacity} = \frac{0.06}{0.8452} = 0.0710\ \text{N}$$

That direction is $(0.392,\ 0.713,\ 0.581)$.

### 4.3 Work the cases

Push 71 mN that way. Look at all eight fans.

```{raw} html
<div class="m64-card"><div class="m64-title">The weakest stroke</div><img class="m64-diagram" src="../_static/images/module-6.4/weak-fans.svg" alt="Eight bars, one per fan, for a 71 millinewton push in the weakest direction. fan 0 0%, fan 1 51%, fan 2 85%, fan 3 34%, fan 4 49%, fan 5 15%, fan 6 66%, fan 7 100%." loading="lazy"></div>
```

One fan is full. One does nothing. The others are part-way.

```{raw} html
<iframe class="m64-frame" title="Find the weakest push" src="../_static/interactive/module-6.4/cap-explorer.html" height="860" loading="lazy"></iframe>
```

### 4.4 The surprise

**The weakest way to push is diagonal, not along any axis.**

Twisting is the same. The weakest twist is a tilted axis: **2.41 mN·m**.

**A small correction to the source notes:** they give twist capacity as 3.03 to 8.19 mN·m, a 2.7× spread. Those are only the three main axes. The full range is 2.41 to 8.19, a 3.4× spread.

## 5. Character 3: The Nine Snapshots

### 5.1 Picture it

You photograph the swimmer nine times during her spin. You plan with the worst photo.

### 5.2 The rule

The push is fixed in the room. The robot sees it move as it turns.

$$u_b = R(q^*)\,\hat u$$

$q$ is the robot's attitude. $u_b$ is the push direction **as the robot sees it**.

```python
# Simplified from the source notes
caps = []
for k in range(9):
    q = q_slerp(q0, q1, k / 8)
    u_b = q_rotate(q_conj(q), u)
    caps.append(force_cap(u_b))
cap = min(caps)
acc = 0.6 * cap / MASS
```

### 5.3 Work the cases

Push along x. Turn 180° about z.

| Turned | Capacity | Verdict |
|---|---|---|
| 0° | 181.0 mN | **Too hopeful** |
| 22.5° | 111.8 mN | **Falling** |
| 45° | 90.8 mN | **Nearly** |
| 67.5° | 87.8 mN | **Lowest of the nine** |
| 90° | 99.6 mN | **Better again** |

The second half mirrors the first.

```{raw} html
<div class="m64-card"><div class="m64-title">Where to look</div><img class="m64-diagram" src="../_static/images/module-6.4/cap-arc.svg" alt="Capacity against turn angle for a push along x while turning 180 degrees about z. It starts at 181 millinewtons, dips to 87.2 near 61 and 119 degrees, rises to 99.6 at 90, and ends at 181. Nine dots come close to the dips; five squares miss them." loading="lazy"><p class="m64-caption">Push along x, turn 180° about z.</p></div>
```

### 5.4 The surprise

**The weakest moment is not at 90°.**

At 90° one axis does all the work. At 67.5° a mix loads one fan harder.

### 5.5 Are nine looks enough?

The true low point is 87.23 mN, at 61.2°. Nine looks say 87.76.

So nine looks promise **0.6% too much** on this leg.

| Looks | Error on this leg | Worst turn we found |
|---|---|---|
| 9 | 0.6% | about 2% |
| 5 | 4.1% | about 8% |

That answers last lesson's question. With five looks, the worst miss is about four times bigger.

**A small correction to the source notes:** 0.6% is this example, not a limit. Also, the push direction sweeps a full great circle only when push and axis are at right angles. Otherwise it sweeps a smaller circle.

```{raw} html
<div class="m64-card"><div class="m64-title">A circle, not always the biggest one</div><img class="m64-diagram" src="../_static/images/module-6.4/cone.svg" alt="Two spheres. On the left the push arrow is at right angles to the turn axis and its tip traces the widest circle of the sphere. On the right the push is 40 degrees from the axis and its tip traces a much smaller circle near the top." loading="lazy"></div>
```

```{raw} html
<iframe class="m64-frame" title="Look along the turn" src="../_static/interactive/module-6.4/sweep.html" height="800" loading="lazy"></iframe>
```

## 6. Character 4: The Stand-in Inertia

### 6.1 Picture it

Spin a book flat, then end over end. One is harder to start.

### 6.2 The rule

**Inertia** is how hard something is to start spinning.

The robot has three numbers, one per axis. A tilted axis gets a mix.

$$I_{eff} = I_x a_x^2 + I_y a_y^2 + I_z a_z^2$$

```python
# Simplified from the source notes
inertia = 0
for k in range(3):
    inertia += INERTIA[k] * axis[k] ** 2
alpha = 0.35 * torque_cap(axis) / inertia
```

$\alpha$ is how fast the spin may build up.

### 6.3 Work the cases

| Axis | $I_{eff}$ (kg·m²) | Verdict |
|---|---|---|
| x | 0.013625 | **Middle** |
| y | 0.013997 | **Hardest** |
| z | 0.013057 | **Easiest** |
| (1, 1, 1) | 0.013559 | **The average** |

### 6.4 The first guess points slightly wrong

The code asks: how strong is a twist **along the axis**?

But the twist really needed is $\alpha\,(I_x a_x,\ I_y a_y,\ I_z a_z)$. That arrow is tilted a little.

```{raw} html
<div class="m64-card"><div class="m64-title">A small tilt</div><img class="m64-diagram" src="../_static/images/module-6.4/tilt.svg" alt="Two arrows from one point. One is the turn axis. The other, the twist that is really needed, leans a little away from it. The angle is drawn much larger than its real maximum of 1.99 degrees." loading="lazy"></div>
```

The tilt is at most **1.99°**. So the first guess is good.

The load check afterwards uses the true arrow anyway.

### 6.5 The surprise

**Under 2° of tilt, yet the load can differ by 2.3%.**

**A small correction to the source notes:** they put the leftover error near 0.05%. That is the difference in length. The busiest fan's load differs by −0.8% to +2.3%.

**Check which robot you fly.** These three inertias match JAXA's older model file, `ib1.urdf`. The public simulator now loads `ib2`: 3.324 kg and slightly larger inertias.

## 7. Character 5: The Four Signs

### 7.1 Picture it

A car speeds up, then brakes. The force turns round.

### 7.2 The rule

Push and turn both speed up, coast and brake. They switch at different times.

| Moment | Push | Twist |
|---|---|---|
| both speeding up | $+F$ | $+T$ |
| push braking | $-F$ | $+T$ |
| turn braking | $+F$ | $-T$ |
| both braking | $-F$ | $-T$ |

```python
# Simplified from the source notes
for q in nine_attitudes:
    F = q_rotate(q_conj(q), u * MASS * acc)
    for sf in (1, -1):
        for st in (1, -1):
            l = fans.load(F * sf, T * st)
            worst = max(worst, l)
```

That is $9 \times 4 = 36$ checks. $T$ is computed once. $F$ changes with every snapshot.

### 7.3 What about coasting?

While coasting, $F$ or $T$ is zero. Those cases are never tried.

They do not need to be. Take each fan's demand **before** the shared part is removed.

$$a_i + b_i = C + 2\,t_i$$

Here $a_i$ is for $+F$, $b_i$ for $-F$, and $t_i$ for twist alone. $C$ is the same for all fans.

So the spreads obey:

$$\text{spread}(a) + \text{spread}(b) \ge 2\,\text{spread}(t)$$

At least one of $+F$ and $-F$ is as heavy as twist alone. The same holds with the roles swapped. **The notes' proof is right.**

### 7.4 Work the cases

Push 90.5 mN along x. Twist 4.1 mN·m about z. Each is half of its limit.

| Order | Busiest fan | Verdict |
|---|---|---|
| twist alone | 50% | **Fine** |
| push + twist | 100% | **Full** |
| reversed push + twist | 100% | **Full** |

```{raw} html
<div class="m64-card"><div class="m64-title">Half plus half</div><img class="m64-diagram" src="../_static/images/module-6.4/half-and-half.svg" alt="Three rows of eight fan bars. Twist alone puts fans 0, 3, 6 and 7 at half. Push plus twist puts fans 6 and 7 at full. Reversing the push puts fans 0 and 3 at full instead." loading="lazy"><p class="m64-caption">Push 90.5 mN, twist 4.1 mN·m.</p></div>
```

Each half is legal alone. Together they fill a fan.

### 7.5 The surprise

**All four signs give the same number.**

With JAXA's fan layout, every fan has a twin. The twin pushes the opposite way and twists the same way.

So flipping the push only swaps the twins' jobs. **One sign choice is enough: 9 checks, not 36.**

Keep all four unless you have checked your own `fans.load`.

```{raw} html
<iframe class="m64-frame" title="Four signs, one number" src="../_static/interactive/module-6.4/four-signs.html" height="1050" loading="lazy"></iframe>
```

## 8. Character 6: The Dimmer

### 8.1 Picture it

One dimmer switch turns two lamps down together.

### 8.2 The rule

If the load is over **80%**, shrink push and twist by the same factor $k$. 80% is `PLAN_LOAD`.

```python
# Simplified from the source notes
if peak_load(1.0) <= PLAN_LOAD:
    return 1.0
lo, hi = 0.0, 1.0
for _ in range(14):
    mid = (lo + hi) / 2
    if peak_load(mid) <= PLAN_LOAD: lo = mid
    else:                           hi = mid
return max(lo, 0.05)
```

The code halves the range 14 times. `lo` always passes. `hi` always fails. So it returns `lo`.

### 8.3 Work the cases

The 180° leg: the first plan loads a fan to **87.9%**.

| Scale $k$ | Peak load | Verdict |
|---|---|---|
| 1.0 | 87.9% | **Too much** |
| 0.5 | 44.0% | **Fits** |
| 0.910 | 80.0% | **The answer** |

In 600 random legs, 57.5% fitted at once. The smallest $k$ was 0.859.

### 8.4 The surprise

**No search is needed.**

Load is a straight line in $k$. So one division gives the answer.

$$k = \frac{0.80}{0.879} = 0.910$$

```{raw} html
<div class="m64-card"><div class="m64-title">Halving, or dividing</div><img class="m64-diagram" src="../_static/images/module-6.4/dimmer-line.svg" alt="A straight line from zero to 87.9 percent at scale 1, crossing the 80 percent budget at scale 0.910. Circles at 0.5, 0.75, 0.875 and 0.9375 show the first four halvings closing in." loading="lazy"><p class="m64-caption">The 180° leg.</p></div>
```

```{raw} html
<iframe class="m64-frame" title="Turn the dimmer" src="../_static/interactive/module-6.4/dimmer.html" height="900" loading="lazy"></iframe>
```

### 8.5 The floor that never wakes up

Push uses at most 60% at the snapshots. Twist adds at most 36%.

Two loads together are never more than their sum. So the load is at most 96%, and $k$ is at least 0.83.

**A small correction to the source notes:** with these settings the 0.05 floor cannot be reached on a leg with length. A short leg with a big turn does not drive $k$ towards zero.

## 9. Case study: the 180° leg that would fall off the cliff

### 9.1 The naive planner

It looks at the start and the end. Both say 181 mN.

$$a = \frac{0.6 \times 0.1810}{3.216} = 0.0338\ \text{m/s}^2$$

At 61.2° the fans can really give only 87.23 mN.

$$\text{load} = \frac{3.216 \times 0.0338}{0.08723} = 1.245$$

**124.5%** is the answer to the challenge.

### 9.2 With nine snapshots

$$a = \frac{0.6 \times 0.08776}{3.216} = 0.0164\ \text{m/s}^2$$

Push alone now peaks at **60.4%**.

### 9.3 We flew both

We ran a 1 m version through time, tick by tick.

```{raw} html
<div class="m64-card"><div class="m64-title">Two plans, flown</div><img class="m64-diagram" src="../_static/images/module-6.4/flown-load.svg" alt="Busiest fan load against time for a 1 metre leg with a 180 degree turn. The naive plan rises above the 100 percent line, to 124.5 percent, and lasts 10.9 seconds. The nine-snapshot plan stays below 65 percent and lasts 15.6 seconds." loading="lazy"><p class="m64-caption">1 m leg, 180° turn, not yet balanced.</p></div>
```

| Plan | Lasts | Peak in flight | Time over the cliff |
|---|---|---|---|
| naive | 10.9 s | 124.5% | **1.64 s** |
| nine snapshots | 15.6 s | 64.1% | **none** |

So the naive plan really does fall off the cliff.

**A small correction to the source notes:** at the very worst angle, 61°, push alone puts only **two** fans over. Four go over from 66°. That is still during the flight.

```{raw} html
<iframe class="m64-frame" title="Fly the naive plan" src="../_static/interactive/module-6.4/naive-flight.html" height="1050" loading="lazy"></iframe>
```

### 9.4 Is there room for the twist?

Not quite. The planner's check says **87.9%**, over the 80% budget. So this leg is dimmed by 0.910.

**A small correction to the source notes:** they say the twist fits on top of 60.4%. In their own check it does not.

The flight itself peaks at only 64.1%. The turn is coasting when the push is weakest. So the check is **careful**: it can assume two worst things that never meet.

## 10. What a plan costs

### 10.1 Count the calls

```{raw} html
<div class="m64-card"><div class="m64-title">Where the calls go</div><img class="m64-diagram" src="../_static/images/module-6.4/cost-bars.svg" alt="Four bars: the snapshots and one twist take 10 calls, the first dimmer look 36, the 14 halvings 504 and the balancer 937. The total is 1,487." loading="lazy"></div>
```

| Step | `fans.load` calls, at most |
|---|---|
| 9 snapshots + 1 twist | 10 |
| dimmer: first look | 36 |
| dimmer: 14 halvings | 504 |
| balancer (next lesson) | 937 |
| **One leg** | **1,487** |

**A small correction to the source notes:** they total 1,486. The balancer asks for the twist capacity once more.

In 600 random legs, the rebuild used 371 to 1,415 calls. The middle leg used 803.

### 10.2 A whole course

A Very hard plan has a 13 × 13 table of legs.

$$169 \times 1{,}487 = 251{,}303\ \text{calls at most}$$

On our test machine, that many calls took about 1.5 s. Yours will differ.

This is paid **before Mission Start**, so it costs no mission time.

The notes add: the go-home check builds about 24 more legs during the mission. `test_planner_speed` times only the cheap model. We could not check either.

### 10.3 Two savings

| Saving | Size | Checked? |
|---|---|---|
| A→B and B→A last the same | up to 2× (91 of 169 needed) | **Yes**, on 100 legs |
| one sign instead of four | up to 4× | **Yes**, with JAXA's layout |

## 11. All together: from two poses to a legal plan

```{raw} html
<div class="m64-card"><div class="m64-title">The check, in order</div><div class="m64-flow"><div class="m64-panel"><b>1. Snapshots</b><p class="m64-caption">weakest push of 9 attitudes</p></div><span class="m64-arrow">↓</span><div class="m64-panel"><b>2. First push</b><p class="m64-caption">0.6 × weakest ÷ mass</p></div><span class="m64-arrow">↓</span><div class="m64-panel"><b>3. First twist</b><p class="m64-caption">0.35 × twist limit ÷ inertia</p></div><span class="m64-arrow">↓</span><div class="m64-panel"><b>4. Check</b><p class="m64-caption">9 attitudes × 4 signs</p></div><span class="m64-arrow">↓</span><div class="m64-panel"><b>5. Dim</b><p class="m64-caption">until the busiest fan is at 80%</p></div><span class="m64-arrow">↓</span><div class="m64-panel"><b>6. Times</b><p class="m64-caption">worked out again</p></div></div></div>
```

```python
# Simplified from the source notes
acc = 0.6 * weakest_of_9 / MASS
alpha = 0.35 * torque_cap(axis) / inertia
k = joint_scale()    # peak load <= 0.8
acc, alpha = acc * k, alpha * k
duration = max(slide_time(acc),
               turn_time(alpha))
```

Both are scaled by the **same** $k$. Then the times are worked out again.

### 11.1 What the check leaves out

A spinning body also needs a small "spinning-top" twist. The check does not include it.

| On 600 random legs | Value |
|---|---|
| Extra load from that twist | about 1 point at most |
| Highest load along any flown plan | **81.5%**, not 80% |

The extra 1.5 points come from this and from the gaps between snapshots. There is still room up to 100%.

**Check one edge case in your file.** For a pure turn there is no direction. The notes set `cap = 0.1` and call the value unused. The load check still multiplies it by `self.u`. Make sure `self.u` is zero then.

## 12. Case study: the refinements that were not kept

### 12.1 What the notes report

| Change tried | Reported result | Kept? |
|---|---|---|
| exact signs at each moment | 0.0–0.4 s per course | **No** |
| `PLAN_LOAD` 0.85 | −0.09 pt | **No** |
| `PLAN_LOAD` 0.75 | +6.7 pt against +8.0 pt | **No** |
| `ETA_T_MAX` 0.6 | identical scores | **No** |

We could not repeat these scores.

This table also clears up last lesson's puzzle. The "+6.7" for 0.75 is **lower** than the +8.0 for 0.80.

**A careful reading:** 0.80 did best of the three values tried. That is not proof that no other value is better.

### 12.2 The habit to copy

For every shortcut, write three things.

| Shortcut | Which way it errs | How much |
|---|---|---|
| nine snapshots | hopeful | 0.6% here, about 2% at worst |
| four signs | careful | 87.9% checked, 64.1% flown |
| stand-in inertia | either way | −0.8% to +2.3% in the first guess |

## 13. Labs

```{raw} html
<iframe class="m64-frame" title="Four short labs" src="../_static/interactive/module-6.4/labs.html" height="900" loading="lazy"></iframe>
```

## 14. Checkpoint quiz

```{raw} html
<iframe class="m64-frame" title="Checkpoint quiz" src="../_static/interactive/module-6.4/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 15. Cheat sheet

**Rules**

1. Load grows in a straight line with the order.
2. Capacity is one divided by the load of a unit order.
3. Plan with the weakest of 9 attitudes.
4. Check both signs. Keep the busiest fan at or below 80%.
5. Shrink push and twist by the same factor.

**Numbers**

| Name | Value |
|---|---|
| Fan limit | 60 mN |
| `ETA_F`, `ETA_T` | 0.6, 0.35 |
| `PLAN_LOAD` | 0.8 |
| `SAMPLES` | 9 |
| Push: x, y, z | 181.0, 99.6, 122.2 mN |
| Weakest push | 71.0 mN |
| Twist: x, y, z | 3.03, 4.55, 8.19 mN·m |
| Weakest twist | 2.41 mN·m |

**Formulas**

$$\text{capacity}(u) = \frac{1}{\text{load}(u, 0)}$$

$$I_{eff} = \sum_k I_k a_k^2$$

$$k = \min\left(1,\ \frac{0.8}{\text{peak load}}\right)$$

**Glossary**

| Term | Plain words |
|---|---|
| Load | busiest fan's share of its limit |
| Capacity | most push or twist in one direction |
| Homogeneity | double the order, double the load |
| Attitude sweep | looking at 9 moments of the turn |
| Effective inertia | how hard this one axis is to spin |
| Joint scaling | dimming push and twist together |
| Optimistic | promises a bit too much |
| Pessimistic | asks for more care than needed |

## 16. What's next

**Module 6.5 — Balanced legs (v2.4): the biggest speed win.**

Your plan is now legal. It is not yet fast. One of the two motions often finishes early and waits.

**A question to carry with you:** the dimmer searches over a scale, and can only make a leg slower. The balancer searches over **time**. How can that make a leg faster?

When you are ready, say **"next"** and we begin Module 6.5.
