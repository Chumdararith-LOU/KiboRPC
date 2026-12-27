# Module 2.8 — JAXA's Pipeline: From Wrench to Motion

**Lesson 12 — Follow one message through five stages and learn how to take control from, and safely return control to, the stock autopilot.**

**Part 2 — Robot Physics** · Prerequisites: Modules 1.4, 2.6 and 2.7 · Estimated study time: 90–120 minutes

## 1. What are we learning?

In Module 2.7, we calculated how eight fans produce force and torque. In Module 1.4, we learned how ROS transports a message. Put these together: if our program sends a wrench, how does that message become actual robot motion?

A wrench is six numbers: three force components and three torque components. It is a **request**, not a physical action by itself. Software must distribute the request across the fans. Physics then determines what actually happens. Feedback tells us about what happened, a little later.

By the end, you should be able to:

- Draw the five-stage pipeline, with topics, rates and reference frames.
- Explain allocation, protection, duty, lag, noise, rigid-body motion and delayed feedback.
- Calculate the cost of holding a stale command and the phase contribution of the hold.
- Explain ctl_only's five listed states/goals (standby plus four non-standby modes) and five result codes.
- Explain why the reported autopilot acceleration is nearer 0.010 than 0.0225 m/s².
- Explain engage, watch, brake, release and bounded retry.
- Trace a combined force and torque numerically from allocation to motion.

The project-specific behavior and E/W/P/C observations are reported by the supplied source lesson, not new measurements of the official simulator, controller, judge or flight robot. The models in this package are independent teaching tools.

## 2. Answer to Module 1.4: silence is not stop

Imagine you send a driver the instruction "keep accelerating." Your radio then goes silent. If the driver follows the last received instruction until a replacement arrives, silence does not mean stop.

According to the supplied description, fsm is event-driven: it republishes duty when a new wrench arrives. The thr stage uses the held duty each physics step. The source describes no independent command-expiry mechanism in this path; verify that contract in the actual runtime rather than assuming it is true of every system.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/held-command.svg" alt="Stopping publication does not erase the last target" loading="lazy"></figure>
```

There are three different things:

- **Stop publishing:** the receiver may continue using the old target.
- **Publish zero wrench:** request zero force/torque; the previous force decays through fan lag if the message is received.
- **Stop the robot:** actively reduce velocity and angular velocity, then confirm the required state. Zero thrust does not automatically remove momentum.

That is why the hand-back sequence matters.

## 3. Worked example: stale force in a corridor

Suppose the robot starts from rest, without spinning, and holds a 0.05 N body +X force aligned with the corridor. Model it as a point mass of 3.216 kg, constant force, no drag or disturbance.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/straight-drift.svg" alt="A held force can cross a corridor from rest" loading="lazy"></figure>
```

Newton's second law:

$$
a=\frac{F}{m}=\frac{0.05}{3.216}=0.0155473\ \text{m/s}^2.
$$

For distance 7 m from the initial centre to the far boundary:

$$
d=\tfrac12 at^2,
\qquad t=\sqrt{\frac{2d}{a}}
=\sqrt{\frac{14}{0.0155473}}=30.008\ \text{s}.
$$

That is approximately 30 s in this ideal model. With nonzero robot radius, actual contact would occur earlier if 7 m is wall-to-wall distance. Initial speed, orientation, fan turn-on lag and disturbances also change the result.

```{raw} html
<iframe class="m32-frame" title="Constant stale force in a corridor" src="../_static/interactive/module-3.2/straight-calculator.html" height="730" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The lesson is not the exact wall-impact time. It is that a small, persistent force can move a free-floating robot several metres.

## 4. Worked example: what if the robot spins?

A body-frame force rotates with the robot. Assume an initially +X-aligned body, constant yaw rate ω = 0.3 rad/s, zero initial velocity and position, and constant realized acceleration magnitude a = 0.0155473 m/s². This deliberately freezes the angular dynamics.

$$
a_x=a\cos(\omega t),\qquad a_y=a\sin(\omega t).
$$

Integrate once:

$$
v_x=\frac{a}{\omega}\sin(\omega t),\quad
v_y=\frac{a}{\omega}(1-\cos(\omega t)).
$$

Integrate again:

$$
x=\frac{a}{\omega^2}(1-\cos(\omega t)),
\quad y=\frac{a}{\omega^2}(\omega t-\sin(\omega t)).
$$

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/rotating-drift.svg" alt="Rotating body force produces a cycloidal drift" loading="lazy"></figure>
```

The ideal path is cycloidal, with a periodic radius scale a/ω² = 0.173 m, transverse extent 2a/ω² = 0.345 m, and mean drift a/ω = 0.0518 m/s along +Y. Over multiple complete rotations this mean describes the drift; the curve is not a literal closed loop around a fixed point.

After 60 s:

$$
\omega t=18,
\quad (x,y)\approx(0.05868,3.23918)\ \text{m}.
$$

The mean-drift approximation is 0.051824 × 60 = 3.10945 m. The exact ideal displacement magnitude at that time is 3.23972 m. The source's ~3.1 m is the average-drift estimate; both are useful if labelled correctly. Actual collisions, attitude changes and nonconstant wrench would invalidate the ideal path.

```{raw} html
<iframe class="m32-frame" title="Rotating body force: mean drift versus exact position" src="../_static/interactive/module-3.2/spin-calculator.html" height="1050" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 5. Why release sends three zeros

The source's release pattern:

```python
for _ in range(3):
    self._publish([0.0, 0.0, 0.0], [0.0, 0.0, 0.0])
if self.active and keep_pose:
    self._ctl_goal(CtlStatusType.KEEP_POSE)
```

```{raw} html
<div class="hb-card"><div class="hb-title">A controlled release has more than one step</div><div class="m12-steps"><div class="m12-step"><b class="blue">Zero 1</b><br><span class="hb-caption">Send</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Zero 2</b><br><span class="hb-caption">Repeat</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Zero 3</b><br><span class="hb-caption">Repeat</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">KEEP_POSE</b><br><span class="hb-caption">Holder</span></div></div><p class="hb-caption">Repetition is not acknowledgment. Verify ownership and state.</p></div>
```

Repetition reduces the chance that all zero commands are lost. If each attempt had an independent probability p = 0.1 of being lost, one zero has a 10% loss probability; three have p³ = 0.001 = 0.1%. Real queue/connection failures can be correlated, so this calculation is an illustration, not a protocol guarantee.

```{raw} html
<iframe class="m32-frame" title="Why three repeated zero requests? (toy probability)" src="../_static/interactive/module-3.2/zero-retry.html" height="730" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Sending KEEP_POSE requests an active holder once accepted, but does not guarantee any later rogue wrench will be safely overwritten. As in Module 1.4, ROS does not arbitrate publishers. Verify control ownership, controller status, and settling; use only the approved interface. Repeated zero messages do not create an acknowledgement or prove the robot is stationary.

## 6. The assembly line: five stages

```{raw} html
<figure class="m32-figure m32-photo"><img src="../_static/images/module-3.2/photos/assembly-line.jpg" alt="Real industrial robots on a Stäubli manufacturing line; analogy for sequential pipeline stages." loading="lazy"><figcaption>Real industrial robots on a Stäubli manufacturing line; analogy for sequential pipeline stages. Photo: <a href="https://commons.wikimedia.org/wiki/File:Staeubli_Robots_line.jpg">Clemenspool</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized preview.</figcaption></figure>
```

Imagine a manufacturing line. A customer requests a product; one station allocates material; another transfers it; machines turn the material into a real product; inspection gives feedback.

```{raw} html
<div class="hb-card"><div class="hb-title">The five-stage command and feedback pipeline</div><div class="m12-steps"><div class="m12-step"><b class="blue">fsm</b><br><span class="hb-caption">Alloc</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">prop</b><br><span class="hb-caption">Forward</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">thr</b><br><span class="hb-caption">Lag/noise</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Gazebo</b><br><span class="hb-caption">Integrate</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Nav</b><br><span class="hb-caption">Feedback</span></div></div><p class="hb-caption">The controller uses feedback on the next update; force is not pose.</p></div>
```

| Stage | Program | Main contribution |
|---|---|---|
| 1 | fsm | Allocate eight shares, remove common mode, convert to duty, protection |
| 2 | prop | Relay duty to simulated actuators |
| 3 | thr plugin | Convert duty into requested force; cap, lag, noise |
| 4 | Gazebo | Sum forces/moments and integrate the body |
| 5 | sensor_fusion | Publish delayed and biased navigation feedback |

The official controller ctl_only is beside this chain, not its owner. It also publishes /ctl/wrench when active, at ~200 Hz according to the source. Fan mode requests STAND_BY to make it quiet, then our own program publishes at 50 Hz.

The API and judge form another branch for mission start, checkpoint reports and finish. They evaluate, not directly allocate the fans.

## 7. Another analogy: a restaurant kitchen

```{raw} html
<figure class="m32-figure m32-photo"><img src="../_static/images/module-3.2/photos/restaurant-kitchen.jpg" alt="Chefs preparing meals in a real open kitchen; analogy for allocating and fulfilling an order." loading="lazy"><figcaption>Chefs preparing meals in a real open kitchen; analogy for allocating and fulfilling an order. Photo: <a href="https://commons.wikimedia.org/wiki/File:Chefs_preparing_meals_in_an_open_kitchen_undefined.jpg">Nenad Stojković (credited in metadata); Wikimedia user Shixart1985</a> · CC BY 2.0 <a href="https://creativecommons.org/licenses/by/2.0/">license</a>; resized preview.</figcaption></figure>
```

- **You:** write an order — push 60 mN forward, twist 1 mN·m about body Z.
- **Kitchen manager (fsm):** distributes portions to eight cooks, removes the common extra portion, translates each into a dial setting, limits excessive orders.
- **Pass (prop):** forwards the dial settings.
- **Cooks (thr):** cannot change instantly; each has a force limit, response lag and fluctuations.
- **Dish (Gazebo):** the actual combined product, not just the written order.
- **Food critic (sensor_fusion):** reports the dish with a delay and possible bias.

```{raw} html
<div class="hb-card"><div class="hb-title">Restaurant analogy: order, execute, inspect</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Ticket → pass</span><p>Our wrench → fsm → prop</p></div><div class="hb-panel"><span class="hb-badge green">Cooks → dish</span><p>thr → actual Gazebo motion</p></div><div class="hb-panel"><span class="hb-badge orange">Critic</span><p>sensor_fusion → delayed report</p></div><div class="hb-panel"><span class="hb-badge red">Head chef</span><p>ctl_only: another source</p></div></div><p class="hb-caption">Analogy only, not literal robot architecture.</p></div>
```

The ticket stays on the rail until replaced. A silent customer does not cancel the order. A head chef (ctl_only) can also issue orders. If you ask the chef to stand by, ensure that state persists before your own operation and hand the kitchen back deliberately.

## 8. Draw the full graph with rates

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/full-graph.svg" alt="Signal path and competing controller" loading="lazy"></figure>
```

| Channel / event | Nominal rate | Basis |
|---|---|---|
| Our /ctl/wrench | 50 Hz (20 ms) | fanmode.CTL_HZ, supplied |
| Stock /ctl/wrench | ~200 Hz (5 ms) | source report |
| /ctl/duty | On new wrench | source fsm/ fans.py description |
| thr update | Each physics step | 2 ms in our model (500 Hz) |
| Navigation | 20 Hz (50 ms) | dry-run model |
| ctl/status | 10 Hz (100 ms) | dry-run model |
| Judge sample rate | ~30 Hz | source model; web 22–27 samples observed |
| Gravity reset | ~1 Hz | supplied P1 probe |

Do not interpret 20 Hz, 10 Hz or 2 ms dry-run values as independently measured official rates. Module 1.4 showed that ROS time and wall time can differ. On a 2 ms model step, a 50 Hz wrench interval spans 10 physics steps and a 200 Hz command interval spans 2.5, so the latter need not align with every discrete step.

## 9. Stage 1 — fsm: distribute the command

The allocator receives a wrench y = [Fx, Fy, Fz, Tx, Ty, Tz]. Each fan contributes a nonnegative magnitude along a fixed direction. From Module 2.7:

$$
y^+=\max(y,0),\quad y^-=\max(-y,0),
\quad f_{raw}=W_Py^++W_My^-.
$$

$$
f=f_{raw}-\min(f_{raw})\mathbf{1}.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">fsm: distribute and remove common demand</div><div class="m12-steps"><div class="m12-step"><b class="blue">Wrench</b><br><span class="hb-caption">6 signed</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Split</b><br><span class="hb-caption">WP / WM</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Sub. min</b><br><span class="hb-caption">8 mags</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Load</b><br><span class="hb-caption">max / 60mN</span></div></div><p class="hb-caption">Balance equations use geometric-centre torque reference.</p></div>
```

All eight magnitudes lose the same minimum. In the reconstructed balanced geometry this is in the wrench null space, so the wrench is unchanged. Load is max(f)/0.06. It is a property of this allocator; the common shift alone is not a proof of global optimality.

The supplied code mirrors the allocation in fans.py so our planner can estimate the largest fan demand before transmitting.

## 10. Duty and the protection cliff

For the modeled maximum fan force of 0.06 N:

$$
K=1/\sqrt{0.06}=4.0824829,\quad d=K\sqrt f=\sqrt{f/0.06}.
$$

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/duty-curve.svg" alt="Fan target force is quadratic in duty" loading="lazy"></figure>
```

A fan at half duty produces a quarter of full thrust: 0.06 × 0.5² = 0.015 N. A 95% force target is 0.057 N and duty sqrt(0.95) = 0.974679, often rounded to 0.975. The literal 0.975 is 95.0625% force, not exactly 95%.

The supplied protection policy: if zero to three demands exceed the limit, clip individually; if at least four strictly exceed it, keep the four largest at full force and shut the rest off. A demand exactly at the limit is not above it. Tie behavior is implementation-dependent; our model uses lowest index first.

```{raw} html
<div class="hb-card"><div class="hb-title">Protection has two unlike regimes</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">0–3 demands &gt; 60 mN</span><p>Clip excess individually<br>Other demands remain</p></div><div class="hb-panel"><span class="hb-badge red">4+ demands &gt; 60 mN</span><p>Top four at 60 mN<br>Other four shut off</p></div></div><p class="hb-caption">Exactly 60 mN is not above the modeled threshold.</p></div>
```

```{raw} html
<iframe class="m32-frame" title="Eight fan demands: protection and duty" src="../_static/interactive/module-3.2/pwm-protection.html" height="1150" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The planner's source limits PLAN_LOAD 0.8 and LOAD_MAX 0.95 aim to avoid asking for protection. They apply to allocated commanded demand, not every realized noisy actuator sample.

## 11. Stage 2 — prop: forward rather than recalculate

```{raw} html
<div class="hb-card"><div class="hb-title">prop forwards the eight duty targets</div><div class="m12-steps"><div class="m12-step"><b class="blue">fsm</b><br><span class="hb-caption">Publish duty</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">prop</b><br><span class="hb-caption">Forward</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">thr</b><br><span class="hb-caption">Use target</span></div></div><p class="hb-caption">Pass-through is source model behavior; scheduling can add delay.</p></div>
```

The supplied teaching model treats prop as a pass-through. It carries eight duty values from fsm towards the simulated actuators. Forwarding can still introduce scheduling delay or loss; the existence of a separate program is not evidence of a particular latency.

As a result, fsm's latest output is the target, not the actual force. We need the thr dynamics before predicting motion.

## 12. Stage 3 — thr: cap, lag, noise

In the source model, duty is converted back into target force:

$$
f_{cmd}=\min\left((d/K_{prop})^2,0.06\right).
$$

When Kprop equals KJ and no cap binds, this inverts the square-root conversion. Suppose d = 0.6: the requested force is 0.06 × 0.36 = 0.0216 N. For d = 1.1, raw 0.0726 N would be capped to 0.06 N under this modeled rule.

```{raw} html
<div class="hb-card"><div class="hb-title">Thr target and realization are different</div><div class="m12-steps"><div class="m12-step"><b class="blue">Convert</b><br><span class="hb-caption">0.06 × d²</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Cap</b><br><span class="hb-caption">≤ 60 mN</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Lag</b><br><span class="hb-caption">τ = 10 ms</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Noise</b><br><span class="hb-caption">σ = 0.2 f</span></div></div><p class="hb-caption">Noise follows lag in the supplied model.</p></div>
```

The target force is limited; the realized fan state follows with lag, then noise is modeled as a Gaussian sample whose standard deviation is 0.2 times the nominal current force, clipped at zero according to the supplied description. A normal distribution is unbounded above; a target cap before noise is not a mathematical guarantee of an upper limit on the noisy sample. Verify actual plugin order and any final clamping.

## 13. Lag: a fan does not jump instantly

The first-order time constant is τ = 0.01 s. For a constant target, from initial f0:

$$
f(t)=f_{cmd}+(f_0-f_{cmd})e^{-t/\tau}.
$$

Exact constant-target discrete update at Δt:

$$
k=1-e^{-\Delta t/\tau},\qquad
f_{next}=f+k(f_{cmd}-f).
$$

At 2 ms, k = 1 − exp(−0.2) = 0.181269. That closes 18.13% of the remaining gap, not 18.13% of the final value on every step.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/lag-curve.svg" alt="One step: force closes the remaining gap" loading="lazy"></figure>
```

| Time after step | Fraction of step completed |
|---|---:|
| 2 ms | 18.13% |
| 10 ms | 63.21% |
| 20 ms | 86.47% |
| 40 ms | 98.17% |
| 50 ms | 99.33% |

At the next 50 Hz command, a new step from zero has 13.53% of the initial gap remaining. If the next wrench repeats the same target, the remaining gap decays further; fans are **not perpetually 13% below the command**. The same rule applies to zero commands: residual force decays.

```{raw} html
<iframe class="m32-frame" title="Lag step and zero-command decay" src="../_static/interactive/module-3.2/lag-calculator.html" height="730" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

For example, if the fan is at 60 mN then receives zero, after 20 ms it retains 60 exp(−2) = 8.12 mN in this lag model. This still exerts force even though the *target* is zero.

## 14. Noise: the force is not exactly the target

For nominal 40 mN, 20% standard deviation means σ = 8 mN. A Gaussian model gives about 68% of samples within one standard deviation before clipping, i.e. approximately 32–48 mN. It does not mean every force lies within ±20%, nor that noise always cancels.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/noise-scale.svg" alt="20% noise means standard deviation, not a bound" loading="lazy"></figure>
```

For independent zero-mean samples, the average's standard deviation is σ/√N. Averaging 25 samples would reduce 8 mN RMS to 1.6 mN under those assumptions. Clipping, correlations, feedback, fan geometry and bias can change the result. Module 2.6 studied pulse disturbances separately. Noise cancellation is statistical, not a safety guarantee.

```{raw} html
<iframe class="m32-frame" title="Noise standard deviation and averaging" src="../_static/interactive/module-3.2/noise-calculator.html" height="730" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 15. Stage 4 — Gazebo: the force becomes motion

Each fan has a direction vector VEC and a torque arm ARM about the centre of gravity (CG). The sum gives body force and body torque:

$$
F_b=\sum_i f_i\,VEC_i,\qquad
T_b=\sum_i f_i\,ARM_i.
$$

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/body-wrench.svg" alt="Eight individual fans combine to a body wrench" loading="lazy"></figure>
```

Rotate the body force into world axes and integrate the rigid-body state; Module 2.6 covered the full angular dynamics. For translational acceleration, schematically:

$$
\dot v_w=\frac{R_{wb}F_b}{m}+g_w+\text{other accelerations}.
$$

The web source reports a gravity override/reset at ~1 Hz from P1. Disturbance magnitude/direction and contact dynamics are not determined by that rate alone. The simulator integrates actual force and torque, not the requested wrench.

## 16. Stage 5 — sensor_fusion: delayed feedback

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/feedback-delay.svg" alt="A late position is not the current position" loading="lazy"></figure>
```

The supplied model uses a navigation delay of about 0.1 s and roughly 2 mm position bias. At v = 0.25 m/s, constant-speed travel in that delay is 0.025 m = 2.5 cm, before adding bias. The controller cannot directly assume the navigation packet is the current pose.

A feedback loop needs timestamps and motion prediction. The navigation topic is our approved primary state feedback, not direct simulator truth.

## 17. Zero-order hold: a staircase rather than a smooth command

At 50 Hz, the publisher sends one new target every 20 ms. In between, fsm's modeled duty stays constant. This is a **zero-order hold (ZOH)**.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/zoh-staircase.svg" alt="50 Hz sampling creates a held staircase" loading="lazy"></figure>
```

Consider an ideal desired force rising linearly from 0 to 40 mN in 80 ms. If sampled at 0, 20, 40, 60 and 80 ms, values are 0, 10, 20, 30, 40 mN. They remain constant over each interval. A hold is different from the fan lag, which filters that held input.

At frequencies sufficiently below sampling/Nyquist, the normalized ZOH frequency response is:

$$
H_{ZOH}(j\omega)=e^{-j\omega T/2}
\frac{\sin(\omega T/2)}{\omega T/2}.
$$

In the first positive sinc lobe, its phase is −ωT/2, equivalent to half a sample delay. Its magnitude also has sinc attenuation. This is a frequency-domain property, not a literal delay for every message.

## 18. Phase budget: why doubling the control rate helps only a little

Use natural frequency ω = 2.5 rad/s as a comparison frequency, 0.1 s navigation delay, loop 50 Hz, and fan lag τ = 0.01 s.

$$
\phi_{nav}=\omega t_d=0.25\ \text{rad}=14.324^\circ
$$

$$
\phi_{ZOH}=\omega T/2=0.025\ \text{rad}=1.432^\circ
$$

$$
\phi_{fan}=\tan^{-1}(\omega\tau)=\tan^{-1}(0.025)=1.432^\circ.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">50 Hz phase cost at ω = 2.5 rad/s</div><div class="m12-barlabel"><span>Navigation delay</span><b>14.324°</b></div><div class="m12-track"><div style="background:#dc2626;width:79.58%"></div></div><div class="m12-barlabel"><span>Zero-order hold</span><b>1.432°</b></div><div class="m12-track"><div style="background:#2563eb;width:7.96%"></div></div><div class="m12-barlabel"><span>Fan lag</span><b>1.432°</b></div><div class="m12-track"><div style="background:#16a34a;width:7.96%"></div></div><div class="m12-barlabel"><span>Total</span><b>17.188°</b></div><div class="m12-track"><div style="background:#d97706;width:95.49%"></div></div><p class="hb-caption">At 100 Hz total ≈ 16.472° (saving ≈ 0.716°). Not a stability proof.</p></div>
```

Sum approximate phase loss: 17.188°. At 100 Hz T/2 = 5 ms, so the ZOH term falls to 0.716°, total 16.472°. The saving is ~0.716°, because the navigation delay dominates.

```{raw} html
<iframe class="m32-frame" title="Navigation delay, hold and fan phase cost" src="../_static/interactive/module-3.2/phase-calculator.html" height="730" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The equivalent low-frequency delay is about 120 ms at 50 Hz. The source reports ζ = 0.9 and suggests tolerance to these effects. This budget alone does not prove stability: a true phase margin depends on loop transfer, crossover frequency and controller implementation.

## 19. The predictor: integrate the last sent commands

Imagine receiving a position report at t = 0.0 s but using it at t = 0.1 s. During that interval you know the commands you sent. For each constant-acceleration slice:

$$
p_{next}=p+v\Delta t+\tfrac12 a\Delta t^2,
\quad v_{next}=v+a\Delta t.
$$

Example from rest: apply 0.02 m/s² for 40 ms, then −0.01 m/s² for 60 ms. At 40 ms velocity = 0.0008 m/s and position = 0.000016 m. At 100 ms:

$$
v=0.0008-0.01(0.06)=0.0002\ \text{m/s},
$$

$$
p=0.000016+0.0008(0.06)-0.005(0.06)^2
=0.000046\ \text{m}.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Predict current state by replaying held intervals</div><div class="m12-steps"><div class="m12-step"><b class="orange">Reported</b><br><span class="hb-caption">t = 0</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Slice 1</b><br><span class="hb-caption">+.02, 40ms</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Slice 2</b><br><span class="hb-caption">−.01, 60ms</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Now</b><br><span class="hb-caption">t = 100ms</span></div></div><p class="hb-caption">Ideal example: p = 0.046 mm, v = 0.2 mm/s.</p></div>
```

The source excerpt of fanctl._predict walks the history of commands using the next command's timestamp as the end of each slice. That matches the held-command timing, but replaying commands alone is **not** exact realized-force integration: actual fan lag, noise, clipping, rotation and disturbances may still cause prediction errors. Check what acceleration history the actual code stores and whether it models each effect.

```{raw} html
<iframe class="m32-frame" title="Replay two held acceleration intervals" src="../_static/interactive/module-3.2/predictor-calculator.html" height="730" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 20. Meet ctl_only: the stock autopilot

The source lists these five status/goal values (standby plus four non-standby modes).

```{raw} html
<div class="hb-card"><div class="hb-title">Stock controller: standby plus four other modes</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Value</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Name</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Function</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">STAND_BY</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Quiet after zero</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">10</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">KEEP_POSE</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Hold target pose</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">20</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">STOP_MOVING</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Stop/brake mode</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">30</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">MOVE_TO_RELATIVE_TARGET</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Relative target</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">40</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">MOVE_TO_ABSOLUTE_TARGET</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">ISS/world target</td></tr></tbody></table></div><p class="hb-caption">Source-reported semantics; verify exact controller contract.</p></div>
```

| Value | Name | Plain meaning |
|---:|---|---|
| 0 | STAND_BY | Source says send one zero wrench then remain silent |
| 10 | KEEP_POSE | Actively maintain a target pose |
| 20 | STOP_MOVING | Stop/brake mode; source warns of a rest assumption in hand-back context |
| 30 | MOVE_TO_RELATIVE_TARGET | Request motion relative to current pose |
| 40 | MOVE_TO_ABSOLUTE_TARGET | Absolute target in iss_body for project move path |

The source's warning about STOP_MOVING assuming rest is a project-specific caveat. "Stop moving" describes the intended action; do not infer its control law or guarantee it is safe at arbitrary initial speeds without the actual controller source and testing.

## 21. Action results and controller quirks

```{raw} html
<div class="hb-card"><div class="hb-title">Action result codes (source-reported)</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Value</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Result</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Interpretation</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">SUCCESS</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Completed per stock criteria</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">1</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">ABORTED</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Terminated without success</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">TIME_OUT</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Exceeded goal budget</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">INVALID_NAV</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Navigation invalid/stale</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">4</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">INVALID_CMD</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Invalid request</td></tr></tbody></table></div><p class="hb-caption">Match names and numerical constants in project message types.</p></div>
```

| Code | Source name | Meaning |
|---:|---|---|
| 0 | SUCCESS | Stock goal completed per controller's criteria |
| 1 | ABORTED | Controller terminated without success |
| 2 | TIME_OUT | Goal exceeded controller time budget |
| 3 | INVALID_NAV | Navigation invalid or too stale |
| 4 | INVALID_CMD | Command/goal invalid |

The supplied material also uses TERMINATE_SUCCESS and TERMINATE_ABORTED names in its code discussions; check the actual message constants.

Three source-reported quirks:

1. Preemption: server can replace an active goal. A web-only keep_pose_release event reportedly sent a goal 8 ms after the first command in W1.
2. Navigation timeout: older than 10 s may produce INVALID_NAV (E2).
3. Collision detector dtc.cpp: disturbance burst followed by calm can trigger ABORTED. Source links W1 Normal goal-leg abort at 23 s, 0.59 m short, to gravity pulses.

Treat collision interpretation as reported evidence, not proof that every abort has that cause or that fan mode bypasses all safety mechanisms.

## 22. Autopilot SUCCESS is not a checkpoint grade

The supplied controller criteria are 3 s within 0.10 m position error and 0.5 rad attitude error. The source describes Lv3 requiring an attitude error no greater than 10° (and other judge requirements).

$$
0.5\times\frac{180}{\pi}=28.6479^\circ,
\qquad 10^\circ=0.174533\ \text{rad}.
$$

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/success-bands.svg" alt="Stock success angle is not a Lv3 angle" loading="lazy"></figure>
```

Imagine position error 0.04 m and angle error 20°. Those are inside the stock tolerance examples, but 20° exceeds 10°. Passing the stock angle threshold does not prove Lv3, even if the stock action has succeeded. Other judge position, velocity, hold and scoring requirements still apply.

```{raw} html
<iframe class="m32-frame" title="Stock tolerance versus Lv3 angle" src="../_static/interactive/module-3.2/success-calculator.html" height="730" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The source associates E5 CP5 and E7 CP3 with extra final turn after stock success. E5 CP5 had a reported 5 s success-to-report gap. Our scorer may estimate readiness; only the authorized judge evaluates the result. Equivalent inputs/rules can match if timestamps, synchronization, precision and sampling match; never promise identical verdict from a local estimate.

## 23. Why 0.0225 m/s² becomes 0.010 m/s²

The supplied stock planning policy is 40% of directional capacity. The force envelope is anisotropic (Module 2.7). Pure nose capacity ~0.181 N, a representative direction 0.082 N.

At mass 3.216 kg:

$$
a_{nose}=\frac{0.4\times0.181}{3.216}=0.0225124\ \text{m/s}^2.
$$

$$
a_{typical}=\frac{0.4\times0.082}{3.216}=0.0101990\ \text{m/s}^2.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Same mass, different directional acceleration (m/s²)</div><div class="m12-barlabel"><span>Nose: 0.181 N × 40%</span><b>0.02251</b></div><div class="m12-track"><div style="background:#2563eb;width:93.80%"></div></div><div class="m12-barlabel"><span>Typical: 0.082 N × 40%</span><b>0.01020</b></div><div class="m12-track"><div style="background:#16a34a;width:42.50%"></div></div><p class="hb-caption">Representative direction is not a universal stock capacity.</p></div>
```

Why? Source describes translation first, then rotation, with measured ~1.7 s gap. The robot can translate in a direction that is not its nose direction. Applying the nose capacity to every attitude overestimates acceleration. The representative capacity fits the ~0.010 source observation, supporting the explanation, not independently proving all causes or that all legs use 0.082 N.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/translate-then-turn.svg" alt="Translation before turning can be off-nose" loading="lazy"></figure>
```

```{raw} html
<iframe class="m32-frame" title="Directional capacity and acceleration" src="../_static/interactive/module-3.2/acceleration-calculator.html" height="730" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 24. Numerical trace — one wrench from request to fan forces

Use F_b=(0.06, 0, 0) N and T_b=(0, 0, 0.001) N·m. Let robot forward +X_b point along world +Y, a +90° yaw. This is the supplied worked example, recalculated with the Module 2.7 reconstructed geometry.

Positive X force selects fans 4, 5, 6, 7. Each receives 0.06/(4 × 0.75418025) = 0.01988914 N. Positive Z torque selects fans 0, 3, 6, 7. Moment coefficient about geometric centre is approximately 0.03412666 m. Each receives 0.001/(4 × 0.03412666) = 0.00732565 N.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/trace-forces.svg" alt="Worked trace: X force and Z torque shares (mN)" loading="lazy"></figure>
```

| Fan | X share (mN) | Z torque share (mN) | Sum (mN) | Duty |
|---:|---:|---:|---:|---:|
| 0 | 0 | 7.32565 | 7.32565 | 0.349420 |
| 1 | 0 | 0 | 0 | 0 |
| 2 | 0 | 0 | 0 | 0 |
| 3 | 0 | 7.32565 | 7.32565 | 0.349420 |
| 4 | 19.88914 | 0 | 19.88914 | 0.575748 |
| 5 | 19.88914 | 0 | 19.88914 | 0.575748 |
| 6 | 19.88914 | 7.32565 | 27.21479 | 0.673483 |
| 7 | 19.88914 | 7.32565 | 27.21479 | 0.673483 |

Minimum = 0, so subtracting the minimum changes nothing. Load = 27.21479/60 = 0.453580, below 0.95. Source's rounded 27.216 mN and 0.4536 are close; we compute from unrounded reconstructed coefficients.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/trace-duty.svg" alt="Eight duty fractions in the worked trace" loading="lazy"></figure>
```

No fan exceeds 60 mN; all duties below 1, no protection change.

## 25. Numerical trace — from duty to force and torque

At steady state, noise off, matched conversion constants, cap inactive, f_i = 0.06 d_i² recovers the allocation.

X contribution using exact reconstructed sums:

$$
F_x=0.75418025(0.094207879-0.014651301)
=0.0600000\ \text{N}.
$$

Y and Z cancel. The supplied 0.060003 N is a rounding-level discrepancy. The torque about the geometric centre is (0, 0, 0.001) N·m. But the force is applied relative to the CG, offset (0.001489, 0.001363, 0.000249) m.

$$
T_{CG}=T_{centre}-CG\times F.
$$

For F=(0.06,0,0):

$$
-CG\times F=(0,-0.00001494,0.00008178)\ \text{N·m}.
$$

Thus actual ideal torque is (0, −0.00001494, 0.00108178) N·m. This is **not** exactly the requested torque; the Z component is 8.178% greater and a small Y component appears. This agrees with Module 2.7's reference-point correction. The source example intentionally illustrates an uncompensated allocator; do not silently change the requested torque in this trace.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/cg-torque.svg" alt="Torque reference shift creates a small residue" loading="lazy"></figure>
```

The +90° yaw maps F_b=(0.06,0,0) to F_w=(0,0.06,0) N. Neglect gravity and other forces:

$$
a_{w,y}=0.06/3.216=0.0186567\ \text{m/s}^2.
$$

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/trace-rotate.svg" alt="Facing world +Y: body +X maps to world +Y" loading="lazy"></figure>
```

Booting from zero fan force, all target magnitudes scale by 1−exp(−t/0.01) when lag constants match. At 20 ms, 86.47% of this steady wrench is achieved in the ideal noise-free model; it will continue toward the target if it is held. Real orientation and feedback then evolve.

```{raw} html
<iframe class="m32-frame" title="Trace a 6D wrench through the fan model" src="../_static/interactive/module-3.2/trace-calculator.html" height="1250" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 26. Code: the held target and our two frame boundaries

The supplied ib2sim.command and step extracts (simplified):

```python
def command(self, F_body, T_body):
    f = fans.allocate(F_body, T_body)
    if sum(x > fans.FMAX for x in f) >= fans.N_SAT:
        self.saturations += 1
    self.cmd_f = fans.saturate(f)  # held until replacement

# Each physics step:
for i in range(8):
    self.fan[i] += k * (self.cmd_f[i] - self.fan[i])
```

The saturation counter excerpt counts four-or-more overdemand events, not every individual clipping event. Zero such counts alone does not prove there was no individual clipping; inspect peak duty/load and logging coverage too.

```python
# fanmode._publish
msg.header.frame_id = 'body'

# fanmode._ctl_goal
target.header.frame_id = 'iss_body'
self.cmd.send_goal(CtlCommandGoal(
    target=target, type=CtlStatusType(type=kind)))
```

```{raw} html
<div class="hb-card"><div class="hb-title">Different commands use different coordinate frames</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Wrench publisher</span><p>frame_id = body<br>Force &amp; torque in robot axes</p></div><div class="hb-panel"><span class="hb-badge green">Stock pose goal</span><p>frame_id = iss_body<br>Absolute target in ISS/world</p></div></div><p class="hb-caption">Verify actual transform and message conventions.</p></div>
```

Wrench input uses body axes. The stock absolute pose target uses world/ISS frame. The source says non-move targets are filled from current nav. Verify actual transform conventions and target semantics.

user_template.__send_move uses MOVE_TO_ABSOLUTE_TARGET and polls wait_for_result with 10 ms ROS-time timeout. That is a short poll, not literally nonblocking. __cancel_move requests cancellation and waits up to the supplied 10 s timeout; check terminal state and safe handoff as in Module 3.1.

## 27. Engage and watch: request control ownership

Before engage, learn docked velocity bias (Module 2.9). Then source FanPilot.engage permits four attempts to request STAND_BY and observe stable status for 0.5 s, with nominal 2.0 + 0.5 s window each.

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/engage-stability.svg" alt="Engage: observe standby over an interval" loading="lazy"></figure>
```

At 10 Hz model status, 0.5 s spans five intervals; depending on sampling phase, including both endpoints can mean six samples. A stale repeated state value is not equivalent to independent new status confirmations. Check freshness and actual timestamps. Worst nominal attempt windows = 4 × 2.5 = 10 s, excluding any overhead or other blocking waits.

```python
if self.status is None or self.status == CtlStatusType.STAND_BY:
    return
if now - self.last_reengage < REENGAGE_GAP_S:
    return
self.reengages += 1
if self.reengages > MAX_REENGAGE:
    raise FanAbort('standby keeps being overridden')
self._ctl_goal(CtlStatusType.STAND_BY)
```

The source watchdog's 0.5 s gap means at most 2 re-engage requests per second in its time basis, and a maximum eight permitted requests before abort. The ninth eligible wake aborts in this excerpt; not nine STAND_BY publishes. It does not by itself check missing/stale status, so verify the full implementation and failure policy.

```{raw} html
<div class="hb-card"><div class="hb-title">Rate-limited re-engage: eight permitted requests</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Permitted retries (1–8)</span><p>At least 0.5 s between requests<br>Bounded recovery budget</p></div><div class="hb-panel"><span class="hb-badge red">Ninth eligible wake</span><p>Abort mission takeover<br>Prevents infinite fighting</p></div></div><p class="hb-caption">Illustrative sequence; actual observation times vary.</p></div>
```

```{raw} html
<iframe class="m32-frame" title="Bounded engage and watchdog timing" src="../_static/interactive/module-3.2/handover-calculator.html" height="730" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The point is to avoid a command fight, not overpower another controller by publishing faster. Use bounded failure behavior and approved ownership handoff.

## 28. Brake before release

Source v2.1 brakes with damping until speed below 0.02 m/s for 0.5 s, then releases.

```{raw} html
<div class="hb-card"><div class="hb-title">Engage, control, brake, release</div><div class="m12-steps"><div class="m12-step"><b class="blue">Engage</b><br><span class="hb-caption">Standby ok</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Control</b><br><span class="hb-caption">50Hz wr.</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Brake</b><br><span class="hb-caption">v&lt;.02, .5s</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Zero</b><br><span class="hb-caption">3×</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Release</b><br><span class="hb-caption">KEEP_POSE</span></div></div><p class="hb-caption">Source policy; verify spin, pose, status and clearance.</p></div>
```

If handing back while moving, KEEP_POSE or STOP_MOVING may demand a strong initial correction. The source attributes W6 hand-back saturation to this issue. The speed hold is a translational criterion, not proof of acceptable angular speed, pose, clearance, force response or safe ownership. Check those as required by the actual system. A zero request followed by KEEP_POSE is best understood as an intentional hand-back, not an immediate stop guarantee.

Example ideal linear braking at speed 0.15 m/s and constant deceleration 0.02 m/s²: t=7.5 s and d=0.5625 m. That illustrates why hand-back at speed can be risky in small spaces. Actual allowable deceleration depends on orientation, torque demands and disturbances.

## 29. The fake models controller preemption

The source dry_run.ctl_goal schedules a keep_pose_release event at t+0.008 after the first command following Mission Start. STAND_BY changes into wrench mode, with a zero physical command when switching; KEEP_POSE transitions to kinematic mode; other move goals enter its kinematic path.

```python
if self.kpr and not self.kpr_done and self.mission_start is not None and self.kpr_at is None:
    self.kpr_at = self.t + 0.008
if kind == 0:
    self.goal = None
    self.ctl_type = 0
    if self.mode != 'wrench':
        self.mode = 'wrench'
        self.phys.command([0]*3, [0]*3)
    return
if kind < 20:
    self._to_kin()
    self.ctl_type = 10
    return
self._to_kin()
self.start_move(...)
```

An event tick changes to KEEP_POSE, aborts an active goal and marks the preemption done. This is a schematic excerpt of a deliberately simplified fake, not a complete copy of stock controller semantics (e.g. STOP_MOVING behavior must be checked separately).

```{raw} html
<div class="hb-card"><div class="hb-title">Source W1: goal replaced shortly after first command</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">t = 0 ms</span><p>User goal sent<br>Stock begins executing</p></div><div class="hb-panel"><span class="hb-badge red">t = 8 ms</span><p>Other goal replaces it<br>Action preemption → result 1</p></div></div><p class="hb-caption">Illustrative relative timing from source report.</p></div>
```

The offline injection can reproduce a timing scenario but is not independent proof of what the production web node did. Probe actual action goals and timing logs to confirm.

## 30. W1/W2: the shoulder-tap failure

Source observations: in 6 of 6 W1 web runs, first move aborted immediately (result 1). v1.4.1 waited 6 s, saw the robot still docked and moved on, missing the first route checkpoint (Normal CP2, Hard CP7, Very hard CP1).

The source diagnosis is a web-only keep_pose_release node issuing another /ctl/command ~8 ms after the first command; local Docker reportedly lacked it. The goal-preemption mechanism is consistent with that observation. In v1.5, bounded retries up to two with 0.5 s gap were added; W2 reportedly aborted first move again in all three runs and each retry succeeded.

```{raw} html
<div class="hb-card"><div class="hb-title">Bounded retry changed the reported W1/W2 outcome</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">W1: six of six</span><p>First move aborted<br>Skipped first checkpoint</p></div><div class="hb-panel"><span class="hb-badge green">W2: three of three</span><p>First move aborted<br>Retry succeeded</p></div></div><p class="hb-caption">Source report: 0.5 s retry gap.</p></div>
```

The reported ~0.5 s cost is the retry gap, not a guaranteed total latency. Repeated commands can fail for unrelated reasons; retry only appropriate outcomes with bounded limits and a safe state. Fan mode's W6 logs reportedly had no "woke up" warnings, standby held at first attempt in three runs. Offline --kpr exercises the watchdog; this is insurance rather than proof of a live observed wake.

## 31. W10 and W12: compare evidence, not absolute promises

```{raw} html
<div class="hb-card"><div class="hb-title">Reported saturation evidence: W10 vs W12</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">W10 Normal</span><p>0.56 s saturation<br>After stock hand-back</p></div><div class="hb-panel"><span class="hb-badge green">W12: three runs</span><p>0 overload counts<br>Peak duty 0.9750</p></div></div><p class="hb-caption">Source observations; not a universal never-saturates claim.</p></div>
```

Source: W10 Normal recorded a 0.56 s saturation at t=168.3 s after hand-back, attributed to stock-controller braking. W12's three reported runs logged zero four-fan overload counts and peak duty 0.9750.

These observations motivate our 95% load limit but do not prove that our controller will never saturate in any future run. The counter definition, rounded duty, timing, logging coverage and actual loaded commands matter. The source's contrast is a strong test result, not a universal safety guarantee.

## 32. Separate judging branch and failure defences

```{raw} html
<figure class="m32-figure"><img src="../_static/images/module-3.2/judge-branch.svg" alt="Reporting and fan control run on separate branches" loading="lazy"></figure>
```

The API receives checkpoint action goals, the judge samples navigation through the hold (~30 Hz model, 1 s supplied example) and uses the worst assessment. The server waits for its verdict; our action client can poll and keep controlling without waiting through the entire job. That is Module 3.1 overlap. Respect the required hold and mission rules; asynchronous does not mean leave prematurely.

The API relays /gs/data events. C1, reported in the source, found the judge clock initializes on receipt of Mission Start. Use readiness checking to prevent missing it, not to bypass the start rule.

| Stage | Risk | Source defence |
|---|---|---|
| Wrench topic | Lost message | Repetition; three zero requests |
| fsm | Excess demand / cliff | PLAN_LOAD 0.8, LOAD_MAX 0.95 |
| Held target | Stale force | Explicit zero + accepted holder |
| thr | Lag and noise | Feedforward and feedback |
| ctl_only | Wakes / preempts | Bounded watchdog |
| Stock movement | Abort | Bounded move retry |
| Navigation | Late / biased | _predict, learn_bias |
| Judge | Slow verdict | REPORT_WAIT_S 15 |

No defence replaces verifying its assumptions and failure behavior.

## 33. Practical labs A–F

Work independently before looking at the solutions.

### Lab A — Trace a wrench

Compute eight fan magnitudes, duties, load, body wrench at CG, world acceleration and reference bias for the example in Sections 24–25.

```{raw} html
<iframe class="m32-frame" title="Lab A — Trace" src="../_static/interactive/module-3.2/lab-a.html" height="240" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — The hold

Compute straight-corridor time, rotating mean drift/radius and exact 60 s displacement under the ideal assumptions. Why send three zeros?

```{raw} html
<iframe class="m32-frame" title="Lab B — Held command" src="../_static/interactive/module-3.2/lab-b.html" height="240" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — Success versus grade

Convert 0.5 rad to degrees, compare with 10°, and explain source-reported success-to-report gap.

```{raw} html
<iframe class="m32-frame" title="Lab C — Success versus grade" src="../_static/interactive/module-3.2/lab-c.html" height="240" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — Acceleration puzzle

Compare a 40% budget of 0.181 N with 0.082 N at 3.216 kg.

```{raw} html
<iframe class="m32-frame" title="Lab D — Acceleration" src="../_static/interactive/module-3.2/lab-d.html" height="240" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E — Python timing budget

Run python tools/pipeline_labs.py. Calculate 50 Hz and 100 Hz phase loss; compare the hold, navigation and fan lag terms. It also verifies trace, lag and drift calculations.

```{raw} html
<iframe class="m32-frame" title="Lab E — Phase budget" src="../_static/interactive/module-3.2/lab-e.html" height="240" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F — Bounded handover

Compute nominal 4 × (2.0 + 0.5) s engage window and contrast with 45 s / 5 s judge waits. Explain rate limiting and why time basis and overhead matter.

```{raw} html
<iframe class="m32-frame" title="Lab F — Handover timing" src="../_static/interactive/module-3.2/lab-f.html" height="240" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 34. Checkpoint quiz

Answer all eight source-objective questions and two clarification questions before revealing solutions.

```{raw} html
<iframe class="m32-frame" title="Checkpoint quiz — reveal after answering" src="../_static/interactive/module-3.2/checkpoint-quiz.html" height="1000" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 35. Glossary and next module

| Term | Plain meaning |
|---|---|
| fsm / prop / thr | Fan manager / forwarder / simulated force actuator |
| Duty | Drive fraction; proportional to square root of target force |
| ZOH | Last sample held until replaced |
| Lag | Gradual actual response to held target |
| Preemption | Server replaces/stops active goal |
| Collision detector | Source's abort-on-disturbance logic |
| Handover | Controlled transfer of command ownership |
| Re-engage | Request STAND_BY again after wake |
| Parasitic torque | Reference-offset residue −CG × F |
| Phase loss | Frequency-dependent phase delay contribution |

**Next: Module 2.9 — Navigation: the robot's delayed, biased senses.**

```{raw} html
<div class="hb-card"><div class="hb-title">Next: follow the feedback path (Module 2.9)</div><div class="m12-steps"><div class="m12-step"><b class="blue">Robot</b><br><span class="hb-caption">True state</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Sensors</b><br><span class="hb-caption">Estimate</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">ROS nav</b><br><span class="hb-caption">Delay+bias</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Predictor</b><br><span class="hb-caption">Est. now</span></div></div><p class="hb-caption">At rest, a nonzero reported velocity signals systematic bias.</p></div>
```

Imagine the robot sitting perfectly still at the dock, but the navigation packet reports about 7 mm/s. Where does that apparent velocity come from? How can we estimate a constant velocity bias from a series of stationary samples without using external simulator truth? We will follow the return path from sensor estimates to controller prediction.

The original source lesson is preserved separately. All diagrams are explanatory and original; photographs are real, credited and do not depict the described web-test events.
