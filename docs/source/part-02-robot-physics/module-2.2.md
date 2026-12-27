# Module 2.2 — Coordinate Frames — the Bug Factory

*Understanding why the same physical direction can have two different numerical descriptions.*

In Module 2.1, we learned that Int-Ball2 cannot accelerate or stop instantly. Its eight fans have limited force and torque, and their available thrust depends on direction.

Now we need to answer a more fundamental question.

Suppose your controller tells the robot to move in positive X. Does that mean forward relative to its camera, or toward the positive X side of the space station?

Those instructions are identical only when the robot and station's X axes are aligned. Once the robot turns, they may send it toward completely different destinations.

By the end of this module, you will understand how to translate between the robot, the station and the Gazebo simulator, use quaternion rotations, and understand how a three-axis measurement revealed what was driving the robot toward the deck in the W10 experiment.

**Prerequisite:** Module 2.1. **Recommended study time:** 90–120 minutes, including labs.

Throughout this lesson, coordinate mappings and experiment values come from the supplied project source. Illustrations are schematic, photographs show real subjects, and numerical exercises are simplified models rather than reconstructions of telemetry.

## 1. The problem before we write any code

Imagine Int-Ball2 looking toward the right of your screen. Its camera points forward. Now rotate the robot 90 degrees counterclockwise so the camera points upward.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/forward-turn.svg" alt="Forward changes; the station axes do not" loading="lazy"></figure>
```

If you ask the robot to move forward after that rotation, it should move upward in this simplified top-down view. But the station's positive X direction is still to the right.

This means:

- **Forward relative to the robot** changes when the robot turns.
- **Positive X relative to the station** does not change when the robot turns.

Imagine a checkpoint located to the right of the robot. If we accidentally send a body-frame forward instruction instead of a world-frame destination instruction, we may move upward instead of toward the checkpoint.

A perfectly functioning controller can therefore move in the wrong direction if given a vector in the wrong coordinate frame.

## 2. What is a coordinate frame?

A coordinate frame is a reference system with an origin and three perpendicular axes. Think of it as a small ruler with X, Y and Z directions attached to an object.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/coordinate-ruler.svg" alt="A frame has an origin and three axis directions" loading="lazy"></figure>
```

In a two-dimensional picture, we describe positions using X and Y. In three dimensions, we also need Z. It is essential to know both the axis directions and where the origin is.

For example, a vector written as:

$$
\vec v=(1,0,0)
$$

means one unit along the positive X direction of *some frame*. It does not specify the real-world direction until we know which frame that X axis belongs to.

A position is a location relative to an origin. A displacement, velocity or force is a vector; translating the origin does not change its components when the axes remain aligned.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/point-vector.svg" alt="A new origin changes position, not a free vector" loading="lazy"></figure>
```

Suppose two origins are separated by 2 m along X, with their axes aligned. A point at X = 5 m relative to the first origin is at X = 3 m relative to the second. But a velocity of 0.1 m/s along X is still 0.1 m/s along X in both coordinate descriptions of the same velocity (assuming their origins are not moving relative to one another).

That is why a rotation alone is enough to convert a force vector between differently oriented frames, but a point may also need a translation if the origins differ.

## 3. The station's frame — world coordinates

The world frame used in our project is called **iss_body**. Think of it as a fixed coordinate system attached to the station.

```{raw} html
<figure class="m22-figure m22-photo"><img src="../_static/images/module-2.2/photos/kibo-lindgren-nasa-2022.jpg" alt="Astronaut Kjell Lindgren inside the ISS Kibo laboratory, 18 August 2022. The photo shows the real environment, not a coordinate-axis calibration." loading="lazy"><figcaption>Astronaut Kjell Lindgren inside the ISS Kibo laboratory, 18 August 2022. The photo shows the real environment, not a coordinate-axis calibration. Photo: <a href="https://commons.wikimedia.org/wiki/File:ISS-67_NASA_astronaut_Kjell_Lindgren_poses_for_a_portrait.jpg">NASA / Bob Hines</a> · Public domain (NASA).</figcaption></figure>
```

The station is orbiting Earth, so this local world frame is not a universal, fixed coordinate system for the entire universe. It is fixed relative to the local station for our competition calculations.

In the project convention, +Z is upward relative to the local deck. A destination expressed as:

$$
p_{world}=(3.0,0.5,1.0)\ \text{m}
$$

describes a particular position in the station frame regardless of where Int-Ball2 is pointing.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/world-frame.svg" alt="The station axes define the destination" loading="lazy"></figure>
```

Checkpoint coordinates, marker coordinates, the robot's position and its reported linear velocity use this frame in the supplied codebase. The judge evaluates locations in the station, not coordinates attached to a moving camera.

## 4. The robot's frame — body coordinates

The body frame is attached to Int-Ball2. Its +X axis points along the camera/nose direction in this model. Its other axes turn with the robot as well.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/body-frame.svg" alt="The body frame rotates with the camera" loading="lazy"></figure>
```

Fan directions, fan mounting positions, torque arms, commanded force and torque, and reported angular velocity are described relative to the body in the supplied source.

Why are fan directions stored this way? A fan is physically mounted to the robot. If the robot rotates, the fan rotates with it. The fan has not changed direction relative to the robot; only its direction relative to the station has changed.

For example, fan direction components of $(0.754,0.415,0.509)$ describe a particular diagonal relative to the robot's own axes. They do not permanently refer to diagonal directions in the station.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/one-arrow-two-rulers.svg" alt="One physical arrow has two coordinate descriptions" loading="lazy"></figure>
```

The rulers in the illustration describe the same physical vector. The arrow did not move. The axes against which we measured it changed.

## 5. Analogy — navigating a ship

Imagine you are navigating a ship across the sea.

```{raw} html
<figure class="m22-figure m22-photo"><img src="../_static/images/module-2.2/photos/container-ship-dole-maya.jpg" alt="The container ship Dole Maya underway in the Gulf of Mexico on 3 June 2024." loading="lazy"><figcaption>The container ship Dole Maya underway in the Gulf of Mexico on 3 June 2024. Photo: <a href="https://commons.wikimedia.org/wiki/File:Container_Ship_Dole_Maya.jpg">GuavaTrain</a> · CC0 1.0 (public domain dedication).</figcaption></figure>
```

A map uses north, south, east and west. A ship has its own directional language:

- Bow: front of the ship.
- Stern: back.
- Port: left when facing the bow.
- Starboard: right when facing the bow.

Suppose the ship faces east, but the map says the destination is north. An instruction to travel directly ahead will go east. To travel north relative to the map, the required directional correction is toward the ship's port side.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/ship-map.svg" alt="Map north is the port side of an east-facing ship" loading="lazy"></figure>
```

Exactly the same translation happens in our robot controller. The destination is in the world frame, but the fans act in the body frame.

The analogy does not require us to pretend that a ship can slide sideways as freely as Int-Ball2; it is the two reference systems that are important.

## 6. Three rulers, not just two

There is a third coordinate system in the project: the Gazebo simulator's gravity-log frame.

```{raw} html
<div class="hb-card"><div class="hb-title">Three different coordinate systems</div><div class="m12-steps"><div class="m12-step"><b class="orange">Gazebo</b><br><span class="hb-caption">Gravity log</span><br><span class="hb-caption">(gx, gy, gz)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">ISS / world</b><br><span class="hb-caption">Station axes</span><br><span class="hb-caption">(−gy, −gx, −gz)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Robot / body</b><br><span class="hb-caption">Camera &amp; fans</span><br><span class="hb-caption">Attitude q</span></div></div><p class="hb-caption">Gazebo ↔ ISS is fixed; ISS ↔ body changes with attitude.</p></div>
```

| Frame | Attached to | Examples |
|---|---|---|
| World / iss_body | Local station | Checkpoint, position, linear velocity |
| Body / body | Robot | Fan direction, torque, angular velocity |
| Gazebo | Simulator convention | Gravity module readings |

The first two are linked by the robot's current attitude. If the robot turns, their relationship changes.

The Gazebo-to-ISS mapping is different: it is a fixed, project-specific swap-and-negate mapping established from measurements, as described in the source lesson.

Do not assume that every Gazebo model in every robotics project uses the same mapping. This one was learned for this project's simulator and checked using the W10 replay.

## 7. An easy way to understand rotation — start in 2D

Before discussing quaternions, understand a rotation with familiar trigonometry.

Suppose the robot has a yaw angle $\theta$ measured counterclockwise from world +X around world +Z. Start with the body vector:

$$
v_b=(1,0)
$$

Its world components are the horizontal and vertical projections of that vector.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/projections.svg" alt="Resolve a unit vector at 30° into X and Y" loading="lazy"></figure>
```

At 30 degrees:

$$
v_x=\cos30^\circ=0.866,\qquad v_y=\sin30^\circ=0.5
$$

At 90 degrees:

$$
v_x=\cos90^\circ=0,\qquad v_y=\sin90^\circ=1
$$

At 180 degrees:

$$
v_x=-1,\qquad v_y=0
$$

The length of each vector is still one. Only its description relative to the world axes changes.

For an arbitrary 2D body vector $(x_b,y_b)$, the rotation is:

$$
\begin{bmatrix}x_w\\y_w\end{bmatrix}
=
\begin{bmatrix}
\cos\theta&-\sin\theta\\
\sin\theta&\cos\theta
\end{bmatrix}
\begin{bmatrix}x_b\\y_b\end{bmatrix}
$$

Multiply the rows:

$$
x_w=x_b\cos\theta-y_b\sin\theta
$$

$$
y_w=x_b\sin\theta+y_b\cos\theta
$$

```{raw} html
<iframe class="m22-frame" title="Experiment — rotate between world and body" src="../_static/interactive/module-2.2/yaw-calculator.html" height="740" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Try a body vector $(1,0)$ and change the heading from 0° to 90°. Then select world-to-body. The same physical vector can be described from either ruler.

## 8. Complete calculation — a robot facing 45 degrees

Take the body-frame force:

$$
F_b=(0.06,0.02,0)\ \text{N}
$$

The robot is yawed 45 degrees. Since $\cos45^\circ=\sin45^\circ\approx0.7071068$:

$$
F_{w,x}=0.06(0.7071068)-0.02(0.7071068)
=0.0282843\ \text{N}
$$

$$
F_{w,y}=0.06(0.7071068)+0.02(0.7071068)
=0.0565685\ \text{N}
$$

$$
F_w=(0.0282843,0.0565685,0)\ \text{N}
$$

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/forty-five.svg" alt="A 45° yaw changes components, not force magnitude" loading="lazy"></figure>
```

Notice that 0.0283 and 0.0566 look completely different from 0.06 and 0.02. Nevertheless, they describe the same force in differently oriented axes.

Check the magnitude in body:

$$
\|F_b\|=\sqrt{0.06^2+0.02^2}=0.0632456\ \text{N}
$$

Check in world:

$$
\|F_w\|\approx\sqrt{0.0282843^2+0.0565685^2}=0.0632456\ \text{N}
$$

A pure rotation preserves magnitude. This is one of the simplest ways to test whether a coordinate conversion is behaving correctly.

The example is a vector-rotation exercise, not a claim that every force vector of that magnitude is feasible under simultaneous torque demands.

## 9. World-to-body is the inverse operation

Suppose the camera faces +Y in the world. This is a 90-degree counterclockwise yaw in our top-down view.

The controller decides that it needs a force of 0.05 N along world +X. What must it ask the fans to do?

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/inverse-push.svg" alt="World +X becomes body −Y at 90° yaw" loading="lazy"></figure>
```

Use the inverse yaw angle, -90°:

$$
F_b=R(-90^\circ)(0.05,0)
$$

$$
F_{b,x}=0.05\cos(-90^\circ)=0
$$

$$
F_{b,y}=0.05\sin(-90^\circ)=-0.05
$$

Therefore:

$$
F_b=(0,-0.05,0)\ \text{N}
$$

The robot needs to push toward its own negative Y side, not straight ahead.

Check your result: rotate that body-frame force back to world. At 90°, $(0,-0.05)$ maps to $(0.05,0)$.

This is also why direction-dependent capability must be evaluated in the body frame. A world direction that happened to require the strong nose axis before the robot turned may require a weaker sideways axis afterward.

## 10. Rotation in 3D — why the project uses quaternions

The previous examples use a single rotation around Z. Int-Ball2 can rotate around more than one axis.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/rotation-axes.svg" alt="A robot can turn about three different axes" loading="lazy"></figure>
```

In 3D we might have a camera facing upward, a tilted robot, or a robot that has simultaneously rolled and yawed. The sequence of rotations matters.

Euler angles (such as roll, pitch and yaw) are intuitive, but they need a carefully specified order and can have coordinate singularities. A rotation matrix is reliable but uses nine entries. A unit quaternion represents a 3D orientation using four components and avoids the angle-coordinate singularity of Euler-angle representations.

The project convention is:

$$
q=[x,y,z,w]
$$

The first three entries form the quaternion's vector part; the last is its scalar part. These are not directly roll, pitch and yaw angles.

For a unit axis $\hat n=(n_x,n_y,n_z)$ and a rotation angle $\theta$, an axis-angle quaternion is:

$$
q=\left[n_x\sin\frac\theta2,\ n_y\sin\frac\theta2,\ n_z\sin\frac\theta2,\ \cos\frac\theta2\right]
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Build a unit quaternion from axis and angle</div><div class="m12-steps"><div class="m12-step"><b class="blue">Axis</b><br><span class="hb-caption">n = (0, 0, 1)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Half angle</b><br><span class="hb-caption">θ = 90° → θ/2 = 45°</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Quaternion</b><br><span class="hb-caption">[0, 0, .7071, .7071]</span></div></div><p class="hb-caption">Physical turn remains 90°, not 45°.</p></div>
```

For a 90-degree rotation around Z:

$$
\hat n=(0,0,1),\qquad \theta/2=45^\circ
$$

$$
q=[0,0,\sin45^\circ,\cos45^\circ]
=[0,0,0.7071068,0.7071068]
$$

Its magnitude is one. The halfway angle appears because of quaternion rotation algebra; it does not mean the physical rotation is only 45°.

A quaternion and its negative describe the same physical orientation. For example, $q$ and $-q$ rotate the same vector in the same way.

## 11. How does a quaternion rotate a vector?

We follow the source convention: **q** represents the body's orientation relative to world. A three-dimensional vector is represented as a pure quaternion by appending a zero scalar part.

$$
v=[v_x,v_y,v_z,0]
$$

The forward and inverse conversions are:

$$
v_{world}=q\otimes v_{body}\otimes q^*
$$

$$
v_{body}=q^*\otimes v_{world}\otimes q
$$

Here $\otimes$ is quaternion multiplication, not ordinary elementwise multiplication.

```{raw} html
<div class="hb-card"><div class="hb-title">Quaternion rotation is a sandwich product</div><div class="m12-steps"><div class="m12-step"><b class="blue">q</b><br><span class="hb-caption">Body → world</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">v</b><br><span class="hb-caption">[vx, vy, vz, 0]</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">q*</b><br><span class="hb-caption">Conjugate</span></div></div><p class="hb-caption">Multiply q ⊗ v ⊗ q* in that order and keep the vector part.</p></div>
```

The project illustrates it as:

~~~python
def q_rotate(q, v):
    r = q_mul(
        q_mul(q, [v[0], v[1], v[2], 0.0]),
        q_conj(q)
    )
    return [r[0], r[1], r[2]]
~~~

We do the sandwich operation in quaternion space, then keep the first three components. When q is a normalized orientation quaternion, the scalar component of the resulting rotated pure quaternion is zero apart from numerical rounding.

### A calculation without skipping the algebra

Use $c=\sqrt{2}/2$ and the 90-degree Z quaternion $q=[0,0,c,c]$. Let the body force be $v=[0.05,0,0,0]$.

The quaternion multiplication rule, using vector parts $\mathbf a,\mathbf b$ and scalar parts $s,t$, is:

$$
(\mathbf a,s)\otimes(\mathbf b,t)
=(s\mathbf b+t\mathbf a+\mathbf a\times\mathbf b,\ st-\mathbf a\cdot\mathbf b)
$$

First multiply:

$$
q\otimes v=[0.05c,0.05c,0,0]
$$

Then multiply by $q^*=[0,0,-c,c]$:

$$
(q\otimes v)\otimes q^*
=[0,\ 0.1c^2,\ 0,\ 0]
=[0,\ 0.05,\ 0,\ 0]
$$

```{raw} html
<div class="hb-card"><div class="hb-title">The 90° quaternion multiplication, step by step</div><div class="m12-steps"><div class="m12-step"><b class="blue">Input v</b><br><span class="hb-caption">[.05, 0, 0, 0]</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">q ⊗ v</b><br><span class="hb-caption">[.05c, .05c, 0, 0]</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">× q*</b><br><span class="hb-caption">[0, .1c², 0, 0]</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">World</b><br><span class="hb-caption">[0, .05, 0] N</span></div></div><p class="hb-caption">c = √2/2. Scalar part returns to 0.</p></div>
```

The world-vector result is $[0,0.05,0]$ N. This agrees with the simple rotation we calculated earlier.

```{raw} html
<iframe class="m22-frame" title="Experiment — 3D quaternion rotation" src="../_static/interactive/module-2.2/quaternion-calculator.html" height="760" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This experiment allows an arbitrary rotation axis, angle and vector. It also calculates a round trip and magnitude check without relying on the project implementation.

## 12. Why does the conjugate undo the rotation?

The conjugate of $q=[x,y,z,w]$ is:

$$
q^*=[-x,-y,-z,w]
$$

For a unit quaternion:

$$
q\otimes q^*=[0,0,0,1]
$$

This is the identity rotation. The inverse of a general nonzero quaternion is $q^*/\|q\|^2$, so the conjugate equals the inverse when the quaternion is normalized.

```{raw} html
<div class="hb-card"><div class="hb-title">The conjugate returns the original vector</div><div class="m12-steps"><div class="m12-step"><b class="blue">Body</b><br><span class="hb-caption">(.05, 0, 0) N</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">q → world</b><br><span class="hb-caption">(0, .05, 0) N</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">q* → body</b><br><span class="hb-caption">(.05, 0, 0) N</span></div></div><p class="hb-caption">For a unit quaternion, q ⊗ q* = identity.</p></div>
```

If we first rotate body-to-world with q, and then rotate world-to-body using its conjugate, we get the original vector back.

For our example:

$$
(0.05,0,0)_b
\xrightarrow{q}
(0,0.05,0)_w
\xrightarrow{q^*}
(0.05,0,0)_b
$$

This round trip should be part of your automated tests. If a conversion changes vector length substantially, fails to invert, or returns the wrong answer on a known 90° test, stop and inspect it before trusting navigation.

## 13. The frame table you should keep beside your code

The supplied project's data use the following conventions. Do not generalize these ROS message conventions to every other ROS project without checking the message definitions and frame IDs.

| Quantity | Frame or meaning | Relevant source identifier |
|---|---|---|
| Position, checkpoint, marker positions | World | nav[0], spec.position |
| Linear velocity / twist.linear | World | nav[1] |
| Angular velocity / twist.angular | Body | nav[3] |
| Attitude q | Body-to-world rotation | nav[2] |
| Commanded force and torque (wrench) | Body | fanmode._publish |
| Fan direction, position and torque arm | Body | fans.VEC, POS, ARM |
| Path direction | World | Leg.u |
| Relative turn axis | Body at the starting attitude | Leg.axis, q0* ⊗ q1 |
| Reference velocity and acceleration | World | Leg.ref() v, a |
| Reference angular velocity and acceleration | Reference body | Leg.ref() w, al |
| Logged gravity reading | Gazebo | web_gravity.json |
| Converted gravity push | World | ib2sim.gravity_push |
| Target pose | World | PoseStamped, iss_body |
| Collision mesh | Model → world transformation | station.py |

```{raw} html
<div class="hb-card"><div class="hb-title">Where do the most important quantities live?</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge green">World / ISS</span><p>Position, checkpoints<br>Linear velocity<br>Gravity push</p></div><div class="hb-panel"><span class="hb-badge blue">Robot body</span><p>Force and torque<br>Fan VEC / POS / ARM<br>Inertia tensor</p></div><div class="hb-panel"><span class="hb-badge orange">Gazebo</span><p>Raw gravity log<br>Fixed matrix M<br>Not the robot frame</p></div></div><p class="hb-caption">Attitude q is the body-to-world dictionary.</p></div>
```

An important distinction: even the word *body* needs context when comparing reference and current attitudes. A vector in the planned body's frame at the reference attitude is not automatically a vector in the actual body's frame at its current attitude.

## 14. Why are linear velocity and angular velocity in different frames?

Linear velocity tells us how the robot's centre moves through the station. It is convenient to compare that velocity with the path direction and checkpoint positions in world coordinates.

Angular velocity tells us how the robot rotates. Its mass distribution is fixed relative to the robot, so it is convenient to express spin and torque along the body axes.

Recall the rotational inertia tensor from Module 2.1:

$$
I_b=\operatorname{diag}(0.0136245,0.0139967,0.0130568)\ \text{kg·m}^2
$$

When using body coordinates, this matrix remains fixed. In world coordinates, an anisotropic body's inertia tensor changes orientation with the body:

$$
I_w=R I_b R^T
$$

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/inertia-frame.svg" alt="Mass distribution stays fixed relative to body axes" loading="lazy"></figure>
```

The body-frame Euler equation for rotation is:

$$
\tau_b=I_b\alpha_b+\omega_b\times(I_b\omega_b)
$$

The second term represents gyroscopic coupling. It is not necessarily zero in arbitrary multi-axis motion.

Because linear mass is a scalar, the force-to-acceleration relation is the same in rotated frames when force and acceleration are expressed consistently:

$$
F=ma
$$

Both linear and angular velocity can mathematically be represented in either frame. This codebase chooses world linear velocity and body angular velocity because that simplifies the corresponding calculations.

## 15. The angular-velocity trap

Imagine the robot faces +Y in world coordinates and spins about its own camera/nose axis at 0.3 rad/s.

Body-frame angular velocity is:

$$
\omega_b=(0.3,0,0)\ \text{rad/s}
$$

The body X axis points along world +Y. Therefore:

$$
\omega_w=R(q)\omega_b=(0,0.3,0)\ \text{rad/s}
$$

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/angular-trap.svg" alt="Brake the actual angular velocity axis" loading="lazy"></figure>
```

Suppose a braking algorithm mistakenly reads the body vector $(0.3,0,0)$ as a world vector. It will try to brake rotation about world X instead of world Y.

This is similar to trying to stop a wheel spinning about its axle by twisting it around a different axis. The torque does not directly oppose the spin we wanted to stop.

The correct simple damping direction is opposite the actual angular velocity in a consistent frame. In body coordinates, the damping torque for this pure-axis case would be along body -X. In world coordinates, that is world -Y.

The real controller also considers allocation, angular error, reference rates and gyroscopic effects; this example isolates the axis mistake.

```{raw} html
<iframe class="m22-frame" title="Experiment — spin axis and damping direction" src="../_static/interactive/module-2.2/angular-brake.html" height="630" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 16. The third ruler — Gazebo coordinates

The source lesson established this fixed transformation from Gazebo gravity readings to the ISS/world direction:

$$
F_{ISS}=m\,(-g_y,-g_x,-g_z)
$$

For a force derived from a logged acceleration vector, the scalar mass converts acceleration to newtons. In the actual code excerpt, a scale factor **sc** is also applied. All worked examples in this lesson assume sc = 1.

```{raw} html
<div class="hb-card"><div class="hb-title">Gazebo axes → station axes</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Gazebo +X</span><p>→ ISS −Y</p></div><div class="hb-panel"><span class="hb-badge green">Gazebo +Y</span><p>→ ISS −X</p></div><div class="hb-panel"><span class="hb-badge orange">Gazebo +Z</span><p>→ ISS −Z</p></div></div><p class="hb-caption">(gx, gy, gz) → (−gy, −gx, −gz); multiply by mass for force.</p></div>
```

| Gazebo positive axis | Corresponding ISS direction |
|---|---|
| +X | -Y |
| +Y | -X |
| +Z | -Z |

If Gazebo reports a negative X, that corresponds to positive ISS Y. If Gazebo reports negative Z, that corresponds to positive ISS Z.

Think of two maps of the same place drawn with different orientations. We must use the specific conversion when comparing coordinates.

The map flips Z as well as swapping and negating X and Y. It cannot be handled correctly just by changing a sign on the first column.

## 17. Is swap-and-negate a legal three-dimensional rotation?

Represent the measured mapping with a matrix:

$$
M=\begin{bmatrix}
0&-1&0\\
-1&0&0\\
0&0&-1
\end{bmatrix}
$$

So:

$$
\begin{bmatrix}g_{ISS,x}\\g_{ISS,y}\\g_{ISS,z}\end{bmatrix}
=M\begin{bmatrix}g_x\\g_y\\g_z\end{bmatrix}
$$

A proper rotation preserves vector length and orientation (handedness). Its matrix is orthogonal with determinant +1.

Swapping X and Y alone gives a determinant of -1. Negating all three coordinates alone also gives determinant $(-1)^3=-1$.

Combining them gives:

$$
\det(M)=(-1)(-1)=+1
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Why swap plus negate is a proper rotation</div><div class="m12-steps"><div class="m12-step"><b class="orange">Swap X, Y</b><br><span class="hb-caption">det = −1</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Negate 3 axes</b><br><span class="hb-caption">det = −1</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Combine</b><br><span class="hb-caption">det = +1 (rotation)</span></div></div><p class="hb-caption">Determinants multiply: (−1)(−1) = +1.</p></div>
```

We can also check directly: each row and column has one nonzero entry of magnitude one, so $M^T M=I$. Thus M is orthogonal. With determinant +1, it is a proper rotation, not a reflection.

Which rotation? A 180-degree half-turn around the diagonal axis

$$
\hat n=\frac{(1,-1,0)}{\sqrt2}
$$

because:

$$
M\begin{bmatrix}1\\-1\\0\end{bmatrix}
=\begin{bmatrix}1\\-1\\0\end{bmatrix}
$$

The direction along the rotation axis stays fixed. An orthogonal direction in the XY plane, $(1,1,0)$, reverses, and Z reverses too. That is exactly a half-turn.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/half-turn-axis.svg" alt="The 180° rotation leaves one diagonal axis fixed" loading="lazy"></figure>
```

Since $M^2=I$, applying the same fixed transform twice returns the original vector. This is specific to this half-turn, not true of an arbitrary rotation matrix.

## 18. Four complete Gazebo-to-ISS calculations

Use the model mass $m=3.216$ kg. We want to know what a reading in the gravity log means physically.

### Example A — positive Gazebo X

$$
g=(0.0441,0,0)
$$

$$
F=3.216(0,-0.0441,0)=(0,-0.1418256,0)\ \text{N}
$$

Direction: negative ISS Y.

### Example B — negative Gazebo Y

$$
g=(0,-0.0408,0)
$$

$$
F=3.216(0.0408,0,0)=(0.1312128,0,0)\ \text{N}
$$

Direction: positive ISS X.

### Example C — positive Gazebo Z

$$
g=(0,0,0.0408)
$$

$$
F=3.216(0,0,-0.0408)=(0,0,-0.1312128)\ \text{N}
$$

Direction: negative ISS Z, toward the local deck. The original source identifies this with the W10 disturbance.

### Example D — negative Gazebo Z

$$
g=(0,0,-0.04)
$$

$$
F=3.216(0,0,0.04)=(0,0,0.12864)\ \text{N}
$$

Direction: positive ISS Z, away from the deck. This is the answer to Module 2.1's teaser.

```{raw} html
<div class="hb-card"><div class="hb-title">Four gravity readings, four mapped forces</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">g = (+.0441, 0, 0)</span><p>F = (0, −.142, 0) N<br>ISS −Y</p></div><div class="hb-panel"><span class="hb-badge green">g = (0, −.0408, 0)</span><p>F = (+.131, 0, 0) N<br>ISS +X</p></div><div class="hb-panel"><span class="hb-badge red">g = (0, 0, +.0408)</span><p>F = (0, 0, −.131) N<br>ISS −Z (deck push)</p></div><div class="hb-panel"><span class="hb-badge blue">g = (0, 0, −.04)</span><p>F = (0, 0, +.129) N<br>ISS +Z (upward)</p></div></div><p class="hb-caption">Mass 3.216 kg; scale 1.</p></div>
```

```{raw} html
<iframe class="m22-frame" title="Experiment — Gazebo gravity to ISS force" src="../_static/interactive/module-2.2/gravity-calculator.html" height="690" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Try each preset and then a mixed three-axis reading. The widget converts the full vector and its force magnitude. An axis-specific force capacity comparison is only directly valid for the matching body orientation.

## 19. Can the fans actually oppose the disturbance?

From Module 2.1, the approximate body-axis force capacities were 0.181 N in X, 0.0996 N in Y and 0.122 N in Z.

For the simple reference case where body and world axes are aligned, compare:

| Gazebo reading | ISS force magnitude | Matching body-axis cap | Comparison |
|---|---:|---:|---|
| +X 0.0441 | 0.142 N | Y: 0.0996 N | Exceeds cap |
| -Y 0.0408 | 0.131 N | X: 0.181 N | Within cap |
| +Z 0.0408 | 0.131 N | Z: 0.122 N | Exceeds cap |
| -Z 0.0400 | 0.129 N | Z: 0.122 N | Exceeds cap |

```{raw} html
<div class="hb-card"><div class="hb-title">Disturbance vs opposing axis capacity</div><div class="m12-barlabel"><span>ISS −Y pulse</span><b>0.142 N (cap 0.100 N)</b></div><div class="m12-track"><div style="background:#dc2626;width:78.34%"></div></div><div class="m12-barlabel"><span>ISS +X pulse</span><b>0.131 N (cap 0.181 N)</b></div><div class="m12-track"><div style="background:#16a34a;width:72.49%"></div></div><div class="m12-barlabel"><span>ISS −Z pulse</span><b>0.131 N (cap 0.122 N)</b></div><div class="m12-track"><div style="background:#dc2626;width:72.49%"></div></div><div class="m12-barlabel"><span>ISS +Z pulse</span><b>0.129 N (cap 0.122 N)</b></div><div class="m12-track"><div style="background:#dc2626;width:71.05%"></div></div><p class="hb-caption">Aligned body/world axes only.</p></div>
```

This comparison is orientation-dependent: ISS -Z is not necessarily body -Z. A turned robot must first rotate the world disturbance direction into body coordinates and obtain its feasible opposing force from the actual allocator. Simultaneous torque, translational corrections and reserves can further reduce available force.

For the aligned W10 illustrative reference, a 0.1312 N downward disturbance and 0.122 N upward braking force produce a remaining downward force of approximately:

$$
0.1312128-0.122=0.0092128\ \text{N}
$$

Even full ideal opposing thrust cannot exactly cancel it in that aligned comparison. But this simple residual model is not enough to reconstruct the variable attitude, motion, contact or full observed W10 excursion.

## 20. The W10 case study — how the downward push hid in the logs

The supplied experiment report describes a Normal-difficulty W10 final goal leg that sank approximately 0.146 m, contacted the deck, spun around 45°/s and reached the 60° attitude-abort threshold. The system handed control back.

The initial investigation, P1, had looked only at the logged Gazebo X column, because earlier observed pulses were on that axis.

```{raw} html
<div class="hb-card"><div class="hb-title">An X-only investigation can miss a Z pulse</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">Incomplete view</span><p>gx = 0.0000<br>Conclusion: &#x27;no disturbance&#x27;</p></div><div class="hb-panel"><span class="hb-badge green">Full 3-axis view</span><p>gx = 0.0000, gy = 0.0000<br>gz = +0.0408</p></div></div><p class="hb-caption">Always inspect all three axes.</p></div>
```

If a log contains values $(0,0,0.0408)$, examining only the first column produces the value zero. That does not mean there is no disturbance. It means only that there is no X component.

To find the hidden issue, the team rotated logged body-frame commands into world using the logged attitude. This allowed them to examine the physical direction of the robot's force relative to the station and revealed a persistent vertical fight. Looking at the complete three-axis gravity log then uncovered positive Gazebo Z for around three seconds.

```{raw} html
<div class="hb-card"><div class="hb-title">How W10 found the missed axis</div><div class="m12-steps"><div class="m12-step"><b class="red">Observe</b><br><span class="hb-caption">Sinks &amp; spins</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Convert</b><br><span class="hb-caption">Body → world</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Inspect</b><br><span class="hb-caption">All 3 axes</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Replay</b><br><span class="hb-caption">Web vs offline</span></div></div><p class="hb-caption">Convert to one frame before comparing.</p></div>
```

The mapping converted that reading into a downward ISS force of about 0.131 N.

### How much clearance did the robot have?

The source says the nominal centre-to-deck distance was 0.104 m and the spherical collision radius was 0.100 m.

$$
\text{Skin-to-deck clearance}=0.104-0.100=0.004\ \text{m}
$$

Only four millimetres of nominal clearance remained in that geometric example.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/deck-clearance.svg" alt="Only 4 mm of nominal skin-to-deck clearance" loading="lazy"></figure>
```

### What could the pulse do without opposition?

If we assume a constant -0.0408 m/s² world acceleration for three seconds and initial vertical velocity zero, then:

$$
\Delta v=at=(-0.0408)(3)=-0.1224\ \text{m/s}
$$

$$
\Delta z=\frac12at^2=\frac12(-0.0408)(3^2)=-0.1836\ \text{m}
$$

The hypothetical unopposed displacement has magnitude 18.36 cm, about 46 times the 4 mm clearance. The reported run's excursion of about 0.146 m is an observation, while 0.1836 m is an idealized unopposed calculation; they are not interchangeable.

```{raw} html
<iframe class="m22-frame" title="Experiment — vertical pulse versus deck clearance" src="../_static/interactive/module-2.2/pulse-calculator.html" height="690" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

As an additional sensitivity example, suppose an ideal constant 0.122 N upward force was applied throughout the three seconds, with aligned axes and zero initial vertical velocity. The residual acceleration would be about $-0.00286$ m/s², giving about 1.29 cm of downward displacement. Even this simplified best-effort comparison exceeds the 4 mm nominal clearance. The actual run is more complicated; do not interpret this as a fit to its trajectory.

## 21. Reading evidence instead of guessing a controller fault

A collision can transfer angular momentum to a robot. If a robot suddenly spins faster than normal fan torque could account for over the observed spin-up interval, contact becomes a plausible explanation.

For context, the supplied source cites a spin near 0.75 rad/s (about 43°/s) and a torque estimate of around 20 mN·m, compared with approximately 8 mN·m maximum fan torque. We need a spin-up time to calculate torque from angular velocity; speed alone is not torque.

For an illustrative half-second spin-up about an axis with inertia $I=0.013$ kg·m²:

$$
\alpha=\frac{0.75-0}{0.5}=1.5\ \text{rad/s}^2
$$

$$
\tau=I\alpha=0.013(1.5)=0.0195\ \text{N·m}=19.5\ \text{mN·m}
$$

This example shows how the scale of the estimate could arise. It does not assert the actual W10 spin-up duration.

```{raw} html
<div class="hb-card"><div class="hb-title">Torque scale in the spin-up illustration</div><div class="m12-barlabel"><span>Fan Z torque cap</span><b>8.19 mN·m</b></div><div class="m12-track"><div style="background:#2563eb;width:42.00%"></div></div><div class="m12-barlabel"><span>0.5 s spin-up</span><b>19.5 mN·m</b></div><div class="m12-track"><div style="background:#d97706;width:100.00%"></div></div><p class="hb-caption">I = 0.013 kg·m², Δω = 0.75 rad/s, Δt = 0.5 s.</p></div>
```

The source also reports that JAXA was silent and airflow was limited to approximately 0.027 N. The team replayed the logged gravity course offline, comparing approximately 0.13 m / 61° in the replay with 0.13 m / 60° in the web comparison. The source separately reports the 0.146 m excursion; these are source-reported figures, not independently verified or assumed to be identical measurements.

```{raw} html
<div class="hb-card"><div class="hb-title">Reported web and offline comparison</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Web comparison</span><p>Displacement: ≈ 0.13 m<br>Attitude change: ≈ 60°</p></div><div class="hb-panel"><span class="hb-badge green">Offline replay</span><p>Displacement: ≈ 0.13 m<br>Attitude change: ≈ 61°</p></div></div><p class="hb-caption">Reported source figures.</p></div>
```

An engineer should preserve the important chain of evidence:

1. An unexpected trajectory was observed.
2. The initial analysis omitted one relevant coordinate.
3. Commands were transformed to a common world frame.
4. The full gravity vector was inspected.
5. A replay reproduced comparable behaviour.

Without raw telemetry we cannot reconstruct the exact physical trajectory or definitively isolate every contributing effect. But the supplied experiment explains why the omitted Z column was a critical piece of evidence.

## 22. Follow the actual controller through each frame boundary

Let us connect the logic to the code.

First, the target pose is given in station coordinates:

~~~python
target.header.frame_id = 'iss_body'
~~~

The planner decides where to go and the position/velocity controller computes acceleration in world coordinates. In a simple pedagogical PD example:

$$
a_w=K_p(p_{target,w}-p_w)+K_d(v_{ref,w}-v_w)
$$

With a stationary target 0.4 m along world +X, current velocity 0.1 m/s along +X, $K_p=0.1$ s⁻² and $K_d=0.3$ s⁻¹:

$$
a_{w,x}=0.1(0.4)+0.3(0-0.1)=0.01\ \text{m/s}^2
$$

$$
F_w=ma_w=(0.03216,0,0)\ \text{N}
$$

If the robot is yawed 90°, that becomes $F_b=(0,-0.03216,0)$ N. These gains are chosen for explanation, not taken as production settings.

```{raw} html
<div class="hb-card"><div class="hb-title">One wrench crosses multiple frame boundaries</div><div class="m12-steps"><div class="m12-step"><b class="green">World PD</b><br><span class="hb-caption">a_cmd</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">World F</b><br><span class="hb-caption">m × a_cmd</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Body F</b><br><span class="hb-caption">q* → fans</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Sim step</b><br><span class="hb-caption">q → world</span></div></div><p class="hb-caption">Target frame_id = iss_body; wrench frame_id = body.</p></div>
```

The supplied source shows the conversions within fanctl.wrench:

~~~python
e = rotvec(q_mul(q_conj(q), qr))
wr_b = q_rotate(q_conj(q), q_rotate(qr, wr))
# F_w is formed from MASS * a_cmd[k] for each axis
F = q_rotate(q_conj(q), F_w)
a_real = q_scale(q_rotate(q, F), 1/MASS)
~~~

The first line computes the relative attitude error in the current body frame. The second takes a reference angular rate in the reference body's frame, rotates it into world with qr, then rotates that world quantity into the current body with q_conj(q).

```{raw} html
<div class="hb-card"><div class="hb-title">Reference body and current body can differ</div><div class="m12-steps"><div class="m12-step"><b class="blue">Ref. body</b><br><span class="hb-caption">wr = (.2,0,0)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">World</b><br><span class="hb-caption">(0, .2, 0)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Cur. body</b><br><span class="hb-caption">(0, .2, 0)</span></div></div><p class="hb-caption">Convert through world to compare angular velocities.</p></div>
```

For example, if qr represents 90° yaw, current q represents 0° yaw and reference-body rate is $(0.2,0,0)$, the reference rate in world is $(0,0.2,0)$, which is also $(0,0.2,0)$ in the current body (at zero yaw).

When returning to a path, return_speed converts the world direction into body to query available force capacity:

~~~python
u_b = q_rotate(q_conj(q), e/d)
~~~

The publish boundary identifies the wrench as body:

~~~python
msg.header.frame_id = 'body'
~~~

The simulator then converts the applied body force back to world before combining world-frame disturbances:

~~~python
Fw = q_rotate(self.q, Fb)
# Linear acceleration: world
a = [(Fw[i] + dist_f[i]) / (MASS*mk) + gp[i]/MASS
     for i in range(3)]
# Angular acceleration: body
wd = [(Tb[i] + dist_t[i] - mk*gyro[i]) / (INERTIA[i]*mk)
      for i in range(3)]
~~~

And the source gravity helper contains the special fixed mapping:

~~~python
return [-gy * MASS * sc, -gx * MASS * sc, -gz * MASS * sc]
~~~

These snippets are excerpts or pedagogical reformattings of the supplied module, not complete runnable controllers. The meaning of mk, other helper implementations and exact allocator interfaces must be checked in the actual repository.

Finally, the mesh transform in station.py is another boundary: from its model coordinates into station coordinates. The source states that it was established by fitting marker locations rather than guessing the mapping.

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/mesh-registration.svg" alt="Register model frames using corresponding markers" loading="lazy"></figure>
```

## 23. A practical frame discipline for debugging

Use frame names in variables when a calculation crosses a boundary. For example, force_world, force_body, gravity_gazebo and angular_rate_body are more informative than four variables all called v.

```{raw} html
<div class="hb-card"><div class="hb-title">Four checks before combining any vectors</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">1. Label frame</span><p>world, body, or Gazebo</p></div><div class="hb-panel"><span class="hb-badge green">2. Convert</span><p>q / q* or fixed M</p></div><div class="hb-panel"><span class="hb-badge orange">3. Sanity check</span><p>90° turn, magnitude, round trip</p></div><div class="hb-panel"><span class="hb-badge red">4. All 3 axes</span><p>Sync attitude &amp; logs</p></div></div><p class="hb-caption">Never add vectors from different coordinate systems.</p></div>
```

Never add a Gazebo disturbance directly to a body-frame fan force. Convert each quantity into the same frame first.

For a bug investigation:

- Write down the frame of every vector, together with its unit.
- Identify whether it is a position or a free vector; points may require an origin translation.
- Verify the direction of the rotation. Check a known 90-degree case.
- Normalize orientation quaternions if required by your interface.
- Log all three components, timestamps and attitude data. For diagnosis, express vectors at comparable times and in the same frame.
- Compare the rotated force with the body-frame capability at the actual attitude.
- Confirm a suspected cause with test evidence or replay.

Frame mistakes are especially dangerous because the code may have valid types, dimensions and plausible numbers while silently describing the wrong physical vector.

## 24. Practical labs, checkpoint and what comes next

Try the exercises before revealing their solutions. The interactive experiments earlier in the lesson can serve as independent checks.

### Lab A — Rotate and undo

The robot faces world +Y, using a 90° Z rotation. Convert the body vector $[0.05,0,0]$ to world, then back using the conjugate. Verify manually and with the project's geometry.py.

```{raw} html
<iframe class="m22-frame" title="Lab A solution" src="../_static/interactive/module-2.2/lab-a.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — Convert the full gravity log

Convert $(0.0441,0,0)$, $(0,-0.0408,0)$, $(0,0,0.0408)$ and $(0,0,-0.04)$ to ISS forces using mass 3.216 kg and scale one. Name every direction and compare with the matching reference-body axis caps (assuming alignment).

```{raw} html
<iframe class="m22-frame" title="Lab B solution" src="../_static/interactive/module-2.2/lab-b.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — Property tests in Python

Run beside the actual geometry.py from the project. These tests assume the source's XYZW convention and helper signatures. If your actual file differs, adapt the import/interface without changing the expected properties.

~~~python
import math
import random
import geometry as g

rng = random.Random(22)

def close(a, b, tol=1e-9):
    return all(abs(x-y) < tol for x, y in zip(a, b))

for _ in range(1000):
    raw = [rng.gauss(0, 1) for _ in range(4)]
    n = math.sqrt(sum(x*x for x in raw))
    q = [x/n for x in raw]
    v = [rng.uniform(-1, 1) for _ in range(3)]
    w = g.q_rotate(q, v)
    back = g.q_rotate(g.q_conj(q), w)
    assert close(v, back)
    assert abs(sum(x*x for x in v)
               - sum(x*x for x in w)) < 1e-9

M = [[0, -1, 0], [-1, 0, 0], [0, 0, -1]]

def mv(M, v):
    return [sum(a*b for a, b in zip(row, v)) for row in M]

assert mv(M, [1, -1, 0]) == [1, -1, 0]
assert mv(M, mv(M, [2, 3, 4])) == [2, 3, 4]

def det3(A):
    a,b,c = A[0]
    d,e,f = A[1]
    h,i,j = A[2]
    return a*(e*j-f*i)-b*(d*j-f*h)+c*(d*i-e*h)

assert det3(M) == 1
print("Frame property tests passed")
~~~

The pilot does not include the actual repository implementation of geometry.py. We test the standalone lesson's calculator math, while you should run the project property tests against your own checkout.

```{raw} html
<iframe class="m22-frame" title="Lab C expected results" src="../_static/interactive/module-2.2/lab-c.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — Angular trap

At yaw 90°, convert body angular velocity $(0.3,0,0)$ rad/s to world. Explain why an incorrectly interpreted world-X braking torque is not the intended spin brake.

```{raw} html
<iframe class="m22-frame" title="Lab D solution" src="../_static/interactive/module-2.2/lab-d.html" height="160" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Checkpoint quiz

```{raw} html
<iframe class="m22-frame" title="Checkpoint quiz" src="../_static/interactive/module-2.2/checkpoint-quiz.html" height="680" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Running glossary

| Concept | Meaning |
|---|---|
| Frame | Origin and axes specifying what coordinates mean |
| World / iss_body | Station-relative reference system |
| Body / body | Robot-relative reference system |
| Gazebo | Third frame used in the supplied gravity log |
| Attitude | Orientation of the body relative to world |
| Quaternion | Four-component representation of rotation |
| Conjugate | Inverse of a unit quaternion |
| Wrench | Force and torque together |
| Twist | Linear and angular velocity together |
| Proper rotation | Orthogonal transformation with determinant +1 |
| Reflection | Orthogonal transformation with determinant -1 |
| Frame boundary | A point where a quantity changes coordinate representations |

```{raw} html
<div class="hb-card"><div class="hb-title">The station decides where; the body decides how</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge green">World</span><p>Checkpoints &amp; path<br>Linear motion<br>PD reference</p></div><div class="hb-panel"><span class="hb-badge blue">Body</span><p>Fan allocation<br>Torque &amp; spin<br>Inertia tensor</p></div><div class="hb-panel"><span class="hb-badge orange">Gazebo</span><p>Gravity reading<br>M: swap + negate<br>Convert to world</p></div></div><p class="hb-caption">q and q* link world and body.</p></div>
```

**Remember these three transformations:**

$$
v_w=q\otimes v_b\otimes q^*
$$

$$
v_b=q^*\otimes v_w\otimes q
$$

$$
F_{ISS}=m(-g_y,-g_x,-g_z)
$$

The central lesson is not to memorize a random arrangement of plus and minus signs. It is to understand which ruler a number is written against, and convert it exactly once when it crosses a frame boundary.

**Next lesson — Module 2.3: Vector math, built from zero.**

We have learned how to translate vectors between reference frames. Next, we learn how to combine vectors, calculate their lengths and unit directions, and use the dot and cross products.

If a fan is mounted 7 cm from the centre of the robot and pushes in a diagonal direction, how can we calculate the direction and magnitude of the torque it produces? And how can the judge compare the camera direction with a target direction using the shadow of one arrow on another?

```{raw} html
<figure class="m22-figure"><img src="../_static/images/module-2.2/next-vector-math.svg" alt="Next: vector products explain torque and alignment" loading="lazy"></figure>
```

*Teaching edition based on the supplied Module 2.2 source. Photographs are genuine and credited; diagrams, experiments and illustrative numerical examples are newly authored or adapted for this lesson.*
