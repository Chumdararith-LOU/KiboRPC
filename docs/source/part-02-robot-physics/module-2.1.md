# Module 2.1 — Int-Ball2 Hardware and Life in Microgravity

*Understanding the robot before we try to control it.*

In the previous modules, we learned how the Kibo Robot Programming Challenge works, how the judge measures a successful mission, and how we should use evidence to improve a robot's software.

Now we will take a step back from the software.

Imagine that you have been asked to drive a vehicle for the first time. Before you plan the fastest route, you need to know how quickly the vehicle accelerates, how quickly it stops, how it turns, and how much space it needs.

Exactly the same principle applies to Int-Ball2.

```{raw} html
<figure class="m21-figure m21-photo"><img src="../_static/images/module-2.1/photos/int-ball2-nasa-2024.jpg" alt="Int-Ball2 inside the Kibo laboratory aboard the ISS, photographed February 27, 2024." loading="lazy"><figcaption>Int-Ball2 inside the Kibo laboratory aboard the ISS, photographed February 27, 2024. Photo: <a href="https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg">NASA Johnson Space Center</a> · Public domain (NASA).</figcaption></figure>
```

By the end of this lesson, you should be able to look at the numbers in `fans.py`, `ib2sim.py`, `fanctl.py` and `station.py` and understand what they mean physically, rather than memorizing constants.

**Prerequisites:** Modules 1.1–1.3.  
**Recommended study time:** 90–120 minutes, including the experiments.  
**Important distinction:** The photographs show the real Int-Ball2. The mass, collision radius, thrust limits, inertia values and experiments below refer to the competition model described in our source module. They should not be treated as independently verified specifications of the flight hardware.

## 1. The robot we are actually controlling

Int-Ball2 is a free-flying camera assistant aboard Japan's Kibo laboratory on the International Space Station (ISS). Instead of an astronaut having to hold a camera, the robot can move through the cabin and observe activities.

```{raw} html
<figure class="m21-figure m21-photo"><img src="../_static/images/module-2.1/photos/onishi-int-ball2-2025.jpg" alt="Astronaut Takuya Onishi monitors the actual Int-Ball2 aboard the ISS, March 26, 2025." loading="lazy"><figcaption>Astronaut Takuya Onishi monitors the actual Int-Ball2 aboard the ISS, March 26, 2025. Photo: <a href="https://commons.wikimedia.org/wiki/File:Astronaut_Takuya_Onishi_monitors_the_Japanese_Experiment_Module_Internal_Ball_Camera_2_(iss072e859359).jpg">NASA Johnson Space Center</a> · Public domain (NASA).</figcaption></figure>
```

Our competition model represents it as a roughly spherical robot:

| Property | Model value | What it means |
|---|---:|---|
| Mass | 3.216 kg | How much the body resists being accelerated |
| Radius | 0.100 m | Distance from centre to collision surface |
| Diameter | 0.200 m | About 20 cm from one side to the other |
| Fans | 8 | Small actuators which push and turn the robot |
| Maximum force of each fan | 0.06 N | A very small individual push |
| Camera direction | Body +X | The direction the robot is facing |
| Navigation | Visual localization | Estimated position, orientation and motion |

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/robot-hardware.svg" alt="Model sphere, mass, radius, eight fans, and camera +X." loading="lazy"></figure>
```

Think of a melon approximately 20 cm across and a full three-litre bottle of water. The melon helps you imagine the size; the bottle helps you imagine the mass. These are two separate comparisons, not a claim that an ordinary melon weighs 3.216 kg.

The robot does not have wheels pressing against a floor. Its fans push against the surrounding cabin air. The physical system therefore has to control both **translation** (moving the centre of the robot) and **rotation** (changing where it faces).

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/translation-rotation.svg" alt="Translation moves the centre; rotation changes the camera heading." loading="lazy"></figure>
```

## 2. Why does it float if it still weighs 3.216 kg?

Here is the first common misunderstanding: mass and weight are not the same thing.

- **Mass** tells us how difficult it is to change the motion of an object.
- **Weight** is the gravitational force on an object in a particular gravitational field.

On Earth, using $g=9.81\ \text{m/s}^2$:

$$
W=mg=3.216\times9.81=31.55\ \text{N}
$$

Inside the orbiting ISS, the station and robot are falling together around Earth. Because they share that orbital free fall, there is very little apparent weight. Earth gravity has not disappeared. The robot still has mass, and it still resists changes in motion.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/mass-weight.svg" alt="The same 3.216 kg mass on Earth and during orbital free fall." loading="lazy"></figure>
```

Imagine holding a bowling ball while standing on Earth. Your arms must continuously support its weight. Imagine that same ball floating beside you in an ideal free-falling laboratory. You no longer need to hold it up, but if you try to push the ball away quickly, you still need force.

The practical conclusion is that Int-Ball2 does not need to behave like a drone that spends most of its thrust fighting its weight. Its fans instead produce changes in translational and rotational motion.

## 3. The air-hockey analogy: why stopping is so difficult

Imagine playing air hockey.

```{raw} html
<figure class="m21-figure m21-photo"><img src="../_static/images/module-2.1/photos/air-hockey-puck.jpg" alt="Real air-hockey table with an air-hockey puck and paddles." loading="lazy"><figcaption>Real air-hockey table with an air-hockey puck and paddles. Photo: <a href="https://commons.wikimedia.org/wiki/File:Air_hockey_table_with_puck_and_paddles.jpg">N734LQ</a> · Author-released public domain.</figcaption></figure>
```

The air cushion dramatically reduces friction between the puck and the table. If you push the puck and stop touching it, it continues sliding. Real air hockey still has drag, impacts and friction; for the analogy, imagine an ideal frictionless table.

Newton's first law says that if the net force is zero, velocity remains constant:

$$
F_{net}=0\quad\Longrightarrow\quad a=0\quad\Longrightarrow\quad v=\text{constant}
$$

This is not the same as being stationary. Zero acceleration can mean moving continuously at 0.25 m/s.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/coast-brake.svg" alt="Constant coasting velocity versus slowing under opposing thrust." loading="lazy"></figure>
```

Compare a shopping cart and our robot:

| Shopping cart on Earth | Free-flying robot (ideal case) |
|---|---|
| You stop pushing | You stop applying thrust |
| Rolling resistance slows the cart | No automatic friction brake |
| It eventually stops | It keeps the velocity it already has |
| The floor helps constrain motion | The controller must actively change velocity |

Cabin airflow and physical contact can still change the robot's velocity. The ideal law is our starting point, not a claim that the actual environment has no forces.

**The important idea:** turning the fans off is not a command to stop. It is a command to stop applying fan force. To stop moving, the robot must apply a force in the opposite direction.

## 4. What does 0.06 N actually feel like?

A newton is a unit of force, not mass or speed.

On Earth, an object of mass $m$ has weight $mg$. To find a familiar weight equivalent for one fan:

$$
m_{equiv}=\frac{0.06}{9.81}=0.006116\ \text{kg}\approx6.1\ \text{g}
$$

So the maximum force of one fan is roughly the Earth weight of six grams.

Eight fans have an installed scalar thrust of:

$$
8\times0.06=0.48\ \text{N}
$$

This is equivalent to the Earth weight of about $0.48/9.81=0.0489$ kg, or 49 g. But this does **not** mean their usable net push is 0.48 N.

The strongest usable push in the model is about 0.181 N, equivalent to the Earth weight of only 18.5 g.

```{raw} html
<div class="hb-card"><div class="hb-title">How small are the fan forces?</div><div class="m12-barlabel"><span>One fan</span><b>0.06 N (6.1 g)</b></div><div class="m12-track"><div style="background:#2563eb;width:12.50%"></div></div><div class="m12-barlabel"><span>Best net push</span><b>0.181 N (18.5 g)</b></div><div class="m12-track"><div style="background:#16a34a;width:37.71%"></div></div><div class="m12-barlabel"><span>8 fans (scalar sum)</span><b>0.48 N (48.9 g)</b></div><div class="m12-track"><div style="background:#d97706;width:100.00%"></div></div><p class="hb-caption">Earth-weight equivalents shown in parentheses.</p></div>
```

These comparisons tell us how small the force is compared with the robot's 3.216 kg mass. In microgravity this is enough to move the robot, but not enough to change its speed instantly.

## 5. A round robot can have a strong side and a weak side

Look at the model of a sphere. Would you expect it to accelerate equally in every direction?

Geometrically, the collision sphere looks the same in every direction. Mechanically, the eight fans are not arranged to produce identical net force in every direction.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/fan-geometry.svg" alt="Schematic eight fan positions and three fixed diagonal direction components." loading="lazy"></figure>
```

Each fan has a fixed diagonal direction with component magnitudes:

$$
(a,b,c)=(0.754180198,\ 0.414799109,\ 0.509071634)
$$

The signs vary between the eight fan directions. Their positions occupy corners of a box with coordinate magnitudes 0.045 m, 0.070 m and 0.0555 m. A fan's position and direction are different concepts.

Think of a swimmer. A strong forward stroke may move them faster than an awkward sideways stroke. The same muscles are being used, but their effectiveness depends on the direction.

For Int-Ball2, the camera/nose axis is body +X. The forward/backward X capacity is the strongest of the three principal translational axes in this model.

This property is called **anisotropy**: the capability depends on direction.

## 6. Understanding vectors before we add the fans

Imagine a person pulling a box with a rope at an angle. Part of the pull moves the box horizontally and part of it pulls upward.

A fan behaves similarly. Its force is along its fixed direction, so only a fraction contributes to a particular coordinate axis.

For a fan at maximum thrust with direction $(a,b,c)$:

$$
\vec F=0.06(a,b,c)
$$

Calculate its components:

$$
F_x=0.06\times0.754180198=0.0452508\ \text{N}
$$

$$
F_y=0.06\times0.414799109=0.0248879\ \text{N}
$$

$$
F_z=0.06\times0.509071634=0.0305443\ \text{N}
$$

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/fan-vector.svg" alt="A diagonal 0.06 newton force decomposed into three components." loading="lazy"></figure>
```

Why do the components not simply add up to 0.06 N? Because the force is a vector. The magnitude is the square root of the sum of the squared components, not their ordinary sum.

The direction vector has length approximately one:

$$
\sqrt{a^2+b^2+c^2}\approx1
$$

A 0.06 N fan is still a 0.06 N fan. We have simply described the same force using three coordinate components.

## 7. Where do 0.181 N, 0.0996 N and 0.1222 N come from?

Let us derive the strongest X push.

For pure +X translation the allocator loads four fans with positive X components. Their Y and Z components cancel through symmetry.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/fan-cancellation.svg" alt="Four fan X components add, while the other components cancel." loading="lazy"></figure>
```

On paper, the four contributing force vectors have direction signs:

| Fan direction | X component | Y component | Z component |
|---|---:|---:|---:|
| $(+a,+b,+c)$ | +a | +b | +c |
| $(+a,+b,-c)$ | +a | +b | -c |
| $(+a,-b,+c)$ | +a | -b | +c |
| $(+a,-b,-c)$ | +a | -b | -c |
| Sum of direction components | 4a | 0 | 0 |

Multiply each component sum by 0.06 N:

$$
F_x^{max}=4\times0.06\times0.754180198=0.181003\ \text{N}
$$

Repeat for Y and Z:

$$
F_y^{max}=4\times0.06\times0.414799109=0.099552\ \text{N}
$$

$$
F_z^{max}=4\times0.06\times0.509071634=0.122177\ \text{N}
$$

The vectors cancel where we do not want motion. The four other fans would have the opposite X component. Turning all eight on equally would not give a 0.48 N straight-line force.

The source module also describes the JAXA saturation rule `N_SAT = 4`: when at least four commands exceed the per-fan maximum, the four largest are saturated and the others are switched off. Such saturation changes the commanded allocation. Planning must remain within the feasible envelope rather than assuming arbitrary simultaneous forces and torques.

```{raw} html
<iframe class="m21-frame" title="Experiment — derive the envelope" src="../_static/interactive/module-2.1/force-envelope-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 8. The force envelope: how much push is really available?

The **force envelope** tells us the maximum usable net force in each direction. Think of a map of the robot's muscles.

```{raw} html
<div class="hb-card"><div class="hb-title">Maximum net force by direction</div><div class="m12-barlabel"><span>Nose ±X</span><b>0.181 N</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><div class="m12-barlabel"><span>±Z</span><b>0.122 N</b></div><div class="m12-track"><div style="background:#16a34a;width:67.51%"></div></div><div class="m12-barlabel"><span>Sideways ±Y</span><b>0.100 N</b></div><div class="m12-track"><div style="background:#d97706;width:55.03%"></div></div><div class="m12-barlabel"><span>Weakest diagonal</span><b>0.071 N</b></div><div class="m12-track"><div style="background:#dc2626;width:39.23%"></div></div><p class="hb-caption">2.55× ratio between strongest and weakest direction.</p></div>
```

| Direction | Approximate maximum net force |
|---|---:|
| Nose or tail (±X) | 0.181 N |
| Vertical body axis (±Z) | 0.1222 N |
| Sideways body axis (±Y) | 0.0996 N |
| Weakest diagonal (source sweep) | 0.071–0.073 N |

Using 0.071 N as a representative weak-direction value:

$$
\frac{0.181}{0.071}=2.55
$$

The strongest push is about 2.55 times the weakest push.

And how much of the installed scalar thrust is usable along the strongest axis?

$$
\frac{0.181}{0.48}\times100\%=37.7\%
$$

Why is the diagonal even weaker than the Y axis? For an arbitrary direction, the allocator must combine fan forces to achieve the requested direction without unwanted components and normally without net torque. A fan may hit its limit before the desired combination is large. The supplied source reports the minimum from a directional sweep; we cannot derive that minimum from the three axis caps alone.

Do not use the bars as a complete 3D envelope. The actual solver `fans.load` and `fanctl.force_cap` are required for the full direction-dependent capability.

## 9. Newton's second law: turn force into acceleration

Now we can connect those fan forces to actual motion.

$$
F=ma\qquad\Longrightarrow\qquad a=\frac{F}{m}
$$

Suppose the robot pushes nose-first with 0.181 N:

$$
a=\frac{0.181}{3.216}=0.05628\ \text{m/s}^2
$$

This means that, under a constant net force and ignoring other disturbances, velocity increases by about 0.0563 m/s every second.

| Time from rest | Speed at ideal nose acceleration |
|---|---:|
| 0 s | 0 m/s |
| 1 s | 0.0563 m/s |
| 2 s | 0.1126 m/s |
| 3 s | 0.1688 m/s |
| 4 s | 0.2251 m/s |

At the weak-direction limit:

$$
a_{weak}=\frac{0.071}{3.216}=0.02208\ \text{m/s}^2
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Same mass, different acceleration (m = 3.216 kg)</div><div class="m12-barlabel"><span>Nose X</span><b>0.0563 m/s²</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><div class="m12-barlabel"><span>Z</span><b>0.0379 m/s²</b></div><div class="m12-track"><div style="background:#16a34a;width:67.41%"></div></div><div class="m12-barlabel"><span>Y</span><b>0.0310 m/s²</b></div><div class="m12-track"><div style="background:#16a34a;width:55.03%"></div></div><div class="m12-barlabel"><span>Weak diagonal</span><b>0.0221 m/s²</b></div><div class="m12-track"><div style="background:#d97706;width:39.23%"></div></div><p class="hb-caption">Ideal full translational cap.</p></div>
```

Even though its mass has not changed, its acceleration is lower because its available force is lower.

If we somehow doubled the net force without changing the mass, we would double the acceleration. If we doubled the mass without changing the force, we would halve the acceleration. This simple relationship explains why uncertainty in the physical model affects arrival-time predictions.

```{raw} html
<iframe class="m21-frame" title="Experiment — force and mass" src="../_static/interactive/module-2.1/newton-calculator.html" height="500" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 10. Why braking takes seconds and metres

Imagine driving toward a wall. You must press the brake before reaching it, not when the car touches it.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/car-stopping-distance.svg" alt="Reaction distance and braking distance in the stopping-distance analogy." loading="lazy"></figure>
```

For a car, stopping distance includes the distance travelled before braking begins and the actual braking distance. Our robot has a similar issue: navigation is delayed, and even an instant perfect command cannot overcome limited deceleration.

Assume constant acceleration, a straight line, no extra disturbance, and a speed of $v=0.25$ m/s. The robot begins braking with acceleration magnitude $a$ opposite its velocity.

From $v_f=v_i-at$, setting final speed to zero:

$$
t_{stop}=\frac{v_i}{a}
$$

Distance is average speed times time:

$$
d_{stop}=\frac{v_i+0}{2}\times\frac{v_i}{a}
=\frac{v_i^2}{2a}
$$

Example for nose-first braking:

$$
t=\frac{0.25}{0.05628}=4.44\ \text{s}
$$

$$
d=\frac{0.25^2}{2\times0.05628}=0.555\ \text{m}
$$

Example for the weakest direction:

$$
t=\frac{0.25}{0.02208}=11.32\ \text{s}
$$

$$
d=\frac{0.25^2}{2\times0.02208}\approx1.415\ \text{m}
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Stopping distance from 0.25 m/s</div><div class="m12-barlabel"><span>Nose X</span><b>0.555 m</b></div><div class="m12-track"><div style="background:#16a34a;width:38.28%"></div></div><div class="m12-barlabel"><span>Z</span><b>0.824 m</b></div><div class="m12-track"><div style="background:#2563eb;width:56.83%"></div></div><div class="m12-barlabel"><span>Y</span><b>1.009 m</b></div><div class="m12-track"><div style="background:#d97706;width:69.59%"></div></div><div class="m12-barlabel"><span>Weakest diagonal</span><b>1.415 m</b></div><div class="m12-track"><div style="background:#dc2626;width:97.59%"></div></div><p class="hb-caption">d_stop = v² / (2a). Same speed, 2.55× longer stop.</p></div>
```

| Braking direction | Force (N) | Deceleration (m/s²) | Stop time (s) | Stop distance (m) |
|---|---:|---:|---:|---:|
| X | 0.181 | 0.0563 | 4.44 | 0.555 |
| Z | 0.122 | 0.0379 | 6.59 | 0.824 |
| Y | 0.0996 | 0.0310 | 8.07 | 1.009 |
| Weak diagonal | 0.071 | 0.0221 | 11.3 | 1.42 |

Notice that the same ideal distance and time apply when accelerating from rest to the given speed with the same magnitude of acceleration. The speed-time graphs are mirror images.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/accel-brake-graph.svg" alt="Equal triangular areas of the speed-time graph for acceleration and braking." loading="lazy"></figure>
```

In the real controller, simultaneous rotation, safety reserves, actuator limits, navigation uncertainty and disturbances can make stopping take longer. These numbers describe ideal full-capacity benchmarks, not guaranteed stopping distances.

## 11. Speed is more expensive than it looks

Look carefully at $d=v^2/(2a)$. The speed is squared.

Consider nose braking with $a=0.05628$ m/s²:

| Starting speed | Stopping time | Stopping distance |
|---|---:|---:|
| 0.10 m/s | 1.78 s | 0.089 m |
| 0.20 m/s | 3.55 s | 0.355 m |
| 0.25 m/s | 4.44 s | 0.555 m |
| 0.40 m/s | 7.11 s | 1.421 m |

Doubling speed doubles the stopping time but quadruples the stopping distance. The 0.40 m/s row is an illustrative calculation, not a recommended speed or a claim about the allowed cruise limit.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/speed-squared.svg" alt="Quadratic relationship between speed and braking distance." loading="lazy"></figure>
```

This matters especially near the station wall and the final goal. The source module mentions a goal clearance around 11 cm. A robot already near the goal cannot necessarily stop inside that clearance just because it has reached the right coordinates.

If the weak braking direction offers about 0.0221 m/s², the maximum ideal speed from which it can stop within 0.11 m is:

$$
v=\sqrt{2ad}=\sqrt{2\times0.0221\times0.11}
=0.0697\ \text{m/s}
$$

Only around 7 cm/s, before adding any safety reserve. This is a useful way to think about speed selection near a boundary.

```{raw} html
<iframe class="m21-frame" title="Experiment — acceleration and braking" src="../_static/interactive/module-2.1/braking-calculator.html" height="800" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 12. Momentum: why we cannot cancel velocity instantly

Momentum is the mass multiplied by velocity:

$$
p=mv
$$

At 0.25 m/s, the robot's momentum magnitude is:

$$
p=3.216\times0.25=0.804\ \text{kg}\cdot\text{m/s}
$$

To remove this momentum in one second would require an average opposing force of:

$$
F=\frac{\Delta p}{\Delta t}=\frac{0.804}{1}=0.804\ \text{N}
$$

Compare that requirement with what the robot can produce:

```{raw} html
<div class="hb-card"><div class="hb-title">Force required to stop from 0.25 m/s in 1 s</div><div class="m12-barlabel"><span>Required for 1 s stop</span><b>0.804 N (impossible)</b></div><div class="m12-track"><div style="background:#dc2626;width:98.05%"></div></div><div class="m12-barlabel"><span>Best nose push</span><b>0.181 N</b></div><div class="m12-track"><div style="background:#2563eb;width:22.07%"></div></div><div class="m12-barlabel"><span>Weakest diagonal</span><b>0.071 N</b></div><div class="m12-track"><div style="background:#d97706;width:8.66%"></div></div><p class="hb-caption">Needs 4.44× more thrust than the strongest axis.</p></div>
```

The required force is about 4.44 times the best net force and 11.3 times the representative weak force. Asking the software to stop the robot in one second will not create more thrust.

This is why the term *physically feasible* matters in robotics. A command can be syntactically valid and mathematically desirable, but impossible for the hardware to execute on the requested schedule.

## 13. Translating versus rotating: force is not torque

Picture pushing a door.

If you push close to its hinge, it is difficult to open. If you push at its handle, far from the hinge, the same force produces a larger turning effect.

That turning effect is **torque**. In the simplest perpendicular case:

$$
\tau=rF
$$

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/door-torque.svg" alt="A door illustrates the difference between a small and large lever arm." loading="lazy"></figure>
```

For example, applying 0.06 N perpendicular to a 0.07 m moment arm gives:

$$
\tau=0.07\times0.06=0.0042\ \text{N}\cdot\text{m}
=4.2\ \text{mN}\cdot\text{m}
$$

But if the force is parallel to the lever arm, the torque is zero, no matter how large the force is.

In general:

$$
\vec\tau=\vec r\times\vec F,
\qquad |\tau|=rF\sin\theta
$$

The fans can produce rotation because they are positioned away from the centre of mass. Their forces can be combined to produce a net force, a net torque, or both, within the available actuation limits.

## 14. What does the inertia tensor mean?

Linear inertia is associated with mass. Rotational inertia depends on both mass and the way the mass is distributed around an axis.

Imagine two identical 0.5 kg masses attached to a light bar. In one case they are each 5 cm from the centre. In the other they are each 10 cm away.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/inertia-distribution.svg" alt="Doubling distance from the rotation axis quadruples moment of inertia." loading="lazy"></figure>
```

The moment of inertia about the centre is:

$$
I=\sum_i m_i r_i^2
$$

Case A:

$$
I_A=2\times0.5\times0.05^2=0.0025\ \text{kg}\cdot\text{m}^2
$$

Case B:

$$
I_B=2\times0.5\times0.10^2=0.0100\ \text{kg}\cdot\text{m}^2
$$

They have the same total mass, but the second arrangement has four times the moment of inertia. At the same torque, its angular acceleration is one-quarter as large.

This is the idea behind an ice skater pulling their arms inward to rotate more quickly: mass distribution matters. In Int-Ball2, the camera, battery and electronics make the distribution slightly different around different axes.

Our model's diagonal inertia tensor is:

$$
I=\begin{bmatrix}
0.0136245&0&0\\
0&0.0139967&0\\
0&0&0.0130568
\end{bmatrix}\ \text{kg}\cdot\text{m}^2
$$

The body coordinate axes coincide with the modeled principal axes. For rotation solely about one principal axis, the inertial relationship is particularly simple. A diagonal inertia tensor does not eliminate every possible gyroscopic coupling during arbitrary multi-axis rotation; that will be explored later.

```{raw} html
<div class="hb-card"><div class="hb-title">Ideal 90° rest-to-rest turn time by axis</div><div class="m12-barlabel"><span>Z (yaw)</span><b>3.16 s</b></div><div class="m12-track"><div style="background:#16a34a;width:57.45%"></div></div><div class="m12-barlabel"><span>Y (pitch)</span><b>4.40 s</b></div><div class="m12-track"><div style="background:#2563eb;width:80.00%"></div></div><div class="m12-barlabel"><span>X (roll)</span><b>5.32 s</b></div><div class="m12-track"><div style="background:#d97706;width:96.73%"></div></div><p class="hb-caption">Full single-axis torque, triangular profile.</p></div>
```

## 15. Why a turn about Z can be faster than a turn about X

The rotational equivalent of Newton's second law for a simple single-axis rotation is:

$$
\tau=I\alpha\qquad\Longrightarrow\qquad\alpha=\frac{\tau}{I}
$$

The source model reports these torque capacities:

| Axis | Torque capacity (N·m) | Inertia (kg·m²) | Angular acceleration (rad/s²) |
|---|---:|---:|---:|
| X | 0.00303 | 0.0136245 | 0.222 |
| Y | 0.00455 | 0.0139967 | 0.325 |
| Z | 0.00819 | 0.0130568 | 0.627 |

Z has both a larger torque capacity and a slightly smaller inertia than X. Therefore, at the same fraction of its axis-specific torque capacity, Z has a much larger angular acceleration.

Suppose we want to rotate 90° and finish at rest. Convert degrees to radians:

$$
\theta=90^\circ\times\frac{\pi}{180}=\frac\pi2\ \text{rad}
$$

For an ideal triangular angular-velocity profile, apply positive angular acceleration for half the time, then negative acceleration for the other half. With total time $T$, each half covers $\frac12\alpha(T/2)^2$:

$$
\theta=\alpha\left(\frac T2\right)^2
\quad\Longrightarrow\quad
T=2\sqrt{\frac{\theta}{\alpha}}
$$

For Z:

$$
T=2\sqrt{\frac{1.5708}{0.627}}\approx3.16\ \text{s}
$$

For X:

$$
T=2\sqrt{\frac{1.5708}{0.222}}\approx5.32\ \text{s}
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Turn times: full axes and Z torque shares</div><div class="m12-barlabel"><span>X full</span><b>5.32 s</b></div><div class="m12-track"><div style="background:#d97706;width:96.73%"></div></div><div class="m12-barlabel"><span>Y full</span><b>4.40 s</b></div><div class="m12-track"><div style="background:#16a34a;width:80.00%"></div></div><div class="m12-barlabel"><span>Z full</span><b>3.16 s</b></div><div class="m12-track"><div style="background:#2563eb;width:57.45%"></div></div><div class="m12-barlabel"><span>Z at 35%</span><b>5.35 s</b></div><div class="m12-track"><div style="background:#d97706;width:97.27%"></div></div><div class="m12-barlabel"><span>Z at 80%</span><b>3.54 s</b></div><div class="m12-track"><div style="background:#2563eb;width:64.36%"></div></div><p class="hb-caption">Rest-to-rest triangular profiles.</p></div>
```

Full torque would leave less allocation capacity for simultaneous translation and control reserves. At a Z torque fraction of 0.35, $\alpha=0.627\times0.35=0.219$ rad/s², so the ideal turn takes about 5.35 s. At 0.8 it takes about 3.54 s.

```{raw} html
<iframe class="m21-frame" title="Angular acceleration and 90° rotation" src="../_static/interactive/module-2.1/rotation-calculator.html" height="800" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

These are single-axis, rest-to-rest ideal turns with no angular speed cap. They explain why orientation is itself a planning decision.

## 16. Why millimetres matter in the fan geometry

We have been saying that torque depends on the lever arm from the centre of mass. The actual model contains:

```python
CG = [0.001489, 0.001363, 0.000249]
ARM[i] = cross(POS[i] - CG, VEC[i])
```

The offsets are in metres. The largest single component is about 1.49 mm, while the full offset magnitude is:

$$
\sqrt{0.001489^2+0.001363^2+0.000249^2}
\approx0.002034\ \text{m}=2.03\ \text{mm}
$$

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/centre-of-mass.svg" alt="Centre of mass offset and force lever arm measured from CG." loading="lazy"></figure>
```

For a 1.5 mm perpendicular lever-arm difference with one fan at 0.06 N, the maximum torque difference associated with that illustrative displacement is:

$$
\Delta\tau=0.0015\times0.06=0.00009\ \text{N}\cdot\text{m}=0.09\ \text{mN}\cdot\text{m}
$$

The model uses `POS[i] - CG`, not merely `POS[i]`, because it needs the lever arm from the centre of mass.

A few millimetres seem trivial in everyday life. When total torque capacities are measured in millinewton-metres, however, small errors in positions and force directions can matter.

## 17. Hardware capacity versus planning capacity

Just because a car can reach a certain maximum speed does not mean it should always drive at that speed.

The same distinction applies between the largest force the hardware can produce and the acceleration that the planner assumes it can use safely.

```{raw} html
<div class="hb-card"><div class="hb-title">Measured vs modeled planning accelerations</div><div class="m12-barlabel"><span>Full nose cap (X)</span><b>0.0563 m/s²</b></div><div class="m12-track"><div style="background:#2563eb;width:93.83%"></div></div><div class="m12-barlabel"><span>planner.MotionModel default</span><b>0.0225 m/s²</b></div><div class="m12-track"><div style="background:#d97706;width:37.50%"></div></div><div class="m12-barlabel"><span>Measured override (MODEL)</span><b>0.0100 m/s²</b></div><div class="m12-track"><div style="background:#16a34a;width:16.67%"></div></div><p class="hb-caption">Evidence over defaults (Module 1.3 principle).</p></div>
```

| Model or planning setting | Approximate acceleration (m/s²) |
|---|---:|
| Nose hardware envelope | 0.0563 |
| Earlier MotionModel default | 0.0225 |
| Stock JAXA plan (source measurement) | 0.010 |
| Our v2.0: 0.60 of nose capacity | 0.0338 |
| Balanced upper share: 0.80 of nose capacity | 0.0450 |

These are not all measurements of the same experiment. The stock value is a measured planning acceleration from the original module. The 0.60 and 0.80 rows are mathematical fractions of the nose cap for illustrative translation. Do not infer that the JAXA value equals 40% of the nose cap; $0.40\times0.0563=0.0225$, not 0.010.

The source distinguishes `ETA_F` and `ETA_T` (planned translational and rotational capacity shares) from the overall fan-allocation load. A translation share of 0.8 does not automatically allow an independent rotation share of 0.8 at the same time.

What does this mean for our program? It should use the feasible direction-dependent force and torque to estimate travel time, then leave capacity for braking, orientation correction and unexpected disturbances.

## 18. A complete calculation: a three-metre journey

Let us calculate why two different controllers can move the same robot along the same three-metre path with very different times.

**Assumptions for this worked example:** start and finish at rest, straight-line translation, speed ceiling 0.25 m/s, constant symmetric acceleration and braking, no settling overhead or disturbance.

There are two possible profiles.

- **Trapezoid:** accelerate, cruise, then brake.
- **Triangle:** accelerate and brake without reaching the speed ceiling.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/three-metre-leg.svg" alt="Trapezoidal and triangular ideal velocity profiles over three metres." loading="lazy"></figure>
```

### Controller A — our higher-acceleration plan

Use $a=0.034$ m/s² and $v=0.25$ m/s.

Distance spent accelerating and braking:

$$
d_{acc}+d_{brake}=2\frac{v^2}{2a}=\frac{0.25^2}{0.034}=1.838\ \text{m}
$$

Because 1.838 m is less than 3 m, the robot reaches its speed ceiling.

Time for each acceleration or braking phase:

$$
t_{acc}=\frac{0.25}{0.034}=7.35\ \text{s}
$$

Cruise distance and time:

$$
d_{cruise}=3-1.838=1.162\ \text{m}
$$

$$
t_{cruise}=1.162/0.25=4.65\ \text{s}
$$

Total:

$$
T=7.35+4.65+7.35=19.35\ \text{s}
$$

### Controller B — measured stock planning acceleration

Now use $a=0.010$ m/s². The distance required to accelerate to the ceiling and then stop would be:

$$
\frac{0.25^2}{0.010}=6.25\ \text{m}
$$

But we have only 3 m. Therefore, the robot must start braking before reaching 0.25 m/s.

The peak speed is $\sqrt{ad}=\sqrt{0.010\times3}=0.1732$ m/s. Each phase takes $0.1732/0.010=17.32$ s.

$$
T=2\sqrt{\frac3{0.010}}=34.64\ \text{s}
$$

**Difference:** $34.64-19.35=15.29$ s for this idealized leg, approximately 44% less travel time.

```{raw} html
<iframe class="m21-frame" title="Experiment — triangle or trapezoid?" src="../_static/interactive/module-2.1/journey-calculator.html" height="800" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This is a demonstration of the effect of acceleration, not a direct claim that every mission leg saves 15 seconds. Different distances, speed ceilings, directions, turns and disturbances produce different results.

## 19. The world is not perfectly calm

So far, we assumed the fans were the only forces. The actual competition model also contains disturbances.

```{raw} html
<div class="hb-card"><div class="hb-title">A disturbance can overpower weak braking</div><div class="m12-barlabel"><span>Airflow (up to)</span><b>0.027 N</b></div><div class="m12-track"><div style="background:#16a34a;width:14.92%"></div></div><div class="m12-barlabel"><span>Weak fan capacity</span><b>0.071 N</b></div><div class="m12-track"><div style="background:#2563eb;width:39.23%"></div></div><div class="m12-barlabel"><span>Gravity pulse (approx. max)</span><b>0.140 N</b></div><div class="m12-track"><div style="background:#dc2626;width:77.35%"></div></div><div class="m12-barlabel"><span>Nose fan capacity</span><b>0.181 N</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><p class="hb-caption">Magnitude comparison; net force depends on direction.</p></div>
```

The source describes cabin airflow up to 0.027 N, simulator gravity-module pulses up to approximately 0.14 N, and contact effects.

Compare a 0.14 N pulse with the weak-direction fan force:

$$
\frac{0.14}{0.071}=1.97
$$

The pulse may be nearly twice the robot's representative weak braking force. In a simple collinear illustration, if a 0.14 N disturbance pushes forward while 0.071 N fan force pushes backward, the remaining force is still forward:

$$
F_{net}=0.14-0.071=0.069\ \text{N}
$$

$$
a_{net}=0.069/3.216=0.0215\ \text{m/s}^2
$$

The robot might accelerate in the wrong direction even while the controller is trying to brake. Actual disturbances are vectors, vary in time, and need not align neatly with a body axis.

Similarly, a collision can impart both linear and angular momentum. The controller then needs to stabilize position and orientation, which also consumes fan capacity.

## 20. Case study: the 0.7-metre slide in W11 Very hard

This is where the calculations become engineering evidence.

The original module describes a Very hard run in which the final goal leg took approximately 21 seconds longer than planned. A sideways disturbance pulse lasting about three seconds occurred during travel. The source estimates a relevant speed near 0.17 m/s and weak-direction braking near 0.02 m/s². No controller failure or triggered recovery was reported.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/w11-slide.svg" alt="Idealized 0.72 metre braking slide and observed 21-second delay." loading="lazy"></figure>
```

Let us use those approximate values as an ideal braking example.

$$
t_{stop}=\frac{0.17}{0.02}=8.5\ \text{s}
$$

$$
d_{stop}=\frac{0.17^2}{2\times0.02}=0.7225\ \text{m}
$$

That means that even after the pulse ends and ideal braking begins, the robot may still travel another 72 cm before stopping.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/w11-phases.svg" alt="Conceptual departure from the intended path, braking and return to the goal." loading="lazy"></figure>
```

Why did the loss reach approximately 21 s rather than only 8.5 s?

1. The disturbance displaced the robot away from its intended motion.
2. Braking was required to remove the unwanted velocity.
3. The robot then had to travel back toward its planned destination.
4. It had to settle sufficiently for safe arrival and evaluation.

The source reports slide, return and settling as the explanation, and that the S7 faster-recovery ideas were tested and rejected. The diagrams are conceptual, not a reconstruction from a logged trajectory. The remaining time cannot be allocated exactly to individual phases without the run data.

**Engineering takeaway:** before blaming a controller for a slow response, check the force required, available force, direction, velocity and stopping distance. Better control can reduce avoidable delay, but no tuning parameter can bypass momentum and actuator limits.

## 21. The robot's eyes are delayed and slightly biased

The robot estimates position and motion by looking at the cabin environment. It does not have indoor GPS or wheel odometry.

Our source describes navigation feedback on `/sensor_fusion/navigation` with approximately 0.1 s delay, around 2 mm position bias and around 0.85 mm position noise.

At a constant speed of 0.25 m/s and a delay of 0.1 s:

$$
d_{delay}=v\Delta t=0.25\times0.1=0.025\ \text{m}=2.5\ \text{cm}
$$

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/navigation-delay.svg" alt="2.5 cm distance between last reported and current position at constant speed." loading="lazy"></figure>
```

That 2.5 cm is already half of a 5 cm internal checkpoint reporting tolerance. The calculation isolates delay only. Other errors, acceleration and velocity bias can affect the estimate as well.

A simple constant-velocity prediction would be:

$$
\hat x_{now}=x_{reported}+v_{estimated}\Delta t
$$

```{raw} html
<iframe class="m21-frame" title="Experiment — navigation delay" src="../_static/interactive/module-2.1/delay-calculator.html" height="500" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Now consider velocity bias. The source model reports a vector about $(-5.6,-4.3,0.2)$ mm/s, with magnitude:

$$
\sqrt{(-5.6)^2+(-4.3)^2+(0.2)^2}\approx7.06\ \text{mm/s}
$$

This means the reported velocity can be nonzero even when the robot is stationary. While docked and still, the true velocity should be approximately zero, so repeated navigation readings can be used to estimate that offset.

```{raw} html
<div class="hb-card"><div class="hb-title">Learn the offset when true motion is zero</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Docked and still</span><p>True v ≈ 0<br>Reading ≠ 0<br>Average readings to estimate bias</p></div><div class="hb-panel"><span class="hb-badge green">While flying</span><p>Measured velocity<br>− estimated bias<br>Corrected velocity estimate</p></div></div><p class="hb-caption">Bias correction helps but does not remove every error.</p></div>
```

The source identifies `note_velocity` and `learn_bias` as part of that process. Two example L1 measurements were $(-7.6,-4.6,1.1)$ and $(-5.5,-3.9,-1.4)$ mm/s. They are of similar scale but not identical; averaging and validation matter.

Subtracting estimated bias and extrapolating delayed position help improve the state estimate, but they cannot eliminate all noise or uncertainty.

## 22. Connecting the physics to our code

We are now ready to understand what the main constants and functions actually do.

```python
# fans.py
FMAX = 0.06
N_SAT = 4
KJ = 4.082482905
CG = [0.001489, 0.001363, 0.000249]

# ib2sim.py and fanctl.py
MASS = 3.216
INERTIA = [0.0136245, 0.0139967, 0.0130568]

# station.py
ROBOT_R = 0.100
```

We have already studied the physical meaning of each main value except the allocator's additional constant `KJ`, whose implementation is beyond this introductory module.

Inside the simulator's physics step, the translation and rotation calculations are represented in the source by:

```python
a = [(Fw[i] + dist_f[i]) / (MASS*mk) + gp[i]/MASS
     for i in range(3)]
wd = [(Tb[i] + dist_t[i] - mk*gyro[i]) / (INERTIA[i]*mk)
      for i in range(3)]
```

The simulator combines applied and disturbance forces, divides by the modeled mass terms, and incorporates the gravity-module contribution. Rotation similarly combines torque, disturbance and a gyroscopic term. The original source describes `gyro = cross(w, I*w)`; Module 2.6 will explain its role. We retain the given code excerpt rather than assuming details of the implementation behind `mk`.

For motion planning, two important helpers in the source are:

```python
def force_cap(u_body):
    return 1.0 / fans.load(u_body, [0, 0, 0])

def torque_cap(axis):
    return 1.0 / fans.load([0, 0, 0], axis)
```

The direction/axis must be interpreted in the body frame, and the functions use the modeled allocator rather than pretending that force is constant in every direction.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/control-feedback-loop.svg" alt="Planner to controller to fans to simulator to navigation feedback." loading="lazy"></figure>
```

| File or component | Simple responsibility |
|---|---|
| `planner.py` | Choose the next destination and estimate travel time |
| `fanctl.py` | Calculate physically feasible motion and braking |
| `fans.py` | Allocate force and torque across fixed fans |
| `ib2sim.py` / official simulator | Advance the physical state |
| Navigation feedback | Estimate the new state for the next update |

The source contrasts the default planning acceleration 0.0225 m/s² in `planner.MotionModel` with the measured override 0.010 m/s² in `user_template.MODEL`. This is the same evidence-driven engineering principle we studied in Module 1.3: measure actual behaviour, compare against assumptions, and update the model rather than blindly treating a default as ground truth.

## 23. Practical exercises and checkpoint quiz

Try the exercises without looking at the solutions first. The interactive calculators above can help you verify your answers afterwards.

### Lab A — Calculate acceleration and braking

1. Find maximum nose acceleration using 0.181 N and 3.216 kg.
2. Find time and distance to accelerate from rest to 0.25 m/s.
3. Repeat for 0.071 N.
4. Explain when the acceleration distance equals the braking distance.

```{raw} html
<iframe class="m21-frame" title="Lab A solution" src="../_static/interactive/module-2.1/lab-a.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — Derive the fan envelope

1. Use the direction components and four fans at 0.06 N to calculate X, Y and Z capacity.
2. Calculate the installed scalar thrust and nose-capacity percentage.
3. Explain force-component cancellation and the effect of `N_SAT = 4`.

```{raw} html
<iframe class="m21-frame" title="Lab B solution" src="../_static/interactive/module-2.1/lab-b.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — Sweep the sphere using Python

Use the actual `fans.py` from the project, not a fabricated fan allocator. This code is an experiment to run beside the real source file. It is adapted from the original module.

```python
import fans
import math
import random

def cap(u):
    return fans.FMAX / max(fans.allocate(u, [0, 0, 0]))

for u in ([1, 0, 0], [0, 1, 0], [0, 0, 1]):
    print(u, round(cap(u), 4))

rng = random.Random(1)
worst = float("inf")

for _ in range(4000):
    v = [rng.gauss(0, 1) for _ in range(3)]
    n = math.sqrt(sum(x*x for x in v))
    worst = min(worst, cap([x/n for x in v]))

print("weakest ~", round(worst, 4))
```

What do you expect from the three axes? What happens to the minimum as you sample more directions? Why can't the three axis forces alone determine the diagonal envelope? Compare against `fanctl.force_cap` in your actual checkout if the allocator interface has changed.

```{raw} html
<iframe class="m21-frame" title="Lab C expected results" src="../_static/interactive/module-2.1/lab-c.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — Investigate the W11 slide

1. Compute the momentum at 0.25 m/s and the force needed to stop in one second.
2. With $v=0.17$ m/s and $a=0.02$ m/s², calculate stopping distance and time.
3. Explain why the observed delay included more than the braking interval.
4. What happens to stop distance if the initial unwanted speed is cut in half?

```{raw} html
<iframe class="m21-frame" title="Lab D solution" src="../_static/interactive/module-2.1/lab-d.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Checkpoint quiz

Test your understanding of the seven key questions from the source lesson.

```{raw} html
<iframe class="m21-frame" title="Checkpoint quiz" src="../_static/interactive/module-2.1/checkpoint-quiz.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

For a final challenge: your robot is moving sideways at 0.10 m/s toward a boundary with only 0.11 m of distance remaining. Assume weak-direction deceleration of 0.02 m/s², no additional pulse and immediate braking. Is a stop within 0.11 m physically possible?

$$
d=\frac{0.10^2}{2\times0.02}=0.25\ \text{m}
$$

No. Even ideal braking requires 25 cm, more than twice the available clearance. Anticipating this situation before the robot gets so close is the safer control decision.

## 24. The complete mental model and what comes next

The most important insight from this module is that Int-Ball2 is not just a point that can move instantly from coordinate A to coordinate B. It is a physical body with limited muscles, inertia, delayed eyes and an environment that can disturb its motion.

```{raw} html
<div class="hb-card"><div class="hb-title">Four physical constraints the planner must respect</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Limited thrust</span><p>Acceleration and braking take time.</p></div><div class="hb-panel"><span class="hb-badge orange">Direction-dependent muscles</span><p>Orientation changes force capability.</p></div><div class="hb-panel"><span class="hb-badge green">Delayed estimates</span><p>Predict position and subtract bias.</p></div><div class="hb-panel"><span class="hb-badge red">Disturbances</span><p>Leave margin for forces and torque.</p></div></div><p class="hb-caption">A feasible trajectory respects the physical model, not just coordinates.</p></div>
```

| Concept | Meaning in one sentence |
|---|---|
| Microgravity | Little apparent weight in orbit, while mass and inertia remain |
| Thrust | A force that changes translational motion |
| Torque | A turning effect about an axis |
| Anisotropy | Force or torque capability depends on direction |
| Envelope | Feasible capacity for a particular direction or allocation |
| Principal axes | Axes along which the inertia tensor is diagonal |
| Momentum | Mass times velocity |
| Braking distance | Distance required to remove velocity under a given deceleration |
| Centre of mass | The reference point for lever arms and torque |
| Visual localization | Estimating the robot's position and orientation using observations |
| Bias | A systematic offset in a measurement |
| Saturation | The actuator has reached a limit and cannot provide additional requested output |

Remember these three formulas:

$$
a=\frac Fm,\qquad \alpha=\frac{\tau}{I},\qquad d_{stop}=\frac{v^2}{2a}
$$

And remember the physical message behind them: the planner's proposed trajectory must be something the robot can actually execute and safely stop.

**Next lesson — Module 2.2: Coordinate frames.**

Before moving to the next module, imagine that Int-Ball2 is pointing toward the right of your screen. Its camera defines body +X. Then imagine that it rotates 90°, so the camera points upward.

```{raw} html
<figure class="m21-figure"><img src="../_static/images/module-2.1/body-frame-rotation.svg" alt="Forward direction changes with the camera after a 90-degree rotation." loading="lazy"></figure>
```

If we now ask the robot to move along +X, do we mean forward relative to its camera or +X relative to the station?

This distinction will become essential when we interpret Gazebo and ISS coordinates. Think about the original module's teaser: a gravity reading of `(0, 0, -0.04)` in Gazebo corresponds to which ISS axis, and why could looking only at the X column of a log hide an important downward push? We will establish the coordinate conventions before answering that in Module 2.2.

---

*Teaching edition based on the supplied Module 2.1 source. Schematic graphics and calculators use the stated model values and assumptions. The three photographic illustrations are genuine credited photographs; each entry names its source and license in the photograph caption.*
