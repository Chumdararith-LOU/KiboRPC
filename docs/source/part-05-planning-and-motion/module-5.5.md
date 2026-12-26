# Module 5.5 — Edge Targeting and the Tolerance Study

**Lesson 24 · Master track · 60–90 minutes · Closes Part 5: Planning and motion**

Can the robot save time by stopping a little short of each checkpoint? Yes, a little. This lesson shows how much, why it is safe only with a margin, and what it cannot fix.

```{raw} html
<figure class="m55-figure m55-photo"><img src="../_static/images/module-5.5/photos/int-ball2-nasa-2024.jpg" alt="Actual Int-Ball2 floating in Kibo, 27 February 2024. Context, not a flight from this lesson." loading="lazy"><figcaption>Actual Int-Ball2 floating in Kibo, 27 February 2024. Context, not a flight from this lesson. Photo: <a href="https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg">NASA Johnson Space Center</a> · Public domain (NASA); resized copy.</figcaption></figure>
```

**Prerequisites:** Modules 2.5 (`aim_from_here`), 5.1 (motion profiles), and 5.2–5.4 (routing and budgeting).

**Files discussed:** `analysis/tolerance_study.py` and `user_template.py` (`__edge_target`, `EDGE_*` constants).

**Evidence boundary:** neither file, nor any flight log or rulebook, was supplied. Study results, arrival errors and run W4 are **reported by the lesson notes**, not reproduced here. Timing examples use the Module 5.1 refit model: acceleration 0.010 m/s², speed cap 0.20 m/s, turn acceleration 0.18 rad/s², turn-rate cap 0.4363 rad/s. These are teaching values.

**Corrections:** boxes marked C1–C9 show where this lesson differs from the source notes. Section 16 lists them all.

**You will learn to:** explain why a short stop saves time, read the tolerance study, and follow the three-tier fallback.

## 1. Must the robot reach the exact centre?

The stock controller aims for the **exact centre** of a checkpoint and the **exact target attitude**. The judge does not ask for that. For the top grade, Lv3, the robot only has to be close enough.

So there is a choice. Fly to the centre, or stop a little early.

**Your challenge:** the robot stops 5 cm short on a 3 m leg. Does it save 0.03 s, 0.3 s or 3 s? Section 4 answers.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/center-vs-edge.svg" alt="Two places the robot could stop" loading="lazy"></figure>
```

**Edge targeting** means commanding a stop inside the acceptance zone but short of its centre. The word "edge" is generous. The robot stays well inside, as you will see.

## 2. Three circles and three numbers

Lv3 allows a position within 0.10 m and angles within 10°. The code keeps two smaller limits inside that.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/judge-zone.svg" alt="Three circles around one checkpoint" loading="lazy"></figure>
```

| Setting | Value | Meaning |
|---|---:|---|
| `EDGE_POS_M` | 0.04 | Stop up to 4 cm short |
| `EDGE_ANG_DEG` | 4.0 | Stop turning up to 4° early |
| `EDGE_CHECK_DIST_FRAC` | 0.5 | Command within half the radius: 5 cm |
| `EDGE_CHECK_ANG_DEG` | 4.5 | Command within 4.5° |

```{raw} html
<figure class="m55-figure m55-photo"><img src="../_static/images/module-5.5/photos/kibo-pm-interior.jpg" alt="Real Kibo pressurized module interior, 7 June 2008. Context, not competition course geometry." loading="lazy"><figcaption>Real Kibo pressurized module interior, 7 June 2008. Context, not competition course geometry. Photo: <a href="https://commons.wikimedia.org/wiki/File:Kibo_PM_interior.jpg">NASA S124-E-07017</a> · Public domain (NASA); resized copy.</figcaption></figure>
```

## 3. Time grows unevenly with distance

A short move has two parts: speed up, then brake. The robot never reaches top speed. This is the **triangular** profile.

$$
T = 2\sqrt{d/a}
$$

The square root matters. Doubling the distance does not double the time.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/time-curve.svg" alt="Each extra centimetre costs less" loading="lazy"></figure>
```

Take a 20 cm move. It lasts 8.94 s. A 15 cm move lasts 7.75 s. Cutting the last 5 cm of the target saves 1.20 s.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/speed-profiles.svg" alt="Stopping 5 cm short of a 20 cm move" loading="lazy"></figure>
```

Now compare a separate 5 cm move from rest. It lasts 4.47 s, far more than 1.20 s.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/move-slices.svg" alt="Inside one move, both ends take equal time" loading="lazy"></figure>
```

> **Correction C1.** The source says the last 5 cm of a 20 cm move take significantly longer than the first 5 cm. Inside one move they take the same time, 3.16 s. As extra distance, the last 5 cm cost much less than a first 5 cm move.

Long legs add a middle part: cruising at top speed. This is the **trapezoid** profile. It starts above 4 m with the teaching values. There, 5 cm saves exactly 0.05 / 0.20 = 0.25 s.

## 4. How much does 5 cm save on a real leg?

Real legs are metres long, not centimetres. So the saving per leg is small.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/saving-by-leg.svg" alt="What 5 cm or 6° saves" loading="lazy"></figure>
```

Turning works the same way. Above 61°, the turn reaches its rate cap. Each degree saved is then worth the same amount.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/leg-ledger.svg" alt="Small savings add up over 12 legs" loading="lazy"></figure>
```

Twelve small savings make a few seconds. Try your own leg.

```{raw} html
<iframe class="m55-frame" title="How much time does stopping short save?" src="../_static/interactive/module-5.5/slack-calculator.html" height="1150" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 5. Analogy — parking in a garage

A garage is 3 m deep. You drive in forwards. You want the **whole car** inside the door.

You could aim for the exact middle. Or you could stop once the rear bumper is safely past the door. The second choice ends sooner.

But your brakes are spongy. If you plan to stop with the bumper only 10 cm inside, a 15 cm miss can leave it outside. So you plan a bigger margin, for example 50 cm.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/parking.svg" alt="The safe edge leaves room for a miss" loading="lazy"></figure>
```

> **Correction C2.** The source says an overshoot leaves the rear bumper outside. Overshooting drives the car further in. The failure is **stopping short**.

**Where the analogy stops:** a garage has one direction. The robot's zone is a sphere, and it has angle limits too.

## 6. Arrival error: the command plus the miss

The robot does not land exactly on the command. The notes report misses of up to 2.4 cm and 3.5°.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/error-circle.svg" alt="Command plus the worst miss" loading="lazy"></figure>
```

The audit can only inspect the command. The judge sees where the robot really is.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/command-vs-actual.svg" alt="The audit cannot see the miss" loading="lazy"></figure>
```

Move the miss around and see where the robot lands.

```{raw} html
<iframe class="m55-frame" title="Will the arrival still be Lv3?" src="../_static/interactive/module-5.5/arrival-simulator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 7. Does the worst case still pass?

Put the miss in the worst direction, straight away from the centre. Add it to the largest command the audit allows.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/worst-position.svg" alt="Worst-case distance at the audit limit" loading="lazy"></figure>
```

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/worst-angle.svg" alt="Worst-case angle at the audit limit" loading="lazy"></figure>
```

Both stay inside Lv3. This is a margin based on **observed** errors. A larger future miss would use it up.

## 8. How the study fakes a smaller course

The team asked a strategic question first. How much time would edge targets save at Lv3, Lv2 or Lv1?

They did not rewrite the planner. They changed the **price** of each leg. This is the source's excerpt:

~~~python
class EdgeModel(planner.MotionModel):
    def __init__(self, pos_slack, ang_slack_deg, **kw):
        planner.MotionModel.__init__(self, **kw)
        self.s, self.d = pos_slack, math.radians(ang_slack_deg)

    def move_time(self, p0, q0, p1, q1, include_settle=True):
        # Shrink the physical distance and angle by the slack
        d = max(0.0, g.distance(p0, p1) - self.s)
        ang = max(0.0, math.radians(g.q_angle_deg(q0, q1)) - self.d)

        t = self.profile_time(d, self.v_max, self.accel)
        t += self.profile_time(ang, self.w_max, self.ang_accel)
        return t + (self.settle if include_settle else 0.0)
~~~

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/edgemodel-flow.svg" alt="How EdgeModel shrinks a leg" loading="lazy"></figure>
```

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/shrink.svg" alt="The study makes every leg shorter" loading="lazy"></figure>
```

The planner sees cheaper legs. It may then pick a different order, or fit one more stop.

## 9. When shrinking is not what the robot does

The robot stops on the side it came from. The next leg starts from that point, not from the centre.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/turn-geometry.svg" alt="What a short stop saves depends on the next leg" loading="lazy"></figure>
```

If the route carries straight on, the next leg gets longer by the same amount. The stop saved nothing. If the route turns back, it saves twice.

> **Correction C3.** `EdgeModel` subtracts the slack from every leg. Real geometry matches that only for a right-angle turn. In a test on 200 random shortest routes, the real distance saved averaged 0.89 of the model's claim. The middle 90% ran from 0.70 to 1.06.

That test covers distance in random courses, not the study's courses or its times. The model is a fair rough estimate, not an exact one.

```{raw} html
<iframe class="m55-frame" title="Does every short stop really save distance?" src="../_static/interactive/module-5.5/geometry-calculator.html" height="900" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 10. What the study reported

The study ran 30 random courses per difficulty. These are its reported median times.

| Strategy | Position slack | Angle slack | Normal | Hard | Very Hard |
|---|---:|---:|---:|---:|---:|
| Exact centre (v1.6) | 0 cm | 0° | 289 s | 339 s | 394 s |
| Lv3 edge | 5 cm | 6° | 282 s | 331 s | 384 s |
| Lv2 edge | 15 cm | 16° | 269 s | 315 s | 364 s |
| Lv1 edge | 25 cm | 26° | 255 s | 298 s | 339 s |

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/study-normal.svg" alt="Normal courses: median times" loading="lazy"></figure>
```

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/study-hard.svg" alt="Hard courses: median times" loading="lazy"></figure>
```

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/study-very-hard.svg" alt="Very Hard: no strategy gets under 300 s" loading="lazy"></figure>
```

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/study-saving.svg" alt="Time saved against exact centre" loading="lazy"></figure>
```

The clearest result: **no tested strategy brings the Very Hard median under 300 s.**

> **Correction C4.** The source also says Hard fits on only 6 of 30 courses with Lv1 edges. A 298 s median means about half the courses, or more, finish under 300 s. The two agree only if "fits" means something stricter, such as passing a padded time gate. The source does not say.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/fits-meaning.svg" alt="The word “fits” needs a definition" loading="lazy"></figure>
```

```{raw} html
<iframe class="m55-frame" title="What does “fits in 300 s” mean?" src="../_static/interactive/module-5.5/fits-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 11. Is a lower grade really a trap?

A fast finish raises the multiplier $2 - T/300$. At 298 s it is only 1.0067. The source concludes that dropping to a lower grade is never worth it.

But look at what Lv3 gives up on a course that does not fit. It must **skip a stop**, and lose the completion bonus too.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/score-cliff.svg" alt="Skipping one stop costs a lot" loading="lazy"></figure>
```

So compare two whole routes. One skips a stop at Lv3. One visits everything at a lower grade. There is a break-even value for a lower-grade report.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/break-even.svg" alt="What a lower-grade report must pay" loading="lazy"></figure>
```

> **Correction C5.** The source calls Lv1 and Lv2 a trap. The points per lower-grade report are not given, so that cannot be checked. In the example above, more than about 6.9 points per report would beat skipping a stop, if the bonus still counts.

The example's finish times are illustrations. Put your rulebook's numbers into the calculator.

```{raw} html
<iframe class="m55-frame" title="Is a lower grade really a trap?" src="../_static/interactive/module-5.5/score-calculator.html" height="800" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The Lv3 edge is a different case. It costs no points, as long as the arrival stays inside Lv3.

## 12. The three-tier fallback

The team built the Lv3 edge into v1.7. The function tries the full offset, then half, then none. Each try must pass an audit.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/fallback-flow.svg" alt="Try the bold option, then step back" loading="lazy"></figure>
```

This is the source's excerpt:

~~~python
def __edge_target(self, spec):
    nav = self.__pose()
    if nav is None: return spec.position, spec.target_q

    p0, q0 = nav[0], nav[1]
    r3 = 0.10  # Lv3 radius
    a3 = 10.0  # Lv3 angle

    # Try 100% of the offset, then 50%, then 0% (exact center)
    for frac in (1.0, 0.5, 0.0):
        shift = min(EDGE_POS_M * frac, away_from_target)
        u = g.v_unit(g.v_sub(p0, spec.position))

        # 1. Calculate the position offset
        p_cmd = g.v_add(spec.position, g.v_scale(u, shift))

        # 2. Re-aim the camera from this new position (Module 2.5!)
        q_aim = g.aim_from_here(p_cmd, spec.marker_position, spec.target_q)

        # 3. Calculate the turn offset
        turn = g.q_angle_deg(q0, q_aim)
        early = min(EDGE_ANG_DEG * frac, turn)
        q_cmd = g.q_slerp(q0, q_aim, 1.0 - early / turn)

        # 4. THE AUDIT: Is this commanded pose safely inside Lv3?
        ev = scorer.evaluate(p_cmd, q_cmd, spec)
        if (ev['level'] == 3 and
            ev['distance'] <= EDGE_CHECK_DIST_FRAC * r3 and  # <= 0.05 m
            ev['centering_deg'] <= 4.5 and
            ev['roll_deg'] <= 4.5):
            return p_cmd, q_cmd

    # If all offsets fail the audit, fall back to exact center
    return spec.position, spec.target_q
~~~

Three good ideas are in it:

- It aims the camera again **from the new position**.
- It checks the result before using it.
- It steps back to a safer choice when a check fails.

## 13. Can the fallback ever trigger?

The full tier asks for at most 4 cm and 4°. The audit allows 5 cm and 4.5°.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/audit-room.svg" alt="Tier 1 is already inside the audit" loading="lazy"></figure>
```

> **Correction C6.** The source says an awkward approach can push the 4 cm command outside, so the function steps down. With the audit as described, the distance is never above 4 cm and the angle error never above 4°. Tier 1 passed all 20,000 random approaches in `tools/edge_labs.py`, which uses a stand-in scorer. Check the real `scorer.evaluate`.

The tiers still protect against a later change. Raise the offset to 7 cm and watch tier 2 take over.

```{raw} html
<iframe class="m55-frame" title="Step through the three-tier audit" src="../_static/interactive/module-5.5/audit-stepper.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

> **Correction C7.** The excerpt uses `away_from_target` without defining it. It also divides by `turn`, which is zero when no turn is needed. The excerpt may be shortened from the real file.

The teaching version below repairs both. It assumes `away_from_target` means the distance to the checkpoint. It is not a tested production patch.

~~~python
away = g.distance(p0, spec.position)            # assumed meaning
for frac in (1.0, 0.5, 0.0):
    shift = min(EDGE_POS_M * frac, away)
    p_cmd = spec.position
    if shift > 0:
        u = g.v_unit(g.v_sub(p0, spec.position))
        p_cmd = g.v_add(spec.position, g.v_scale(u, shift))
    q_aim = g.aim_from_here(p_cmd, spec.marker_position, spec.target_q)
    turn = g.q_angle_deg(q0, q_aim)
    early = min(EDGE_ANG_DEG * frac, turn)
    q_cmd = q_aim if turn <= 1e-6 else g.q_slerp(q0, q_aim, 1.0 - early / turn)
    # ... same audit as above
~~~

## 14. What run W4 shows, and what it does not

The notes report this from v1.7 in the web simulator:

- All 24 reports on Normal, Hard and Very Hard were accepted at Lv3.
- Distances were 2 to 5 cm.
- Centering was at most 4.2° and roll at most 2.6°.
- No aim fixes were needed.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/w4-distance.svg" alt="W4 reports landed well inside" loading="lazy"></figure>
```

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/w4-angles.svg" alt="W4 angles stayed under the limit" loading="lazy"></figure>
```

This supports the **safety** of the edge target. W4 also lost a checkpoint, through a planner clock bug fixed in v1.8. That was not an edge-targeting fault.

> **Correction C8.** The source says W4 saved about 8 s. The study's Lv3 row uses 5 cm and 6°, but the code uses 4 cm and 4°. A simple twelve-leg tally gives 6.4 s for the first and 4.7 s for the second. The notes give no matching run with the edge off, so W4 cannot show the saving.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/saving-proof.svg" alt="How to measure the real saving" loading="lazy"></figure>
```

```{raw} html
<figure class="m55-figure m55-photo"><img src="../_static/images/module-5.5/photos/stopwatch.jpg" alt="Real mechanical stopwatch, 7 October 2007. Measurement analogy, not actual run timing." loading="lazy"><figcaption>Real mechanical stopwatch, 7 October 2007. Measurement analogy, not actual run timing. Photo: <a href="https://commons.wikimedia.org/wiki/File:Stoppuhr.jpg">Ulfbastel</a> · Public domain (author dedication); resized copy.</figcaption></figure>
```

## 15. Labs and quiz

Answer before you reveal.

```{raw} html
<iframe class="m55-frame" title="Lab A — Two ways to read “the last 5 cm”" src="../_static/interactive/module-5.5/lab-a.html" height="420" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m55-frame" title="Lab B — Add up a mission" src="../_static/interactive/module-5.5/lab-b.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m55-frame" title="Lab C — Check the worst case" src="../_static/interactive/module-5.5/lab-c.html" height="400" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m55-frame" title="Lab D — Attack the fallback" src="../_static/interactive/module-5.5/lab-d.html" height="430" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m55-frame" title="Checkpoint quiz — answer before revealing" src="../_static/interactive/module-5.5/checkpoint-quiz.html" height="900" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 16. Glossary, corrections and what comes next

| Term | Plain English |
|---|---|
| Edge targeting | Commanding a stop short of the centre, inside the zone |
| Slack | How far short, in distance or angle |
| Non-linear time cost | Extra distance costs a different amount on short and long moves |
| Arrival error | The gap between the command and where the robot lands |
| `EdgeModel` | A price change that shortens each leg to imitate edge targets |
| Fallback tier | Try the bold choice, then a safer one |

| Box | Source claim | What this lesson says |
|---|---|---|
| C1 | Last 5 cm take longer than the first 5 cm | Equal inside a move; cheaper as extra distance |
| C2 | Overshoot leaves the car outside | Stopping short does |
| C3 | Shrinking each leg imitates edge targets | Only roughly; it depends on turns |
| C4 | Hard: 6 of 30 fit, with a 298 s median | "Fits" is not defined |
| C5 | Lower grades are a trap | Cannot tell without their points |
| C6 | The fallback catches awkward approaches | It does not trigger as described |
| C7 | Code excerpt | Undefined name and a possible divide by zero |
| C8 | W4 saved about 8 s | Not shown by one run |
| C9 | The controller's absolute limit was reached | Only tolerance was tested |

The tolerance study shows that slack alone did not bring Very Hard under 300 s.

> **Correction C9.** The source calls this the absolute physical limit of the stock controller. The study changed only tolerance. It did not test speed, acceleration, settle time or other settings.

**Next — Part 6, Module 6.1.** Why replace the stock controller at all? The notes report that it moves, then turns, and uses 40% of fan capacity.

```{raw} html
<figure class="m55-figure"><img src="../_static/images/module-5.5/next-step.svg" alt="Part 6: move and turn together" loading="lazy"></figure>
```

If the robot moves and turns together, both jobs draw on the same fans. How do you check that the fans can supply both?
