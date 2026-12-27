# Module 6.3 — Balanced Legs (v2.4) — the Biggest Speed Win

In the last lesson, you made a plan **legal**: no fan passes its limit.

But legal is not fast. **Can the same leg finish sooner, on the same fans?**

In this one, you will learn **how the planner moves spare effort to whoever is late.**

The most important principle of this module is:

> Do not finish early and wait. Slow down, and give your share to the one who is late.

```{raw} html
<div class="m65-card"><div class="m65-title">A real robot that floats and fires thrusters</div><img class="m65-photo" src="../_static/images/module-6.5/photos/floating-platform-lab.jpg" alt="A real photograph looking down into a dark room. A round robot made of black struts, dotted with small white, blue and red lights, sits on a smooth black floor. A glowing blue line coils from it up to the wall." loading="lazy"><p class="m65-caption">A real floating robot in a laboratory, with a blue line trailing to the wall. The repository does not label this picture. The same team’s <a href="https://arxiv.org/html/2310.04266v2">paper</a> describes their platform: it floats on air bearings, has eight on-off thrusters, and works in the ZeroG Laboratory at the University of Luxembourg. Like the robot in this lesson, it must reach a place and a heading with shared thrusters. Photo from the <a href="https://github.com/elharirymatteo/RANS/blob/main/omniisaacgymenvs/images/fp_lab.png">RANS repository</a> (BSD 3-Clause).</p></div>
```

**You need:** Modules 5.1 (speed up, cruise, brake), 6.3 (the `Leg`) and 6.4 (fan load and the 80% limit).

**Where the numbers come from:** the code excerpts and settings come from the lesson notes. We rebuilt the planner from them and recomputed every worked number.

The fan layout comes from JAXA's public simulator. The rebuild is **not** your `fanctl.py`.

Scores and flight results are **reported by the notes** and were not reproduced.

## 1. The problem: one finishes early and waits

A leg has two jobs. It **pushes** along a line. It **turns** to a new heading.

The v2.1 plan sizes them separately:

- push gets 60% of what the fans can push,
- twist gets 35% of what they can twist,
- then both shrink together if a fan passes 80%.

The leg ends when the **slower** job ends.

**Your challenge:** slide 3 m along the nose and turn 90°. v2.1 takes 28.4 s. The turn is done after 5.6 s. How soon could **both** be done?

```{raw} html
<div class="m65-card"><div class="m65-title">Finishing early is waste</div><img class="m65-diagram" src="../_static/images/module-6.5/idle-bars.svg" alt="Leg A. Before: the push takes 28.4 seconds and the turn 5.6, leaving the turn idle. After balancing both take 23.5 seconds." loading="lazy"><p class="m65-caption">Leg A: 3 m along x, turn 90°.</p></div>
```

Keep your guess. Section 8 gives the answer.

## 2. Meet the six characters

Two cooks share one stove. The roast needs 28 minutes. The sauce needs 5.

```{raw} html
<div class="m65-card"><div class="m65-person"><svg class="m65-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg><div><b>1. The Idle Partner</b><p>Finishes early. Does nothing.</p></div></div><hr><div class="m65-person"><svg class="m65-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20L20 4M20 4h-7M20 4v7"/></svg><div><b>2. The Ray</b><p>Turns both down together.</p></div></div><hr><div class="m65-person"><svg class="m65-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h18v8H3zM7 8v4M11 8v4M15 8v4M19 8v4"/></svg><div><b>3. The Backwards Ruler</b><p>From a deadline to an effort.</p></div></div><hr><div class="m65-person"><svg class="m65-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V4h14v17M9 12l2 2 4-4"/></svg><div><b>4. The Gatekeeper</b><p>Says yes or no to a deadline.</p></div></div><hr><div class="m65-person"><svg class="m65-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="10" cy="10" r="6"/><path d="M15 15l5 5"/></svg><div><b>5. The Deadline Hunt</b><p>Halves the range 24 times.</p></div></div><hr><div class="m65-person"><svg class="m65-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 8h14M14 4l4 4-4 4M20 16H6M10 12l-4 4 4 4"/></svg><div><b>6. The Swap</b><p>The late one gets more.</p></div></div></div>
```

**Where the picture stops:** a stove splits its heat freely. Eight fans do not. Some directions use different fans and barely compete.

## 3. Character 1: The Idle Partner

### 3.1 Picture it

The sauce is ready. It sits and cools while the roast crawls.

### 3.2 The rule

$$\text{leg time} = \max(\text{push time},\ \text{turn time})$$

Whatever the shorter job does not use is **wasted**.

### 3.3 Work the cases

| Leg | Push time | Turn time | Who waits? |
|---|---|---|---|
| A: 3 m along x, turn 90° | 28.4 s | 5.6 s | **turn**, 22.8 s |
| B: 0.5 m along y, turn 170° | 11.9 s | 12.5 s | **push**, 0.6 s |

Leg A wastes a lot. Leg B is nearly balanced already.

The fans can push less at some headings than at others. Leg A turns, so look along the whole turn.

```{raw} html
<div class="m65-card"><div class="m65-title">Look along the whole turn</div><img class="m65-diagram" src="../_static/images/module-6.5/cap-turn.svg" alt="Push capacity across a 90 degree turn. It starts at 181 millinewtons, falls to about 87, and ends near 100. The notes used 181; the planner takes the lowest, 87.6." loading="lazy"></div>
```

**A small correction to the source notes:** Leg A there uses 181 mN, the strength along the nose. The leg turns 90°, and the weakest push on the way is **87.6 mN**. The planner takes the weakest, as Lesson 28 showed.

With 181 mN, their "balanced" plan would ask one fan for **159%** of its limit. Four fans would go over. That is the cliff. The planner's code would not produce that plan. Only the hand example does.

### 3.4 The surprise

**On most legs, the push is the late one.**

The notes measured 93–97% of legs. In 1,000 random legs of the rebuild it was 98.6%. Random legs are not course legs.

## 4. Character 2: The Ray

### 4.1 Picture it

One knob turns both burners down together. It can never give one more and the other less.

### 4.2 The rule

Lesson 28's dimmer tries only these plans:

$$(a,\ \alpha) = (k\,a_0,\ k\,\alpha_0), \qquad 0 \le k \le 1$$

$a_0$ and $\alpha_0$ are the first push and twist. $k$ is one number. So the **ratio** $a/\alpha$ never changes.

### 4.3 Work the cases

| Leg A | Push $a$ (m/s²) | Twist $\alpha$ (rad/s²) | Ratio $a/\alpha$ |
|---|---|---|---|
| first plan | 0.01634 | 0.2196 | 0.074 |
| balanced | 0.02178 | 0.0114 | **1.91** |

The balanced ratio is about **26 times** the first one. No $k$ makes it.

```{raw} html
<div class="m65-card"><div class="m65-title">Two different families of plans</div><img class="m65-diagram" src="../_static/images/module-6.5/ray-curve.svg" alt="Twist acceleration against push acceleration. A straight ray from zero goes up to the first plan. A separate low curve of finish-together plans lies far to the lower right, where the balanced plan sits." loading="lazy"><p class="m65-caption">Leg A.</p></div>
```

```{raw} html
<iframe class="m65-frame" title="Turn the one knob" src="../_static/interactive/module-6.5/ray.html" height="800" loading="lazy"></iframe>
```

**Two small corrections to the source notes:** they give a ratio of 2176. Their own two numbers give 2.18, so "four orders of magnitude" is about one. They also say the two curves meet at the first plan's duration. A point on the ray meets the other curve only if push and turn finish together there.

### 4.4 The surprise

**A faster plan can ask for more push than the first plan did.**

A knob that only turns down can never find it.

## 5. Character 3: The Backwards Ruler

### 5.1 Picture it

A normal ruler says: "walk this hard, and you arrive at noon." The backwards ruler says: "to arrive at noon, how hard must you walk?"

### 5.2 The rule

`_need` takes a distance, a top speed and a deadline. It returns the **smallest** acceleration that makes it.

| Deadline $T$ | Shape | $a$ |
|---|---|---|
| $T \ge 2d/v$ | triangle | $4d/T^2$ |
| between | trapezoid | $\frac{v}{T - d/v}$ |
| $T \le d/v$ | impossible | $\infty$ |

A triangle never cruises. A trapezoid does.

The same rule works for a turn. Use the angle and the top turn rate.

```python
# Simplified from the source notes
def need(dist, vmax, T):
    if dist <= 1e-9:
        return 0.0
    if 2.0 * dist / T <= vmax:
        return 4.0 * dist / (T * T)
    if T <= dist / vmax + 1e-9:
        return float('inf')
    return vmax / (T - dist / vmax)
```

### 5.3 Work the cases

A 3 m slide. Top speed 0.25 m/s. Cruising the whole way would take 12 s.

| Deadline | Needed $a$ (m/s²) | Shape |
|---|---|---|
| 14 s | 0.1250 | trapezoid |
| 18 s | 0.0417 | trapezoid |
| 24 s | 0.0208 | **the join** |
| 30 s | 0.0133 | triangle |

```{raw} html
<div class="m65-card"><div class="m65-title">The backwards ruler</div><img class="m65-diagram" src="../_static/images/module-6.5/need-curve.svg" alt="Needed acceleration against deadline for a 3 metre slide. It shoots up near 12 seconds, falls smoothly, and passes from the trapezoid curve to the triangle curve at 24 seconds without a jump." loading="lazy"><p class="m65-caption">A 3 m slide, top speed 0.25 m/s.</p></div>
```

```{raw} html
<iframe class="m65-frame" title="Try the backwards ruler" src="../_static/interactive/module-6.5/need.html" height="820" loading="lazy"></iframe>
```

### 5.4 The surprise

**The two formulas meet with no jump.**

At $T = 2d/v$, both give $v^2/d$. More time always needs less acceleration.

## 6. Character 4: The Gatekeeper

### 6.1 Picture it

A doorkeeper checks a deadline. Three questions, the cheap ones first.

### 6.2 The rule

```python
# Simplified from the source notes
def fits(T):
    a = need(d, v_max, T)
    al = need(angle, w_max, T)
    if a > a_cap or al > al_cap:
        return None   # cheap check
    if load_of(a, al) > PLAN_LOAD:
        return None   # 36 fan checks
    return a, al
```

`a_cap` and `al_cap` are 80% of what the fans can do for one job alone. `PLAN_LOAD` is 80% for both together.

Because `need` gives the **least** acceleration, a "no" here means no plan can meet that deadline.

### 6.3 Work the cases

Leg A. $a_{cap} = 0.02178$ m/s².

| Deadline | $a$ | $\alpha$ | Peak load | Verdict |
|---|---|---|---|---|
| 22 s | 0.02500 | 0.01298 | 91.8% | **No** |
| 23 s | 0.02273 | 0.01188 | 83.5% | **No** |
| 23.47 s | 0.02180 | 0.01141 | 80.06% | **No**, just |
| 23.48 s | 0.02178 | 0.01140 | 80.00% | **Yes** |

```{raw} html
<div class="m65-card"><div class="m65-title">Where the two limits meet</div><img class="m65-diagram" src="../_static/images/module-6.5/caps-meet.svg" alt="Peak fan load against push acceleration for leg A. The load line crosses the 80 percent limit exactly where the push cap stands, at about 0.0218 metres per second squared." loading="lazy"></div>
```

```{raw} html
<iframe class="m65-frame" title="Move the limits" src="../_static/interactive/module-6.5/caps.html" height="1000" loading="lazy"></iframe>
```

### 6.4 The surprise

**The two 80% caps never change the answer.**

If $a$ is over its cap, push alone already loads a fan past 80%. The joint check would say no anyway. The caps only save time.

We switched them off on 1,000 random legs. Every duration stayed the same. (For twist, the tilt from Lesson 28 leaves under 1% of room.)

**A small correction to the source notes:** they say the joint limit, not the per-part caps, stops most legs. In the rebuild, on 72% of random legs the push alone reaches 80%, where the two limits meet. Lowering `ETA_T_MAX` to 0.6 changed only 1 leg in 1,000. That fits the notes' "identical scores".

## 7. Character 5: The Deadline Hunt

### 7.1 Picture it

I think of a number. You guess the middle. I say "higher" or "lower".

### 7.2 The rule

Keep two times. `hi` **fits**. `lo` does **not**. Try the middle. Do it 24 times.

```python
# Simplified from the source notes
lo, hi = 0.0, duration
if fits(hi) is None:
    return  # keep the old plan
for _ in range(24):
    mid = 0.5 * (lo + hi)
    if mid > 0 and fits(mid) is not None:
        hi = mid
    else:
        lo = mid
a, al = fits(hi)
```

### 7.3 Work the cases

Leg A starts at 28.39 s.

| Try | `lo` | `hi` | Middle | Fits? |
|---|---|---|---|---|
| 1 | 0 | 28.39 | 14.20 | **No** |
| 2 | 14.20 | 28.39 | 21.29 | **No** |
| 3 | 21.29 | 28.39 | 24.84 | **Yes** |
| 4 | 21.29 | 24.84 | 23.07 | **No** |
| 5 | 23.07 | 24.84 | 23.95 | **Yes** |
| 6 | 23.07 | 23.95 | 23.51 | **Yes** |

```{raw} html
<div class="m65-card"><div class="m65-title">Higher or lower</div><img class="m65-diagram" src="../_static/images/module-6.5/hunt.svg" alt="Eight rows. Each shows a grey range that halves, with a dot at its middle, green if that time fits and red if not. The ranges close around 23.48 seconds." loading="lazy"></div>
```

```{raw} html
<iframe class="m65-frame" title="Play higher or lower" src="../_static/interactive/module-6.5/hunt.html" height="900" loading="lazy"></iframe>
```

After 24 tries, the gap on a 20 s leg is about 1.2 µs.

### 7.4 The surprise

**The hunt finds the true shortest time of this kind of plan.**

The notes worry that more push might sometimes lower the peak load. With the four-sign check, it cannot.

Look at one job's size, from minus to plus. The check gives the same number on both sides, because it tries both signs. The curve also only bends upward. So its lowest point is at zero, and it **never falls** after that.

```{raw} html
<div class="m65-card"><div class="m65-title">Why the hunt can trust a “no”</div><img class="m65-diagram" src="../_static/images/module-6.5/monotone.svg" alt="Peak load against push acceleration from minus 0.025 to plus 0.025, with a fixed twist. The curve is a mirror image about zero, lowest at zero, and it only rises going outwards." loading="lazy"><p class="m65-caption">Leg A, one heading, twist fixed at 0.12 rad/s².</p></div>
```

So a longer deadline is never harder to fit.

**A small correction to the source notes:** bisection here is not only safe. It is also exact, within the same shape of plan.

### 7.5 Two small guards

- `mid > 0.0` stops a division by zero.
- `max(a, 1e-6)` keeps the profile from dividing by zero.

**A small correction to the source notes:** the last `fits(hi)` is not needed for safety. `hi` only moves when `fits` says yes, so it is always the last yes. The extra call costs 36 checks and changes nothing. Their floor case, where `fits(hi)` fails at the start, never happened on our 1,000 legs.

## 8. Character 6: The Swap

### 8.1 Picture it

Whoever is late gets more heat. The other simmers.

### 8.2 The rule

Both jobs now take the **same** time. You do not choose who gets more. The hunt does.

### 8.3 Work the cases

**Leg A: the push was late.**

| | v2.1 | Balanced | Change |
|---|---|---|---|
| time | 28.39 s | **23.48 s** | **−4.91 s** |
| push $a$ | 0.01489 | 0.02178 | +46% |
| twist $\alpha$ | 0.2001 | 0.0114 | −94% |
| top turn rate | 28.6 °/s | 7.7 °/s | gentler |

**Leg B: the turn was late.**

| | v2.1 | Balanced | Change |
|---|---|---|---|
| time | 12.48 s | **12.15 s** | **−0.33 s** |
| push $a$ | 0.01414 | 0.01356 | −4% |
| twist $\alpha$ | 0.0762 | 0.0804 | +6% |
| top turn rate | 27.3 °/s | 28.0 °/s | sharper |

```{raw} html
<div class="m65-card"><div class="m65-title">The swap, both ways</div><img class="m65-diagram" src="../_static/images/module-6.5/swap-bars.svg" alt="Two groups of bars. Leg A goes from 28.4 to 23.5 seconds. Leg B goes from 12.48 to 12.15 seconds, a small gain because it was almost balanced already." loading="lazy"></div>
```

```{raw} html
<iframe class="m65-frame" title="Balance a leg" src="../_static/interactive/module-6.5/swap.html" height="1050" loading="lazy"></iframe>
```

**A small correction to the source notes:**

| | Notes | Rebuild |
|---|---|---|
| A: time | 20.79 → 17.78 s | 28.39 → 23.48 s |
| B: push strength used | 99.6 mN | 77.3 mN, the weakest on the way |
| B: time | 13.46 → 12.15 s | 12.48 → 12.15 s |
| B: saving | 1.31 s | 0.33 s |

The same cause both times: the strength at the start, not the weakest along the turn. Their turn rates of 25.4 and 22.6 °/s are also off. Their own v2.1 numbers give 28.6 and 25.3 °/s.

### 8.4 The surprise

**For leg A, one line gives the answer.**

The push sits at its cap. So:

$$T = \frac{3}{0.25} + \frac{0.25}{0.02178} = 23.48\ \text{s}$$

That answers the challenge. The turn now takes all 23.48 s, too.

**Watch out:** "the other one slows down" is usual, not certain. On a few turn-late legs, both jobs speed up.

## 9. Case study: what the flights showed

### 9.1 What the notes report

| Test | Result |
|---|---|
| S5, offline, 12 runs | 120/120 Lv3, no aborts, no fan overloads |
| W10, web, 3 courses | 30/30 Lv3, average 177.33 pt |
| W10, Very hard | **204.54 s, 197.73 pt** |

```{raw} html
<div class="m65-card"><div class="m65-title">Check the headline against its parts</div><img class="m65-diagram" src="../_static/images/module-6.5/s5-bars.svg" alt="Bars of seconds saved: Normal 16.8, Hard 8.1, Very hard 30.4. A shaded band from 17 to 28 seconds marks the headline figure; all three bars end outside it." loading="lazy"></div>
```

**A small correction to the source notes:** the headline says 17–28 s saved per course. Their own seed-1 numbers for Hard (8.1 s) and Very hard (30.4 s) fall outside that range. Normal (16.8 s) is just under it. Say which batch each figure comes from.

### 9.2 Reading 1: one slow run is not a verdict

W10 Hard was **4.74 s slower** than W9 Hard. The log blames two large pulses.

One web run can swing more than the version does. The ranking came from the paired offline batch.

### 9.3 Reading 2: the score sum is a sum

On Very hard, one second is worth 0.5 points.

$$24.37 \times 0.5 = 12.19 \approx 12.18\ \text{pt}$$

**A small correction to the source notes:** this match comes from the scoring rule. Any time change with the same grades will match. It does not show **what** saved the time. v2.4 also changed a second thing, `OVERLAP_FIRST`.

### 9.4 Reading 3: two different gain numbers

The notes show **+8.0 pt** in one table and **+6.7 pt** in another, for the same change. They may come from different batches. Do not pick one silently.

**A correction to Lesson 28:** we said +6.7 showed that the 0.75 load limit is worse than 0.80. That was too strong. +6.7 also appears as a figure for 0.80 itself. Run both settings in one paired batch before you decide.

### 9.5 A change can move the route

`FanModel.move_time` returns `Leg.duration + 1.6`. The route planner uses it.

So faster legs can change **which** checkpoints fit, not only how fast you fly them.

## 10. Why the first report is parked

### 10.1 The problem

With balanced legs, the **first** checkpoint sometimes dropped to Lv2 or Lv1.

The first report is checked 3 to 4 s later. In that time, flying on can let a pulse carry the robot out.

### 10.2 The fix

Set `OVERLAP_FIRST = False`. Wait at the centre for the first report.

```{raw} html
<div class="m65-card"><div class="m65-title">Wait, or fly on?</div><img class="m65-diagram" src="../_static/images/module-6.5/buffer.svg" alt="Two bars of room left in millimetres, from the notes: flying on leaves 50, waiting at the centre leaves about 97." loading="lazy"><p class="m65-caption">From the notes. Not reproduced.</p></div>
```

The log does not show **why** balancing made it worse. The fix works without knowing.

### 10.3 The risk sum

The notes report "fly on" at **+0.24 pt on average**, with 198 of 200 runs perfect. Waiting had 199.

**A small correction to the source notes:** they then subtract 0.295 pt for the extra failure. If +0.24 is the average of all 200 runs, it **already includes** that failure. Check how it was computed. One run in 200 is also very weak evidence.

Keeping the wait is still a fair choice: it has fewer failures.

## 11. Where the search ended

| Idea tried after v2.4 | Reported result |
|---|---|
| load limit 0.75 | +6.7 pt (batch unclear) |
| load limit 0.85 | −0.09 pt |
| turn cap 0.6 | identical |
| top speed 0.30 m/s | −0.25 pt |
| fly nose first | 0.0–0.6 s |
| exact-sign load check | 0.0–0.4 s |

The report calls v2.4 the practical best for an 80% rule. Read it as: **best of what was tried.**

The notes say about 8 pt per run is still lost to pulses. No planner change in this list gets it back.

## 12. All together

```{raw} html
<div class="m65-card"><div class="m65-title">From two poses to a balanced plan</div><div class="m65-flow"><div class="m65-panel"><b>1. Weakest push</b><p class="m65-caption">9 looks along the turn</p></div><span class="m65-arrow">↓</span><div class="m65-panel"><b>2. First plan</b><p class="m65-caption">60% push, 35% twist</p></div><span class="m65-arrow">↓</span><div class="m65-panel"><b>3. Dim</b><p class="m65-caption">until legal at 80%</p></div><span class="m65-arrow">↓</span><div class="m65-panel"><b>4. Hunt</b><p class="m65-caption">shortest common deadline, 24 tries</p></div><span class="m65-arrow">↓</span><div class="m65-panel"><b>5. Rebuild</b><p class="m65-caption">both profiles, one finish time</p></div></div></div>
```

```python
# Simplified from the source notes
BALANCE = True
ETA_F_MAX = 0.8
ETA_T_MAX = 0.8

self.joint_scale()     # legal first
if BALANCE:
    self.balance()     # then faster
```

The order is the safety story. Balancing starts from a legal plan and only moves to plans that pass the same check.

The check is still a **model**. It looks at 9 headings and ignores the small spinning-top twist, as Lesson 28 showed.

`FanModel` still asks for `Leg.duration`. Nothing else had to change.

## 13. Labs

```{raw} html
<iframe class="m65-frame" title="Four short labs" src="../_static/interactive/module-6.5/labs.html" height="900" loading="lazy"></iframe>
```

## 14. Checkpoint quiz

```{raw} html
<iframe class="m65-frame" title="Checkpoint quiz" src="../_static/interactive/module-6.5/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 15. Cheat sheet

**Rules**

1. A leg lasts as long as its slower job.
2. `need` gives the least acceleration for a deadline.
3. Hunt on **time**, not on scale.
4. Keep `hi`: it is the one that passed.
5. Use the weakest strength along the turn, not the start.

**Formulas**

$$a = \frac{4d}{T^2} \quad (T \ge 2d/v)$$

$$a = \frac{v}{T - d/v} \quad (T < 2d/v)$$

**Numbers**

| Name | Value |
|---|---|
| `ETA_F_MAX`, `ETA_T_MAX` | 0.8, 0.8 |
| `PLAN_LOAD` | 0.8 |
| Halvings | 24 |
| Fan checks per `fits` | up to 36 |
| Leg A | 28.39 → 23.48 s |
| Leg B | 12.48 → 12.15 s |

**Glossary**

| Term | Plain words |
|---|---|
| Balanced leg | push and turn finish together |
| `need` | least acceleration for a deadline |
| Seed ray | plans the one-knob dimmer can reach |
| Deadline curve | one plan for each common finish time |
| Cap | most allowed for one job |
| Bisection | halve the range, keep the half with the answer |

## 16. What's next

**Part 6 — and the Core Handbook — are complete.**

You now have the full stack from rules and physics to direct fan control, optimal routing, simulation twins, and balanced-leg optimization. Continue to the Empirical & Reference sections to see how these mechanisms played out in real runs:

- [Case Studies](../case-studies/index.md) — nine real engineering postmortems (`E1`–`W11` and the stress audit).
- [Experiments](../experiments/index.md) — local Gazebo, web simulator sweeps, offline benchmarks, rejected ideas, and post-v2.6 R&D.
- [Glossary](../glossary/index.md) — A–Z quick reference for every key term, constant, and acronym.
- [References](../references/index.md) — JAXA docs, ROS interfaces, source map, and mathematical references.

For how `_predict` compensates for the 0.1-second navigation delay during flight, revisit [Module 3.4](../part-03-control-systems/module-3.4.md).
