# Module 4.2 — The Mirror-Judge Philosophy and the Hold

**Lesson 18 · Master track · 2 hours · Part 4: Scoring and the judge**

A robot can be inside a checkpoint when it sends a report, yet receive Lv2. The judge evaluates the robot over a later interval, not simply when the report is sent. Our job is to understand the rubric, account for delay and leave enough margin for actual movement.

```{raw} html
<figure class="m42-figure m42-photo"><img src="../_static/images/module-4.2/photos/int-ball2-nasa-2024.jpg" alt="Actual Int-Ball2 floating in Kibo, 27 February 2024." loading="lazy"><figcaption>Actual Int-Ball2 floating in Kibo, 27 February 2024. Photo: <a href="https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg">NASA Johnson Space Center</a> · Public domain (NASA); resized copy.</figcaption></figure>
```

**Prerequisites:** Modules 1.2 (mission traits), 2.5 (aiming), 3.3 (navigation uncertainty), 3.4 (mixed clocks), 4.1 (three metrics).

**Files to study:** scorer.py, fanmode.py, dry_run.py, test_offline.py. This lesson adapts the supplied Lesson 18 notes, preserved verbatim in reference/original-module-4.2.txt. The repository, current official rules, judge source, courses and raw logs were not included; C1, E5/E7, S5/S6/S8/S9, L1/W12/W13 observations are source-reported. Our offline tools model explicit teaching assumptions, not a validated competition judge.

**Learning goals:** Predict whether a grade survives delayed evaluation; understand offline equivalence testing; compute timing and disturbance margins; distinguish stillness from moving reference; compare reliability and mean scores.

## 1. A grade now is not a grade later

Recall distance to target hover centre, camera centering toward the marker and camera roll. Under the example bands from 4.1, Lv3 requires distance ≤100 mm and each required angle ≤10°.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/instant-vs-hold.svg" alt="Passing now is not enough" loading="lazy"></figure>
```

Imagine you are 90 mm from the desired hover position. A distance-only snapshot passes but leaves just 10 mm. If the observation is old or the robot is still drifting, a later sample can exceed the threshold. This is about **checkpoint reporting**, not automatically the final goal/finish operation. The supplied local goal implementation also validates a hold, with a separate all-checkpoints gate.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/checkpoint-vs-goal.svg" alt="Checkpoint report vs final goal" loading="lazy"></figure>
```

The mirror asks what grade a pose would receive. The mission controller must decide when it is safe to request evaluation. The actual judge alone decides the result. The source describes already-passed reports as locked, so treat accepted reports as committed: do not rely on retries to upgrade them.

## 2. Solve Module 4.1's teaser: predict the last sample

Navigation is 0.1 s old. The reported distance is 90 mm, and the robot moves directly outward at 20 mm/s. The normal local model samples from 0.3 to 1.3 seconds after sending the report.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/stale-pose.svg" alt="A stale observation hides 2 mm of drift" loading="lazy"></figure>
```

**Step A — advance stale navigation to now.**

$$
d_{now}=90+20(0.1)=92\ \text{mm}.
$$

**Step B — predict the last nominal sample.**

$$
d_{last}=92+20(1.3)=118\ \text{mm}.
$$

That exceeds 100 mm but is below 200 mm. If other metrics stay Lv3, the worst grade is Lv2.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/drift-curve.svg" alt="The predicted distance crosses Lv3 before the hold ends" loading="lazy"></figure>
```

Even if the hold ended 1.0 s after reporting, distance would be 112 mm. The source's W12 Normal multiplier example translates a 10-base-point loss at multiplier 1.4728 into 14.728 points. This is conditional on the score formula and finish time.

**Two independent guards:** the supplied _safe distance limit is 50 mm and the slow threshold is strictly below 10 mm/s. Both fail here. At the envelope of 50 mm and 10 mm/s, the drift-only bound is 50 + 10(0.1+1.3) = 64 mm, leaving 36 mm. At 9 mm/s the exact value is 62.6 mm, not 64 mm.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/two-guards.svg" alt="Two independent reasons to wait" loading="lazy"></figure>
```
```{raw} html
<iframe class="m42-frame" title="Predict the last-sample distance" src="../_static/interactive/module-4.2/drift-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 3. Three questions, three analogies

| Question | Responsibility | Meaning |
|---|---|---|
| What will be graded? | scorer.evaluate | Metrics and bands. |
| When? | Judge timing and hold model | Sample interval and answer time. |
| Where will the robot be then? | Mission controller and prediction | Margins, tracking and disturbances. |

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/three-questions.svg" alt="Before requesting a grade" loading="lazy"></figure>
```

**The lawyer.** Rehearse an argument using the same publicly available evidence and rules as the court. Rehearsal does not control the court's decision. The scorer is the rehearsal; offline comparison checks whether the local evaluator and permitted judge implementation agree.

**The finish line.** A runner's crossing is evaluated from evidence, not declaration. Kibo differs: instead of a single decisive crossing, the grade is the worst sampled pose over an interval.

```{raw} html
<figure class="m42-figure m42-photo"><img src="../_static/images/module-4.2/photos/race-finish.jpg" alt="Alonzo Babers crossing the 1984 Olympic 400 m finish line, 9 August 1984. Analogy for evidence-based judging, not an actual hold." loading="lazy"><figcaption>Alonzo Babers crossing the 1984 Olympic 400 m finish line, 9 August 1984. Analogy for evidence-based judging, not an actual hold. Photo: <a href="https://commons.wikimedia.org/wiki/File:Alonzo_Babers_finish.JPEG">Don Sutherland, U.S. Air Force</a> · Public domain (U.S. federal government); resized preview.</figcaption></figure>
```

**The camera.** Imagine requiring every frame in a burst of photos to satisfy a condition. One bad frame ruins the requirement. The hold evaluates geometry rather than image sharpness; this analogy explains why one good pose is insufficient.

```{raw} html
<figure class="m42-figure m42-photo"><img src="../_static/images/module-4.2/photos/photographer.jpg" alt="A photographer framing a shot. Burst-photography analogy; not KiboRPC footage." loading="lazy"><figcaption>A photographer framing a shot. Burst-photography analogy; not KiboRPC footage. Photo: <a href="https://commons.wikimedia.org/wiki/File:Photographer_focusing_camera_(Unsplash).jpg">Joseph Chan</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized preview.</figcaption></figure>
```
```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/burst-frames.svg" alt="Every sampled frame must pass" loading="lazy"></figure>
```

**The surveyor.** If a mark must be within 100 mm, don't aim at 99 mm. Instruments have uncertainty and environmental disturbances. A 50 mm report bound sets aside geometric room for such errors. It is a maximum acceptance bound, not the desired arrival error.

```{raw} html
<figure class="m42-figure m42-photo"><img src="../_static/images/module-4.2/photos/surveyor.jpg" alt="Surveyors using a total station and target on a street in Kolkata, India, 13 May 2020. Analogy for tolerance and repeated measurements." loading="lazy"><figcaption>Surveyors using a total station and target on a street in Kolkata, India, 13 May 2020. Analogy for tolerance and repeated measurements. Photo: <a href="https://commons.wikimedia.org/wiki/File:Surveying_with_total_station_01.jpg">Indrajit Das</a> · CC BY-SA 4.0 <a href="https://creativecommons.org/licenses/by-sa/4.0/">license</a>; resized preview, image remains CC BY-SA 4.0.</figcaption></figure>
```
```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/margin-envelope.svg" alt="A bound is not an aiming target" loading="lazy"></figure>
```

## 4. Mirror only the pose grade, not the whole mission

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/mirror-contract.svg" alt="Separate the pose grade from the mission" loading="lazy"></figure>
```

Let $p$ be reported robot centre, $c$ desired hover centre, $m$ marker, $q$ reported attitude, $q^*$ target attitude, and $\hat v=(m-p)/\lVert m-p\rVert$.

$$
d=\lVert p-c\rVert,
\qquad \theta_c=\angle(\operatorname{forward}(q),\hat v)
$$

$$
\theta_r=|\operatorname{wrap}(\operatorname{twist}(q,\hat v)-\operatorname{twist}(q^*,\hat v))|.
$$

Classify a value using the first ordered threshold containing it, otherwise 0. Combine all required grades by minimum. E.g. 80 mm, 12° centering, 4° roll gives (3,2,3), thus Lv2 under example bands.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/metric-minimum.svg" alt="One weak metric determines the final level" loading="lazy"></figure>
```
```{raw} html
<iframe class="m42-frame" title="Compare pose grade with a stricter report guard" src="../_static/interactive/module-4.2/grade-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Module 4.1 covers band parsing, normalized quaternions and degenerate sightlines. A production mirror must match real schema, frame/axis conventions and required metric participation. Missing required data is not a perfect angle.

Hold, asynchronous lock, mission state, goal validation and score clock are **not** part of scorer.evaluate. The source describes scorer.py as 85 lines; that is an implementation observation, not a requirement.

## 5. Test the mirror against the real referee offline

When you have permitted access to actual judge source for offline testing, compare both evaluators on identical immutable inputs. Testing a scorer only against its own formula cannot establish agreement with an external implementation. Do not execute untrusted Python or instantiate a live judge during this lab.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/paired-evaluation.svg" alt="Same authorized fixtures, two independent evaluators" loading="lazy"></figure>
```

ROS-dependent files may import modules/messages even when their math is independent of ROS. The source's load_referee_class uses four tricks:

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/four-stubs.svg" alt="Load definitions without bringing up ROS" loading="lazy"></figure>
```

1. Module stubs satisfy imports of rospy, tf, and the needed message/service packages. Parent/submodule attributes may also need to exist.
2. Message class stubs satisfy imports like from geometry_msgs.msg import Pose; empty classes suffice only for unused definitions.
3. A duck-typed clock mimics rospy.Time.now().to_sec() for deterministic isolated evaluation, not live timing.
4. runpy.run_path(path, run_name="judge_under_test") runs definitions without setting __name__ to "__main__". A conventional guarded main block is skipped, but all other top-level statements still run.

Abridged source approach (not a complete list of message bindings):

~~~python
import runpy, sys, types
for name in ("rospy", "tf", "requests", "geometry_msgs",
             "geometry_msgs.msg", "std_msgs", "std_msgs.msg",
             "ib2_msgs", "ib2_msgs.msg", "krpc_msgs", "krpc_msgs.srv"):
    sys.modules.setdefault(name, types.ModuleType(name))
for mod, attrs in (("geometry_msgs.msg", ["Pose"]),
                   ("ib2_msgs.msg", ["Navigation"])):
    for a in attrs:
        setattr(sys.modules[mod], a, type(a, (), {}))
class _T:
    @staticmethod
    def now():
        o = _T()
        o.to_sec = lambda: 0.0
        return o
sys.modules["rospy"].Time = _T
ns = runpy.run_path(JUDGE, run_name="judge_under_test")
Referee = ns["Referee"]
~~~

This requires a trusted local JUDGE path and the actual version's remaining bindings. Use an isolated subprocess: setdefault does not replace existing modules and mutating existing modules may contaminate a long-running process. Never deploy test stubs into a mission.

## 6. Bypass initialization and inject test data

The source notes that ordinary initialization would create a ROS node. Instead, the test allocates an object without calling its initializer.

~~~python
r = object.__new__(Referee)
r.cheat_data = cheat
r.sim_mode = "regular"
r._checkpoint_rules, r._checkpoint_defaults = r.load_checkpoint_rules()
r.ib2_pose = pose
ok, reason, detail = r.evaluate_checkpoint_navigation(cp_id)
~~~

The field name cheat_data is part of the reported offline fixture excerpt, not authorization to read hidden state in a mission. Only use permitted offline test fixtures. Skipping initialization means every attribute the selected method needs must be established explicitly.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/constructor-bypass.svg" alt="Allocate the test object without starting ROS" loading="lazy"></figure>
```

The included tools/hold_labs.py creates a tiny synthetic ROS-dependent file in a fresh subprocess. Its constructor and guarded main block deliberately raise. It uses synthetic message types and clock, and demonstrates these techniques without downloading, executing or contacting the official referee.

## 7. Two assertions: discrete AND continuous

The source reports:

~~~python
assert mismatched == 0
assert worst < 1e-6
~~~

Zero mismatches checks discrete verdicts. The second checks continuous metric agreement below $10^{-6}$ in each metric's stated unit (metres or degrees). Do not sum mixed-unit errors and call them a physical distance. 0.071 m and 0.099 m are both Lv3 for distance but differ by 28 mm. A same-band assertion alone cannot catch the defect.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/same-band-different-number.svg" alt="Same grade does not prove identical mathematics" loading="lazy"></figure>
```
```{raw} html
<iframe class="m42-frame" title="Same level is not the same number" src="../_static/interactive/module-4.2/equivalence-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Passing finite randomized tests provides evidence for the tested cases, not a proof for every possible input. Add exact-boundary, near-boundary, malformed schema, missing required angle, quaternion sign and near-singular cases.

## 8. Build test populations deliberately

The source draws independent position offsets uniformly from −0.35 to +0.35 m on each Cartesian axis. The cube side is 0.7 m; maximum norm is $\sqrt 3(0.35)=0.606218$ m. About 20% of attitudes are random normalized Gaussian quaternions; 80% are small rotations (reported 45° scale) left-multiplied onto target q. Under the convention of earlier modules, left multiplication applies a world-frame perturbation; verify the actual helper.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/pose-populations.svg" alt="Exercise both nearby and wild attitudes" loading="lazy"></figure>
```

For sphere radius $r\le 0.35$ inside the cube:

$$
P(\lVert\delta p\rVert\le r)=\frac{4\pi r^3/3}{0.7^3}.
$$

At 0.10 m: 1.2212%. At 0.30 m: 32.9730%. Thus 67.027% lie outside the outer distance band. The 1.22% is distance-only, not final Lv3 after angular criteria.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/cube-spheres.svg" alt="Uniform offsets in a 0.7 m cube" loading="lazy"></figure>
```
```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/coverage-bars.svg" alt="Distance-only coverage of the random offset test" loading="lazy"></figure>
```
```{raw} html
<iframe class="m42-frame" title="Compute random-test volume and pose count" src="../_static/interactive/module-4.2/population-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The reported suite has 12 courses: three sets of 6, 8, 10, 12 checkpoints, giving 108 checkpoints; 60 poses each gives **6,480**, not 43,000. The notes report zero mismatches and max metric difference < $10^{-6}$. Reproduction needs the actual courses and judge. The expected count inside the small sphere is about 79, not necessarily the realized count.

test_aim_fix is complementary: it selects distance-valid poses and asserts re-aiming achieves Lv3 with reported angular residual < $10^{-4}$ degrees. Aiming does not fix translation, visibility or tracking. Test both the whole verdict space and reporting regime.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/two-test-regimes.svg" alt="Broad equivalence and targeted aiming" loading="lazy"></figure>
```

## 9. Formal hold: when sampling happens and when verdict arrives

Let $t_r$ be report time, $\ell_0$ start lag, $H$ hold duration and $\ell_1$ reply lag. With instantaneous level $L(t)$, the continuous idealization is

$$
L_{hold}=\min_{t\in[t_r+\ell_0,t_r+\ell_0+H]}L(t).
$$

A discrete sampler takes the minimum over its sampled timestamps, not necessarily every continuous instant. Nominal answer time is $t_r+\ell_0+H+\ell_1$.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/hold-timeline.svg" alt="Normal report: lag, sample interval, reply" loading="lazy"></figure>
```

The supplied dry_run.start_eval uses JLAG=[0.3,2.7,0.2] and H=1 s:

~~~python
lag0 = JLAG[0] + (JLAG[1] if first_report else 0.0)
self.eval = dict(end=t + lag0 + hold_s,
                 nxt=t + lag0,
                 worst=3, finish=finish,
                 fire=t + lag0 + hold_s + lag1)
~~~

| Report | Sampling starts | Sampling ends | Reply |
|---|---:|---:|---:|
| Normal | +0.3 s | +1.3 s | +1.5 s |
| First | +3.0 s | +4.0 s | +4.2 s |

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/first-window.svg" alt="First-report delay shifts the sampling window" loading="lazy"></figure>
```

The actual sampling **duration** remains 1 s in both cases. The decision-to-end exposure is 4.0/1.3 ≈ 3.08 times as long for the first report, not 4× the normal exposure (4× compares to a one-second baseline). The model shifts sampling itself, not just the answer. Verify actual timing on the authorized local and official systems.

```{raw} html
<iframe class="m42-frame" title="Nominal hold and response timing" src="../_static/interactive/module-4.2/timeline-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 10. The sampler keeps the worst observation

The source's _judge_tick excerpt:

~~~python
if self.t >= ev["nxt"]:
    ev["nxt"] = self.t + 1.0 / 30.0
    _e = scorer.evaluate(self.last_nav[0], self.last_nav[1], ev["spec"])
    ev["worst"] = min(ev["worst"], _e["level"])
    ev["md"] = max(ev.get("md", 0.0), _e["distance"])
    ev["ma"] = max(ev.get("ma", 0.0), _e["centering_deg"] or 0.0,
                   _e["roll_deg"] or 0.0)
if self.t >= ev["end"]:
    ev["nxt"] = 1e18
    if self.t >= ev["fire"]:
        ev["finish"](ev["worst"])
~~~

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/sample-reducer.svg" alt="What happens on each judge tick" loading="lazy"></figure>
```

Five sample levels: [3,3,2,3,3]. Running minimum: [3,3,2,2,2]. Worst distance and worst angle can occur at different samples. HOLDS maxima are diagnostics, not necessarily one worst pose or a guarantee about unsampled times.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/worst-sample.svg" alt="A later perfect sample cannot undo an earlier demotion" loading="lazy"></figure>
```

At 30 Hz for 1 s there are about 30 intervals; a teaching sampler including both endpoints has 31 samples. The actual code uses self.t + 1/30, so jitter, endpoint ordering, stale nav and mixed clocks change the observed count. The source reports 22–27 web samples and attributes this to mixed clocks; confirm with actual timestamps.

```{raw} html
<iframe class="m42-frame" title="Sample a scalar drifting pose and optional delayed pulse" src="../_static/interactive/module-4.2/hold-sampler.html" height="1600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 11. Margin ledger: every millimetre matters

At the report guard, reported offset is 50 mm. Age 0.1 s, normal last sample 1.3 s and speed envelope 10 mm/s give 14 mm drift. Assume all displacements align outward.

$$
d_{bound}=d_0+v_{max}(a+\ell_0+H)+\Delta d_{pulse}.
$$

The pulse model has mass 3.216 kg, force 0.14 N, weakest-direction capacity 0.071 N. At 95% opposition, available force is 0.06745 N. Assume constant acceleration for the full 1.4 s combined window and initially no extra pulse velocity:

$$
a_{fought}=\frac{0.14-0.06745}{3.216}=0.02256\ \mathrm{m/s^2}
$$

$$
\Delta d_{fought}=\tfrac12(0.02256)(1.4)^2=0.02211\ \mathrm m.
$$

Unfought acceleration is 0.14/3.216=0.04353 m/s²; excursion 0.04266 m.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/pulse-forces.svg" alt="Disturbance plus available opposing force" loading="lazy"></figure>
```
```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/margin-ledger.svg" alt="Fought fits; unfought exceeds the position budget" loading="lazy"></figure>
```

| Term | Fought | Unfought |
|---|---:|---:|
| Reported offset | 50 mm | 50 mm |
| Nav age drift | 1 mm | 1 mm |
| Report-to-end drift | 13 mm | 13 mm |
| Pulse excursion | 22.11 mm | 42.66 mm |
| Total | **86.11 mm** | **106.66 mm** |
| Headroom | **13.89 mm** | **−6.66 mm** |

The rounded results are 86/107 mm. Fought fits; unfought breaches. This is a **conditional aligned scalar model**, not a robust guarantee: actual 3D direction, response, actuator availability, sensor age/noise and velocity persisting after a pulse may change it. Opposing capacity is not proof of instant perfect cancellation.

```{raw} html
<iframe class="m42-frame" title="Compare fought and unfought displacement budgets" src="../_static/interactive/module-4.2/ledger-calculator.html" height="1600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The source reports typical 2–5 mm arrivals in L1/W12. At 3 mm the initial spare margin is 97 mm, not the 50 mm left by the guard envelope. Never deliberately target the acceptance bound.

## 12. Angular budget and stillness

With SAFE_ANG_DEG=6, angular speed envelope 0.02 rad/s and exposure 1.4 s:

$$
0.02\frac{180}{\pi}=1.14592\ \text{deg/s},\qquad
6+1.14592(1.4)=7.60428^\circ.
$$

Spare margin ≈2.396°. This simplified orientation ledger does not exactly bound centering as translation changes the sightline. Check both angular metrics.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/angular-ledger.svg" alt="Simple angular ledger: 7.60° &lt; 10°" loading="lazy"></figure>
```
```{raw} html
<iframe class="m42-frame" title="Compute a simplified angular drift budget" src="../_static/interactive/module-4.2/angular-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

| Path | Measurement | Source-reported noise scale | Threshold | Ratio |
|---|---|---:|---:|---:|
| Fan | Bias-subtracted velocity norm | 1.5 mm/s | 10 mm/s | 6.67× |
| Fan | Angular velocity norm | 0.015°/s | 1.146°/s | 76.4× |
| JAXA | Pose difference over 0.5 s | 2.40 mm/s | 30 mm/s | 12.5× |

Threshold/noise ratios are not probability guarantees. A momentary low speed could be a zero crossing rather than settlement. STILL_S=.3 requires all predicates to persist; it is a **pre-report dwell**, not the one-second post-report judge hold. The docstring mentions HOLD_S but the shown settle block uses STILL_S; verify current logic.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/stillness-reset.svg" alt="A broken predicate resets the dwell timer" loading="lazy"></figure>
```

In source-reported S6, recovery left angular velocity, roll changed 14° during the hold and goal received Lv2. Adding angular-speed check helps prevent that mechanism. Stationary translation does not imply stationary attitude.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/spin-risk.svg" alt="Translation may be still while attitude drifts" loading="lazy"></figure>
```
```{raw} html
<iframe class="m42-frame" title="Check settled-report predicates" src="../_static/interactive/module-4.2/stillness-calculator.html" height="1350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 13. Read the controller code: all predicates must agree

Source _safe:

~~~python
return (ev['level'] == 3 and ev['distance'] <= SAFE_DIST_M
        and (ev['centering_deg'] or 0.0) <= SAFE_ANG_DEG
        and (ev['roll_deg'] or 0.0) <= SAFE_ANG_DEG)
~~~

None angular values become zero. Only legitimately absent optional metrics may be handled that way; invalid required angles must not become perfect.

The settle block, abridged:

~~~python
if tau >= self.leg.duration - 0.5 and tau_rot >= self.leg.duration - 0.5:
    ev = scorer.evaluate(nav[0], nav[2], spec)
    slow = (sqrt(sum((nav[1][k] - vb[k])**2 for k in range(3))) < SLOW_MPS
            and g.v_norm(nav[3]) < SLOW_RADPS)
    if self._safe(ev) and slow and self.pending is None:
        still_since = still_since if still_since is not None else now
        if now - still_since >= STILL_S:
            ...  # send through supported report interface
    else:
        still_since = None
~~~

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/report-gate.svg" alt="Source report gate is a conjunction" loading="lazy"></figure>
```

Translation/rotation progress, grade/margins, both slow checks, no pending request, and dwell must agree. The displayed reset is inside the outer progress block; verify handling of progress becoming false or stale samples too. A robust implementation requires consistent fresh navigation, usable required metrics and monotone elapsed time.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/pending-state.svg" alt="One request awaiting evaluation" loading="lazy"></figure>
```

A report is asynchronous; preserve pending state and correlate its verdict to the correct checkpoint.

## 14. Judge guards and goal gate are separate

Source dry_run.judge_report:

~~~python
if self.mission_start is None:
    return False, "mission not started"
if self.mission_finish is not None:
    return False, "mission already finished"
if cp_id in self.reports:
    return False, "checkpoint already passed: %d"
if spec is None:
    return False, "unknown checkpoint_id"
return None, spec
~~~

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/judge-guards.svg" alt="Pre-evaluation request checks" loading="lazy"></figure>
```

None, spec is described as accepted for asynchronous holding, not success. The source retry logic matches strings including 'already' and 'not started'. Do not blindly retry duplicate/finished requests; a not-started result may become resolvable after correct startup depending on protocol. Unknown IDs require verification.

Final goal gate from the source:

~~~python
missing = [c["checkpoint_id"] for c in WORLD.payload["checkpoints"]
           if c["checkpoint_id"] not in WORLD.reports]
if level <= 0:
    goal = (False, "checkpoint left outermost margin")
elif missing:
    goal = (False, "checkpoints not passed: ...")
else:
    goal = (True, "checkpoint validated")
~~~

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/goal-gate.svg" alt="Goal acceptance has two prerequisites" loading="lazy"></figure>
```

Presence in reports is not the same as Lv3. Goal acceptance, all-perfect bonus, goal grade and score are distinct. A Lv2 checkpoint does not automatically prevent goal validation. Check actual bonus rules before costing a demotion.

## 15. Overlap controls the reference, not the robot

To move while a verdict is pending, the source describes this gate:

~~~python
def _overlap_ok(self, spec, tp, tr):
    p = self.leg.ref(tp)[0]
    q = self.leg.ref(tr)[3]
    ev = scorer.evaluate(p, q, spec)
    return (ev['level'] == 3 and ev['distance'] <= OVERLAP_DIST_M
            and cen <= OVERLAP_ANG_DEG and roll <= OVERLAP_ANG_DEG)
~~~

Here cen and roll stand for values obtained from the evaluation in the abbreviated excerpt. The gate tests a desired trajectory, not nav. With 50 mm / 6° overlap limits, the reference may consume the entire ordinary report bound.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/reference-actual.svg" alt="The reference can be safe while the robot is not" loading="lazy"></figure>
```
```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/overlap-budget.svg" alt="Overlap uses the same initial reference envelope" loading="lazy"></figure>
```

Actual distance can be bounded by reference norm + tracking error norm if these are credible bounds in the same frame. Example: 50 mm + 57 mm directly outward =107 mm. Opposite directions differ. Never substitute a permitted reference for actual nav.

```{raw} html
<iframe class="m42-frame" title="Reference vs actual in one signed axis" src="../_static/interactive/module-4.2/overlap-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

First-report decision-to-end is longer. At 50 mm, 10 mm/s and no pulse: 50+10(.1+4)=91 mm. Just 9 mm spare, versus 36 mm normal. The source-reported choice OVERLAP_FIRST=False keeps the reference near the checkpoint until first evaluation is returned rather than advancing it.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/first-margin.svg" alt="Longer first-report exposure consumes margin" loading="lazy"></figure>
```
```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/park-vs-overlap.svg" alt="Two policies while evaluation is pending" loading="lazy"></figure>
```

## 16. Moving through the zone (S8): derive the geometry

The source reports ZONE_PRE_M=.13, GATE_DIST_M=.085, ZONE_POST_M=.08, PASS_V=.08 m/s. A constant-speed straight centerline path through the hover centre from −.085 m gives

$$
x(t)=-0.085+0.08t.
$$

Under the example Lv3 sphere, the centerline slice is [−.10,+.10]. At nominal last sample:

$$
x(1.3)=-0.085+0.08(1.3)=+0.019\ \text{m}.
$$

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/fly-through.svg" alt="Moving through the centreline at 80 mm/s" loading="lazy"></figure>
```

Actual nominal sampling starts at .3 s, where x=−.061 m. For this linear path, max absolute offset during [0.3,1.3] is 61 mm. The 85 mm report position is outside the window. S8's logged worst pass 63–65 mm is close to 61 mm, not an exact prediction or guarantee.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/fly-through-plot.svg" alt="Nominal signed path during the normal hold" loading="lazy"></figure>
```

Available travel from report point to forward boundary is .085+.10=.185 m. Time to edge at .08 m/s is 2.3125 s. No-spare-margin speed ceiling for nominal 1.3 s report-to-end horizon:

$$
v_{max}=\frac{0.185}{1.3}=0.1423077\ \text{m/s}.
$$

Ratio to .08 is 1.779, not a robust safety factor. If ZONE_POST_M=.08 is a stricter endpoint constraint, use it instead. Under first-report timing the same speed ends at +.235 m, outside Lv3. The prototype uses a different movement policy; it must satisfy actual competition rules including any stillness requirements. Do not avoid required evaluation conditions.

Lateral offset $b$ reduces sphere half-width along the path to $h=\sqrt{R^2-b^2}$ if $|b|\le R$. Reserve spatial tracking margin, time reserve, and angular allowance as well. With 0.2 s extra time, nominal centerline ceiling becomes .185/1.5=.1233 m/s; the actual HOLD_MARGIN_S value was not supplied.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/chord-geometry.svg" alt="Lateral displacement shortens the valid path" loading="lazy"></figure>
```
```{raw} html
<iframe class="m42-frame" title="Straight-line path inside a scoring sphere" src="../_static/interactive/module-4.2/flythrough-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 17. Fairness: what belongs on the mission side?

```{raw} html
<figure class="m42-figure m42-photo"><img src="../_static/images/module-4.2/photos/kibo-pm-interior.jpg" alt="Real Kibo pressurized module interior, 7 June 2008. Environment context, not course geometry." loading="lazy"><figcaption>Real Kibo pressurized module interior, 7 June 2008. Environment context, not course geometry. Photo: <a href="https://commons.wikimedia.org/wiki/File:Kibo_PM_interior.jpg">NASA S124-E-07017</a> · Public domain (NASA); cropped preview as published.</figcaption></figure>
```
```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/data-boundary.svg" alt="Mission inputs must be authorized" loading="lazy"></figure>
```

The notes distinguish allowed navigation, course JSON and connection bookkeeping from hidden simulator truth and private disturbances. The local scorer uses allowed inputs. C1 is a source-reported observation about a particular Illegal flag in a test configuration; **not proof of all possible enforcement or permission**. Absence of a flag never authorizes hidden-state access. Follow current official rules and approved APIs. Offline permitted judge tests use synthetic fixtures independently of the live mission. Do not query hidden state, private diagnostics, or report fictitious checkpoints.

## 18. Case study S5/S9: faster is not automatically better

The supplied notes describe overlap in v2.3 and first-report overlap in v2.4. The first hold samples 3–4 s after report; the advancing reference can sit at the 50 mm bound, leaving less margin for disturbance. Source-reported hard-stop (without pulses) worst was 72 mm / 8.2°, smooth ramp 27 mm / 5.8°. These are specific maxima, not universal bounds. Adopted setting reportedly disabled overlap during first pending evaluation.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/stop-vs-ramp.svg" alt="Reported worst distance with no pulses" loading="lazy"></figure>
```

Later S9 reports +0.24 point mean for first-overlap, 198/200 perfect versus 199/200 with hold. Point estimates of imperfect-run risk: 1% vs 0.5%. One extra failure in a 200-run trial does not determine true probabilities exactly.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/perfect-run-rates.svg" alt="Reported S9 perfect-run counts (200 each)" loading="lazy"></figure>
```

If a failure costs 10 checkpoint base points AND 30 base all-perfect bonus points, at multiplier ≈1.47 the conditional cost is 40×1.47=58.8≈59 points. Extra expected cost is (.010−.005)×59=.295 points/run. **If +.24 is gross benefit before incremental failure cost**, net benefit = .24−.295=−.055 points/run (the source's illustrative arithmetic).

**Avoid double-counting.** If +.24 was the observed mean already including failures, as S9 wording suggests, subtracting the penalty again is invalid. The observed mean advantage remains +.24; rejection follows the reliability constraint, not established inferiority on expectation. Check whether the mean was conditional, actual bonus rules and paired seeds.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/risk-arithmetic.svg" alt="A cost example is not automatically a net mean" loading="lazy"></figure>
```
```{raw} html
<iframe class="m42-frame" title="Distinguish gross benefit from observed mean" src="../_static/interactive/module-4.2/risk-calculator.html" height="1500" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

With ten independent runs at constant per-run risk $p$:

$$
P(\ge1\ \text{failure})=1-(1-p)^{10}.
$$

At .005: 4.889%; at .010: 9.562%. A single 59-point loss reduces the ten-run average by 5.9. Independence is illustrative; shared conditions may correlate outcomes.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/round-risk.svg" alt="Probability of ≥1 failure in 10 independent runs" loading="lazy"></figure>
```

The source's acceptance rule combines improvement in mean, no additional imperfect runs or hand-backs, and worst-pose margins. A mean-only rule misses the reliability constraint. Reported W13 v5.0 MPC result 203.51 pt is an isolated score, not proof of this policy.

Residual first-hold risk is source-reported ~1/200. A separate pulse-aware hold reportedly cost 1.5 pt/run to prevent 0.1 pt/run of loss. The 0.005×59 example gives .295, so do not identify these two loss models without the original event distribution. Reliability and rule compliance remain primary.

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/acceptance-rule.svg" alt="Accept mean improvement only with reliability" loading="lazy"></figure>
```

## 19. Six practical labs — attempt before revealing

Run the independent Python teaching script from the extracted root, using only standard library:

~~~bash
python tools/hold_labs.py
~~~

It validates arithmetic, ideal discrete sampling, an isolated synthetic ROS fixture and seeded checks. No simulator or judge connection.

**Lab A — The pose that betrays you.** Use 90 mm, zero angles. Compare _safe, advance 30 mm, predict 20 mm/s drift and recalculate at 50 mm, 9 mm/s.

```{raw} html
<iframe class="m42-frame" title="Lab A — Grade versus guard" src="../_static/interactive/module-4.2/lab-a.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab B — Window arithmetic.** Derive normal/first sampling windows, replies, intervals and endpoint-inclusive ideal sample count.

```{raw} html
<iframe class="m42-frame" title="Lab B — Nominal sampling windows" src="../_static/interactive/module-4.2/lab-b.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab C — Ledger.** Rebuild fought/unfought weakest direction results, then nose capacity .181 N at 95% opposition. Explain why the ideal model does not prove real safety.

```{raw} html
<iframe class="m42-frame" title="Lab C — Pulse margins" src="../_static/interactive/module-4.2/lab-c.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab D — Offline equivalence.** Use the local fixture to verify all four loading tricks and constructor bypass. Calculate 6,480 and sphere probabilities. Explain why targeted edge tests matter.

```{raw} html
<iframe class="m42-frame" title="Lab D — Offline fixture and sampling coverage" src="../_static/interactive/module-4.2/lab-d.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab E — Sample the hold.** Static 30 mm; drifting from 90 mm observation, age .1 s and .02 m/s; then 50 mm, age .1 s, drift .01 m/s and a fought pulse starting t=.5 s, lasting through t=1.3 s. Compare against full-window ledger.

```{raw} html
<iframe class="m42-frame" title="Lab E — Hold simulator" src="../_static/interactive/module-4.2/lab-e.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab F — Moving geometry.** Find travel, ending offset, available travel, time to edge and speed ceiling; compare with S8. Recalculate for 60 mm lateral offset and .2 s reserve.

```{raw} html
<iframe class="m42-frame" title="Lab F — Fly-through geometry" src="../_static/interactive/module-4.2/lab-f.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 20. Checkpoint quiz

Answer before revealing; calculations are examples, not official mission verification.

```{raw} html
<iframe class="m42-frame" title="Checkpoint quiz — explain before revealing" src="../_static/interactive/module-4.2/checkpoint-quiz.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 21. Running glossary

| Term | Simple meaning |
|---|---|
| Mirror judge | Local mathematical model of pose evaluation. |
| Hold window | Interval the evaluator samples. |
| Report lag | Time from report until start of evaluation. |
| Reply lag | Time from sample end until verdict delivery. |
| Margin ledger | Initial error plus credible motion/uncertainty bounds. |
| Stillness dwell | Pre-report interval of continuously satisfied predicates. |
| Pending verdict | Accepted request awaiting final answer. |
| Reference | Desired pose, possibly different from actual navigation. |
| HOLDS | Source-reported worst sampled distance/angle diagnostics. |
| Equivalence test | Compare actual and mirror evaluators on identical permitted fixtures. |
| Fly-through | Planned moving trajectory satisfying evaluation constraints. |
| Acceptance rule | Joint score, reliability and margin requirements. |

## 22. Bridge to Module 4.3 — judge link race and startup

```{raw} html
<figure class="m42-figure"><img src="../_static/images/module-4.2/next-link.svg" alt="Registration alone is not application readiness" loading="lazy"></figure>
```

The W1 Very hard teaser: judge reportedly registered 2.4 s before start, but the gate confirmed connection 1.8 s after start. This is a 4.2 s interval. Registration does not necessarily prove a transport connection or application readiness. Next we distinguish discovery, transport and mission state: how can a registered node still fail to receive/process the first correctly timed request?
