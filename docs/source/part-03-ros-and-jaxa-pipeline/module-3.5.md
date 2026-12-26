# Module 3.5 — ib2sim.py: Our Physics Twin, Line by Line

**Lesson 15 · Master track · Approximately 2 hours**

Imagine being able to test a new robot controller a hundred times before spending one web simulation ticket. That is the purpose of this module: understand the small Python physics simulator that lets us investigate failures, train our intuition, and compare controllers under repeatable conditions.

**Prerequisites:** Modules 2.6–2.7 (dynamics and fans) and 3.1–3.4 (ROS, control pipeline, navigation, validation environments). We will connect those concepts to the supplied excerpts of ib2sim.py and its coupling to dry_run.py. The production repository and raw recordings are not included in the source lesson; the excerpts below explain the supplied code rather than certify a particular checkout.

```{raw} html
<figure class="m35-figure m35-photo"><img src="../_static/images/module-3.5/photos/int-ball2-nasa-2024.jpg" alt="The real Int-Ball2 floating in Kibo, photographed 27 February 2024." loading="lazy"><figcaption>The real Int-Ball2 floating in Kibo, photographed 27 February 2024. Photo: <a href="https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg">NASA Johnson Space Center</a> · Public domain (NASA); resized copy.</figcaption></figure>
```

By the end, you should be able to:

- Explain why the simulator maintains two different versions of reality.
- Follow a fan command all the way from a controller to the next physical state.
- Calculate the effect of timing, fan lag, numerical integration, gravity and contact.
- Explain why the twin can reproduce a collision yet still be imperfect.
- Run a small offline learning experiment and design meaningful production validation.

## 1. Why build another simulator?

We already have the official web simulator and local Gazebo. Why introduce a third one? Each tool answers a different engineering question.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/three-worlds.svg" alt="Choose the test layer for the question" loading="lazy"></figure>
```

Local Gazebo provides the packaged simulator, interfaces and judge, but the source describes important differences from web disturbances. The web environment is the competition-oriented validation layer; tickets are limited. Our twin deliberately sacrifices detail for rapid, repeatable tests. We can expose the same controller to many seeds or disturbance phases, compare two versions fairly, and observe exactly what the modeled robot did.

Think of a pilot practicing in a flight simulator before flying the actual aircraft.

```{raw} html
<figure class="m35-figure m35-photo"><img src="../_static/images/module-3.5/photos/nasa-shuttle-simulator.jpg" alt="Real Space Shuttle mission simulator training at NASA Johnson Space Center, 11 September 2009. Analogy for an instructor-controlled simulator, not Int-Ball2 training." loading="lazy"><figcaption>Real Space Shuttle mission simulator training at NASA Johnson Space Center, 11 September 2009. Analogy for an instructor-controlled simulator, not Int-Ball2 training. Photo: <a href="https://commons.wikimedia.org/wiki/File:STS-131-Dutton_Sept09.jpg">NASA / Robert Markowitz</a> · Public domain (NASA); resized preview.</figcaption></figure>
```

The instructor can introduce weak engines, adverse weather and instrument delay without risking an aircraft. The simulator need not reproduce the cockpit paint perfectly. It must reproduce the behavior that determines whether the pilot can recover.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/training-logic.svg" alt="Use a simulator like a flight instructor" loading="lazy"></figure>
```

This is also the answer to Module 3.4's teaser. Our lesson reports that local Gazebo leg times differed from plan by only −0.2 to +0.1 seconds. It also reports that a collision in W10 produced a 0.13 m displacement and 60° rotation; the twin replayed 0.13 m and 61°, including the abort.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/validation-compare.svg" alt="Two different kinds of validation" loading="lazy"></figure>
```

The nominal agreement is valuable but partly a calibration check: the E1/E2 local measurements informed the nominal acceleration constants 0.010 m/s² and 0.18 rad/s². Matching duration is only one constraint. The anomaly comparison probes gravity, geometry, friction, rotation and the controller together. However, the model was developed after the anomaly was observed. This is a reported retrospective out-of-course replay, not necessarily a blind held-out prediction. One reproduction supports the mechanism; it does not prove uniqueness or general robustness.

## 2. Two worlds: what is true and what the robot knows

Imagine sitting in a room with no windows. You receive a photograph of the room next door, but that photo is 100 milliseconds old and imperfect. You can send commands to move an object in that other room. You cannot look directly at the object.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/two-rooms.svg" alt="Two rooms linked by an instrument channel" loading="lazy"></figure>
```

In our simulator, truth is the physical state $(p,v,q,w)$:

| Variable | Meaning | Unit / frame |
|---|---|---|
| p | Position of the robot centre | m, world |
| v | Translational velocity | m/s, world |
| q | Orientation as a unit quaternion | body to world |
| w | Angular velocity | rad/s, body |

Navigation is the estimate presented to the controller, not the exact same tuple. History stores earlier physical states; nav() selects a delayed state and adds the configured biases and noise.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/feedback-loop.svg" alt="One closed-loop simulation cycle" loading="lazy"></figure>
```

The controller receives its navigation estimate plus the known reference and its own state/configuration. The test harness may inspect truth() for measurements. Do not feed truth back into the controller or tune a decision on hidden truth at each tick. It is an API boundary and test discipline, not a security sandbox: a Python test harness can still access truth.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/nav-lag.svg" alt="At 0.25 m/s, 100 ms corresponds to 25 mm" loading="lazy"></figure>
```

At 0.25 m/s, a 0.1 s history delay represents 0.025 m = 2.5 cm of motion before bias/noise. The robot could already be closer to a wall than the reported position suggests.

The lesson's nav model adds:

- Position bias: (−0.0021, −0.0018, −0.00007) m.
- Velocity bias: (−0.0056, −0.0043, +0.00024) m/s.
- Independent per-axis position noise: standard deviation 0.85 mm; velocity noise: 1.5 mm/s.
- Angular-rate noise: standard deviation 0.015°/s; orientation q itself is delayed but clean in the model.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/bias-noise.svg" alt="Bias shifts the mean; noise scatters the readings" loading="lazy"></figure>
```

A fixed bias shifts the centre of many measurements; noise scatters individual readings. Convert angular noise from degrees per second to radians per second before adding to w.

```{raw} html
<iframe class="m35-frame" title="Navigation age and bias in one dimension" src="../_static/interactive/module-3.5/nav-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

History is initially empty in the supplied description. Prime it before nav(); then choose a record with timestamp at or before $t-d_{nav}$. A 150 ms retained span corresponds to 75 two-millisecond intervals; endpoint and pruning details can produce 75 or 76 records. Confirm how startup falls back when no old-enough record exists. Repeated nav() calls on the same timestamp may draw fresh modeled noise but do not advance physical history or represent independent real publication cycles.

## 3. The three clocks: why a controller runs slower than the plant

A simulator need not use the same frequency for every operation. A game engine may update physical positions many times between two steering commands.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/three-clocks.svg" alt="Three update frequencies, one simulation clock" loading="lazy"></figure>
```

The source reports physics DT = 0.002 s (500 Hz). The controller calls command() at 50 Hz (period 0.02 s). Contact checks are scheduled every fifth physics tick, i.e. 100 Hz (10 ms), subject to the check condition and endpoints.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/zoh-steps.svg" alt="Commands are held between updates" loading="lazy"></figure>
```

A fan target remains constant during the ten physics steps between adjacent controller commands. This is a **zero-order hold (ZOH)**. It is not ten new control decisions.

$$
N = \frac{T_c}{h}=\frac{0.02}{0.002}=10
$$

In the low-frequency regime the hold's phase lag corresponds to approximately $T_c/2=10$ ms. It is a frequency-response interpretation (phase $-\omega T_c/2$ within the relevant lobe), not an extra fixed transport delay for every signal. It is smaller than the nominal 100 ms navigation age.

For a 220-second mission:

| Operation | Calculation | Nominal intervals / events |
|---|---:|---:|
| Physics | 220 / 0.002 | 110,000 |
| Controller allocations | 220 × 50 | 11,000 |
| Contact check opportunities | 110,000 / 5 | 22,000 |
| History span | (0.1 + 0.05) / 0.002 | 75 intervals |

```{raw} html
<iframe class="m35-frame" title="Physics and controller event budget" src="../_static/interactive/module-3.5/budget-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Exact event counts depend on startup, endpoint inclusion and whether a station object is active. In step(duration), the inner tick remains the physics DT; inspect the repository API before changing the duration.

## 4. From target to actual fan thrust

Each of the eight fans has two numbers:

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/fan-arrays.svg" alt="One target array, one lagged-force array" loading="lazy"></figure>
```

- cmd_f: the requested force after allocation and saturation, held until the next command.
- fan: the internal actual force state, which approaches the request gradually.

A fan cannot instantly jump from 0 to its commanded value. Its first-order lag has time constant $\tau=0.01$ s. The exact discrete update for a held target is

$$
k=1-e^{-h/\tau},\qquad f_{n+1}=f_n+k(f_{cmd}-f_n).
$$

For h = 2 ms, k = 1 − exp(−0.2) = 0.181269. If we request 50 mN starting from rest, after one tick the state is 9.063 mN. After five ticks (one time constant) it reaches 31.606 mN; after ten ticks it reaches 43.233 mN, or 86.47%.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/fan-response.svg" alt="50 mN step input with a 10 ms time constant" loading="lazy"></figure>
```

```{raw} html
<iframe class="m35-frame" title="Exact lag response to a held command" src="../_static/interactive/module-3.5/fan-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The lagged force state is not identical to the realized sample, either. The reported model adds Gaussian noise with standard deviation 20% of the lagged force, clips negative realized force to zero, and multiplies by fan_k. A 50 mN lagged value has a 10 mN noise standard deviation. A +15 mN draw becomes 65 mN before scaling; the 60 mN target cap is not necessarily a cap on every noisy realized sample.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/allocation-flow.svg" alt="Wrench request to eight realized fan forces" loading="lazy"></figure>
```

The command() function uses the same supplied fans.py allocation logic. It counts commands with at least four raw forces strictly over FMAX = 0.06 N, then applies saturation. According to Module 2.7's rule, if the four-fan cliff is triggered the four largest are full and the other four zero; otherwise individual limiting applies. The exact handling of ties and common mode belongs to fans.py. A 95% nominal controller limit is 57 mN per fan, not 95 mN.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/cliff.svg" alt="Illustrative four-fan cliff (strictly above 60 mN)" loading="lazy"></figure>
```

```{raw} html
<iframe class="m35-frame" title="Four-fan cliff and event counter" src="../_static/interactive/module-3.5/saturation-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

At 50 Hz a continuously triggered cliff lasting 0.56 s would correspond to about 28 command events. Zero counted events does not prove no fan was individually clipped, and does not measure energy use.

## 5. Free-flight physics: the plant in a few equations

```{raw} html
<figure class="m35-figure m35-photo"><img src="../_static/images/module-3.5/photos/whitson-kibo.jpg" alt="NASA astronaut Peggy Whitson floating in Kibo, 22 June 2017. Real microgravity context, not a web simulator trial." loading="lazy"><figcaption>NASA astronaut Peggy Whitson floating in Kibo, 22 June 2017. Real microgravity context, not a web simulator trial. Photo: <a href="https://commons.wikimedia.org/wiki/File:ISS-52_Peggy_Whitson_floats_inside_Japan%E2%80%99s_Kibo_lab.jpg">NASA Johnson Space Center, ISS052-E-006299</a> · Public domain (NASA); resized preview.</figcaption></figure>
```

On Earth an object quickly stops because of friction. In microgravity a robot that has acquired velocity continues drifting unless a net force changes that velocity. The twin represents six-degree-of-freedom motion using the nominal mass and diagonal body inertia:

$$
m=3.216\ \mathrm{kg},\quad
I=\operatorname{diag}(0.0136245,0.0139967,0.0130568)\ \mathrm{kg\,m^2}
$$

The file keeps these constants independently from fanctl. That is a useful separation; it also means version alignment must be tested.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/frames-force.svg" alt="Convert forces into a consistent frame" loading="lazy"></figure>
```

First, compute the resultant body force and torque from fan geometry with wrench_of. Then rotate the body force into the world with the quaternion; gravity and the fixed disturbance force enter in world coordinates. Torque and angular velocity are in body coordinates.

The random constant disturbance direction comes from normalizing three standard-normal draws; the source uses a guard for a zero-length vector. Its default force magnitude is 0.002 N (2 mN) in world, and torque 0.0002 N·m (0.2 mN·m) in body. These share the sampled components, but not necessarily a direction in the same frame.

$$
a=\frac{F_w+F_d}{m\,m_k}+\frac{g_p}{m}
$$

Here $g_p$ is a force computed using nominal m times the replay acceleration, and $m_k$ is the mass multiplier. Why the two denominators? Doubling mass halves acceleration from the same fan force, but not the acceleration of gravity. Example: 64.32 mN yields 0.02 m/s² at nominal mass and 0.01 m/s² at double mass. Replay acceleration 0.03 m/s² remains 0.03 m/s².

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/mass-gravity.svg" alt="Doubling mass changes thrust acceleration, not gravity" loading="lazy"></figure>
```

$$
\dot w=\frac{T_b+T_d-m_k\big(w\times(Iw)\big)}{m_k I}
$$

This is componentwise division by the scaled diagonal inertia. Scaling the entire inertia by $m_k$ means scaling the gyroscopic term too; the external torque is not itself scaled. The stress knob approximates unchanged geometry with scaled density. Contact uses nominal mass/inertia in the supplied excerpt, so mass-stress contact is not fully consistent with this free-flight scaling.

```{raw} html
<iframe class="m35-frame" title="Separate external acceleration and force" src="../_static/interactive/module-3.5/mass-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 6. Why integrate every 2 ms?

When a controller asks for acceleration, the numerical solver must turn it into position and velocity. Consider one dimension and constant acceleration.

Exact continuous solution:
$$
v(t)=v_0+at,\qquad p(t)=p_0+v_0t+\tfrac12 at^2.
$$

Explicit Euler uses old velocity for position; semi-implicit Euler updates velocity first:

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/euler-order.svg" alt="Which velocity is used to update position?" loading="lazy"></figure>
```

$$
v_{n+1}=v_n+ah,\qquad p_{n+1}=p_n+h v_{n+1}.
$$

After N equal steps, $t=Nh$ and $\sum_{j=1}^N j=N(N+1)/2$. Substituting gives

$$
p_N=p_0+v_0t+\frac{ah^2 N(N+1)}{2}
=p_{exact}+\frac12 aht.
$$

The error points in the direction of acceleration. For positive acceleration it leads the exact position; explicit Euler lags by the same amount in this constant-acceleration case.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/euler-trajectories.svg" alt="Compare the position curves at 100 ms steps" loading="lazy"></figure>
```

Take a = 0.056 m/s², t = 20 s. At 2 ms:

$$
\Delta p = \tfrac12(0.056)(0.002)(20)=0.00112\ \mathrm m=1.12\ \mathrm{mm}.
$$

That is 1.12% of a 100 mm Lv3 radius, or 2.24% of a 50 mm internal tolerance. At 100 ms, the result is 56 mm, or 56% of 100 mm. These are *exact constant-acceleration* errors, not universal error bounds for nonlinear dynamics.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/euler-errors.svg" alt="Position lead over 20 seconds" loading="lazy"></figure>
```

```{raw} html
<iframe class="m35-frame" title="Exact constant-acceleration Euler error" src="../_static/interactive/module-3.5/euler-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

For orientation, the solver updates body angular velocity and then right-multiplies q by the quaternion representing a rotation about w through $\|w\|h$. Normalize the result. At 0.5 rad/s and 0.002 s, one step covers 0.001 rad = 0.0573°. This is the rotation increment, not the integration error. Finite rotation is exact for held angular velocity; changing angular rate and discretized torque still cause error.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/rotation-step.svg" alt="Right-multiply by the small body-frame rotation" loading="lazy"></figure>
```

## 7. Why a collision may rotate the sphere

The real phenomenon is familiar from billiards. A ball touching another surface off-centre can move and spin. The twin treats the robot as an approximate 0.100 m-radius sphere touching a rigid station surface.

```{raw} html
<figure class="m35-figure m35-photo"><img src="../_static/images/module-3.5/photos/billiards-balls.jpg" alt="Real billiards balls on a table: a familiar example of rolling and tangential contact. This is not an experimental robot collision." loading="lazy"><figcaption>Real billiards balls on a table: a familiar example of rolling and tangential contact. This is not an experimental robot collision. Photo: <a href="https://commons.wikimedia.org/wiki/File:Scattered_billiards_balls.JPG">Siddharth Patil</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized preview.</figcaption></figure>
```

The solver first checks how far the centre is from the nearest surface. The distance d and the inward normal n are used for a simple collision response. When d is smaller than r, penetration is r−d. Move the centre out along n. If the normal velocity is already separating, skip the inward-velocity impulse.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/contact-normal.svg" alt="Project out, then remove inward normal velocity" loading="lazy"></figure>
```

For inward contact, $v_n=v\cdot n<0$. A zero-restitution normal impulse removes that inward speed:

$$
J_n=-mv_n.
$$

Imagine moving along a floor while also moving down into it. The normal impulse stops the downward motion. The tangential friction impulse affects sliding and spin.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/contact-slip.svg" alt="Impulse at a point changes translation and rotation" loading="lazy"></figure>
```

The contact offset from the centre is $r_w=-rn$. Convert body angular velocity into world, then:

$$
v_c=v+\omega_w\times r_w,\quad
v_t=v_c-n(v_c\cdot n),\quad v_{slip}=\|v_t\|.
$$

The sphere can both translate and rotate in response to a tangential impulse. Using mean inertia $\bar I=0.013559333$ kg·m² for sizing, its effective contact mass is

$$
m_{eff}=\frac{1}{1/m+r^2/\bar I}
=\frac{3.216}{1+3.216(0.1)^2/0.013559333}
\approx 0.954\ \mathrm{kg}.
$$

This is 29.7% of mass: the contact-point velocity changes more than the centre velocity alone because rotation contributes. It does not mean the sphere loses physical mass or that only 30% of the force is applied.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/effective-mass.svg" alt="Effective contact mass versus physical mass" loading="lazy"></figure>
```

Friction is limited both by the normal impulse and by just stopping tangential slip:

$$
J_t=\min(\mu J_n,m_{eff}v_{slip}).
$$

Apply it opposite the contact-point sliding direction. If slip is zero, use no tangential impulse rather than divide by zero. The size calculation uses mean inertia; the updates use full mass and body inertia:

$$
\Delta v=\mathbf J_t/m,\quad
\Delta w=I^{-1}R(q)^T(r_w\times\mathbf J_t).
$$

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/impulse-path.svg" alt="Size the impulse, then apply to both states" loading="lazy"></figure>
```

### Worked example: a small graze

Assume friction coefficient μ = 0.5 (the source exercise), inward speed 0.02 m/s, tangential slip 0.10 m/s, and the nominal mass/radius.

| Step | Calculation | Result |
|---|---|---:|
| Normal impulse | 3.216 × 0.02 | 0.06432 N·s |
| Coulomb cap | 0.5 × 0.06432 | 0.03216 N·s |
| Stop-slip cap | 0.9538 × 0.10 | ≈0.0954 N·s |
| Select smaller | min(0.03216, 0.0954) | 0.03216 N·s |
| Centre velocity change magnitude | 0.03216 / 3.216 | 0.0100 m/s |
| Mean-inertia angular change | 0.10 × 0.03216 / 0.013559333 | ≈0.2372 rad/s = 13.59°/s |

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/impulse-caps.svg" alt="Friction example: choose the smaller allowable impulse" loading="lazy"></figure>
```

```{raw} html
<iframe class="m35-frame" title="Normal and friction impulse at a spherical contact" src="../_static/interactive/module-3.5/contact-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

If we want a change of 0.75 rad/s, mean-inertia sizing requires $J_t=\bar I(0.75)/0.1\approx0.10170$ N·s. For μ=0.5, normal approach must be at least $0.10170/(0.5\cdot3.216)\approx0.06324$ m/s. **That alone is not enough.** The slip cap must also permit the impulse, requiring $v_{slip}\ge0.10170/0.9538\approx0.1066$ m/s. At 0.10 m/s slip the target is not possible even with a large normal impulse. Rotation rate and total rotation angle are different quantities; W10's approximate 0.1 m/s sink does not by itself establish a 60° outcome.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/contact-threshold.svg" alt="A 0.75 rad/s change requires both limits to allow J" loading="lazy"></figure>
```

```{raw} html
<iframe class="m35-frame" title="Both contact limits must allow a target angular change" src="../_static/interactive/module-3.5/spin-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The three principal inertias have a spread of about 6.9% of their mean. The contact sizing approximation is reasonable to investigate, but it is not exact for every body orientation. The solver projection and inelastic impulse are simplified, not a sustained static-friction model.

## 8. Fast geometry: check the grid before asking the mesh

Exact surface queries against the station mesh are relatively expensive. Most of the time the robot is far enough from a surface to skip the expensive check.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/geometry-tiers.svg" alt="Fast collision query decision" loading="lazy"></figure>
```

The source describes three tiers:

| Tier | Operation | When |
|---|---|---|
| Cheap gate | 4 cm nearest-node grid coarse(p) | Every scheduled contact check |
| Exact | trimesh surface query, distance and normal | Inside 0.18 m gate, when cache absent or moved >4 mm |
| Cached plane | $d=d_c+(p-p_c)\cdot n$ | While centre remains within 4 mm of anchor |

Why 0.18 m rather than 0.10 m? A three-dimensional cell with side s has diagonal $s\sqrt3$. The nearest grid node can be half that far away. True distance to a fixed mesh is 1-Lipschitz, so a correct nearest-node distance sample can differ from the exact distance at the query by no more than that spatial offset.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/grid-diagonal.svg" alt="Worst-case distance to nearest node in a 4 cm cube" loading="lazy"></figure>
```

$$
\epsilon_{grid}=0.04\sqrt3/2=0.034641\ \mathrm m.
$$

If the grid returns 0.18 m, the lower bound on exact unsigned distance is $0.18-0.034641=0.145359$ m, still greater than 0.10 m. Extra clearance = 45.359 mm. A correct grid with this bound cannot skip a contact at a queried centre just because of nearest-node discretization.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/gate-margin.svg" alt="A conservative coarse-grid gate" loading="lazy"></figure>
```

```{raw} html
<iframe class="m35-frame" title="Nearest-node geometry gate margin" src="../_static/interactive/module-3.5/grid-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

But notice the conditions: correct coordinate frame, accurate grid node values, valid bounds and static geometry. The argument does not cover arbitrary interpolation, a stale grid, a missed sign, travel between checks, or cache errors near a curved surface or edge.

At 0.25 m/s and 10 ms, the centre travels 2.5 mm per check. It can reuse the cached plane for one check; after two checks straight-line travel from the anchor is 5 mm and the query must refresh. The threshold measures displacement from the cached anchor, not just the last tick.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/cache-motion.svg" alt="Cache displacement is measured from the anchor" loading="lazy"></figure>
```

```{raw} html
<iframe class="m35-frame" title="Travel from the last exact-query anchor" src="../_static/interactive/module-3.5/cache-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Near a corner the nearest surface or normal may change even with small motion. Test that separately; use Module 3.6's geometry audit.

## 9. Gravity replay: the adversary that moves the robot

Module 3.4 showed why a constant disturbance of 2 mN is insufficient to represent the web. The source reports a baseline gravity-force norm around 11.9 mN and a peak component near 141.8 mN.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/disturbance-scale.svg" alt="Magnitude scale of disturbance forces" loading="lazy"></figure>
```

The source also reports robustness ladder runs at 12 and 30 mN (6× and 15× constant-force stress) and a breaking-point investigation at 50 mN. These are reported tests under particular conditions, not certified tolerances.

Gravity replay has two modes:

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/gravity-modes.svg" alt="Historic synthetic vs recorded replay" loading="lazy"></figure>
```

The historical --gravity1d model generates five synthetic pulses on Gazebo X, with gaps and a configured start or random onset in 20–120 s. The recorded --gravity mode concatenates all 15 three-axis recording series. The actual recording JSON is not supplied here.

~~~python
# Source excerpt
self.real_g = [row[1:] for r in runs for row in r["series"]]
self.real_off = gravity_start if gravity_start is not None else rng.uniform(0, len(self.real_g))
~~~

For recorded replay, the source uses

$$
i=\operatorname{int}(t+\mathrm{offset})\bmod N.
$$

It holds each row for approximately one sim-second. In the recorded mode, --gstart is the starting phase in sample-index units; in the synthetic mode it sets the first-pulse schedule onset, not an index into data. Read the actual CLI before scripting it.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/replay-chain.svg" alt="Flatten separate runs into one looping array" loading="lazy"></figure>
```

The project maps Gazebo acceleration $(g_x,g_y,g_z)$ to ISS $(−g_y,−g_x,−g_z)$. Multiply by nominal mass and gravity_scale for the world force. At offset 3200 and mission time 200, using an illustrative N=3300, index = 3400 mod 3300 = 100. It wraps back to the beginning.

```{raw} html
<iframe class="m35-frame" title="Recorded phase and example world force" src="../_static/interactive/module-3.5/gravity-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The approximately 3300 rows represent approximately 55 minutes. A 220 s mission sees about 6.67% of the sequence; five evenly spaced starts are roughly 0, 660, 1320, 1980 and 2640. Distinct starting phases are not independent draws from all possible gravity environments.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/gravity-phases.svg" alt="Five starting phases across a 3,300-sample chain" loading="lazy"></figure>
```

### A subtle bug in our intuition: junction probability

The chain connects unrelated records. Every artificial transition, including wrap, may create a force jump that was never observed in that actual sequence.

The 220/3300 factor is an approximate probability of crossing **one specified junction**, not any of the fifteen. With 15 equal recordings of length 220 and a 220-sample window, there are 219 transitions per window. For each junction, 219 start indices cross it. These sets are disjoint in this equal-length example: 15 × 219 = 3285 of 3300 starts, or 99.55%. If the start aligns with a record's first sample, no junction appears inside the window. Actual unequal run lengths require counting the union of starts crossing at least one boundary.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/junction-risk.svg" alt="Crossing one join versus any join" loading="lazy"></figure>
```

```{raw} html
<iframe class="m35-frame" title="Equal-length chain: specified vs any junction" src="../_static/interactive/module-3.5/junction-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The source lesson's one-in-fifteen result conflates a specified boundary with all boundaries; the distinction matters for experimental design. Label stitched replay as synthetic sequencing of recorded samples. Consider within-run windows, boundary-aware replay, or reporting whether a test crossed a join.

## 10. Reading ib2sim.py in order

The excerpts are explanatory transcriptions of the supplied lesson, not the entire executable production file. Open your repository beside this section.

### 10.1 Constants and initialization

~~~python
MASS = 3.216
INERTIA = [0.0136245, 0.0139967, 0.0130568]
DT = 0.002

self.cmd_f = [0.0] * 8
self.fan = [0.0] * 8
self.saturations = 0

u = [rng.gauss(0, 1) for _ in range(3)]
n = norm(u) or 1.0
self.dist_f = [dist_force*x/n for x in u]
self.dist_t = [dist_torque*x/n for x in u]

self.pos_bias = [-0.0021, -0.0018, -0.00007]
self.vel_bias = [-0.0056, -0.0043, 0.00024]
~~~

Initial targets and actual fan states are zero. The disturbance direction is fixed through a run. The nav biases are planted in the model, not passed directly as hidden truth to the controller. The source describes a truthy if web_gravity branch that constructs the synthetic schedule even when web_gravity is the string "real". Recorded replay takes precedence, so the synthetic schedule is unused. However, if this branch consumes random numbers, it can alter subsequent seeded random draws; verify rather than calling it unconditionally harmless.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/constructor.svg" alt="Initialize state, disturbances and measurements" loading="lazy"></figure>
```

### 10.2 gravity_push and stress knobs

~~~python
if not self.web_gravity:
    return [0.0, 0.0, 0.0]
sc = getattr(self, 'gravity_scale', 1.0)
if self.real_g is not None:
    gx, gy, gz = self.real_g[int(t + self.real_off) % len(self.real_g)]
    return [-gy*MASS*sc, -gx*MASS*sc, -gz*MASS*sc]
~~~

The pattern getattr(instance, name, default) allows dry_run to inject stress parameters after construction without modifying the constructor signature. Validate positive mass, nonnegative multipliers and sufficient history when increasing delay. Verify argument contracts for mass_k, fan_k, gravity_scale and nav_delay.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/stress-knobs.svg" alt="Instructor fault panel: three physical stress knobs" loading="lazy"></figure>
```

### 10.3 command

~~~python
f = fans.allocate(F_body, T_body)
if sum(1 for x in f if x > fans.FMAX) >= fans.N_SAT:
    self.saturations += 1
self.cmd_f = fans.saturate(f)
~~~

The controller requests force and torque, not eight perfect isolated jets. Allocation uses body frame, counts raw cliff-trigger events and stores the saturated target. Reusing the shipped allocation code reduces divergence from the runtime pipeline.

### 10.4 step: the core update

~~~python
# Abridged from the supplied lesson; ellipses denote vector operations.
k = 1.0 - math.exp(-self.DT / 0.01)
for i in range(8):
    self.fan[i] += k*(self.cmd_f[i] - self.fan[i])
ff = [fan_k*max(0.0, f + gauss(0, 0.2*f)) for f in self.fan]
Fb, Tb = fans.wrench_of(ff)
Fw = g.q_rotate(self.q, Fb)
gp = self.gravity_push(self.t)
a = [(Fw[i]+dist_f[i])/(MASS*mk) + gp[i]/MASS ...]
Iw = [INERTIA[i]*self.w[i] ...]
gyro = g.v_cross(self.w, Iw)
wd = [(Tb[i]+dist_t[i]-mk*gyro[i])/(INERTIA[i]*mk) ...]
self.v = [v + a*DT]
self.p = [p + self.v*DT]
self.w = [w + wd*DT]
self.q = q_normalize(q_mul(self.q, q_from_axis_angle(self.w, wn*DT)))
if station and self._k % 5 == 0:
    self._contact()
self.t += DT
# Append a truth snapshot; prune history to nav_delay + 0.05 s.
~~~

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/step-flow.svg" alt="The inner 2 ms integration sequence" loading="lazy"></figure>
```

Read the lines as a pipeline: lag and noise, wrench, frame conversion, external loads, Newton/Euler acceleration, semi-implicit translation, quaternion rotation, contact, then advance time and history. Ensure the quaternion axis helper receives the right normalization convention and handles zero angular speed. History must hold snapshots, not references that later mutate.

### 10.5 _contact

~~~python
# Source schematic, shortened.
if st.coarse(self.p) > 0.1 + 0.08:
    self._near = None
    return
# Refresh exact query if cached anchor is absent or >4 mm away.
d = c[1] + dot(p - c[0], c[2])
depth = 0.1 - d
if depth <= 0:
    return
self.p += depth*n
vn = dot(v, n)
if vn >= 0:
    return
Jn = -MASS*vn
self.v -= vn*n
r_w = -0.1*n
w_w = q_rotate(q, w)
vc = v + cross(w_w, r_w)
vt = vc - n*dot(vc, n)
# If slip is nonzero:
Jt_mag = min(mu*Jn, m_eff*vts)
Jt = vt*(-Jt_mag/vts)
self.v += Jt/MASS
dL_b = q_rotate(conj(q), cross(r_w, Jt))
self.w += dL_b/INERTIA
self.contacts.append((t, depth, -vn, norm(w)))
~~~

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/contact-flow.svg" alt="Collision handler from query to logged result" loading="lazy"></figure>
```

The center correction is not a force simulation of a deforming shell; it is a geometric projection. The normal and tangent updates follow Section 7. Check the actual code's zero-slip guard, cache invalidation, normal directions, mass-stress behavior and the meaning of the logged final angular rate (not necessarily the increment).

### 10.6 nav and truth

~~~python
# Schematic based on the source
target = self.t - self.nav_delay
rec = newest_hist_record_at_or_before(target)
p = rec.p + pos_bias + gauss_per_axis(0, 0.00085)
v = rec.v + vel_bias + gauss_per_axis(0, 0.0015)
w = rec.w + gauss_per_axis(0, radians(0.015))
return p, v, rec.q, w
# truth() returns copied p, v, q, w for analysis.
~~~

Prime the history first. Check actual delay, sampling cadence and oldest-record fallback against the source implementation. The controller sees the estimated state, not the diagnostic truth.

### 10.7 dry_run coupling: two different control modes

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/handover.svg" alt="dry_run switches between two control modes" loading="lazy"></figure>
```

In wrench mode, the physical simulation provides the clock and the fan controller evolves the plant. The dry-run judge sees the delayed biased estimated pose. In kinematic mode, _kin_tick moves the fake JAXA state; the plant shadows its position and orientation, sets its v and w to zero, and keeps a recent history (source states 0.3 s). The fake judge then sees kinematic truth.

~~~python
# Source schematic
if self.mode == "wrench":
    self.phys.step(self.DT)
    self.t = self.phys.t
    # last_nav = delayed estimated pose
else:
    self._kin_tick()
    self.phys.p, self.phys.q = self.pos, self.q
    self.phys.v = self.phys.w = [0, 0, 0]
    # Append shadow history; prune to 0.3 s.
    # last_nav = kinematic truth pose
~~~

This is useful for exercising handovers without the real JAXA controller. It can be optimistic because it erases moving-robot transient velocity/rate and bypasses estimated-pose error in kinematic judging. Verify clocks, shadow history, fan commands, aliasing and state continuity when changing modes. The actual simulator's handback and judge behavior require separate testing.

## 11. Fidelity ledger: what does this twin not do?

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/fidelity-ledger.svg" alt="Know the model boundary before trusting a result" loading="lazy"></figure>
```

| Included | Gap / limitation | Test to expose it |
|---|---|---|
| 6-DOF free flight | Simplified rigid body, scaled diagonal inertia | Compare rotation in anisotropic cases |
| Allocation, cap, common mode, cliff | Real power/battery behavior beyond cliff | Compare synchronized requested/realized wrench traces |
| 10 ms lag, 20% noise | Real actuator dynamics may differ | Fan step response, repeated across loads |
| History delay; p/v bias/noise; w noise | No attitude bias/noise or publication jitter | Inject measured attitude offsets and jitter |
| Constant push; recorded gravity | No explicit airflow; artificial boundaries | Replay within one recording, add airflow cases |
| Sphere–mesh contact with friction | Mean-inertia sizing, crude contact solver | Glancing cases at known directions/rates |
| Static station mesh | No station motion; cache approximation | Near-corner and high-speed contact tests |
| dry_run KPR injections | Real keep_pose_release not in ib2sim | Compare ROS action lifecycle traces |
| Kinematic JAXA stand-in | Real JAXA dynamics/handback omitted | Run packaged judge and handover traces |

Missing effects are not all optimistic or pessimistic. No attitude bias may be optimistic for centering; airflow can help or oppose motion; contact simplifications can alter results in either direction. Label a hypothesis and test it.

## 12. Evidence timeline: when did the twin earn trust?

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/case-timeline.svg" alt="How the model evolved after web failures" loading="lazy"></figure>
```

**L1 / v2.0 — calibration.** The source reports local settling between −0.2 s and +0.1 s versus plan; one 6.6 m leg was planned at 40.1 s and completed at 40.2 s. Position reports at 2–4 mm and centering ≤0.5° demonstrate nominal agreement, not adversarial validity.

**W6 — the missing disturbance.** Source reports perfect offline levels but one handback per web run. A 2 mN constant force is about six times smaller than the baseline gravity norm; peak gravity is much larger. Passing the wrong tests is easy.

**P1 → v2.1 — partial improvement.** Five-pulse synthetic gravity was added. In the reported very-hard tests with pulses, perfect runs improved from 3/10 (7 handbacks) to 10/10 (0). The sample is small and model-specific.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/p1-improvement.svg" alt="Reported perfect runs, before and after synthetic pulse work" loading="lazy"></figure>
```

**W10 → S6 — replaying the failure.** A one-axis model could not represent the downward disturbance and deck collision. The team added recorded 3-axis replay and contact. The supplied report compares the W10 Normal course with the replay: 0.13 m and 60° versus 0.13 m and 61°, with an abort. These rounded figures are evidence consistent with the proposed chain; raw logs are not supplied for independent verification.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/w10-chain.svg" alt="Proposed W10 causal chain" loading="lazy"></figure>
```

**v2.5/v2.6 — improve recovery.** The team used a more capable plant for bounded recovery logic and 200-run paired comparisons. Keep seed, course, controller version, gravity phase, and contact flags identical across A/B. Source S6/S7 used --nocontact; the report also describes another contact-on 200-run benchmark. These cannot be combined as one result.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/paired-tests.svg" alt="Compare controllers under matched test inputs" loading="lazy"></figure>
```

**S8 / W13 — reuse.** S8's sim/flythrough_test.py drives the same twin with a second controller. The supplied W13 entry reports v5.0 MPC 203.51 points and zero failed solves across 937 calls. It also explicitly says Docker was stopped during analysis, and reconstruct_web_logs.py and probe_bag.sh had not been run. The reported absorbed pulse measurements 92 and 94 mN come from the controller's own log, not yet an independently checked bag and duty trace.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/provenance.svg" alt="Reported results are not yet independently checked" loading="lazy"></figure>
```

Do not equate 937 successful optimization solves with 937 successful missions or proven safety. Independent verification would align /rosout, duty.csv, reconstructed timing, gravity and actual outcome. Keep the distinction between a reported number and a cross-validated measurement. Offline batches complement, not replace, official validation.

## 13. Labs: learn by doing

The ZIP includes tools/physics_twin_labs.py, a standard-library teaching implementation with self-tests and an optional JSON gravity-chain audit. It is deliberately independent of production code and ROS. Run it from the ZIP root using Python 3.

### Lab A — Fly one leg, with and without bias learning

The original bare-twin example is preserved in reference/original-module-3.5.txt. With your real krpc_user repository, import geometry, fanctl and IB2Sim from scripts/ and sim/. Prime history at rest; arrange the physical starting pose to match the leg's start. Build a leg from (0.2, 0, 0) to (3.2, 0, 1) and a 90° yaw; distance $\sqrt{3^2+1^2}=3.162$ m. Feed only nav() and leg.ref(tau) to ctl.wrench, command the wrench, step 0.02 s, and inspect truth only for logging. Verify the actual ref tuple layout, step signature and quaternion convention.

For calibration, sample while truly stationary, advancing time between navigation samples. Compare final distance, attitude, speed and saturation count with and without learning. Under an isolated velocity-bias steady-state PD example, $k_p=1.44$, $k_d=2.16$, and bias magnitude ≈0.00706 m/s, the predicted offset magnitude is $k_d|b_v|/k_p≈10.6$ mm. Position bias and other effects can change the actual result.

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/bias-learning.svg" alt="Velocity bias creates a steady PD offset" loading="lazy"></figure>
```

```{raw} html
<iframe class="m35-frame" title="Isolated scalar PD steady-state bias prediction" src="../_static/interactive/module-3.5/pd-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m35-frame" title="Lab A — Bias learning" src="../_static/interactive/module-3.5/lab-a.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — Budget and discretization

Calculate physics ticks, control updates, contact check opportunities and history intervals for 220 s. Then compare the constant-acceleration position lead using 2 ms and 100 ms ticks. Express error as a fraction of 100 mm.

```{raw} html
<iframe class="m35-frame" title="Lab B — Timing and error" src="../_static/interactive/module-3.5/lab-b.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — Grid proof and caching

Derive half the cell diagonal in 3D. Prove the conditional gate margin, and calculate travel per check at 0.25 m/s. Explain why the next check might require an exact query.

```{raw} html
<iframe class="m35-frame" title="Lab C — Grid and cache" src="../_static/interactive/module-3.5/lab-c.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — Contact arithmetic

Find effective contact mass, both friction caps, and angular change in the grazing example. Then find the necessary normal and tangential slip speeds for a 0.75 rad/s change.

```{raw} html
<iframe class="m35-frame" title="Lab D — Graze and spin" src="../_static/interactive/module-3.5/lab-d.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E — Inspect the gravity chain

Use a real repository's sim/data/web_gravity.json when available. Run:

~~~bash
python tools/physics_twin_labs.py --recording /path/to/krpc_user/sim/data/web_gravity.json
~~~

Report sample counts, each run length, five phases, run and local index at 545, acceleration row, and the number of integer starts crossing any stitched boundary. Without the data, run the built-in illustrative 15 × 220 sample-length exercise; index 545 belongs to the third record (zero-based run 2), local row 105. No actual gravity value can be inferred without the data.

```{raw} html
<iframe class="m35-frame" title="Lab E — Replay boundaries" src="../_static/interactive/module-3.5/lab-e.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F — Fidelity audit

Pick five missing or approximate effects from Section 11. For each, design a test with an input, measurement, expected direction of bias (if supported), and a pass criterion. If the sign is ambiguous, state the ambiguity.

```{raw} html
<iframe class="m35-frame" title="Lab F — Check fidelity" src="../_static/interactive/module-3.5/lab-f.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 14. Checkpoint quiz

Try answering before revealing the explanations. The goal is to understand the mechanism, not memorize the constants.

```{raw} html
<iframe class="m35-frame" title="Checkpoint — reveal each answer" src="../_static/interactive/module-3.5/checkpoint-quiz.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 15. Running glossary

| Term | Everyday meaning |
|---|---|
| Physics twin / plant | A small model of the body being controlled |
| Truth state | Internal model state used to measure outcomes |
| Navigation state | Delayed, biased and noisy information the controller gets |
| Zero-order hold | Keeping one command until the next update |
| Semi-implicit Euler | Update velocity first, then position |
| Fan lag | The time actual force takes to follow a requested force |
| Effective contact mass | Contact-point inertia including both translation and spin |
| Impulse | Force integrated over time, measured in N·s |
| Two-tier geometry query | Cheap screening plus detailed mesh query near obstacles |
| Shadow mode | Keeping a simplified physics state synchronized during a different mode |
| Parameter injection | Setting stress variables after construction |
| Chained replay | Joining recorded disturbance samples into a looping profile |
| Retrodiction | Reproducing an observed past event with a model |
| Fidelity ledger | A record of modeled effects, omissions, and tests |

## 16. What's next — Module 3.6

We treated station.py as a black box: where is the nearest surface? Next we examine the jpm.dae mesh, scale factor, marker-fit frame transform and cached distance grid. The supplied source teaser gives this transformation:

$$
p_{ours}=(-3.47656-u_y,\ 10.935894-u_x,\ 5.643621-u_z).
$$

```{raw} html
<figure class="m35-figure"><img src="../_static/images/module-3.5/next-transform.svg" alt="Next: recover the station frame from corresponding markers" loading="lazy"></figure>
```

How would you discover that formula? Match corresponding marker positions in both frames, check units/scale, solve rotation and translation, test proper handedness (the given signed axis permutation has determinant +1), and evaluate unseen-marker residuals. Check independently whether the reported 11 cm goal clearance refers to centre-to-surface distance or robot skin clearance; these are very different for a 10 cm radius sphere. Bring your method.

---

**Source and reproducibility.** This lesson reworks the supplied Module 3.5 text into one integrated learning page. Historical project results are attributed to that supplied lesson, not independently retrieved logs. The local photos are authentic, with individual source/license captions. Vector illustrations and browser calculators are original educational schematics; they do not reconstruct an observed trajectory. Offline activities use stated assumptions and can be audited with the included scripts.
