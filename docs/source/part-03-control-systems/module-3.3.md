# Module 3.3 — Reference Trajectories — the `Leg` Class

In the last lesson, you built a controller that **follows a moving mark**.

But nobody has said where that mark comes from.

In this one, you will learn **how one flight is planned before it starts.**

The most important principle of this module is:

> Plan only what the fans can really do. Then let the controller follow.

```{raw} html
<div class="m63-card"><div class="m63-title">A straight line, seen from one end</div><img class="m63-photo" src="../_static/images/module-6.3/photos/kibo-hatch-view.jpg" alt="Black and white photograph looking through two square hatches and down the inside of the space station. A sign above the first hatch reads Welcome to KIBO." loading="lazy" style="max-width:420px"><p class="m63-caption">A real camera frame from inside the space station. The sign reads <b>“Welcome to KIBO!”</b> A leg is one straight line through a space like this. Turned 90° so the sign is upright. The source gives no date. From <a href="https://github.com/nasa/astrobee/blob/master/localization/sparse_mapping/test/data/m0004000.jpg">NASA’s Astrobee repository</a> (Apache 2.0).</p></div>
```

**You need:** Modules 2.4 (quaternions), 2.7 (fans), 5.1 (speed up, cruise, brake) and 6.1–6.2.

**Where the numbers come from:** the code excerpts and settings come from the lesson notes. We rebuilt the `Leg` class from them to check the arithmetic.

The fan layout comes from JAXA's public simulator. With it, the rebuild gives the notes' own two limits: 181 mN and 71 mN.

The rebuild is **not** your `fanctl.py`. Flight results are **reported by the notes** and were not reproduced.

## 1. The problem: two poses are not a plan

A **pose** is a place plus a facing direction.

The mission gives you two: where you are, and where you must be.

The controller needs more. Every 20 ms it asks: where should I be **right now**?

```{raw} html
<div class="m63-card"><div class="m63-title">What goes in, what comes out</div><div class="m63-flow"><div class="m63-panel"><b>Two poses</b><p class="m63-caption">start place and attitude, end place and attitude</p></div><span class="m63-arrow">↓</span><div class="m63-panel"><b>The Leg</b><p class="m63-caption">plan, check the fans, scale, balance</p></div><span class="m63-arrow">↓</span><div class="m63-panel"><b>ref(t)</b><p class="m63-caption">where to be, how fast, which way to face</p></div></div></div>
```

One flight from one pose to the next is called a **leg**.

**Your challenge:** a leg is 6.39 m long, with a turn of 179°. How long will it take?

Keep your guess. Section 7 gives the answer.

## 2. Meet the six characters

Imagine you write a dance score before the music starts.

The dancer must cross the floor and spin, both at once.

```{raw} html
<div class="m63-card"><div class="m63-person"><svg class="m63-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="4" cy="12" r="2"/><circle cx="20" cy="12" r="2"/><path d="M6 12h12"/></svg><div><b>1. The Line</b><p>Slides straight from A to B.</p></div></div><hr><div class="m63-person"><svg class="m63-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12a8 8 0 11-3-6M17 2v4h-4"/></svg><div><b>2. The Single Turn</b><p>One twist about one axis.</p></div></div><hr><div class="m63-person"><svg class="m63-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/></svg><div><b>3. The Stopwatch</b><p>Speed up, cruise, brake.</p></div></div><hr><div class="m63-person"><svg class="m63-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="2"/><path d="M12 10c-1-7 6-7 2 0M14 12c7-1 7 6 0 2M12 14c1 7-6 7-2 0M10 12c-7 1-7-6 0-2"/></svg><div><b>4. The Fan Budget</b><p>No fan may be asked too much.</p></div></div><hr><div class="m63-person"><svg class="m63-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v18M6 21h12M4 7h16M4 7l-2 6h6zM20 7l-2 6h6z"/></svg><div><b>5. The Balancer</b><p>Makes push and turn finish together.</p></div></div><hr><div class="m63-person"><svg class="m63-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h18v12H3zM3 6l9 7 9-7"/></svg><div><b>6. The Messenger</b><p>ref(t): answers the controller.</p></div></div></div>
```

Here is the robot doing it. It slides and turns together.

```{raw} html
<div class="m63-card"><div class="m63-title">A leg from above</div><img class="m63-diagram" src="../_static/images/module-6.3/leg-path.svg" alt="A top view of a 6.39 metre leg with a 179 degree turn. Five triangles sit on one straight line at 0, 9, 19, 28 and 37 seconds. Each points a little further round, from 0 to 179 degrees, while the distance grows from 0 to 6.4 metres." loading="lazy"><p class="m63-caption">Computed with the rebuild; yaw turn.</p></div>
```

**Where the picture stops:** a dancer can push off the floor. The robot has only eight small fans, shared by sliding and turning.

```{raw} html
<iframe class="m63-frame" title="Fly one leg" src="../_static/interactive/module-6.3/leg-player.html" height="820" loading="lazy"></iframe>
```

## 3. Character 1: The Line

### 3.1 Picture it

You stretch a tape from your chair to the door.

You will walk along the tape. You will not wander off it.

### 3.2 The rule

Measure the length, $d$. Note the direction, $\hat u$.

$$d = \lVert p_1 - p_0 \rVert \qquad \hat u = \frac{p_1 - p_0}{d}$$

$\hat u$ is an arrow of length 1. It is fixed **in the room**.

The robot turns while it slides. So the fans see that arrow from a changing angle.

And the fans are stronger in some directions than in others.

So the code looks at **9 moments** of the turn. It keeps the weakest value.

```python
# Simplified from the source notes
caps = []
for q in nine_attitudes:
    d = q_rotate(q_conj(q), u)   # robot's view
    caps.append(force_cap(d))
acc = 0.6 * min(caps) / MASS
```

`q_rotate(q_conj(q), u)` means: "which way is $\hat u$, as the robot sees it?"

`force_cap` answers: "how hard can the fans push that way?"

### 3.3 Work the cases

Take the goal leg. The line runs along the station's x axis. The robot yaws 179°.

| Turned | Fans can give | Plan with this? |
|---|---|---|
| 0° | 181 mN | **No**: too hopeful |
| 45° | 91 mN | **Nearly** |
| 67° | 87.7 mN | **Yes**: weakest of the 9 |

```{raw} html
<div class="m63-card"><div class="m63-title">The push you can promise</div><img class="m63-diagram" src="../_static/images/module-6.3/cap-turn.svg" alt="A curve of the largest push the fans can give along the line, against how far the robot has turned. It starts at 181 millinewtons, dips to about 87 around the middle two quarters with a small bump at 90 degrees, and climbs back to 175 at the end. Nine dots mark the samples." loading="lazy"><p class="m63-caption">Line along the station’s x; robot yawing 179°.</p></div>
```

$$a = \frac{0.6 \times 0.0877}{3.216} = 0.0164\ \text{m/s}^2$$

The factor 0.6 keeps fan strength back for corrections.

### 3.4 The surprise

**Mid-turn, the fans can give less than half as much.**

At the start, the nose points along the line: 181 mN. Part-way round, only 87.7 mN.

If you had checked only the start, you would promise twice too much.

### 3.5 Are nine looks enough?

Nearly. We tried 600 random legs and also looked at 401 places.

The fine look found loads at most **1.7% higher** than nine looks did. With five looks, 6.3% higher.

## 4. Character 2: The Single Turn

### 4.1 Picture it

Put a toy top in any pose. Pick any other pose.

There is always **one** axis and **one** angle that takes you there.

### 4.2 The rule

Ask: what turn takes me from the start attitude to the end attitude?

$$dq = q_0^* \otimes q_1$$

The star means "undo". First undo $q_0$, then apply $q_1$.

$dq$ holds four numbers. From them come the angle and the axis.

$$\theta = 2\,\text{arctan2}(s,\ dq_w) \qquad \hat a = \frac{dq_{vec}}{s}$$

Here $s$ is the length of the first three numbers.

One trap: $q$ and $-q$ mean the same attitude. One goes the long way round.

So if $dq_w$ is negative, **flip all four signs**.

```{raw} html
<div class="m63-card"><div class="m63-title">Flip to the short way</div><img class="m63-diagram" src="../_static/images/module-6.3/short-way.svg" alt="A dial with a start arrow and a finish arrow. A dashed grey arc goes 270 degrees to the left. A solid green arc goes 90 degrees to the right. Both end at the same arrow." loading="lazy"><p class="m63-caption">Seen from above.</p></div>
```

### 4.3 Work the cases

| Asked (to the left) | $dq_w$ | What happens |
|---|---|---|
| 90° | 0.707 | **Keep**: 90° left |
| 270° | −0.707 | **Flip**: 90° right |
| 180° | 0 | **Tie**: either way |

```{raw} html
<iframe class="m63-frame" title="Which way round?" src="../_static/interactive/module-6.3/short-way.html" height="760" loading="lazy"></iframe>
```

### 4.4 The surprise

**The axis does not move. Not on the robot, and not in the room.**

Think of a door. The hinge line stays put while the door swings.

```{raw} html
<div class="m63-card"><div class="m63-title">The axis stays put</div><img class="m63-diagram" src="../_static/images/module-6.3/axis-fixed.svg" alt="Three drawings of the same box after turning 0, 60 and 120 degrees. A tilted red arrow through the box, the turn axis, points the same way in all three. An orange dot on the nose moves around it." loading="lazy"><p class="m63-caption">A tilted example axis.</p></div>
```

**A small correction to the source notes:** they say the axis turns with the robot. It is carried by the robot, but a turn about an axis leaves that axis where it was. So it is fixed in **both** frames.

The code stores it in the robot's frame. That is still the handy choice, because the inertia is known there.

### 4.5 How fast may it spin up?

Twist strength depends on the axis.

| Axis | Most twist | At 0.35, spin-up |
|---|---|---|
| x (roll) | 3.0 mN·m | 0.078 rad/s² |
| y (pitch) | 4.5 mN·m | 0.117 rad/s² |
| z (yaw) | 8.2 mN·m | 0.211 rad/s² |

$$\alpha = \frac{0.35\,\tau_{max}(\hat a)}{I_{eff}} \qquad I_{eff} = \sum_k I_k\,\hat a_k^2$$

$I_{eff}$ is how hard the robot is to spin about that axis. Here it is about 0.0136 kg·m².

One turn about one axis is the **smallest angle**. It is not always the quickest, because some axes are weak.

## 5. Character 3: The Stopwatch

### 5.1 Picture it

You ride a bike between two lamp posts.

Pedal hard. Hold top speed. Brake so you stop exactly at the post.

### 5.2 The rule

Engineers call this **bang-coast-bang**. `_profile` returns four numbers.

| Name | Meaning |
|---|---|
| $t_a$ | time spent speeding up |
| $t_c$ | time spent cruising |
| $v_p$ | top speed reached |
| $T$ | total time |

`_sample` then reads the plan at time $t$. It has three branches.

| Branch | Distance | Speed | Acceleration |
|---|---|---|---|
| speed up | $\tfrac12 a t^2$ | $a t$ | $+a$ |
| cruise | $s_1 + v_p(t - t_a)$ | $v_p$ | 0 |
| brake | $S - \tfrac12 a t_r^2$ | $a t_r$ | $-a$ |

$s_1$ is the distance used speeding up. $S$ is the whole length. $t_r = T - t$ is the **time left**.

```{raw} html
<div class="m63-card"><div class="m63-title">The speed of the goal leg</div><img class="m63-diagram" src="../_static/images/module-6.3/speed-profile.svg" alt="Speed against time for the 6.39 metre leg. Both curves rise in a straight line to 0.25 metres a second, stay flat, then fall in a straight line to zero. The balanced one is steeper and ends at 37.0 seconds instead of 42.3." loading="lazy"><p class="m63-caption">Computed with the rebuild.</p></div>
```

### 5.3 Count from the end

Braking is speeding up, played backwards.

So you do not track where braking began. You ask what is **left**.

```{raw} html
<div class="m63-card"><div class="m63-title">Count from the end</div><img class="m63-diagram" src="../_static/images/module-6.3/from-end.svg" alt="A line from start to finish with a dot marked you near the finish. An orange bracket from you to the finish is labelled still to go: one half a t squared, t being the time left. A blue bracket from the start to you is labelled s equals S minus one half a t squared." loading="lazy"></div>
```

JAXA's own simulator code uses the same trick.

`_sample` is not handed $S$. It can get it from the profile: $S = v_p\,(t_a + t_c)$.

### 5.4 Work the cases

Take the goal leg with $a = 0.0164$ and top speed 0.25 m/s.

Is there room to cruise?

$$\frac{v^2}{a} = \frac{0.0625}{0.0164} = 3.82\ \text{m}$$

The leg is 6.39 m, so yes.

$$T = \frac{d}{v} + \frac{v}{a} = 25.56 + 15.28 = 40.84\ \text{s}$$

The turn, with the same formula:

$$T = \frac{3.124}{0.5} + \frac{0.5}{0.211} = 6.25 + 2.37 = 8.62\ \text{s}$$

| Leg length | Room to cruise? | Shape |
|---|---|---|
| 6.39 m | **Yes** | trapezoid |
| 3.82 m | **Just**: none left | the edge |
| 1 m | **No** | triangle: $T = 2\sqrt{d/a}$ |

### 5.5 The surprise

**The brake branch never switches itself off.**

At the end, $t_r = 0$. Distance and speed are right. But the table still says $-a$.

The notes keep the robot parked with `ref(duration + 30)`.

```{raw} html
<div class="m63-card"><div class="m63-title">The fourth branch</div><img class="m63-diagram" src="../_static/images/module-6.3/after-end.svg" alt="Planned acceleration against time. Both lines are positive at the start, zero during cruise and negative while braking. After 37 seconds the correct green line returns to zero. The dashed red line stays at minus 0.022 metres a second squared." loading="lazy"><p class="m63-caption">Balanced goal leg.</p></div>
```

If the code did that literally, the controller would keep braking a parked robot. It would rest about **1.5 cm short**.

### 5.6 The fix

After the end, return zero speed and zero acceleration. JAXA's code does exactly this.

**Check this in your file.** The notes' table does not show what happens after $T$.

```{raw} html
<iframe class="m63-frame" title="Count from the end" src="../_static/interactive/module-6.3/count-from-end.html" height="860" loading="lazy"></iframe>
```

## 6. Character 4: The Fan Budget

### 6.1 Picture it

Eight people share one job: push **and** twist.

Ask too much of any one of them and the whole order fails.

### 6.2 The rule

`fans.load` gives the busiest fan's share of its limit. 100% is all it has.

The plan may use at most **80%**. That is `PLAN_LOAD`.

A leg pushes forward, then backward. It twists one way, then the other.

So the code tries all four sign choices, at all 9 attitudes.

$$4 \times 9 = 36\ \text{tries}$$

What about coasting, when one of them is zero? A zero is halfway between plus and minus. It can never be the worst case.

### 6.3 Work the cases

The goal leg, worst of the 36:

| Order | Busiest fan | Verdict |
|---|---|---|
| push alone, at 0.6 | 60.0% | **Pass** |
| twist alone, at 0.35 | 35.0% | **Pass** |
| both together | 87.9% | **Over budget** |
| both × 0.911 | 80.0% | **Pass** |

So 0.6 and 0.35 are not what flies on this leg. Together they were too much.

### 6.4 The surprise

**All four sign choices give the same number.**

Every fan has a twin. The twin pushes the opposite way and twists the same way.

| Fan | Twin |
|---|---|
| 1 | 8 |
| 2 | 5 |
| 3 | 6 |
| 4 | 7 |

So flipping the push only swaps the twins' jobs. The busiest fan is as busy as before.

With this layout, **9 tries would do**, not 36.

**A small correction to the source notes:** they take the worst of four different cases. In our rebuild the four are identical. Keeping them is harmless. Check your `fans.load` before removing them.

The calculator below shows four tiles. Try to make them differ.

```{raw} html
<iframe class="m63-frame" title="Spend the fan budget" src="../_static/interactive/module-6.3/fan-budget.html" height="900" loading="lazy"></iframe>
```

### 6.5 A second surprise

**You can find the scale with one division.**

Halve the order and every fan does half as much. So the load is a straight line.

```{raw} html
<div class="m63-card"><div class="m63-title">One division is enough</div><img class="m63-diagram" src="../_static/images/module-6.3/load-line.svg" alt="A straight line from zero rising to 87.9 percent at scale 1. A dashed limit line sits at 80 percent. They cross at scale 0.911." loading="lazy"><p class="m63-caption">Goal leg, worst of 9 attitudes and 4 signs.</p></div>
```

$$k = \frac{0.80}{0.879} = 0.911$$

`_joint_scale` halves a range 14 times to find the same number. It works, and it is safe to keep.

**A small correction to the source notes:** 14 halvings pin down $k$ to about 0.006% of its range, not of `PLAN_LOAD`. Also, 36 is the count for **one** check. A whole leg repeats it many times: 288 to 1476 load calls in our rebuild.

## 7. Character 5: The Balancer

### 7.1 Picture it

One friend cooks and one sets the table. Dinner starts when **both** are done.

The quick one might as well take it easy.

### 7.2 The rule

Run the stopwatch backwards. Given a time $T$, what acceleration do you need?

$$\text{no cruise } \left(\tfrac{2d}{T} \le v\right):\quad a = \frac{4d}{T^2}$$

$$\text{with cruise } \left(T > \tfrac{d}{v}\right):\quad a = \frac{v}{T - d/v}$$

If $T \le d/v$, it cannot be done. You would need more than top speed.

The code calls this `_need`. Then it hunts for the **shortest** $T$ where:

1. the push needs at most 80% of its strength,
2. the twist needs at most 80% of its strength,
3. both together keep every fan under 80%.

```python
# Simplified from the source notes
for _ in range(24):
    mid = 0.5 * (lo + hi)
    if fits(mid): hi = mid      # can go faster
    else:         lo = mid      # too fast
```

Twenty-four halvings leave about 1 µs of doubt on a 20 s leg. (The notes say less than 1 µs. It is 1.2.)

### 7.3 Work the cases

```{raw} html
<div class="m63-card"><div class="m63-title">Before and after balancing</div><img class="m63-diagram" src="../_static/images/module-6.3/balance-bars.svg" alt="Two sets of bars. For the long leg, before balancing the push takes 42.3 seconds and the turn 8.9; after, both take 37.0. For the 10 centimetre leg, before balancing the push takes 5.2 seconds and the turn 8.9; after, both take 7.7." loading="lazy"><p class="m63-caption">Pale: before. Solid: after.</p></div>
```

| Leg | Before | After | Who eased off? |
|---|---|---|---|
| 6.39 m, 179° | 42.34 s | **37.02 s** | the turn |
| 0.10 m, 179° | 8.85 s | **7.68 s** | the push |

So the answer to the challenge is about **37 seconds**, waits not counted.

### 7.4 The surprise

**On a long leg, you go faster by turning more gently.**

| Goal leg | Before | After |
|---|---|---|
| Push, m/s² | 0.0149 | 0.0218 |
| Twist, rad/s² | 0.192 | 0.0091 |

The gentle turn frees the fans. The push takes what it frees.

**A small correction to the source notes:** their E3 example says the push drops and the twist rises. On that leg it is the other way round. Their sentence fits only legs where the turn is the slow part.

They also compare that 41 s with a logged 64.6 s. The 41 rests on assumed fan strengths, so the 23 s gain is not a measurement.

With their own assumed numbers, the leg also gets shorter, if the combined check passes: 41.3 s becomes about 37.4 s, not "still 41".

```{raw} html
<iframe class="m63-frame" title="Balance a leg" src="../_static/interactive/module-6.3/balance.html" height="860" loading="lazy"></iframe>
```

## 8. Character 6: The Messenger

### 8.1 Picture it

A friend with the score whispers the next step, 50 times a second.

### 8.2 The rule

`ref(t)` answers with six things. That is 19 numbers.

| Name | Plain words | Numbers | Frame |
|---|---|---|---|
| `p` | place | 3 | room |
| `v` | speed | 3 | room |
| `a` | acceleration | 3 | room |
| `q` | facing | 4 | links robot to room |
| `w` | turn rate | 3 | robot |
| `al` | turn acceleration | 3 | robot |

```python
# Simplified from the source notes
s, sd, sdd = slide(t)
th, thd, thdd = spin(t)
p = p0 + u * s
turn = q_from_axis_angle(axis, th)
# right side: a robot-frame axis
q = q_mul(q0, turn)
```

**A small correction to the source notes:** there are two frames here, not three. And `q` is not free of frames: it maps robot directions to room directions.

### 8.3 Who listens

| Listener | Uses | For |
|---|---|---|
| Controller | all six | following the plan |
| `fanmode` | `duration` | the settle timeout |
| Lead limit | `s_at(t)` | pausing the clock if you lag |
| Overlap gate | `ref(t + 0.8)` | looking ahead while reporting |

**Lead limit:** if the plan runs too far ahead of the robot, the clock waits. The music pauses for the dancer.

**Overlap gate:** you may start the next leg while the judge still holds your report. The plan must stay within 5 cm and 6° of the reported point. The pass limits are 10 cm and 10°.

## 9. Side by side: queue or overlap

### 9.1 Picture it

You can put on your coat, **then** walk to the door. Or do both.

### 9.2 What JAXA's code does

For a normal move to a goal, JAXA's published code slides first. Then it turns.

So the notes are right about that.

```{raw} html
<div class="m63-card"><div class="m63-title">Queue or overlap</div><img class="m63-diagram" src="../_static/images/module-6.3/queue.svg" alt="Timelines. JAXA: a 40.8 second slide followed by a 9.0 second turn, 49.8 in all. Both at once before balancing: a 42.3 second push with an 8.9 second turn inside it. Balanced: push and turn both take 37.0 seconds." loading="lazy"><p class="m63-caption">JAXA settings from their public ctl.yaml.</p></div>
```

| | JAXA's way | The `Leg` |
|---|---|---|
| Order | slide, then turn | both at once |
| Fan share planned | 0.4 | up to 0.8 |
| Top speed | 0.20 m/s | 0.25 m/s |
| Goal leg | 49.8 s | 37.0 s |

Not all of the gap is overlap. The higher top speed and fan share count too. The queued turn alone is 9.0 s.

These are planned times from our rebuild. Waits and settling are left out.

## 10. All together: building one `Leg`

```{raw} html
<div class="m63-card"><div class="m63-title">Building one Leg, in order</div><div class="m63-flow"><div class="m63-panel"><b>1. Line</b><p class="m63-caption">distance and direction</p></div><span class="m63-arrow">↓</span><div class="m63-panel"><b>2. Weakest push</b><p class="m63-caption">look at 9 attitudes</p></div><span class="m63-arrow">↓</span><div class="m63-panel"><b>3. Turn</b><p class="m63-caption">one axis, one angle</p></div><span class="m63-arrow">↓</span><div class="m63-panel"><b>4. First times</b><p class="m63-caption">push at 0.6, turn at 0.35</p></div><span class="m63-arrow">↓</span><div class="m63-panel"><b>5. Fan check</b><p class="m63-caption">shrink both to 80% load</p></div><span class="m63-arrow">↓</span><div class="m63-panel"><b>6. Balance</b><p class="m63-caption">shortest shared time</p></div></div></div>
```

```python
# Simplified from the source notes
d, u = line(p0, p1)
cap = weakest_push_of_9()
acc = 0.6 * cap / MASS
angle, axis = shortest_turn(q0, q1)
alpha = 0.35 * torque_cap(axis) / I_eff
k = _joint_scale()          # fan budget
acc, alpha = acc * k, alpha * k
duration = max(slide_time, turn_time)
if BALANCE:
    _balance()              # finish together
```

**Check two edge cases in your file.** As printed in the notes, the code divides by $d$ and by $s$. A pure turn has $d = 0$. A pure slide has $s = 0$. Both would crash without a guard.

**What the promise really covers:** the check is on the **planned** push and twist, at 9 attitudes. Corrections from the controller come on top. That is why the budget stops at 80%.

## 11. Case study: balanced legs (v2.4)

### 11.1 What the notes report

| Finding | Reported value |
|---|---|
| Legs where the push was the slow part | 93–97%, over 30 courses |
| Flight time saved per course | 17–28 s |
| Very hard, web run | 228.9 s → 204.5 s |
| Best score | 197.7 points |

228.9 − 204.5 = 24.4 s, which sits inside the reported range.

### 11.2 What we could check

On 600 random legs of ours, the push was the slow part on 98%.

The median saving was 4.2 s a leg. These are not your courses, so it does not confirm the 17–28 s.

### 11.3 What the notes tried next

| Change | Reported result |
|---|---|
| `PLAN_LOAD` 0.75 | "+6.7 pt saving", no fewer failures: rejected |
| `ETA_T_MAX` 0.6 | identical scores: rejected |
| `V_MAX` 0.30 | −0.25 pt, more contacts: rejected |

The middle row makes sense. On the goal leg, the balanced turn uses only 1.5% of its twist strength. Lowering that cap changes nothing.

**A small correction to the source notes:** they say both 80% caps are at their limits. On this leg the combined 80% is. The twist cap is far from it.

The first row reads oddly. A tighter budget can only make a leg slower or the same: ours goes from 37.0 s to 37.8 s. Check the run log before quoting it.

## 12. Labs

```{raw} html
<iframe class="m63-frame" title="Four short labs" src="../_static/interactive/module-6.3/labs.html" height="900" loading="lazy"></iframe>
```

## 13. Checkpoint quiz

```{raw} html
<iframe class="m63-frame" title="Checkpoint quiz" src="../_static/interactive/module-6.3/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 14. Cheat sheet

**Rules**

1. A leg is one straight slide plus one turn, at the same time.
2. Turn the short way: if $dq_w < 0$, flip all four.
3. Plan with the **weakest** push you meet on the way.
4. No fan above 80% in the plan.
5. Balance so both finish together.
6. After the end, ask for nothing.

**Numbers**

| Name | Value |
|---|---|
| `ETA_F`, `ETA_T` | 0.6, 0.35 |
| `ETA_F_MAX`, `ETA_T_MAX` | 0.8, 0.8 |
| `PLAN_LOAD` | 0.8 |
| `V_MAX`, `W_MAX` | 0.25 m/s, 0.5 rad/s |
| `SAMPLES` | 9 |
| Mass | 3.216 kg |
| Push: best, worst | 181 mN, 71 mN |

**Formulas**

$$T = \frac{d}{v} + \frac{v}{a} \quad \text{(cruise)}$$

$$T = 2\sqrt{d/a} \quad \text{(no cruise)}$$

$$a = \frac{v}{T - d/v} \quad \text{or} \quad \frac{4d}{T^2}$$

$$s = S - \tfrac12 a t_r^2 \quad \text{(braking)}$$

$$k = \frac{0.8}{\text{load}}$$

**Glossary**

| Term | Plain words |
|---|---|
| Leg | one flight from one pose to the next |
| Pose | place plus facing |
| Reference | where you should be right now |
| Bang-coast-bang | speed up, cruise, brake |
| Single-axis turn | one twist about one fixed line |
| Joint scale | shrink push and twist together |
| Balanced leg | both finish at the same time |
| Lead limit | the clock waits if you fall behind |
| Overlap gate | how far the next leg may start early |

## 15. What's next

**Module 3.4 — Prediction: flying on 0.1-second-old senses.** (Fan-aware planning — caps, sampling, and joint scaling — is covered in [Module 6.2](../part-06-optimization/module-6.2.md).)

You have seen the whole `Leg`. Next in Part 3 you see how `_predict` compensates for the 0.1-second navigation delay so the controller steers from where the robot is *now*.

**A question to carry with you:** one check lists 36 orders, though only 9 differ here, and a leg repeats it many times. How can the planner afford this? And what would you lose with 5 looks instead of 9?

When you are ready, move on to **Module 3.4**.
