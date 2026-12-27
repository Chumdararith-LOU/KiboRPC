# Module 2.4 — Quaternions Without Fear

**Four numbers, one constraint, and every rotation the robot will ever make**

Estimated study time: 2.5–3 hours. Prerequisites: Module 2.2 (coordinate frames), Module 2.3 (vectors). You do not need to know complex numbers or advanced linear algebra before starting.

## 1. Start with the real engineering problem

Imagine Int-Ball2 floating inside the Japanese Experiment Module on the ISS. It needs to turn its camera toward a marker, keep the image level, and reach the next checkpoint without wasting time. It cannot simply assume the floor is down or that its nose always faces world +X.

A position tells us **where** the robot is. An attitude tells us **how it is oriented**. Two robots can occupy the same position yet see completely different things with their cameras.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/position-attitude.svg" alt="Same position does not mean same orientation" loading="lazy"></figure>
```

If our robot is at $(1,2,3)$ metres and turns by 90° without translating, its position is still $(1,2,3)$. Its camera direction, however, may change from world +X to world +Y. In Module 2.2 we expressed this as a transformation from robot coordinates to station coordinates. Today we learn the mathematical object that stores and performs that transformation.

By the end, you should be able to build a quaternion from an axis and angle, rotate a vector, compose and undo rotations, calculate the shortest attitude error, interpolate orientations correctly, extract camera roll, and read the actual project logic rather than treating four numbers as magic.

## 2. The three ways of describing a turn

Consider somebody standing upright facing north. Tell them to turn east, tilt up and lean sideways. Those three instructions are commonly expressed using yaw, pitch and roll (Euler angles). Another way is to tell them to pivot through one angle about a particular line. That is axis–angle.

```{raw} html
<div class="hb-card"><div class="hb-title">Three descriptions of the same Z90 turn</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge orange">Euler angles</span><p>Yaw = 90°<br>Pitch = roll = 0°<br>Ordered turns</p></div><div class="hb-panel"><span class="hb-badge green">Axis–angle</span><p>Axis = (0, 0, 1)<br>Angle = 90°<br>One fixed line</p></div><div class="hb-panel"><span class="hb-badge blue">Quaternion</span><p>[0, 0, .707, .707]<br>XYZW, unit norm<br>Four numbers</p></div></div><p class="hb-caption">All three represent the same physical orientation.</p></div>
```

A rotation matrix is another useful representation: nine entries arranged in a 3×3 matrix, subject to orthogonality and determinant constraints. Euler angles are compact and convenient for people; matrices directly transform vectors; axis–angle is intuitive; quaternions are particularly convenient for composition and smooth interpolation.

| Representation | What it describes | Main trade-off |
|---|---|---|
| Euler angles | Three ordered turns | A chart has singularities; conventions matter |
| Rotation matrix | Three rotated basis axes | Nine entries must obey constraints |
| Axis–angle | Unit axis and angle | Axis ambiguous at identity |
| Unit quaternion | Four constrained numbers | Requires a different multiplication rule |

All describe the same physical orientation when interpreted correctly. Euler angles are not wrong, and a quaternion is not a fourth direction of physical movement.

## 3. What a rotation must preserve

Take an arrow of length 5. Turn it; it must still have length 5. Take two arrows at right angles. Rotate both together; they must remain perpendicular. No stretching, reflection or translation is allowed in a pure rotation.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/rotation-invariants.svg" alt="A proper rotation preserves lengths and angles" loading="lazy"></figure>
```

In mathematics, a proper three-dimensional rotation is a matrix $R$ in $SO(3)$:

$$
R^TR=I,\qquad \det R=+1.
$$

This says the axes remain orthonormal and handedness is preserved. Consequently $\lVert Rv\rVert=\lVert v\rVert$ and $(Ru)\cdot(Rv)=u\cdot v$. For example, rotate $(3,4,0)$ by 90° around +Z: $(-4,3,0)$. Both norms equal $\sqrt{9+16}=5$. An applicable robot force keeps its magnitude when transformed, just as we learned in Module 2.3.

## 4. Why Euler angles become uncomfortable

A real historical NASA training machine made roll, pitch and yaw tangible: nested rotating mechanisms allowed trainees to experience capsule tumbling. The photograph below is the Mercury-era MASTIF rig, not a depiction of the exact Euler-angle singularity.

```{raw} html
<figure class="m24-figure m24-photo"><img src="../_static/images/module-2.4/photos/mastif-nasa.jpg" alt="NASA’s historic MASTIF multiple-axis training rig. The nested rings enabled spacecraft attitude training; this is not a demonstration of gimbal lock." loading="lazy"><figcaption>NASA’s historic MASTIF multiple-axis training rig. The nested rings enabled spacecraft attitude training; this is not a demonstration of gimbal lock. Photo: <a href="https://commons.wikimedia.org/wiki/File:GPN-2000-000596_(5554020684).jpg">NASA on The Commons, GPN-2000-000596</a> · No known copyright restrictions, as marked on Commons; resized copy.</figcaption></figure>
```

To see the mathematics, choose the aerospace-style ZYX convention with active rotations and column vectors:

$$
R=R_z(\psi)R_y(\beta)R_x(\phi),
$$

where $\psi$ is yaw, $\beta$ pitch and $\phi$ roll. The rightmost factor acts first. Each describes a rotation about an axis; the convention determines how those factors relate.

**Gimbal lock:** at pitch +90°, the roll axis becomes aligned with world −Z. Varying yaw and roll no longer gives two independent changes of attitude. At this pitch, the matrix depends on $\psi-\phi$:

$$
R=\begin{bmatrix}
0&-\sin(\psi-\phi)&\cos(\psi-\phi)\\
0&\cos(\psi-\phi)&\sin(\psi-\phi)\\
-1&0&0
\end{bmatrix}.
$$

Yaw 30°, pitch 90°, roll 10° gives exactly the same orientation as yaw 50°, pitch 90°, roll 30°. Both have yaw minus roll = 20°.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/gimbal-lock.svg" alt="Pitch +90°: yaw and roll share an axis line" loading="lazy"></figure>
```

Analogy: longitude becomes undefined at the North Pole. The Earth has not lost a dimension; the coordinate description has become singular. Likewise, the robot has **not physically lost the ability to rotate**. The Euler coordinate rates have lost their independence at that attitude.

Another issue: wraparound. Say the robot is at yaw +179° and needs to go to −179°. A naive arithmetic average gives 0°, on the opposite side of the circle. The desired shortest motion is only +2°, crossing the ±180° boundary.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/angle-wrap.svg" alt="179° to −179°: take the short route" loading="lazy"></figure>
```

Quaternions let us avoid Euler-coordinate singularities in attitude calculations. They still have their own sign ambiguity; we will deliberately handle that rather than pretend every representation is perfect.

## 5. Axis–angle: imagine a stick through a globe

Hold a globe. Its physical axle tells you which line to rotate around; how far it rotates tells you the angle. Imagine moving that axle to any direction through the centre. Euler's rotation theorem tells us that **every proper 3D rotation can be represented by a single axis and angle**, even if it originally came from many turns.

```{raw} html
<figure class="m24-figure m24-photo"><img src="../_static/images/module-2.4/photos/globe-axis.jpg" alt="A real cutaway teaching globe showing the Earth’s physical axis, photographed 1 October 2022." loading="lazy"><figcaption>A real cutaway teaching globe showing the Earth’s physical axis, photographed 1 October 2022. Photo: <a href="https://commons.wikimedia.org/wiki/File:Globus_mit_Erdachse_02.jpg">Beat Ruest</a> · CC BY-SA 4.0 (<a href="https://creativecommons.org/licenses/by-sa/4.0/">license</a>); resized copy.</figcaption></figure>
```

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/axis-angle.svg" alt="Axis direction + angle amount" loading="lazy"></figure>
```

The axis must be a unit vector $\hat u=(u_x,u_y,u_z)$, and the angle is $\theta$. For +90° around +Z, $\hat u=(0,0,1)$ and $\theta=\pi/2$ radians. The right-hand rule fixes what positive means: point your right thumb along +Z; your fingers curl from +X toward +Y.

If the axis specified is $(0,0,5)$, normalize it: $(0,0,5)/5=(0,0,1)$. It is the direction, not the magnitude, that matters. At zero angle all axes represent identity. At 180°, opposite axes represent the same attitude. A zero axis with a nonzero angle is not a meaningful physical instruction.

## 6. The quaternion recipe — why four numbers?

Our code follows ROS-style **XYZW**, scalar last:

$$
q=[x,y,z,w]=[\hat u\sin(\theta/2),\ \cos(\theta/2)].
$$

The first three values are the axis multiplied by the sine of half the angle. The final one is a scalar. Quaternion values are dimensionless; do not interpret them as position, degrees or angular velocity.

```{raw} html
<div class="hb-card"><div class="hb-title">From axis and angle to XYZW</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Vector part</span><p>û sin(θ/2)<br>(0, 0, 1) × sin 45°</p></div><div class="hb-panel"><span class="hb-badge green">Scalar part</span><p>cos(θ/2)<br>cos 45° = √2 / 2</p></div><div class="hb-panel"><span class="hb-badge orange">Result (XYZW)</span><p>[0, 0, .7071, .7071]<br>Half-angle 45° for 90° turn</p></div></div><p class="hb-caption">The physical angle is 90°; sine and cosine use 45°.</p></div>
```

For a 90° turn around +Z, the half-angle is 45°. Use $\sin45^\circ=\cos45^\circ=\sqrt{2}/2\approx0.70710678$:

$$
q=[0,0,0.70710678,0.70710678].
$$

The norm is exactly one:

$$
\begin{aligned}
\lVert q\rVert^2&=x^2+y^2+z^2+w^2\\
&=\sin^2(\theta/2)(u_x^2+u_y^2+u_z^2)+\cos^2(\theta/2)\\
&=\sin^2(\theta/2)+\cos^2(\theta/2)=1.
\end{aligned}
$$

There are four numbers with one continuous constraint, giving three degrees of freedom. Unit quaternions lie on the three-dimensional sphere $S^3$ embedded in four-dimensional space. You do not need to visualize four dimensions to perform these operations.

```{raw} html
<div class="hb-card"><div class="hb-title">One constraint leaves three degrees of freedom: x² + y² + z² + w² = 1</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">x</span><p>0</p></div><div class="hb-panel"><span class="hb-badge blue">y</span><p>0</p></div><div class="hb-panel"><span class="hb-badge blue">z</span><p>0.7071</p></div><div class="hb-panel"><span class="hb-badge green">w</span><p>0.7071</p></div></div><p class="hb-caption">Example: Z90 (rounded values shown). Exact squared sum = 1.</p></div>
```

**Convention trap:** Some mathematics books write WXYZ. If you accidentally send $[0.7071,0,0,0.7071]$ as XYZW instead of using the intended Z-axis turn, the robot interprets it as an X-axis turn. The values can all be valid while the orientation is wrong.

```{raw} html
<iframe class="m24-frame" title="Experiment — axis and half-angle" src="../_static/interactive/module-2.4/axis-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Try axis (1,1,1) and 120°. The normalized axis is each component $1/\sqrt3$; $\sin60^\circ=\sqrt3/2$. Their product is $0.5$, and $\cos60^\circ=0.5$. The quaternion is $[0.5,0.5,0.5,0.5]$.

## 7. One attitude, two quaternion signs

Here is a surprisingly useful table for turning continuously about +Z.

| Physical accumulated turn | Half-angle | Quaternion XYZW |
|---:|---:|---|
| 0° | 0° | $[0,0,0,1]$ |
| 90° | 45° | $[0,0,\sqrt2/2,\sqrt2/2]$ |
| 180° | 90° | $[0,0,1,0]$ |
| 270° | 135° | $[0,0,\sqrt2/2,-\sqrt2/2]$ |
| 360° | 180° | $[0,0,0,-1]$ |
| 720° | 360° | $[0,0,0,1]$ |

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/double-cover.svg" alt="Continuous Z turn: 360° flips sign, 720° returns" loading="lazy"></figure>
```

The joint attitude of the robot at 360° and 720° is identical to the initial attitude. Quaternions at opposite ends of $S^3$ represent the same physical rotation: $q\equiv -q$. This is the **double cover** of $SO(3)$.

The belt trick is a physical analogy: if you turn one end of a belt 360° while holding the other fixed, the resulting twist cannot be undone by continuously moving the belt without turning its ends. After 720°, it can be untangled with endpoints held fixed. The analogy illustrates the topology of continuous rotation paths, not a way to count turns from an isolated orientation sample. The sign of a lone quaternion has no physical significance.

## 8. Normalization: keep four numbers on the unit sphere

The controller may multiply thousands of orientation updates. Floating-point arithmetic can slowly introduce small errors in the norm. If we rotate using an unnormalized quaternion and its conjugate, the result scales by the squared norm.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/normalization.svg" alt="Normalize to bring the quaternion back to unit length" loading="lazy"></figure>
```

Example: a quaternion with norm 1.02 would scale a vector by $1.02^2=1.0404$, an error of 4.04%, if used in the unnormalized sandwich. For a 0.05 N force, the output magnitude would be 0.05202 N instead of 0.05 N.

Normalize by dividing each component by $\lVert q\rVert$; if the norm is essentially zero, the source uses a new identity list as a defensive fallback. That fallback prevents division by zero, but cannot recover a lost attitude estimate. In production, invalid sensor input should also be diagnosed.

~~~python
IDENTITY = [0.0, 0.0, 0.0, 1.0]
EPS = 1e-12

def q_normalize(q):
    n = math.sqrt(sum(x*x for x in q))
    if n <= EPS:
        return list(IDENTITY)
    return [x/n for x in q]
~~~

Notice the fresh list: mutating the result must not mutate the shared identity constant.

## 9. Hamilton multiplication — combine two rotations

We need an operation that combines rotations. If the robot must first turn around X, then around Z, the result should still be one quaternion. Arithmetic component-by-component multiplication is **not** that operation.

Write $a=[\mathbf a,w_a]$, $b=[\mathbf b,w_b]$. The Hamilton product uses the dot and cross products from Module 2.3:

$$
a\otimes b=[w_a\mathbf b+w_b\mathbf a+\mathbf a\times\mathbf b,\quad w_aw_b-\mathbf a\cdot\mathbf b].
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Hamilton product uses dot and cross products</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Vector part</span><p>wₐ b + wᵦ a + a × b<br>3 vector components<br>Cross gives order sensitivity.</p></div><div class="hb-panel"><span class="hb-badge green">Scalar part</span><p>wₐ wᵦ − a · b<br>1 scalar component<br>Dot is symmetric.</p></div></div><p class="hb-caption">All components refer to quaternion vector/scalar parts, not position.</p></div>
```

Expand it into the actual four components:

~~~python
def q_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [
        aw*bx + ax*bw + ay*bz - az*by,
        aw*by - ax*bz + ay*bw + az*bx,
        aw*bz + ax*by - ay*bx + az*bw,
        aw*bw - ax*bx - ay*by - az*bz,
    ]
~~~

The operation is associative, but generally not commutative. For active rotations, $a\otimes b$ means first apply $b$, then $a$ about fixed coordinates. This is like putting socks on before shoes: order is part of the instruction.

## 10. Worked calculation — two 90° turns

Let $s=c=\sqrt2/2$, and $q_z=[0,0,s,c]$. Multiply the quaternion by itself.

$$
\begin{aligned}
\mathbf v&=c(0,0,s)+c(0,0,s)+(0,0,s)\times(0,0,s)\\
&=(0,0,2cs)=(0,0,1),\\
w&=c^2-s^2=0.
\end{aligned}
$$

So $q_z\otimes q_z=[0,0,1,0]$. This is a 180° turn about Z, as expected.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/two-turns.svg" alt="Two Z90 turns make Z180" loading="lazy"></figure>
```

Check physically: starting from +X, the first turn points +Y; the second points −X. The quaternion operation has faithfully reproduced a familiar turn.

## 11. Worked calculation — the order matters

Now define $q_x=[s,0,0,c]$. For $q_z\otimes q_x$, the cross-product term is $(0,s^2,0)$. Reverse the factors and it changes to $(0,-s^2,0)$. The remaining vector terms and scalar term are the same.

$$
q_z\otimes q_x=[0.5,0.5,0.5,0.5],\qquad
q_x\otimes q_z=[0.5,-0.5,0.5,0.5].
$$

Both represent a 120° turn, because $2\arccos(0.5)=120^\circ$, but around different axes. To see the effect, start with a vector pointing +Y. In the first case, X90 moves +Y to +Z and Z90 leaves it there. In the reverse case, Z90 moves +Y to −X, and X90 leaves it there.

```{raw} html
<div class="hb-card"><div class="hb-title">Same factors, different order, different output</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">X90 then Z90</span><p>Start +Y → +Z → +Z<br>qz ⊗ qx = [.5, .5, .5, .5]<br>Angle 120°</p></div><div class="hb-panel"><span class="hb-badge orange">Z90 then X90</span><p>Start +Y → −X → −X<br>qx ⊗ qz = [.5, −.5, .5, .5]<br>Angle 120°</p></div></div><p class="hb-caption">The two composite orientations differ by a shortest angle of 120°.</p></div>
```

```{raw} html
<iframe class="m24-frame" title="Experiment — order of rotations" src="../_static/interactive/module-2.4/composition-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

A planner that reverses two quaternion factors may issue an entirely different camera direction although both quaternions have norm 1.

## 12. Conjugate and inverse — undo a turn

The conjugate changes only the signs of the three vector components:

$$
q^*=[-x,-y,-z,w].
$$

Multiplying by it gives $(0,0,0,\lVert q\rVert^2)$. The general inverse is

$$
q^{-1}=\frac{q^*}{\lVert q\rVert^2}.
$$

For a unit quaternion this is simply $q^*$, so the inverse is cheap. Geometrically, it represents a turn through the opposite angle.

```{raw} html
<div class="hb-card"><div class="hb-title">Conjugate undoes a unit rotation</div><div class="m12-steps"><div class="m12-step"><b class="blue">Body +X</b><br><span class="hb-caption">(1, 0, 0)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Apply q</b><br><span class="hb-caption">Z90</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">World +Y</b><br><span class="hb-caption">(0, 1, 0)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Apply q*</b><br><span class="hb-caption">Z−90</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Body +X</b><br><span class="hb-caption">(1, 0, 0)</span></div></div><p class="hb-caption">For a nonunit q, the inverse is q* / ‖q‖².</p></div>
```

Example: rotate body +X 90° around Z to world +Y. Rotate world +Y by the conjugate and we recover body +X. This is why the project converts a world force to the robot body via the inverse of its attitude.

## 13. The sandwich: actually rotate a vector

A vector has only three components. To use quaternion algebra, embed it as a pure quaternion: $\tilde v=[v_x,v_y,v_z,0]$.

$$
\tilde v'=q\otimes\tilde v\otimes q^*.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">The complete quaternion sandwich</div><div class="m12-steps"><div class="m12-step"><b class="blue">Embed</b><br><span class="hb-caption">(vx, vy, vz, 0)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Left product</b><br><span class="hb-caption">q ⊗ ṽ</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Right product</b><br><span class="hb-caption">(q ⊗ ṽ) ⊗ q*</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Extract</b><br><span class="hb-caption">(x, y, z)</span></div></div><p class="hb-caption">The scalar part of the final pure-vector quaternion cancels.</p></div>
```

Why not $q\otimes\tilde v$ only? Let's calculate. Choose Z90 and $v=(1,0,0)$, $q=[0,0,s,c]$.

First multiplication:

$$
q\otimes[1,0,0,0]=[c,s,0,0].
$$

The intermediate vector part points diagonally at 45°, not +Y. Its scalar happens to be zero in this case, but a single product generally can have a nonzero scalar. Do not interpret that intermediate quaternion as a 90° orientation; if treated as an attitude it would be a 180° rotation around the diagonal axis.

Now multiply on the right by $q^*=[0,0,-s,c]$:

$$
[c,s,0,0]\otimes[0,0,-s,c]=[c^2-s^2,2cs,0,0]=[0,1,0,0].
$$

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/sandwich-worked.svg" alt="A single product is not a full vector rotation" loading="lazy"></figure>
```

The scalar cancels, and the output vector is $(0,1,0)$, a full 90° rotation. In the project:

~~~python
def q_rotate(q, v):
    q = q_normalize(q)
    return q_mul(q_mul(q, [*v, 0.0]), q_conj(q))[:3]
~~~

```{raw} html
<iframe class="m24-frame" title="Experiment — the quaternion sandwich" src="../_static/interactive/module-2.4/rotate-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Try body force $(0.05,0,0)$ N using axis Z and 90°. Output $(0,0.05,0)$ N. Try $(0,0,1)$ instead; a vector parallel to the axis does not change. This is consistent with an actual rotation about a stick.

## 14. Why the half-angle is mathematically necessary

The half-angle is not a random convention. The sandwich transforms the vector part in a specific way. Let $q=[\hat u s,c]$ with $s=\sin(\theta/2)$ and $c=\cos(\theta/2)$.

The first product has vector part $cv+s(\hat u\times v)$ and scalar $-s(\hat u\cdot v)$. Multiplying this by $q^*=[-\hat u s,c]$ yields a vector part

$$
\begin{aligned}
v' &= c^2 v+cs(\hat u\times v)+s^2\hat u(\hat u\cdot v)\\
&\quad -cs(v\times\hat u)-s^2((\hat u\times v)\times\hat u)\\
&=(c^2-s^2)v+2sc(\hat u\times v)+2s^2\hat u(\hat u\cdot v).
\end{aligned}
$$

Here we used $v\times\hat u=-\hat u\times v$ and $(\hat u\times v)\times\hat u=v-\hat u(\hat u\cdot v)$. The scalar part cancels.

The double-angle identities are $c^2-s^2=\cos\theta$, $2sc=\sin\theta$, $2s^2=1-\cos\theta$. Substitute them:

$$
v'=v\cos\theta+(\hat u\times v)\sin\theta+\hat u(\hat u\cdot v)(1-\cos\theta).
$$

This is **Rodrigues' rotation formula**, the familiar formula for rotating a vector around an axis. If we stored $\sin\theta,\cos\theta$ instead, these double-angle terms would produce a turn through $2\theta$.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/rodrigues.svg" alt="Rodrigues: parallel component stays, perpendicular turns" loading="lazy"></figure>
```

A useful memory aid is that the quaternion acts on both sides of a vector. The statement that each side rotates by half an angle is only an analogy, not a literal pair of independent 3D rotations. The algebra above is the reason.

## 15. Left or right multiplication — which reference frame?

Let $q$ describe body-to-world attitude. For an additional turn $r$:

$$
q_{\text{new}}=r\otimes q\quad \text{(world-axis turn)}
$$

$$
q_{\text{new}}=q\otimes r\quad \text{(current body-axis turn)}
$$

Think about a camera pointing to the left of a room. Rotate about **the camera's own forward line**, and it rolls; rotate about a fixed horizontal line of the room, and it may tilt so it points at the ceiling.

```{raw} html
<div class="hb-card"><div class="hb-title">Incremental turn about body X or world X</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Right: q0 ⊗ qx</span><p>Initial nose: world +Y<br>Roll about own nose<br>Final nose: world +Y</p></div><div class="hb-panel"><span class="hb-badge blue">Left: qx ⊗ q0</span><p>Initial nose: world +Y<br>Turn about fixed world +X<br>Final nose: world +Z</p></div></div><p class="hb-caption">q0 is Z90; increment is X90. Side of multiplication selects the frame.</p></div>
```

Concrete example: take $q_0=q_z(90^\circ)$, camera body +X pointing world +Y. Let $r=q_x(90^\circ)$. Right multiply $q_0\otimes r$: body +X stays body +X under its own X rotation; afterwards $q_0$ converts that to world +Y. Left multiply $r\otimes q_0$: first convert body +X to +Y, then world X rotation converts +Y to +Z.

```{raw} html
<iframe class="m24-frame" title="Experiment — body or world increment" src="../_static/interactive/module-2.4/frame-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This is not a minor programming detail. In this project, angular velocity is given in body axes. Integrating it on the wrong side rotates about the wrong physical line.

## 16. How far apart are two orientations?

Suppose the target quaternion is $b$ and the current orientation is $a$. We need a single shortest angular distance, not the Euclidean distance between two four-number arrays.

The relative rotation in the initial body frame is $dq=a^*\otimes b$. For unit quaternions, the scalar part of this product is exactly

$$
dq_w=a_xb_x+a_yb_y+a_zb_z+a_wb_w=a\cdot b.
$$

The relative rotation angle is $2\arccos(dq_w)$ if the sign is chosen appropriately. Since $q$ and $-q$ describe the same attitude, use the absolute value and protect against slight rounding above one:

$$
\theta_{\rm deg}=\frac{180}{\pi}\,2\arccos\big(\min(1,|a\cdot b|)\big).
$$

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/attitude-distance.svg" alt="Quaternion arc angle is half the physical attitude distance" loading="lazy"></figure>
```

Example: $a=[0,0,0,1]$, $b=[0,0,0.7071,0.7071]$. After normalization the dot is $\sqrt2/2$. The 4D angle is 45°; physical angle is 90°. Compare $a$ with $-a$: the dot is −1. Taking its absolute value returns 0°, rather than the erroneous 360°.

For the composites in Section 11, dot $=.25-.25+.25+.25=.5$, so their attitude difference is $2\arccos(.5)=120^\circ$.

~~~python
def q_angle_deg(a, b):
    a, b = q_normalize(a), q_normalize(b)
    d = abs(sum(x*y for x, y in zip(a, b)))
    return math.degrees(2*math.acos(min(1.0, d)))
~~~

```{raw} html
<iframe class="m24-frame" title="Experiment — shortest distance and double cover" src="../_static/interactive/module-2.4/distance-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Notice the result ranges from 0° to 180°. It cannot tell which direction to turn: the next tool supplies that.

## 17. Rotation vector — an error the controller can use

A distance is only a magnitude. If the attitude error is 30°, the robot still needs to know which axis to rotate about. A rotation vector combines axis and shortest physical angle in radians:

$$
e=\hat u\,\theta.
$$

Let the unit relative quaternion be $dq=[\mathbf v,w]$. First flip its sign if $w<0$ to select the short representative. Define $s=\|\mathbf v\|$. Then

$$
\theta=2\operatorname{atan2}(s,w),\quad
\hat u=\mathbf v/s,\quad
e=\mathbf v\frac{2\operatorname{atan2}(s,w)}{s}.
$$

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/rotation-vector.svg" alt="Rotation vector = axis × shortest angle" loading="lazy"></figure>
```

For Z90, $s=0.70710678$ and $w=0.70710678$. The angle is $2\cdot\pi/4=\pi/2$. The vector is $(0,0,1.570796)$ rad.

For Z350, the raw quaternion has vector part $(0,0,\sin175^\circ)$ and scalar $\cos175^\circ<0$. Flip it: now the axis is −Z and the angle is 10°. The controller receives $(0,0,-0.174533)$ rad rather than attempting an unnecessary long turn.

~~~python
def rotvec(q):
    # Input is a unit relative quaternion.
    if q[3] < 0:
        q = [-x for x in q]
    s = math.sqrt(sum(x*x for x in q[:3]))
    if s < 1e-12:
        return [0.0, 0.0, 0.0]
    theta = 2*math.atan2(s, q[3])
    return [x*theta/s for x in q[:3]]
~~~

```{raw} html
<iframe class="m24-frame" title="Experiment — signed shortest rotation vector" src="../_static/interactive/module-2.4/rotvec-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

An exactly 180° rotation has two equally short axis directions; a vector sign convention needs care at that boundary. The zero rotation has a zero rotation vector, with no meaningful axis.

## 18. How the controller uses that error

In fanctl.wrench the source computes a body-relative error from actual attitude $q$ and reference attitude $q_r$:

~~~python
e = rotvec(g.q_mul(g.q_conj(q), qr))
~~~

The reference is interpreted relative to the current robot, not as an absolute world-space rotation vector. Imagine your actual robot yaw is 90° and reference yaw 100°. The relative quaternion is the 10° Z turn, and error is $(0,0,0.174533)$ rad. If the reference yaw is 80°, the error is $(0,0,-0.174533)$ rad.

```{raw} html
<div class="hb-card"><div class="hb-title">From current/reference attitude to body torque</div><div class="m12-steps"><div class="m12-step"><b class="blue">Current q</b><br><span class="hb-caption">Body → world</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Relative dq</b><br><span class="hb-caption">q* ⊗ qr</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">rotvec</b><br><span class="hb-caption">Axis × radians</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Controller</b><br><span class="hb-caption">Torque request</span></div></div><p class="hb-caption">Use body angular error and rate feedback; actual allocation imposes limits.</p></div>
```

The feedback controller can use a term proportional to this error, and damping based on angular velocity error, to request torque in body coordinates. This diagram explains the attitude part only; the complete wrench controller, fan limits and feedforward are covered in later modules.

## 19. Interpolation — turn smoothly between attitudes

A planner has a starting attitude and an ending attitude. It needs a reference attitude at every control update in between. If we just add their quaternion components using a linear fraction $f$,

$$
(1-f)a+fb,
$$

the result is generally not on the unit sphere. Normalizing that expression gives **nlerp**: normalized linear interpolation. It stays on the short arc after sign alignment but the angle along that arc does not advance uniformly with the fraction.

Consider a route on a globe. The surface has a curve; flying along the great circle keeps the correct path. Drawing a straight chord through the Earth and projecting its points onto the surface does not produce uniform progress along that curve.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/arc-chord.svg" alt="Interpolate on the arc, not along the chord" loading="lazy"></figure>
```

Spherical linear interpolation, or **Slerp**, advances uniformly along the shortest great-circle arc on the quaternion sphere. Physical angular speed is constant when the fraction itself grows linearly in time. A planner can choose a non-linear time profile to accelerate and brake.

## 20. Slerp step by step

Normalize $a,b$. Let $d=a\cdot b$. If $d<0$, replace $b$ with $-b$, so we choose the closer point representing the same attitude. Set $\Theta=\arccos(d)$, the 4D angle, half the physical rotation distance.

In the plane containing $a$ and $b$, the unit direction perpendicular to $a$ toward $b$ is

$$
p=\frac{b-a\cos\Theta}{\sin\Theta}.
$$

The great circle is then $q(f)=a\cos(f\Theta)+p\sin(f\Theta)$. Substitute $p$ and use the sine subtraction identity:

$$
\begin{aligned}
q(f)&=\frac{\sin((1-f)\Theta)}{\sin\Theta}a+
\frac{\sin(f\Theta)}{\sin\Theta}b.
\end{aligned}
$$

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/slerp-derivation.svg" alt="Decompose b into components along a and p" loading="lazy"></figure>
```

At $f=0$ the first weight is 1 and second 0. At $f=1$ they reverse. At $f=0.5$ the orientation is halfway along the arc. The angle advances by $f$ times the total physical angle.

~~~python
def q_slerp(a, b, f):
    a, b = q_normalize(a), q_normalize(b)
    d = sum(x*y for x, y in zip(a, b))
    if d < 0:
        b = [-x for x in b]
        d = -d
    d = min(1.0, d)
    if d > 0.9995:
        return q_normalize([(1-f)*x+f*y for x,y in zip(a,b)])
    theta = math.acos(d)
    s = math.sin(theta)
    wa = math.sin((1-f)*theta)/s
    wb = math.sin(f*theta)/s
    return q_normalize([wa*x+wb*y for x,y in zip(a,b)])
~~~

The fallback avoids division by a tiny $\sin\Theta$. At $d=0.9995$, physical distance is $2\arccos(0.9995)\cdot180/\pi\approx3.624^\circ$. Nlerp is an excellent approximation over such a tiny arc but is not exactly constant-speed.

```{raw} html
<div class="hb-card"><div class="hb-title">Near-parallel guard prevents tiny denominator</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">General arc (d ≤ 0.9995)</span><p>Use spherical sine weights<br>Exact constant arc progress</p></div><div class="hb-panel"><span class="hb-badge green">Tiny arc (d &gt; 0.9995)</span><p>Use normalized linear blend<br>Approximate arc progress</p></div></div><p class="hb-caption">At the switch threshold, the physical angle is about 3.624°.</p></div>
```

## 21. Numerical comparison — a 170° turn

Take the start $a=[0,0,0,1]$ and end $b=[0,0,\sin85^\circ,\cos85^\circ]$. End components are approximately 0.996195 and 0.087156.

For $f=0.25$, unnormalized nlerp has $z=0.25(0.996195)=0.249049$ and $w=0.75+0.25(0.087156)=0.771789$. Both components divide by the same norm, so the physical angle can be calculated directly by $2\operatorname{atan2}(0.249049,0.771789)\approx35.77^\circ$.

| Fraction $f$ | Slerp angle | Nlerp angle (approx.) |
|---:|---:|---:|
| 0 | 0° | 0° |
| 0.25 | 42.5° | 35.77° |
| 0.50 | 85° | 85° |
| 0.75 | 127.5° | 134.23° |
| 1 | 170° | 170° |

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/slerp-progress.svg" alt="170° turn: angle versus interpolation fraction" loading="lazy"></figure>
```

```{raw} html
<div class="hb-card"><div class="hb-title">Per-second nlerp angular progress, 4-second 170° turn</div><div class="m12-barlabel"><span>0 to 1 s</span><b>35.77°</b></div><div class="m12-track"><div style="background:#d97706;width:71.54%"></div></div><div class="m12-barlabel"><span>1 to 2 s</span><b>49.23°</b></div><div class="m12-track"><div style="background:#d97706;width:98.46%"></div></div><div class="m12-barlabel"><span>2 to 3 s</span><b>49.23°</b></div><div class="m12-track"><div style="background:#d97706;width:98.46%"></div></div><div class="m12-barlabel"><span>3 to 4 s</span><b>35.77°</b></div><div class="m12-track"><div style="background:#d97706;width:71.54%"></div></div><div class="m12-barlabel"><span>Slerp: every second</span><b>42.50°</b></div><div class="m12-track"><div style="background:#2563eb;width:85.00%"></div></div><p class="hb-caption">For f = t/4. Nlerp moves fastest in the middle; Slerp is constant.</p></div>
```

If the turn lasts 4 seconds and the interpolation fraction is $t/4$, each one-second interval of Slerp advances 42.5°. Nlerp advances about 35.77°, 49.23°, 49.23°, and 35.77°. Same endpoint and duration; different velocity profile.

```{raw} html
<iframe class="m24-frame" title="Experiment — Slerp versus nlerp" src="../_static/interactive/module-2.4/slerp-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The project plans the rotational reference with a controlled angle profile, so that requested angular velocity and acceleration agree with actual reference attitude. A mismatch in interpolation could make feedforward less accurate and place more burden on the fans. This example is an ideal interpolation comparison, not a measured flight trace.

## 22. Shortest arc — turn one direction into another

The next module needs to align the camera's nose with a marker. We may know only an initial unit direction $u$ and desired unit direction $v$. We can build the shortest-turn quaternion without explicitly computing an angle:

$$
q=\operatorname{normalize}([u\times v,\ 1+u\cdot v]).
$$

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/shortest-arc.svg" alt="Build a shortest turn from two directions" loading="lazy"></figure>
```

Example: $u=(1,0,0)$, $v=(0,1,0)$. Their cross is $(0,0,1)$ and dot is 0. The raw quaternion is $[0,0,1,1]$. Divide by $\sqrt2$ to get $[0,0,0.7071,0.7071]$ — Z90 again.

Why does this work? For angle $\theta$ between unit vectors, the cross magnitude is $\sin\theta=2\sin(\theta/2)\cos(\theta/2)$ and $1+\cos\theta=2\cos^2(\theta/2)$. Thus the raw norm is

$$
\sqrt{\sin^2\theta+(1+\cos\theta)^2}
=\sqrt{2+2\cos\theta}=2\cos(\theta/2).
$$

Dividing gives the axis–angle recipe we know. Exceptions: if $u=v$, we get identity. If $u=-v$, cross and $1+\text{dot}$ both vanish; choose any well-defined unit axis perpendicular to $u$ for a 180° rotation. If either direction is zero, the input is invalid.

```{raw} html
<div class="hb-card"><div class="hb-title">Shortest-arc edge cases</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Same direction (u = v)</span><p>Cross = 0, dot = +1<br>Returns identity</p></div><div class="hb-panel"><span class="hb-badge orange">Opposite directions (u = −v)</span><p>Cross = 0, dot = −1<br>Choose perpendicular axis</p></div></div><p class="hb-caption">Zero-length directions are invalid; normalize valid inputs first.</p></div>
```

```{raw} html
<iframe class="m24-frame" title="Experiment — shortest arc between directions" src="../_static/interactive/module-2.4/arc-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 23. Swing and twist — aiming is not the same as roll

Imagine using your phone camera to photograph a sign on a wall. If you rotate your phone around its viewing direction, the sign stays centred but the picture tilts. If you tilt the phone away from the sign without twisting around the chosen line, centering changes. These are different properties.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/aim-roll.svg" alt="Aim and roll measure different things" loading="lazy"></figure>
```

The judge also evaluates centering and roll separately. Centering concerns the forward direction relative to the line of sight. Roll uses a particular twist measure about the same chosen axis, not simply an Euler roll angle.

Write $q=[\mathbf v,w]$ and let $\hat a$ be the **unit** twist axis. A swing–twist factorization represents a twist about $\hat a$ followed by a swing. Except at a singular case, the twist quaternion is proportional to $[\hat a(\mathbf v\cdot\hat a),w]$. Define

$$
\operatorname{twist}(q,\hat a)=2\operatorname{atan2}(\mathbf v\cdot\hat a,w).
$$

Normalize q and choose $w\ge0$ before evaluating. The output in radians can be converted to degrees.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/twist-projection.svg" alt="Project the quaternion vector part onto the chosen axis" loading="lazy"></figure>
```

For a pure twist by $\theta$, $\mathbf v\cdot\hat a=\sin(\theta/2)$ and $w=\cos(\theta/2)$. For a pure swing around an axis perpendicular to $\hat a$ with angle below 180°, the projection is zero and the twist is zero.

At exactly 180° swing about a perpendicular axis, both the projection and scalar become zero; the decomposition is undefined. A floating-point implementation may nevertheless return a number. Do not interpret it as a unique physical twist in this singular situation.

## 24. Worked calculation — why perpendicular swing does not contaminate twist

Let the chosen view axis be $\hat a=(0,-1,0)$. Roll 30° about that line. Write $s_r=\sin15^\circ=0.258819$ and $c_r=\cos15^\circ=0.965926$.

$$
q_r=[0,-0.258819,0,0.965926].
$$

Its projection is $+0.258819$ and twist $2\operatorname{atan2}(0.258819,0.965926)=30^\circ$.

A pure swing of 40° about world X has $q_s=[0.342020,0,0,0.939693]$. The projection on −Y is zero, so the twist is zero. Now combine $q_s\otimes q_r$:

$$
q=[s_s c_r,-c_s s_r,-s_s s_r,c_s c_r]
\approx[0.330366,-0.243210,-0.088521,0.907673].
$$

The projected component and scalar are both multiplied by $\cos20^\circ$. Their **ratio**, not the projection alone, is preserved. Consequently the twist is still $2\operatorname{atan2}(0.243210,0.907673)=30^\circ$.

```{raw} html
<div class="hb-card"><div class="hb-title">View −Y: twist survives a perpendicular swing</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Roll 30°</span><p>Projection .258819<br>Scalar .965926<br>Twist 30°</p></div><div class="hb-panel"><span class="hb-badge orange">Swing 40°</span><p>Projection 0<br>Scalar .939693<br>Twist 0°</p></div><div class="hb-panel"><span class="hb-badge green">Swing ⊗ roll</span><p>Projection .243210<br>Scalar .907673<br>Twist 30°</p></div></div><p class="hb-caption">Projection and scalar scale by the same cos 20° factor.</p></div>
```

```{raw} html
<iframe class="m24-frame" title="Experiment — swing and twist about view −Y" src="../_static/interactive/module-2.4/twist-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This result holds for this non-singular swing–twist factorization with a perpendicular swing axis. An arbitrary change of pointing direction or an arbitrarily chosen twist axis does not necessarily preserve twist.

## 25. Wrap the roll error, then take its magnitude

Imagine target twist −175° and actual twist +175°. Subtracting naively gives +350°. But those twists are only 10° apart.

$$
\operatorname{wrap}_{180}(x)=(x+180)\bmod360-180.
$$

With Python's modulo semantics, $(350+180)\bmod360-180=170-180=-10^\circ$. The physical absolute roll error is $|-10|=10^\circ$.

```{raw} html
<div class="hb-card"><div class="hb-title">350° difference means −10° after wrapping</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">Unwrapped</span><p>175° − (−175°)<br>Raw = 350°</p></div><div class="hb-panel"><span class="hb-badge green">Wrapped</span><p>(350 + 180) mod 360 − 180<br>−10° → |10°|</p></div></div><p class="hb-caption">Compute both twists about the same chosen view axis.</p></div>
```

The project judge-style calculation from the source lesson is

~~~python
def q_twist_deg(q, axis):
    x, y, z, w = q_normalize(q)
    if w < 0:
        x, y, z, w = -x, -y, -z, -w
    return math.degrees(2*math.atan2(
        x*axis[0]+y*axis[1]+z*axis[2], w))

def wrap_deg(a):
    return (a+180.0) % 360.0 - 180.0

roll = abs(g.wrap_deg(g.q_twist_deg(q, view)
                      - g.q_twist_deg(spec.target_q, view)))
~~~

The function assumes a unit axis supplied by the caller; always use the same view axis for actual and target orientations. A wrapped angle lies in $[-180^\circ,180^\circ)$; the end point at exactly ±180° is equivalent.

```{raw} html
<iframe class="m24-frame" title="Experiment — roll difference across ±180°" src="../_static/interactive/module-2.4/wrap-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 26. Numerical traps and their defensive guards

| Problem | Why it happens | Guard |
|---|---|---|
| Double cover | q and −q are one attitude | Absolute dot for distance; sign flip for relative angle, Slerp and twist |
| Norm drift | Repeated floating-point multiplication | Normalize; fresh identity fallback if norm ≤ 1e-12 |
| acos precision | Values near 1 or −1 are sensitive; rounding may leave domain | Clamp; use atan2 when appropriate |
| Parallel interpolation | sin of the arc angle approaches zero | Nlerp when aligned dot > 0.9995 |
| Opposite directions | Shortest-arc cross and scalar both vanish | Select a perpendicular axis |
| Degenerate twist | Projected vector part and scalar both vanish | Identify singularity; no unique twist |

```{raw} html
<div class="hb-card"><div class="hb-title">Four common failures and their guards</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Double cover</span><p>Flip sign or take absolute dot.</p></div><div class="hb-panel"><span class="hb-badge green">Norm drift</span><p>Normalize; handle invalid zero.</p></div><div class="hb-panel"><span class="hb-badge orange">acos precision</span><p>Clamp domain; set tolerance.</p></div><div class="hb-panel"><span class="hb-badge red">Nearly parallel</span><p>Nlerp avoids tiny sine divisor.</p></div></div><p class="hb-caption">Also handle opposite directions and degenerate twist explicitly.</p></div>
```

In double precision, $\arccos(1-\epsilon)\approx\sqrt{2\epsilon}$. For $\epsilon=10^{-16}$, the 4D error is about $1.4\times10^{-8}$ radians, giving physical error about $2.8\times10^{-8}$ rad or $1.6\times10^{-6}$ degrees. This explains why checking angle equality to zero is not a sensible exact floating-point test. An attitude separation close to 180° means the absolute quaternion dot is near 0, not near 1; the arccos derivative is not singular there.

```{raw} html
<div class="hb-card"><div class="hb-title">Floating-point error is not physical aiming error</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">Dot roundoff</span><p>d ≈ 1 − 10⁻¹⁶<br>acos(d) ≈ 1.4 × 10⁻⁸ rad<br>Physical angle ≈ 1.6 × 10⁻⁶°</p></div><div class="hb-panel"><span class="hb-badge blue">Reported test tolerance</span><p>Centering &lt; 0.0001°<br>Roll &lt; 0.0001°<br>Do not compare floats to zero.</p></div></div><p class="hb-caption">Near d = 1, acos is sensitive; near d = 0, it is well conditioned.</p></div>
```

The supplied lesson says test_aim_fix uses a tolerance of 0.0001° (1e-4 degrees) for centering and roll rather than exact zero. That is a numerical tolerance, not permission to intentionally aim away from the target.

## 27. Read the repository — how the operations fit together

The source identifies these operations in geometry.py. The formulas above explain them; these are excerpts or pedagogical equivalents, not a replacement for the repository.

~~~python
def q_conj(q):
    return [-q[0], -q[1], -q[2], q[3]]

def q_from_axis_angle(axis, angle_rad):
    u = v_unit(axis, fallback=[1.0, 0.0, 0.0])
    h = 0.5 * angle_rad
    s = math.sin(h)
    return [u[0]*s, u[1]*s, u[2]*s, math.cos(h)]

BODY_X = [1.0, 0.0, 0.0]

def forward(q):
    return q_rotate(q, BODY_X)
~~~

The zero-axis fallback avoids NaN when a requested turn is essentially zero. If a physical nonzero turn is specified but the axis is zero, it is an invalid instruction, not a justified X-axis turn. The learning calculator detects that situation.

```{raw} html
<div class="hb-card"><div class="hb-title">Quaternion operations across the project</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">geometry.py</span><p>Construct · multiply · normalize<br>Rotate · distance · twist · Slerp</p></div><div class="hb-panel"><span class="hb-badge green">planner / fanctl.Leg</span><p>Relative axis + angle<br>Reference attitude profile</p></div><div class="hb-panel"><span class="hb-badge orange">fanctl.wrench / ib2sim</span><p>Body rotation vector<br>Integrate angular rate</p></div><div class="hb-panel"><span class="hb-badge red">scorer / fanmode</span><p>Centering and roll<br>Tracking error / abort</p></div></div><p class="hb-caption">Conceptual grouping of functions named in the source lesson.</p></div>
```

| Function | What it returns | Mission purpose |
|---|---|---|
| q_normalize | Unit quaternion | Defend against drift |
| q_from_axis_angle | Quaternion | Construct commanded turn |
| q_mul | Quaternion | Compose turns |
| q_conj | Quaternion | Undo a unit orientation |
| q_rotate | 3D vector | Convert body/world vectors |
| forward | 3D vector | Locate camera nose |
| q_angle_deg | Degrees | Track attitude distance |
| rotvec | 3D radians | Controller's signed axis-angle error |
| q_slerp | Quaternion | Interpolate orientation |
| q_shortest_arc | Quaternion | Re-aim a vector |
| q_twist_deg / wrap_deg | Degrees | Judge-style roll check |

### The rotational part of a planned leg

The source's fanctl.Leg extracts the shortest body-axis rotation from start q0 to end q1:

~~~python
dq = g.q_mul(g.q_conj(self.q0), self.q1)
if dq[3] < 0.0:
    dq = [-x for x in dq]
s = math.sqrt(dq[0]**2+dq[1]**2+dq[2]**2)
self.ang = 2.0 * math.atan2(s, dq[3])
self.axis = [dq[i]/s for i in range(3)] if s > 1e-9 else [1.0, 0.0, 0.0]

# Leg.ref: th is the planned angular progress at time t.
q = g.q_normalize(g.q_mul(self.q0, g.q_from_axis_angle(self.axis, th)))
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">Build the rotational reference through a leg</div><div class="m12-steps"><div class="m12-step"><b class="blue">q0, q1</b><br><span class="hb-caption">Start / end</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">dq</b><br><span class="hb-caption">q0* ⊗ q1</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Axis + angle</b><br><span class="hb-caption">Shortest sign</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Profile th(t)</b><br><span class="hb-caption">Accel / brake</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">q(t)</b><br><span class="hb-caption">q0 ⊗ incr</span></div></div><p class="hb-caption">The increment is expressed in the initial body frame.</p></div>
```

Example: q0 = Z90 and q1 = Z135. Relative rotation is Z45, with axis +Z. For angular progress th = 15°, the reference attitude is Z105. th varies according to the planned acceleration and braking profile, not necessarily linearly in time.

### Integration of body angular velocity

The simulator and prediction code update orientation using body angular velocity:

~~~python
wn = math.sqrt(sum(x*x for x in self.w))
if wn > 1e-12:
    dq = g.q_from_axis_angle(self.w, wn * self.DT)
    self.q = g.q_normalize(g.q_mul(self.q, dq))
~~~

For $\omega=(0,0,0.2)$ rad/s and $\Delta t=0.1$ s, incremental angle $=0.2(0.1)=0.02$ rad = 1.145916°. Half-angle $=0.01$ rad, so $dq\approx[0,0,0.00999983,0.99995]$. Right multiply since angular velocity is body-frame, and normalize.

```{raw} html
<div class="hb-card"><div class="hb-title">Integrate body angular velocity for one time step</div><div class="m12-steps"><div class="m12-step"><b class="blue">ω body</b><br><span class="hb-caption">0, 0, .2 rad/s</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Δt</b><br><span class="hb-caption">0.1 s</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">θ = |ω|Δt</b><br><span class="hb-caption">0.02 rad</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">dq</b><br><span class="hb-caption">Z 1.1459°</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">q ← q ⊗ dq</b><br><span class="hb-caption">Normalize</span></div></div><p class="hb-caption">Right-multiply because angular velocity is in current body axes.</p></div>
```

```{raw} html
<iframe class="m24-frame" title="Experiment — integrate body angular velocity" src="../_static/interactive/module-2.4/integration-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Tracking abort

The source's fanmode._step computes the attitude distance before deciding whether tracking has failed:

~~~python
da = g.q_angle_deg(nav[2], q)
if dp > TRACK_POS_FAIL_M or da > TRACK_ATT_FAIL_DEG:
    raise FanAbort('tracking error ...', recoverable=True)
~~~

The lesson quotes TRACK_ATT_FAIL_DEG = 60°. A 61° error exceeds it; a 59° error does not trigger that attitude condition. At exactly 60° the condition uses strictly greater than, bearing normal floating-point caveats. Position can independently trigger the abort. Thresholds are project-specific, not universal robot limits.

## 28. Case study — from quaternion math to scorer evidence

### Correcting the earlier sample-count claim

The supplied Module 2.4 corrects a mistake in earlier learning materials (Modules 1.2 and 2.3): the mirror-judge test covered **6,480 poses, not 43,000+**. Here is the arithmetic reconstructed from the stated loop defaults.

```{raw} html
<div class="hb-card"><div class="hb-title">Correction: 6,480 poses — not 43,000+</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Easy</span><p>6 checkpoints</p></div><div class="hb-panel"><span class="hb-badge blue">Normal</span><p>8 checkpoints</p></div><div class="hb-panel"><span class="hb-badge blue">Hard</span><p>10 checkpoints</p></div><div class="hb-panel"><span class="hb-badge blue">Very hard</span><p>12 checkpoints</p></div></div><p class="hb-caption">(6 + 8 + 10 + 12) × 3 cycles = 108; 108 × 60 = 6,480 poses.</p></div>
```

There are 12 courses, cycling easy, normal, hard and veryhard three times. Checkpoints per cycle: 6 + 8 + 10 + 12 = 36. Multiply by 3 cycles = 108 checkpoint instances, then 60 poses per checkpoint = 6,480.

~~~python
def test_scorer_matches_judge(Referee, n_courses=12, poses_per_cp=60):
    for i, level in enumerate(
        ["easy", "normal", "hard", "veryhard"] * (n_courses // 4)):
        ...
~~~

### What the comparison does

Each checkpoint receives randomized positional offsets and two populations of orientations. In roughly 80% of samples a random rotation up to 45° is left-multiplied with the target attitude (world perturbation). In approximately 20%, four independent Gaussian values are normalized to give a uniformly distributed random orientation. These are probabilities, so the counts need not be exactly 5,184 and 1,296.

```{raw} html
<div class="hb-card"><div class="hb-title">Two randomized pose populations</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">80% near-target (expected)</span><p>World perturbation up to 45°</p></div><div class="hb-panel"><span class="hb-badge orange">20% fully random</span><p>4 Gaussian values, normalize</p></div></div><p class="hb-caption">Probabilities, not exact realized sample counts.</p></div>
```

~~~python
off = [rng.uniform(-0.35, 0.35) for _ in range(3)]
pos = g.v_add(spec.position, off)
if rng.random() < 0.2:
    q = g.q_normalize([rng.gauss(0, 1) for _ in range(4)])
else:
    q = g.q_normalize(g.q_mul(random_rotation(45, rng), spec.target_q))
ours = scorer.evaluate(pos, q, spec)
theirs = judge_verdict(Referee, cheat, spec.id, pos, q)
# Aggregate the comparisons, then:
assert mismatched == 0
assert worst < 1e-6
~~~

The source says the test uses runpy.run_path(JUDGE) with ROS stubbed, running the actual JAXA judge.py rather than rewriting its intended behavior. It checks both discrete level matches and continuous numeric differences. Matching levels alone can conceal a wrong angular calculation.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/judge-evidence.svg" alt="One pose, two implementations, two checks" loading="lazy"></figure>
```

**Reported result from the supplied module:** 6,480 poses, zero level mismatches, maximum numeric difference below 1e-6 in the compared quantities (metres for position-related metrics, degrees for angular metrics). This is strong sampled evidence of agreement for that test setup, not mathematical proof for every possible input or assurance that an entire mission is safe. These project tests have not been rerun in this documentation package.

The source also reports W4's 24 web reports with centering ≤ 4.2° and roll ≤ 2.6°, and W12 Hard recovery with final roll 0.5°. These are reported project observations, not results generated by the standalone lesson calculators. Their value is that quaternion-based measures connect the planner's decisions to the actual reported scores.

## 29. Labs A–F — practise before revealing the answers

### Lab A — The sandwich by hand

1. Build Z90 quaternion, verifying $s=c=\sqrt2/2$.
2. Calculate $q\otimes[1,0,0,0]$ using the Hamilton product.
3. Finish by multiplying on the right by $q^*$; verify the final vector.
4. If you have the repository, compare to geometry.q_rotate.

```{raw} html
<iframe class="m24-frame" title="Lab A solution" src="../_static/interactive/module-2.4/lab-a.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — Composition and frames

1. Compute $q_z\otimes q_x$ and $q_x\otimes q_z$, each 90°.
2. Calculate the angular distance.
3. Start with q0 = Z90. Calculate forward(q0 ⊗ qx90) and forward(qx90 ⊗ q0). Describe the left/right rule.

```{raw} html
<iframe class="m24-frame" title="Lab B solution" src="../_static/interactive/module-2.4/lab-b.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — Slerp versus nlerp

Tabulate angles at f = 0.25, 0.5, 0.75 for a 170° Z-turn from identity. Compare true Slerp and normalized linear interpolation. Explain why an accurate angular velocity profile requires an interpolation rule with known progress.

```{raw} html
<iframe class="m24-frame" title="Lab C solution" src="../_static/interactive/module-2.4/lab-c.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — Twist extraction

Use view = (0,−1,0). Calculate twist for pure 30° roll, pure 40° X swing, and swing ⊗ roll. Explain why the projection and scalar change by the same factor, and why the roll metric matters when judging a camera.

```{raw} html
<iframe class="m24-frame" title="Lab D solution" src="../_static/interactive/module-2.4/lab-d.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E — Property tests across 1,000 random quaternion pairs

Do not only test the obvious axes. Use seeded four-dimensional Gaussian samples, normalize and evaluate properties. Run this example from a repository environment where geometry.py and fanctl.py are importable.

~~~python
import math, random
import geometry as g
from fanctl import rotvec
rng = random.Random(24)

def randq():
    return g.q_normalize([rng.gauss(0, 1) for _ in range(4)])

def close(a, b, tol=1e-9):
    return all(abs(x-y) <= tol for x,y in zip(a,b))

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def norm(v):
    return math.sqrt(dot(v,v))

def same_rotation(a,b):
    return min(norm([x-y for x,y in zip(a,b)]),
               norm([x+y for x,y in zip(a,b)])) < 1e-9

for _ in range(1000):
    a,b = randq(),randq()
    v = [rng.uniform(-1,1) for _ in range(3)]
    u = [rng.uniform(-1,1) for _ in range(3)]
    assert abs(norm(a)-1) < 1e-9
    assert close(g.q_mul(a,g.q_conj(a)), [0,0,0,1])
    V,U = g.q_rotate(a,v),g.q_rotate(a,u)
    assert abs(norm(V)-norm(v)) < 1e-9
    assert abs(dot(V,U)-dot(v,u)) < 1e-9
    assert g.q_angle_deg(a, [-x for x in a]) < 1e-5
    axis = g.v_unit([1.,2.,3.])
    theta = rng.uniform(0.01, math.pi-0.01)
    q = g.q_from_axis_angle(axis,theta)
    assert close(rotvec(q),[x*theta for x in axis])
    assert same_rotation(g.q_slerp(a,b,0),a)
    assert same_rotation(g.q_slerp(a,b,1),b)
    f = rng.random()
    expected = f*g.q_angle_deg(a,b)
    actual = g.q_angle_deg(a,g.q_slerp(a,b,f))
    tol = 1e-3 if abs(dot(a,b)) > .9995 else 1e-5
    assert abs(actual-expected) < tol
~~~

Choose tolerances according to the calculation: component and norm operations can use 1e-9, while acos near one may produce errors on the order of microdegrees. The nlerp fallback is approximate, so use a separate tolerance. The random rotation-vector round-trip deliberately avoids the exact 180° ambiguity.

```{raw} html
<iframe class="m24-frame" title="Lab E expected results" src="../_static/interactive/module-2.4/lab-e.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F — Build your own quaternion library

Create myquat.py, and implement the following from the formulas without copying the production code. Then compare to the existing geometry.py functions on 1,000 reproducible random inputs. Make the module you build usable for Capstone C2.

| Function | Expected result to test |
|---|---|
| normalize(q) | Unit norm; documented zero fallback |
| mul(a,b) | Correct non-commuting product |
| conj(q) | Unit quaternion inverse |
| from_axis_angle(u,theta) | XYZW, angle in radians |
| rotate(q,v) | 3-vector; preserves norm |
| angle_deg(a,b) | Shortest distance, sign invariant |
| twist_deg(q,axis) | Signed twist, document singularity |
| slerp(a,b,f) | Sign-correct arc; near-parallel fallback |

Compare quaternions up to sign when comparing physical attitudes. Test exactly identical and opposite quaternion representatives, near-parallel Slerp, zero rotation, nonunit inputs and 180° separately. For raw values, match the source's sign convention and fallback if reproducing the project API.

```{raw} html
<iframe class="m24-frame" title="Lab F guidance" src="../_static/interactive/module-2.4/lab-f.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 30. Checkpoint quiz

Try all eight source questions. Explain the answer, not just the formula.

```{raw} html
<iframe class="m24-frame" title="Checkpoint quiz — eight questions" src="../_static/interactive/module-2.4/checkpoint-quiz.html" height="800" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 31. Running glossary

| Term | Meaning |
|---|---|
| Attitude | Orientation of the robot, not position |
| SO(3) | Proper 3D rotations, preserving length, angle and handedness |
| Euler angles | Three ordered angles describing orientation locally |
| Gimbal lock | Loss of independence of Euler-coordinate rates |
| Axis–angle | Unit rotation axis and angle |
| XYZW | Vector components first, scalar last |
| Unit quaternion | Four values whose squared sum is one |
| Hamilton product | Ordered composition of quaternions |
| Conjugate | Negate vector part; inverse for unit quaternions |
| Sandwich | Rotate vector by q v q* |
| Rodrigues' formula | Classical axis–angle vector transformation |
| Double cover | q and −q represent one attitude |
| Rotation vector | Axis multiplied by shortest angle in radians |
| Slerp | Spherical linear interpolation |
| Nlerp | Normalized linear interpolation with nonuniform angular progress |
| Swing–twist | Factor rotation relative to a chosen twist axis |
| Twist | Rotation about a specified axis under this decomposition |
| Wrap | Represent angular differences in a chosen periodic interval |

## 32. Prepare for Module 2.5 — aim from here

We now have all the tools for the next lesson: dot and cross products from Module 2.3, frame transformations from Module 2.2, and quaternions to build, combine, measure and correct attitudes.

Imagine the robot stopped a little away from its nominal checkpoint position. Its stored target orientation may not point exactly at the marker from the new position. Instead of moving the entire robot again, re-aim its camera toward the actual line of sight, then correct twist about that line.

```{raw} html
<figure class="m24-figure"><img src="../_static/images/module-2.4/next-module.svg" alt="Re-aim from actual position, then correct twist" loading="lazy"></figure>
```

The supplied lesson previews this ideal geometric procedure (names follow the source pseudocode):

~~~python
swing = q_shortest_arc(forward(target_q), view)
q = q_mul(swing, target_q)
delta = wrap_deg(q_twist_deg(q, view) - q_twist_deg(target_q, view))
fix = q_from_axis_angle(view, -math.radians(delta))
return q_mul(fix, q)
~~~

Both products on the left apply world-axis rotations. In the nondegenerate geometric model, the first aligns the forward vector with view, and the second adjusts the twist without moving the forward direction. Actual execution is still subject to navigation error, dynamics, available fan torque, and judge tolerances.

Think about why the swing can change twist relative to the new view axis, and why a rotation about that axis does not change the camera's pointing direction. That question is the bridge into Module 2.5.

**Core takeaway:** A quaternion is not four random numbers. It is one rotation encoded on a unit sphere. Its algebra is a practical instrument for planning, controlling and judging the robot's orientation.
