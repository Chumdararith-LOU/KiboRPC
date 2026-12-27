# Module 4.1 — Motion Models and the Bang-Coast-Bang Profile

**Lesson 20 · Master track · 2 hours · Opens Part 4: Mission Planning**

How can we predict the time a floating robot needs to move from one checkpoint to another **before it even moves**? The key is a very small physics model that the planner can evaluate repeatedly. It tells us how far to accelerate, whether to cruise, and when to brake.

**Prerequisites:** Modules 2.1 (acceleration budget), 2.6 (braking), 2.7 (directional capacity), 3.2 (40% controller convention), 4.3 (startup and clocks).

**Files discussed:** `planner.py` (MotionModel, profile_time, move_time, route_time), `fanctl.py` (_profile, _sample, Leg, ref, s_at, _need), `fanmode.py` (FanModel, STOP_PER_CP_S), `user_template.py` (MODEL, FAN_PAD, GOAL_LEG_FACTOR, MOVE_TIMEOUT_*).

**Evidence boundary:** the exact supplied Lesson 20 is preserved under reference/original-module-5.1.txt. This is a simplified teaching refinement with corrections. The project repository, raw logs, official course/rules and complete controller implementation are not supplied. E1/E2/E3/L1, W2/W4, scores and source-specific constants are reported in the notes, not independently reproduced flight results. Code fragments attributed to the project are from those notes. All labs here are ideal or synthetic and do not control a robot or judge.

**Learning goals:** choose a feasible profile, derive both equations, inspect a sample at any time, calculate a combined leg, solve inverse acceleration, calibrate and audit a model, and explain how a timeout and a route use estimates rather than measurements.

## 1. Start with a 3 metre challenge

Imagine Int-Ball2 needs to travel 3 m, starting and ending at rest. It can accelerate at 0.034 m/s², but must not exceed 0.25 m/s in this model.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/robot-leg.svg" alt="One planned straight leg: start and finish at rest" loading="lazy"></figure>
```

There are two candidates: accelerate immediately into braking; or accelerate, maintain the limit, then brake.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/teaser-profiles.svg" alt="Two candidate speed profiles for 3 m" loading="lazy"></figure>
```

The cap is first reached after a ramp distance of $v^2/(2a)$. The symmetric braking ramp needs the same distance. Thus:

$$
d^*=\frac{v^2}{a}=\frac{0.25^2}{0.034}=1.838235\ \mathrm m.
$$

The 3 m leg is longer, so use cruise. Time is $3/0.25+0.25/0.034=19.352941$ s.

An unconstrained triangle would give $2\sqrt{3/0.034}=18.786729$ s, apparently 0.566 s faster. But its peak is $\sqrt{0.034(3)}=0.319374$ m/s: greater than 0.25. It violates the assumed limit. **The fastest feasible profile is the trapezoid.** Below the switch, the triangular formula is valid; extending the trapezoid formula below its domain would imply negative cruise duration. They agree exactly at the switch only.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/speed-trap.svg" alt="The faster candidate crosses the cap" loading="lazy"></figure>
```
```{raw} html
<iframe class="m51-frame" title="Choose the fastest feasible profile" src="../_static/interactive/module-5.1/profile-calculator.html" height="1600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 2. The correction to earlier rotation calculations

The supplied notes correct 90° turn estimates in Modules 2.1, 2.3 and 2.6. The same logic applies to angles: replace distance with radians, acceleration with angular acceleration and speed with angular rate.

Let $\theta=\pi/2$ rad, rate cap $W=0.5$ rad/s, acceleration $\alpha$. Use $\theta^*=W^2/\alpha$. In each case the angle is above the switch. The correct time is $\theta/W+W/\alpha$.

```{raw} html
<div class="hb-card"><div class="hb-title">All five switch angles are below 90° (Switch = W²/α)</div><div class="m12-barlabel"><span>z full</span><b>22.83°</b></div><div class="m12-track"><div style="background:#2563eb;width:25.37%"></div></div><div class="m12-barlabel"><span>y full</span><b>44.06°</b></div><div class="m12-track"><div style="background:#2563eb;width:48.96%"></div></div><div class="m12-barlabel"><span>x full</span><b>64.41°</b></div><div class="m12-track"><div style="background:#2563eb;width:71.56%"></div></div><div class="m12-barlabel"><span>z ETA .35</span><b>65.26°</b></div><div class="m12-track"><div style="background:#2563eb;width:72.51%"></div></div><div class="m12-barlabel"><span>z balanced</span><b>28.55°</b></div><div class="m12-track"><div style="background:#2563eb;width:31.72%"></div></div><div class="m12-barlabel"><span>Required turn</span><b>90°</b></div><div class="m12-track"><div style="background:#d97706;width:100.00%"></div></div><p class="hb-caption">W = 0.5 rad/s. Every case reaches rate cap and cruises.</p></div>
```

| Axis / effective authority | α (rad/s²) | Switch (°) | Triangle time (infeasible), s | Feasible time, s | Triangle peak, rad/s |
|---|---:|---:|---:|---:|---:|
| z, full | 0.6273 | 22.83 | 3.165 | 3.939 | 0.993 |
| y, full | 0.3251 | 44.06 | 4.396 | 4.680 | 0.715 |
| x, full | 0.2224 | 64.41 | 5.315 | 5.390 | 0.591 |
| z, ETA_T .35 | 0.2195 | 65.26 | 5.350 | 5.419 | 0.587 |
| z, balanced .8 | 0.5018 | 28.55 | 3.539 | 4.138 | 0.888 |

```{raw} html
<div class="hb-card"><div class="hb-title">Correct 90° turn times with the rate cap</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Case</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Uncapped (s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Cap-aware (s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Uncapped peak</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">z full</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3.165</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3.939</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.993 rad/s</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">y full</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">4.396</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">4.680</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.715 rad/s</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">x full</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5.315</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5.390</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.591 rad/s</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">z ETA .35</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5.350</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5.419</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.587 rad/s</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">z balanced</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3.539</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">4.138</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.888 rad/s</td></tr></tbody></table></div><p class="hb-caption">Uncapped values violate 0.5 rad/s; qualitative ordering holds.</p></div>
```

The z-axis is still the fastest under these assumptions, and rebalancing still helps. But x/z is about 1.37, not the earlier ~1.68, and the z balanced/unbalanced change is 5.419 → 4.138 s. **A formula yielding a plausible number does not mean it was applied correctly. Check its domain.** These are ideal limits, not measured turns.

```{raw} html
<iframe class="m51-frame" title="Repair the angular profile calculation" src="../_static/interactive/module-5.1/turn-calculator.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 3. What is a motion model?

A planner cannot try every potential leg physically. It needs a cheap prediction of how long a translation and attitude change would take. A motion model is that prediction; the controller executes the chosen motion and receives feedback.

```{raw} html
<div class="hb-card"><div class="hb-title">Predict first; execute and measure later</div><div class="m12-steps"><div class="m12-step"><b class="blue">Cost model</b><br><span class="hb-caption">Leg est.</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Planner</b><br><span class="hb-caption">Order</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Control</b><br><span class="hb-caption">Reference</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Robot</b><br><span class="hb-caption">Feedback</span></div></div><p class="hb-caption">Do not confuse an estimate with measured flight or judge results.</p></div>
```

A 12-checkpoint example with start and checkpoint/goal conventions from the notes can have a 13×13 matrix of 169 cells, including 13 trivial diagonal cells. If all ordered non-self pairs matter, there are 156. Directed costs need not be symmetric when attitudes, direction authority and route states differ. The matrix is reused by Held–Karp; don't recompute each physical leg for every path.

```{raw} html
<div class="hb-card"><div class="hb-title">A 13 × 13 matrix caches ordered leg costs</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">169 stored cells</span><p>13 diagonal cells (zero)<br>156 non-self directed pairs</p></div><div class="hb-panel"><span class="hb-badge green">Compute, then reuse</span><p>Leg time can be directional<br>No flight needed per path</p></div></div><p class="hb-caption">Actual endpoint conventions decide which edges are queried.</p></div>
```

## 4. Analogy — take an elevator, then a train

```{raw} html
<figure class="m51-figure m51-photo"><img src="../_static/images/module-5.1/photos/elevator.jpg" alt="Real elevator doors in a southern New Hampshire hospital, 29 July 2017. Short/long travel analogy, no measured acceleration." loading="lazy"><figcaption>Real elevator doors in a southern New Hampshire hospital, 29 July 2017. Short/long travel analogy, no measured acceleration. Photo: <a href="https://commons.wikimedia.org/wiki/File:Elevator_Doors.jpg">Khrystinasnell</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized preview.</figcaption></figure>
```

On a short elevator trip, the cabin may accelerate only briefly before decelerating. On a sufficiently long trip, it may reach its allowed speed and travel there for a while. The limit and travel distance decide the profile. Real lifts may use smooth jerk-limited acceleration; the diagram is the idealized version.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/elevator-analogy.svg" alt="Short vs long elevator rides" loading="lazy"></figure>
```

```{raw} html
<figure class="m51-figure m51-photo"><img src="../_static/images/module-5.1/photos/train.jpg" alt="Real train at a station in Romania, 20 July 2013. Inter-station analogy, not measured rail speed." loading="lazy"><figcaption>Real train at a station in Romania, 20 July 2013. Inter-station analogy, not measured rail speed. Photo: <a href="https://commons.wikimedia.org/wiki/File:Train_station_in_Romania.jpg">Pedalito</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized preview.</figcaption></figure>
```

A train has the same basic trade-off. A short inter-station trip may not reach the line speed. A longer trip can cruise. You could wish to reach the next station faster, but a mathematical optimum outside the speed bound is not an admissible plan.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/train-analogy.svg" alt="The next station determines the profile" loading="lazy"></figure>
```

For an independent two-job analogy, imagine two workers doing tasks that take 12 and 8 s. If one must finish before the other starts, total 20 s. If both start at once and can safely work independently, total 12 s. Our model will compare these two schedules for translation and rotation.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/jobs-analogy.svg" alt="Two jobs: serial versus simultaneous" loading="lazy"></figure>
```

## 5. Read speed, position and acceleration graphs

The horizontal axis is time. Speed is nonnegative along the planned path. The area under the speed curve is distance. The slope of the speed curve is acceleration. The sign of acceleration matters; braking still moves forward with decreasing speed.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/area-distance.svg" alt="Area under speed is distance" loading="lazy"></figure>
```
```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/three-graphs.svg" alt="The same 3 m leg in three graphs" loading="lazy"></figure>
```

The assumptions are one-dimensional path length, zero initial/final speed, constant symmetric acceleration bound $a>0$, positive speed cap $v>0$, no jerk limit, no obstacles, disturbances or coupled force/torque conflict. Zero distance returns zero time. For a signed coordinate, use magnitude for the scalar profile and apply the path direction separately.

## 6. Derive the two ramp distances

Starting from rest, constant acceleration gives $s=\tfrac12at^2$ and $v_p=at$. Solve $t_a=v_p/a$ and substitute:

$$
s_a=\tfrac12 a(v_p/a)^2=\frac{v_p^2}{2a}.
$$

Braking is the mirror: the speed decreases from $v_p$ to zero in the same $t_a$ and travels $s_a$. Therefore both ramps together cover $2s_a=v_p^2/a$.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/ramp-distance.svg" alt="Derive a ramp from constant acceleration" loading="lazy"></figure>
```

When the peak equals the cap, $d^*=v^2/a$. It is the **combined** ramp distance, not the distance of the first ramp. For the 3 m example, one ramp covers 0.919118 m; both together cover 1.838235 m.

```{raw} html
<div class="hb-card"><div class="hb-title">Switch distance is both ramps combined</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Accelerate ramp</span><p>0.919118 m</p></div><div class="hb-panel"><span class="hb-badge orange">Brake ramp</span><p>0.919118 m</p></div></div><p class="hb-caption">a = .034, cap = .25 → switch d* = 1.838235 m.</p></div>
```

## 7. Triangle — short legs

If $d\le d^*$ the robot can reach the endpoint by accelerating and braking with no cruising.

$$
d=\frac{v_p^2}{a}\quad\Rightarrow\quad v_p=\sqrt{ad},\quad
t_a=\sqrt{d/a},\quad T=2\sqrt{d/a}.
$$

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/triangle-numeric.svg" alt="1 m: triangular profile" loading="lazy"></figure>
```

For 1 m at $a=.034$, $v=.25$, the peak is 0.184391 m/s, each ramp takes 5.423261 s, total 10.846523 s. At the midpoint the robot has covered exactly 0.5 m. A higher cap does nothing while the same branch remains active.

## 8. Trapezoid — longer legs

If $d>d^*$, the cap binds. First ramp and braking are each $v/a$ seconds. The remaining distance is $d-v^2/a$, traveled at speed $v$.

$$
t_a=\frac{v}{a},\qquad t_c=\frac{d-v^2/a}{v},\qquad
T=2t_a+t_c=\frac{d}{v}+\frac{v}{a}.
$$

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/trapezoid-numeric.svg" alt="3 m: trapezoidal profile" loading="lazy"></figure>
```

For the 3 m case: ramp 7.352941 s each; cruise 4.647059 s; cruise distance 1.161765 m; total 19.352941 s. Cruise ends at time 12.000000 s and position 2.080882 m. The speed limit is exactly 0.25 m/s.

```{raw} html
<div class="hb-card"><div class="hb-title">Where the 3 metres come from</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Accelerate</span><p>0.919118 m</p></div><div class="hb-panel"><span class="hb-badge green">Cruise</span><p>1.161765 m</p></div><div class="hb-panel"><span class="hb-badge orange">Brake</span><p>0.919118 m</p></div></div><p class="hb-caption">Total = 3.000 m.</p></div>
```
```{raw} html
<iframe class="m51-frame" title="Compute all phase durations and distances" src="../_static/interactive/module-5.1/phase-calculator.html" height="1600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 9. Why the branch switch is smooth

Pick the branch by testing $d>d^*$. At equality either expression gives $2v/a$:

$$
T_-(d^*)=2\sqrt{v^2/a^2}=2v/a=T_+(d^*).
$$

The slopes also match:

$$
T'_-(d)=1/\sqrt{ad},\qquad T'_+(d)=1/v,\qquad
T'_-(d^*)=T'_+(d^*)=1/v.
$$

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/time-curve.svg" alt="Travel time is continuous at the switch" loading="lazy"></figure>
```
```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/slope-curve.svg" alt="The first derivative joins at 1/v" loading="lazy"></figure>
```

At $d^*>0$, the value and first derivative are continuous ($C^1$). The second derivative of the triangle is $-1/(2\sqrt a\,d^{3/2})$ while the second derivative of the trapezoid is zero; they differ at the switch. At $d=0$ the positive-distance slope diverges. A smooth scalar cost is helpful for sensitivity analysis but does not guarantee a route has no local minima or that a max/other combined cost is smooth.

```{raw} html
<iframe class="m51-frame" title="Inspect the exact join and finite differences" src="../_static/interactive/module-5.1/switch-calculator.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 10. Implementation — choose the correct branch automatically

The notes quote the scalar profile generator in fanctl.py. For positive $a,v$ and nonnegative distance use:

~~~python
if d > vmax * vmax / a:
    ta = vmax / a
    tc = (d - vmax*vmax/a) / vmax
    return ta, tc, vmax, 2.0*ta + tc
ta = math.sqrt(d / a)
return ta, 0.0, a*ta, 2.0*ta
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">Choose the branch from d vs d* = v²/a</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">d ≤ d*: Triangle</span><p>T = 2√(d / a)<br>Cruise = 0 (at equality too)</p></div><div class="hb-panel"><span class="hb-badge green">d &gt; d*: Trapezoid</span><p>T = d/v + v/a<br>Hits cap v</p></div></div><p class="hb-caption">Compare distance and switch distance in identical units.</p></div>
```

The returned tuple is (acceleration time, cruise time, peak speed, total time). The planner's simpler `profile_time` returns only time. The supplied source treats distance ≤ 1e-9 as zero; that is a practical threshold, not the continuous mathematical formula. Reject invalid negative/nonfinite distances and nonpositive limits in a robust teaching helper rather than silently accepting them. The formulas are valid for metres and radians so long as units are consistent.

```{raw} html
<div class="hb-card"><div class="hb-title">One scalar formula, two physical interpretations</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Parameter</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Translation</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Rotation</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Distance</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">d (m)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">θ (rad)</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Acceleration</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">a (m/s²)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">α (rad/s²)</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Cap</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">v (m/s)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">W (rad/s)</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Time</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">T (s)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">T (s)</td></tr></tbody></table></div><p class="hb-caption">Convert degrees to radians before angular calculations.</p></div>
```

## 11. Sample the motion at any moment

The controller needs reference quantities rather than total time alone. Define $s_1=\tfrac12at_a^2$ and $S=2s_1+v_p t_c$. Clamp $t$ into $[0,T]$. After the end, return $(S,0,0)$; for a zero-distance profile return zeros.

| Phase | Condition (interior) | Position $s$ | Speed $\dot s$ | Acceleration $\ddot s$ |
|---|---|---|---|---|
| Accel | $t<t_a$ | $\tfrac12at^2$ | $at$ | $+a$ |
| Cruise | $t<t_a+t_c$ | $s_1+v_p(t-t_a)$ | $v_p$ | 0 |
| Brake | otherwise, before end | $S-\tfrac12 a(T-t)^2$ | $a(T-t)$ | $-a$ |

```{raw} html
<div class="hb-card"><div class="hb-title">Three interior sampling branches</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Phase</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Position</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Speed</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Accel.</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Accelerate</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">½at²</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">at</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+a</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Cruise</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">s₁ + vₚ(t − tₐ)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">vₚ</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Brake</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">S − ½a(T − t)²</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">a(T − t)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−a</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">At end</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">S</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td></tr></tbody></table></div><p class="hb-caption">Clamp time to [0, T]; each profile uses its own duration.</p></div>
```

The brake formula counts backward from the target. At remaining time $t_r=T-t$ the distance left is $\tfrac12at_r^2$. So subtract it from the endpoint instead of carrying extra variables from the start of braking.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/brake-backward.svg" alt="Brake by counting backward from the target" loading="lazy"></figure>
```

In a trapezoid example, using $t=16$, remaining time is 3.352941 s. Position is $3-.5(.034)(3.352941)^2\approx2.8089$ m; speed is 0.114 m/s; acceleration −0.034 m/s².

```{raw} html
<iframe class="m51-frame" title="Sample the reference at any moment" src="../_static/interactive/module-5.1/sampler-calculator.html" height="1600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 12. Continuity at phase boundaries — corrected Lab C

The original Lab C accidentally used the combined ramp distance for the first ramp, and placed the start of braking at 14.706 s. The correct values are:

| Event | t (s) | s (m) | Speed (m/s) | Acceleration left → right (m/s²) |
|---|---:|---:|---:|---|
| Start | 0 | 0 | 0 | 0 → +.034 (before start at rest) |
| Accel → cruise | 7.352941 | .919118 | .25 | +.034 → 0 |
| Cruise → brake | 12.000000 | 2.080882 | .25 | 0 → −.034 |
| End | 19.352941 | 3 | 0 | −.034 → 0 |

```{raw} html
<div class="hb-card"><div class="hb-title">Corrected Lab C phase boundaries</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Phase</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Time (s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Position (m)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Speed (m/s)</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Start</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Accel → cruise</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">7.352941</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.919118</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.25</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Cruise → brake</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">12</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">2.080882</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.25</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">End</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">19.352941</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td></tr></tbody></table></div><p class="hb-caption">Original notes confused one ramp with combined ramp distance.</p></div>
```
```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/join-graphs.svg" alt="At the joins: position and speed match" loading="lazy"></figure>
```

At $t_a$, each adjacent expression gives $s_1$ and $v_p$. At $t_a+t_c$ the remaining time is $t_a$, and the brake equation gives $S-s_1=s_1+v_p t_c$, $a t_a=v_p$. Thus position and speed join continuously. The acceleration changes discontinuously by design in this ideal model. At equality the code selects the next branch, so the table gives one-sided limits explicitly. With $t_c=0$, there is an immediate switch from +a to −a and no cruise branch.

The notes describe `leg.ref(duration+30)` returning the target at rest. This is a **reference**, not proof the real robot is there or still. Actual position, velocity and attitude must be measured and judged using the authorized conditions.

## 13. One leg, two motions: max vs sum

The supplied planner has a sequential baseline and a concurrent fan-model estimate.

~~~python
# Concurrent profile construction described in fanctl.py
self.prof_p = _profile(self.d, v_max, self.acc)
self.prof_r = _profile(self.ang, w_max, self.alpha)
self.duration = max(self.prof_p[3], self.prof_r[3])
~~~

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/parallel-sequential.svg" alt="Same tasks, different completion times" loading="lazy"></figure>
```

If translation takes 28.1 s and turning 9.1 s, simultaneous motion takes max(28.1, 9.1)=28.1 s; sequential motion takes 37.2 s plus any gap/other overhead. This holds only if allocation, coupled dynamics, safety and the chosen simultaneous profiles are feasible. Translation can finish first in a different leg; the sampler clamps each profile independently.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/rotation-dominates.svg" alt="Rotation can also determine leg duration" loading="lazy"></figure>
```
```{raw} html
<iframe class="m51-frame" title="Compare serial and concurrent leg time" src="../_static/interactive/module-5.1/overlap-calculator.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The notes describe `FanModel.move_time` returning `fanctl.Leg(...).duration + STOP_PER_CP_S` when settle is included, whereas MotionModel adds translation and angular profile times, conditional settle, and an overhead term. The model's default overhead was not supplied separately; numerical reproductions below assume it is zero or already absorbed in the fit.

```{raw} html
<div class="hb-card"><div class="hb-title">Two model contracts</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">MotionModel</span><p>Translation + rotation<br>+ conditional settle<br>+ overhead</p></div><div class="hb-panel"><span class="hb-badge green">FanModel</span><p>max(push, turn)<br>+ conditional settle<br>Full Leg construction</p></div></div><p class="hb-caption">Full Leg may add directional allocation/balance checks.</p></div>
```

Constructing a Leg is more expensive than scalar arithmetic: 9 attitudes × 4 sign choices gives 36 base capacity checks per full evaluation, ×169 cells = 6,084 nominal checks (5,616 for 156 off-diagonal cells). Bisection or early exits can change that count; not a measured total runtime. Plan within permitted setup timing, not an assumed right to bypass the judge's clock.

## 14. Inverse problem — what acceleration is required?

Given distance $d$, cap $v$, and desired time $T>0$, solve for the smallest symmetric acceleration limit that can reach that time in the ideal rest-to-rest model.

A triangular candidate gives $a=4d/T^2$, with peak $2d/T$. It is feasible if $2d/T\le v$ ($T\ge2d/v$).

A trapezoid requires $a=v/(T-d/v)$ when $d/v<T<2d/v$. If $T\le d/v$ and $d>0$, no finite acceleration suffices; the instantaneous-ramp lower bound is $d/v$.

```{raw} html
<div class="hb-card"><div class="hb-title">Requested duration T selects the inverse branch</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge red">T ≤ d/v</span><p>Impossible<br>No finite accel.</p></div><div class="hb-panel"><span class="hb-badge orange">d/v &lt; T &lt; 2d/v</span><p>Trapezoid<br>a = v / (T − d/v)</p></div><div class="hb-panel"><span class="hb-badge green">T ≥ 2d/v</span><p>Triangle<br>a = 4d / T²</p></div></div><p class="hb-caption">At T = 2d/v both finite formulas agree.</p></div>
```
```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/inverse-curve.svg" alt="Required acceleration rises near the speed limit" loading="lazy"></figure>
```

For zero distance, the needed acceleration is zero for any nonnegative duration; for positive distance, nonpositive T is invalid/impossible. Example: $d=3$, $v=.25$, target $T=19.352941$, $2d/T\approx.310$, so trapezoid, $a=.25/(19.352941-12)=.034$. This is a required model bound, not proof of available force. Module 6.5 uses an inverse idea to synchronize push and turn.

```{raw} html
<iframe class="m51-frame" title="Required acceleration for a requested time" src="../_static/interactive/module-5.1/inverse-calculator.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 15. Calibration — brochure numbers vs observed totals

The supplied notes compare theoretical default values, E1 measured estimates and E2 refit constants:

| Parameter | Nominal default | E1 reported | E2 refit |
|---|---:|---:|---:|
| Translation acceleration (m/s²) | .0225 | ≈.014 | .010 |
| Speed cap (m/s) | .20 | .197 peak | .20 |
| Angular acceleration (rad/s²) | .2409 | ≈.15 | .18 |
| Angular rate (rad/s) | .4363 (25°/s) | ≈25–28°/s | .4363 |
| Settle / gap | — | ≈3 + 1.7 s | 3 s settle |

```{raw} html
<div class="hb-card"><div class="hb-title">Translation acceleration: nominal vs refit (m/s²)</div><div class="m12-barlabel"><span>Nominal .4 × best</span><b>.0225</b></div><div class="m12-track"><div style="background:#2563eb;width:90.00%"></div></div><div class="m12-barlabel"><span>E1 reported</span><b>.014</b></div><div class="m12-track"><div style="background:#d97706;width:56.00%"></div></div><div class="m12-barlabel"><span>E2 refit</span><b>.010</b></div><div class="m12-track"><div style="background:#16a34a;width:40.00%"></div></div><p class="hb-caption">Reported input estimates, not re-measured here.</p></div>
```

Nominal acceleration uses $a=\eta F/m$ with $\eta=.4$, best-axis $F=.181$ N, mass 3.216 kg: $a=.0225124$ m/s². With typical $F=.082$, the estimate becomes .010199 m/s². These capacities are source-reported model inputs, not measured in this package. The nominal angular example is $.4(8.1904\times10^{-3})/.0136\approx .240894$ rad/s²; the notes report mean of illustrative axes $(.0890+.1300+.2509)/3=.156633$. The refit .18 is effective, not a universal measured acceleration.

```{raw} html
<div class="hb-card"><div class="hb-title">Direction changes the modeled force budget (N)</div><div class="m12-barlabel"><span>Nose</span><b>.181 N</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><div class="m12-barlabel"><span>Typical</span><b>.082 N</b></div><div class="m12-track"><div style="background:#16a34a;width:45.30%"></div></div><div class="m12-barlabel"><span>Weak dir.</span><b>.071 N</b></div><div class="m12-track"><div style="background:#d97706;width:39.23%"></div></div><p class="hb-caption">a = ηF/m. Reported model capacities.</p></div>
```
```{raw} html
<iframe class="m51-frame" title="Convert effective force into acceleration" src="../_static/interactive/module-5.1/calibration-calculator.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The reported baseline translates before turning, so its facing affects the force budget. The model lacks an explicit 1.7 s inter-phase gap in its displayed formula while the runtime reportedly had one. A fitted acceleration can absorb other timing overhead; matching totals does not prove exact physical mechanism. Measure → fit → validate on genuinely independent runs → analyze residuals. Three notebook estimates computed from the same constants are consistency checks, not independent validation.

```{raw} html
<div class="hb-card"><div class="hb-title">Calibration workflow: do not mistake fit for proof</div><div class="m12-steps"><div class="m12-step"><b class="blue">Measure</b><br><span class="hb-caption">Real times</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Fit</b><br><span class="hb-caption">Inputs</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Validate</b><br><span class="hb-caption">New data</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Inspect</b><br><span class="hb-caption">Margins</span></div></div><p class="hb-caption">Matching training estimates checks arithmetic, not physical proof.</p></div>
```

## 16. Switch distances and a useful sensitivity lesson

| Model | a (m/s²) | v (m/s) | Switch (m) |
|---|---:|---:|---:|
| Baseline nominal | .0225 | .20 | 1.778 |
| Baseline refit | .010 | .20 | 4.000 |
| Fan nose | .0338 | .25 | 1.849 |
| Fan typical | .0153 | .25 | 4.085 |
| Fan weakest | .0132 | .25 | 4.735 |

```{raw} html
<div class="hb-card"><div class="hb-title">Translation switch distances</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Model</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">a (m/s²)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">v (m/s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">d* (m)</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Baseline nominal</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.0225</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">1.778</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Baseline refit</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.01</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">4.000</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Fan nose</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.0338</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.25</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">1.849</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Fan typical</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.0153</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.25</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">4.085</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Fan weakest</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.0132</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.25</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">4.735</td></tr></tbody></table></div><p class="hb-caption">Same speed cap does not imply same switch distance.</p></div>
```

For 3 m: refit baseline uses triangle, $T=34.641016$ s, peak .173205 m/s. Ideal nose-aligned fan at .034 uses trapezoid, 19.352941 s — 15.288 s less on translation alone. The typical fan has a different acceleration. Do not compare best-axis acceleration with all directions as if it were constant.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/three-m-controller.svg" alt="Translation comparison for the same 3 m" loading="lazy"></figure>
```

At $a=.0152$ and $d=2$, raising $v$ from .25 to .30 changes the switch from 4.11184 to 5.92105 m. Both are above 2 m; both take 22.94157 s. Higher cap does not speed up these triangular legs.

```{raw} html
<figure class="m51-figure m51-photo"><img src="../_static/images/module-5.1/photos/speedometer.jpg" alt="Real car speedometer, 5 December 2015. Speed-bound analogy, not a robot measurement." loading="lazy"><figcaption>Real car speedometer, 5 December 2015. Speed-bound analogy, not a robot measurement. Photo: <a href="https://commons.wikimedia.org/wiki/File:Speedometer_(23332656190).jpg">freestocks.org, Olsztyn, Poland</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized preview.</figcaption></figure>
```
```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/cap-sensitivity.svg" alt="2 m: increasing the cap makes no difference" loading="lazy"></figure>
```
```{raw} html
<iframe class="m51-frame" title="Compare two speed caps for the same distance" src="../_static/interactive/module-5.1/cap-calculator.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

At longer distances where the cap is reached, braking distance $v^2/(2a)$ grows quadratically; at the same braking authority, .30 vs .25 raises nominal stopping distance by $(.30/.25)^2=1.44$ (44%). Source-reported −0.25 pt from V_MAX=.30 is an empirical observation; these equations explain a plausible trade-off, not a proven causal breakdown. Real pulse excursions depend on direction, controller and disturbance timing.

```{raw} html
<div class="hb-card"><div class="hb-title">At reached speed, stopping distance grows quadratically</div><div class="m12-barlabel"><span>0.25 m/s</span><b>2.056 m</b></div><div class="m12-track"><div style="background:#2563eb;width:68.53%"></div></div><div class="m12-barlabel"><span>0.30 m/s</span><b>2.961 m</b></div><div class="m12-track"><div style="background:#d97706;width:98.68%"></div></div><p class="hb-caption">Symmetric a = 0.0152 m/s². Ratio 1.44× when speed is reached.</p></div>
```

## 17. Reproduce the E3 notebook estimates

For the baseline refit $a=.010, v=.20, \alpha=.18, W=.4363$, settle 3 s. Calculate translation and rotation independently, converting degrees to radians; add the two and settle.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/cp12-path.svg" alt="E3 goal leg: 6.39 m plus 179° rotation" loading="lazy"></figure>
```

| Destination | Distance | Turn | Translation (s) | Rotation (s) | Total +3 (s) | Source logged |
|---|---:|---:|---:|---:|---:|---:|
| CP1 | 1.67 m | 104° | 25.846 | 6.584 | 35.430 | 35.4 |
| CP5 | 2.57 m | 75° | 32.062 | 5.424 | 40.487 | 40.5 |
| CP12 goal | 6.39 m | 179° | 51.950 | 9.584 | 64.534 | 64.6 |

```{raw} html
<div class="hb-card"><div class="hb-title">Reconstructed times vs rounded notebook estimates (s)</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">CP</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Push</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Turn</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">+ settle total</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Logged</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">1</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">25.846</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">6.584</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">35.430</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">35.4</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">5</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">32.062</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5.424</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">40.487</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">40.5</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">12</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">51.950</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">9.584</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">64.534</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">64.6</td></tr></tbody></table></div><p class="hb-caption">Baseline refit + 3 s settle.</p></div>
```

CP12 translation: $6.39/.20+.20/.010=31.95+20=51.95$ s. Rotation: $179\pi/180=3.124139$ rad, above $W^2/\alpha\approx1.05754$ rad, so $3.124139/.4363+.4363/.18=9.584419$ s. Total 64.534419. Difference from 64.6 is 0.0656 s, consistent with the precision of inputs but not exact proof of reproduction from full logs.

```{raw} html
<iframe class="m51-frame" title="Reconstruct baseline checkpoint estimates" src="../_static/interactive/module-5.1/notebook-calculator.html" height="1550" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 18. The reported 17-second saving

A source-reported v2.0 leg is 3 m with 167° rotation, duration 29.7 s including 1.6 s settle. The baseline model predicts translation 34.641, rotation 9.104, settle 3, total 46.745 s (the notes say about 48 s).

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/saving-schedules.svg" alt="3 m + 167° model comparison" loading="lazy"></figure>
```

Assume fan translation determines the total and its peak does not hit the cap. Then $T_p=29.7-1.6=28.1$ s; $a=4(3)/28.1^2=.0151974$ m/s², peak $2(3)/28.1=.213523$ m/s, less than .25. With effective authority factor .6 and 3.216 kg, implied directional capacity $F=am/.6\approx.08146$ N, near .082. This is an inference conditional on the bottleneck and settle assumptions; the log alone cannot establish which profile dominated.

```{raw} html
<div class="hb-card"><div class="hb-title">Conditional decomposition of 17.045 s saving</div><div class="m12-barlabel"><span>Acceleration</span><b>6.541 s</b></div><div class="m12-track"><div style="background:#2563eb;width:38.37%"></div></div><div class="m12-barlabel"><span>Overlap</span><b>9.104 s</b></div><div class="m12-track"><div style="background:#d97706;width:53.41%"></div></div><div class="m12-barlabel"><span>Settle</span><b>1.400 s</b></div><div class="m12-track"><div style="background:#16a34a;width:8.21%"></div></div><div class="m12-barlabel"><span>Total</span><b>17.045 s</b></div><div class="m12-track"><div style="background:#9ca3af;width:100.00%"></div></div><p class="hb-caption">Model decomposition sums up to rounding.</p></div>
```

| Conditional saving | Time (s) |
|---|---:|
| Translation acceleration change (34.641 → 28.100) | 6.541 |
| Concurrent turn (baseline 9.104 removed from serial sum) | 9.104 |
| Settle reduction (3 → 1.6) | 1.400 |
| Total | 17.045 |

The allocation of savings is a chosen algebraic decomposition, not a controlled experimental attribution. It is exact for the assumed model if rotation fits within the concurrent leg and no other overhead changes. Typical acceleration ratio about 1.52×, not 2×. Nose .03377 and weakest .01325 give 3.38× and 1.32× relative to baseline .010.

```{raw} html
<iframe class="m51-frame" title="Attribute modeled saving under translation-dominant fan hypothesis" src="../_static/interactive/module-5.1/saving-calculator.html" height="1800" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 19. Use the estimate correctly — cost, padding and route reserve

```{raw} html
<div class="hb-card"><div class="hb-title">One model feeds three decisions</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Price legs</span><p>Route matrix</p></div><div class="hb-panel"><span class="hb-badge green">Budget check</span><p>Remaining time</p></div><div class="hb-panel"><span class="hb-badge orange">Timeout</span><p>Local wait policy</p></div></div><p class="hb-caption">Check predictions against actual state and official obligations.</p></div>
```

Three consumers: cost matrix for Held–Karp; live remaining-time estimate; per-leg timeout. Supplied constants are engineering policy, not official rules:

| Constant | Source value | Rationale in notes |
|---|---:|---|
| MotionModel.settle | 3.0 s | Reported dwell |
| STOP_PER_CP_S | 1.6 s | .3 stillness + ~1 hold + .3 reserve |
| FAN_PAD | 1.05 | Reported offline plan comparison |
| GO_HOME_FACTOR | 1.03 | Reported whole missions .95–1.03× |
| GOAL_LEG_FACTOR | 1.15 | Reported baseline goal legs 1.10–1.20× |
| FAN_GOAL_FACTOR | 1.0 | L1 reported 40.1 planned / 40.2 actual |
| GO_HOME_RESERVE_S | 6 s | Source policy after clock change |
| MOVE_TIMEOUT_MIN/MAX | 25 / 100 s | Avoid very small/large local bounds |

```{raw} html
<div class="hb-card"><div class="hb-title">Checkpoint overhead in the supplied fan model</div><div class="m12-steps"><div class="m12-step"><b class="blue">Stillness</b><br><span class="hb-caption">0.3 s</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Hold</b><br><span class="hb-caption">~1.0 s</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Margin</b><br><span class="hb-caption">0.3 s</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Subtotal</b><br><span class="hb-caption">1.6 s</span></div></div><p class="hb-caption">Reported engineering model, not official timing spec.</p></div>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Goal leg model comparison: reported factors</div><div class="m12-barlabel"><span>Baseline factor</span><b>1.15×</b></div><div class="m12-track"><div style="background:#d97706;width:92.00%"></div></div><div class="m12-barlabel"><span>Fan factor</span><b>1.00×</b></div><div class="m12-track"><div style="background:#2563eb;width:80.00%"></div></div><div class="m12-barlabel"><span>L1 actual/plan</span><b>1.0025×</b></div><div class="m12-track"><div style="background:#16a34a;width:80.20%"></div></div><p class="hb-caption">One L1 sample and 1.10–1.20× range do not prove worst-case bounds.</p></div>
```

L1 ratio is 40.2/40.1≈1.00249; one reported run does not prove that a factor of 1.0 provides a safe upper bound. Even 1.15 is within a 1.10–1.20 observed range, not greater than all cases. Validate headroom and official obligations.

The provided go-home model is:

$$
E+p(C+gG)+R\le B,
$$

where elapsed E, candidate cost C, goal cost G, pad p, goal factor g, reserve R, and budget B (example 300 s). Suppose elapsed 220, C=28, G=40, p=1.05, g=1, R=6. Total 297.4, nominal margin 2.6. If g=1.15, total 303.7, not admissible. This is a model bound, not a guarantee; use official clock, constraints, measured progress, uncertainty and required hold/finish obligations. Consistency between planner and live inequalities helps but cannot ensure predicted and actual arrival agree.

```{raw} html
<div class="hb-card"><div class="hb-title">Illustrative remaining-time ledger (limit 300 s)</div><div class="m12-barlabel"><span>Elapsed</span><b>220 s</b></div><div class="m12-track"><div style="background:#2563eb;width:73.33%"></div></div><div class="m12-barlabel"><span>1.05 × candidate (28)</span><b>29.4 s</b></div><div class="m12-track"><div style="background:#d97706;width:9.80%"></div></div><div class="m12-barlabel"><span>1.05 × goal (40)</span><b>42.0 s</b></div><div class="m12-track"><div style="background:#16a34a;width:14.00%"></div></div><div class="m12-barlabel"><span>Reserve</span><b>6.0 s</b></div><div class="m12-track"><div style="background:#9ca3af;width:2.00%"></div></div><div class="m12-barlabel"><span>Total (margin 2.6 s)</span><b>297.4 s</b></div><div class="m12-track"><div style="background:#16a34a;width:99.13%"></div></div><p class="hb-caption">220 + 1.05 × (28 + 40) + 6 = 297.4 s ≤ 300 s.</p></div>
```
```{raw} html
<iframe class="m51-frame" title="Check modeled time remaining before a candidate leg" src="../_static/interactive/module-5.1/reserve-calculator.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 20. E3 goal-leg timeout — a contradiction in the model

The supplied E3 notes describe a 6.39 m, 179° goal leg and the v1.0 60 s timeout. The refitted v1.1 formula predicts 61.534 s flight excluding settle, 64.534 including 3 s. This makes the 60 s cap inconsistent with the **later** model estimate; we have no contemporaneous full v1.0 prediction. Source reports cancellation at 60 s, stable Lv3 at 58.8 s, and roll 8.9° against 10°; the timing/grade interpretation requires the actual logs, remaining conditions and official judge. 1.1° is a small positive nominal margin, not proof of luck or safety.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/timeout-timeline.svg" alt="A 60-second timeout is below the later estimate" loading="lazy"></figure>
```

The revised rule from the notes is:

~~~python
est = MODEL.move_time(nav[0], nav[1], spec.position,
                      spec.target_q, include_settle=False)
timeout = max(25, min(100, 1.5*est + 15))
~~~

For CP12: $1.5(61.534419)+15=107.301629$ s, clamped to 100 s. Multiplication covers proportional model variation; addition covers fixed overhead; the clamp enforces policy bounds. The floor applies below 6.6667 s estimate; the ceiling above 56.6667 s estimate.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/timeout-curve.svg" alt="Timeout policy: clamp(1.5 × estimate + 15, 25, 100)" loading="lazy"></figure>
```
```{raw} html
<iframe class="m51-frame" title="Estimate-driven local timeout policy" src="../_static/interactive/module-5.1/timeout-calculator.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

A local timeout is not permission to exceed remaining mission budget, and cancellation completion can take time. The 100 s upper clamp can itself be shorter than a sufficiently long estimate. Always check that a candidate fits remaining safe mission time, that timeout is consistent with actual operation, and monitor live state and failure conditions.

## 21. From scalar sampling to robot reference

The notes describe how `ref(t)` consumes two scalar profiles to produce six quantities.

```{raw} html
<div class="hb-card"><div class="hb-title">Two scalar profiles become six reference quantities</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Push stream</span><p>s, ṡ, s̈ → world mapping<br>Outputs: p, v, a</p></div><div class="hb-panel"><span class="hb-badge orange">Turn stream</span><p>θ, θ̇, θ̈ → axis mapping<br>Outputs: q, ω, α</p></div></div><p class="hb-caption">Combined into reference (p, v, a, q, ω, α); actual state comes from nav.</p></div>
```

For a world-frame straight-line path with unit direction $\mathbf u$, position $\mathbf p=\mathbf p_0+\mathbf u s$, velocity $\mathbf v=\mathbf u\dot s$, acceleration $\mathbf a=\mathbf u\ddot s$. Example p0=(1,2,0), target=(4,2,0), u=(1,0,0); at s=.919118, p=(1.919118,2,0).

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/world-path.svg" alt="World translation: p = p₀ + u × s" loading="lazy"></figure>
```

The angular scalar samples $(\theta,\dot\theta,\ddot\theta)$ and the cited code right-multiplies the initial orientation by an axis-angle quaternion. Under its stated convention this is a body-relative axis; check actual quaternion conventions, shortest-arc handling and frame contract before reusing it. The scalar angular rate and acceleration multiply the fixed axis. Same scalar math, different geometric mapping.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/rotation-path.svg" alt="Rotation uses the fixed-axis angular scalar" loading="lazy"></figure>
```

The source `s_at(t)` returns sampled path progress. If planned progress leads measured progress by more than LEAD_M, the notes describe pausing the reference. This is feedback limiting, not a guarantee the actual vehicle stops instantly or follows the ideal profile. Monitor actual state and maintain braking authority.

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/lead-limit.svg" alt="Reference progress can lead the measured robot" loading="lazy"></figure>
```

## 22. Practical labs — work before revealing

**Lab A — Branches and infeasible triangle.** For .034 and .25, calculate the switch and profiles for 1 m, exact switch, 3 m and 6.39 m; compare the illegal triangle for 3 m.

```{raw} html
<iframe class="m51-frame" title="Lab A — Both branches" src="../_static/interactive/module-5.1/lab-a.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab B — Reproduce the notebook.** Calculate CP1, CP5 and CP12 with the baseline refit. Calculate the updated timeout without settle.

```{raw} html
<iframe class="m51-frame" title="Lab B — Notebook estimates" src="../_static/interactive/module-5.1/lab-b.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab C — Correct phase boundaries.** Sample 3 m at start, both joins, and end; derive the brake expression.

```{raw} html
<iframe class="m51-frame" title="Lab C — Correct sampler joins" src="../_static/interactive/module-5.1/lab-c.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab D — Conditional saving.** Reconstruct 46.745 and 29.7 s and their difference. Infer acceleration and force only under the stated assumptions.

```{raw} html
<iframe class="m51-frame" title="Lab D — Model saving" src="../_static/interactive/module-5.1/lab-d.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab E — Cap sensitivity.** For 2 m and .0152, compare .25 and .30. Calculate the braking-distance ratio at those reached speeds.

```{raw} html
<iframe class="m51-frame" title="Lab E — Cap sensitivity" src="../_static/interactive/module-5.1/lab-e.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab F — Correct 90° turns.** Use all five acceleration values. Show each unconstrained peak violates .5 rad/s.

```{raw} html
<iframe class="m51-frame" title="Lab F — 90° correction" src="../_static/interactive/module-5.1/lab-f.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab G — Python property tests.** Implement forward and inverse helpers. Check 500 seeded positive parameter sets with a relative/absolute tolerance, endpoints and cap; test the derivative with one-sided differences approaching the same switch. The original instruction comparing times at opposite sides to 1e-9 is not generally true, since they are at different distances: their difference is approximately $2\epsilon d^*/v$. Check convergence and compare against exact switch time or the linear prediction; choose scale-aware tolerances. The independent `tools/motion_labs.py` script contains a reproducible version.

```{raw} html
<iframe class="m51-frame" title="Lab G — Property tests" src="../_static/interactive/module-5.1/lab-g.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 23. Checkpoint quiz

Test your understanding before revealing each answer.

```{raw} html
<iframe class="m51-frame" title="Checkpoint quiz — explain before revealing" src="../_static/interactive/module-5.1/checkpoint-quiz.html" height="1650" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 24. Glossary and next module

| Term | Meaning |
|---|---|
| Motion model | Computationally cheap prediction of leg time |
| Rest-to-rest | Begins and ends with zero speed along the modeled path |
| Bang-coast-bang | Saturated acceleration, optional cruise, saturated braking |
| Switch distance | d*=v²/a, total distance of ramps reaching the cap |
| Scalar sampler | Position, speed and acceleration along path at a given time |
| Forward / inverse | Given acceleration find time / given time find needed acceleration |
| Concurrent vs sequential | Max for feasible simultaneous tasks / sum for serial tasks |
| Lumped calibration | Fit effective model parameter to observed totals |
| Padding | Policy multiplier for prediction uncertainty, not proof of safety |
| Timeout | Local operation deadline with an error/cleanup policy |

**Next — Module 4.2: TSP and Held–Karp.** Now we can price legs, we must choose their order. Eleven checkpoints have $11!=39,916,800$ possible visit orders. The standard subset dynamic program has time complexity $O(n^2 2^n)$; $11^2 2^{11}=247,808$ is a rough scale comparison, not an exact operation count. The ratio of those two figures is about 161.1, but runtime depends on actual states/transitions, endpoints, memory and constraints. What does the notebook remember, and why is the last checkpoint important?

```{raw} html
<figure class="m51-figure"><img src="../_static/images/module-5.1/next-routing.svg" alt="Next: choose the order of checkpoint visits" loading="lazy"></figure>
```
