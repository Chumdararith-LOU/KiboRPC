# Module 5.4 — Testing, Simulation and Forensic Tools

In the last lesson, you made the program survive a hostile simulator.

But how do you know a fix worked? A web run costs a ticket, and luck moves the score. This one module covers 9.1 to 9.6.

In this lesson, you will learn **how to test cheaply, how to read what happened, and how far to trust each number.**

The most important principle of this module is:

> A number is evidence only when you know how wrong it can be.

```{raw} html
<div class="p9-card"><div class="p9-title">A known answer to test against</div><img class="p9-photo" src="../_static/images/part-9/photos/test-marker.jpg" alt="A grey photograph of a printed square marker on an office wall, labelled Tag number 002, do not touch, with four small target circles around it." loading="lazy" style="max-width:420px"><p class="p9-caption">A printed tag used as test data for camera code. From <a href="https://github.com/nasa/astrobee">NASA’s Astrobee flight software</a> (Apache 2.0), cropped. The file name suggests 2014.</p></div>
```

**You need:** Parts 1 to 8.

**Take it in three sittings:** sections 2 to 6, then 7 to 10, then 11 to 16.

**Where the answers come from:** results and code come from the lesson notes. We did **not** have your test files, tools or logs.

We checked arithmetic with **small models**, ran the printed shell commands on stand-in data, and read JAXA's and ROS's public code.

## 1. The problem: evidence is expensive

You have four places to test. Each answers a different question.

```{raw} html
<div class="p9-card"><div class="p9-title">Four places to test</div><img class="p9-diagram" src="../_static/images/part-9/layers.svg" alt="Four boxes in order of cost: rule tests in seconds, the fake world with a simple body in seconds, the fake world with physics in about half a minute, then Gazebo or the web in minutes." loading="lazy"></div>
```

The first three are free of tickets. The last one is the real exam.

After a run, you have files. A rosbag, some logs, and a file of poses. Turning them into a cause is the other half of this lesson.

**Your challenge:** one file holds about 190 pose lines a second, with no times at all. When did line 5,000 happen?

Keep your guess. Section 3 shows the trick.

## 2. Meet the six characters

Picture a team that investigates accidents.

```{raw} html
<div class="p9-card"><div class="p9-person"><svg class="p9-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/></svg><div><b>1. The Clock Maker</b><p>Gives an undated file its times.</p></div></div><hr><div class="p9-person"><svg class="p9-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 4l6 6M11 7l6 6M15 9l-9 9M3 21h9"/></svg><div><b>2. The Mock Judge</b><p>Rehearses with the real rules.</p></div></div><hr><div class="p9-person"><svg class="p9-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="5" r="2.5"/><path d="M12 8v6M5 9l7 2 7-4M12 14l-5 6M12 14l6 4"/></svg><div><b>3. The Stunt Double</b><p>A fake world that takes the falls.</p></div></div><hr><div class="p9-person"><svg class="p9-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v16M5 7h14M5 7l-3 6h6zM19 7l-3 6h6zM8 20h8"/></svg><div><b>4. The Umpire</b><p>Says whether a change really helps.</p></div></div><hr><div class="p9-person"><svg class="p9-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16v11H4zM4 11h16M9 7V4h6v3"/></svg><div><b>5. The Black Box Reader</b><p>Finds who did what, and when.</p></div></div><hr><div class="p9-person"><svg class="p9-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v4M8 21l4-13 4 13M9 17h6"/><circle cx="12" cy="4" r="1.5"/></svg><div><b>6. The Surveyor</b><p>Says how wrong a number can be.</p></div></div></div>
```

**Where the picture stops:** a real crash happens once. Your crashes can be replayed, as often as you like.

## 3. Character 1: The Clock Maker

### 3.1 Picture it

You find a diary with no dates. Another notebook says where the writer was, and when. Match the places, and the diary gets its dates.

### 3.2 The rule

Two files record the same flight.

| File | Times | Lines |
|---|---|---|
| `ib2.log` | yes | few |
| `localization_history.txt` | no | many |

Each timed line becomes an **anchor**. Find the nearest position in the big file, searching forward only.

```python
# Simplified from the source notes
anchors, idx = [], 0
for t, p in ib2:
    idx = find(p, idx)   # never go back
    anchors.append((t, idx))

first, last = anchors[0], anchors[-1]
rate = ((last[1] - first[1])
        / (last[0] - first[0]))
t_first = first[0] - first[1] / rate
```

```{raw} html
<div class="p9-card"><div class="p9-title">Borrowing a clock</div><img class="p9-diagram" src="../_static/images/part-9/anchors.svg" alt="Five timed points joined by arrows to places in a long untimed line. Only the first and the last, drawn in blue, set the rate." loading="lazy"></div>
```

Then every line has a time:

$$t(i) = t_{\text{first}} + \frac{i}{\text{rate}}$$

The big assumption: **the lines are evenly spaced in time.**

### 3.3 Work the case

Say the first line is at 12.0 s and the rate is 190.

$$12 + 5000 \div 190 = 38.3\ \text{s}$$

Now drop some lines from the middle of the file. Watch what happens to the times.

```{raw} html
<iframe class="p9-frame" title="A gap in the file" src="../_static/interactive/part-9/clock.html" height="700" loading="lazy"></iframe>
```

Both ends still look perfect. The middle is wrong.

### 3.4 The surprise

**The fit uses only the first and last anchor.** Every anchor in between is thrown away.

In our made-up flights, 59 of 4,000 anchors landed wrong by over 50 ms. The fit never moved. A bad first or last anchor would move everything.

**A small correction to the source notes:** uniform spacing is not the only assumption. Both files must record the **same pose stream**, and `ib2.log` and `judge.log` must share a clock.

**A small correction to the source notes:** they say that on a still robot "the first match wins". That is true for identical lines. With noisy lines, our wrong anchors were more often **late**.

One more trap: the search looks 4,000 lines ahead, about 21 s at 190 Hz. With anchors 25 s apart, our model's times were off by up to 39 s.

The notes also report two rates, 10 Hz and about 190 Hz. Print the fitted rate for every run.

## 4. Character 2: The Mock Judge

### 4.1 Picture it

A lawyer rehearses with the real judge, not a guess about the judge.

`test_offline.py` loads JAXA's real `judge.py` with no ROS installed.

### 4.2 The rule: four tricks

```{raw} html
<div class="p9-card"><div class="p9-title">Four tricks</div><img class="p9-diagram" src="../_static/images/part-9/stubs.svg" alt="Four boxes. Fake modules get past imports, fake classes get past named imports, a fake clock gets past time calls, and a run name skips the main block." loading="lazy"></div>
```

```python
# Simplified from the source notes
for name in ("rospy", "geometry_msgs",
             "geometry_msgs.msg"):
    sys.modules.setdefault(
        name, types.ModuleType(name))

ns = runpy.run_path(
    JUDGE, run_name="judge_under_test")
Referee = ns["Referee"]
r = object.__new__(Referee)  # no __init__
```

The last line makes an empty judge. You then hand it only what one method needs.

**A small correction to the source notes:** they say four attributes are set. The snippet sets **five**: `cheat_data`, `sim_mode`, two rule tables and `ib2_pose`.

### 4.3 Courses from the real generator

The test runs JAXA's `generate_objects.py` with a fixed seed. So the courses have the real spread of positions and angles.

The code puts back `sys.argv` and the folder, even after a crash.

**A small correction to the source notes:** that isolation is partial. The search path stays changed, the random seed stays set, and an old cached course is reused even if the generator changes.

### 4.4 The five tests

| Test | It asks | Size |
|---|---|---|
| scorer | Do we grade like the judge? | 6,480 poses |
| aim fix | Does re-aiming reach Lv3? | 2,000 draws |
| planner | Is the route the shortest? | 40 courses |
| planner speed | How long does planning take? | 1 course |
| score planner | Is the score the best? | 60 courses |

The pose count is simple:

$$3 \times (6 + 8 + 10 + 12) = 108$$

$$108 \times 60 = 6480\ \text{poses}$$

### 4.5 Work the case: how many can pass?

Each test pose is up to 35 cm off, on each axis. Lv3 allows 10 cm in all.

```{raw} html
<iframe class="p9-frame" title="What do the test poses cover?" src="../_static/interactive/part-9/cover.html" height="700" loading="lazy"></iframe>
```

### 4.6 The surprise

**At most about 79 of the 6,480 poses can be Lv3.** Angles cut that further.

So the test checks rejection well. It checks acceptance, and the edges between grades, very little. Add poses just inside and just outside each limit.

Three more limits of these tests:

- The planner tests stop at 6 checkpoints. Real courses have 6 to 12. So "pruning loses nothing" is shown for small ones.
- The brute-force loop starts at `range(1, n + 1)`. It never tries flying straight to the goal.
- The speed test times the simple model, not the fan model that the robot uses.

The notes also say the speed test plans "11 stops" on a Very hard course, which has 12 checkpoints. Check that in the file.

## 5. Character 3: The Stunt Double

### 5.1 Picture it

A stunt double takes the falls, so the star does not have to.

`dry_run.py` is a fake world that runs the **real** mission program.

### 5.2 The rule: two clocks

```python
# Simplified from the source notes
class Rate(object):
    def sleep(self):
        WORLD.step(self.dt)  # time moves

def ros_sleep(_s):
    time.sleep(0.002)  # time stands still
```

Only `Rate.sleep` moves the world. So a background thread cannot push the mission forward.

The other side of this: if the main program ever waits with `rospy.sleep`, the fake world freezes. Check that it does not.

### 5.3 Two robot bodies

- **Kinematic:** a fake JAXA controller. It moves, then turns, then waits 3 s.
- **Wrench:** a physics model that takes fan forces. The judge sees a late, biased pose.

JAXA's public `ctl.yaml` confirms the fake controller's limits: 3 s, 0.10 m and 0.5 rad.

### 5.4 The faults you can switch on

There are 22 flags. Here they are in groups.

| You want to break | Flags |
|---|---|
| the legs | `--abort`, `--slow`, `--goal-slow`, `--err` |
| the judge | `--jlag`, `--hold`, `--weblag`, `--judge-fail` |
| the environment | `--gravity`, `--gravity1d`, `--gstart`, `--gscale`, `--push` |
| the robot | `--mass`, `--fanscale`, `--navdelay`, `--kpr` |
| the setup | `--no-fan`, `--nocontact`, `--cheat` |
| the output | `--quiet`, `--trace` |

`--judge-fail` fails a report **once**, so you can test the retry.

### 5.5 The judge

The fake judge keeps the **worst** grade it sees during the hold. It asks for a sample every 1/30 s.

```{raw} html
<div class="p9-card"><div class="p9-title">The judge’s ticks</div><img class="p9-diagram" src="../_static/images/part-9/ticks.svg" alt="Two rows of dots over 200 milliseconds. Seven samples were asked for, but only six happen, spaced 40 milliseconds apart." loading="lazy"><p class="p9-caption">From the printed judge tick, with 10 ms steps.</p></div>
```

```{raw} html
<iframe class="p9-frame" title="The judge’s stopwatch" src="../_static/interactive/part-9/ticks.html" height="700" loading="lazy"></iframe>
```

### 5.6 The surprise

**With 10 ms world steps, the judge samples at 25 Hz, not 30.**

The code sets the next sample to "now + 33 ms". The next step that reaches it is 40 ms later.

**A small correction to the source notes:** the judge tick as printed does not give 30 Hz. A short spike can slip between samples.

## 6. What the stunt double gets wrong

### 6.1 The fidelity ledger

Say what each layer leaves out, before you trust it.

| Missing from | What is missing |
|---|---|
| `test_offline` | all flying |
| fake world, kinematic | fans, gravity pulses, contact |
| fake world, physics | airflow, the real JAXA controller |
| local Gazebo | gravity pulses, airflow, `keep_pose_release` |

Gazebo has the real controller and real wall shapes. The fake world has the faults. You need both.

### 6.2 Three artefacts

**Noisy speed.** The kinematic body adds 0.4 mm of wobble, then takes differences over 10 ms.

$$\sqrt2 \times 0.4 \div 0.01 = 56.6\ \text{mm/s}$$

That is about 38 times the real 1.5 mm/s. So test fan mode in wrench mode.

**Spin on one axis.** The kinematic body reports all turning as body x.

**Slow polling.** A 1 ms wait moves the world 10 ms. A 20 ms cycle becomes 30 ms, so the control rate drops to 33 Hz.

The notes call this pessimistic and safe. A leg that follows the clock does not take longer, though. What changes is how often the robot corrects itself.

## 7. Character 4: The Umpire

### 7.1 Picture it

Two runners race on different days, in different wind. Who is faster? You cannot say from one race.

### 7.2 The rule: the error of a difference

With $n$ runs for each version:

$$\text{SE} = \sigma \sqrt{2/n}$$

The notes take $\sigma = 8$ points.

| Runs each | SE |
|---|---|
| 3 | 6.5 pt |
| 10 | 3.6 pt |
| 128 | 1.0 pt |

### 7.3 Work the case: can you see 2 points?

**Power** is the chance that a test notices a real difference.

```{raw} html
<iframe class="p9-frame" title="Can you see the difference?" src="../_static/interactive/part-9/power.html" height="800" loading="lazy"></iframe>
```

### 7.4 The surprise

**At 128 runs each, you have a coin-flip chance.** The power is 52%.

**A small correction to the source notes:** they call an SE of 1 point "usable" for a 2 point effect. For the usual 80% power you need **252** runs each. If $\sigma = 15$, you need 883.

### 7.5 The rule: pair the runs

Run both versions on the same course and the same gravity start.

```{raw} html
<div class="p9-card"><div class="p9-title">Why pair?</div><img class="p9-diagram" src="../_static/images/part-9/pairing.svg" alt="For each of three courses the old and new scores are joined by a short arrow. The courses differ widely but every arrow is about the same small step up." loading="lazy"><p class="p9-caption">Made-up scores, to show the idea.</p></div>
```

The course effect and the start effect cancel. They cancel exactly in the notes' simple model. Real interactions stay as noise.

The batch is 40 courses × 5 gravity starts = 200 pairs. Runs on one course are related, so also check the error course by course.

## 8. The Umpire's rulebook

### 8.1 The batch runner

`xargs` runs 8 simulations at once. Each prints one labelled line.

We ran the printed command on a stand-in program. It has three traps.

1. Only two flags are passed (`$4 $5`). A third is **silently dropped**.
2. A crashed run prints an empty line. Its label is lost.
3. The label and the line end are written apart. Lines from two jobs can merge.

**A small correction to the source notes:** use this form. It keeps every flag and writes each line once.

```bash
# Our fix. Not from the source notes.
cat jobs.txt | xargs -P 8 -L 1 sh -c '
cd "$1" || exit 1
label=$2 level=$3 seed=$4; shift 4
line=$(python3 -I tests/dry_run.py REPO \
  "$level" "$seed" 2 --quiet --kpr \
  --weblag "$@" |
  grep -E "RESULT|HOLDS|CONTACTS" |
  tr "\n" " ")
printf "%s %s\n" "$label" \
  "${line:-FAILED}"
' job > results.txt
```

`REPO` stands for the local repository path.

The time estimate also shrinks. 240 runs of 15 to 30 s on 8 workers is **7.5 to 15 minutes**, not 10 to 20.

### 8.2 The rule: three conditions

Adopt a change only if all three hold.

1. The mean is higher.
2. There are no more bad runs or hand-backs.
3. The worst pose stays inside Lv3.

### 8.3 Work the cases

| Change | Mean | Perfect runs |
|---|---|---|
| fly on during the first report | +0.24 pt | 198 vs 199 |
| pulse-aware hold | −1.5 pt | all |

**A small correction to the source notes:** they say both passed condition 1. The second did not: its mean fell. So a mean-only rule adopts just the first.

**A small correction to the source notes:** as in Module 3.9, the +0.24 mean already includes the failed runs. Do not subtract them again. Reject it on condition 2.

### 8.4 The surprise

**Report the runs that got worse too.**

W10 Hard was 4.74 s slower than W9. At 130 base points, that is 2.05 points.

$$4.74 \times 130 \div 300 = 2.05\ \text{pt}$$

The notes publish it next to the +12.18 gain. That is what makes the rest believable.

## 9. Character 5: The Black Box Reader

### 9.1 Picture it

After a crash, you do not guess. You open the recorder.

### 9.2 The score, again

`summarize_runs.py` finds each `result.json` and works out the score from raw verdicts.

**A small correction to the source notes:** its formula counts only Lv3 checkpoints. The points for Lv2 and Lv1 are still an open question. So when a row has them, read the score as a floor.

It also flags hand-backs and reads your version number from the log.

### 9.3 Who published what

```python
# Simplified from the source notes
for topic, msg, t, hdr in bag.read_messages(
        return_connection_header=True,
        raw=True):
    who = hdr.get('callerid', '?')
    counts[(topic, who)] += 1
```

```{raw} html
<div class="p9-card"><div class="p9-title">Inside the black box</div><img class="p9-diagram" src="../_static/images/part-9/outputs.svg" alt="Six rows pairing each file from the bag probe with the question it answers, from publishers to the simulator log." loading="lazy"></div>
```

**A small correction to the source notes:** the heading says five outputs. The table lists **six**.

**A small correction to the source notes:** the name is not stored in every message. ROS's recorder stores it once per connection.

### 9.4 The surprise

**A copied bag can lose the names.** `rosbag filter`, `compress` and `decompress` rewrite the file. Their Python writer keeps one connection per topic.

So all messages on a topic may carry the first publisher's name. We read this in ROS's `melodic-devel` source and did not run it. Probe the **original** bag.

### 9.5 Logs without the bag

`reconstruct_web_logs.py` rebuilds the text logs, which are small enough to share.

**A small correction to the source notes:** they say every web finding can be reproduced without the bag. The publisher and duty tables come from the bag itself. Save those outputs too.

The robot program never reads gravity from `/rosout`. The probe reads it only after the flight.

## 10. Character 6: The Surveyor

### 10.1 Picture it

A surveyor writes "12 metres, plus or minus 2 centimetres". The second part matters as much as the first.

The pose file has about 0.85 mm of noise. Turning positions into acceleration blows that noise up.

### 10.2 The rule: three estimators

**A: three nearby points.**

$$\sigma_A = \frac{\sqrt6\,\sigma_p}{h^2}$$

**B: the average since a standing start.**

$$\sigma_B = \frac{2\sqrt2\,\sigma_p}{t^2}$$

**C: fit a curve through $N$ points.**

$$\sigma_C = \frac{\sigma_p}{h^2}\sqrt{\frac{45}{N}}$$

```{raw} html
<div class="p9-card"><div class="p9-title">Noise floors</div><img class="p9-diagram" src="../_static/images/part-9/noise.svg" alt="On a log scale, estimator A noise is 33, B is 2.4 and C is 0.58 millimetres per second squared, beside a strong pulse of 44 and a baseline of 3.7." loading="lazy"><p class="p9-caption">For 0.85 mm of fresh noise on every line.</p></div>
```

```{raw} html
<iframe class="p9-frame" title="How loud is the noise?" src="../_static/interactive/part-9/noise.html" height="800" loading="lazy"></iframe>
```

### 10.3 Work the cases

**A at 0.25 s** has 33 mm/s² of noise.

**A small correction to the source notes:** they say this is larger than the signal. It is larger than the baseline (3.7), but smaller than a strong pulse (44).

**Averaging five of A.** The five use 15 different samples. None is shared.

**A small correction to the source notes:** they say the windows overlap, so the noise falls little. With independent noise it falls by the full √5, to about 15. Our simulation agrees.

**B against A.**

**A small correction to the source notes:** they call B "two orders of magnitude" quieter at the same horizon. When $h = t$, the two are about equal. A at 0.25 s against B at 1 s is 14 times.

B also assumes a perfect standing start. A leftover 1 mm/s adds as much error at 1 s as its noise.

These floors assume fresh noise on every line. If the log repeats or smooths values, they are too low.

### 10.4 The 174 or 181 question

Module 3.9 asked: did the fans push 174 or 181 mN? Fans take a moment to spin up, so the average starts low.

```{raw} html
<iframe class="p9-frame" title="174 or 181 mN?" src="../_static/interactive/part-9/lag.html" height="700" loading="lazy"></iframe>
```

**A small correction to the source notes:** they take 1.8 mN off for fan lag and get 179. The averaged loss is twice that, so about **177**. The conclusion holds: 174 is within one standard deviation.

### 10.5 The surprise

**The quiet estimator cannot tell your push from the world's.**

C fits positions only. Your own fans can give 56 mm/s² along the nose. So a hard start can look like a "burst".

Its threshold is 30 mm/s². The fans' weakest direction gives 22. A push between those beats you there, and is still counted as calm.

| | A | B | C |
|---|---|---|---|
| Good for | timing | size of a shove | scanning a run |
| Needs a standing start | no | yes | no |
| Blurs over | $2h$ | $t$ | $2h$ |

## 11. The four forensic scripts

All four start the same way. They build the clock, then line it up with Mission Start.

They add 0.15 s to the start of a leg.

**A small correction to the source notes:** they suggest 0.1 s of delay plus half a control cycle. At 50 Hz that is 0.11 s, not 0.15. Measure it.

### 11.1 `web_leg.py`

It compares plan and flight, and splits the error in two.

- **Along the path:** the robot is behind or ahead.
- **Across the path:** something pushed it sideways.

### 11.2 `fail_direction.py`

It subtracts what you meant to do. What is left is the outside push. Then it turns that push into the robot's own frame.

Fixed in the **body**: suspect your fans. Fixed in the **room**: suspect gravity.

**A small correction to the source notes:** one reading cannot tell these apart. Any push has some direction in the body. See whether it stays there as the robot turns.

### 11.3 `fail_timeline.py`

It shows **when** things went wrong. Trust its timing and tracking error more than its accelerations.

### 11.4 `web_disturbance.py`

It runs your controller again on the logged poses, and compares.

It has about 27 mN of noise per sample. So the biggest of many samples is large even with no push.

**A small correction to the source notes:** they put that noise-only maximum near 73 mN at 40 samples. For the length of a three-axis push, our simulation gives about 87. Either way, trust the **mean** column.

## 12. The six studies

Each answers one question before you write code.

| Script | Question | Answer |
|---|---|---|
| `full_route` | Do all checkpoints fit? | not on Hard or Very hard |
| `time_breakdown` | Where does time go? | fly, turn, stop |
| `tolerance_study` | Do looser grades help? | not enough |
| `leg_speed` | What limits a leg? | turning, 3 to 7% |
| `nose_first` | Fly nose first? | 0.0 to 0.6 s |
| `web_courses` | Do we match a real run? | same route |

### 12.1 A cheap experiment

`tolerance_study` makes a four-line subclass that pretends targets are closer. The planner is not touched.

### 12.2 A rough model can mislead

The rough nose-first model said 6 s. The exact one said 0.0 to 0.6 s. Price an idea with the real model first.

### 12.3 What a study does not prove

**A small correction to the source notes:** they say that if a `leg_speed` variant crashes, later results are silently wrong. The crash ends the script. The real risk: after a clean finish, the **last** variant's settings stay in place.

`full_route` adds 10 s before Mission Start, and cites a measured 12 s. Use the measured value, or say why not.

`web_courses` matched one logged course: the same route, 264 s against 262.3 s. That is good support, not proof.

## 13. One failure, from scoreboard to replay

### 13.1 The pipeline

```{raw} html
<div class="p9-card"><div class="p9-title">From failure to fix</div><img class="p9-diagram" src="../_static/images/part-9/pipeline.svg" alt="Eight boxes in order: scoreboard, who published, fan duty, when, which way, the environment, the shape, and replay." loading="lazy"></div>
```

Each step is cheap and removes one idea. No step needs a new ticket.

### 13.2 Work the case: peak duty

Step 3 looks for the hardest-working fan.

**A small correction to the source notes:** `sort -t, -k3 -r` does not find it. It sorts text, starting at the first fan. In our test, 9.7e-05 came out on top. Use this:

```bash
# Our fix. Not from the source notes.
awk -F, '{for (i = 3; i <= 10; i++)
    if ($i + 0 > peak) peak = $i + 0}
  END {print peak}' out/duty.csv
```

### 13.3 Three things to check

- Step 3 says saturation came **after** the hand-back. Step 5 reads "the first second". The notes do not say the first second of what.
- Step 8 replays a generated Very hard course, but the failure was on Normal. Use `--cheat` with the logged course.
- The W10 replay used W10's own recording. As Module 3.9 said, that is a good explanation, not a separate test.

### 13.4 The surprise: the evidence code has bugs too

| Item | Risk |
|---|---|
| two-anchor clock fit | one bad end skews all |
| times clamped outside the file | guesses look like data |
| hard-coded paths | runs on one machine |
| magic 0.15 s | unexplained offset |
| no fan-model speed test | real cost unknown |
| contact flag differs between batches | unfair comparison |
| station cache unversioned | silent wrong distances |

The notes say none of these is in the flight code. They are in the code you use to **judge** the flight code.

## 14. Labs

```{raw} html
<iframe class="p9-frame" title="Four short labs" src="../_static/interactive/part-9/labs.html" height="900" loading="lazy"></iframe>
```

## 15. Checkpoint quiz

```{raw} html
<iframe class="p9-frame" title="Checkpoint quiz" src="../_static/interactive/part-9/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 16. Cheat sheet and what's next

| Word | Meaning |
|---|---|
| stub | a fake module, so an import works |
| anchor | a timed point matched into an untimed file |
| noise floor | the error a result inherits |
| power | the chance to notice a real change |
| paired runs | same course and start, both versions |
| `callerid` | the publisher's name in a bag |
| fidelity ledger | what each test layer leaves out |

```{raw} html
<div class="p9-card"><div class="p9-title">Ten rules</div><ol class="p9-rules"><li>Test where it is cheap first.</li><li>Test against the real rules when you can.</li><li>Say what your fake world leaves out.</li><li>Work out the power before the batch.</li><li>Pair the runs.</li><li>Keep every flag and every failed run.</li><li>Probe the original bag.</li><li>State the noise beside the number.</li><li>Let one output remove one idea.</li><li>Test the tools that judge your code.</li></ol></div>
```

**Part 5 is complete.** The [Case Studies](../case-studies/index.md) section applies these tools to real mission failures, and **Part 6 — Optimization** covers edge targeting, fan-aware planning, and balanced legs.

**A teaser from the notes:** one run scored zero, yet flew 9 of 12 checkpoints perfectly and reached the goal at 256.3 s. The log showed no error. Which output explains it in one line, and why did it take two nodes' logs to find the cause?

When you are ready, move on to **Part 6 — Optimization** (or inspect **Case Studies**).
