# Module 5.1 — Web vs. Local: the Three Hidden Antagonists

**Lesson 14 · Master track · Approximately 2 hours**

In Module 2.9, we learned that navigation tells the robot where it was, not necessarily where it is. Today we investigate a different problem: what if our commands and controller work perfectly in the local simulator, yet the robot fails on the web?

The answer is that the two environments do not expose the robot to identical conditions. The supplied investigation identifies three additional web behaviors: a changing gravity vector, a controller action that interrupts our first goal, and a modeled airflow field. The machines also run at different speeds.

**Prerequisites:** Modules 2.6–2.7 (dynamics and fan envelope), 3.1–3.3 (ROS, pipeline and navigation).

## 0. What you will learn

- Explain the difference between local and web simulation, and identify the three disturbances plus the timing difference.
- Convert a Gazebo gravity vector into a force in the ISS coordinate frame.
- Calculate when the fans have enough capacity, how far an overpowered robot can drift, and why braking and recovery matter.
- Explain keep_pose_release and distinguish the two control paths.
- Estimate airflow drag and watchdog time budgets.
- Analyze the judge hold puzzle without assuming unverified clock semantics.
- Use the fidelity ledger to select the cheapest test that actually addresses a claim.
- Follow the source investigation from symptoms to a replayed failure.

All project-specific figures and case-study observations come from the supplied Lesson 14 snapshot, preserved unchanged in the ZIP. Diagrams, calculators and labs are pedagogical models, not new official web test results. The gravity vector here is a simulator disturbance input, not a claim that real ISS gravity switches direction every second. The full web_gravity.json and production repository are not included in the source attachment.

## 1. The mystery: why does the judge collect only 22–27 samples?

Let's answer Module 2.9's teaser before starting. The supplied report describes an approximately 1.0 s judge hold, sampling at roughly 30 Hz. You might expect 30 samples. Yet the web logs show 22–27.

There are two clocks:

- **Wall time:** how much time passes for you at your computer.
- **Simulator time:** how much time the virtual robot experiences.

Real-time factor (RTF) is the ratio of simulator time to wall time.

$$
r=\frac{\Delta t_{\rm sim}}{\Delta t_{\rm wall}}.
$$

At RTF 0.36, every 1 wall-second advances the simulation by 0.36 s. If a 30 Hz simulator-time sampler ran during a one-wall-second hold, it would collect about

$$
N=f_{\rm sim}rH_{\rm wall}=30(0.36)(1)=10.8.
$$

That is about 11 sampling intervals, not 22–27. Something about the assumptions does not fit.

```{raw} html
<div class="hb-card"><div class="hb-title">Naive clock calculation does not match observations</div><div class="m12-barlabel"><span>Expected at RTF 0.36</span><b>10.8</b></div><div class="m12-track"><div style="background:#2563eb;width:36.00%"></div></div><div class="m12-barlabel"><span>Reported low</span><b>22</b></div><div class="m12-track"><div style="background:#d97706;width:73.33%"></div></div><div class="m12-barlabel"><span>Reported high</span><b>27</b></div><div class="m12-track"><div style="background:#d97706;width:90.00%"></div></div><div class="m12-barlabel"><span>1 sim-s at 30 Hz</span><b>30</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">Expected intervals vs reported sample counts.</p></div>
```

### 1.1 Work backward from the observed samples

Assume the sample rate really is 30 per simulator-second and the hold is one wall-second. Ignore endpoints and lost/extra samples for a first estimate.

$$
H_{\rm sim}\approx N/30,\quad
22/30=0.7333,\quad 27/30=0.9000.
$$

The corresponding mean RTF during this hypothetical hold is 0.733–0.900. This is **not** the mission-average 0.36. The source also reports verdict arrival roughly 0.8 simulator-seconds after reporting. If the hold were wall-clock and the local mean RTF during that interval were 0.8, the predicted count is 24; 0.8 sim-seconds also agrees with the reported latency.

```{raw} html
<div class="hb-card"><div class="hb-title">A possible explanation, not a proven clock</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Observation A</span><p>22–27 samples at ~30 sim-Hz</p></div><div class="hb-panel"><span class="hb-badge orange">Observation B</span><p>Verdict after ~0.8 sim-s</p></div></div><p class="hb-caption">Consistent with 1 wall-s at hold RTF ≈ 0.8.</p></div>
```

| Hypothetical hold | RTF during window | Sim-time span | Nominal sample intervals |
|---|---:|---:|---:|
| 1 wall-second at mission-average speed | 0.36 | 0.36 s | 10.8 |
| 1 wall-second at inferred hold speed | 0.73–0.90 | 0.73–0.90 s | 22–27 |
| 1 wall-second at RTF 1.0 | 1.0 | 1.0 s | 30 |
| 1 sim-second at any RTF, sim-rate sampler | any | 1.0 s | 30 |

A faster simulation during a quiet hold is a plausible explanation, not a measured causal finding. Sampling rate, dropped samples, indexing of endpoints, scheduling and verdict latency can also change these numbers. For example, 22 observed points can span 21 intervals, not 22, if the first point is at the window start. Verdict arrival can include time outside the actual assessment window.

```{raw} html
<iframe class="m34-frame" title="Hold clock and sampling-rate comparison" src="../_static/interactive/module-3.4/hold-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 1.2 What do we conclude?

The observations are **consistent with** a wall-time hold and varying RTF, but do not prove this is the judge implementation. The supplied account says C1 established the clock origin, not the hold clock. The team still needs clarification from JAXA. Measure the actual hold boundaries and both clocks; preserve the full specified hold regardless of machine load. The source's one-second drift budget and optional two-second stress hold are engineering safeguards. Do not exploit a potentially shorter evaluation interval; it may not be shorter, and RTF is not universally capped at one.

## 2. Same robot, different environment

Imagine training for an exam in an empty practice hall, then sitting the exam in a room where someone can push you sideways, interrupt your first command, and create air currents. You practiced the technique, but you did not practice those disturbances.

```{raw} html
<figure class="m34-figure m34-photo"><img src="../_static/images/module-3.4/photos/whitson-kibo.jpg" alt="NASA astronaut Peggy Whitson floating in Kibo, 22 June 2017. Real microgravity context, not a web simulator trial." loading="lazy"><figcaption>NASA astronaut Peggy Whitson floating in Kibo, 22 June 2017. Real microgravity context, not a web simulator trial. Photo: <a href="https://commons.wikimedia.org/wiki/File:ISS-52_Peggy_Whitson_floats_inside_Japan%E2%80%99s_Kibo_lab.jpg">NASA Johnson Space Center, ISS052-E-006299</a> · Public domain (NASA); resized preview.</figcaption></figure>
```

The real Kibo cabin has physical boundaries, equipment and microgravity. The local and web simulators model a version of that room. In the supplied project investigation, the local Gazebo package was valuable for real judge integration, collision mesh and fan pipeline; it lacked web-specific disturbance behavior.

```{raw} html
<div class="hb-card"><div class="hb-title">Same modeled robot, different disturbance coverage</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Local Gazebo</span><p>Judge + mesh + fan pipeline<br>No reported web gravity/KPR<br>Wind files missing</p></div><div class="hb-panel"><span class="hb-badge orange">Web</span><p>Gravity changes<br>KPR + airflow behavior<br>Different RTF</p></div></div><p class="hb-caption">Do not treat local success as web robustness.</p></div>
```

| Factor | Local package (source account) | Web (source account) | Why it matters |
|---|---|---|---|
| Gravity module | Missing | Gravity vector updated each second | Major external force |
| keep_pose_release (KPR) | Missing | First goal preemption observed | Mission correctness |
| Airflow plugin | Wind files unavailable | CFD field plus noise | Additional drag |
| Real-time factor | Mac example ≈0.5 | Mission average ≈0.36 | Wall-clock budgets, possible mixed-clock timing |

The key engineering mistake is treating “passed locally” as “proven robust on the web.” Each environment tests a different part of the problem. We can make cheap offline models of missing disturbances, then confirm them against actual evidence.

```{raw} html
<div class="hb-card"><div class="hb-title">Three different types of disturbance</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge red">Gravity</span><p>External force<br>Can overpower fans<br>Limit then recover</p></div><div class="hb-panel"><span class="hb-badge orange">KPR</span><p>Action preemption<br>Changes owner<br>Bounded retry</p></div><div class="hb-panel"><span class="hb-badge blue">Airflow</span><p>Fluid drag<br>Often smaller scale<br>Quantify first</p></div></div><p class="hb-caption">Timing (RTF) is an additional environment difference.</p></div>
```

### 2.1 Three simple analogies

1. The **shover** pushes you from any side. Sometimes you cannot push back strongly enough. Leave room, limit the displacement and then return when possible.
2. The **wheel-grabber** interrupts your first steering instruction. More force cannot solve an interrupted goal. Detect the failure and follow the approved bounded retry policy.
3. The **draft** is air flowing through a vent. Its modeled effect may be small in flight, but we calculate before dismissing it.

The room also runs in slow motion from the perspective of wall time. This matters to timeouts, not because physical seconds change, but because the machine advances simulated time more slowly.

## 3. Antagonist 1 — Gravity as an external force

### 3.1 The difference between acceleration and force

The web module in the source updates the Gazebo gravity vector g in m/s². This changes the simulated acceleration experienced by the robot. To compare it with fans, use Newton's second law.

$$
F=ma.
$$

The source's Gazebo-to-ISS mapping is

$$
a_{\rm ISS}=(-g_y,-g_x,-g_z),\qquad
F_{\rm ISS}=3.216(-g_y,-g_x,-g_z)\ {\rm N}.
$$

Always distinguish coordinate transformations from physical motion. A positive Gazebo X acceleration maps to negative ISS Y in this convention. A positive Gazebo Z maps to negative ISS Z (toward the deck under the source convention). The fan limits from Module 2.7 are **body-frame** limits; rotate the external direction into body axes before comparing with those limits.

```{raw} html
<div class="hb-card"><div class="hb-title">Map Gazebo acceleration into ISS coordinates</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Gazebo input (m/s²)</span><p>gx, gy, gz<br>Example gx = −0.039497</p></div><div class="hb-panel"><span class="hb-badge green">ISS acceleration</span><p>(−gy, −gx, −gz) × mass<br>→ +ISS Y force</p></div></div><p class="hb-caption">Rotate ISS force into body frame before comparing with fan capacity.</p></div>
```

For example, take g=(−0.039497, 0.0021, 0.0021) m/s². The mapped acceleration is (−0.0021, +0.039497, −0.0021). Multiply each by mass:

$$
F=(-0.0067536,\ +0.12702235,\ -0.0067536)\ {\rm N}.
$$

In millinewtons this is (−6.754, +127.022, −6.754) mN. Dominant force +ISS Y; small baseline components still exist. The last component points downward. The source gives approximate other-axis baseline values for this worked example; the full original row would be needed to confirm them exactly.

```{raw} html
<iframe class="m34-frame" title="Gazebo gravity to ISS force" src="../_static/interactive/module-3.4/force-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 3.2 Baseline gravity: the small, continuous push

The source gives a typical vector (0.0022, 0.0021, 0.0021) m/s².

$$
F_{\rm ISS}=(-6.7536,-7.0752,-6.7536)\ {\rm mN}.
$$

Vector magnitude:

$$
\begin{aligned}
\|F\| &= 3.216\sqrt{0.0022^2+0.0021^2+0.0021^2}\\
&=0.01189\ \mathrm N\approx11.89\ \mathrm{mN}.
\end{aligned}
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Baseline: component magnitudes vs vector norm (mN)</div><div class="m12-barlabel"><span>ISS |Fx|</span><b>6.75 mN</b></div><div class="m12-track"><div style="background:#2563eb;width:56.28%"></div></div><div class="m12-barlabel"><span>ISS |Fy|</span><b>7.08 mN</b></div><div class="m12-track"><div style="background:#2563eb;width:58.96%"></div></div><div class="m12-barlabel"><span>ISS |Fz|</span><b>6.75 mN</b></div><div class="m12-track"><div style="background:#2563eb;width:56.28%"></div></div><div class="m12-barlabel"><span>Vector length</span><b>11.89 mN</b></div><div class="m12-track"><div style="background:#d97706;width:99.05%"></div></div><p class="hb-caption">Bars compare component magnitudes and resultant norm.</p></div>
```

Why does the source mention both 7 mN and 11.9 mN? The first is approximately the largest single-axis component, the second is the total vector length. Never compare per-axis and vector norms without saying which you mean.

The integral acceleration cap I_MAX = 0.02 m/s² corresponds to a mass-scaled value of 3.216 × 0.02 = 0.06432 N = 64.32 mN. Whether that correction can be realized depends on the integral zone, axis/norm convention, controller limits, competing thrust and current state.

### 3.3 Pulse catalogue: the push becomes much stronger

The supplied report describes 15 probed recordings, 101 pulses total: 39 on Gazebo X, 27 on Y, 35 on Z. The sum is 101. Each run had 4–11 pulses, durations 1–16 s, with peak components around 0.043–0.0441 m/s².

```{raw} html
<div class="hb-card"><div class="hb-title">101 reported pulses across 15 recordings</div><div class="m12-barlabel"><span>Gazebo X</span><b>39</b></div><div class="m12-track"><div style="background:#2563eb;width:97.50%"></div></div><div class="m12-barlabel"><span>Gazebo Y</span><b>27</b></div><div class="m12-track"><div style="background:#d97706;width:67.50%"></div></div><div class="m12-barlabel"><span>Gazebo Z</span><b>35</b></div><div class="m12-track"><div style="background:#16a34a;width:87.50%"></div></div><p class="hb-caption">4–11 pulses per run; durations 1–16 s.</p></div>
```

At the reported maximum component of 0.0441:

$$
3.216(0.0441)=0.1418256\ \mathrm N=141.8256\ \mathrm{mN}.
$$

A rough exposure estimate for a 4-second mean duration and a 200-second mission would be 4 × 4/200 = 8% to 11 × 4/200 = 22%. That is an illustrative occupancy calculation, not a measured occupancy across the actual files. For a 300 s mission, those sums give 5.3–14.7% instead. Overlapping pulses on different axes must be counted as a union, not summed blindly.

```{raw} html
<iframe class="m34-frame" title="Rough pulse occupancy estimate" src="../_static/interactive/module-3.4/occupancy-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 4. Can the fans resist a pulse?

### 4.1 Revisit the fan envelope

A fan-driven robot can push harder in some directions than in others. The source gives the pure-translation envelope in body axes:

```{raw} html
<div class="hb-card"><div class="hb-title">Pure translation capacity vs peak gravity force (mN)</div><div class="m12-barlabel"><span>Nose ±X</span><b>181</b></div><div class="m12-track"><div style="background:#16a34a;width:95.26%"></div></div><div class="m12-barlabel"><span>Peak component</span><b>141.83</b></div><div class="m12-track"><div style="background:#dc2626;width:74.65%"></div></div><div class="m12-barlabel"><span>Body ±Z</span><b>122</b></div><div class="m12-track"><div style="background:#2563eb;width:64.21%"></div></div><div class="m12-barlabel"><span>Body ±Y</span><b>99.6</b></div><div class="m12-track"><div style="background:#d97706;width:52.42%"></div></div><div class="m12-barlabel"><span>Weak diagonal</span><b>71</b></div><div class="m12-track"><div style="background:#9ca3af;width:37.37%"></div></div><p class="hb-caption">Full capacity; torque demand reduces available force.</p></div>
```

| Direction in body frame | Capacity (N) | Peak component / capacity |
|---|---:|---:|
| Nose ±X | 0.181 | 0.784 |
| ±Z | 0.122 | 1.162 |
| ±Y | 0.0996 | 1.424 |
| Weakest diagonal | 0.071 | 1.998 |

Numbers use the 0.1418256 N peak component. With full ideal pure-translation capacity, the nose row has sufficient authority in this isolated comparison. The other rows are overpowered. Even the nose does **not** guarantee zero drift: initial velocity, lag, torque demand, orientation, other force components and allocated headroom matter.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/force-balance.svg" alt="Opposing force helps even when it is too small" loading="lazy"></figure>
```

Consider a person trying to stand still against a strong stream of water. If the current pushes with 140 units of force and the person can oppose only 95, there is still 45 units pushing them downstream. Fighting does not make the current disappear, but it matters enormously.

### 4.2 Runtime cap and net acceleration

The source runtime allocation cap is LOAD_MAX=0.95. For an ideal, direction-aligned, initially stationary robot resisting a scalar pulse F using a steady opposed pure-translation capacity C:

$$
F_{\rm oppose}=0.95C,\quad
F_{\rm net}=\max(0,F-F_{\rm oppose}),\quad a_{\rm net}=F_{\rm net}/m.
$$

The max with zero represents a controller able to match a weaker disturbance without intentionally overcorrecting. It is not a model of what happens if you blindly apply the full opposing force. The 95% scaling is an ideal envelope comparison, not a new guarantee that arbitrary mixed wrenches realize 95% of each single-axis capacity.

```{raw} html
<iframe class="m34-frame" title="Ideal scalar force authority" src="../_static/interactive/module-3.4/capacity-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 4.3 Calculate position and velocity, not only force

Assume constant net acceleration, zero initial velocity, no contacts and no other force.

$$
\Delta v=a_{\rm net}T,\qquad d=\tfrac12a_{\rm net}T^2.
$$

Use a **rounded 0.14 N** pulse for the following table, not the exact peak 0.1418256 N. Duration T=16 s, mass 3.216 kg.

Example, body Y:

$$
\begin{aligned}
F_{\rm oppose}&=0.95(0.0996)=0.09462\ \mathrm N,\\
F_{\rm net}&=0.14-0.09462=0.04538\ \mathrm N,\\
a_{\rm net}&=0.04538/3.216=0.0141107\ \mathrm{m/s^2},\\
d&=0.5(0.0141107)(16^2)=1.80617\ \mathrm m,\\
\Delta v&=0.22577\ \mathrm{m/s}.
\end{aligned}
$$

| Body direction | Opposing cap (mN) | Residual (mN) | Acceleration (m/s²) | Excursion at 16 s (m) |
|---|---:|---:|---:|---:|
| Nose X | 171.95 | 0 | 0 | 0 |
| Z | 115.90 | 24.10 | 0.007494 | 0.9592 |
| Y | 94.62 | 45.38 | 0.014111 | 1.8062 |
| Weakest | 67.45 | 72.55 | 0.022559 | 2.8876 |

```{raw} html
<div class="hb-card"><div class="hb-title">16 s pulse: ideal pulse-end excursion</div><div class="m12-barlabel"><span>Nose X</span><b>0.000 m</b></div><div class="m12-track"><div style="background:#16a34a;width:1.00%"></div></div><div class="m12-barlabel"><span>Body Z</span><b>0.959 m</b></div><div class="m12-track"><div style="background:#2563eb;width:17.13%"></div></div><div class="m12-barlabel"><span>Body Y</span><b>1.806 m</b></div><div class="m12-track"><div style="background:#d97706;width:32.25%"></div></div><div class="m12-barlabel"><span>Weak diag</span><b>2.888 m</b></div><div class="m12-track"><div style="background:#dc2626;width:51.56%"></div></div><div class="m12-barlabel"><span>Unopposed</span><b>5.572 m</b></div><div class="m12-track"><div style="background:#9ca3af;width:99.50%"></div></div><p class="hb-caption">From rest, constant 0.14 N force, excludes braking slide.</p></div>
```

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/excursion-curves.svg" alt="Displacement grows quadratically during a constant pulse" loading="lazy"></figure>
```

Without opposing force:

$$
a=0.14/3.216=0.0435323,\quad
\Delta v=0.69652\ \mathrm{m/s},\quad d=5.57214\ \mathrm m.
$$

Compare no control against fighting the pulse on Y: 5.57 m versus 1.81 m. Even an insufficient actuator can considerably reduce displacement.

```{raw} html
<iframe class="m34-frame" title="Constant pulse excursion and threshold crossing" src="../_static/interactive/module-3.4/pulse-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 4.4 How long does it take to reach the tracking threshold?

Rearrange the formula under the same initial-rest assumptions:

$$
T_{\rm cross}=\sqrt{2d_{\rm limit}/a_{\rm net}}.
$$

For body Y and 1 m threshold: √(2/0.0141107)=11.91 s. At 2 m: ≈16.84 s. A 16-second pulse crosses the old 1 m threshold but not the new 2 m threshold in this ideal scalar model.

For the weakest direction at the new 2 m threshold: √(4/0.0225591)≈13.32 s, so a 16-second pulse still exceeds it. Note that actual tracking-error thresholds depend on the moving reference, geometry and time history; these are explanatory calculations, not proof of the exact controller's trigger.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/threshold-crossing.svg" alt="Old and new tracking thresholds: explanatory comparison" loading="lazy"></figure>
```

This is the rationale behind the source's TRACK_POS_FAIL_M=2.0 (raised from 1.0 in v2.2) and MAX_RECOVERIES=3 (v2.5). A less aggressive tracking-error failure threshold avoids aborting some returnable excursions; bounded recovery handles severe cases instead of pursuing a reference indefinitely. It does not make a 2 m excursion safe everywhere.

### 4.5 The pulse stops, but the robot does not

The source's excursion table describes the instant the pulse ends, not total maximum distance. Imagine pushing a shopping cart for 16 seconds, then letting go. It still has velocity. In microgravity a free-flying robot must spend additional distance and time braking.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/braking-after-pulse.svg" alt="The end of a pulse is not the end of travel" loading="lazy"></figure>
```

For illustrative body Y, end speed ≈0.22577 m/s. If after the pulse we obtain constant opposite braking acceleration 0.09462/3.216 ≈0.02942 m/s² (ignore baseline and all other forces):

$$
t_{\rm brake}=v/a_b\approx7.67\ {\rm s},
\qquad
d_{\rm brake}=v^2/(2a_b)\approx0.866\ {\rm m}.
$$

Peak displacement from initial point in this ideal continued fight then brake example would be ≈1.806+0.866=2.67 m, even though the pulse-end excursion was below 2 m. In real control the vehicle may change direction, move relative to the reference, brake in a different attitude, or hit an obstacle before then. This is why we cannot interpret the threshold as a collision or recovery guarantee.

```{raw} html
<iframe class="m34-frame" title="Pulse end, then ideal braking" src="../_static/interactive/module-3.4/braking-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The recovery sequence is conceptual: recognize a large tracking error, stop increasing departure, bring motion under control, then return or replan if the environment and state permit. Respect bounded retries, contact clearance, remaining time, healthy navigation and the actual abort/handoff contract.

```{raw} html
<div class="hb-card"><div class="hb-title">Bounded recovery is different from ignoring error</div><div class="m12-steps"><div class="m12-step"><b class="red">Detect</b><br><span class="hb-caption">Big error</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Brake</b><br><span class="hb-caption">Fresh nav</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Assess</b><br><span class="hb-caption">Space/t</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Return</b><br><span class="hb-caption">Bounded</span></div></div><p class="hb-caption">Does not imply guaranteed recovery in all states.</p></div>
```

## 5. Antagonist 2 — keep_pose_release (KPR)

Gravity changes actual physical motion. KPR is different: a software action changes **who is controlling** the robot.

### 5.1 Understand preemption before discussing the remedy

Recall from Module 2.8 that a newer action goal can preempt the running goal. Suppose you tell a driver to go to checkpoint 2, then a second dispatcher sends “hold position” eight milliseconds later. The initial request no longer owns the controller.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/kpr-timeline.svg" alt="First move is interrupted by a newer action goal" loading="lazy"></figure>
```

The source reports a web behavior associated with the first /ctl/command goal after Mission Start: approximately 8 ms later, keep_pose_release can send a new goal, terminating the previous move (result 1 in the supplied account). Eight milliseconds is 0.008 s — shorter than a 20 ms control period at 50 Hz simulated.

This is not random fan insufficiency; adding more force would not fix lost goal ownership. Instead, detect the actual action result, verify mission state and follow the bounded retry policy.

### 5.2 JAXA path vs. fan path

| Path | First goal | Potential interference | Source mitigation |
|---|---|---|---|
| Stock JAXA (v1.x) | MOVE_TO_ABSOLUTE_TARGET | First move terminated (result 1) | Retry approximately 0.5 s later, at most two tries in source policy |
| Custom fan mode (v2.x) | STAND_BY | ctl_only could leave standby and return to KEEP_POSE | Status watchdog re-sends standby, bounded at eight requests |

```{raw} html
<div class="hb-card"><div class="hb-title">One preemption, two control paths</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Stock JAXA</span><p>Move goal aborted<br>Check action result<br>Bounded retry</p></div><div class="hb-panel"><span class="hb-badge orange">Custom fan path</span><p>Possible stock wake-up<br>Monitor status<br>Bounded standby retry</p></div></div><p class="hb-caption">Fan re-engagement was offline insurance in the source account.</p></div>
```

Why use standby in the fan path? The custom controller needs ownership of direct wrench commands; if the stock controller is active, control can conflict. Re-engagement is conditional, not permission for an endless command fight. Verify actual goal ownership, status freshness and safe handoff.

### 5.3 What was actually observed?

The supplied project evidence: W1 first moves aborted in 6/6 web runs; v1.4.1 lost the first checkpoint each time (Normal CP2, Hard CP7, Very hard CP1). W2: first move aborted 3/3, but each scheduled retry succeeded. That is useful evidence for the move-goal path, not a universal success probability.

```{raw} html
<div class="hb-card"><div class="hb-title">Reported KPR trials: evidence versus insurance</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Run</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">First move</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Outcome</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">W1</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">6/6 aborted</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">6 lost first CP</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">W2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3/3 aborted</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3 retries succeeded</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">W6/W7 fan</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">No wake-up warnings</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Trigger unobserved</td></tr></tbody></table></div><p class="hb-caption">Small samples do not establish universal probabilities.</p></div>
```

W6/W7 in fan mode reportedly gave no wake-up warning. It could mean KPR lands before engagement, targets move goals specifically, or that another condition explains it; the trigger is not established. Therefore the custom fan path re-engagement branch is **insurance exercised offline**, not a live-observed recovery event.

A retry wait of 0.5 s is the source's nominal delay. Actual cost includes goal delivery, action response, processing and time-domain semantics. Missing a checkpoint costs a mission objective, not just a half-second wait.

```{raw} html
<iframe class="m34-frame" title="Command preemption and bounded retry timing" src="../_static/interactive/module-3.4/kpr-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 6. Antagonist 3 — Airflow

There is air inside the cabin. Ventilation and airflow can exert forces on objects. The source identifies a CFD field (pcd_mhi_plus_noise) in the web plugin. CFD is computational fluid dynamics — a numerical model of how a fluid moves. The supplied local package lacked wind files and printed “Out of Area” warnings.

```{raw} html
<figure class="m34-figure m34-photo"><img src="../_static/images/module-3.4/photos/wall-vent.jpg" alt="Real terrestrial wall ventilation outlet, an analogy for airflow; not the actual Kibo vent." loading="lazy"><figcaption>Real terrestrial wall ventilation outlet, an analogy for airflow; not the actual Kibo vent. Photo: <a href="https://commons.wikimedia.org/wiki/File:Air_vent_on_wall.jpg">ambabheg</a> · CC BY 2.0 <a href="https://creativecommons.org/licenses/by/2.0/">license</a>; resized preview.</figcaption></figure>
```

This is an ordinary Earth ventilation outlet, not actual Kibo ventilation hardware. The physical idea is the same: air can push an object. The model's drag depends on **relative airflow speed**, not necessarily only on commanded robot speed.

### 6.1 Square-law drag and a numerical comparison

For an unchanged density, drag coefficient and area, a common drag model scales with squared relative speed:

$$
F_D=\tfrac12\rho C_D A\,v_{\rm rel}^2.
$$

The source gives a reference 0.027 N at 1.1 m/s. Under identical conditions and assuming relative speed 0.25 m/s:

$$
F_D=0.027\left(\frac{0.25}{1.1}\right)^2
=0.0013946\ \mathrm N=1.3946\ \mathrm{mN}.
$$

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/drag-curve.svg" alt="Drag rises with squared relative air speed" loading="lazy"></figure>
```

Compare with gravity:

| Reference force | Magnitude | Reference / modeled cruise drag |
|---|---:|---:|
| Baseline gravity norm | ≈11.89 mN | ≈8.5 |
| Peak gravity component | 141.83 mN | ≈101.7 |
| Planned-force example | 110 mN | ≈78.9 |

```{raw} html
<div class="hb-card"><div class="hb-title">Cruise drag is small compared with pulse force (mN)</div><div class="m12-barlabel"><span>Cruise drag</span><b>1.395</b></div><div class="m12-track"><div style="background:#2563eb;width:1.00%"></div></div><div class="m12-barlabel"><span>Gravity baseline</span><b>11.89</b></div><div class="m12-track"><div style="background:#16a34a;width:7.92%"></div></div><div class="m12-barlabel"><span>Planned push ex.</span><b>110</b></div><div class="m12-track"><div style="background:#d97706;width:73.33%"></div></div><div class="m12-barlabel"><span>Peak pulse comp.</span><b>141.83</b></div><div class="m12-track"><div style="background:#dc2626;width:94.55%"></div></div><p class="hb-caption">Common force scale in mN.</p></div>
```

At half the reference speed, drag is one-quarter. At twice the speed, it is four times larger under the same assumptions. If the air moves toward the robot, relative speed can exceed robot speed. The source estimates the effect is small compared to gravity pulses; this is a model-based prioritization, not a universal proof of negligible airflow.

### 6.2 Torque comparison

If effective lever arm is at most 0.1 m and perpendicular to the drag force:

$$
|\tau|\le F_D r=1.3946\times0.1=0.13946\ \mathrm{mN\,m}.
$$

That is ~1.70% of a source Z torque capacity 8.19 mN·m, but roughly 70% of the low end (0.2 mN·m) of the cited commanded-torque range, and ~13% of the high end (1.1). So drag torque is small relative to capacity under these assumptions, not necessarily small compared with every correction. Check local flow, lever, and precision needs.

```{raw} html
<iframe class="m34-frame" title="Relative-speed drag and torque scale" src="../_static/interactive/module-3.4/drag-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Transferable lesson:** quantify the missing disturbance and state the assumptions. A smaller modeled force may be acceptable to omit in an early robustness sweep, but it can still matter near sensitive thresholds. The local warnings in E1 were classified as harmless for that test objective, not evidence that airflow never matters.

## 7. Real-time factor: slow simulation, normal physics

### 7.1 Two clocks in detail

Real-time factor is simulated seconds divided by elapsed wall seconds. A simulator at r=0.5 takes 2 wall-seconds to advance 1 simulated second. At r=0.36, it takes 2.7778 wall-seconds.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/rtf-clocks.svg" alt="One laptop second advances two different simulations" loading="lazy"></figure>
```

If a controller commands 50 updates per simulator-second, its average update rate with respect to wall time is 50r. At 0.36, 18 updates per wall-second. The 20 ms sim-time update period is still 20 ms of modeled physics when simulation-time clocks and scheduling behave as intended.

```{raw} html
<div class="hb-card"><div class="hb-title">50 Hz in simulated time: average wall update rate</div><div class="m12-barlabel"><span>RTF 1.00</span><b>50 Hz</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><div class="m12-barlabel"><span>RTF 0.50</span><b>25 Hz</b></div><div class="m12-track"><div style="background:#2563eb;width:50.00%"></div></div><div class="m12-barlabel"><span>RTF 0.36</span><b>18 Hz</b></div><div class="m12-track"><div style="background:#d97706;width:36.00%"></div></div><p class="hb-caption">Assumes loop and simulation clock remain aligned.</p></div>
```

The source says its main timing uses rospy.get_time() and rospy.Rate(), with the simulation time configured. If these clocks indeed share ROS sim-time and no wall-clock deadline or data delivery introduces a dependency, behavior in simulated time can remain stable as RTF changes. Real scheduling, missed messages and asynchronous nodes can still create differences, so verify rather than assuming. The intended architectural property is **time-domain consistency**.

### 7.2 Why the local watchdog needs 12 minutes

The source's local launch script has a 600 wall-second default watchdog. Suppose the mission budget is 300 simulated seconds and RTF 0.5.

$$
T_{\rm wall,mission}=300/0.5=600\ {\rm s}=10\ {\rm min}.
$$

Now add 12 simulated seconds of startup under the same average RTF:

$$
T_{\rm wall,total}=(300+12)/0.5=624\ {\rm s}=10\ {\rm min}\ 24\ {\rm s}.
$$

The 600-second watchdog can expire before the full budget plus startup elapses. The provided local command:

~~~bash
LEVELS=veryhard playTime=12m bash ./simulation.sh
~~~

720 seconds allows 96 wall-seconds of slack in this example. 720 is 20% above the mission-only 600 s and 15.38% above total 624 s. At RTF 0.36: mission alone 833.33 s (13.89 min), including 12 sim-s startup 866.67 s (14.44 min). A 12-minute watchdog is not adequate at that lower average speed.

```{raw} html
<div class="hb-card"><div class="hb-title">A 300 sim-s mission plus 12 sim-s startup (wall s)</div><div class="m12-barlabel"><span>Default watchdog</span><b>600 s</b></div><div class="m12-track"><div style="background:#dc2626;width:68.18%"></div></div><div class="m12-barlabel"><span>Local r = 0.5 total</span><b>624 s</b></div><div class="m12-track"><div style="background:#2563eb;width:70.91%"></div></div><div class="m12-barlabel"><span>12-min watchdog</span><b>720 s</b></div><div class="m12-track"><div style="background:#16a34a;width:81.82%"></div></div><div class="m12-barlabel"><span>Web r = 0.36 total</span><b>867 s</b></div><div class="m12-track"><div style="background:#d97706;width:98.48%"></div></div><p class="hb-caption">12 m watchdog gives 96 s slack locally; insufficient at r = 0.36.</p></div>
```

For variable RTF, use measured wall/sim durations or a conservative scenario rather than a single average that excludes startup or pauses. Never modify competition-defined time limits; this command is for the source's **local** simulation harness only.

```{raw} html
<iframe class="m34-frame" title="Startup-inclusive wall time budget" src="../_static/interactive/module-3.4/watchdog-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 7.3 A diagnostic ratio is the reciprocal of RTF

The source's startup_probe reports:

~~~python
ratio = wall_span / ros_span if ros_span > 0.5 else float('nan')
~~~

At RTF 0.36, ratio ≈2.7778, not 0.36. Example: ROS advances 18 s in 50 wall-s. RTF=18/50=0.36; wall_span/ros_span=50/18=2.7778. A ratio is a diagnostic measurement, not itself a control timeout. The clocks' origin and whether ROS time uses sim time must also be verified.

```{raw} html
<iframe class="m34-frame" title="Wall and ROS-clock diagnostic ratios" src="../_static/interactive/module-3.4/clock-ratio.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 8. Read a real recording — the supplied run 1 trace

The report identifies run 1 as Hard/KongVong_v2.0.tar.gz_1_20261123153756, a run that handed back on leg 2. A row in web_gravity.json has the format [time, gx, gy, gz] and nominal 1 s spacing. The full JSON is not attached, so we use the nine reported pulse plateaus rather than inventing a full recorded time series.

```{raw} html
<div class="hb-card"><div class="hb-title">Each recording row carries time and three axes</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Gravity time</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">gx (m/s²)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">gy (m/s²)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">gz (m/s²)</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">32.137</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−0.039497</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">≈0.0021</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">≈0.0021</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">33.137</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−0.039497</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">≈0.0021</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">≈0.0021</td></tr></tbody></table></div><p class="hb-caption">Illustrative rows from the supplied plateau.</p></div>
```

| Gravity clock range (s, rounded) | Gazebo axis / value (m/s²) | Samples / nominal duration | Dominant ISS direction | Magnitude (mN) |
|---|---|---:|---|---:|
| 27.1–29.1 | gy +0.019796 | 3 | −X | 63.7 |
| 32.1–36.1 | gx −0.039497 | 5 | +Y | 127.0 |
| 68.1–72.1 | gx +0.044100 | 5 | −Y | 141.8 |
| 97.1–98.1 | gx −0.033503 | 2 | +Y | 107.7 |
| 143.1–145.1 | gz −0.018620 | 3 | +Z | 59.9 |
| 148.1–149.1 | gy −0.040817 | 2 | +X | 131.3 |
| 176.1 | gz +0.042316 | 1 | −Z | 136.1 |
| 240.1 | gz −0.033516 | 1 | +Z | 107.8 |
| 275.1–276.1 | gz −0.018620 | 2 | +Z | 59.9 |

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/run1-pulses.svg" alt="Nine source-reported pulse plateaus, three axes" loading="lazy"></figure>
```

Notice the endpoint trap. Five successive samples at 32.137, 33.137, 34.137, 35.137, 36.137 span four seconds from first to last. With each value held for the next 1 s interval, total plateau duration is five seconds (approximately [32.137,37.137)). Confirm actual timestamps and zero-order hold behavior in the original recording.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/pulse-sampling.svg" alt="Five held values cover five one-second intervals" loading="lazy"></figure>
```

### 8.1 Worked Lab A trace: five-second +Y pulse

Use gx = −0.039497, m = 3.216, T = 5 s. Dominant force +Y = 0.127022 N. Assume body Y aligned with ISS Y, ignore other forces and torque, start at rest. This is the source's scalar comparison.

Unopposed:

$$
a=0.039497,\quad \Delta v=0.197485\ \mathrm{m/s},\quad
d=0.5(0.039497)(25)=0.4937125\ \mathrm m.
$$

Oppose at 95% of 0.0996 N:

$$
\begin{aligned}
F_{\rm net}&=0.127022-0.09462=0.032402\ \mathrm N,\\
a_{\rm net}&=0.032402/3.216\approx0.010075,\\
\Delta v&\approx0.05038\ \mathrm{m/s},\\
d&\approx0.12594\ \mathrm m.
\end{aligned}
$$

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/five-second-pulse.svg" alt="+Y example: fighting cuts excursion about 3.92×" loading="lazy"></figure>
```

Fighting cuts the ideal pulse-end displacement by 0.4937/0.1259≈3.92. You cannot hold perfectly, but you can limit motion and recover if the physical situation allows.

```{raw} html
<iframe class="m34-frame" title="Rounded run-1 plateau — ideal dominant-axis excursion" src="../_static/interactive/module-3.4/trace-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 8.2 Align the gravity clock and mission clock

The supplied W6-H narrative reports handback around mission t=37.5 s. Assume Mission Start coincides with gravity clock 10 s. A plateau [32.137,37.137) now maps to [22.137,27.137) mission seconds. The post-pulse interval before abort would be 37.5−27.137=10.363 s.

If error grows around 0.06 m/s through this period, increase ≈0.622 m. That is comparable with the cited 0.6 m handback threshold from v2.0. The supplied rough 11 s reasoning uses rounded last sample/end timing. Our explicit held-interval convention gives about 10.4 s.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/align-clocks.svg" alt="Two time origins must be aligned before causation" loading="lazy"></figure>
```

This reconstruction is a hypothesis, not a synchronized trace. To establish causation, align actual Mission Start from judge.log, gravity timestamps and controller telemetry; account for initial error, velocity, reference motion and all concurrent pulses.

## 9. Downward pulses and clearance: the W10 lesson

What if the shover pushes downward instead of sideways?

The source's W10 Normal account reports gz=+0.0408 m/s² for 3 s, giving dominant downward ISS Z force

$$
F_z=-3.216(0.0408)=-0.1312128\ \mathrm N.
$$

If a target centre were h=0.104 m above the deck and the robot represented by a radius R=0.100 m, the geometric skin-to-deck clearance is h−R=0.004 m = 4 mm. Deck geometry, attitude, body shape and actual centre position matter; this is the simple radius approximation described in the source.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/floor-clearance.svg" alt="A tiny skin-to-deck gap changes the problem" loading="lazy"></figure>
```

Even a small unopposed downward acceleration at this clearance can cause contact. Using body Z capacity aligned upward and a 95% cap, force deficit 0.13121−0.11590=0.01531 N, or acceleration 0.004761 m/s². From rest, ideal time to traverse 4 mm is √(0.008/0.004761)≈1.30 s, within a 3 s pulse. Real attitude, velocity, torque allocation and contact geometry can alter this dramatically.

```{raw} html
<iframe class="m34-frame" title="Simple downward pulse and deck clearance" src="../_static/interactive/module-3.4/clearance-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The source report describes a 0.146 m sink and angular rate around 45°/s in the W10 episode. A large unexpected spin can indicate contact, particularly when coincident with low clearance and an adverse force. With 45°/s = 0.7854 rad/s and a hypothesized 0.5 s change interval, required angular acceleration ≈1.57 rad/s²; if the source's inferred inertia and axis give ~20 mN·m, that exceeds the cited 8.19 mN·m Z capacity. This motivates a contact hypothesis; it does not prove contact from torque arithmetic alone. Confirm timing, axis, inertia, actual wrench and collision evidence.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/contact-mechanism.svg" alt="Downward force can create contact and spin" loading="lazy"></figure>
```

Do not confuse angular rate (45°/s) with accumulated attitude change (60° in the later replay comparison). The source's 0.146 m and 0.13 m displacement figures refer to different reported measurements/definitions; consult original logs before treating them as interchangeable.

## 10. The code: reproduce the disturbances offline

These are teaching explanations of the supplied snippets. We are not modifying production ROS/Gazebo code.

### 10.1 Two versions of gravity_push in ib2sim.py

~~~python
def gravity_push(self, t):
    if not self.web_gravity:
        return [0.0, 0.0, 0.0]
    sc = getattr(self, 'gravity_scale', 1.0)
    if self.real_g is not None:
        gx, gy, gz = self.real_g[
            int(t + self.real_off) % len(self.real_g)
        ]
        return [-gy*MASS*sc, -gx*MASS*sc, -gz*MASS*sc]
    gx = 0.0022
    for a, b, v in self.gravity:
        if a <= t < b:
            gx = v
    return [0.0, -gx*MASS*sc, 0.0]
~~~

First, if replay disabled, return zero added force. If a real_g series exists, retrieve its one-second sample at the chosen phase, transform Gazebo axes to ISS and scale. Otherwise synthesize an older one-axis model. Multiplying every component by gravity_scale affects baseline too, not only peaks.

```{raw} html
<div class="hb-card"><div class="hb-title">Old synthetic pattern vs recorded replay</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">Historic 1-D</span><p>gx varies; ISS Y force<br>Easy &amp; interpretable<br>Cannot model Z pulses</p></div><div class="hb-panel"><span class="hb-badge blue">3-D replay</span><p>Read gx, gy, gz<br>Map axes + scale<br>Preserve run identity</p></div></div><p class="hb-caption">Recording sequence is not a single continuous real mission.</p></div>
```

Historic example from the snapshot:

~~~python
WEB_PULSES = [(5.0, -0.0395), (3.0, 0.0054),
              (5.0, 0.0441), (1.0, -0.0069), (2.0, -0.0335)]
WEB_GAPS = [9.0, 19.0, 23.0, 0.0]
~~~

Pulse lengths in seconds and gx values; gaps in seconds. The surrounding scheduler decides where the pattern begins. The historical 1-D model was valuable, but it could not explain a Z impulse.

### 10.2 Chained real recordings, phase and stress

~~~python
self.real_g = [row[1:] for r in runs for row in r["series"]]
self.real_off = (gravity_start if gravity_start is not None
                 else self.rng.uniform(0.0, len(self.real_g)))
~~~

Fifteen runs become one sequence of one-second samples; indexing and modulo wrap through it. The source uses five evenly spaced starting phases for standard A/B comparisons. A stress run can multiply forces through --gscale=6.0.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/phase-replay.svg" alt="Start phase selects where replay enters the sequence" loading="lazy"></figure>
```

A stitched series is not one genuinely continuous real recording. Boundaries can create transitions that did not happen in a mission, and different starts overlap. Preserve run identity, source timestamps and record selection. For paired comparison, fix course, gravity phase, seed and other configurations across A/B; separate development cases from held-out tests. Stress scale 6 is artificial and does not establish a real-world worst case.

```{raw} html
<iframe class="m34-frame" title="Index a stitched one-second sequence" src="../_static/interactive/module-3.4/phase-calculator.html" height="790" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 10.3 The KPR injection in dry_run.py

~~~python
if (self.kpr and not self.kpr_done
    and self.mission_start is not None
    and self.kpr_at is None):
    self.kpr_at = self.t + 0.008

if (self.kpr_at is not None and not self.kpr_done
    and self.t >= self.kpr_at):
    self.kpr_done = True
    self._to_kin()
    self.ctl_type = 10  # KEEP_POSE
    if self.goal is not None:
        self.goal = None
        self.result = 1  # TERMINATE_ABORTED
~~~

The scheduler stores a future timestamp, then tick executes the event once at or after it. Actual injection time depends on tick granularity. Verify the trigger is inside the expected first-command handling path in the repository. This is a reproducer of the source failure mode, not independently verified exact duplication of web behavior.

### 10.4 The dry-run clock and judge model

~~~python
class Rate:
    def sleep(self):
        WORLD.step(self.dt)

def ros_sleep(_s):
    time.sleep(0.002)
~~~

The teaching point: one simulation-driving loop advances virtual time; background waits do not accidentally advance the world. The second function is an intentional dry-run approximation, not a general replacement for ROS sleep.

HOLD_S (--hold), JLAG (--jlag=a,b,c), and WEBLAG (--weblag) let the source vary judge timing assumptions. A sweep can test sensitivity without claiming that any one assumed value is the official implementation.

```{raw} html
<div class="hb-card"><div class="hb-title">Dry-run architecture: isolated, adjustable behaviors</div><div class="m12-steps"><div class="m12-step"><b class="blue">Command</b><br><span class="hb-caption">Main rate</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Physics</b><br><span class="hb-caption">Gravity</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">KPR</b><br><span class="hb-caption">Scheduled</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Judge</b><br><span class="hb-caption">Hold/lag</span></div></div><p class="hb-caption">Background waits must not advance virtual time.</p></div>
```

## 11. Case study — How the team discovered the real problem

Read the supplied P1/W6/W10/S6 evidence as a sequence of engineering decisions, not as a story where the answer was obvious from day one.

### 11.1 First hypothesis: a conflicting wrench publisher

W6 had a handback per run and an unexplained 174 mN body +X signature on Very hard leg 9. The team wondered whether another web node was publishing /ctl/wrench and overriding their 50 Hz commands.

P1's probe exported publishers.txt. According to the source, only /krpc_user and /ctl_only appeared and /ctl_only was silent in that examined interval. That disfavored an extra wrench publisher hypothesis within the observed data. It did not prove that no conflict could occur in any future run. Module 2.7 interprets the 174 mN as a saturation signature.

```{raw} html
<div class="hb-card"><div class="hb-title">P1: inspect publishers before blaming interference</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">Hypothesis</span><p>Extra node overriding<br>/ctl/wrench at 50 Hz</p></div><div class="hb-panel"><span class="hb-badge green">Observed in P1</span><p>/krpc_user &amp; /ctl_only<br>ctl_only silent in window<br>Extra node disfavored</p></div></div><p class="hb-caption">Bounded by the interval and logs inspected.</p></div>
```

### 11.2 Gravity in /rosout

Searching log messages for gravity revealed the web module updating gravity once per second. The original analysis used gx and encoded the first synthetic pattern. This helped develop headroom, path following and brake-before-handback in the source's v2.1, with Very hard offline outcomes reported to improve from 3/10 to 10/10. These are reported sample outcomes, not a guaranteed general success rate.

```{raw} html
<div class="hb-card"><div class="hb-title">From symptom to a disturbance model</div><div class="m12-steps"><div class="m12-step"><b class="red">W6</b><br><span class="hb-caption">174 mN</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">P1 probe</b><br><span class="hb-caption">Publishers</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">/rosout</b><br><span class="hb-caption">Gravity</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Model</b><br><span class="hb-caption">1-D pat.</span></div></div><p class="hb-caption">Source-reported investigation sequence.</p></div>
```

### 11.3 W10 reveals the missing dimension

The one-axis model could not account for a large downward excursion and spin. Transforming body commands to the world frame and reading all three gravity axes revealed adverse Z acceleration. The important step was not adding more controller complexity; it was correcting the **model of the environment**.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/one-vs-three.svg" alt="A one-axis model cannot explain every disturbance" loading="lazy"></figure>
```

### 11.4 S6: replay a failure before fixing it

The source says all 15 recordings were extracted and station.py added mesh/contact impulse modeling. Then the W10 Normal course was replayed using its own gravity trace.

| Quantity | Web (source report) | Offline replay (source report) |
|---|---:|---:|
| Excursion | 0.13 m | 0.13 m |
| Attitude change | 60° | 61° |

```{raw} html
<div class="hb-card"><div class="hb-title">S6: reported W10 failure replay</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Measure</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Web</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Offline replay</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Difference</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Excursion</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.13 m</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.13 m</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Same at rounding</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Attitude change</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">60°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">61°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">1°</td></tr></tbody></table></div><p class="hb-caption">Matching failure signature, not comprehensive validation.</p></div>
```

Matching the excursion at the given rounding and attitude change within 1° is important evidence that the model reproduced the characteristic failure. It does not certify every contact, trajectory or disturbance. Check measurement definitions and time alignment, and test unseen conditions. The source's later 200-run A/B batches are a useful way to compare model behavior before spending scarce web tickets; correlated or reused traces are not independent proof of web reliability.

### 11.5 General method

```{raw} html
<div class="hb-card"><div class="hb-title">Reproduce before fixing</div><div class="m12-steps"><div class="m12-step"><b class="blue">Observe</b><br><span class="hb-caption">Evidence</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Hypothesize</b><br><span class="hb-caption">Cheap test</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Model</b><br><span class="hb-caption">Replay</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Compare</b><br><span class="hb-caption">Paired</span></div></div><p class="hb-caption">Hold out unseen conditions for generalization checks.</p></div>
```

Observe → propose a falsifiable hypothesis → inspect logs → build a simple model → identify the model's blind spot → replay a measured failure → compare proposed repairs in paired scenarios → verify on the actual authorized environment. The principle is **reproduce before fixing**.

## 12. Fidelity ledger: which test is worth running?

A fidelity ledger is a record of what the test environment contains and what conclusions its evidence can support. Think of different tools on a workbench. Use the cheapest tool that answers the actual question; not every question requires a full web mission.

```{raw} html
<div class="hb-card"><div class="hb-title">Choose the test with the required fidelity</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Layer</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Gravity</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">KPR</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Airflow</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Contact</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Judge</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Offline rules</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Rules</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Kinematic</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Opt</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Fake</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">ib2sim</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Replay</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Opt</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Model</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Fake</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Local Gazebo</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Mesh</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Real</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Web</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Yes</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Yes</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Yes</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Yes</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Real</td></tr></tbody></table></div><p class="hb-caption">Source environment account.</p></div>
```

| Layer (source account) | Gravity | KPR | Airflow | Contact | Judge | Time model / RTF |
|---|---|---|---|---|---|---|
| test_offline.py | No | No | No | No | Real judge.py logic | No physical clock |
| dry_run kinematic | No | Optional | No | No | Fake v1.2 rules | Virtual model |
| dry_run + ib2sim | Synthetic / recorded | Optional | No | Modeled | Fake + --weblag | Virtual model |
| Local Gazebo | Missing web module | Missing | Missing wind files | Real mesh | Real judge | Example r≈0.5 |
| Web | Yes | Yes (source) | Yes | Yes | Yes | Example r≈0.36 |

No test proves “everything.” Each result is bounded by the scenario and fidelity of the tested system. Local Gazebo has the actual packaged judge/contact geometry where lightweight replay emulates them. Offline replay can cheaply expose recorded gravity pulses missing in local Gazebo. They are complementary.

```{raw} html
<div class="hb-card"><div class="hb-title">Validation layers are complementary</div><div class="m12-steps"><div class="m12-step"><b class="blue">Offline</b><br><span class="hb-caption">Rules</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Dry run</b><br><span class="hb-caption">Logic</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Local</b><br><span class="hb-caption">Mesh+judge</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Web</b><br><span class="hb-caption">Confirm</span></div></div><p class="hb-caption">No single run proves universal future success.</p></div>
```

| Claim | Cheapest appropriate test | Scope |
|---|---|---|
| Planner equals brute force for a small instance | test_offline.py | Instances tested, or separate formal proof |
| Retry recovers an injected aborted first move | dry_run --kpr --abort | Injected action behavior |
| Robotic controller returns from modeled 1.8 m excursion | dry_run + ib2sim --gravity | Modeled physics, state and clearance |
| Real packaged judge accepts reports | Local Gazebo | Actual local packaged judge/configuration |
| Whole mission survives web disturbances | Web run(s) | Observed conditions; further cases for generalization |

```{raw} html
<iframe class="m34-frame" title="Select the cheapest useful test layer" src="../_static/interactive/module-3.4/fidelity-quiz.html" height="680" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 13. Labs and checkpoint

Work through the six labs. Try the calculations before revealing answers. All calculators and activities in this Sphinx package are local/offline.

### Lab A — The promised five-second pulse trace

Use the supplied nine-plateau table. Locate gx=−0.039497. Compute dominant force, unopposed and fought excursion, and the ratio. Establish the hold-interval convention.

```{raw} html
<iframe class="m34-frame" title="Lab A — Five-second pulse" src="../_static/interactive/module-3.4/lab-a.html" height="350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — The capacity inequality

Build the 16 s table at 0.14 N for all four body directions with 95% cap. Calculate residual acceleration, excursion, threshold-crossing time and explain why pulse-end crossing does not imply collision or guaranteed recovery.

```{raw} html
<iframe class="m34-frame" title="Lab B — Capacity" src="../_static/interactive/module-3.4/lab-b.html" height="350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — The judge's hold puzzle

At r=0.36 and 30 sim-Hz, compute nominal intervals in one wall-second. Invert the observed 22–27 count, compare with the ~0.8 sim-second verdict latency and explain why this does not establish the judge's clock basis.

```{raw} html
<iframe class="m34-frame" title="Lab C — Hold clock" src="../_static/interactive/module-3.4/lab-c.html" height="350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — Watchdog and airflow

Compute startup-inclusive wall time at r=0.5 and 0.36. Calculate drag force at 0.25 m/s and force/torque comparisons.

```{raw} html
<iframe class="m34-frame" title="Lab D — Watchdog and drag" src="../_static/interactive/module-3.4/lab-d.html" height="350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E — Python replay and stress

The ZIP provides tools/web_local_labs.py, a standard-library educational reproduction of the supplied arithmetic. It includes an explicitly labeled table of the nine reported plateau summaries, assumed baseline components and 1 s hold mapping. It is not the full web recording. It will print forces at t=30,33,70,176; check the signed mapping, 6× scaling, scalar excursion and pulse occupancy. If you have the actual web_gravity.json and ib2sim.py in your authorized repository, use those instead to verify the real index/phase and run boundaries.

Why not count every jump greater than 0.01 m/s² as a pulse? A single plateau has both a rising edge and falling edge; changes between two nonbaseline values, simultaneous axes and file boundaries can overcount. Define a baseline, activation threshold, segment merging, clock and per-axis versus union occupancy before interpreting the number.

```{raw} html
<figure class="m34-figure"><img src="../_static/images/module-3.4/pulse-counting.svg" alt="Counting jumps is not counting pulses" loading="lazy"></figure>
```

```{raw} html
<iframe class="m34-frame" title="Lab E — Replay and stress" src="../_static/interactive/module-3.4/lab-e.html" height="350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F — Fidelity ledger

For each of the five claims in Section 12, choose the cheapest useful test layer and explain what it cannot establish.

```{raw} html
<iframe class="m34-frame" title="Lab F — Fidelity" src="../_static/interactive/module-3.4/lab-f.html" height="350" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Checkpoint quiz

```{raw} html
<iframe class="m34-frame" title="Checkpoint quiz — reveal after answering" src="../_static/interactive/module-3.4/checkpoint-quiz.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 14. Glossary

| Term | Simple meaning |
|---|---|
| Gravity module | Source web program changing simulated gravity vector |
| Pulse | Sustained gravity change over one or more sample intervals |
| External force | Force acting on the robot independently of its desired command |
| Force envelope | Maximum modeled force depends on direction and allocation |
| Net force | Sum of disturbance and counteracting forces |
| Excursion | How far the robot departs from a reference or starting point (state which) |
| Braking distance | Extra travel needed to stop existing velocity |
| Recovery | Bounded attempt to return safely to desired operation |
| KPR | keep_pose_release, source-reported control preemption behavior |
| Preemption | A new action goal displaces an existing running goal |
| CFD | Numerical fluid-flow modeling |
| Relative airflow | Air velocity relative to the moving object |
| RTF | Simulator seconds per wall-second |
| playTime | Local wall-clock watchdog in the supplied launch process |
| Hold | Required assessment window; actual clock semantics need verification |
| Trace replay | Reapply previously captured input sequence |
| Fidelity ledger | What each test contains and can support |
| Reproduce before fixing | Verify the model explains the observed failure before using it to compare solutions |

## 15. What to remember

```{raw} html
<div class="hb-card"><div class="hb-title">Three remedies, plus disciplined timing</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge red">Gravity</span><p>Authority limits<br>Brake / recover</p></div><div class="hb-panel"><span class="hb-badge orange">KPR</span><p>Ownership check<br>Bounded retry</p></div><div class="hb-panel"><span class="hb-badge blue">Airflow</span><p>Model rel. speed<br>Quantify impact</p></div></div><p class="hb-caption">Verify each result in the appropriate layer.</p></div>
```

The gravity disturbance is potentially larger than the fan envelope. Counter it within safe capacity, plan clearance, brake and recover within authorized limits. KPR is a goal ownership problem, not a force problem. Airflow deserves a numerical estimate. RTF is a machine timing ratio, not a license to change hold requirements. Finally, local and offline tests complement each other; the actual web evidence decides whether the modeled approach transfers.

## 16. Next — Module 5.2: ib2sim.py, our physics twin

We will study the 500 Hz physics integration, held commands, truth-versus-navigation split, three-axis replay and contact model line by line.

The supplied teaser compares two validation examples: local Gazebo leg-time agreement −0.2 to +0.1 s, and the source's W10 collision replay of 0.13 m / 61° vs web 0.13 m / 60°.

```{raw} html
<div class="hb-card"><div class="hb-title">Two validation questions for Module 5.2</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Nominal motion</span><p>Leg time agreement<br>−0.2 to +0.1 s<br>Supports nominal fidelity</p></div><div class="hb-panel"><span class="hb-badge green">Failure dynamics</span><p>0.13 m vs 0.13 m<br>60° vs 61°<br>Supports failure replay</p></div></div><p class="hb-caption">Neither alone certifies the full simulator.</p></div>
```

Which validation is more valuable? It depends on the claim: timing agreement supports nominal motion fidelity; targeted failure replay supports the modeled failure mechanism. Neither substitutes for validation across other trajectories and conditions. Bring that distinction to Module 3.5.
