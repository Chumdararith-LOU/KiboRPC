# Module 2.3 — Vector Math, Built from Zero

*The simple mathematics behind almost every motion decision Int-Ball2 makes.*

In Module 2.1, we learned that the robot has mass, limited fan thrust and rotational inertia. In Module 2.2, we learned why the same physical direction can have different numerical descriptions in the body and station frames.

Now assume Int-Ball2 knows its position, its orientation and the location of the next checkpoint. How does it calculate which way to move? How does the judge calculate how far its camera is pointing away from a marker? How can a fan create torque when it is mounted away from the centre of mass?

All these questions can be answered using a few operations on vectors.

By the end of this module, you should understand vector addition, subtraction, scaling, length, unit directions, the dot product and the cross product, and be able to apply them to complete numerical examples from the project.

**Prerequisites:** Modules 2.1–2.2. **Study time:** approximately 90–120 minutes including labs.

The original lesson notes W13 (v5.0 MPC, reported 203.5-point average), C1 (clock/undock experiment) and S8 (fly-through prototype) as future case-study material. Those results are not reanalyzed here because their raw experiment logs are not part of the supplied Module 2.3 file. Today's focus is the geometric vocabulary required to understand them later.

## 1. What is a scalar and what is a vector?

Imagine that someone tells you a car is moving at 30 km/h. You know its speed, but you do not know where it is going.

Now imagine they say the car is moving at 30 km/h east. You know both the magnitude and the direction.

The first is a scalar. The second is a vector.

```{raw} html
<div class="hb-card"><div class="hb-title">Scalar vs vector</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Scalar</span><p>Magnitude only<br>e.g. mass 3.216 kg, speed 0.25 m/s</p></div><div class="hb-panel"><span class="hb-badge green">Vector</span><p>Magnitude + direction<br>e.g. velocity, force, position</p></div></div></div>
```

| Scalar | Vector |
|---|---|
| Mass: 3.216 kg | Velocity: (0.25, 0, 0) m/s |
| Time: 5 s | Force: (0.05, 0, 0) N |
| Speed: 0.25 m/s | Displacement: (1, -0.2, 0) m |
| Distance: 2 m | Torque: (-0.001, 0, 0.002) N·m |

A scalar may be positive, zero or negative according to its meaning; what distinguishes it from a vector is not its sign, but the absence of direction.

A vector in a chosen three-dimensional frame can be written as:

$$
\vec v=(v_x,v_y,v_z)
$$

Each component tells us how much of that arrow lies along its corresponding axis.

## 2. Before doing arithmetic, remember the frame

From Module 2.2, if the robot is facing world +Y, a body X vector of $(0.05,0,0)$ can represent a world Y vector of $(0,0.05,0)$.

```{raw} html
<div class="hb-card"><div class="hb-title">Same force, different coordinate descriptions</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">Body frame</span><p>(0.05, 0, 0) N</p></div><div class="hb-panel"><span class="hb-badge blue">World frame (90° yaw)</span><p>(0, 0.05, 0) N</p></div></div><p class="hb-caption">Magnitude and physical arrow never change.</p></div>
```

The direction of a vector cannot be understood completely from its components alone. We must also know the frame, and for physical quantities, its units.

For example, adding a world-frame force directly to a body-frame force is not a meaningful physical calculation. We first transform both to the same frame.

Similarly, adding a displacement in metres to a velocity in metres per second is dimensionally invalid. We could multiply the velocity by time first, turning it into a displacement.

**Rule:** perform vector operations on compatible quantities expressed in a common frame.

## 3. Seven tools, six primitive operations

The source describes six central operations: add, subtract, scale, norm, dot and cross. Unit normalization is derived from scaling and norm, but we will study it separately because it is so important.

```{raw} html
<div class="hb-card"><div class="hb-title">Seven tools and their output types</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Add / sub / scale</span><p>Vector → vector</p></div><div class="hb-panel"><span class="hb-badge green">Norm / dot</span><p>Vector → scalar</p></div><div class="hb-panel"><span class="hb-badge orange">Unit / cross</span><p>Vector → vector</p></div></div><p class="hb-caption">Match units and frames before combining.</p></div>
```

| Operation | Result | Question answered |
|---|---|---|
| Add | Vector | What is the combined effect? |
| Subtract | Vector | How do I get from B to A? |
| Scale | Vector | How far or how fast in that direction? |
| Norm | Scalar | How long is the arrow? |
| Unit | Vector | What is its direction alone? |
| Dot | Scalar | How much do two arrows align? |
| Cross | Vector | What twist axis and leverage do they create? |

This distinction between a scalar result and a vector result will help us understand why the judge's centering angle and the fan's torque axis require different operations.

## 4. Addition — walk one arrow, then another

Imagine walking 3 m east, then 4 m north.

$$
a=(3,0,0),\qquad b=(0,4,0)
$$

To add vectors, add each corresponding component:

$$
a+b=(a_x+b_x,\ a_y+b_y,\ a_z+b_z)
$$

$$
a+b=(3+0,\ 0+4,\ 0+0)=(3,4,0)\ \text{m}
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/vector-addition.svg" alt="Tip-to-tail addition: 3 m east + 4 m north" loading="lazy"></figure>
```

You walked 7 m along the two parts of the route, but your straight-line displacement from the starting point is only 5 m. We will calculate that distance soon.

This is the tip-to-tail method: move the start of the second arrow to the tip of the first. The combined arrow goes from the original start to the final end.

In the robot controller, the same operation can combine the current position with a predicted displacement. It can also combine compatible force vectors to find the net force.

## 5. Subtraction — the error arrow

Suppose the robot is at

$$
p=(1.2,0.4,0.8)\ \text{m}
$$

and its next checkpoint is

$$
c=(3.2,0.1,1.0)\ \text{m}
$$

The vector pointing from the robot to the checkpoint is:

$$
e=c-p
$$

$$
e=(3.2-1.2,\ 0.1-0.4,\ 1.0-0.8)
=(2.0,-0.3,0.2)\ \text{m}
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/vector-subtraction.svg" alt="Subtract position from target to get the error arrow" loading="lazy"></figure>
```

This means the robot needs to move positively along X, negatively along Y, and positively along Z.

The sign matters. If we instead calculate $p-c$, we get $(-2.0,0.3,-0.2)$, which points from the checkpoint back toward the robot. Mathematically valid, physically the opposite instruction.

The source's geometry helper is v_sub. Before accepting a position-error calculation, ask yourself which end of the arrow is its starting point.

## 6. Scaling — same direction, different amount

Multiplying a vector by a scalar means multiplying every component by that same number:

$$
sa=(sa_x,sa_y,sa_z)
$$

Take $a=(2,1,0)$.

- $2a=(4,2,0)$: twice as long.
- $0.5a=(1,0.5,0)$: half as long.
- $-a=(-2,-1,0)$: same length but opposite direction.
- $0a=(0,0,0)$: no displacement.

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/vector-scaling.svg" alt="Scaling stretches, shrinks or reverses a vector" loading="lazy"></figure>
```

This is used every time the controller turns a pure direction into a desired speed or force. For example, if the desired direction is $(0,1,0)$ and the desired speed is 0.25 m/s, the desired velocity is $(0,0.25,0)$ m/s.

A braking controller may also use a negative scale factor to create a vector pointing opposite the current velocity.

```{raw} html
<iframe class="m23-frame" title="Experiment — add, subtract and scale" src="../_static/interactive/module-2.3/basic-calculator.html" height="830" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 7. Norm — calculate the length of an arrow

Return to the 3 m east, 4 m north example. The total displacement is $(3,4,0)$ m. How far is the final point from the start?

Pythagoras gives:

$$
\|a\|=\sqrt{a_x^2+a_y^2+a_z^2}
$$

$$
\|(3,4,0)\|=\sqrt{3^2+4^2+0^2}=\sqrt{25}=5\ \text{m}
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/norm-triangle.svg" alt="Pythagoras measures the arrow length" loading="lazy"></figure>
```

The same formula works in three dimensions. For $(2,-0.3,0.2)$ m, the checkpoint error from Section 5:

$$
d=\sqrt{2^2+(-0.3)^2+0.2^2}
=\sqrt{4.13}\approx2.03224\ \text{m}
$$

The negative Y component does not make the total distance negative. Squaring removes the component signs, and the nonnegative square root gives the magnitude.

In the project, distance between two positions equals v_norm(v_sub(a,b)). The norm of velocity gives speed; the norm of force gives force magnitude. The operation is the same, but the units follow the physical quantity.

## 8. Unit vector — remove the length, keep the direction

Imagine two people walking northeast. One walks 1 m and another 100 m. Their distances differ, but their directions are the same.

A **unit vector** has length exactly one:

$$
\hat a=\frac{a}{\|a\|}
$$

For our familiar $(3,4,0)$ vector:

$$
\hat a=(3/5,4/5,0)=(0.6,0.8,0)
$$

Check:

$$
\|\hat a\|=\sqrt{0.6^2+0.8^2}=\sqrt{1}=1
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/unit-vector.svg" alt="Normalize, then choose any desired magnitude" loading="lazy"></figure>
```

It is a direction-only representation. Although the original vector might have units of metres, dividing by its magnitude leaves a dimensionless direction.

To travel in that direction at 0.25 m/s:

$$
v=0.25\hat a=(0.15,0.20,0)\ \text{m/s}
$$

And verify its speed:

$$
\|v\|=\sqrt{0.15^2+0.20^2}=0.25\ \text{m/s}
$$

```{raw} html
<iframe class="m23-frame" title="Experiment — length and pure direction" src="../_static/interactive/module-2.3/norm-calculator.html" height="740" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

If the vector is zero, no direction exists. The source's v_unit function avoids division when the norm is at most the small EPS threshold (reported as $10^{-12}$). It returns a fallback, or zero if no fallback is supplied. That is a software guard, not a mathematical definition of the zero vector's direction.

## 9. Putting the first five tools together — predicting motion

Suppose the robot is currently located at:

$$
p=(1.0,0.5,0.8)\ \text{m}
$$

and its estimated velocity in the same world frame is:

$$
v=(0.2,-0.1,0.05)\ \text{m/s}
$$

The navigation reading is 0.1 s old. Under a constant-velocity assumption, predict its new position.

First scale velocity by time:

$$
\Delta p=v\Delta t=(0.02,-0.01,0.005)\ \text{m}
$$

Then add to the reported position:

$$
\hat p=(1.02,0.49,0.805)\ \text{m}
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/position-prediction.svg" alt="Predict position by adding velocity × time" loading="lazy"></figure>
```

The calculation combines scaling and addition.

What if the robot needs to go toward a checkpoint at $(2,1,1)$ m? Subtract the predicted position, find the norm of the error, then normalize the error to get the desired direction.

These small operations are the building blocks of prediction and path tracking. Acceleration, disturbances, state bias and changing orientation may require more sophisticated prediction; this example isolates the simple vector arithmetic.

## 10. The dot product — think of a shadow

Imagine pushing a shopping cart. If you push in exactly the direction you want it to travel, the full applied force is directed along that path.

```{raw} html
<figure class="m23-figure m23-photo"><img src="../_static/images/module-2.3/photos/shopping-cart.jpg" alt="Shopping cart at Naivas supermarket in Kenya, 5 March 2022; the cart is used here as an analogy for directional push." loading="lazy"><figcaption>Shopping cart at Naivas supermarket in Kenya, 5 March 2022; the cart is used here as an analogy for directional push. Photo: <a href="https://commons.wikimedia.org/wiki/File:Shopping_Cart_Supermarket.jpg">Safaritravelplus</a> · CC0 1.0 public domain dedication.</figcaption></figure>
```

If you push at an angle, only a component of the force lies along the path. The remaining component is sideways. It might create lateral motion or be opposed by wheel constraints, depending on the cart.

The **dot product** combines two vectors into a scalar.

$$
a\cdot b=a_xb_x+a_yb_y+a_zb_z
$$

Geometrically:

$$
a\cdot b=\|a\|\|b\|\cos\theta
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/dot-shadow.svg" alt="The dot with a unit direction is a signed shadow" loading="lazy"></figure>
```

If $b$ is a unit direction, the signed projection of $a$ on $b$ is:

$$
a\cdot\hat b=\|a\|\cos\theta
$$

This gives the length of the component of $a$ along the chosen direction, including its sign.

Suppose you apply a 10 N force at 60° to the desired path. The forward component is $10\cos60^\circ=5$ N. The sideways component magnitude is $10\sin60^\circ\approx8.66$ N. The force is still 10 N in magnitude; these are perpendicular components, not two independent forces.

## 11. Read the sign of a dot product

For two nonzero arrows, the angle determines whether their dot product is positive, zero or negative.

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/dot-signs.svg" alt="Sign of the dot product tells us alignment" loading="lazy"></figure>
```

For example, take the unit direction $u=(1,0,0)$.

| Other vector | Dot with u | Meaning |
|---|---:|---|
| (2, 1, 0) | +2 | Partly aligned with +X |
| (0, 3, 0) | 0 | Perpendicular to +X |
| (-2, 1, 0) | -2 | Has a component opposite +X |

A zero dot means perpendicular **if both vectors are nonzero**. A zero vector dots to zero with everything but has no direction.

For the robot, positive progress along the route means movement partly in the route's direction. Negative progress relative to the starting point means the robot is behind the start along that axis. Sideways movement may increase total displacement without increasing projected progress.

## 12. Dot calculation, angles and safe floating-point math

Take:

$$
a=(2,1,0),\qquad b=(1,3,0)
$$

Compute:

$$
a\cdot b=2(1)+1(3)+0(0)=5
$$

Their magnitudes are $\sqrt5$ and $\sqrt{10}$. Therefore:

$$
\cos\theta=\frac{5}{\sqrt5\sqrt{10}}=\frac{5}{\sqrt{50}}\approx0.7071068
$$

$$
\theta=\arccos(0.7071068)=45^\circ
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/dot-angle.svg" alt="From components to the angle" loading="lazy"></figure>
```

To read an angle, the dot must be divided by the product of both magnitudes, or both vectors must be normalized first. A raw dot value of 5 is not a cosine.

When the input directions are normalized, their dot product should mathematically lie between -1 and +1. In floating-point arithmetic, a value such as 1.0000000002 may arise through accumulated rounding.

The inverse cosine is defined for real inputs only in [-1,1]. Therefore, clamp the normalized dot before calling acos.

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/clamp-guard.svg" alt="Clamp a normalized dot before inverse cosine" loading="lazy"></figure>
```

Clamping small rounding errors is helpful. It does not fix a missing normalization, unit mismatch or frame error. For zero-length input vectors, the angle is mathematically undefined and should be handled explicitly. The supplied source helper may return a numerical fallback through v_unit; do not interpret that value as a physically valid angle.

```{raw} html
<iframe class="m23-frame" title="Experiment — alignment, angle and projection" src="../_static/interactive/module-2.3/dot-calculator.html" height="830" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 13. Mission example — calculate the camera centering angle

This is the centering situation from Module 1.2.

The robot is at $(3.09,0,1)$ m. The marker is at $(3.0,-0.5,1)$ m. The camera is facing world -Y, so the forward unit vector is $(0,-1,0)$.

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/centering-geometry.svg" alt="The camera is near the marker but not centered" loading="lazy"></figure>
```

### Step A — calculate the line toward the marker

$$
v=p_{marker}-p_{robot}=(-0.09,-0.5,0)\ \text{m}
$$

### Step B — calculate its length

$$
\|v\|=\sqrt{(-0.09)^2+(-0.5)^2}
=\sqrt{0.2581}=0.50803543\ \text{m}
$$

### Step C — normalize the view direction

$$
\hat v\approx(-0.17717,-0.98418,0)
$$

### Step D — calculate the alignment

$$
f\cdot\hat v=(0)(-0.17717)+(-1)(-0.98418332)+0=0.98418332
$$

### Step E — read the angle

$$
\theta=\cos^{-1}(0.98418332)\approx10.20397^\circ
$$

The source identifies this as **10.204° and Lv2** in the Module 1.2 example. We preserve that reported level assignment; the full judge threshold rules are not specified by this source module.

```{raw} html
<div class="hb-card"><div class="hb-title">From positions to camera centering angle</div><div class="m12-steps"><div class="m12-step"><b class="blue">Subtract</b><br><span class="hb-caption">marker − robot</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Normalize</b><br><span class="hb-caption">unit view</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Dot</b><br><span class="hb-caption">f · u = 0.9842</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">acos</b><br><span class="hb-caption">10.204°</span></div></div><p class="hb-caption">Source assigns Lv2 to this example.</p></div>
```

The robot is physically near the marker, but the camera does not point exactly at it. This is why position/distance and camera centering are distinct metrics.

```{raw} html
<iframe class="m23-frame" title="Experiment — marker centering" src="../_static/interactive/module-2.3/centering-calculator.html" height="880" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 14. Mission example — progress along the path

A robot must move from checkpoint A to checkpoint B. Suppose the planned leg starts at

$$
p_0=(0.2,0,0)
$$

and ends at

$$
p_1=(3.2,0,1.0)
$$

All positions are in metres in the world frame.

First calculate the path displacement:

$$
d=p_1-p_0=(3,0,1)
$$

The path length is

$$
L=\sqrt{3^2+1^2}=\sqrt{10}\approx3.16228\ \text{m}
$$

Its unit direction is

$$
\hat u=d/L=(0.9486833,0,0.3162278)
$$

Now suppose the robot is at $p=(1.7,0.05,0.5)$.

Its displacement relative to the leg start is:

$$
p-p_0=(1.5,0.05,0.5)
$$

Progress is not the norm of that displacement. It is the signed projection onto the path:

$$
s=(p-p_0)\cdot\hat u
$$

$$
s=1.5(0.9486833)+0.05(0)+0.5(0.3162278)
=1.5811388\ \text{m}
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/leg-progress.svg" alt="Projection ignores the cross-track component" loading="lazy"></figure>
```

Half of the 3.16228 m leg is 1.58114 m. The robot is halfway along the path in the projected sense, even though it is 5 cm sideways from it.

Why does the 5 cm not contribute? The path direction's Y component is zero. Multiplying the offset by that zero gives no projected progress.

The actual travelled distance, cross-track error and proximity to obstacles must be evaluated separately. The projection cannot tell you whether the robot is safely on the path.

## 15. What does the 10 cm lead-limit measure?

The original source identifies projected progress as the quantity used by the fanmode 10 cm lead-limit. We can understand its purpose with an illustrative reference.

Imagine the planned position along a leg is at progress 1.65 m, while the robot's measured projected progress is 1.50 m.

$$
s_{lead}=s_{ref}-s_{actual}=1.65-1.50=0.15\ \text{m}
$$

The reference is 15 cm ahead of the robot. If a 10 cm lead cap is applied, the illustrative reference would be limited to 1.60 m.

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/lead-limit.svg" alt="Limit reference lead using projected distance" loading="lazy"></figure>
```

This helps explain why the relevant quantity is distance along the path, not straight-line separation from the start. A robot that moves sideways has not actually advanced toward the next destination along the leg.

The exact implementation and conditions for applying the cap must be checked in fanmode. This diagram demonstrates the idea and does not assert specific runtime behaviour beyond the source's stated use of projected progress.

```{raw} html
<iframe class="m23-frame" title="Experiment — path progress and cross-track error" src="../_static/interactive/module-2.3/progress-calculator.html" height="940" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 16. Cross product — why a wrench can turn a bolt

Until now, the dot product has been our tool for alignment. But what if we want to calculate how much a force causes an object to rotate?

```{raw} html
<figure class="m23-figure m23-photo"><img src="../_static/images/module-2.3/photos/adjustable-wrench.jpg" alt="A real adjustable wrench, photographed 11 April 2015. Its handle gives leverage about a bolt." loading="lazy"><figcaption>A real adjustable wrench, photographed 11 April 2015. Its handle gives leverage about a bolt. Photo: <a href="https://commons.wikimedia.org/wiki/File:AdjustableWrenchWhiteBackground.jpg">Raysonho @ Open Grid Scheduler / Grid Engine</a> · CC0 1.0 public domain dedication.</figcaption></figure>
```

Consider a wrench gripping a bolt. You apply a force to the handle. The position of your hand relative to the bolt centre is a lever-arm vector $r$. The force is another vector $F$.

Torque is their cross product:

$$
\tau=r\times F
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/lever-arm.svg" alt="The same force creates more torque farther from the pivot" loading="lazy"></figure>
```

The perpendicular distance to the force's line of action matters. A force applied near the pivot produces less torque than the same force applied farther away. If the force points directly toward or away from the pivot, it produces zero torque about that pivot.

Suppose the lever arm has length 0.07 m and the applied force is 0.06 N perpendicular to it:

$$
\|\tau\|=0.07(0.06)=0.0042\ \text{N·m}=4.2\ \text{mN·m}
$$

If the force makes a 30° angle to the lever arm, only its perpendicular part produces torque:

$$
\|\tau\|=0.07(0.06)\sin30^\circ=0.0021\ \text{N·m}
$$

That is half the maximum for those magnitudes. This is a simple explanation of why the location and direction of each Int-Ball2 fan matter.

## 17. Cross product — calculate a perpendicular axis

A cross product of two three-dimensional vectors returns another vector:

$$
a\times b=
\begin{bmatrix}
a_yb_z-a_zb_y\\
a_zb_x-a_xb_z\\
a_xb_y-a_yb_x
\end{bmatrix}
$$

Try the simplest case:

$$
a=(1,0,0),\qquad b=(0,1,0)
$$

X component: $0(0)-0(1)=0$.

Y component: $0(0)-1(0)=0$.

Z component: $1(1)-0(0)=1$.

So:

$$
a\times b=(0,0,1)
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/cross-axis.svg" alt="Right-hand rule: +X × +Y = +Z" loading="lazy"></figure>
```

In a right-handed coordinate system, +X crossed with +Y points along +Z. When viewing the XY plane from +Z, +Z points out toward the viewer.

Point the fingers of your right hand toward the first vector and curl toward the second. Your thumb gives the result's direction. The cross product is perpendicular to both input vectors when they are not parallel.

For torque use, the thumb indicates a rotation axis/direction, not the direction the robot translates.

## 18. Magnitude, area and why order matters

A cross product's magnitude is:

$$
\|a\times b\|=\|a\|\|b\|\sin\theta
$$

Geometrically this is the area of the parallelogram spanned by the two arrows.

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/cross-area.svg" alt="Cross magnitude equals the parallelogram area" loading="lazy"></figure>
```

For a 3-unit vector and a 4-unit vector at 90°, the area is $3(4)\sin90^\circ=12$ square units. At 30° the area is only $3(4)\sin30^\circ=6$. At 0° or 180° the area is zero.

For force and position, units are metres times newtons rather than square metres, so the magnitude represents torque in N·m.

Now what happens if you reverse the order?

$$
(1,0,0)\times(0,1,0)=(0,0,1)
$$

$$
(0,1,0)\times(1,0,0)=(0,0,-1)
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/cross-order.svg" alt="Reversing the cross-product order reverses the axis" loading="lazy"></figure>
```

The cross product is **anti-commutative**:

$$
b\times a=-(a\times b)
$$

And if you reverse both input vectors:

$$
(-a)\times(-b)=(-1)(-1)(a\times b)=a\times b
$$

That follows from bilinearity. We will use this property to explain why certain fans reinforce each other's torque.

```{raw} html
<iframe class="m23-frame" title="Experiment — perpendicular axis and area" src="../_static/interactive/module-2.3/cross-calculator.html" height="880" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 19. Dot and cross are connected

Imagine any angle between two arrows. The dot responds to the cosine of the angle and the cross magnitude responds to the sine.

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/dot-cross-graph.svg" alt="Dot and cross for unit vectors" loading="lazy"></figure>
```

For two unit vectors:

- Aligned: dot = 1, cross magnitude = 0.
- Perpendicular: dot = 0, cross magnitude = 1.
- Opposite: dot = -1, cross magnitude = 0.

For non-unit vectors:

$$
(a\cdot b)^2+\|a\times b\|^2=\|a\|^2\|b\|^2
$$

This is Lagrange's identity. It follows from $\cos^2\theta+\sin^2\theta=1$.

For $a=(2,1,0)$ and $b=(1,3,0)$:

$$
a\cdot b=5,\qquad a\times b=(0,0,5)
$$

$$
5^2+5^2=50=(2^2+1^2)(1^2+3^2)
$$

The identity helps test a vector library. You can calculate dot and cross products separately, then verify that the relationship still holds.

## 20. Full worked calculation — fan 0 torque arm

In Module 2.1, we learned that Int-Ball2's fans are mounted away from the centre of mass, and the eight fans have fixed diagonal directions. The source gives fan 0 position:

$$
POS_0=(0.045,0.070,0.0555)\ \text{m}
$$

The centre-of-mass offset is:

$$
CG=(0.001489,0.001363,0.000249)\ \text{m}
$$

The lever arm relative to CG is:

$$
r_0=POS_0-CG=(0.043511,0.068637,0.055251)\ \text{m}
$$

The fan direction is approximately

$$
VEC_0=(-0.754180,-0.414799,-0.509072)
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/fan-geometry.svg" alt="Fan torque uses the lever arm from the centre of mass" loading="lazy"></figure>
```

Because the fan direction is a unit vector rather than a force, the precomputed arm is:

$$
ARM_0=r_0\times VEC_0
$$

Calculate the X component:

$$
0.068637(-0.509072)-0.055251(-0.414799)
\approx-0.012023\ \text{m}
$$

Calculate the Y component:

$$
0.055251(-0.754180)-0.043511(-0.509072)
\approx-0.019519\ \text{m}
$$

Calculate the Z component:

$$
0.043511(-0.414799)-0.068637(-0.754180)
\approx0.033716\ \text{m}
$$

Therefore:

$$
ARM_0\approx(-0.012023,-0.019519,0.033716)\ \text{m}
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Fan 0 cross product (r₀ × VEC₀)</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">X component</span><p>−0.012023 m</p></div><div class="hb-panel"><span class="hb-badge green">Y component</span><p>−0.019519 m</p></div><div class="hb-panel"><span class="hb-badge orange">Z component</span><p>+0.033716 m</p></div></div><p class="hb-caption">Multiply ARM (m) by fan force (N) to get torque (N·m).</p></div>
```

At the fan limit $f=0.06$ N, force is $fVEC_0$. By bilinearity, the torque is $fARM_0$:

$$
\tau_0=0.06(-0.012023,-0.019519,0.033716)
$$

$$
\approx(-0.0007214,-0.0011711,+0.0020230)\ \text{N·m}
$$

Multiply by 1000 to obtain

$$
\tau_0\approx(-0.721,-1.171,+2.023)\ \text{mN·m}
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/fan0-torque.svg" alt="Fan 0 torque components at 0.06 N" loading="lazy"></figure>
```

The Z component is the largest in magnitude. That does not mean fan 0 alone produces a pure Z-axis rotation: it also produces X and Y torque components and translational force. Pure net commands require coordinated allocation across several fans.

Try another fan. From the source, for fan 4:

$$
r_4=(-0.046489,0.068637,-0.055749)\ \text{m}
$$

$$
VEC_4=(0.754180198,-0.414799109,0.509071634)
$$

The cross product is approximately $(0.011817,-0.018379,-0.032481)$ m. Notice how the torque component signs differ from fan 0.

```{raw} html
<iframe class="m23-frame" title="Experiment — fan lever arm and torque" src="../_static/interactive/module-2.3/fan-calculator.html" height="880" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 21. Why turning about Z is faster than turning about X

The original source gives the pure-axis torque capacities from its allocation analysis:

| Axis | Four selected fans | Sum of arm components (m) | Reported capacity (mN·m) |
|---|---|---:|---:|
| X | 1, 3, 4, 6 | 0.05045 | 3.027 |
| Y | 2, 3, 5, 6 | 0.07580 | 4.548 |
| Z | 0, 3, 6, 7 | 0.13651 | 8.190 |

Multiply each arm sum by 0.06 N and by 1000 to express the result in mN·m. The displayed rounded Z sum yields 8.1906; the source reports 8.190 using its allocation data. Small discrepancies come from rounding.

```{raw} html
<div class="hb-card"><div class="hb-title">Reported pure-axis torque capacity</div><div class="m12-barlabel"><span>X: 4 selected fans</span><b>3.027 mN·m</b></div><div class="m12-track"><div style="background:#2563eb;width:36.91%"></div></div><div class="m12-barlabel"><span>Y: 4 selected fans</span><b>4.548 mN·m</b></div><div class="m12-track"><div style="background:#16a34a;width:55.46%"></div></div><div class="m12-barlabel"><span>Z: 4 selected fans</span><b>8.190 mN·m</b></div><div class="m12-track"><div style="background:#d97706;width:99.88%"></div></div><p class="hb-caption">Same fan limit; different projected torque arms.</p></div>
```

Compare Z and X:

$$
\frac{8.190}{3.027}\approx2.706
$$

With the same fan-force limit, the reported Z torque capacity is about 2.7 times larger. The geometry of the torque arms is a major reason.

From Module 2.1, the inertia values are approximately $I_x=0.0136245$ and $I_z=0.0130568$ kg·m². Use $\alpha=\tau/I$ for ideal independent principal-axis rotation:

$$
\alpha_x=\frac{0.003027}{0.0136245}\approx0.2222\ \text{rad/s}^2
$$

$$
\alpha_z=\frac{0.008190}{0.0130568}\approx0.6273\ \text{rad/s}^2
$$

For an ideal 90° rest-to-rest turn with symmetric acceleration and braking, $T=2\sqrt{\theta/\alpha}$:

$$
T_x\approx5.32\ \text{s},\qquad T_z\approx3.16\ \text{s}
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Torque affects angular acceleration and turn time</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">X-axis turn</span><p>τ = 3.027 mN·m<br>α ≈ 0.2222 rad/s²<br>90° ideal turn ≈ 5.32 s</p></div><div class="hb-panel"><span class="hb-badge green">Z-axis turn</span><p>τ = 8.190 mN·m<br>α ≈ 0.6273 rad/s²<br>90° ideal turn ≈ 3.16 s</p></div></div><p class="hb-caption">Rest-to-rest symmetric turn: time ∝ 1/√α.</p></div>
```

The Z turn is about 1.68 times as fast in the sense of the ratio $T_x/T_z$, not 2.7 times as fast. Turn time scales with the inverse square root of angular acceleration; it does not scale inversely with torque directly.

### Why can opposite-corner fans add torque?

Ideally, if one fan's lever arm and direction are both reversed, the cross product is unchanged because the two negative signs cancel.

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/opposite-fans.svg" alt="Reverse both inputs and the cross product keeps its sign" loading="lazy"></figure>
```

In the model, positions relative to the geometric centre may be opposite, but CG has a small nonzero offset. Thus the exact lever arms need not be perfectly opposite relative to CG. Their useful Z torque components can still have the same sign and reinforce each other. The source reports that fans 0, 3, 6 and 7 add for pure +Z torque. The full allocation and feasible simultaneous force/torque must be checked against the actual project, which is not part of this pilot.

## 22. More mission examples — from vectors to contact and rotations

### Removing the normal component of a contact velocity

Imagine the robot grazing a flat wall. The unit normal $n$ points perpendicular to the wall. The contact velocity $v_c$ may have a component entering or leaving the wall and a component sliding along it.

$$
v_t=v_c-(v_c\cdot n)n
$$

Take $n=(1,0,0)$ and $v_c=(-0.06,0.12,0.02)$ m/s.

$$
v_c\cdot n=-0.06\ \text{m/s}
$$

The normal component is $(-0.06,0,0)$ m/s. Remove it:

$$
v_t=(-0.06,0.12,0.02)-(-0.06,0,0)
=(0,0.12,0.02)\ \text{m/s}
$$

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/contact-slip.svg" alt="Subtract the wall-normal velocity to isolate slip" loading="lazy"></figure>
```

Verify that $v_t\cdot n=0$. The remaining velocity is tangent to the wall. The source's contact model uses this for the tangential slip part of the friction calculation. Normal collision response and friction forces still require their own physics.

```{raw} html
<iframe class="m23-frame" title="Experiment — remove the normal part of velocity" src="../_static/interactive/module-2.3/contact-calculator.html" height="800" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Choosing a shortest-arc rotation

Suppose the robot's forward axis is $u=(1,0,0)$, and we want it to face $v=(0,1,0)$.

$$
c=u\times v=(0,0,1),\qquad d=u\cdot v=0
$$

The axis is +Z, and the angle is $\cos^{-1}(0)=90^\circ$. The source's shortest-arc method uses the normalized quaternion formed from $[c_x,c_y,c_z,1+d]$ in the ordinary non-antiparallel case.

```{raw} html
<figure class="m23-figure"><img src="../_static/images/module-2.3/shortest-arc.svg" alt="Cross gives the swing axis; dot gives the angle" loading="lazy"></figure>
```

Here the quaternion before normalization is $[0,0,1,1]$. Its norm is $\sqrt2$, yielding $[0,0,0.7071,0.7071]$.

If two input unit vectors point in exactly opposite directions, their cross product is zero and $1+d=0$. The ordinary formula then degenerates; a valid 180° rotation requires choosing a perpendicular axis. The project's special-case handling must be inspected in the actual code. This leads naturally to Module 2.4.

A further cross product used in rotational dynamics is $\omega\times(I\omega)$, the gyroscopic term introduced in earlier modules.

## 23. Where the operations live in the code

Look at the source's geometry helpers:

~~~python
def v_dot(a, b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]

def v_cross(a, b):
    return [
        a[1]*b[2] - a[2]*b[1],
        a[2]*b[0] - a[0]*b[2],
        a[0]*b[1] - a[1]*b[0]
    ]

def v_norm(a):
    return math.sqrt(v_dot(a, a))

def v_unit(a, fallback=None):
    n = v_norm(a)
    if n <= EPS:
        return list(fallback) if fallback is not None \
            else [0.0, 0.0, 0.0]
    return [a[0]/n, a[1]/n, a[2]/n]

def angle_between_deg(a, b):
    d = max(-1.0, min(1.0, v_dot(v_unit(a), v_unit(b))))
    return math.degrees(math.acos(d))
~~~

These excerpts follow the supplied source; EPS and math are assumed to be defined/imported elsewhere. As discussed, angle between zero vectors is undefined mathematically even if the source function returns a numerical fallback.

The source's torque-arm generation:

~~~python
ARM = [
    _cross([p[i]-CG[i] for i in range(3)], v)
    for p, v in zip(POS, VEC)
]
~~~

Projected progress:

~~~python
progress = g.v_dot(g.v_sub(nav[0], self.leg.p0), self.leg.u)
~~~

Contact slip with a unit normal:

~~~python
vt = g.v_sub(vc, g.v_scale(n, g.v_dot(vc, n)))
~~~

And the ordinary shortest-arc calculation:

~~~python
c = v_cross(u, v)
return q_normalize([c[0], c[1], c[2], 1.0 + d])
~~~

This excerpt assumes normalized input directions and the appropriate non-antiparallel case. Do not use it as the full function without checking the source.

```{raw} html
<div class="hb-card"><div class="hb-title">One small vector library, many mission tasks</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Position / error</span><p>Predict: p + v·dt<br>Error: c − p, norm</p></div><div class="hb-panel"><span class="hb-badge green">Align / progress</span><p>Centering: dot + acos<br>Leg progress: dot</p></div><div class="hb-panel"><span class="hb-badge orange">Torque / contact</span><p>Fan torque: r × F<br>Slip: remove normal</p></div></div></div>
```

| Source helper or location | Operation | Mission job |
|---|---|---|
| geometry.v_add | Add | Predict position, offset targets |
| geometry.v_sub | Subtract | Error and displacement |
| geometry.v_scale | Scale | Direction to velocity or force |
| geometry.v_norm | Norm | Distance and speed |
| geometry.v_unit | Normalize | Path and view direction |
| geometry.v_dot / scorer | Dot | Camera centering |
| fanmode progress | Dot | Progress along a leg |
| geometry.v_cross / fans._cross | Cross | Torque and swing axis |
| ib2sim contact | Projection subtraction | Tangential slip |
| geometry.angle_between_deg | Normalized dot, clamp, acos | Angle between headings |

Before modifying the planner, understand what these quantities represent, their units and their frames. This is how elementary geometry becomes mission behaviour.

## 24. Labs, checkpoint and next module

### Lab A — torque arms by hand

Calculate fan 0's lever arm and cross product. Repeat for fan 4 using its supplied lever arm and direction. Convert fan 0's torque at 0.06 N to mN·m.

```{raw} html
<iframe class="m23-frame" title="Lab A solution" src="../_static/interactive/module-2.3/lab-a.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — dot product at work

Calculate the camera centering angle for the robot $(3.09,0,1)$ m, marker $(3,-0.5,1)$ m and forward direction $(0,-1,0)$. Calculate the progress of the robot in Section 14. Explain why the 5 cm sideways offset adds nothing.

```{raw} html
<iframe class="m23-frame" title="Lab B solution" src="../_static/interactive/module-2.3/lab-b.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — property tests and torque-capacity checks

Run this Python exercise alongside the actual project's geometry.py and fans.py. This package includes the lesson's independent calculators, not these project implementations.

~~~python
import math
import random
import geometry as g
import fans

rng = random.Random(23)

def close(a, b, atol=1e-12):
    return math.isclose(a, b, rel_tol=1e-12, abs_tol=atol)

for _ in range(1000):
    a = [rng.uniform(-1, 1) for _ in range(3)]
    b = [rng.uniform(-1, 1) for _ in range(3)]
    ab = g.v_dot(a, b)
    ba = g.v_dot(b, a)
    c = g.v_cross(a, b)
    d = g.v_cross(b, a)

    assert close(ab, ba)
    assert all(close(x, -y) for x, y in zip(c, d))
    assert all(close(x, 0) for x in g.v_cross(a, a))
    assert close(g.v_dot(c, c) + ab*ab,
                 g.v_dot(a, a)*g.v_dot(b, b))

for axis, ids, expected in [
    (0, [1, 3, 4, 6], 3.027),
    (1, [2, 3, 5, 6], 4.548),
    (2, [0, 3, 6, 7], 8.190),
]:
    capacity = 1000 * fans.FMAX * sum(
        fans.ARM[i][axis] for i in ids
    )
    print(axis, capacity, "mN·m")
    assert math.isclose(capacity, expected, abs_tol=0.01)

print("Vector properties and reported arm sums checked")
~~~

The numerical tolerance is intentionally larger than typical floating-point error for the small bounded random vectors and allows for source-reported torque rounding. The arm-sum check tests the reported identity, not full wrench-allocation feasibility. Compare against the actual allocator if needed.

```{raw} html
<iframe class="m23-frame" title="Lab C expected results" src="../_static/interactive/module-2.3/lab-c.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — signs and the right-hand rule

What happens if you compute $F\times r$ instead of $r\times F$? Why do two reversed input vectors produce the same cross-product sign in the ideal symmetric case?

```{raw} html
<iframe class="m23-frame" title="Lab D solution" src="../_static/interactive/module-2.3/lab-d.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Checkpoint quiz

```{raw} html
<iframe class="m23-frame" title="Checkpoint quiz" src="../_static/interactive/module-2.3/checkpoint-quiz.html" height="680" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Final mental model

```{raw} html
<div class="hb-card"><div class="hb-title">Six primitive operations and normalization</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Move</span><p>Add / subtract<br>Scale, norm, unit</p></div><div class="hb-panel"><span class="hb-badge green">Align</span><p>Dot, projection<br>Angle via acos</p></div><div class="hb-panel"><span class="hb-badge orange">Turn</span><p>Cross, lever arm<br>Right-hand rule</p></div></div></div>
```

| Term | Plain description |
|---|---|
| Magnitude | Length of a vector |
| Unit vector | Direction normalized to length one |
| Projection | Signed component of an arrow along a unit direction |
| Orthogonal | Perpendicular; two nonzero vectors have zero dot |
| Dot product | Scalar measure of alignment weighted by magnitude |
| Cross product | Perpendicular vector encoding orientation and area/leverage |
| Lever arm | Vector from pivot or centre of mass to point of force application |
| Lagrange identity | The relationship connecting dot, cross and vector lengths |
| Clamp | Limit a value to a valid interval |
| Tangential slip | Component of contact velocity parallel to a surface |

**Next lesson — Module 2.4: Quaternions without fear.**

The previous module introduced quaternions as the dictionary between frames. We now understand the vector operations that make them useful. Next, we study the four numbers themselves, how to construct them, compose rotations and think about shortest-arc rotations and orientation errors.

```{raw} html
<div class="hb-card"><div class="hb-title">Next: why a 90° turn has four numbers</div><div class="m12-steps"><div class="m12-step"><b class="blue">Axis</b><br><span class="hb-caption">(0, 0, 1)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Angle</b><br><span class="hb-caption">90° (dot + acos)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Quaternion</b><br><span class="hb-caption">[0, 0, .7071, .7071]</span></div></div><p class="hb-caption">Module 2.4 explains quaternion construction and composition.</p></div>
```

Why does a 90° turn around Z use $[0,0,0.7071,0.7071]$? Why are sine and cosine evaluated at half the angle? And why is rotation composition multiplication, not simply adding four numbers?

*Teaching edition based on the supplied Module 2.3 source. Photographs are genuine and credited. Diagrams, worked examples and interactive experiments are teaching assets; the original source is preserved separately.*
