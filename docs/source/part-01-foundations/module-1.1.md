# Module 1.1 — What is Kibo-RPC?

*Lesson 1: The competition, the robot, the mission, and why software alone moved the score from approximately 26 to 162 points.*

**Source and scope:** This lesson is adapted from the team-provided Module 1.1. Hardware values, competition details, experiment results, and the decoded scoring model are attributed to that source; this pilot does not independently verify them against JAXA. Timing behavior and lower-grade values remain qualifications, not universal official rules.

| | |
|---|---|
| **Track** | Master |
| **Prerequisites** | None — this is the front door |
| **Estimated time** | 60–90 minutes (read slowly, do the labs) |
| **Files we touch** | `KiboRPC 7th — Technical Report v1.0 to v2.6.md` (§1–2), `kibo-rpc-experiment-log.md` (scoreboard, E1, W12), `planner.py` (`mission_score`), `user_template.py` (mission skeleton), `summarize_runs.py` (score line) |

**By the end of this module you will be able to:**
1. Explain what Kibo-RPC is, what Int-Ball2 is, and what a "mission" consists of — to someone who has never heard of any of it.
2. State the score formula from memory, define every symbol in it, and compute a real run's score by hand.
3. Name the three "levers" that earn points, and the fourth hidden lever (reliability) that this repository is mostly about.
4. Locate the mission's skeleton in `user_template.py` and the game's objective in `planner.py`.
5. Explain the three-stage competition funnel and why it forced the team to build its own simulator.

---

## Step 1 — Plain English: what is this thing?

**Kibo-RPC** stands for **Kibo Robot Programming Challenge**. It is a competition run by **JAXA** (the Japan Aerospace Exploration Agency — Japan's space agency, like NASA but Japanese). This repository is from the **7th edition** of that challenge.

The idea is simple to state and hard to do:

> Student teams write a computer program. That program is loaded onto a computer that lives next to a real robot — **Int-Ball2** — floating inside **Kibo**, the Japanese laboratory module of the **International Space Station (ISS)**. When a "start" signal arrives, the program must fly the robot around the module **completely by itself**, take aim at a series of targets with the robot's camera, and finish within **5 minutes**. Nobody may touch a joystick. Nobody may send corrections. The code is the pilot.

Three words in that paragraph deserve plain definitions right now:

- **Autonomously / by itself** — after the start signal, the program makes every decision: where to go, how to move, when it has arrived, when to tell the referee. There is no human in the loop.
- **Microgravity** — the condition aboard the ISS where the spacecraft and objects are in near free fall, so apparent weight is very small. Objects still have mass and still resist being pushed (inertia). A robot that pushes off too hard does not land — it keeps drifting until something stops it. This single fact makes *stopping* the hardest part of flying.
- **Free-flying robot** — a robot that moves through the air of the cabin without wheels, legs, or rails. Int-Ball2 is JAXA's floating camera assistant: in daily ISS life it photographs what astronauts are doing so engineers on the ground can see the work without using up crew time. In this competition, students get to program it.

**The mission, in plain words.** Printed square tags — **AR markers** (think: QR-code-like fiducial tags a camera can recognize and locate) — are fixed to the walls inside Kibo. Each marker defines a **checkpoint**: a point in space **0.5 m straight out from the marker**, with a required camera orientation. The robot must fly to each checkpoint, hover there pointing its camera at the marker, and **report** it — send a message saying "I am at checkpoint 7". A referee program called the **judge** watches the robot's pose and decides whether the visit counts, and at what accuracy grade. One checkpoint is special: the **goal**, always visited last. After reaching it safely, the program calls "mission finished", which stops the observed web score clock and triggers goal validation.



```{figure} ../_static/images/module-1.1/checkpoint-geometry.svg
:class: only-light
:alt: Robot hovering at a checkpoint 0.5 m from a wall marker and aiming its camera
:width: 100%

A checkpoint requires arrival, orientation, stabilization and reporting. Schematic, not to scale.
```

```{figure} ../_static/images/module-1.1/dark/checkpoint-geometry.svg
:class: only-dark
:alt: Robot hovering at a checkpoint 0.5 m from a wall marker and aiming its camera
:width: 100%

A checkpoint requires arrival, orientation, stabilization and reporting. Schematic, not to scale.
```

**The score rewards three things at once:** how *accurately* you visited (accuracy grade per checkpoint), whether you completed *everything* (a large all-or-nothing bonus), and how *fast* you finished (a time multiplier). We will make this exact in Step 3.

One more plain fact that frames everything in this repository: the team started from a baseline program that scored **2 of 8 checkpoints** (experiment E1), and ended at version **v2.6**, which passed **every checkpoint at the top grade in 12 consecutive official web runs**, averaging **174.4 points**. Same robot. Same physics. Same rules. The team attributes the improvement to software development; the E1 local baseline and W12 web endpoint also differ in test conditions and judge version, so this is not a controlled hardware/software-only causal comparison.

---

## Step 2 — Analogy: the floating museum game

Imagine a museum hall, and you are a small camera drone inside it.

- The hall has **numbered paintings** on its walls (the AR markers).
- In front of each painting, a spot is marked **half a meter out from the wall** — except there is no floor, so the spot floats in mid-air (the checkpoint).
- To "collect" a painting you must: hover at its spot, **point your lens at the painting**, hold still, and shout *"Painting 7, done!"* (the report).
- A **referee with a stopwatch** (the judge) stands beside you. When you shout, he takes a rapid burst of photos for one second and grades your position and aim from those photos. One sloppy frame ruins the grade — so you must be still *and* well-aimed *while* he watches, not just when you shouted.
- One painting is the **grand finale** (the goal). Collecting *every* painting unlocks a big bonus.
- A **5-minute timer** runs. The earlier you finish, the bigger your multiplier.

Now the twists that make it Kibo-RPC instead of a drone race:

| Museum game | Kibo-RPC reality | Why it's harder |
|---|---|---|
| A conventional drone must continuously produce lift; an object on a surface can use friction to stop | **Microgravity**: nothing settles down by itself | Every bit of speed you gain, you must actively cancel |
| The drone has strong propellers | **8 tiny fans**, 0.06 N each | The robot accelerates more gently than a shopping cart pushed by a toddler |
| GPS or motion capture tells you where you are | Camera-based self-localization, **0.1 s delayed**, slightly biased | You are always steering using where you *were*, not where you *are* |
| The hall is calm | The web simulator injects hidden **gravity pulses** and the robot can **bump the walls** | The museum itself shoves you mid-photo |
| You can practice anytime | Official practice runs are **scarce tickets** (~120/month) | You must build your own practice hall (the offline simulator) |

And the competition structure has its own analogy — **an exam ladder**:

1. **Homework** — the *local Docker Gazebo simulator* on your own machine. Free, unlimited, but a slightly different world (some of the web's "shoves" are missing).
2. **Mock exams** — the *JAXA web simulator*. Official practice, realistic, but tickets are scarce and each run is noisy (a lucky/unlucky pulse can swing one run by ~15 points).
3. **The real exam** — the *preliminary round*: **10 official simulator runs** on your submitted program. This is what ranks teams.
4. **The practical final** — if selected, your code (possibly revised) flies the **real Int-Ball2 on the ISS** in the final round (program changes early March–mid April 2027 in this edition).



```{figure} ../_static/images/module-1.1/competition-funnel.svg
:class: only-light
:alt: Local practice, web confirmation, official preliminary simulator runs, conditional ISS final
:width: 100%

The development environment and the competition stages serve different purposes.
```

```{figure} ../_static/images/module-1.1/dark/competition-funnel.svg
:class: only-dark
:alt: Local practice, web confirmation, official preliminary simulator runs, conditional ISS final
:width: 100%

The development environment and the competition stages serve different purposes.
```

**Why the ladder shapes strategy:** because mock-exam tickets are scarce and noisy, the team did almost all exploration in homework (their own validated offline simulator) and used web runs only to *confirm*. And because the rules of the real final are not fully known — for example, whether direct fan control is allowed on the real robot — the code keeps a switch (`FAN_MODE = False`) that reverts to JAXA's own conservative autopilot. That is engineering under rule uncertainty, and you will see its fingerprints everywhere.

---

## Step 3 — The structure and the math

### 3.1 The mission, written as a problem

A course is a list of checkpoints. Each one specifies:

- a **position** `[x, y, z]` in meters — where the robot's center must hover;
- a **target attitude** (orientation) — how the robot must be rotated so its camera faces the marker with the correct "roll" (think: the camera must not be tilted sideways);
- the **marker position** — what the camera must look at;
- **accuracy bands** — the grading thresholds (full detail in Module 1.2; for now: the top grade is called **Lv3**, meaning within 0.10 m and 10°).

The robot starts **docked** at position `[0.2, 0, 0]`, facing along the +x axis with no rotation. All coordinates live in a frame fixed to the station called `iss_body` — just "the station's own ruler", with arbitrary axes; none of them is physically "up".

| Difficulty | Checkpoints (goal included) | Ordinary stops + goal |
|---|---|---|
| Easy | 6 | 5 + 1 |
| Normal | 8 | 7 + 1 |
| Hard | 10 | 9 + 1 |
| Very hard | 12 | 11 + 1 |

The flyable **safe area** is a box: x from 0.2 to 7.0 m, y from −0.8 to 0.85 m, z from 0.0 to 1.68 m. That is a corridor about **7 m long, 1.6 m wide, 1.7 m tall** — picture a narrow hallway, and the robot is a melon-sized ball floating through it.



```{figure} ../_static/images/module-1.1/safe-area.svg
:class: only-light
:alt: Illustrative example checkpoint locations and goal within the modeled x-z corridor
:width: 100%

Modeled safe-area bounds; checkpoint locations are illustrative, not an actual generated course.
```

```{figure} ../_static/images/module-1.1/dark/safe-area.svg
:class: only-dark
:alt: Illustrative example checkpoint locations and goal within the modeled x-z corridor
:width: 100%

Modeled safe-area bounds; checkpoint locations are illustrative, not an actual generated course.
```


Notice the goal's annotation. Checkpoints sit 0.5 m from walls, but the goal has only **~11 cm between the robot's skin and the deck**. A disturbance that shoves the robot half a meter can therefore make it *touch the station* — and a touching ball spins. Remember this drawing; it is the scene of Case Study 5 later in the course.

### 3.2 The score formula — the entire game in one line

Decoded by the team from three official dashboard results (and matching to within 0.1 pt):

$$
\text{Score} = \underbrace{\big(10 \cdot N_{Lv3} + 30 \cdot G\big)}_{\text{base points } B} \times \underbrace{\Big(1 + \frac{300 - T}{300}\Big)}_{\text{time multiplier } M}
$$



```{figure} ../_static/images/module-1.1/score-levers.svg
:class: only-light
:alt: Accuracy, completion and speed form the scoring model, protected by reliability
:width: 100%

Reliability protects earned points rather than directly contributing a fourth scoring term.
```

```{figure} ../_static/images/module-1.1/dark/score-levers.svg
:class: only-dark
:alt: Accuracy, completion and speed form the scoring model, protected by reliability
:width: 100%

Reliability protects earned points rather than directly contributing a fourth scoring term.
```

Every symbol, defined:

| Symbol | Meaning | Plain English |
|---|---|---|
| $N_{Lv3}$ | Number of checkpoints passed at grade Lv3 — **the goal checkpoint counts as one of them** | "How many paintings you collected at top grade" |
| $G$ | 1 if **every** checkpoint passed and the goal validated, else 0 | The all-or-nothing completion switch |
| $T$ | Judge's mission time in seconds, from **Mission Start** to **Mission Finish** | The stopwatch reading |
| 300 | The mission limit, seconds | 5 minutes |
| 10, 30 | Points per Lv3 checkpoint; completion bonus | The prize values |

Three properties to notice slowly:

1. **The multiplier ranges from 1.0 to 2.0.** Finish exactly at $T=300$ and $M=1$ (no bonus). Finish instantly (impossible, but as a limit) and $M=2$ (double). So speed can *double* your score — it is not decoration.
2. **The score is linear in $T$.** Expand: $\text{Score} = 2B - \frac{B}{300}T$. The slope is $-\frac{B}{300}$: **each second saved is worth exactly $B/300$ points.** On a perfect Normal run ($B=110$) that is **0.367 pt/s**; Hard ($B=130$): **0.433 pt/s**; Very hard ($B=150$): **0.5 pt/s**. This tiny derivative is why the team fought for single seconds in later versions.
3. **The completion gate is brutal.** Miss one checkpoint and you lose its 10 points *and* the 30-point bonus — **40 base points** — and the multiplier then *amplifies* that loss. At W12 Normal's finish time, 40 base points × 1.4728 ≈ **59 actual points** for one missed checkpoint. (The report's shorthand "a skip costs 40 pt" refers to base points; Master-track precision: the real cost is $40 \times M$.)

One honest caveat, which is itself a lesson: the point values of the lower grades (Lv2, Lv1) were **never observed** on the dashboard, so the team's planner optimizes the *known* objective (Lv3 counts). "Optimize what you can measure; ask questions about what you can't" — the Lv1/Lv2 point values are literally on the team's question list to JAXA.



```{figure} ../_static/images/module-1.1/score-versus-time.svg
:class: only-light
:alt: Score curves for perfect Normal, Hard and Very hard runs from zero to 300 seconds
:width: 100%

The slope of each curve equals minus the base points divided by 300. Zero seconds is a mathematical ceiling only.
```

```{figure} ../_static/images/module-1.1/dark/score-versus-time.svg
:class: only-dark
:alt: Score curves for perfect Normal, Hard and Very hard runs from zero to 300 seconds
:width: 100%

The slope of each curve equals minus the base points divided by 300. Zero seconds is a mathematical ceiling only.
```

### 3.3 The clock subtlety

$T$ starts at the **Mission Start event** — the moment your program tells the judge "I am beginning" — *not* at the earlier start signal, and not at undock. The web dashboard measures it that way (`duration_sec` from Mission Start to Mission Finish). The team discovered this the hard way (a 12-second startup delay once cost a whole checkpoint under the old assumption) and rewrote the planner in v1.8. Whether the *official preliminary* round uses the same clock origin is an open question to JAXA — another example of the team tracking exactly what is *known* versus *assumed*.

---

## Step 4 — Numeric examples: feel the robot, feel the score

### 4.1 The robot's vital statistics, with everyday comparisons

| Quantity | Value (from the simulator model) | Everyday comparison |
|---|---|---|
| Mass | **3.216 kg** | A 3-liter bottle of water, plus a bit |
| Body radius | **0.100 m** (20 cm across) | A cantaloupe melon |
| Fans | **8**, each max **0.06 N** | Each fan pushes with the force Earth's gravity exerts on **6 grams** — six 1-yen coins (each exactly 1.0 g) |
| Strongest push (along the nose, ±x) | **0.181 N** total | ⇒ acceleration $a = F/m = 0.181/3.216 \approx 0.056\ \text{m/s}^2$ |
| Weakest push direction | **0.071 N** | ⇒ about 0.022 m/s² — direction matters enormously |
| Our controller's top speed | **0.25 m/s** | A strolling human is ~1.4 m/s: the robot cruises ~6× slower than a walk |



```{figure} ../_static/images/module-1.1/robot-specifications.svg
:class: only-light
:alt: Conceptual robot and its simulated mass, diameter, fan capacity, speed and force range
:width: 100%

Modeled Int-Ball2 hardware characteristics. The graphic is a conceptual illustration, not a hardware blueprint.
```

```{figure} ../_static/images/module-1.1/dark/robot-specifications.svg
:class: only-dark
:alt: Conceptual robot and its simulated mass, diameter, fan capacity, speed and force range
:width: 100%

Modeled Int-Ball2 hardware characteristics. The graphic is a conceptual illustration, not a hardware blueprint.
```

Compute one number yourself to feel it: in a hypothetical constant-acceleration extrapolation without the 0.25 m/s software speed cap, going from rest to a strolling pace (1.4 m/s) would take $t = v/a = 1.4/0.056 \approx$ **25 seconds**. This robot is gentle. Every maneuver is slow, every second of the 300 is precious, and every disturbance is significant relative to those tiny forces. (Module 2.7 will show why a web gravity pulse of 0.14 N can be *twice* the robot's weakest push — the museum shoving the drone harder than the drone can push back.)

### 4.2 A real score, computed by hand — W12 Normal

From the experiment log, W12 (v2.6, Normal): **8/8 Lv3, goal yes, T = 158.16 s**.

1. Base: $B = 10 \times 8 + 30 = 110$.
2. Time left: $300 - 158.16 = 141.84$ s.
3. Multiplier: $M = 1 + 141.84/300 = 1 + 0.4728 = 1.4728$.
4. Score: $110 \times 1.4728 = 162.008 \approx$ **162.0 pt** ✓ — exactly the logged value.

You will do Hard and Very hard yourself in Lab A.


### Interactive score calculator

Adjust course difficulty, counted Lv3 checkpoints, completion status and time. The output uses the team's known scoring model only.

```{raw} html
<iframe src="../_static/interactive/module-1.1/score-calculator.html" title="Interactive mission score calculator" width="100%" height="700" style="border:0;" loading="lazy"></iframe>
<p><a href="../_static/interactive/module-1.1/score-calculator.html">Open the calculator as a standalone page</a>.</p>
```

### 4.3 The mission as a time budget

300 seconds is the whole wallet. W12 spent it like this:

| Level | Checkpoints | Judge time | Fraction of budget | Score |
|---|---|---|---|---|
| Normal | 8/8 Lv3 + goal | 158.2 s | 53% | 162.0 |
| Hard | 10/10 Lv3 + goal | 200.8 s | 67% | 173.0 |
| Very hard | 12/12 Lv3 + goal | 223.7 s | 75% | 188.1 |



```{figure} ../_static/images/module-1.1/w12-time-budget.svg
:class: only-light
:alt: Normal, Hard and Very hard W12 elapsed time bars and scores
:width: 100%

Observed durations and reconstructed known-model scores reported by the module.
```

```{figure} ../_static/images/module-1.1/dark/w12-time-budget.svg
:class: only-dark
:alt: Normal, Hard and Very hard W12 elapsed time bars and scores
:width: 100%

Observed durations and reconstructed known-model scores reported by the module.
```

Where do those seconds go? Roughly: flying the legs (a Very hard route is on the order of ~20 m of travel at ≤0.25 m/s), plus turning at each stop (often 75–180°), plus settling and the judge's 1-second hold per report, plus losses to disturbances. We will dissect this exactly with `time_breakdown.py` in Module 9.6 — for now just hold the intuition: **most of the budget is physics (moving and turning), and the rest is protocol (proving you're there)**.

---

## Step 5 — The code: where the competition lives in the repository

### 5.1 A 30-second ROS primer (full lesson in Module 3.1)

The robot's software world runs on **ROS** (Robot Operating System) — middleware that lets many small programs cooperate. Four words, one line each:

- **Node** — one program in the team of programs. *Analogy: one employee.* Our node is `krpc_user`.
- **Topic** — a named broadcast channel; anyone can listen, messages are not stored. *Analogy: a radio station.*
- **Service** — a request/reply call. *Analogy: a phone call — you ask, they answer, it's over.*
- **Action** — a long-running job you can monitor or cancel. *Analogy: dispatching a taxi — you get progress and a final result, and you can cancel the ride.*

### 5.2 The mission skeleton in `user_template.py`

Here is the actual flow of `__run_user_flow`, compressed to its spine (we will walk every line in Part 7):

```text
/ib2_user/start arrives                      ← the "go" signal (a topic)
  wait for the control + reporting servers
  course = /mission/get_checkpoints          ← service: fetch the museum map (JSON)
  wait until the judge is listening          ← judge_link.py readiness gate
  plan  = planner.plan_route_score(...)      ← choose subset + order to maximize score
  t0 = now;  call /event/mission_start       ← service: START THE OFFICIAL CLOCK
  for each checkpoint in the plan:
      fly there                              ← fanmode.py (our fans) or /ctl/command (JAXA)
      check our own pose with scorer.evaluate ← our private copy of the referee
      report via /event/checkpoint_passed    ← action: the judge's 1 s photo burst
  call /event/mission_finished               ← service: STOP THE CLOCK (goal hold)
```

The referee contacts, and the robot's eyes and hands:

| ROS name | Kind | Plain meaning |
|---|---|---|
| `/mission/get_checkpoints` | service | "Give me the map" — returns the course JSON |
| `/event/mission_start` | service | "I'm starting" — starts the judge's stopwatch |
| `/event/checkpoint_passed` | action | "Grade me at checkpoint N" — blocks during the 1 s hold, returns success + band |
| `/event/mission_finished` | service | "I'm done" — stops the clock, triggers the goal check |
| `/sensor_fusion/navigation` | topic | **The eyes**: pose + velocity broadcasts (0.1 s old) |
| `/ctl/command` | action | **Hand #1**: ask JAXA's built-in autopilot to move/hold |
| `/ctl/wrench` | topic | **Hand #2**: command the 8 fans directly (our custom controller) |



```{figure} ../_static/images/module-1.1/ros-interfaces.svg
:class: only-light
:alt: Mission orchestrator, navigation input, two alternative actuation paths and judge communication
:width: 100%

Simplified ROS interfaces; stock autopilot and direct fans are alternative control paths.
```

```{figure} ../_static/images/module-1.1/dark/ros-interfaces.svg
:class: only-dark
:alt: Mission orchestrator, navigation input, two alternative actuation paths and judge communication
:width: 100%

Simplified ROS interfaces; stock autopilot and direct fans are alternative control paths.
```

That last pair is the central architectural decision of the whole project: *ask the careful autopilot*, or *drive the fans yourself*. Phase 1 of the version history used Hand #1; Phase 2 built Hand #2. Everything in Parts 5–6 of this course serves that choice.

### 5.3 The game's objective, as four lines of Python

From `planner.py` — this function *is* the competition:

```python
def mission_score(n_passed, all_passed, finish_s, cp_points=10.0, goal_bonus=30.0, limit=300.0):
    """Official web score (decoded 2026-11-22 from three dashboard results):
    (10 per Lv3 checkpoint + 30 if every checkpoint passed) x (1 + (300 - T) / 300),
    with T measured from Mission Start."""
    return (cp_points * n_passed + (goal_bonus if all_passed else 0.0)) * (1.0 + (limit - finish_s) / limit)
```

Read it against Step 3's formula: `n_passed` = $N_{Lv3}$ (goal included), `all_passed` = $G$, `finish_s` = $T$, and the defaults encode the rulebook constants. When the route planner chooses which checkpoints to visit, it calls this function on every candidate plan and keeps the best. **The planner is literally maximizing the scoreboard.**

The same formula appears in `summarize_runs.py` (the analysis tool):

```python
score = (10 * lv3 + 30 * goal) * (1 + (300 - t) / 300.0) if t is not None else None
```

One objective, three places: the planner (decide), the summarizer (report), and the dashboard (observed reference). The reconstructed formula matched the measured examples; lower-grade scores and other untested conditions are not guaranteed.

### 5.4 The artifact

What actually gets submitted is small: **9 Python files, ~2,168 lines**, packed into `KongVong_v2.6.tar.gz`, written in **Python 3.6** (the robot's ROS Melodic environment requires it — no modern syntax allowed). The log records SHA256 hashes of the frozen packages. A space-robot competition entry is, in the end, a tarball of plain Python — and the difference between 26 points and 162 points lives entirely inside it.

---

## Step 6 — Case study: from 2/8 to 162 — what this competition actually rewards

**The baseline (E1, 2026-11-21, local simulator).** The team's starting program did the naive things: fly checkpoints **in list order** (zig-zagging across the module), a fixed **30 s timeout** per move, and **report immediately on arrival** without checking its own pose. Result: **2 of 8 checkpoints, no goal, 216.5 s**.

Score it with our formula (approximation — E1 ran under older judge rules, but the comparison is fair in spirit):
$B = 10 \times 2 = 20$; $M = 1 + (300-216.5)/300 = 1.2783$; Score ≈ **25.6 pt**. This assumes the two counted checkpoints map to the known Lv3 term.

**The endpoint (W12 Normal, v2.6, web simulator).** 8/8 Lv3, goal, 158.16 s → **162.0 pt**. A **6.3×** approximate score ratio; the modeled hardware did not change, but the test environments and judge versions differ.

**The middle of the story is the interesting part.** Look at three *perfect* Normal runs:

| Run | Version | Time | Score | What separated them |
|---|---|---|---|---|
| W0 | another team's program | 262.3 s | ≈123.8 | perfect, but slow (JAXA autopilot) |
| W2-N | our v1.5 | 256.0 s | 126.1 | perfect via planning + retries, still JAXA autopilot |
| W12-N | our v2.6 | 158.2 s | 162.0 | perfect **and fast**: custom fan control |



```{figure} ../_static/images/module-1.1/score-evolution.svg
:class: only-light
:alt: E1, W0, W2-N and W12-N scores reconstructed using the stated model
:width: 100%

Illustrative historical score comparison. E1 was a local run under older rules and is only approximately comparable.
```

```{figure} ../_static/images/module-1.1/dark/score-evolution.svg
:class: only-dark
:alt: E1, W0, W2-N and W12-N scores reconstructed using the stated model
:width: 100%

Illustrative historical score comparison. E1 was a local run under older rules and is only approximately comparable.
```

Three lessons encoded in that table:

1. **Accuracy and completeness come first.** Going from 2/8 to 8/8+goal is worth ~110 base points vs 20. No amount of speed rescues a run that misses checkpoints — the gate sees to that.
2. **Then speed is a real, measurable lever.** Among perfect runs, 104 seconds separated 126 from 162 — exactly $110/300$ pt per second, as the math promised. This is why Phase 2 (custom control) exists.
3. **The hidden fourth lever is reliability.** Read the version history and you find that most fixes are not about going faster: a judge that missed Mission Start (E6: a perfect flight scored *nothing*), a first move always pre-empted on the web (W1), a hard stop 0.4 s from killing a goal report (W2), gravity pulses and wall contacts (W6–W11), a slow judge collapsing a 148 s run into 281 s (the v2.6 audit). **Most engineering here is about not losing points you already earned.** That is what "industrial production readiness" looks like in miniature — and it is the soul of this repository.

---

## Step 7 — Labs and checkpoint

Do these before moving on. Solutions are at the bottom — attempt first.

### Lab A (required) — Compute the W12 scores by hand
Using only the formula and a calculator:
1. **Hard:** 10/10 Lv3 + goal, $T = 200.81$ s. Verify the logged **173.0 pt**.
2. **Very hard:** 12/12 Lv3 + goal, $T = 223.72$ s. Verify the logged **188.1 pt**.
3. Compute the pt-per-second slope for each level and confirm the 0.367 / 0.433 / 0.5 values from Step 3.

### Lab B (required, ~10 lines of Python) — Implement the objective yourself
Write `my_score(n_lv3, goal, t)` from scratch (no copying), then:
1. Check it against the three W12 rows.
2. **What-if 1:** Normal finished at 250 s instead of 158.16 s, still perfect. How many points did those ~92 seconds cost?
3. **What-if 2:** Normal missed exactly one checkpoint (7 Lv3, no goal) but finished at the *same* 158.16 s. What is the score, and what did that single miss cost in *actual* (multiplied) points?
4. Verify the miss cost equals $40 \times M$ exactly.

### Lab C (thought experiment) — Rank the levers
You may buy exactly one upgrade for a perfect Normal run at T = 158 s:
- (a) finish 20 s faster, or
- (b) recover one checkpoint you were about to skip (going 7/8-no-goal → 8/8-goal), at unchanged T.
Compute both gains. Which wins, and by roughly what factor? (This is the decision the v1.8 score-planner makes automatically.)

### Checkpoint quiz
1. What event starts the official clock $T$? What event stops it?
2. The goal checkpoint is worth 10 points like any other. What *extra* does it unlock, and under what condition?
3. A perfect Very hard run finishes at exactly $T = 300$. Score? What is the theoretical ceiling as $T \to 0$?
4. Why does one missed checkpoint cost more than 10 points? Give both mechanisms.
5. Name the two "hands" of the program and the one "eye", with their ROS names.
6. Why did the team build its own offline simulator instead of just practicing on the web?

---


### Interactive knowledge check

```{raw} html
<iframe src="../_static/interactive/module-1.1/checkpoint-quiz.html" title="Module 1.1 knowledge check" width="100%" height="530" style="border:0;" loading="lazy"></iframe>
<p><a href="../_static/interactive/module-1.1/checkpoint-quiz.html">Open the knowledge check as a standalone page</a>.</p>
```

### Solutions

**Lab A.**
1. Hard: $B=130$; $M = 1 + 99.19/300 = 1.33063$; $130 \times 1.33063 = 172.98 \to$ **173.0** ✓
2. Very hard: $B=150$; $M = 1 + 76.28/300 = 1.25427$; $150 \times 1.25427 = 188.14 \to$ **188.1** ✓
3. Slopes: $110/300=0.367$, $130/300=0.433$, $150/300=0.500$ pt/s.

**Lab B.**
2. $110 \times (1 + 50/300) = 128.33$; loss $= 162.0 - 128.3 \approx$ **33.7 pt** (≈ 92 s × 0.367).
3. $70 \times 1.4728 = 103.10$; loss $= 162.0 - 103.1 =$ **58.9 pt**.
4. $40 \times 1.4728 = 58.91$ ✓ — the gate loss, amplified by the multiplier.

**Lab C.** At exactly 158 s, $M=1+142/300=1.47333$. (a) $110 \times 20/300=7.33$ points saved for an already-perfect mission. (b) $40 \times 1.47333=58.93$ points gained when the missing counted Lv3 and completion bonus are both restored. **Completeness wins by approximately 8× in this comparison.** These are marginal gains from the respective stated starting conditions, not two plans with the same initial base score.

**Quiz.** 1. Mission Start; Mission Finish. 2. The 30-pt bonus, only if *every* checkpoint passed. 3. $150 \times 1.0 = 150$; ceiling $150 \times 2 = 300$. 4. Lose its 10 pt **and** the 30-pt gate (40 base), then the multiplier scales the loss. 5. Hands: `/ctl/command` (JAXA autopilot), `/ctl/wrench` (direct fans); eye: `/sensor_fusion/navigation`. 6. Web tickets are scarce (~120/month) and noisy (±15 pt pulse luck); a validated offline simulator allows thousands of paired, controlled experiments — web runs confirm, they don't explore.

---

## Running glossary (Appendix A entries added today)

| Term | Plain English |
|---|---|
| Kibo-RPC | JAXA's competition: student code flies a real robot on the ISS |
| Int-Ball2 | JAXA's free-flying camera robot; melon-sized, 3.2 kg, 8 fans (in the sim model) |
| AR marker | A printed tag the camera can locate; each defines a checkpoint 0.5 m in front of it |
| Checkpoint / goal | A hover-and-aim target; the goal is the mandatory final one |
| Judge | The referee program that grades reports and keeps the clock |
| Lv3 | Top accuracy grade (≤0.10 m, ≤10°) — details next module |
| Mission Start / Finish | The events that start/stop the official stopwatch |
| Microgravity | Everything floats; inertia remains; stopping is the hard part |
| Node / topic / service / action | ROS: employee / radio broadcast / phone call / taxi dispatch |
| Hand-back / fan mode | (Preview) giving control to JAXA's autopilot vs driving the fans ourselves |

---

## What's next

**Module 1.2 — The rules that dictate every design decision.** We will open the judge's rulebook properly: the Lv3/Lv2/Lv1 band tables, the 1-second hold and its "worst frame counts" sampling, the re-report rules, and the marginal-value analysis that killed several tempting ideas (like aiming for Lv1 to fit everything). By the end of it, the strict goal rule will feel less like a rule and more like a *personality* — one that explains half the code you've uploaded.

A teaser to carry with you: *the judge grades you from ~30 samples per second for one second after you report. You report at distance 0.09 m — inside Lv3's 0.10 m. Are you safe?* Bring your answer to the next lesson.

