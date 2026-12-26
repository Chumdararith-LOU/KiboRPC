# Module 2.6 — Rigid-body dynamics: how the robot actually moves

**Lesson 9 · Part 2 — Robot physics · Master track**

**Prerequisites:** Modules 2.1–2.5. **Study time:** 2–2.5 hours; split after section 15 if needed.

In Module 2.5 we calculated the orientation that makes the camera point at its marker. But calculating the right orientation is not the same as reaching it. The robot has a mass of 3.216 kg, has eight small fans, and cannot rely on friction to stop. In this lesson we will learn how the simulator converts fan forces into motion, why a spinning robot can change its body-axis rotation rate even without external torque, and why braking can consume many seconds.

```{raw} html
<figure class="m26-figure m26-photo"><img src="../_static/images/module-2.6/photos/int-ball2-nasa-2024.jpg" alt="The real Int-Ball2 floating in Kibo, photographed 27 February 2024." loading="lazy"><figcaption>The real Int-Ball2 floating in Kibo, photographed 27 February 2024. Photo: <a href="https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg">NASA Johnson Space Center</a> · Public domain (NASA); reused for continuity.</figcaption></figure>
```

**By the end, you should be able to:**

- Explain the robot's state, the two laws of motion and the coordinate frame used for each.
- Calculate the gyroscopic term, the fan compensation and the nose-axis instability time.
- Step through the 2 ms simulation, calculate its position error and compare it with controller prediction.
- Calculate fan settling and navigation-delay phase, and distinguish random force noise from a sustained disturbance.
- Estimate braking distance, contact-induced rotation and the physical plausibility of the W10/W11 observations.
- Build a small simulator yourself.

Project reading: `ib2sim.py` (`step`, `command`, `gravity_push`, `_contact`), `fans.py` (`wrench_of`), `fanctl.py` (`wrench`, `brake`, `_predict`), `planner.py` (`profile_time`) and `fanmode.py` (`brake_to_rest`). Numerical project constants and run observations in this lesson come from the supplied module; independent teaching calculations are not new official-simulator measurements.

## 1. Start with a simple question: why does a flying robot keep moving?

Imagine pushing a shopping cart on a perfectly slippery floor. You release the handle. Does the cart suddenly stop?

No. It continues to move until another force slows it. Inside the idealised microgravity simulator, we must actively accelerate, brake and stabilise the robot. Actual airflow, contact and other perturbations still exist.

```{raw} html
<figure class="m26-figure m26-photo"><img src="../_static/images/module-2.6/photos/shopping-cart.jpg" alt="A real shopping cart at Naivas supermarket in Kenya; used as a low-friction analogy, not an actual frictionless cart." loading="lazy"><figcaption>A real shopping cart at Naivas supermarket in Kenya; used as a low-friction analogy, not an actual frictionless cart. Photo: <a href="https://commons.wikimedia.org/wiki/File:Shopping_Cart_Supermarket.jpg">Safaritravelplus</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized copy.</figcaption></figure>
```

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/coast.svg" alt="Zero command does not mean zero velocity" loading="lazy"></figure>
```

**Analogy:** a car can eventually coast to a stop because of drag and rolling resistance. A robot with negligible drag cannot depend on that. If it is moving toward a checkpoint or the goal, reducing the forward command to zero is not the same as holding its position. Apply a controlled opposite force.

> Geometry answers *where should I go?* Dynamics answers *what motion will this force create?* Control chooses the forces needed to reach and hold the target.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/module-map.svg" alt="From target to motion and back" loading="lazy"></figure>
```

## 2. Four quantities describe the mechanical state

At any instant, record these four items.

| State | Meaning | Frame | Stored numbers |
|---|---|---|---:|
| $p$ | Position (m) | World | 3 |
| $v$ | Velocity (m/s) | World | 3 |
| $q$ | Unit quaternion, body to world | Attitude mapping | 4 |
| $\omega$ | Angular velocity (rad/s) | Body | 3 |

There are 13 stored numbers, but $\|q\|=1$ supplies one constraint. That leaves 12 independent mechanical state variables: six for configuration (3 translation + 3 rotation) and six for velocities. Six degrees of freedom does **not** mean six stored numbers.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/state.svg" alt="13 stored numbers; 12 independent mechanical values" loading="lazy"></figure>
```

For example, $p=(3,0,1)$ m and $v=(0.1,0,0)$ m/s say the ball is moving along **world +X**. If the robot's camera points along world +Y, a body +X fan force points along world +Y instead. The robot can look one way and travel another way. Module 2.2's frame rules are essential here.

The full simulator also stores fan forces, held commands, time and delayed-navigation history (and disturbance/random-generator state as appropriate). Mechanical state alone is sufficient only if future force and torque inputs are known.

## 3. The two laws that move the robot

Translation is Newton's law:

$$
m\dot v = F_{world},\qquad \dot p=v.
$$

Rotation is Euler's rigid-body law in principal body axes:

$$
I\dot\omega=\tau_{body}-\omega\times(I\omega).
$$

The attitude is evolved by the quaternion kinematics:

$$
\dot q=\frac12 q\otimes[\omega_x,\omega_y,\omega_z,0].
$$

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/two-laws.svg" alt="Translation and rotation use different resistance" loading="lazy"></figure>
```

The word *Euler* appears twice: Euler's **rotational equation** is a physical law; Euler **integration** is a numerical approximation. Do not confuse them.

| Translation | Rotation |
|---|---|
| Force $F$ (N) | Torque $\tau$ (N·m) |
| Mass $m$ (kg) | Inertia matrix $I$ (kg·m²) |
| Acceleration $a$ (m/s²) | Angular acceleration $\alpha$ (rad/s²) |
| Velocity $v$ | Angular velocity $\omega$ |

## 4. From a fan command to world acceleration

Fans are mounted to the ball and move with it. Their total force and torque are assembled in body coordinates. Rotate its body force into world coordinates before adding world disturbances.

$$
F_{world}=R(q)F_{fans,body}+F_{disturb,world}+F_{gravity,world}.
$$

Torques used in Euler's equation must instead be expressed in body axes.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/frame-force.svg" alt="Same body thrust, different world direction" loading="lazy"></figure>
```

For a 90° yaw, body +X maps to world +Y. A 0.05 N fan force along body +X therefore accelerates world +Y by $0.05/3.216=0.015547$ m/s², ignoring other forces.

```{raw} html
<iframe class="m26-frame" title="Experiment — force, mass and body heading" src="../_static/interactive/module-2.6/newton-calculator.html" height="820" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 5. Newton's law: from a little force to a little movement

Suppose one combined fan wrench produces 0.05 N in a fixed world direction, starting from rest. With $m=3.216$ kg:

$$
a=\frac{0.05}{3.216}=0.0155473\ \mathrm{m/s^2}.
$$

After one second:

$$
v=at=0.0155473\ \mathrm{m/s};
\quad p-p_0=\tfrac12at^2=0.0077736\ \mathrm m.
$$

The robot moves approximately **7.77 mm**, not 5 cm. After two seconds at the same constant force, its displacement is $0.5(0.0155473)2^2=0.03109$ m. Doubling time doubles velocity but quadruples displacement.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/newton-motion.svg" alt="Constant thrust from rest: displacement grows as t²" loading="lazy"></figure>
```

## 6. Why gravity uses a different mass denominator

The supplied simulator line is:

```python
a = [(Fw[i] + self.dist_f[i]) / (MASS * mk)
     + gp[i] / MASS for i in range(3)]
```

Here `mk` is a stress-test mass multiplier and `gravity_push` represents nominal mass times an imposed gravity acceleration. Thus the last term is $m_{nom}g/m_{nom}=g$.

If `mk=1.15`, the mass becomes $3.216(1.15)=3.6984$ kg. With the same 0.05 N thrust the acceleration drops from 0.015547 to 0.013519 m/s². A gravity acceleration of 0.04353 m/s², however, stays 0.04353 m/s² under this model.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/mass-gravity.svg" alt="Mass stress affects thrust, not imposed gravity acceleration" loading="lazy"></figure>
```

This is the equivalence-principle idea: a gravitational acceleration is independent of the test mass, while a *fixed force* is not. The pulse in the simulator is an imposed effective acceleration, not a claim that the ISS suddenly has ordinary Earth gravity.

## 7. The ball has three different moments of inertia

Mass measures resistance to linear acceleration. Moment of inertia measures resistance to rotating about a particular axis. Moving the same mass farther from an axis increases its moment of inertia. Imagine holding a dumbbell close to your chest and then stretching your arms out on a swivel chair.

Int-Ball2's supplied principal moments:

| Body axis | Inertia (kg·m²) | Relative order |
|---|---:|---|
| X — camera nose | 0.0136245 | Intermediate |
| Y | 0.0139967 | Largest |
| Z | 0.0130568 | Smallest |

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/inertia-order.svg" alt="Three principal moments: the nose is intermediate" loading="lazy"></figure>
```

The largest exceeds the smallest by $(0.0139967-0.0130568)/0.0130568=7.20\%$. A spherical exterior does not guarantee spherical inertia; the internal distribution matters.

If the robot is initially not spinning and we apply 1 mN·m about X, the initial $\alpha_x=0.001/0.0136245=0.073397$ rad/s². At constant single-axis torque it takes about 6.81 s to reach 0.5 rad/s. Off-axis spin complicates the calculation.

## 8. The phantom torque: why the camera can wobble without a push

Think of an arrow fixed in the room. Stand on a rotating chair. The arrow has not moved in the room, yet its X and Y components relative to your chair change. The same distinction applies to angular momentum.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/rotating-frame.svg" alt="World arrow fixed; body components change" loading="lazy"></figure>
```

Torque-free motion conserves the **world** angular momentum vector. But the *body* frame is turning underneath it. A vector's components can change in body axes even when that vector is fixed in world axes.

```{raw} html
<figure class="m26-figure m26-photo"><img src="../_static/images/module-2.6/photos/mastif-nasa.jpg" alt="Historic NASA MASTIF multi-axis attitude training rig; the rings provide a visual analogy for rotating coordinate axes." loading="lazy"><figcaption>Historic NASA MASTIF multi-axis attitude training rig; the rings provide a visual analogy for rotating coordinate axes. Photo: <a href="https://commons.wikimedia.org/wiki/File:GPN-2000-000596_(5554020684).jpg">NASA on The Commons, GPN-2000-000596</a> · No known copyright restrictions as marked on Commons; resized copy.</figcaption></figure>
```

The real training rig in the photograph shows physically meaningful rotations around distinct axes; it is an analogy, not a measurement of Int-Ball2's gyroscopic term.

## 9. Derive the rotational equation

When both sides are expressed in the same axes, the rotating-frame derivative rule is

$$
\left(\frac{dA}{dt}\right)_{world}=\left(\frac{dA}{dt}\right)_{body}+\omega\times A.
$$

Apply it to angular momentum $L=I\omega$ in principal body axes. $I$ is constant in those axes:

$$
\tau=I\dot\omega+\omega\times I\omega.
$$

Rearrange:

$$
\boxed{\dot\omega=I^{-1}(\tau-\omega\times I\omega)}.
$$

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/gyro-derivation.svg" alt="Why the cross product appears" loading="lazy"></figure>
```

The cross product is not an extra external torque. It is the frame-coupling term. A torque-free body can have $\dot\omega\ne 0$ without violating conservation of angular momentum or rotational kinetic energy.

With $I=\mathrm{diag}(I_x,I_y,I_z)$, the cross product is

$$
\omega\times I\omega=
\begin{bmatrix}
(I_z-I_y)\omega_y\omega_z\\
(I_x-I_z)\omega_z\omega_x\\
(I_y-I_x)\omega_x\omega_y
\end{bmatrix}.
$$

For **zero applied torque**, the negatives of these terms, divided by their corresponding inertia, produce:

$$
\begin{aligned}
\dot\omega_x&=\frac{I_y-I_z}{I_x}\omega_y\omega_z,\\
\dot\omega_y&=\frac{I_z-I_x}{I_y}\omega_z\omega_x,\\
\dot\omega_z&=\frac{I_x-I_y}{I_z}\omega_x\omega_y.
\end{aligned}
$$

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/gyro-coefficients.svg" alt="Torque-free spin coupling comes from inertia differences" loading="lazy"></figure>
```

If all three moments are equal, $I\omega$ is parallel to $\omega$, so their cross product is zero. A body spinning exactly about any one principal axis also has zero cross product, even if its moments differ.

## 10. Calculate the phantom torque by hand

Use a robot spinning about its nose at 0.5 rad/s and about Z at 0.3 rad/s:

$$
\omega=(0.5,0,0.3),\quad
I\omega=(0.00681225,0,0.00391704).
$$

The only nonzero cross-product component is Y:

$$
(\omega\times I\omega)_y=(0.3)(0.00681225)-(0.5)(0.00391704)
=0.000085155\ \mathrm{N\,m}.
$$

Therefore, with no commanded torque:

$$
\dot\omega_y=-\frac{0.000085155}{0.0139967}
=-0.006084\ \mathrm{rad/s^2}.
$$

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/gyro-example.svg" alt="Two-axis spin creates a third-axis acceleration" loading="lazy"></figure>
```

The equivalent **negative** net torque contribution is −0.085155 mN·m. To cancel it the controller commands **positive** +0.085155 mN·m along Y. Relative to 0.2–1.1 mN·m typical small commands, its magnitude is about 43% to 8%. That is large enough to matter for precise pointing.

```{raw} html
<iframe class="m26-frame" title="Experiment — gyro coupling and compensation" src="../_static/interactive/module-2.6/gyro-calculator.html" height="980" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

For $\omega_y=\omega_z=0.5$ and $\omega_x=0$, the X gyro term is −0.234975 mN·m and torque-free acceleration +0.017247 rad/s². This is about 7.75% of 3.03 mN·m X authority, or 117.5% of a 0.2 mN·m command. This two-component example assumes the component limits permit it; if the total spin magnitude is capped at 0.5, the maximum product is 0.125, not 0.25.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/gyro-budget.svg" alt="Gyro torque matters for precision commands" loading="lazy"></figure>
```

## 11. Why spinning around the camera nose is unstable

A tennis racket has three principal axes (length, transverse in-plane width, and normal to its face). A carefully tossed free racket is typically stable about the minimum and maximum inertia axes, but unstable about the intermediate one. The same phenomenon is called the tennis-racket theorem or Dzhanibekov effect. The source cites Vladimir Dzhanibekov's wingnut observation in orbit in 1985.

```{raw} html
<figure class="m26-figure m26-photo"><img src="../_static/images/module-2.6/photos/tennis-racket.jpg" alt="A real tennis racket and ball; an analogue of asymmetric principal inertias." loading="lazy"><figcaption>A real tennis racket and ball; an analogue of asymmetric principal inertias. Photo: <a href="https://commons.wikimedia.org/wiki/File:Tennis_racket.jpg">Timothy Takemoto</a> · CC BY 2.0 <a href="https://creativecommons.org/licenses/by/2.0/">license</a>; reduced preview converted to JPEG.</figcaption></figure>
```

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/racket-axes.svg" alt="Why the middle inertia axis is special" loading="lazy"></figure>
```

For Int-Ball2 we already sorted the inertia values: Z < X < Y. X is the intermediate axis, meaning a small off-axis perturbation may grow while a persistent nose rotation continues. An exactly pure principal-axis spin is still an exact solution. The instability is about its response to perturbations, not spontaneous rotation from nothing.

Linearise with $\omega_x=\Omega$ nearly constant:

$$
\dot\omega_y=c_y\Omega\omega_z,\quad
\dot\omega_z=c_z\Omega\omega_y.
$$

Both $c_y$ and $c_z$ are negative, so

$$
\ddot\omega_y=c_yc_z\Omega^2\omega_y=\lambda^2\omega_y,
\qquad
\lambda=|\Omega|\sqrt{c_yc_z}.
$$

Substitute the inertia differences:

$$
\lambda=|\Omega|\sqrt{\frac{(0.0005677)(0.0003722)}{(0.0139967)(0.0130568)}}
=0.034003|\Omega|.
$$

At $\Omega=0.5$ rad/s, $\lambda=0.0170015$ s⁻¹. E-fold time $1/\lambda=58.82$ s. A small perturbation aligned with the growing mode grows by a factor of $e$ over this time, while the linear approximation holds. At 0.05 rad/s the e-fold time is about 588 s.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/instability-chart.svg" alt="Growing-mode perturbation at two nose-spin rates" loading="lazy"></figure>
```

```{raw} html
<iframe class="m26-frame" title="Experiment — torque-free intermediate-axis spin" src="../_static/interactive/module-2.6/spin-experiment.html" height="1050" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Five e-folds would multiply the small mode by about 148; the linear model cannot predict arbitrarily large growth once the off-axis spin is comparable to the nose spin. The nonlinear simulation shows momentum/energy exchange and tumbling. The supplied project threshold `RECOVER_SPIN=0.05 rad/s` is a sensible recovery gate, not a guarantee of stability by itself.

## 12. Quaternion kinematics: rotate a little at a time

At every small step, body angular velocity tells us how to rotate the current body-to-world quaternion.

$$
\Delta\theta=\|\omega\|\Delta t,\quad
q_{new}=\mathrm{normalize}(q_{old}\otimes q_{axis}(\omega,\Delta\theta)).
$$

For body spin of 0.5 rad/s and $\Delta t=0.002$ s:

$$
\Delta\theta=0.001\ \mathrm{rad}\times180/\pi=0.057296^\circ.
$$

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/quaternion-step.svg" alt="A 2 ms update turns only 0.0573° at 0.5 rad/s" loading="lazy"></figure>
```

The finite axis-angle update is exact **if the angular velocity is held constant** throughout this interval. When it changes, freezing it during the step is still an approximation. Normalising the quaternion keeps it unit-length against roundoff; it does not remove integration error. For zero spin there is no update.

The source illustrates:

```python
wn = math.sqrt(sum(x*x for x in self.w))
if wn > 1e-12:
    dq = g.q_from_axis_angle(self.w, wn * self.DT)
    self.q = g.q_normalize(g.q_mul(self.q, dq))
```

Right multiplication is essential because the increment is in the body frame (Module 2.4).

## 13. The simulator's 2 ms heartbeat

A simulation approximates motion in time increments. The controller sends new commands at about 50 Hz (20 ms). The simulator integrates 500 times a second (2 ms). That is ten physics substeps per nominal control cycle. Contact is checked every fifth substep (100 Hz); navigation may be 100 ms old.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/heartbeat.svg" alt="Ten physics updates per 20 ms command interval" loading="lazy"></figure>
```

Think of animation frames. A large time step makes each update quickly, but the numerical approximation can be inaccurate. Smaller steps cost more CPU and usually improve accuracy. At 220 simulated seconds, 500 × 220 = 110,000 physics steps. The source reports a 0.15 s navigation history window, about 75 records plus any boundary records.

At 0.1 m/s relative normal motion, a 10 ms gap between contact checks corresponds to 1 mm of travel; this is conditional on that velocity and does not bound penetration in every collision.

## 14. Explicit versus semi-implicit Euler

Let $a$ be constant for one step and let $p_n,v_n$ be current state. Two methods give the same velocity:

$$v_{n+1}=v_n+a\Delta t.$$

But position differs:

| Method | Position |
|---|---|
| Explicit Euler | $p_{n+1}=p_n+v_n\Delta t$ |
| Semi-implicit Euler | $p_{n+1}=p_n+v_{n+1}\Delta t$ |
| Exact for constant acceleration | $p_{n+1}=p_n+v_n\Delta t+\frac12a\Delta t^2$ |

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/euler-one-step.svg" alt="One 0.1 s step from rest: a = 0.05 m/s²" loading="lazy"></figure>
```

Try $v_n=0$, $a=0.05$ m/s², $\Delta t=0.1$ s. The new velocity is 0.005 m/s. Explicit position increments by 0; semi-implicit by 0.0005 m; exact by 0.00025 m. Semi-implicit has advanced twice the exact amount **during this first step**, not indefinitely.

## 15. Calculate the integration error

For constant $a$, start from rest and take $N=t/\Delta t$ full steps. The velocities are $a\Delta t,2a\Delta t,\ldots,Na\Delta t$.

$$
p_{semi}-p_0=a\Delta t^2\frac{N(N+1)}2,\quad
p_{explicit}-p_0=a\Delta t^2\frac{N(N-1)}2.
$$

Exact position is $\frac12aN^2\Delta t^2$. Subtract:

$$
\epsilon_{semi}=+\tfrac12a\Delta t\,t,\qquad
\epsilon_{explicit}=-\tfrac12a\Delta t\,t.
$$

Here positive means along positive acceleration; for negative acceleration the signs reverse as signed displacements. The formulas are for constant acceleration, exact uniform steps, no lag, collision or disturbance.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/euler-chart.svg" alt="Ten coarse steps: position compared with exact solution" loading="lazy"></figure>
```

At $a=0.056$, $t=20$, $\Delta t=0.002$, the semi-implicit error is $0.5(0.056)(0.002)(20)=0.00112$ m = **1.12 mm**. At 0.1 s it is 56 mm, more than half the 10 cm Lv3 distance radius.

```{raw} html
<iframe class="m26-frame" title="Experiment — compare three position updates" src="../_static/interactive/module-2.6/integration-calculator.html" height="820" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The 2 ms step is justified by this accuracy estimate. The attitude natural-frequency scale $\omega_n=2.5$ rad/s corresponds to a period scale $2\pi/2.5=2.51$ s, about 1,257 steps. That is reassuring, not a proof that every coupled feedback/contact trajectory is stable. Numerical convergence should be tested by reducing the step.

## 16. Why the predictor uses a different integration rule

The simulator code updates velocity first then position:

```python
self.v = [self.v[i] + a[i] * self.DT for i in range(3)]
self.p = [self.p[i] + self.v[i] * self.DT for i in range(3)]
```

The controller's `_predict` reportedly uses

```python
p = [p[k] + v[k]*dt + 0.5*a_w[k]*dt*dt for k in range(3)]
```

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/predictor-comparison.svg" alt="Two numerical methods, one underlying physics" loading="lazy"></figure>
```

A predictor taking around five 20 ms substeps can afford the constant-acceleration term instead of carrying the simple half-step bias. Exact Taylor is exact only for constant acceleration over that substep; world force and attitude can change. It does not make the prediction perfect.

## 17. Fan lag: a command is not immediately a force

A fan is commanded to increase force from zero to 0.03 N. It does not instantly achieve 0.03 N. Like water temperature approaching a new setting, it closes a fraction of the remaining gap.

$$
\dot f=\frac{f_c-f}{\tau_f},\qquad \tau_f=0.01\ \mathrm s.
$$

For constant command $f_c$, solve by separation:

$$
f(t)=f_c+(f(0)-f_c)e^{-t/\tau_f}.
$$

Thus over one held-command step:

$$
f_{n+1}=f_n+k(f_c-f_n),\qquad
k=1-e^{-\Delta t/\tau_f}=1-e^{-0.2}=0.181269.
$$

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/fan-lag.svg" alt="Fan response to a 30 mN command (τ = 10 ms)" loading="lazy"></figure>
```

At step 1: $f_1=0+0.181269(0.03)=0.005438$ N. At step 2, the gap is smaller, $0.024562$ N, and $f_2=0.005438+0.181269(0.024562)=0.009890$ N.

| Time | Fraction of step reached | Force for 0.03 N target |
|---:|---:|---:|
| 2 ms | 18.13% | 5.44 mN |
| 4 ms | 32.97% | 9.89 mN |
| 6 ms | 45.12% | 13.54 mN |
| 10 ms | 63.21% | 18.96 mN |
| 20 ms | 86.47% | 25.94 mN |
| 30 ms | 95.02% | 28.51 mN |
| 50 ms | 99.33% | 29.80 mN |

```{raw} html
<iframe class="m26-frame" title="Experiment — exact first-order fan step response" src="../_static/interactive/module-2.6/lag-calculator.html" height="820" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The exact first-order update has a multiplier $e^{-\Delta t/\tau_f}$ between zero and one for positive step/time constant, so this isolated held-input filter converges monotonically. It does not prove overall closed-loop stability.

## 18. Which delay is more important?

Compare the fan's first-order lag with navigation latency. Frequency-domain phase lag magnitudes at angular frequency $\Omega$ are

$$
\phi_{fan}=\arctan(\Omega\tau_f),
\quad \phi_{nav}=\Omega T_d.
$$

At 2.5 rad/s, the fan lag is $\arctan(0.025)=1.432^\circ$ and the 100 ms delay is $0.25$ rad = **14.324°**.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/delay-compare.svg" alt="At 2.5 rad/s, navigation lag has 10× the phase cost" loading="lazy"></figure>
```

```{raw} html
<iframe class="m26-frame" title="Experiment — phase cost of lag and delay" src="../_static/interactive/module-2.6/phase-calculator.html" height="820" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The navigation delay is about ten times the phase cost at this frequency. The filtering and sensing delays are distinct mechanisms. A 100 ms old observation at 0.25 m/s is also 2.5 cm behind a robot maintaining its velocity (Module 1.3). Prediction corrects the estimate subject to model error; it does not remove physical time delay.

## 19. Random fan noise versus a coherent shove

Imagine tiny random taps from eight people versus one person pushing steadily in one direction. The random taps partly cancel. A sustained push builds momentum continuously.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/noise-pulse.svg" alt="Random taps versus a sustained push" loading="lazy"></figure>
```

The supplied simulator draws independent zero-mean Gaussian force fluctuations per fan per physics step, approximately with standard deviation $0.2 f$. The actual code clips negative force. At $f=0.03$ N, $\sigma_f=0.006$ N. With eight independent fluctuations and unit force directions, the vector RMS is $\sqrt8\sigma_f=0.01697$ N. An individual axis has at most this RMS depending on fan geometry. The clipping's bias is very small for this positive 5σ mean, but not generally zero.

The velocity increment is $\Delta v_i=F_i\Delta t/m$. Over $N=T/\Delta t$ independent steps, variances add:

$$
\sigma_v(T)=\frac{\sigma_F}{m}\Delta t\sqrt N
=\frac{\sqrt8(0.006)}{3.216}\sqrt{0.002\,(3)}
=0.00040875\ \mathrm{m/s}.
$$

That is **0.409 mm/s RMS** over three seconds under the independent-noise model.

A coherent 0.14 N force for the same time:

$$
\Delta v=\frac{FT}{m}=\frac{0.14(3)}{3.216}=0.130597\ \mathrm{m/s}
=130.597\ \mathrm{mm/s}.
$$

Ratio = 319.5. It is not a guarantee that all fan noise is harmless: correlated noise, slow bias, torque fluctuations and the actual controller/geometry matter. The conclusion is specific to this model and timescale. A sustained 7 mN force for three seconds would already yield 6.53 mm/s drift if unopposed.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/impulse-compare.svg" alt="Three seconds: coherent pulse dominates velocity change" loading="lazy"></figure>
```

```{raw} html
<iframe class="m26-frame" title="Experiment — random walk versus coherent impulse" src="../_static/interactive/module-2.6/noise-calculator.html" height="820" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The team reports using gravity-pulse replay (`web_gravity.json`). Coherence time, not just instantaneous force amplitude, determines accumulated impulse. A smaller simulation step reduces the RMS of this particular per-step noise model; physical noise may require a different sampling model.

## 20. Braking: the price of moving fast

Imagine a car that sees a hazard. Reaction distance is velocity × reaction time; braking distance is how far it travels after applying brakes. The ball's braking is limited by fan thrust. If it is already moving at speed $v$, cannot teleport to zero, and can generate a constant opposite acceleration of magnitude $a$, then

$$
0=v-at_{stop}\Longrightarrow t_{stop}=\frac{v}{a},
$$

$$
0=v^2-2ad_{stop}\Longrightarrow d_{stop}=\frac{v^2}{2a}.
$$

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/braking-path.svg" alt="Braking requires both time and distance" loading="lazy"></figure>
```

A twofold speed increases time to stop twice and distance four times. Delayed braking, changing attitude/authority, simultaneous torque allocation and disturbance can change the real result.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/braking-curve.svg" alt="Stopping distance grows with speed squared" loading="lazy"></figure>
```

## 21. Different directions, different braking distances

The source reports `LOAD_MAX=0.95` for braking rather than the planning load 0.80. Ignoring continuing disturbance and torque demand, approximate

$$a_{brake}=0.95F_{max}(u)/3.216.$$

| Braking direction | $F_{max}$ (N) | $a$ (m/s²) | Stop from 0.25 m/s (s) | Distance (m) |
|---|---:|---:|---:|---:|
| Nose ±X | 0.181 | 0.053467 | 4.676 | 0.5845 |
| ±Z | 0.122 | 0.036039 | 6.937 | 0.8671 |
| ±Y | 0.0996 | 0.029422 | 8.497 | 1.0621 |
| Weakest | 0.071 | 0.020973 | 11.920 | 1.4900 |

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/braking-bars.svg" alt="Stop distance from 0.25 m/s, by force direction" loading="lazy"></figure>
```

Notice that the nose direction needs 58 cm but the weak direction needs 149 cm from the same speed. Direction matters because the eight fans do not create the same maximum usable force in every direction (next module).

Momentum at 0.25 m/s is $mv=0.804$ kg·m/s. Stopping in one second needs an average force of 0.804 N; about 4.44 times the nominal best 0.181 N, or 4.68 times the 95% best braking force. Impossible under that idealised fan-only limit.

```{raw} html
<iframe class="m26-frame" title="Experiment — braking and the W11 return" src="../_static/interactive/module-2.6/brake-calculator.html" height="1000" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 22. W11 case study — why 21 seconds went missing

This incident happened on the **final goal leg**, not during an ordinary checkpoint reporting hold. The supplied report says Very hard overran its plan by 21 s, with no abort or recovery hand-back. A roughly three-second sideways pulse hit near 0.17 m/s. The ball then needed to brake and return toward the path.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/w11-path.svg" alt="W11: the disturbance creates a braking excursion" loading="lazy"></figure>
```

Using the weakest-direction acceleration from the table:

$$
t_{stop}=0.17/0.0209733=8.11\ \mathrm s,\quad
d_{stop}=0.17^2/(2\cdot0.0209733)=0.689\ \mathrm m.
$$

This explains the source's reported roughly 0.7 m excursion. With a return allocation of 40% in the same weak direction, $a_{ret}=0.4(0.071)/3.216=0.008831$ m/s². A simplified return from rest **without a final stop** would take $\sqrt{2d/a_{ret}}=12.49$ s, ending with about 0.110 m/s speed. Brake plus that time is 20.60 s, close to the observed 21 s.

But a symmetric rest-to-rest return under the same acceleration magnitude takes $2\sqrt{d/a_{ret}}=17.67$ s, bringing the sequential total to 25.77 s. Actual translation, attitude, path projection, remaining plan and concurrent travel may differ. The 21 s is an observed excess, not an exactly derived universal minimum. The model demonstrates the right scale and why tuning cannot magically erase momentum.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/w11-time.svg" alt="21 s observed excess: idealised timing comparison" loading="lazy"></figure>
```

The report's attempted fixes:

| Reported experiment | Reported outcome | Takeaway |
|---|---|---|
| 25% torque share | Identical | Torque cap reportedly did not bind on this leg |
| Pause turn clock in recovery | Identical | Does not change the available opposite force |
| Replan once at rest >0.25 m off path | −0.01 pt | Replanning does not remove prior momentum |
| Reduce top speed to 0.15 m/s | −2.4 pt | Slows every leg |
| Reduce top speed to 0.12 m/s | −4.8 pt; 200/200 perfect reported | Less excursion, worse reported score |

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/speed-tradeoff.svg" alt="Reported score loss from globally lowering cruise speed" loading="lazy"></figure>
```

If the trajectory is already braking at the achievable force cap, the physics sets its conditional stopping time and distance. Improving mission-wide travel may still be possible by choosing earlier braking, different orientation or safer routes; the measured experiment is evidence about those tested changes, not proof of global optimality.

## 23. A wall graze turns translation into spin

The simulator's contact model pushes out penetration, removes inward normal velocity (perfectly inelastic normal contact), applies friction limited by the normal impulse and injects angular momentum. Unlike normal fan commands, contact is an impulsive force.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/contact-diagram.svg" alt="A wall graze creates normal and tangential impulses" loading="lazy"></figure>
```

For a spherical contact with radial normal, scalar effective rotational inertia $I_{eff}$ for the slip rotation axis, and radius $r$, use

$$
J_n=m|v_n|,\qquad
m_{eff}=\frac{1}{1/m+r^2/I_{eff}},
$$

$$
J_t=\min(\mu J_n,m_{eff}|v_{slip}|),\qquad
\Delta\omega=I^{-1}(r\times J_t).
$$

Here $J_t$ in the last vector expression denotes the tangential impulse vector opposing slip. For an anisotropic body, effective mass in a specified tangent direction depends on the inertia tensor and contact orientation; the scalar approximation uses an appropriate effective inertia.

## 24. Worked collision calculation

Use $r=0.1$ m, $I_{eff}=0.013559$ kg·m² (approximate scalar), $m=3.216$ kg, $\mu=0.5$, normal approach speed 0.02 m/s, contact slip 0.10 m/s, initially no other spin contribution.

1. Normal impulse: $3.216(0.02)=0.06432$ N·s.
2. Maximum friction impulse: $0.5(0.06432)=0.03216$ N·s.
3. Effective mass: $1/(1/3.216+0.1^2/0.013559)\approx0.9539$ kg.
4. Impulse needed to stop slip: $0.9539(0.10)=0.09539$ N·s. The cap is smaller, so friction limits the impulse.
5. Angular impulse: $rJ_t=0.003216$ N·m·s.
6. Spin increment: $0.003216/0.013559=0.23719$ rad/s, or **13.59°/s**.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/contact-budget.svg" alt="Tangential impulse is limited by friction" loading="lazy"></figure>
```

```{raw} html
<iframe class="m26-frame" title="Experiment — scalar spherical contact model" src="../_static/interactive/module-2.6/contact-calculator.html" height="820" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Even a 2 cm/s inward graze can produce substantial rotation. To create 0.75 rad/s with the same scalar approximation, required tangential impulse is $I_{eff}(0.75)/r=0.10169$ N·s. The minimum normal approach for that friction cap is $0.10169/(0.5m)=0.06324$ m/s, and slip must be at least $0.10169/m_{eff}=0.1066$ m/s. These are model requirements, not direct measurements of the event.

## 25. W10 case study — use torque as a plausibility test

Suppose a robot goes from approximately zero spin to 0.75 rad/s around X within about 0.5 s. Ignoring coupling for this simple single-axis estimate,

$$
\bar\tau_x=I_x\frac{\Delta\omega_x}{\Delta t}
=0.0136245\frac{0.75}{0.5}=0.0204368\ \mathrm{N\,m}.
$$

That is **20.44 mN·m**. At the stated 3.03 mN·m X capacity, stopping or creating that change under constant single-axis torque takes at least 3.37 s. The source reports another maximum of 8.19 mN·m and logged commands of 0.2–1.1 mN·m. An airflow force of at most 0.027 N with 0.1 m perpendicular lever arm supplies at most 2.7 mN·m.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/forensic-torque.svg" alt="W10: torque needed greatly exceeds reported fan commands" loading="lazy"></figure>
```

The supplied W10 observations (controller silence, limits and command logs) plus the contact calculation support collision as the likely cause. They do not uniquely prove the contact event from the angular rate alone: the initial angular momentum direction, duration, full torque envelope, gyro contribution, other disturbances and log timing must be checked.

A 0.13 N force held for 3 s at nominal mass produces 0.1213 m/s if unopposed. It could make the required slip/approach plausible, but force direction, braking and geometry determine the actual contact speeds.

## 26. Reading the simulator like a story

Every 2 ms, the source's `ib2sim.step` conceptually runs:

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/sim-pipeline.svg" alt="Physics loop: held input → new mechanical state" loading="lazy"></figure>
```

```python
k = 1.0 - math.exp(-self.DT / 0.01)
# 1. Filter each of eight fan commands.
for i in range(8):
    self.fan[i] += k * (self.cmd_f[i] - self.fan[i])
# 2. Noise and fan scale; convert to a body wrench.
ff = [fan_k * max(0.0, f + gauss(0, 0.2*f)) for f in self.fan]
Fb, Tb = fans.wrench_of(ff)
# 3. Forces to world; torques stay body.
Fw = g.q_rotate(self.q, Fb)
gp = self.gravity_push(self.t)
a = [(Fw[i] + dist_f[i])/(MASS*mk) + gp[i]/MASS
     for i in range(3)]
# 4. Calculate gyro and angular acceleration.
Iw = [INERTIA[i]*self.w[i] for i in range(3)]
gyro = g.v_cross(self.w, Iw)
wd = [(Tb[i]+dist_t[i]-mk*gyro[i])/(INERTIA[i]*mk)
      for i in range(3)]
# 5. Integrate velocity, position and spin.
self.v = [self.v[i] + a[i]*self.DT for i in range(3)]
self.p = [self.p[i] + self.v[i]*self.DT for i in range(3)]
self.w = [self.w[i] + wd[i]*self.DT for i in range(3)]
# 6. Update quaternion using the body spin.
wn = math.sqrt(sum(x*x for x in self.w))
if wn > 1e-12:
    dq = g.q_from_axis_angle(self.w, wn*self.DT)
    self.q = g.q_normalize(g.q_mul(self.q, dq))
# 7. Contact every fifth physics step; save navigation history.
if self._k % 5 == 0:
    self._contact()
# Append history and advance simulation time (omitted here).
```

This is an annotated reconstruction of the supplied excerpts, not the full production function. When all inertias are scaled by `mk`, both $I\dot\omega$ and $\omega\times I\omega$ scale by it, explaining the `mk*gyro` term.

The source reports `command()` holds the last command between controller updates at 50 Hz. A stale nonzero command can continue adding force; end with a zero commanded wrench and verify residual velocity and fan settling. Zero wrench alone does not stop a moving robot.

## 27. The controller deliberately cancels the gyro term

The controller wants angular acceleration $\alpha_{cmd}$. Solve Euler's equation for torque:

$$
\tau_{cmd}=I\alpha_{cmd}+\omega\times I\omega.
$$

The `fanctl.wrench` excerpt:

```python
Iw = [INERTIA[k]*w[k] for k in range(3)]
gyro = g.v_cross(w, Iw)
T = [INERTIA[k]*al_cmd[k] + gyro[k] for k in range(3)]
# After allocating/limiting, estimate achieved angular acceleration.
al_real = [(T[k] - gyro[k]) / INERTIA[k] for k in range(3)]
```

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/gyro-cancel.svg" alt="Feedforward torque cancels the body coupling" loading="lazy"></figure>
```

In section 10, commanding +0.085155 mN·m on Y cancels the negative effective gyro contribution. With a desired +0.01 rad/s² Y acceleration, add $0.0139967(0.01)=0.139967$ mN·m, for +0.225122 mN·m total. Substituting gives the desired acceleration under the nominal model. Clipping, allocation and parameter error can prevent achievement.

For braking, the source describes damping references:

```python
a_cmd  = [-self.kd * v[k] for k in range(3)]
al_cmd = [-self.kda * w[k] for k in range(3)]
T = [INERTIA[k]*al_cmd[k] + gyro[k] for k in range(3)]
```

This seeks to slow both linear and angular motion. The opposite force is bounded by allocation, and if damping command decreases with velocity the robot approaches rest rather than following a constant maximum-brake trajectory every instant.

## 28. Feedforward and feedback under stress

Feedforward asks: which acceleration should the reference trajectory need? Feedback asks: how far is actual motion from the reference?

Under the reported `--mass=1.15 --fanscale=0.85` case, with identical nominal force commands,

$$
\frac{a_{actual}}{a_{nominal}}=\frac{0.85}{1.15}=0.73913.
$$

So thrust acceleration is about 26.1% below nominal. If the requested feedforward acceleration were 0.0341 m/s², the shortfall would be 0.00890 m/s². A nominal proportional corrective gain of 1.44 s⁻² gives $0.00890/1.44=0.00618$ m or ~6 mm **if that gain represents achieved acceleration**. If the same 0.739 scale also reduces the feedback acceleration, the simplified steady-state error would instead be $0.00890/(0.73913\cdot1.44)=0.00836$ m. Actual PD behavior varies with saturation, reference changes, disturbance and gains.

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/feedback.svg" alt="Feedforward buys speed; feedback corrects tracking error" loading="lazy"></figure>
```

The source reports S7 took 219 s instead of 151 s while keeping 8/8 Lv3, goal True, zero aborts. This is source-reported evidence under that stress case, not a general guarantee.

## 29. Practical labs — apply what you learned

### Lab A (required) — Integrate by hand

Use $F=0.05$ N, $m=3.216$ kg, $\Delta t=0.1$ s, 10 steps, from rest. Calculate each velocity, semi-implicit position, explicit position, and the exact constant-acceleration position. Verify the ±0.777 mm error; then repeat the 20 s, 2 ms calculation.

```{raw} html
<iframe class="m26-frame" title="Lab A — ten-step integration" src="../_static/interactive/module-2.6/lab-a.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B (required) — Calculate the gyro term

Calculate the three inertia-difference coefficients. Compute $I\omega$, cross product and acceleration for $(0.5,0,0.3)$. Try equal inertia and pure X spin. Compare the two-axis 0.5/0.5 example with X capacity and a 0.2 mN·m command. Sort the inertias and estimate the e-fold time.

```{raw} html
<iframe class="m26-frame" title="Lab B — gyro and instability" src="../_static/interactive/module-2.6/lab-b.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C (required) — Lag and delay

Derive the exponential coefficient, fill the step-response table, then calculate the phase lag at 2.5 rad/s for 10 ms fan lag and 100 ms nav latency.

```{raw} html
<iframe class="m26-frame" title="Lab C — lag and delay" src="../_static/interactive/module-2.6/lab-c.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D (required) — Braking and W11

Build the four-direction table for 0.25 m/s. Reproduce the weak-direction 0.17 m/s stop. Compare a no-final-stop return with a rest-to-rest return and explain the observed score trade-off. Distinguish a model lower bound from the 21 s observed excess.

```{raw} html
<iframe class="m26-frame" title="Lab D — braking" src="../_static/interactive/module-2.6/lab-d.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E (Python) — Noise versus pulse

Run the included `tools/dynamics_labs.py` with Python 3. It performs a seeded 200-trial independent Gaussian model (eight scalar channels aligned for the teaching RMS example, clipped at zero after adding the nominal 0.03 N). Compare the RMS of force **fluctuations** to a steady 0.14 N pulse over 3 s. It is not the actual fan geometry or flight simulator.

```{raw} html
<iframe class="m26-frame" title="Lab E — noise vs pulse" src="../_static/interactive/module-2.6/lab-e.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F (build) — Your own dynamics core

1. Build a 1-D simulator with position, velocity, constant force and 2 ms semi-implicit Euler. Test against the exact formula.
2. Add held-command fan lag; measure response at 1 and 3 time constants.
3. Extend the rotation state with torque-free Euler rigid-body equations, spin $(0.5,0,0.01)$ rad/s. Simulate hundreds of seconds, plot each body-rate component, monitor energy and angular-momentum magnitude. Compare $\Delta t$ values; a more accurate integrator (RK4) is included to isolate the physical instability from integration drift.

```{raw} html
<iframe class="m26-frame" title="Lab F — own dynamics" src="../_static/interactive/module-2.6/lab-f.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Use the included independent Python implementation as a worked starting point. Its numerical results are not official simulator flight validation.

## 30. Checkpoint quiz

Try all ten questions without opening the solutions first.

```{raw} html
<iframe class="m26-frame" title="Checkpoint quiz — ten questions" src="../_static/interactive/module-2.6/checkpoint-quiz.html" height="1000" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 31. Quick reference and running glossary

| Quantity | Reference value |
|---|---:|
| Mass | 3.216 kg |
| Torque-free Y acceleration, example spin | −0.006084 rad/s² |
| Canceling Y torque | +0.085155 mN·m |
| X gyro example, two 0.5 rate components | 0.234975 mN·m magnitude |
| Intermediate-axis e-fold at 0.5 rad/s | 58.82 s |
| 2 ms quaternion increment at 0.5 rad/s | 0.05730° |
| 20 s constant-acceleration Euler lead | 1.12 mm |
| Lag coefficient | 0.181269 |
| Fan phase vs nav phase | 1.432° vs 14.324° |
| Independent-noise RMS vs 3 s pulse | 0.409 vs 130.597 mm/s |
| W11 weak direction stop | 8.11 s / 0.689 m |
| W10 single-axis torque estimate | 20.44 mN·m |
| Model graze spin increment | 0.237 rad/s |

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/formula-map.svg" alt="Six equations to remember" loading="lazy"></figure>
```

| Term | Plain English |
|---|---|
| Mechanical state / 6-DOF | Position and orientation plus their velocities |
| Moment of inertia | Resistance to angular acceleration about an axis |
| Gyroscopic coupling | Cross-product correction in rotating body axes |
| Intermediate-axis instability | Small perturbation grows near a spin around the middle inertia |
| Semi-implicit Euler | Velocity first, then position using new velocity |
| First-order lag | Close a fixed fraction of the command gap per time step |
| Coherence time | How long a force fluctuation persists in a similar direction |
| Random walk | Independent changes combine in RMS like the square root of step count |
| Impulse | Force integrated over time (N·s) |
| Effective contact mass | Resistance to contact-point motion including rotational give |
| Feedforward / feedback | Predicted input / corrective input based on measured error |
| Equivalence principle | Gravitational acceleration independent of test mass in this model |

## 32. Next module — allocation and saturation

A desired force and torque are six numbers. The robot has eight nonnegative fan commands. How do we convert one into the other while respecting fan limits?

```{raw} html
<figure class="m26-figure"><img src="../_static/images/module-2.6/next-module.svg" alt="Next: which eight fan forces deliver this wrench?" loading="lazy"></figure>
```

The supplied teaser says the allocator subtracts the smallest fan force from all eight values. Under which null-space condition can it change all the commands while leaving the wrench unchanged? And what happens when the fan manager turns off four fans during saturation?

That is **Module 2.7 — The fan system: allocation, saturation and the force envelope.**
