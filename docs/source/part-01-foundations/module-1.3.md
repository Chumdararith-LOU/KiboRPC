# Module 1.3 — Repository Anatomy & the Evidence Culture

## Understanding how professional robotics engineers organize their code, conduct experiments, investigate failures, and make decisions from evidence

In Modules 1.1 and 1.2, we learned how Kibo-RPC works, how the judge grades checkpoints, and why the competition rules influence our robot's behavior.

We now move to a different but equally important question:

**How does our engineering team know that a change to the robot's software actually makes it better?**

This module is not primarily about robotics physics. It is about **engineering methodology, software architecture, experimentation, reproducibility, and decision-making**.

By the end of this lesson, you should be able to understand why every important engineering decision should have a traceable chain of evidence.

---

## 1. The difference between ordinary programming and experimental engineering

Imagine that you are developing software for a robot, and the robot performs poorly.

You decide to:

- Increase its movement speed.
- Increase its braking force.
- Reduce its waiting time.
- Modify its route planner.
- Adjust its checkpoint tolerance.

After changing all five things, the robot performs better.

Are you successful?

From a competition perspective, perhaps. But from an engineering perspective, there is a problem:

**You do not know which change actually improved the robot.**

```{raw} html
<div class="m13-card"><div class="m13-title">Two approaches to software improvement</div><div class="m13-grid"><div class="m13-panel m13-center m13-red-top"><strong>Uncontrolled testing</strong><div class="m13-step">Change 1 + 2 + 3 + 4 + 5</div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-step">Run robot</div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-kpi m13-green">Score improved</div><hr><p class="m13-caption">Which change caused the improvement?</p><div class="m13-kpi m13-red">Unknown</div></div><div class="m13-panel m13-center m13-green-top"><strong>Controlled testing</strong><div class="m13-step">Change one thing</div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-step">Compare with baseline</div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-kpi m13-green">Measure the effect</div><hr><p class="m13-caption">Which change caused the improvement?</p><div class="m13-kpi m13-green">Traceable</div></div></div></div>
```

The second approach is the foundation of our team's **evidence culture**.

We do not simply write code and hope that it works. We formulate hypotheses, perform experiments, collect measurements, and use those measurements to justify changes.

---

## 2. Understanding the three territories of our repository

When you open the Kibo-RPC repository, you may initially feel overwhelmed by hundreds of files, folders, configurations, simulator components, and logs.

Fortunately, you can mentally divide almost everything into **three territories**.

```{raw} html
<div class="m13-card"><div class="m13-panel m13-blue"><strong>Territory 1 — Our software</strong><p class="m13-caption">What we build and submit</p><ul><li>Robot movement and control</li><li>Mission planning</li><li>Checkpoint reporting</li><li>Recovery logic</li></ul></div><div class="m13-panel m13-orange"><strong>Territory 2 — JAXA&#x27;s reference</strong><p class="m13-caption">What defines the environment and rules</p><ul><li>Official simulator</li><li>Judge implementation</li><li>Robot physical parameters</li><li>Course generator</li></ul></div><div class="m13-panel m13-green-bg"><strong>Territory 3 — Evidence</strong><p class="m13-caption">What proves that our software works</p><ul><li>Experiment logs</li><li>Web competition results</li><li>Offline simulation results</li><li>Frozen submission packages</li></ul></div></div>
```

### 2.1 Territory 1 — Our software

Our actual robot program lives in:

```text
users/catkin_ws/src/krpc_user/scripts/
```

According to the project's technical report, the submitted version contains:

```{raw} html
<div class="m13-card"><div class="m13-grid"><div class="m13-panel"><p class="m13-caption">Submitted Python files</p><div class="m13-kpi m13-green">9</div></div><div class="m13-panel"><p class="m13-caption">Total lines of code</p><div class="m13-kpi ">2,168</div></div></div></div>
```

These nine files are the code that operates the robot during the competition.

The tests, experiment reports, analysis scripts, and offline simulator help us develop and verify these nine files, but they are not themselves the submitted flight program.

### 2.2 Territory 2 — JAXA's reference

JAXA provides the simulation environment and its underlying implementation.

| File or component | What it tells us |
|---|---|
| `judge.py` | How checkpoints and missions are evaluated |
| `generate_objects.py` | How courses are generated |
| `krpc_api_node.py` | How the robot interacts with the competition |
| `sim.yaml` | Simulator configuration and physical parameters |
| `ib2.urdf` | Robot mass, inertia, and physical structure |
| `jpm.dae` | Station collision geometry |
| `ctl_only`, `fsm`, `thr` | Official control and fan pipeline |

Think about an examination.

The official simulator is the **examination environment**. Our Python program is the **answer sheet**.

We study the examination rules carefully, but we do not modify those rules to make our answer sheet appear better.

### 2.3 Territory 3 — Evidence

Our evidence consists of files such as:

```text
web_results/
share/logs/
frozen/
kibo-rpc-experiment-log.md
```

Why do we need these files?

Because saying:

> Our new robot controller is faster and more reliable.

is only a claim.

To make it an engineering conclusion, we need experiment results demonstrating:

- Which version was tested.
- Which environment was used.
- What happened during the run.
- What was measured.
- Whether the result is reproducible.

Without evidence, we are simply expressing an opinion.

---

## 3. Analogy — An aircraft development company

Imagine that we are developing an experimental aircraft rather than a small free-flying robot.

```{raw} html
<div class="m13-card"><div class="m13-photo-row"><div class="m13-photo-wrap"><img class="m13-photo" src="../_static/images/module-1.3/illustration-aircraft-hangar.svg" alt="Illustration of an aircraft inside a hangar representing the flight code directory"><p class="m13-caption">Replacement illustration</p></div><div class="m13-flex"><strong>The aircraft</strong><p>Our nine submitted Python files. This is the actual product that operates in the competition.</p></div></div><hr><div class="m13-photo-row"><div class="m13-photo-wrap"><img class="m13-photo" src="../_static/images/module-1.3/illustration-manual.svg" alt="Illustration of technical flight manuals representing reference documentation and specifications"><p class="m13-caption">Replacement illustration</p></div><div class="m13-flex"><strong>The manufacturer&#x27;s manuals</strong><p>JAXA&#x27;s reference code and physical specifications. These describe how the system is supposed to work.</p></div></div><hr><div class="m13-photo-row"><div class="m13-photo-wrap"><img class="m13-photo" src="../_static/images/module-1.3/illustration-wind-tunnel.svg" alt="Illustration of an aerodynamic wind tunnel representing the offline physics simulator"><p class="m13-caption">Replacement illustration</p></div><div class="m13-flex"><strong>The wind tunnel</strong><p>Our offline simulator. Engineers perform controlled experiments before conducting expensive real flights.</p></div></div><hr><div class="m13-photo-row"><div class="m13-photo-wrap"><img class="m13-photo" src="../_static/images/module-1.3/illustration-test-flight.svg" alt="Illustration of a test flight representing web simulator evaluation runs"><p class="m13-caption">Replacement illustration</p></div><div class="m13-flex"><strong>The test flight</strong><p>The official web run. It confirms whether the software performs successfully in the official environment.</p></div></div><hr><div class="m13-photo-row"><div class="m13-photo-wrap"><img class="m13-photo" src="../_static/images/module-1.3/illustration-maintenance-log.svg" alt="Illustration of an engineering maintenance log representing the experiment ledger"><p class="m13-caption">Replacement illustration</p></div><div class="m13-flex"><strong>The maintenance log</strong><p>Our experiment log. Every important modification must be connected to a reason, measurement, and test.</p></div></div></div>
```

Imagine an aircraft engineer installing a new wing design simply because they believe that it looks aerodynamic.

Would you trust that aircraft?

Probably not.

You would want to know whether the wing was tested, what conditions it was tested under, and whether the new design introduced other problems.

That same philosophy applies to our robotics project.

---

## 4. The nine Python files — Understanding the robot's architecture

Let us examine how our actual software is organized.

```{raw} html
<div class="m13-card"><div class="m13-title">Distribution of the 2,168 submitted lines of Python</div><div class="m13-row"><strong>user_template.py</strong><span>664 lines</span></div><div class="m13-track"><div style="width:100.000000%;background:#3569d4"></div></div><div class="m13-row"><strong>fanmode.py</strong><span>444 lines</span></div><div class="m13-track"><div style="width:66.867470%;background:#3569d4"></div></div><div class="m13-row"><strong>fanctl.py</strong><span>353 lines</span></div><div class="m13-track"><div style="width:53.162651%;background:#3569d4"></div></div><div class="m13-row"><strong>planner.py</strong><span>225 lines</span></div><div class="m13-track"><div style="width:33.885542%;background:#3569d4"></div></div><div class="m13-row"><strong>geometry.py</strong><span>178 lines</span></div><div class="m13-track"><div style="width:26.807229%;background:#3569d4"></div></div><div class="m13-row"><strong>startup_probe.py</strong><span>101 lines</span></div><div class="m13-track"><div style="width:15.210843%;background:#3569d4"></div></div><div class="m13-row"><strong>scorer.py</strong><span>85 lines</span></div><div class="m13-track"><div style="width:12.801205%;background:#3569d4"></div></div><div class="m13-row"><strong>fans.py</strong><span>66 lines</span></div><div class="m13-track"><div style="width:9.939759%;background:#3569d4"></div></div><div class="m13-row"><strong>judge_link.py</strong><span>52 lines</span></div><div class="m13-track"><div style="width:7.831325%;background:#3569d4"></div></div><hr><div class="m13-row"><p class="m13-caption">Total</p><div class="m13-kpi ">2,168 lines</div></div></div>
```

Each file has a specific responsibility.

| File | Simple explanation | Analogy |
|---|---|---|
| `user_template.py` | Manages the overall mission | General manager |
| `planner.py` | Chooses the route and estimates mission time | Travel planner |
| `fanmode.py` | Executes movement and decides when to report or recover | Pilot |
| `fanctl.py` | Calculates the physical movement and braking | Flight controller |
| `fans.py` | Distributes force and torque to eight fans | Muscles |
| `geometry.py` | Performs vector and rotation mathematics | Mathematician |
| `scorer.py` | Estimates how the official judge will grade the robot | Practice examiner |
| `judge_link.py` | Checks judge readiness before starting | Communication officer |
| `startup_probe.py` | Records startup events and timing | Flight recorder |

### 4.1 How the movement pipeline works

```{raw} html
<div class="m13-card"><div class="m13-flow"><div class="m13-panel m13-blue"><strong>user_template.py</strong><p class="m13-caption">Manage the mission and decide what happens next</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>planner.py</strong><p class="m13-caption">Choose checkpoint order and estimate travel time</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>fanmode.py</strong><p class="m13-caption">Execute movement, monitor progress, report and recover</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-blue"><strong>fanctl.py</strong><p class="m13-caption">Compute physically feasible forces, rotations and braking</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>fans.py</strong><p class="m13-caption">Allocate the required force and torque across eight fans</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-green-bg"><strong>Int-Ball2 / simulator</strong><p class="m13-caption">Physics updates the robot&#x27;s actual state</p></div></div></div>
```

This diagram is a simplified execution pipeline, not a complete Python dependency graph.

For example, `geometry.py` is used by several different components because vector and rotation mathematics are necessary throughout the system.

### 4.2 The complete dependency relationship

```{raw} html
<div class="m13-card"><img class="m13-diagram" src="../_static/images/module-1.3/dependency-graph.svg" alt="The complete dependency relationship"></div>
```

Notice that `geometry.py` and `fans.py` sit near the bottom of the dependency structure.

They contain mathematical or computational logic that can be exercised independently of much of the ROS runtime.

This separation is important.

For example, we should be able to test whether a quaternion calculation is correct without needing to launch the entire official simulator.

The lower-level components are generally easier to test independently, which is one reason modular software architecture matters in robotics.

### 4.3 Technical code — Pure Python vs. ROS-bound import boundary

At the top of `users/catkin_ws/src/krpc_user/scripts/user_template.py`, the node adds its own directory to `sys.path` (so sibling helper imports work regardless of the ROS launch working directory) and cleanly splits ROS imports from local modules:

```python
import json
import os
import sys
import threading
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import rospy  # noqa: E402
import actionlib  # noqa: E402
from platform_msgs.msg import UserLogic  # noqa: E402
from platform_msgs.srv import StopProcessingUserNode, StopProcessingUserNodeResponse  # noqa: E402
from geometry_msgs.msg import PoseStamped  # noqa: E402
from krpc_ib2_msgs.srv import MissionStart, MissionFinished, CheckPoints  # noqa: E402
from krpc_ib2_msgs.msg import CheckpointPassedAction, CheckpointPassedGoal  # noqa: E402
from ib2_msgs.msg import CtlCommandAction, CtlCommandGoal, CtlCommandResult, CtlStatusType  # noqa: E402
from ib2_msgs.msg import Navigation  # noqa: E402

import geometry as g  # noqa: E402
import fanmode  # noqa: E402
import judge_link  # noqa: E402
import planner  # noqa: E402
import startup_probe  # noqa: E402
import scorer  # noqa: E402
```

*(Note: the live workspace copy of `user_template.py` also imports `targetopt`, an experimental post-v2.6 optimization module; the locked v2.6 submission consists of the 9 files below.)*

| Group | Modules | Imports `rospy` / `rosgraph`? | How to test |
| --- | --- | --- | --- |
| **Pure Python (5 files)** | `geometry.py`, `scorer.py`, `planner.py`, `fans.py`, `fanctl.py` | **No** — standard library only | Directly with `python3 -I tests/test_offline.py <repo>` (no Docker, no ROS) |
| **ROS-bound (4 files)** | `user_template.py`, `fanmode.py`, `judge_link.py`, `startup_probe.py` | **Yes** | Via `tests/dry_run.py` fake ROS stubs, or inside local Docker Gazebo |

Keeping math and grading rules out of ROS callbacks lets every unit test run in milliseconds on any laptop.

---

## 5. Understanding the experiment log

The experiment log is one of the most valuable documents in our entire project.

It is effectively the robot's engineering history.

Experiments are identified using different prefixes:

| Prefix | Meaning | Purpose |
|---|---|---|
| E | Early local experiment | Initial behavior and foundational problems |
| W | Web run | Testing in the official web environment |
| S | Offline study | Controlled investigation and comparison |
| L | Later local experiment | Local validation of later versions |
| P | Probe | Detailed inspection of recorded simulator signals |

For example:

- **E4** investigated an early version regression.
- **W6** revealed a serious problem involving disturbances and controller hand-backs.
- **P1** investigated the physical causes behind those failures.
- **S2** evaluated potential solutions offline.
- **W7** confirmed the resulting solution.

### 5.1 How evidence becomes an engineering decision

```{raw} html
<div class="m13-card"><div class="m13-flow"><div class="m13-panel "><strong>Observation</strong><p class="m13-caption">The robot unexpectedly hands control back.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Hypothesis</strong><p class="m13-caption">Perhaps another controller is interfering.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Measurement</strong><p class="m13-caption">Inspect logs, publishers, fan duty and forces.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Conclusion</strong><p class="m13-caption">Identify the actual cause supported by evidence.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Software change</strong><p class="m13-caption">Implement a modification that addresses that cause.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-green-bg"><strong>Validation</strong><p class="m13-caption">Repeat the experiment and confirm the improvement.</p></div></div></div>
```

A professional engineer should be able to explain not just **what code was changed**, but **why it was changed**.

That is the difference between our technical report and the experiment log.

- The technical report describes the final engineering conclusions.
- The experiment log records the observations and experiments that justify those conclusions.

When a claim needs investigation, the underlying recorded evidence matters more than the polished summary.

---

## 6. The one-change rule — Why changing everything is dangerous

The team's one-change rule states that software modifications should be evaluated individually whenever practical.

Let us understand why through a simple numerical example.

Suppose our baseline robot scores **120 points**.

We propose two changes:

- Change A: Improve the checkpoint reporting process.
- Change B: Increase the planner's time estimates.

Assume, purely for illustration, that:

$$
\Delta_A=+10
$$

$$
\Delta_B=-15
$$

If both changes are additive, their combined effect is:

$$
120+10-15=115
$$

```{raw} html
<div class="m13-card"><div class="m13-title">Why bundled changes hide useful information</div><div class="m13-row"><strong>Baseline</strong><span>120 pt</span></div><div class="m13-track"><div style="width:85.714286%;background:#64748b"></div></div><div class="m13-row"><strong>Change A only</strong><span>130 pt</span></div><div class="m13-track"><div style="width:92.857143%;background:#16a34a"></div></div><div class="m13-row"><strong>Change B only</strong><span>105 pt</span></div><div class="m13-track"><div style="width:75.000000%;background:#dc2626"></div></div><div class="m13-row"><strong>A and B together</strong><span>115 pt</span></div><div class="m13-track"><div style="width:82.142857%;background:#d97706"></div></div><p class="m13-caption">Illustrative values, not recorded Kibo-RPC scores.</p></div>
```

If we test only the combined version, we discover that the robot lost five points.

But we would not know that Change A was beneficial.

We might incorrectly revert both changes and lose a useful improvement.

### 6.1 What happens when changes interact?

Real systems are often more complicated than the example above.

Two changes may interact.

For a bundled version:

$$
\Delta_{\text{bundle}}
=
\Delta_A+\Delta_B+\Delta_{\text{interaction}}
$$

Suppose:

$$
\Delta_A=10
$$

$$
\Delta_B=5
$$

$$
\Delta_{\text{interaction}}=-20
$$

Then:

$$
\Delta_{\text{bundle}}=10+5-20=-5
$$

Both changes are individually beneficial, but when used together, they conflict.

This is called an **interaction effect**.

It is why testing individual changes is valuable, and why testing the final combination is still necessary.

---

## 7. Real case study — The v1.1 regression

This is not just theoretical. Our team experienced this problem during early development.

The recorded experiment E3 evaluated version v1.0 on a Hard course:

- Eight out of ten checkpoints.
- Finishing time: 265.3 seconds.

The team then introduced several modifications in v1.1, including:

1. Earlier reporting when Lv3 was stable.
2. A planning-time padding factor of 1.15.
3. The associated all-nine-checkpoint planning behavior.

The result was unexpected.

```{raw} html
<div class="m13-card"><div class="m13-title">Checkpoint performance across early versions</div><div class="m13-group"><div class="m13-row"><strong>v1.0 — E3</strong><span style="color:#64748b">8/10 checkpoints</span></div><div class="m13-blocks"><span style="background:#64748b"></span><span style="background:#64748b"></span><span style="background:#64748b"></span><span style="background:#64748b"></span><span style="background:#64748b"></span><span style="background:#64748b"></span><span style="background:#64748b"></span><span style="background:#64748b"></span><span style="background:var(--m13-track)"></span><span style="background:var(--m13-track)"></span></div><p class="m13-caption">Finishing time: 265.3 s</p></div><div class="m13-group"><div class="m13-row"><strong>v1.1 — E4</strong><span style="color:#dc2626">7/10 checkpoints</span></div><div class="m13-blocks"><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:var(--m13-track)"></span><span style="background:var(--m13-track)"></span><span style="background:var(--m13-track)"></span></div><p class="m13-caption">Finishing time: 244.3 s</p></div><div class="m13-group"><div class="m13-row"><strong>v1.2 — E5</strong><span style="color:#16a34a">9/10 checkpoints</span></div><div class="m13-blocks"><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:var(--m13-track)"></span></div></div></div>
```

Version v1.1 completed the mission faster:

$$
265.3-244.3=21.0\text{ s}
$$

But it lost one checkpoint.

It also finished with:

$$
300-244.3=55.7\text{ s}
$$

of unused mission time.

That is approximately **56 seconds of remaining time**.

Why would the robot finish with nearly one minute remaining while failing to visit another checkpoint?

The planner had become overly cautious about its estimated travel budget, and its planning behavior caused it to skip checkpoints.

At the same time, the earlier-reporting modification actually worked.

The delay between becoming stable at Lv3 and reporting decreased from:

$$
3.4\text{ s}\rightarrow2.0\text{ s}
$$

The improvement was:

$$
3.4-2.0=1.4\text{ s}
$$

Percentage reduction:

$$
\frac{1.4}{3.4}\times100
=
41.18\%
$$

So we had a useful improvement and a regression inside the same version.

This is precisely why controlled experiments matter.

Later versions separated the investigation:

- v1.2 introduced a time-budgeted route planning approach and achieved nine out of ten checkpoints in E5.
- v1.3 reduced the planning padding factor from 1.15 to 1.05, supported by measurements from 39 legs.

The team could therefore learn much more from the subsequent changes.

---

## 8. Why comparing two web runs can be misleading

Imagine testing two robot versions.

Version A scores 160 points.

Version B scores 170 points.

Can we conclude that Version B is ten points better?

Not necessarily.

Because the robot is tested under environmental conditions that can differ between runs.

The score may be influenced by:

- The robot's software version.
- Checkpoint positions.
- Course difficulty and geometry.
- The phase of simulated gravity disturbances.
- Navigation and timing variability.
- Other interactions and noise.

### 8.1 Mathematical model

We can represent a simplified score as:

$$
Y(v,c,g)
=
\mu+\tau_v+\alpha_c+\beta_g+\varepsilon
$$

Where:

| Symbol | Meaning |
|---|---|
| $Y$ | Observed score |
| $\mu$ | General baseline score |
| $\tau_v$ | Effect of the software version |
| $\alpha_c$ | Effect of the course |
| $\beta_g$ | Effect of the gravity disturbance phase |
| $\varepsilon$ | Remaining variability |

We want to discover the value of:

$$
\tau_{\text{new}}-\tau_{\text{old}}
$$

But we cannot directly observe it because the final score contains several other effects.

### 8.2 A simple numerical example

Suppose both robot versions are tested with the following underlying performance:

- Old version: 150 points.
- New version: 152 points.

The new version is genuinely two points better.

However, suppose the old version receives favorable conditions worth eight points, and the new version experiences unfavorable conditions costing five points.

Old:

$$
150+8=158
$$

New:

$$
152-5=147
$$

```{raw} html
<div class="m13-card"><div class="m13-title">How environmental variation can hide a real improvement</div><img class="m13-diagram" src="../_static/images/module-1.3/environmental-variation.svg" alt="Old and new version scores"><p class="m13-caption">Hypothetical example: the better software appears to lose by 11 points because the environmental conditions differ.</p></div>
```

If we simply compare the two observed scores, we would incorrectly conclude that the new software is worse.

---

## 9. Paired experiments — How we remove environmental variability

The solution is to compare the two versions under matched conditions.

Instead of testing the old version on one course and the new version on another, we test both versions on:

- The same course.
- The same initial state.
- The same gravity disturbance phase.

This is called a **paired experiment**.

```{raw} html
<div class="m13-card"><div class="m13-title">Paired experimental design</div><div class="m13-panel m13-center"><strong>Identical test conditions</strong><p class="m13-caption">Same course + same gravity starting phase</p></div><div class="m13-grid"><div class="m13-center"><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-center"><strong>Old version</strong><div class="m13-kpi ">145</div><p class="m13-caption">150 − 5</p></div></div><div class="m13-center"><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-center"><strong>New version</strong><div class="m13-kpi m13-green">147</div><p class="m13-caption">152 − 5</p></div></div></div><div class="m13-panel m13-green-bg m13-center"><p class="m13-caption">Measured improvement</p><div class="m13-kpi m13-green">+2 points</div>Same unfavorable condition in both runs</div></div>
```

This time the environmental effect cancels.

$$
147-145=2
$$

We have recovered the actual software improvement in this simplified example.

### 9.1 Complete mathematical derivation

Old version:

$$
Y_{\text{old}}
=
\mu+\tau_{\text{old}}+\alpha_c+\beta_g+\varepsilon
$$

New version:

$$
Y_{\text{new}}
=
\mu+\tau_{\text{new}}+\alpha_c+\beta_g+\varepsilon'
$$

Subtract:

$$
D=Y_{\text{new}}-Y_{\text{old}}
$$

Expanding:

$$
\begin{aligned}
D={}&(\mu-\mu)\\
&+(\tau_{\text{new}}-\tau_{\text{old}})\\
&+(\alpha_c-\alpha_c)\\
&+(\beta_g-\beta_g)\\
&+(\varepsilon'-\varepsilon)
\end{aligned}
$$

Therefore:

$$
\boxed{
D=
(\tau_{\text{new}}-\tau_{\text{old}})
+(\varepsilon'-\varepsilon)
}
$$

The common course and gravity offsets cancel in this additive model.

Real robots may still react differently to the same disturbance, so pairing does not eliminate every source of variability. It does, however, remove much of the uncontrolled variation.

### 9.2 Example — Three paired experiments

The following numbers are illustrative.

| Scenario | Old version | New version | Difference |
|---|---:|---:|---:|
| Course 1, gravity phase 1 | 155 | 157 | +2 |
| Course 2, gravity phase 3 | 143 | 144 | +1 |
| Course 3, gravity phase 5 | 165 | 168 | +3 |

Average improvement:

$$
\overline{D}
=
\frac{2+1+3}{3}
=
2
$$

Even though the absolute scores range from 143 to 168, the paired comparison consistently suggests an improvement.

---

## 10. The standard offline testing campaign

Our team uses a considerably larger comparison than the three-scenario example.

The standard approach described in the technical report is:

$$
40\text{ courses}\times5\text{ gravity starts}
$$

$$
=200\text{ paired scenarios}
$$

```{raw} html
<div class="m13-card"><div class="m13-title">Offline experimental design</div><div class="m13-row"><div class="m13-flex"><p class="m13-caption">Different courses</p><div class="m13-kpi m13-blue-text">40</div></div><div class="m13-kpi ">×</div><div class="m13-flex"><p class="m13-caption">Gravity starting phases</p><div class="m13-kpi m13-orange-text">5</div></div><div class="m13-kpi ">=</div><div class="m13-flex"><p class="m13-caption">Matched scenarios</p><div class="m13-kpi m13-green">200</div></div></div><hr><img class="m13-diagram" src="../_static/images/module-1.3/offline-design.svg" alt="Diagram of the 200 paired offline simulation scenarios used for A/B comparison"><p class="m13-caption">Each small rectangle represents one course and gravity-phase combination. Both software versions are evaluated against the same scenario.</p></div>
```

Additionally, the report describes 40 calm scenarios.

This is far more systematic than simply operating the robot once or twice and comparing its final score.

---

## 11. Why three web runs are not enough

Now we introduce a basic statistical concept called **standard error**.

Standard error describes how uncertain an estimate is when it is calculated from a limited number of observations.

Our technical report describes gravity-related score variation of up to approximately 15 points in individual runs, while recent software versions can differ by only around two points.

For the following illustrative statistical model, assume a single-run standard deviation of:

$$
\sigma\approx15\text{ points}
$$

This is an order-of-magnitude assumption, not a measured statistical guarantee.

### 11.1 Standard error of comparing two versions

When two versions each have $n$ independent runs:

$$
SE_{\text{difference}}
=
\sigma\sqrt{\frac{2}{n}}
$$

Suppose we perform three web runs per version.

$$
n=3
$$

Then:

$$
SE
=
15\sqrt{\frac{2}{3}}
$$

$$
=15\times0.8165
$$

$$
\boxed{SE\approx12.25\text{ points}}
$$

But the software difference we want to detect is only two points.

```{raw} html
<div class="m13-card"><div class="m13-title">Signal versus statistical uncertainty</div><div class="m13-row"><strong>Software improvement we want to detect</strong><span>2 pt</span></div><div class="m13-track"><div style="width:13.333333%;background:#16a34a"></div></div><div class="m13-row"><strong>Standard error with 3 runs per version</strong><span>12.25 pt</span></div><div class="m13-track"><div style="width:81.666667%;background:#d97706"></div></div><div class="m13-row"><strong>Assumed single-run spread</strong><span>15 pt</span></div><div class="m13-track"><div style="width:100.000000%;background:#dc2626"></div></div><p class="m13-caption">The uncertainty is approximately six times larger than the effect we want to measure.</p></div>
```

Trying to detect a two-point improvement with only three runs per version would therefore be highly unreliable under this model.

### 11.2 How many runs would we need?

Suppose our target standard error is just one point.

Starting with:

$$
SE=\sigma\sqrt{\frac{2}{n}}
$$

Square both sides:

$$
SE^2=\frac{2\sigma^2}{n}
$$

Rearrange:

$$
n=\frac{2\sigma^2}{SE^2}
$$

Substitute:

$$
n=\frac{2(15)^2}{1^2}
$$

$$
n=2(225)
$$

$$
\boxed{n=450}
$$

That means:

- 450 runs for Version A.
- 450 runs for Version B.

Total:

$$
450+450=900\text{ runs}
$$

A standard error of one point does not automatically guarantee a statistically significant result. It is simply the uncertainty target used in this example.

### 11.3 The ticket-budget problem

The team has approximately 120 web tickets per month, according to the project report.

Therefore:

$$
\text{Months}
=
\frac{900}{120}
=
7.5
$$

```{raw} html
<div class="m13-card"><div class="m13-grid"><div class="m13-panel"><p class="m13-caption">Unpaired official web comparison</p><div class="m13-kpi m13-orange-text">900 tickets</div><hr><div class="m13-kpi ">7.5 months</div><p class="m13-caption">At approximately 120 tickets per month</p></div><div class="m13-panel"><p class="m13-caption">Paired offline comparison</p><div class="m13-kpi m13-green">200 pairs</div><hr><div class="m13-kpi ">~1 hour</div><p class="m13-caption">Reported experiment campaign on eight parallel workers</p></div></div></div>
```

This explains our team's methodology:

**Offline runs explore. Official web runs confirm.**

### 11.4 Interactive ticket-budget calculator

```{raw} html
<iframe class="m13-frame" title="Unpaired experiment cost calculator" src="../_static/interactive/module-1.3/ticket-budget.html" height="580" loading="lazy"></iframe>
```

Try reducing the target standard error from 1 to 0.5.

You will notice that halving the uncertainty requires approximately four times as many runs, because the required sample size depends on $1/SE^2$.

---

## 12. Measurements beat datasheets

A robot's mathematical model depends on physical parameters.

However, there is a difference between a parameter written in documentation and a parameter that has been measured experimentally.

For example, the project's motion planner uses an acceleration model.

The original default in `planner.py` is:

```python
def __init__(
    self,
    accel=0.0225,
    v_max=0.20,
    ang_accel=0.2409,
    ...
):
```

But the measured configuration used in `user_template.py` is:

```python
MODEL = planner.MotionModel(
    accel=0.010,
    v_max=0.20,
    ang_accel=0.18,
    w_max=0.4363,
    settle=3.0
)
```

Why do these values differ?

Because the team did not simply trust the theoretical or initial default value. It measured the robot's actual motion behavior and adjusted the planning model accordingly.

```{raw} html
<div class="m13-card"><div class="m13-title">Evolution of the translation acceleration estimate</div><div class="m13-row"><strong>Datasheet / initial default</strong><span>0.0225 m/s²</span></div><div class="m13-track"><div style="width:100.000000%;background:#64748b"></div></div><div class="m13-row"><strong>E1 measurement</strong><span>0.0140 m/s²</span></div><div class="m13-track"><div style="width:62.222222%;background:#d97706"></div></div><div class="m13-row"><strong>E2 refitted estimate</strong><span>0.0100 m/s²</span></div><div class="m13-track"><div style="width:44.444444%;background:#16a34a"></div></div></div>
```

### 12.1 Percentage difference

The original acceleration estimate was:

$$
0.0225\text{ m/s}^2
$$

The refitted estimate was:

$$
0.010\text{ m/s}^2
$$

The difference is:

$$
0.0225-0.010=0.0125
$$

Percentage reduction relative to the original default:

$$
\frac{0.0125}{0.0225}\times100
$$

$$
\boxed{55.56\%}
$$

The refitted acceleration value is approximately 56% lower than the original default.

This does not mean that the robot's hardware suddenly became weaker. It means that the original **planning model** did not describe the measured behavior accurately enough.

### 12.2 How an inaccurate model affects the planner

Suppose we want to accelerate to 0.20 m/s from rest.

Using:

$$
t=\frac{v}{a}
$$

With the original default:

$$
t=\frac{0.20}{0.0225}=8.89\text{ s}
$$

With the refitted estimate:

$$
t=\frac{0.20}{0.010}=20\text{ s}
$$

```{raw} html
<div class="m13-card"><div class="m13-title">Predicted acceleration time to 0.20 m/s</div><div class="m13-row"><strong>Original default</strong><span>8.89 s</span></div><div class="m13-track"><div style="width:44.450000%;background:#64748b"></div></div><div class="m13-row"><strong>Refitted estimate</strong><span>20.00 s</span></div><div class="m13-track"><div style="width:100.000000%;background:#3569d4"></div></div><p class="m13-caption">Illustrative constant-acceleration calculation using the two planning parameters.</p></div>
```

The difference is:

$$
20-8.89=11.11\text{ s}
$$

This is potentially significant when the planner estimates the duration of multiple legs.

The lesson is not that these calculations exactly describe every real movement. Actual controllers have additional acceleration, velocity, and settling behavior.

The lesson is that **an inaccurate physical model can produce inaccurate mission plans**.

---

## 13. Case study — E6 and the judge-readiness problem

This is an excellent example of why an engineering team must investigate failures scientifically.

During experiment E6, version v1.3 experienced a strange problem:

The robot successfully performed much of its mission, but the judge ignored the entire run.

According to the experiment log:

- The robot flew nine out of twelve checkpoints at Lv3.
- The robot reached the goal after 256.3 seconds.
- No `result.json` was produced.
- A 600-second watchdog eventually terminated the run.

How could the robot perform its mission and still have no valid result?

### 13.1 Investigating the event timeline

The recorded startup events showed:

| Event | Timestamp |
|---|---|
| API publishes Mission Start | 16:11:18.996 |
| Judge connects | 16:11:22.656 |

The difference is:

$$
22.656-18.996=3.660\text{ s}
$$

```{raw} html
<div class="m13-card"><div class="m13-title">The judge missed the Mission Start event</div><img class="m13-diagram" src="../_static/images/module-1.3/e6-timeline.svg" alt="Timeline of the E6 experiment events and diagnostic measurements"></div>
```

The relevant communication channel, `/gs/data`, did not retain the historical message for the newly connected judge.

Therefore, the judge was not aware that the mission had started.

### 13.2 Analogy — Joining an online meeting late

Imagine an online classroom where the teacher announces the exam password at precisely 9:00 AM.

You join at 9:00:04 AM.

The teacher does not repeat the password, and no recording or message history is available.

Even though you arrive only four seconds late, you miss the critical information required to participate.

That is conceptually what happened to the judge.

The problem was **communication timing**, not necessarily robot navigation.

### 13.3 How the team solved it

Version v1.4 introduced a readiness gate in `judge_link.py`.

```{raw} html
<div class="m13-card"><div class="m13-grid"><div class="m13-panel m13-center"><strong>Before</strong><div class="m13-flow"><div class="m13-panel "><strong>Start mission</strong></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Judge connects</strong></div></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-badge m13-red">Start missed</div></div><div class="m13-panel m13-center"><strong>After</strong><div class="m13-flow"><div class="m13-panel "><strong>Check readiness</strong></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Judge ready</strong></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-green-bg"><strong>Start mission</strong></div></div><div class="m13-badge m13-green">Start received</div></div></div></div>
```

The team then tested different judge startup delays.

| Simulated delay | Recorded validation result |
|---:|---|
| 0 s | Scored |
| 3.7 s | Scored |
| 10 s | Scored |
| 30 s | Scored |
| 60 s | Lost |

Importantly, the team did not claim that the solution could handle arbitrary startup delays.

It tested the solution, documented its limits, and preserved the evidence.

---

## 14. The story behind `PLAN_LOAD = 0.8`

Let us investigate one of the most important constants in the robot's control software.

In `fanctl.py`, the project defines:

```python
PLAN_LOAD = 0.8
```

At first glance, this looks like an ordinary number.

However, this number represents a complete chain of experiments and engineering decisions.

### 14.1 Understanding fan headroom

Imagine driving a car uphill.

If your engine is already operating at its maximum available power, you have no additional power available when the road suddenly becomes steeper.

If the engine is operating at 80% of its limit, it has some remaining capacity to respond.

The principle is similar for the robot's fans.

```{raw} html
<div class="m13-card"><div class="m13-title">Available capacity for corrections</div><div class="m13-row"><strong>Previous planning load</strong><strong>95%</strong></div><div class="m13-stacked"><div style="flex:95;background:#dc2626">95% planned</div><div style="flex:5;background:#16a34a"></div></div><p class="m13-caption">Only 5% nominal fan headroom remains.</p><div class="m13-row"><strong>v2.1 planning limit</strong><strong>80%</strong></div><div class="m13-stacked"><div style="flex:80;background:#3569d4">80% planned</div><div style="flex:20;background:#16a34a">20%</div></div><p class="m13-caption">20% nominal fan headroom remains.</p><hr><div class="m13-row"><p class="m13-caption">Nominal reserved capacity</p><div class="m13-kpi m13-green">4× greater</div></div></div>
```

The calculation is straightforward:

$$
\frac{20\%}{5\%}=4
$$

There is four times as much nominal reserved fan capacity.

This does not mean the robot has exactly four times the correction force in every direction, because the fan geometry and allocation of forces also matter.

### 14.2 What happened during W6?

During W6, version v2.0 experienced hand-backs to JAXA's controller in each of the three web runs.

The recorded events included:

| Course | Recorded hand-back |
|---|---|
| Normal | After approximately 15.8 s |
| Hard | After approximately 37.5 s |
| Very Hard | During leg 9 |

The new fan controller was unable to maintain reliable control under certain disturbances.

What was causing the disturbance?

The team investigated several hypotheses.

One hypothesis was that another unexpected software publisher was interfering with the fan controller.

The team therefore examined the recorded ROS publishers and wrench commands.

### 14.3 Probe P1 — Measuring the actual problem

P1 revealed that the simulator's gravity module could generate pulses of approximately:

$$
a=0.0441\text{ m/s}^2
$$

The robot's mass is:

$$
m=3.216\text{ kg}
$$

Using Newton's second law:

$$
F=ma
$$

$$
F=3.216\times0.0441
$$

$$
F=0.1418256\text{ N}
$$

Therefore:

$$
\boxed{F\approx0.14\text{ N}}
$$

Meanwhile, the robot's weaker directional push capability is approximately 0.07–0.10 N.

```{raw} html
<div class="m13-card"><div class="m13-title">Disturbance versus available directional thrust</div><div class="m13-row"><strong>Weak directional push (lower end)</strong><span>0.07 N</span></div><div class="m13-track"><div style="width:50.000000%;background:#3569d4"></div></div><div class="m13-row"><strong>Weak directional push (upper end)</strong><span>0.10 N</span></div><div class="m13-track"><div style="width:71.428571%;background:#3569d4"></div></div><div class="m13-row"><strong>Recorded gravity-pulse magnitude</strong><span>0.14 N</span></div><div class="m13-track"><div style="width:100.000000%;background:#dc2626"></div></div><p class="m13-caption">Magnitudes from the team&#x27;s probe and hardware-model evidence. The effective opposition depends on direction.</p></div>
```

Compare the disturbance to the lower-end directional capability:

$$
\frac{0.14}{0.07}=2
$$

The disturbance can be twice that weaker pushing capability.

This helps explain why the robot cannot always immediately cancel every disturbance.

### 14.4 How did the team trace the root cause?

The team used the probe logs, including:

- `publishers.txt`
- `wrench.csv`
- `duty.csv`
- `ctl_status.csv`
- `ctl_goals.csv`
- `rosout.txt`

These allowed it to inspect who commanded forces, how the fans responded, and when controller and simulator events occurred.

P1 found the expected publishers, `/krpc_user` and `/ctl_only`, rather than evidence of an additional interfering publisher. The probe also measured the disturbance magnitude and high fan utilization.

The resulting engineering conclusion was that the robot needed greater tolerance to disturbances, more planning headroom, and safer recovery behavior.

---

## 15. Why version v2.1 bundled five changes

This brings us back to the question from Module 1.2:

Why did the team establish a one-change rule, but later ship a version containing five changes?

Version v2.1 included:

```{raw} html
<div class="m13-card"><div class="m13-row"><div class="m13-number">1</div><div class="m13-flex"><strong>20% fan headroom</strong><p class="m13-caption">Leave more capacity available for corrections.</p></div></div><hr><div class="m13-row"><div class="m13-number">2</div><div class="m13-flex"><strong>Path following with a 10 cm lead limit</strong><p class="m13-caption">Avoid letting the target advance too far ahead of the robot.</p></div></div><hr><div class="m13-row"><div class="m13-number">3</div><div class="m13-flex"><strong>Correction-speed caps and gated integral</strong><p class="m13-caption">Limit excessive corrections and manage accumulated control error.</p></div></div><hr><div class="m13-row"><div class="m13-number">4</div><div class="m13-flex"><strong>60-second settling timeout</strong><p class="m13-caption">Allow more time when disturbances prevent normal settling.</p></div></div><hr><div class="m13-row"><div class="m13-number">5</div><div class="m13-flex"><strong>Brake before handing control back</strong><p class="m13-caption">Reduce residual movement before returning control to the official controller.</p></div></div></div>
```

The difference between v1.1 and v2.1 was that these v2.1 changes belonged to a common engineering objective: **survive the identified disturbance and recovery problems**.

The team checked the individual changes separately offline before assembling the combined version.

### 15.1 Offline validation results

The offline Very Hard tests with disturbances produced the following recorded comparison:

```{raw} html
<div class="m13-card"><div class="m13-grid"><div class="m13-panel"><div class="m13-title">Before — v2.0</div><p class="m13-caption">Perfect runs</p><div class="m13-kpi m13-red">3/10</div><div class="m13-blocks"><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span><span style="background:#dc2626"></span></div><hr><div class="m13-red">7 hand-backs</div></div><div class="m13-panel"><div class="m13-title">After — v2.1</div><p class="m13-caption">Perfect runs</p><div class="m13-kpi m13-green">10/10</div><div class="m13-blocks"><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span><span style="background:#16a34a"></span></div><hr><div class="m13-green">0 hand-backs</div></div></div></div>
```

The perfect-run proportion increased from:

$$
\frac{3}{10}\times100=30\%
$$

to:

$$
\frac{10}{10}\times100=100\%
$$

That is an improvement of **70 percentage points** in this recorded study.

The subsequent official web run W7 confirmed the bundle with 30 out of 30 Lv3 checkpoints and no hand-backs.

### 15.2 The complete evidence chain

```{raw} html
<div class="m13-card"><div class="m13-flow"><div class="m13-panel m13-red-bg"><strong>W6 — Failure observed</strong><p class="m13-caption">Hand-backs occurred during official web runs.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>P1 — Root cause investigated</strong><p class="m13-caption">Gravity pulses of approximately 0.14 N and insufficient correction headroom.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-blue"><strong>P1 + S2 — Solutions evaluated offline</strong><p class="m13-caption">Individually investigate and validate the proposed changes.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>v2.1 — Combine validated changes</strong><p class="m13-caption">10/10 perfect offline tests, zero hand-backs.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-green-bg"><strong>W7 — Official confirmation</strong><p class="m13-caption">30/30 Lv3 checkpoints, zero hand-backs.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>S4 / S5 — Production validation</strong><p class="m13-caption">Retain 0.8 in later versions after additional studies.</p></div></div></div>
```

This is what evidence-based engineering looks like.

The rule was never:

> Never combine multiple changes.

The actual purpose was:

> Never lose the ability to understand and justify your changes.

---

## 16. Why not use 75% or 85% planning load?

A natural question is, if 80% planning load is good, why not reduce it to 75% to provide even more correction capacity?

Or increase it to 85% so that the robot travels faster?

There is a trade-off.

```{raw} html
<div class="m13-card"><div class="m13-title">Planning capacity versus correction capacity</div><div class="m13-row"><strong>PLAN_LOAD = 0.75</strong></div><div class="m13-stacked"><div style="flex:75;background:#3569d4">75% planned</div><div style="flex:25;background:#16a34a">25%</div></div><div class="m13-row"><strong>PLAN_LOAD = 0.80</strong><div class="m13-badge m13-green">Selected</div></div><div class="m13-stacked"><div style="flex:80;background:#3569d4">80% planned</div><div style="flex:20;background:#16a34a">20%</div></div><div class="m13-row"><strong>PLAN_LOAD = 0.85</strong></div><div class="m13-stacked"><div style="flex:85;background:#3569d4">85% planned</div><div style="flex:15;background:#16a34a">15%</div></div></div>
```

| Planning load | Main advantage | Possible disadvantage |
|---:|---|---|
| 0.75 | More correction capacity | Slower planned movement |
| 0.80 | Balanced capacity | Still requires disturbance-aware control |
| 0.85 | More planned movement capacity | Less correction headroom |

The report describes experiments in which the 0.75 alternative yielded a smaller score improvement than 0.80, with no additional reduction in failures. It also reports that 0.85 performed slightly worse in a comparison.

The measured values reported were +6.7 points versus +8.0 points for the relevant comparison, and −0.09 points for the 0.85 alternative.

Those deltas belong to their respective experimental comparisons, rather than constituting a general mathematical relationship between fan load and score.

The important conclusion is that 0.8 was not selected arbitrarily. It was retained based on the accumulated evidence.

---

## 17. Understanding `summarize_runs.py`

After running dozens or hundreds of experiments, manually opening every log file would become extremely inefficient.

The team therefore developed scripts to extract the important results automatically.

One of these is:

```text
tools/summarize_runs.py
```

### 17.1 How the script finds experiment results

The relevant code follows this pattern:

```python
def runs(root):
    for dirpath, _, filenames in os.walk(root):
        if (
            "result.json" in filenames
            and dirpath.endswith("judge_module_logs")
        ):
            yield os.path.dirname(dirpath)
```

The script searches recursively through an experiment directory.

Whenever it locates the expected judge result file, it identifies the corresponding run.

```{raw} html
<div class="m13-card"><div class="m13-folder"><strong>▰ web_results/</strong><div class="m13-indent">▰ Normal/<div class="m13-indent">▰ judge_module_logs/<div class="m13-indent m13-green"><strong>▤ result.json</strong></div></div></div><div class="m13-indent">▰ Hard/<div class="m13-indent">▰ judge_module_logs/<div class="m13-indent m13-green"><strong>▤ result.json</strong></div></div></div><div class="m13-indent">▰ Very Hard/<div class="m13-indent">▰ judge_module_logs/<div class="m13-indent m13-green"><strong>▤ result.json</strong></div></div></div></div><hr><div class="m13-panel "><strong>summarize_runs.py</strong><p class="m13-caption">Collect results and convert them into comparable statistics.</p></div></div>
```

### 17.2 Why the script recalculates the score

The project uses a decoded scoring model of the form:

$$
S=(10N_{\text{Lv3}}+30G)
\left(1+\frac{300-T}{300}\right)
$$

Where:

- $N_{\text{Lv3}}$ is the number of counted Lv3 checkpoints.
- $G$ represents the validated goal/completion bonus in the decoded model.
- $T$ is the mission duration in seconds.

For a complete result where the bonus is awarded, $G=1$.

As discussed in Module 1.2, reaching the goal alone should not be confused with satisfying all requirements for the completion bonus.

The result-processing code uses the judge's raw verdicts to reconstruct the score, rather than simply copying the dashboard's displayed number.

This enables the team to cross-check whether its scoring model and the observed results agree.

### 17.3 Technical code — Full `summarize(run)` implementation

Verbatim from `users/catkin_ws/src/krpc_user/tools/summarize_runs.py`:

```python
def summarize(run):
    with open(os.path.join(run, "judge_module_logs", "result.json")) as f:
        rep = json.load(f).get("JudgeReport", {})
    cps = rep.get("checkpoint_detail", [])
    lv3 = sum(1 for c in cps if c.get("success") and c.get("level") == 3)
    other = sum(1 for c in cps if c.get("success") and c.get("level") != 3)
    goal = bool((rep.get("goal") or {}).get("success"))
    t = (rep.get("mission") or {}).get("duration_sec")
    score = (10 * lv3 + 30 * goal) * (1 + (300 - t) / 300.0) if t is not None else None
    version, handback = "?", ""
    log = os.path.join(run, "user_programs_logs", "user_program_output.log")
    if os.path.exists(log):
        txt = open(log, errors="replace").read()
        m = re.search(r"krpc_user (v[\d.]+)", txt)
        version = m.group(1) if m else "?"
        if "fan mode stopped" in txt or "fan mode could not take over" in txt:
            handback = "  HAND-BACK to JAXA controller"
    n = len(cps) or 0
    level = {6: "easy", 8: "normal", 10: "hard", 12: "veryhard"}.get(n, "%d CPs" % n)
    return "%-28s %-6s %-9s %2d/%-2d Lv3%s  goal %-5s  %6s s  score %6s%s" % (
        os.path.basename(run.rstrip("/")), version, level, lv3, n, (" +%d lower" % other) if other else "",
        goal, "%.1f" % t if t is not None else "-", "%.1f" % score if score is not None else "-", handback)
```

- **Judge verdict parsing:** reads `JudgeReport.checkpoint_detail`, counts `Lv3` vs. lower-band passes separately, checks `goal.success`, and recomputes the score directly from `duration_sec`.
- **Log forensics:** scans `user_program_output.log` with `r"krpc_user (v[\d.]+)"` to tag the program version and flags any `"fan mode stopped"` / `"fan mode could not take over"` hand-back.
- **Difficulty inference:** infers `easy` / `normal` / `hard` / `veryhard` from the number of checkpoints (`6`, `8`, `10`, `12`) so logs from mixed sweeps align cleanly in one table.

---

## 18. Real case study — Audit the W12 scores

Let us reproduce the W12 calculations manually.

The experiment log provides the following values:

| Course | Lv3 checkpoints | Goal validated | Mission time |
|---|---:|---|---:|
| Normal | 8 | Yes | 158.16 s |
| Hard | 10 | Yes | 200.81 s |
| Very Hard | 12 | Yes | 223.72 s |

### 18.1 Normal course

Base score:

$$
B=8(10)+30=110
$$

Remaining time:

$$
300-158.16=141.84
$$

Time multiplier:

$$
M=1+\frac{141.84}{300}
$$

$$
M=1.4728
$$

Final score:

$$
S=110\times1.4728
$$

$$
\boxed{S=162.008\approx162.01}
$$

### 18.2 Hard course

Base score:

$$
B=10(10)+30=130
$$

Time multiplier:

$$
M=1+\frac{300-200.81}{300}
$$

$$
M=1+\frac{99.19}{300}
$$

$$
M\approx1.330633
$$

Final score:

$$
S=130\times1.330633
$$

$$
\boxed{S\approx172.98}
$$

### 18.3 Very Hard course

Base score:

$$
B=12(10)+30=150
$$

Time multiplier:

$$
M=1+\frac{300-223.72}{300}
$$

$$
M=1+\frac{76.28}{300}
$$

$$
M\approx1.254267
$$

Final score:

$$
S=150\times1.254267
$$

$$
\boxed{S=188.14}
$$

```{raw} html
<div class="m13-card"><div class="m13-title">W12 — Audited competition scores</div><img class="m13-diagram" src="../_static/images/module-1.3/w12-scores.svg" alt="W12 audited scores, Normal 162.01, Hard 172.98, Very Hard 188.14"><hr><div class="m13-row"><div class="m13-flex"><p class="m13-caption">Normal</p><div class="m13-kpi ">162.01</div></div><div class="m13-flex"><p class="m13-caption">Hard</p><div class="m13-kpi ">172.98</div></div><div class="m13-flex"><p class="m13-caption">Very Hard</p><div class="m13-kpi ">188.14</div></div></div></div>
```

### 18.4 Average score calculation

Add the three reported scores:

$$
162.01+172.98+188.14=523.13
$$

Divide by three:

$$
\overline{S}
=
\frac{523.13}{3}
$$

$$
\boxed{\overline{S}\approx174.38}
$$

The reported average is therefore reproducible from the recorded data.

### 18.5 Interactive score-audit calculator

```{raw} html
<iframe class="m13-frame" title="Reconstruct a mission score" src="../_static/interactive/module-1.3/score-audit.html" height="540" loading="lazy"></iframe>
```

---

## 19. Submission verification — Testing, packing, freezing and hashing

Imagine that we finally identify a robot version that performs reliably.

Version v2.6 passes our required experiments.

However, developers continue working on the repository after that successful test campaign.

How do we ensure that the code submitted to JAXA is exactly the version that was tested?

This is why the project uses several important release controls.

```{raw} html
<div class="m13-card"><div class="m13-flow"><div class="m13-panel "><strong>Source code — v2.6</strong><p class="m13-caption">All nine submitted Python files</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Run offline tests</strong></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Python 3.6 syntax compatibility gate</strong></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Pack submission archive</strong><p class="m13-caption">KongVong_v2.6.tar.gz</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-orange"><strong>Freeze the certified release</strong><p class="m13-caption">frozen/krpc_v2.6_SUBMIT.zip</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-green-bg"><strong>Verify SHA256 hash</strong><p class="m13-caption">Check that the release bytes match the expected archive.</p></div></div></div>
```

### 19.1 Why Python 3.6 compatibility matters

The robot's runtime, according to the project report, uses Python 3.6.

Suppose you develop your software on a computer with a much newer Python version.

Your program might use modern syntax that works perfectly on your computer but cannot be parsed by the robot's runtime.

For example:

```python
# Requires Python 3.8 or newer
if (distance := calculate_distance()) < 0.05:
    print("Checkpoint reached")
```

A Python 3.6-compatible alternative is:

```python
distance = calculate_distance()

if distance < 0.05:
    print("Checkpoint reached")
```

The team uses an abstract syntax tree check similar to:

```python
import ast
import glob

for filename in glob.glob("scripts/*.py"):
    with open(filename) as file:
        ast.parse(
            file.read(),
            filename,
            feature_version=(3, 6)
        )

print("py3.6 ok")
```

This checks whether the source can be parsed using the specified Python grammar.

**Important limitation:** syntax compatibility does not guarantee complete runtime compatibility.

For instance, a program may use valid Python 3.6 syntax while importing a library introduced in a later Python version. That still requires runtime dependency verification and testing.

### 19.2 What is a frozen version?

A frozen version is an approved software configuration that is preserved separately from ongoing development.

```{raw} html
<div class="m13-card"><img class="m13-diagram" src="../_static/images/module-1.3/frozen-version.svg" alt="Diagram of the frozen v2.6 submission bundle and locked runtime parameters"><p class="m13-caption">Later development must not silently modify the already certified submission.</p></div>
```

### 19.3 What is SHA256?

SHA256 is a cryptographic hash function that generates a 256-bit digest from the contents of a file.

Conceptually, think of it as a very detailed digital fingerprint.

The project's recorded artifact hashes include:

| Artifact | Recorded SHA256 prefix |
|---|---|
| `KongVong_v2.6.tar.gz` | `d716f1cd…` |
| `krpc_v2.6.zip` | `fb87d0cd…` |
| `tests_v2.6.zip` | `1131cf2a…` |

These are abbreviated prefixes. For actual integrity verification, we must compare the full hash.

A command such as:

```bash
sha256sum KongVong_v2.6.tar.gz
```

computes the archive's digest.

If another engineer receives the exact same archive, they can compute its hash and compare it against the expected value.

```{raw} html
<div class="m13-card"><div class="m13-title">Verifying file integrity</div><div class="m13-grid"><div class="m13-panel m13-center"><div class="m13-icon m13-green">▤ ✓</div><strong>Tested archive</strong><div class="m13-panel"><code>d716f1cd…</code></div></div><div class="m13-panel m13-center"><div class="m13-icon m13-green">▤ ✓</div><strong>Received archive</strong><div class="m13-panel"><code>d716f1cd…</code></div></div></div><div class="m13-panel m13-green-bg m13-center"><div class="m13-icon m13-green">✓</div><strong>Matching full hashes</strong><p class="m13-caption">Strong evidence that the file contents are identical.</p></div></div>
```

SHA256 protects file integrity when the expected hash comes from a trusted source. It does not encrypt the contents or independently authenticate who created the archive.

### 19.4 Technical code — Reproducible pre-submission checklist

The repository's actual `users/packing.sh` is a single line:

```bash
tar -zcvf $1.tar.gz catkin_ws/src
```

Before uploading a new archive, run the full check sequence from `users/catkin_ws/src/krpc_user/` (and pack from `users/`):

```bash
# 1. Offline unit tests (mirror judge vs real judge.py, aim_from_here, Held-Karp vs brute force)
python3 -I tests/test_offline.py /path/to/krpc7th-simulator

# 2. Enforce Python 3.6 syntax (ROS Melodic runtime) across every script
python3 -c "import ast, glob; [ast.parse(open(f).read(), f, feature_version=(3, 6)) for f in glob.glob('scripts/*.py')]; print('py3.6 ok')"

# 3. Pack the submission tarball from users/
cd ../../../.. && ./packing.sh KongVong_v2.6

# 4. Record the integrity hash for the experiment log
sha256sum KongVong_v2.6.tar.gz
```

---

## 20. Why the team selected v2.6 instead of v2.5

This is an extremely important engineering decision.

Version v2.5 achieved an impressive individual Normal-course score of approximately 165.6 points.

Why not simply select the version with the highest recorded score?

Because **a robot that occasionally achieves the highest score is not necessarily the most reliable robot**.

The project report describes the choice of v2.6 based on several reasons:

- Comparable performance to v2.5 under realistic pulses.
- Better survival under a slow judge.
- A sequence of twelve perfect web runs across versions since v2.3.
- Zero permanent hand-backs in the relevant validation history.

In the slow-judge study at approximately seven seconds of latency, the report describes a substantial difference:

```{raw} html
<div class="m13-card"><div class="m13-title">Performance under slow-judge conditions</div><div class="m13-row"><strong>v2.5</strong><span>~100 pt</span></div><div class="m13-track"><div style="width:57.142857%;background:#dc2626"></div></div><div class="m13-row"><strong>v2.6</strong><span>~161 pt</span></div><div class="m13-track"><div style="width:92.000000%;background:#16a34a"></div></div><p class="m13-caption">Approximate results reported for the slow-judge comparison, not guaranteed scores for arbitrary missions.</p></div>
```

The difference under that test condition was approximately:

$$
161-100=61\text{ points}
$$

That is a huge reliability advantage.

### Analogy — Choosing a professional driver

Suppose two drivers compete in ten races.

Driver A occasionally wins with an extraordinary time but frequently fails to finish.

Driver B consistently finishes near the top and almost never fails.

If you are selecting a driver for an important competition with limited attempts, Driver B may be the better choice.

Our robot follows the same engineering philosophy.

**Optimize reliable mission performance, not merely the most impressive individual result.**

---

## 21. Labs — Apply what you have learned

### Lab A — Trace `PLAN_LOAD = 0.8`

Try answering these questions before revealing the solution:

1. What does `PLAN_LOAD` control?
2. Which web experiment motivated the investigation?
3. Which probe quantified the disturbance?
4. How was the disturbance force calculated?
5. Which version introduced the headroom improvement?
6. How was the combined solution validated?

```{raw} html
<iframe class="m13-frame" title="Reveal Lab A solution" src="../_static/interactive/module-1.3/lab-a.html" height="130" loading="lazy"></iframe>
```

### Lab B — Audit the W12 experiment

Calculate:

1. Normal-course score.
2. Hard-course score.
3. Very Hard-course score.
4. Average score across the three courses.

Additionally, the W12 Hard log records a recovery event. Extract its trigger time, error magnitude, braking behavior, final CP4 distance and mission outcome.

```{raw} html
<iframe class="m13-frame" title="Reveal Lab B solution" src="../_static/interactive/module-1.3/lab-b.html" height="130" loading="lazy"></iframe>
```

### Lab C — Build your own experiment summarizer

Your task is to write a small Python program that calculates the recorded experiment scores and their average.

Use the following input:

```python
rows = [
    ("normal", 8, True, 158.16),
    ("hard", 10, True, 200.81),
    ("veryhard", 12, True, 223.72)
]
```

First attempt the exercise independently.

```{raw} html
<iframe class="m13-frame" title="Reveal Python solution" src="../_static/interactive/module-1.3/lab-c.html" height="130" loading="lazy"></iframe>
```

### Lab D — The ticket-budget calculation

Assume:

$$
\sigma=15,\qquad SE=1
$$

Questions:

1. How many independent runs are required per version?
2. How many total web tickets are required?
3. How many months are required at 120 tickets per month?
4. Why is a paired offline experiment more efficient?

```{raw} html
<iframe class="m13-frame" title="Reveal Lab D solution" src="../_static/interactive/module-1.3/lab-d.html" height="130" loading="lazy"></iframe>
```

---

## 22. Interactive checkpoint quiz

```{raw} html
<iframe class="m13-frame" title="Module 1.3 assessment" src="../_static/interactive/module-1.3/quiz.html" height="1500" loading="lazy"></iframe>
```

---

## 23. Final cheat sheet

### Repository organization

| Territory | Key responsibility |
|---|---|
| Ours | Develop the submitted robot program |
| JAXA reference | Understand the official environment and rules |
| Evidence | Record, reproduce and validate engineering decisions |

### Experimental methodology

| Principle | Meaning |
|---|---|
| Baseline | The version against which we compare a change |
| Attribution | Determining which modification caused an effect |
| One-change rule | Isolating individual changes whenever practical |
| Pairing | Testing competing versions under matched conditions |
| Regression | A software change that makes performance worse |
| Confounding | Other changes or conditions obscure the effect |
| Confirmation | Verifying that a previously investigated solution works |
| Reproducibility | Ability to repeat and independently verify a result |

### Essential equations

#### Paired version comparison

$$
D_i=Y_{\text{new},i}-Y_{\text{old},i}
$$

#### Average measured improvement

$$
\overline{D}=\frac{1}{n}\sum_{i=1}^{n}D_i
$$

#### Unpaired standard error (equal sample sizes and variance)

$$
SE=\sigma\sqrt{\frac{2}{n}}
$$

#### Required independent runs per version

$$
n=\frac{2\sigma^2}{SE^2}
$$

#### Reconstructing competition score

$$
S=(10N_{\text{Lv3}}+30G)
\left(2-\frac{T}{300}\right)
$$

### Important project evidence

| Experiment | Main lesson |
|---|---|
| E3–E5 | Bundled modifications can obscure regressions |
| E6 | Successful robot movement does not guarantee judge readiness |
| W6 | Disturbances and insufficient correction headroom can cause hand-backs |
| P1 | Probe data helps identify actual physical causes |
| S2 | Controlled offline studies support solution development |
| W7 | Official runs confirm the tested bundle |
| W12 | Raw experiment results can be independently audited |

---

## 24. The entire module in one engineering workflow

```{raw} html
<div class="m13-card"><div class="m13-flow"><div class="m13-panel "><strong>Study the existing system</strong><p class="m13-caption">Read JAXA&#x27;s reference and our software architecture.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Establish a baseline</strong><p class="m13-caption">Measure the current version before changing anything.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-blue"><strong>Investigate the problem</strong><p class="m13-caption">Inspect evidence, formulate a hypothesis and reproduce the failure.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Implement a controlled modification</strong></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-blue"><strong>Evaluate offline</strong><p class="m13-caption">Use paired comparisons and regression tests.</p></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-green-bg"><strong>Confirm through official web runs</strong></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel "><strong>Record the evidence and decision</strong></div><div class="m13-arrow" aria-hidden="true">↓</div><div class="m13-panel m13-green-bg"><strong>Freeze and verify the certified submission</strong></div></div></div>
```

The most important principle to remember from this lesson is:

**Every important engineering decision should have a traceable chain of evidence.**

When we examine a constant such as `PLAN_LOAD = 0.8`, we should not merely ask what the number means. We should also ask why it was selected, what experiments justified it, and whether other alternatives were evaluated.

That is how we move from being programmers who can operate a robot to engineers who understand why the robot operates the way it does.

---

## Next module — Module 1.4: ROS in Plain English (and Module 2.1: Hardware)

Part 1 continues next with **Module 1.4 — ROS in Plain English**, which covers the topics, services, and actions that connect our software to the simulator. After completing Part 1, **Part 2 — Robot Physics** opens with **Module 2.1 — Int-Ball2 Hardware and Life in Microgravity**.

```{raw} html
<div class="m13-card"><div class="m13-photo-row"><div class="m13-photo-wrap"><img class="m13-photo" src="../_static/images/module-1.3/illustration-int-ball2.svg" alt="Conceptual illustration of Int-Ball2 in Kibo cabin"><p class="m13-caption">Replacement illustration</p></div><div class="m13-flex"><strong>We will investigate:</strong><ul><li>The robot&#x27;s mass and inertia.</li><li>Eight-fan thrust allocation.</li><li>Acceleration and braking.</li><li>Why movement in microgravity is challenging.</li><li>Direction-dependent pushing and turning capability.</li><li>How physical limitations influence our software.</li></ul></div></div></div>
```

Consider this question before the next lesson:

If Int-Ball2 is a sphere, and all eight fans produce the same maximum thrust individually, why can the robot push much more strongly in one direction than another?

We will derive the answer mathematically in Module 2.1.
