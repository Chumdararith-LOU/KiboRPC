# Module 1.1 — What is Kibo-RPC?

*Lesson 1: The competition, the robot, the mission, and why software alone moved the score from approximately 26 to 162 points.*

**Source and scope:** This lesson summarizes the team-provided Module 1.1 notes. Hardware values, competition details, experiment results, and the decoded scoring model come from that source and are not independently verified against JAXA; timing behavior and lower-grade values remain qualifications, not universal official rules.

| Field | Content |
|---|---|
| **Track** | Master |
| **Prerequisites** | None — this is the front door |
| **Estimated time** | 60–90 minutes (read slowly, do the labs) |
| **Files we touch** | `KiboRPC 7th — Technical Report v1.0 to v2.6.md` (§1–2), `kibo-rpc-experiment-log.md` (scoreboard, E1, W12), `planner.py` (`mission_score`), `user_template.py` (mission skeleton), `summarize_runs.py` (score line) |

**By the end of this module you will be able to:**

1. Explain what Kibo-RPC is, what Int-Ball2 is, and what a mission consists of — to someone who has never heard of any of it.
2. State the score formula from memory, define every symbol in it, and compute a real run's score by hand.
3. Name the three levers that earn points, plus the fourth hidden lever (reliability) that protects them.
4. Locate the mission's skeleton in `user_template.py` and the game's objective in `planner.py`.
5. Explain the four-stage competition funnel and why it forced the team to build its own offline simulator.

The central principle of this entire module is:

> Same robot, same microgravity, same rules — yet software alone took the team from 2 of 8 checkpoints (~26 points) to 12 consecutive perfect web runs averaging 174.4 points.

*(The E1 baseline and W12 web endpoint ran under different test conditions and judge versions, so treat that jump as historical engineering progress rather than a strictly controlled single-variable experiment.)*

---

## 1. Meet the competition in five plain ideas

**Kibo-RPC** stands for **Kibo Robot Programming Challenge**, run by **JAXA** (the Japan Aerospace Exploration Agency). This repository is from the **7th edition**.

You write a computer program. It runs next to a real floating robot inside **Kibo**, the Japanese module of the **International Space Station (ISS)**. Once the start signal arrives, your code flies the robot alone and finishes inside **5 minutes**.

Nobody touches a joystick. Nobody sends live corrections. Your code *is* the pilot.

```{raw} html
<div class="hb-card">
  <div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12h8M12 8v8"/></svg></div><div><b>1. Autonomous flight</b><p>After the start signal, the program makes every decision with no human in the loop.</p></div></div>
  <hr>
  <div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2"/><path d="M12 2v3M12 19v3"/></svg></div><div><b>2. Int-Ball2</b><p>JAXA's free-flying camera ball — no wheels, no legs, no rails — used to film astronaut work inside Kibo.</p></div></div>
  <hr>
  <div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 16c4-8 14-8 18 0"/><circle cx="12" cy="10" r="2.5"/></svg></div><div><b>3. Microgravity</b><p>Apparent weight vanishes, but mass and inertia stay. Whatever speed you build up, you must actively cancel.</p></div></div>
  <hr>
  <div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="8" y="8" width="8" height="8"/></svg></div><div><b>4. AR-marker checkpoints</b><p>Printed square tags sit on Kibo's walls. Each checkpoint hovers 0.5 m straight out from its tag.</p></div></div>
  <hr>
  <div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 13V8M9 2h6"/></svg></div><div><b>5. The judge and 5-minute clock</b><p>A referee program grades each checkpoint report, validates the final goal, and times the run out of 300 seconds.</p></div></div>
</div>
```

Watch out for one classic misunderstanding right at the start:

- *Misconception:* "Microgravity means zero mass, so the robot stops as soon as you switch off the fans."
- **Correction:** **Microgravity removes apparent weight, not mass or inertia.** The robot still resists being pushed and still keeps drifting until an opposing force stops it. That single fact makes *stopping* the hardest part of flying.

---

## 2. Analogy — The floating museum game

Imagine a museum hall where you fly a tiny camera drone.

- Numbered paintings hang on the walls — the **AR markers** (square tags a camera can recognize and locate).
- Half a meter in front of each painting floats an invisible spot — the **checkpoint**.
- To collect a painting, you hover on its spot, aim your lens straight at it, stay still, and shout *"Painting 7, done!"* — the **report**.
- A referee beside you takes a rapid burst of photos for **one second**. One blurry frame lowers your grade.
- One painting is the grand finale — the **goal**, always visited last. Collect *every* painting to unlock a big bonus.
- A **5-minute stopwatch** runs. Finish earlier to multiply your score.

Every analogy has a limit. Here is where the museum game stops being true:

| Museum game | Kibo-RPC reality | Why it's harder |
|---|---|---|
| Drones fight gravity with lift; wheeled carts stop via friction | **Microgravity**: nothing settles down by itself | Every bit of speed you gain, you must actively brake away |
| A drone has strong propellers | **8 tiny fans**, 0.06 N each | Accelerates more gently than a shopping cart pushed by a toddler |
| Motion capture knows where you are now | Camera localization is **0.1 s delayed** and slightly biased | You steer using where you *were*, not where you *are* |
| The hall air is calm | The web simulator injects **gravity pulses** and walls are solid | The room itself can shove you mid-photo |
| Practice runs are unlimited | Official web runs use **scarce tickets** (~120/month) | You must build an offline practice simulator to explore safely |

---

## 3. What is a checkpoint and where can the robot fly?

### 3.1 Anatomy of one checkpoint

A course is a list of checkpoints. Each entry gives:

- a **position** `[x, y, z]` in meters where the robot's center must hover;
- a **target attitude** (orientation) so the camera points at the marker without tilting sideways;
- the **marker position** the camera must face;
- **accuracy bands** — the grading limits (full rules in Module 1.2; the top grade **Lv3** requires **≤ 0.10 m** position error and **≤ 10°** angle error).

```{raw} html
<div class="hb-card">
  <div class="hb-title">Checkpoint geometry — 0.5 m standoff and camera aim</div>
  <img class="hb-diagram" src="../_static/images/module-1.1/checkpoint-geometry.svg" alt="Top view of Int-Ball2 hovering inside the Lv3 checkpoint circle 0.5 metres in front of a wall AR marker while aiming its camera cone within 10 degrees">
  <p class="hb-caption">A checkpoint requires arrival, orientation, stabilization, and reporting. Schematic, not to scale.</p>
</div>
```

### 3.2 Course difficulties and the safe corridor

The robot begins **docked** at `[0.2, 0, 0]`, facing along `+x` with zero rotation. Coordinates live in `iss_body` — simply the station's own ruler, where no axis means physical "up."

| Difficulty | Checkpoints (goal included) | Ordinary stops + goal |
|---|---:|---:|
| Easy | 6 | 5 + 1 |
| Normal | 8 | 7 + 1 |
| Hard | 10 | 9 + 1 |
| Very hard | 12 | 11 + 1 |

The modeled flyable **safe area** is a narrow box:

- `x`: **0.2 to 7.0 m** (about 6.8 m long)
- `y`: **−0.8 to 0.85 m** (about 1.65 m wide)
- `z`: **0.0 to 1.68 m** (about 1.68 m tall)

Picture a narrow hallway with a melon-sized ball floating down the middle.

```{raw} html
<div class="hb-card">
  <div class="hb-title">Safe-area corridor — watch the goal's 11 cm clearance</div>
  <img class="hb-diagram" src="../_static/images/module-1.1/safe-area.svg" alt="Side view of the modeled Kibo safe-area corridor from x 0.2 to 7.0 metres and z 0.0 to 1.68 metres showing the dock, illustrative checkpoints, and the goal only 11 centimetres above the deck">
  <p class="hb-caption">Modeled safe-area bounds; checkpoint dots are illustrative, not a generated competition course.</p>
</div>
```

Look closely at the **Goal** label on the right. Ordinary checkpoints sit 0.5 m from walls, but the goal leaves only **~11 cm between the robot's skin and the deck**. A push of half a meter can slam the ball into the station — and a ball that bumps a wall starts spinning.

---

## 4. Feel the robot — Hardware numbers at human scale

Before reading a line of control code, put the simulator's hardware numbers on a human scale.

| Quantity | Value (sim model) | Human-scale comparison |
|---|---|---|
| Mass | **3.216 kg** | A 3-litre bottle of water, plus a bit |
| Body radius | **0.100 m** (20 cm across) | A cantaloupe melon |
| Fans | **8**, max **0.06 N** each | Weight of **6 grams** on Earth — six 1-yen coins |
| Strongest push (±x nose) | **0.181 N** total | Gives $a = 0.181 / 3.216 \approx$ **0.056 m/s²** |
| Weakest diagonal push | **0.071 N** total | Gives $a = 0.071 / 3.216 \approx$ **0.022 m/s²** |
| Cruise speed cap | **0.25 m/s** | ~**6× slower** than a stroll (~1.4 m/s) |

Feel how gentle that push is. Suppose we ignore the 0.25 m/s software cap and ask how long constant nose thrust needs to reach walking pace (`1.4 m/s`):

$$
t = \frac{v}{a}
$$

$$
t = \frac{1.4}{0.056} \approx 25\text{ s}
$$

Twenty-five seconds just to reach a casual walk.

```{raw} html
<div class="hb-card">
  <div class="hb-title">Why small disturbances hit so hard</div>
  <img class="hb-diagram" src="../_static/images/module-1.1/robot-specifications.svg" alt="Horizontal bar chart comparing Int-Ball2 nose push 0.181 newtons, weakest diagonal 0.071 newtons, and single fan 0.060 newtons against a 0.140 newton web gravity pulse">
  <p class="hb-caption">Conceptual comparison from simulator constants; not a hardware blueprint. In Module 2.7 you will see how a 0.14 N web pulse is roughly twice the robot's weakest push.</p>
</div>
```

Read those middle two bars twice. The web simulator can shove the robot with **0.14 N** — *twice as hard* as Int-Ball2 can push back along its weakest direction (**0.071 N**).

---

## 5. The score formula — The entire game in one line

Decoded by the team from three official dashboard results (matching to within 0.1 pt):

$$
\text{Score} = \underbrace{\big(10 \cdot N_{Lv3} + 30 \cdot G\big)}_{\text{base points } B} \times \underbrace{\Big(1 + \frac{300 - T}{300}\Big)}_{\text{time multiplier } M}
$$

Notice there are three scoring levers — plus a fourth hidden lever that protects them:

```{raw} html
<div class="hb-grid">
  <div class="hb-panel"><span class="hb-badge blue">Lever 1</span><p><b>Accuracy (<i>N</i><sub>Lv3</sub>)</b><br>10 base points per Lv3 checkpoint, goal included.</p></div>
  <div class="hb-panel"><span class="hb-badge green">Lever 2</span><p><b>Completeness (<i>G</i>)</b><br>+30 base points if every checkpoint passes and the goal validates.</p></div>
  <div class="hb-panel"><span class="hb-badge orange">Lever 3</span><p><b>Speed (<i>T</i>)</b><br>Multiplies every earned point by <i>M</i> = 1 + (300 &minus; <i>T</i>)/300.</p></div>
  <div class="hb-panel"><span class="hb-badge">Hidden Lever 4</span><p><b>Reliability</b><br>Not a term in the formula — it stops crashes, races, and pulses from wiping out points you already earned.</p></div>
</div>
```

Every symbol defined:

| Symbol | Meaning | Plain English |
|---|---|---|
| $N_{Lv3}$ | Counted Lv3 checkpoints — **goal included** | How many paintings you collected at top grade |
| $G$ | `1` if **every** checkpoint passed and goal validated, else `0` | The all-or-nothing completion switch |
| $T$ | Judge's mission time in seconds (Mission Start → Mission Finish) | The stopwatch reading |
| `300` | Mission time limit in seconds | 5 minutes |
| `10`, `30` | Points per Lv3 checkpoint; completion bonus | The prize values |

Three properties worth remembering cold:

1. **The multiplier runs from 1.0 to 2.0.** Finish at $T = 300$ and $M = 1.0$. Finish instantaneously (mathematical limit only) and $M = 2.0$. Speed can *double* your score.
2. **Score is linear in time.** Expand $\text{Score} = 2B - \frac{B}{300}T$. Every second saved is worth exactly **$B/300$ points**:
   - Normal ($B = 110$): **0.367 pt/s**
   - Hard ($B = 130$): **0.433 pt/s**
   - Very hard ($B = 150$): **0.500 pt/s**
3. **The completion gate is brutal.** Skip one checkpoint and you lose its 10 points *and* the 30-point bonus (**40 base points**). Then the multiplier amplifies the loss: at W12 Normal's finish time, $40 \times 1.4728 \approx$ **58.9 actual points**.

**One honest caveat:** point values for lower grades (Lv2, Lv1) were **never observed** on the dashboard. The team optimizes what can be measured (Lv3 counts) and keeps Lv1/Lv2 values on the question list for JAXA.

```{raw} html
<div class="hb-card">
  <div class="hb-title">Perfect mission score versus finishing time</div>
  <img class="hb-diagram" src="../_static/images/module-1.1/score-versus-time.svg" alt="Line chart of perfect mission score versus mission duration from 0 to 300 seconds for Normal 8-checkpoint, Hard 10-checkpoint, and Very hard 12-checkpoint courses">
  <p class="hb-caption">Each line's slope is minus base points divided by 300. Zero seconds is a mathematical ceiling only, not a feasible run.</p>
</div>
```

---

## 6. Worked example — Computing W12 Normal by hand

From the experiment log, **W12 Normal (v2.6)** scored **8/8 Lv3, goal yes, T = 158.16 s**.

1. Base points:

$$
B = 10 \times 8 + 30 = 110
$$

2. Time remaining:

$$
300 - 158.16 = 141.84\text{ s}
$$

3. Time multiplier:

$$
M = 1 + \frac{141.84}{300} = 1.4728
$$

4. Final score:

$$
\text{Score} = 110 \times 1.4728 = 162.008 \approx 162.0\text{ pt}
$$

That matches the logged dashboard value to within rounding.

### Interactive score calculator

Try dropping one checkpoint or dragging the finish time slider. Watch how fast the 30-point bonus cliff swallows dozens of seconds of speed.

```{raw} html
<iframe class="hb-frame" src="../_static/interactive/module-1.1/score-calculator.html" title="Interactive mission score calculator" width="100%" height="640" style="border:0;" loading="lazy"></iframe>
```

---

## 7. Where do the 300 seconds actually go?

Think of 300 seconds as your entire wallet. Here is how W12 spent it:

| Level | Checkpoints | Judge time | Share of 300 s | Score |
|---|---|---:|---:|---:|
| Normal | 8/8 Lv3 + goal | 158.2 s | 53% | 162.0 pt |
| Hard | 10/10 Lv3 + goal | 200.8 s | 67% | 173.0 pt |
| Very hard | 12/12 Lv3 + goal | 223.7 s | 75% | 188.1 pt |

```{raw} html
<div class="hb-card">
  <div class="hb-title">Time spent out of the 300-second mission wallet</div>
  <img class="hb-diagram" src="../_static/images/module-1.1/w12-time-budget.svg" alt="Horizontal bar chart showing W12 v2.6 elapsed times for Normal 158.2 seconds, Hard 200.8 seconds, and Very hard 223.7 seconds against the dashed 300-second limit">
  <p class="hb-caption">Observed web durations and reconstructed known-model scores from the team log.</p>
</div>
```

Where did those seconds go? Roughly: flying ~20 m of legs at ≤0.25 m/s, turning 75–180° at each stop, settling for the judge's 1-second hold, and recovering from gravity pulses. Most of the budget is **physics** (moving and turning); the rest is **protocol** (proving you are still).

### 7.1 The clock subtlety

In the observed web dashboard, $T$ starts at the **Mission Start event** (`/event/mission_start`) — *not* at the earlier start signal and *not* at undock.

A 12-second startup delay once cost the team an entire checkpoint under the old assumption, triggering the v1.8 planner rewrite. Whether the official preliminary round uses the exact same clock origin remains an open question to JAXA.

---

## 8. The exam ladder — Why the team built its own simulator

Think of development as climbing a four-step exam ladder:

1. **Homework** — the local Docker Gazebo simulator on your computer. Free and unlimited, though some web disturbances are missing.
2. **Mock exams** — the JAXA web simulator. Realistic, but tickets are scarce (~120/month) and each run is noisy (±15 pt swing from random pulses).
3. **Preliminary round** — **10 official simulator runs** on your submitted program. This ranks teams.
4. **ISS final** — if selected, your code (with revisions early March–mid April 2027 in this edition) flies the real Int-Ball2 aboard the ISS.

```{raw} html
<div class="hb-card">
  <div class="hb-title">Why you explore offline and confirm online</div>
  <img class="hb-diagram" src="../_static/images/module-1.1/competition-funnel.svg" alt="Four-stage funnel diagram moving from free local Gazebo homework to scarce JAXA web simulator runs, 10 official preliminary runs, and the conditional ISS final">
  <p class="hb-caption">Each stage serves a different purpose: explore rapidly offline, confirm sparingly on the web.</p>
</div>
```

Because official final rules were not fully locked — such as whether direct fan control is allowed on real hardware — the code keeps a single switch (`FAN_MODE = False`) that falls back to JAXA's conservative autopilot. That is engineering under rule uncertainty.

---

## 9. How the software talks to the robot (30-second ROS primer)

The robot's software runs on **ROS** (Robot Operating System), which connects small cooperative programs. Four words explain all of it:

| ROS term | Plain English | Daily-life analogy |
|---|---|---|
| **Node** | One program in the team (ours is `krpc_user`) | One employee |
| **Topic** | Named broadcast channel; messages are not stored | Radio station |
| **Service** | Quick request/reply call | Phone call |
| **Action** | Long job with progress, result, and cancel | Taxi dispatch |

Here are every referee contact, the robot's eyes, and its two hands:

| ROS name | Kind | Plain meaning |
|---|---|---|
| `/mission/get_checkpoints` | service | Fetch the course JSON ("give me the map") |
| `/event/mission_start` | service | Start the judge's stopwatch |
| `/event/checkpoint_passed` | action | Request grading at checkpoint N (blocks during the 1 s hold) |
| `/event/mission_finished` | service | Stop the clock and trigger goal validation |
| `/sensor_fusion/navigation` | topic | **Eyes**: pose + velocity broadcasts (0.1 s delayed) |
| `/ctl/command` | action | **Hand #1**: JAXA's built-in autopilot |
| `/ctl/wrench` | topic | **Hand #2**: direct commands to the 8 fans |

```{raw} html
<div class="hb-card">
  <div class="hb-title">One node, one pair of eyes, and two alternative hands</div>
  <img class="hb-diagram" src="../_static/images/module-1.1/ros-interfaces.svg" alt="Architecture diagram connecting the central krpc_user node to the Judge services, the 0.1-second-delayed navigation topic, and two alternative control outputs: /ctl/command and /ctl/wrench">
  <p class="hb-caption">Stock autopilot (/ctl/command) and direct fans (/ctl/wrench) are mutually exclusive control paths. Full ROS lesson in Part 1 Module 1.4.</p>
</div>
```

Choosing between Hand #1 (careful autopilot) and Hand #2 (drive the fans yourself) is the central architectural fork of the entire repository.

---

## 10. Inside the code — Mission skeleton and score function

Here is the spine of `__run_user_flow` in `user_template.py` (simplified to the lines that matter):

```text
/ib2_user/start arrives                      ← the "go" signal (topic)
  wait for control + reporting servers
  course = /mission/get_checkpoints          ← service: fetch the map (JSON)
  wait until judge is listening              ← judge_link.py readiness gate
  plan   = planner.plan_route_score(...)     ← pick subset + order for max score
  t0 = now; call /event/mission_start        ← service: START THE OFFICIAL CLOCK
  for each checkpoint in plan:
      fly there                              ← fanmode.py or /ctl/command
      check pose with scorer.evaluate        ← private copy of the judge
      report via /event/checkpoint_passed    ← action: judge's 1 s photo burst
  call /event/mission_finished               ← service: STOP THE CLOCK (goal hold)
```

And the entire game objective lives in four lines of `planner.py`:

```python
def mission_score(n_passed, all_passed, finish_s, cp_points=10.0, goal_bonus=30.0, limit=300.0):
    """Official web score (decoded 2026-11-22 from three dashboard results):
    (10 per Lv3 checkpoint + 30 if every checkpoint passed) x (1 + (300 - T) / 300),
    with T measured from Mission Start."""
    return (cp_points * n_passed + (goal_bonus if all_passed else 0.0)) * (1.0 + (limit - finish_s) / limit)
```

The exact same formula reports run summaries in `summarize_runs.py`:

```python
score = (10 * lv3 + 30 * goal) * (1 + (300 - t) / 300.0) if t is not None else None
```

One objective, three places: **decide** (`planner.py`), **report** (`summarize_runs.py`), and **reference** (observed web dashboard).

**What actually gets submitted?** Just **9 Python files (~2,168 lines)** packed into `KongVong_v2.6.tar.gz` — written in **Python 3.6** because the robot's ROS Melodic stack requires it, with SHA-256 hashes tracking frozen builds.

---

## 11. Real case study — From 2/8 (~26 pt) to 162 pt

- **Symptom:** The starting baseline (**E1**, 2026-11-21, local simulator) flew checkpoints in raw list order, waited up to 30 s per leg, and reported immediately without checking its own pose. It finished with **2 of 8 checkpoints, no goal, in 216.5 s**.
- **Arithmetic:** Approximate score (assuming the two counted checkpoints map to Lv3 under newer rules):

$$
B = 10 \times 2 = 20
$$

$$
M = 1 + \frac{300 - 216.5}{300} = 1.2783
$$

$$
\text{Score} \approx 20 \times 1.2783 = 25.6\text{ pt}
$$

- **Before and after on Normal courses:**

| Run | Version | Finish time | Score | What separated them |
|---|---|---:|---:|---|
| E1 | baseline (local*) | 216.5 s | ~25.6 pt | 2/8, zig-zag order, report without checking |
| W0 | other team | 262.3 s | ~123.8 pt | Perfect 8/8 + goal, slow JAXA autopilot |
| W2-N | our v1.5 | 256.0 s | 126.1 pt | Perfect via planning + retries, JAXA autopilot |
| W12-N | our v2.6 | 158.2 s | 162.0 pt | Perfect **and fast**: custom fan control |

```{raw} html
<div class="hb-card">
  <div class="hb-title">Score jump from baseline to v2.6 (Normal course)</div>
  <img class="hb-diagram" src="../_static/images/module-1.1/score-evolution.svg" alt="Horizontal bar chart comparing Normal-course scores: E1 baseline 25.6 points, W0 other team 123.8 points, W2-N v1.5 126.1 points, and W12-N v2.6 162.0 points">
  <p class="hb-caption">*E1 was a local run under older judge rules, so the comparison is illustrative rather than strictly controlled.</p>
</div>
```

- **Resolution:** Three distinct fixes mattered in order: first completeness (2/8 → 8/8+goal adds ~90 base points), second speed (custom fans saved ~98 s over v1.5 for +35.9 pt), and third **reliability** — fixing a judge that missed Mission Start (**E6**: perfect flight scored 0), a preempted first move (**W1**), a hard stop 0.4 s from killing the goal (**W2**), pulses and wall bumps (**W6–W11**), and a slow-judge audit (`148 s → 281 s` in **v2.6**).
- **Lesson:** *Completeness buys the big jump, speed multiplies it, and reliability stops you from losing points you already earned.*

---

## 12. Labs — Practice the numbers yourself

Work each task on paper or in Python before clicking **Reveal answer** below.

- **Lab A (required) — Hand-compute W12:**
  1. Hard: `10/10 Lv3 + goal`, `T = 200.81 s`. Verify the logged **173.0 pt**.
  2. Very hard: `12/12 Lv3 + goal`, `T = 223.72 s`. Verify the logged **188.1 pt**.
  3. Confirm the `B/300` slopes: `0.367 / 0.433 / 0.500 pt/s`.
- **Lab B (required, ~10 lines of Python) — Code `my_score(n_lv3, goal, t)`:**
  1. What-if 1: Normal stays perfect (`8/8 + goal`) but finishes at `250 s` instead of `158.16 s`. Points lost?
  2. What-if 2: Normal misses one checkpoint (`7 Lv3`, no goal) at the *same* `158.16 s`. Score and exact loss `40 × M`?
- **Lab C (thought experiment) — Rank the levers:**
  At `T = 158 s` on Normal, compare **(a)** finishing 20 s faster on an already-perfect run vs. **(b)** recovering the last missed checkpoint and completion bonus at the same `T`. Which wins, and by roughly what factor?

```{raw} html
<iframe class="hb-frame" src="../_static/interactive/module-1.1/labs-reveal.html" title="Module 1.1 Labs reveal answers" width="100%" height="580" style="border:0;" loading="lazy"></iframe>
```

---

## 13. Checkpoint quiz

Test all six core takeaways before moving to Module 1.2.

```{raw} html
<iframe class="hb-frame" src="../_static/interactive/module-1.1/checkpoint-quiz.html" title="Module 1.1 knowledge check" width="100%" height="520" style="border:0;" loading="lazy"></iframe>
```

---

## 14. Final cheat sheet

| Category | Key fact or formula |
|---|---|
| Course sizes | Easy `6` · Normal `8` · Hard `10` · Very hard `12` (goal included) |
| Safe corridor | `x ∈ [0.2, 7.0]` · `y ∈ [−0.8, 0.85]` · `z ∈ [0.0, 1.68]` m |
| Hardware (sim) | Mass `3.216 kg` · diameter `20 cm` · `8 × 0.06 N` fans · nose `0.181 N` · weakest `0.071 N` |
| Score formula | `Score = (10 · N_Lv3 + 30 · G) × (1 + (300 − T) / 300)` |
| Time slope | `0.367` (Normal) · `0.433` (Hard) · `0.500` (Very hard) pt/s |
| Control fork | `/ctl/command` (JAXA autopilot) vs `/ctl/wrench` (direct 8 fans) |
| Eyes | `/sensor_fusion/navigation` (0.1 s delayed) |
| Submission | 9 Python 3.6 files (~2,168 lines) in `KongVong_v2.6.tar.gz` |

---

## 15. Running glossary

| Term | Plain English |
|---|---|
| Kibo-RPC | JAXA's competition where student code flies a real robot on the ISS |
| Int-Ball2 | JAXA's free-flying camera robot; melon-sized, 3.2 kg, 8 fans (sim model) |
| AR marker | Printed square tag the camera locates; checkpoint sits 0.5 m in front of it |
| Checkpoint / goal | Hover-and-aim target; the goal is the mandatory final one |
| Judge | Referee program that grades reports and keeps the stopwatch |
| Lv3 | Top accuracy grade (`≤ 0.10 m`, `≤ 10°`) — full rules next module |
| Mission Start / Finish | Events that start and stop the observed web scoring clock |
| Microgravity | Apparent weight disappears; inertia remains; stopping is the hard part |
| Node / topic / service / action | ROS: employee / radio broadcast / phone call / taxi dispatch |
| Hand-back / fan mode | Using JAXA's autopilot vs driving the 8 fans directly |

---

## 16. What's next

**Module 1.2 — The Rules That Dictate Every Design Decision.** We open the judge's rulebook properly: the Lv3/Lv2/Lv1 grading tables, the 1-second hold and its "worst frame counts" rule, one-shot locking, and why aiming for Lv1 is usually a trap.

A teaser to carry with you: *the judge grades you from ~30 samples per second for one second after you report. You report at distance 0.09 m — inside Lv3's 0.10 m. Are you safe?*

When you've finished Labs A–C and the quiz, move on to **Module 1.2**.
