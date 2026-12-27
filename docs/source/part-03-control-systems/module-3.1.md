# Module 3.1 — Why Replace JAXA's Controller at All?

**Lesson 25 · Master track · 60–90 minutes · Opens Part 3: Control Systems**

A Very Hard course needs about 368 s with the stock controller. The limit is 300 s. Can better planning close the gap? No. This lesson shows what can, what it costs, and how to fall back safely.

```{raw} html
<figure class="m61-figure m61-photo"><img src="../_static/images/module-6.1/photos/int-ball2-airlock.jpg" alt="Int-Ball2 floating in front of the Kibo airlock. Context, not a flight from this lesson." loading="lazy"><figcaption>Int-Ball2 floating in front of the Kibo airlock. Context, not a flight from this lesson. Photo: <a href="https://github.com/jaxa/int-ball2_simulator/blob/main/docs/image/ib2.png">©JAXA/NASA</a> · from JAXA’s simulator repository (Apache 2.0); the image also carries its own © mark.</figcaption></figure>
```

**Prerequisites:** Parts 1–2 and 4, especially Modules 2.7 (fans), 4.1 (motion time) and 4.3 (budget and score).

**Files discussed:** `user_template.py` (`FAN_MODE`, `__visit_any`), `fanmode.py` (`engage`, `release`, `FanAbort`), `fanctl.py` (`Leg`, `FanController`) and `planner.py` (`MotionModel`, `FanModel`).

**Evidence boundary:** none of these team files, and no flight log, was supplied. Flight results and dates are **reported by the lesson notes**. JAXA's side was checked against its public simulator code (commit `e88db9d`, 16 March 2026). The competition's copy may differ. Fan capacity is this lesson's own calculation from JAXA's fan layout.

**Corrections:** boxes marked C1–C12 show where this lesson differs from the source notes. Section 16 lists them all.

**You will learn to:** explain the time limit of the stock controller, name the three levers that shorten a leg, and find the weak points in the fallback contract.

## 1. Why can't better routing fix it?

Part 4 chose the best order, budgeted the clock and stopped just short of each centre. None of that changed **how the robot moves** between stops.

On the Very Hard course, the notes give an estimate of 368 s to visit everything. That is 68 s over the limit.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/over-the-limit.svg" alt="All stops do not fit in 300 s" loading="lazy"></figure>
```

**Your challenge:** one stock leg of 3 m with a 90° turn. Guess its time: 20, 30 or 45 s? Section 4 works it out.

The old plan asks JAXA's controller (`ctl_only`) to fly each leg. The new plan, called Phase 2, sends force and torque straight to the fans on `/ctl/wrench`.

## 2. The forklift and the helicopter

Picture moving 12 pallets. A careful forklift drives, stops, turns, stops, waits, and only then carries on.

A helicopter pilot turns while she flies. She does not finish one job before starting the next.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/two-styles.svg" alt="Overlapping jobs finish sooner" loading="lazy"></figure>
```

That is the useful half of the picture: **do two things at once**, and push harder.

**Where the analogy stops:** Int-Ball2 has fans facing many ways. It does not tilt its nose to go forward. It also does not fly past a checkpoint. Each leg starts at rest and ends at rest.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/still-stops.svg" alt="The new leg still starts and ends still" loading="lazy"></figure>
```

> **Correction C1.** The source says the new controller flies like a helicopter that does not stop. Its own leg model is rest to rest, then 1.6 s of settling, including a 1.0 s hold. It still stops at every checkpoint.

## 3. What limits the stock controller?

JAXA's public settings match the notes closely.

| Setting | Value in JAXA's code | Meaning |
|---|---|---|
| Share of force used | 0.4 | 40% of what the fans can give that way |
| Speed cap | 0.20 m/s | top speed |
| Turn rate cap | 0.4363 rad/s | 25 degrees per second |
| Order of a move | move, then turn | one after the other |
| Success hold | 3.0 s | wait before reporting done |

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/stock-settings.svg" alt="What JAXA’s code tells the robot to do" loading="lazy"></figure>
```

The 40% rule with the measured acceleration of 0.010 m/s² fits a typical flight direction. The 1.7 s pause between moving and turning is the team's measurement. It was not found in the public controller code.

> **Correction C2.** The source calls this a physics ceiling and says it proves failure. The 40% rule, speed cap and move-then-turn order are software choices. The fans set the true physical limit. One worked leg is an example, not a proof about a whole course.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/setting-or-physics.svg" alt="The stock limit is a chosen share" loading="lazy"></figure>
```

## 4. One leg, the stock way

Take 3 m and a 90° turn (1.57 rad). Use a = 0.010 m/s², v = 0.20 m/s, α = 0.18 rad/s² and ω = 0.4363 rad/s.

First question: does the robot ever reach top speed? It needs more than v²/a = 4 m. The leg is 3 m, so no. It speeds up, then brakes.

$$T_{move} = 2\sqrt{d/a} = 2\sqrt{3/0.010} = 34.64\ \mathrm{s}$$

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/stock-speed.svg" alt="3 m stock move: never reaches the cap" loading="lazy"></figure>
```

The turn is longer than 60°, so it does reach the rate cap.

$$T_{turn} = \theta/\omega + \omega/\alpha = 3.60 + 2.42 = 6.02\ \mathrm{s}$$

Now add the waits, one after another.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/stock-timeline.svg" alt="Stock leg: four waits in a row" loading="lazy"></figure>
```

**Stock total: 45.37 s.** The source says 45.36, from adding rounded parts. The move is three quarters of it.

## 5. One leg, the new way

The new `fanctl.Leg` moves and turns together. So the leg lasts as long as the **longer** of the two.

The notes use a = 0.034 m/s², v = 0.25 m/s, α = 0.50 rad/s² and ω = 0.50 rad/s. This time the robot does reach top speed.

- Move: 3 / 0.25 + 0.25 / 0.034 = 19.35 s.
- Turn: 1.57 / 0.50 + 0.50 / 0.50 = 4.14 s.
- Settle: 1.60 s.
- Total: max(19.35, 4.14) + 1.60 = **20.95 s**.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/new-timeline.svg" alt="New leg: the turn rides along" loading="lazy"></figure>
```

The arithmetic is right: 24.41 s less than stock. Section 6 asks whether the inputs are.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/leg-totals.svg" alt="On paper the leg is more than halved" loading="lazy"></figure>
```

Change the leg and watch both totals.

```{raw} html
<iframe class="m61-frame" title="Race the two controllers over one leg" src="../_static/interactive/module-6.1/leg-race.html" height="1000" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 6. Which way are the fans pointing?

```{raw} html
<figure class="m61-figure m61-photo"><img src="../_static/images/module-6.1/photos/int-ball2-front-labels.jpg" alt="JAXA’s labelled drawing of Int-Ball2’s front, naming its eight propeller fans. A graphic, not a photograph." loading="lazy"><figcaption>JAXA’s labelled drawing of Int-Ball2’s front, naming its eight propeller fans. A graphic, not a photograph. Photo: <a href="https://github.com/jaxa/int-ball2_simulator/blob/main/docs/image/ib2_hw.png">JAXA</a> · from JAXA’s simulator repository (Apache 2.0); cropped to the front view, with the neighbouring view’s text painted out.</figcaption></figure>
```

Int-Ball2 cannot push equally hard in all directions. From JAXA's fan layout, the most it can push **without twisting** runs from about 0.077 N to 0.180 N.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/capacity-map.svg" alt="Push strength depends on direction" loading="lazy"></figure>
```

An acceleration of 0.034 m/s² needs force = mass × acceleration = 3.216 × 0.034 = **0.109 N**.

Only about one direction in five can give that, even at full fan power.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/capacity-need.svg" alt="Most directions cannot give 0.109 N" loading="lazy"></figure>
```

> **Correction C3.** The source says 0.034 m/s² uses about 80% of capacity. It is about 60% of the **best** direction. At 80%, only about 3% of directions can reach it. It is a best case, not a typical leg. The turn value of 0.50 rad/s² is also a best-axis figure.

Module 4.1 records a real fan-mode leg of 3 m with a 167° turn: **29.7 s**, from version 2.0. That is well above the 20.95 s best case, though the settings and turn differ.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/leg-by-accel.svg" alt="The same 3 m leg at different pushes" loading="lazy"></figure>
```

Pick a direction and see what the fans can give there. These are upper limits. A real fan allocator may give less; Module 2.7 quotes slightly lower values.

```{raw} html
<iframe class="m61-frame" title="How hard can the fans push that way?" src="../_static/interactive/module-6.1/fan-direction.html" height="950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 7. Lever 1: do both at once

Sequential time is a **sum**. Simultaneous time is a **maximum**.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/sum-or-max.svg" alt="A sum becomes a maximum" loading="lazy"></figure>
```

On the 3 m leg, the 4.14 s turn hides inside the 19.35 s move. It costs nothing extra.

That is not always true. On a very short hop with a big turn, the turn takes longer. With the notes' values, a 90° turn wins below about 0.15 m.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/turn-wins.svg" alt="The longer job sets the time" loading="lazy"></figure>
```

There is a price. The same eight fans must push and twist together. If one fan is asked for too much, the plan is scaled down. `fanctl.Leg._balance()` does this scaling.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/shared-fans.svg" alt="Both requests draw on the same fans" loading="lazy"></figure>
```

## 8. Levers 2 and 3: push harder, wait less

Where do the 24.41 s come from? Split them.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/savings-split.svg" alt="Where the 24.41 s come from" loading="lazy"></figure>
```

The move shrinks by 15.29 s. Higher acceleration gives 13.76 s of that. The higher speed cap adds 1.53 s. Removing the gap and the separate turn gives 7.72 s. A shorter settle gives 1.40 s.

> **Correction C4.** The source names two levers: overlap and capacity. There is a third, the shorter settle (3.0 s to 1.6 s). The speed cap also rose from 0.20 to 0.25 m/s.

Module 4.1 split the real 29.7 s leg the same way.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/logged-split.svg" alt="The logged leg saved 17.04 s" loading="lazy"></figure>
```

Switch the levers on one at a time.

```{raw} html
<iframe class="m61-frame" title="Switch the levers on one at a time" src="../_static/interactive/module-6.1/lever-splitter.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 9. Does harder pushing mean longer braking?

Braking distance is v² / (2a). Speed makes it longer. Stronger braking makes it shorter.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/braking-bars.svg" alt="Braking distance from top speed" loading="lazy"></figure>
```

Stock needs 0.20² / (2 × 0.010) = **2.00 m** from top speed. The notes' values need 0.25² / (2 × 0.034) = **0.92 m**.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/braking-curves.svg" alt="Faster, yet it can stop sooner" loading="lazy"></figure>
```

> **Correction C5.** The source says higher acceleration means longer braking distances. It is the other way. The raised speed cap lengthens braking; the stronger acceleration shortens it by more, when 0.034 m/s² is really available.

The break-even is a = 0.0156 m/s². The logged fan value of 0.0152 m/s² is close to it. So do not assume the new controller stops shorter.

A sudden gravity pulse still pushes a fast robot off its line. That is why the notes report a wider tracking limit of 2.0 m and a braked return.

```{raw} html
<iframe class="m61-frame" title="How far does it take to stop?" src="../_static/interactive/module-6.1/braking-calculator.html" height="650" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 10. From one leg to a whole course

Very Hard has **11 checkpoints and the goal**: 12 legs. Module 4.2 gives that count.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/twelve-legs.svg" alt="Very Hard is 12 legs, not 13" loading="lazy"></figure>
```

> **Correction C6.** The source says 12 checkpoints plus the goal, 13 legs. It is 11 plus the goal. Its "3 of 12 missed" count includes the goal.

The score in section 14 agrees with this.

To get from 368 s under 300 s takes 68 s. That is only **5.7 s per leg**. Much less than the claimed saving is enough.

Now check the saving. The notes say 368 s falls to about 205 s. That is 163 s, or 13.6 s per leg.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/savings-mismatch.svg" alt="The claimed saving is too large" loading="lazy"></figure>
```

> **Correction C7.** The source says 15–20 s saved per leg, 200–260 s in all, explains 368 s becoming 205 s. Twelve legs at 15–20 s give 180–240 s, but the two totals differ by only 163 s. Also, 205 s differs from the 222 s local test in section 14.

```{raw} html
<iframe class="m61-frame" title="Does the saving fit the course?" src="../_static/interactive/module-6.1/course-budget.html" height="750" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 11. Taking control

Two controllers must not command the fans at once. So before flight, `engage()` asks JAXA's controller to stand by.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/takeover.svg" alt="One commander at a time" loading="lazy"></figure>
```

This is the source's excerpt:

```python
def engage(self):
    # Learn the nav bias while docked
    for v in list(self.vel_samples)[-100:]:
        self.ctl.learn_bias(v)
    
    # Send the STAND_BY goal
    self._ctl_goal(CtlStatusType.STAND_BY)
    
    # Watch /ctl/status until it confirms STAND_BY for 0.5 seconds
    # (Retries up to 4 times if it fails)
```

JAXA's code confirms the key fact. `STAND_BY` is type 0. The controller sends one zero wrench, then stays silent.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/one-zero-wrench.svg" alt="Stand by means one zero, then quiet" loading="lazy"></figure>
```

The excerpt does not show what happens when all retries fail. It should not take off then.

> **Correction C8.** The source says a collision detector can wake the stock controller. In JAXA's public `ctl.cpp`, detections are cleared while it stands by. Another node sending a new goal can still wake it.

## 12. The watchdog

A goal from elsewhere could wake the stock controller. `_watch_status` notices and sends `STAND_BY` again, at most twice a second.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/watch-loop.svg" alt="What the watchdog should do" loading="lazy"></figure>
```

```python
def _watch_status(self, now):
    if self.status == CtlStatusType.STAND_BY: return
    
    # Rate limit to 2 Hz to avoid spamming
    if now - self.last_reengage < REENGAGE_GAP_S: return
    
    self.reengages += 1
    if self.reengages > MAX_REENGAGE:
        raise FanAbort('standby keeps being overridden') # Give up
    
    self._ctl_goal(CtlStatusType.STAND_BY)
```

Read the rate limit again. It compares with `last_reengage`. Which line updates it? None.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/watchdog-bug.svg" alt="One missing line breaks the rate limit" loading="lazy"></figure>
```

At 50 Hz, one override would send a goal every tick and use up the limit in a fraction of a second.

> **Correction C9.** The excerpt never sets `self.last_reengage = now`, so the 2 Hz limit does not work as written. The source also says a background thread runs it. An error raised in that thread would not reach the `except` in `__visit_any`. Check the real `fanmode.py`.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/thread-error.svg" alt="An error stays in its own thread" loading="lazy"></figure>
```

Try it with and without the missing line. The limit of 5 is an assumption, because the real value was not given.

```{raw} html
<iframe class="m61-frame" title="Run the watchdog with and without the line" src="../_static/interactive/module-6.1/watchdog-simulator.html" height="750" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 13. Giving up gracefully

When the new controller cannot cope, it raises `FanAbort`. The notes give three causes: stale navigation, more than 2.0 m tracking error, or no settling within 60 s.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/abort-flow.svg" alt="Retry, or hand back" loading="lazy"></figure>
```

```python
except fanmode.FanAbort as exc:
    if exc.recoverable and self.__recoveries < MAX_RECOVERIES:
        # v2.5: Brake to rest and try the leg again in fan mode
        self.__fan.brake_to_rest(self.__check_abort)
        continue
    
    # Non-recoverable, or out of retries: Hand back to JAXA
    self.__fan.brake_and_release()
    fan = False # Disable fan mode for the rest of the mission
```

`brake_and_release()` brakes, sends three zero wrenches, then asks JAXA's controller to hold pose. That handover takes time.

The retry has the same kind of gap as the watchdog. Nothing adds to `self.__recoveries`.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/retry-loop.svg" alt="Retries need a counter that counts" loading="lazy"></figure>
```

> **Correction C10.** As shown, a leg that always fails recoverably would retry without end. Add `self.__recoveries += 1` before retrying. Also decide what happens if `brake_to_rest` itself raises.

This contract lowers risk. It does not remove it.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/not-covered.svg" alt="A safety net with edges" loading="lazy"></figure>
```

> **Correction C11.** The source says a failure in the new controller never results in a crashed mission. Only detected `FanAbort` cases are caught. A different error, a dead program or bad navigation during braking needs its own test.

## 14. Case study: two days in November

All dates and results here are reported by the notes.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/two-days.svg" alt="From a shortfall to a new controller" loading="lazy"></figure>
```

On 22 November 2026, version 1.8 flew on the web simulator. Very Hard scored 95.9 points but missed 3 of 12 stops. The planner had said 281 s; the flight took 280.4 s.

That agreement shows the planner timed **its chosen route** well. Reaching all stops needed about 370–390 s.

The score checks out with Module 4.3's rule. Eight ordinary stops and the goal give 90 points. The time factor is 2 − 280.4 / 300.

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/score-check.svg" alt="The score fits 11 stops plus goal" loading="lazy"></figure>
```

The team then built a simulator twin, `ib2sim.py`, and the new controller. A local test flew Very Hard in 222 s on 23 November. A web run, W7, followed on 24 November. Its figures were not supplied.

```{raw} html
<figure class="m61-figure m61-photo"><img src="../_static/images/module-6.1/photos/astrobee-test-bench.jpg" alt="NASA’s Astrobee electronics on a test bench. An example of ground work before flight, not this team’s computer. Taken 30 November 2016." loading="lazy"><figcaption>NASA’s Astrobee electronics on a test bench. An example of ground work before flight, not this team’s computer. Taken 30 November 2016. Photo: <a href="https://github.com/nasa/astrobee/blob/master/doc/images/hw/pico-setup.jpg">NASA</a> · from NASA’s Astrobee repository (Apache 2.0).</figcaption></figure>
```

> **Correction C12.** The source calls Phase 2 an absolute prerequisite for winning. The evidence shows it was needed to reach every Very Hard stop in time under these settings. No rival results are given, so it says nothing certain about winning.

## 15. Labs and quiz

Answer before you reveal.

```{raw} html
<iframe class="m61-frame" title="Lab A — Work both legs" src="../_static/interactive/module-6.1/lab-a.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m61-frame" title="Lab B — Test the 80% claim" src="../_static/interactive/module-6.1/lab-b.html" height="420" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m61-frame" title="Lab C — Stop in time" src="../_static/interactive/module-6.1/lab-c.html" height="420" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m61-frame" title="Lab D — Find the missing lines" src="../_static/interactive/module-6.1/lab-d.html" height="380" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m61-frame" title="Checkpoint quiz — answer before revealing" src="../_static/interactive/module-6.1/checkpoint-quiz.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 16. Glossary, corrections and what comes next

| Term | Plain English |
|---|---|
| Ceiling | The best time a given controller and its settings can reach |
| Sequential | One action after another |
| Simultaneous | Actions at the same time |
| Capacity | The most force the fans can give in one direction |
| Wrench | A force and a twisting torque together |
| `STAND_BY` | Goal type 0: the stock controller goes quiet |
| `FanAbort` | The new controller saying it must stop |
| Settle | Holding still until the judge's test is met |

| Box | Source claim | What this lesson says |
|---|---|---|
| C1 | The new controller does not stop | Each leg ends at rest |
| C2 | A physics ceiling, proven | A settings ceiling, shown by estimates |
| C3 | 0.034 m/s² is about 80% | A best-direction case |
| C4 | Two levers | Three, plus a higher speed cap |
| C5 | Harder pushing means longer braking | Harder braking is shorter |
| C6 | 13 legs | 12 legs |
| C7 | The per-leg savings explain the totals | The figures disagree |
| C8 | Collisions can wake the stock controller | Not in JAXA's public code |
| C9 | The watchdog limits its rate | A missing line, and a thread question |
| C10 | A limited number of retries | The count never rises in the excerpt |
| C11 | A failure never crashes the mission | Only some failures are covered |
| C12 | Phase 2 was required to win | Not shown |

**Next — Module 3.2, feedback control from zero.** The robot should accelerate at 0.034 m/s². A force of 0.109 N would do that in a perfect world. Why is sending only that force not enough?

```{raw} html
<figure class="m61-figure"><img src="../_static/images/module-6.1/drift.svg" alt="Without feedback, errors pile up" loading="lazy"></figure>
```

Pulses, fan noise and measurement error move the real robot off the plan. Module 3.2 adds feedback that pulls it back.
