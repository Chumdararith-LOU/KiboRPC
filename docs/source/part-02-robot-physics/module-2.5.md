# Module 2.5 — The Aiming Geometry — aim_from_here

**Point the camera at the marker from where the robot actually is, then match the judge's expected roll.**

Track: Master. Estimated study time: 90–120 minutes. Prerequisites: Modules 2.1–2.4 (robot hardware, frames, vector math, quaternions, swing and twist). Files from the supplied lesson: geometry.py, scorer.py, user_template.py, test_offline.py.

## 1. Why the robot can arrive correctly but still lose points

Imagine Int-Ball2 is moving toward a checkpoint in Kibo. The judge expects the camera to look at a marker on the wall. The robot receives a checkpoint position and a target quaternion. Unfortunately, it may not stop at exactly the intended location.

Three separate conditions matter for a checkpoint visit: distance from the checkpoint, centering of the camera and roll relative to the expected orientation. The weakest measured band determines the overall level. A robot can be within the highest distance band but miss the highest angle band.

```{raw} html
<div class="hb-card"><div class="hb-title">Checkpoint visit: the weakest measured band wins</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge green">Distance</span><p>9 cm → Lv3<br>Within 10 cm</p></div><div class="hb-panel"><span class="hb-badge red">Centering</span><p>10.204° → Lv2<br>Beyond 10°</p></div><div class="hb-panel"><span class="hb-badge green">Roll</span><p>0° → Lv3<br>Same reference</p></div></div><p class="hb-caption">Overall level = 2. Source example bands only; complete report also checks hold conditions.</p></div>
```

The supplied source reports arrival errors around 1.0–1.5 cm for the JAXA controller (E1), web arrival error up to 2.4 cm, and a deliberate 4 cm short stop in v1.7. These are observations or planned offsets from the project record, not universal robot properties.

Today's goal is to understand the geometric correction. It does not teleport the robot, accelerate the fans or change the scoring clock. It constructs a better attitude for a chosen robot position, and the controller must still physically achieve it.

By the end you can calculate the position-to-angle leak, explain why simply re-aiming may change roll, prove the twist correction, reproduce three numerical examples, and explain how v1.7 combined edge targeting and attitude correction.

## 2. The camera analogy: two independent checks, one order

Think of filming a painting with a camera on a tripod. Tilt or pan the camera to keep the painting in the middle. Rotate the camera around its lens axis to adjust the frame's tilt. These are different operations.

```{raw} html
<figure class="m25-figure m25-photo"><img src="../_static/images/module-2.5/photos/broadcast-camera.jpg" alt="A real broadcast camera mounted on a tripod, photographed 2 September 2015. Used as an analogy for aiming and image roll." loading="lazy"><figcaption>A real broadcast camera mounted on a tripod, photographed 2 September 2015. Used as an analogy for aiming and image roll. Photo: <a href="https://commons.wikimedia.org/wiki/File:Broadcast_camera.jpg">Knelstrom</a> · CC0 1.0 (<a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>); resized copy.</figcaption></figure>
```

Now move the tripod sideways without turning the camera. The painting drifts away from the centre. You have not rotated the camera, yet your picture composition has changed.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/camera-analogy.svg" alt="Aim first, then adjust rotation around the lens" loading="lazy"></figure>
```

First turn the lens so the painting is centred. Then rotate about the new viewing direction until the desired tilt is matched. Rotating around that viewing direction does not move the point at the centre of the ideal image. In the project, roll is defined by a quaternion twist metric, not necessarily by a real horizon.

Order matters: if you correct the tilt before changing the view, the subsequent change of aim can alter the twist that the judge measures.

## 3. The checkpoint, marker and actual robot pose are different

Let's name the quantities before writing any equations.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/coordinate-setup.svg" alt="Three points, two sightlines, one marker" loading="lazy"></figure>
```

| Symbol | Meaning | Example |
|---|---|---|
| $c$ | Nominal checkpoint position | $(3,0,1)$ m |
| $m$ | Marker position | $(3,-0.5,1)$ m |
| $p$ | Actual or commanded position for which we aim | $(3.09,0,1)$ m |
| $t$ | Target attitude (source calls it $q^*$) | Z −90° |
| $q$ | Attitude being evaluated | Varies |
| $\hat v$ | Actual direction from $p$ to marker | Unit world vector |

We use $t$ for target attitude to avoid confusion with the conjugate notation $q^*$ from Module 2.4. In code, target_q is the target quaternion. All geometric position vectors in this lesson are expressed in world coordinates. Camera forward is body +X, transformed to world by forward(q).

The nominal line of sight is

$$
\hat v_0=\frac{m-c}{\|m-c\|}.
$$

The actual line of sight is

$$
\hat v=\frac{m-p}{\|m-p\|}.
$$

Two different robot positions can have two different viewing directions despite the same marker and target quaternion.

## 4. Start with the exact judge-style metrics

Let the unit forward vector of an attitude be

$$
\operatorname{forward}(q)=R(q)(1,0,0).
$$

From the supplied scorer explanation, the ideal angle metrics (in degrees) are

$$
\operatorname{cen}(q)=\angle(\operatorname{forward}(q),\hat v),
$$

$$
\operatorname{roll}(q)=\left|\operatorname{wrap}_{180}\big(
\operatorname{twist}(q,\hat v)-\operatorname{twist}(t,\hat v)\big)\right|.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">The judge uses the actual view in both angle metrics</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Centering</span><p>Angle(forward(q), view)<br>Measures pointing<br>No roll comparison</p></div><div class="hb-panel"><span class="hb-badge green">Roll</span><p>Twist(q, view) − twist(t, view)<br>Wrap, then absolute value<br>Same axis in both</p></div></div><p class="hb-caption">Distance is a third, independent checkpoint metric.</p></div>
```

Read the second expression carefully: both twist measurements use the **same actual view**. If $q=t$, then the two values are identical even when the robot has moved. Their difference is zero whenever the twist is defined. The centering metric can nevertheless be nonzero because the target's forward direction is based on the nominal view.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/plain-attitude.svg" alt="Keep the target quaternion but move the robot" loading="lazy"></figure>
```

For the worked examples, the supplied lesson gives distance bands 0.10/0.20/0.30 m and angle bands 10/20/30°. We use inclusive comparisons at these boundaries in the teaching calculators. Real reporting also depends on the judge's required hold and other mission checks; the calculators do not reproduce a whole competition verdict.

```{raw} html
<iframe class="m25-frame" title="Experiment — weakest-link grade" src="../_static/interactive/module-2.5/grade-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 5. Calculate the leak: how centimetres become degrees

Let $L=\|m-c\|=0.5$ m. Decompose the position error $e=p-c$ into a signed parallel component $\ell=e\cdot\hat v_0$ and a perpendicular vector $e_\perp=e-\ell\hat v_0$.

$$
m-p=(L-\ell)\hat v_0-e_\perp.
$$

If the nominal forward direction is $\hat v_0$, the exact centering with the plain target is

$$
\theta=\operatorname{atan2}(\|e_\perp\|,L-\ell).
$$

This is an angle in radians; convert to degrees by multiplying by $180/\pi$. For a pure lateral offset, $\ell=0$, so $\theta=\arctan(\|e_\perp\|/L)$. This is the right triangle in the picture.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/leak-triangle.svg" alt="Sideways error forms a right triangle" loading="lazy"></figure>
```

When the position error is much smaller than the marker distance, $\arctan x\approx x$ radians for small $x$. Thus $\theta\approx\|e_\perp\|/L$ radians, and the small-angle gain at $L=0.5$ m is $2$ rad per metre, or about $1.146^\circ$ per centimetre of sideways error. A marker half as far away roughly doubles the angle error for the same small lateral displacement.

| Pure perpendicular error | Exact angle at $L=0.5$ m | Angle band |
|---:|---:|---|
| 2 mm | 0.229° | Lv3 |
| 5 mm | 0.573° | Lv3 |
| 1.5 cm | 1.718° | Lv3 |
| 2.4 cm | 2.748° | Lv3 |
| 4 cm | 4.574° | Lv3 |
| 9 cm | 10.204° | Lv2 |
| 17.5 cm | 19.290° | Lv2 |

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/leak-chart.svg" alt="Pure lateral displacement → centering at 0.5 m" loading="lazy"></figure>
```

Parallel error by itself leaves centering zero as long as the robot remains on the same side of the marker. A parallel component can amplify or reduce the effect of an existing sideways error by changing the remaining distance. If the robot coincides with the marker, the view is undefined; if it passes the marker, the view can reverse.

```{raw} html
<iframe class="m25-frame" title="Experiment — position error becomes centering error" src="../_static/interactive/module-2.5/leak-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 6. Why the smallest angular correction is a swing

The target's camera initially points in direction $u=\operatorname{forward}(t)$. We want its forward vector to become the actual view $\hat v$.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/swing-arrows.svg" alt="Shortest swing aligns the old forward arrow with the view" loading="lazy"></figure>
```

Module 2.4 gave us the shortest arc quaternion between two nonzero unit directions:

$$
s=\operatorname{normalize}([u\times\hat v,\ 1+u\cdot\hat v]).
$$

For nonparallel, nonopposite directions, the unit swing axis is perpendicular to both:

$$
k=\frac{u\times\hat v}{\|u\times\hat v\|},\quad
\theta=\arccos(u\cdot\hat v).
$$

Its rotation sends $u$ to $\hat v$ and uses the smallest possible physical angle. When the directions are already aligned, the swing is identity; when exactly opposite, an appropriate perpendicular axis is required. See Section 16 for the source's near-opposite guard.

## 7. Proof: swing makes centering zero in the ideal geometry

Because the directions are expressed in world coordinates, we left-multiply:

$$
q_s=s\otimes t.
$$

Apply it to the robot's body +X vector:

$$
\operatorname{forward}(q_s)=R(s)R(t)(1,0,0)=R(s)u=\hat v.
$$

Therefore $\operatorname{cen}(q_s)=\angle(\hat v,\hat v)=0$ in exact arithmetic. There is no iteration or search involved.

```{raw} html
<div class="hb-card"><div class="hb-title">The swing acts on world camera direction</div><div class="m12-steps"><div class="m12-step"><b class="blue">Body +X</b><br><span class="hb-caption">(1, 0, 0)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="">Target t</b><br><span class="hb-caption">Rotate to u</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Swing s</b><br><span class="hb-caption">u → view</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Result</b><br><span class="hb-caption">Centering = 0</span></div></div><p class="hb-caption">Composition is s ⊗ t (left multiplication about a world direction).</p></div>
```

The swing angle is the angle between the original camera direction and the actual view. This is not necessarily the smallest total orientation change after we also impose the roll constraint, and it does not guarantee the commanded motion fits the robot dynamics.

```{raw} html
<iframe class="m25-frame" title="Experiment — shortest swing to the actual view" src="../_static/interactive/module-2.5/swing-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 8. Why fixing the aim is not the entire problem

If the judge only cared about centering, the swing would finish the job. But a camera can point at the marker with many different rolls. The scoring rule requires a specified twist relative to the target attitude about the actual line of sight.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/swing-twist-knobs.svg" alt="Two pointing degrees of freedom + one twist" loading="lazy"></figure>
```

Module 2.4 defined twist for a unit axis $a$ and normalized quaternion $q=[\mathbf v,w]$:

$$
T(q,a)=2\operatorname{atan2}(\mathbf v\cdot a,w).
$$

Choose the canonical quaternion sign with $w\ge0$ and convert the returned angle to degrees if needed. The same physical twist can be represented by angles differing by 360°. When both $w$ and $\mathbf v\cdot a$ vanish, a unique twist is undefined. Otherwise, the formula reads only two numbers: the scalar $w$ and projection $P=\mathbf v\cdot a$.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/twist-pair.svg" alt="The twist metric reads only two quaternion quantities" loading="lazy"></figure>
```

Watch a real Int-Ball2 demonstration: in an occupied module, the camera's pointing and orientation matter independently. This photograph is mission context, not evidence of the specific simulated checkpoint geometry.

## 9. The twist lemma — a rotation of two numbers

Here is the central mathematical result, stated with its necessary domain:

For a nondegenerate twist pair $(w,P)\ne(0,0)$, a left turn by angle $\alpha$ about the same unit axis $a$ adds $\alpha$ to its twist **modulo 360°**:

$$
T(R_a(\alpha)\otimes q,a)\equiv T(q,a)+\alpha
\pmod{360^\circ}.
$$

The output of the source's canonical-sign twist function may wrap at its branch boundary. Therefore compare wrapped differences rather than expecting literal equality across the boundary.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/lemma-rotation.svg" alt="The (w, P) pair rotates by half the added twist" loading="lazy"></figure>
```

Why is this exact? Use the Hamilton product. Define $S=\sin(\alpha/2)$ and $C=\cos(\alpha/2)$. The rotation quaternion is $r=[aS,C]$. Then

$$
\begin{aligned}
\mathbf v'&=C\mathbf v+Sw a+S(a\times\mathbf v),\\
w'&=Cw-S(a\cdot\mathbf v).
\end{aligned}
$$

Project the first equation onto $a$. A cross product with $a$ is perpendicular to $a$, so its dot product with $a$ is zero. Also $a\cdot a=1$. With $P=\mathbf v\cdot a$:

$$
P'=CP+Sw,\qquad w'=Cw-SP.
$$

Equivalently,

$$
\begin{bmatrix}w'\\P'\end{bmatrix}=
\begin{bmatrix}C&-S\\S&C\end{bmatrix}
\begin{bmatrix}w\\P\end{bmatrix}.
$$

That is an ordinary 2D rotation through half the angle $\alpha/2$! The argument of the pair increases by that half-angle, and twist doubles it. Nothing in the perpendicular vector components contributes to the projected pair.

```{raw} html
<div class="hb-card"><div class="hb-title">Why only the projection and scalar matter</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Hamilton product</span><p>P′ = C P + S w<br>w′ = C w − S P<br>S = sin(α/2), C = cos(α/2)<br>Cross term projects to zero.</p></div><div class="hb-panel"><span class="hb-badge green">Ordinary planar rotation</span><p>(w′, P′) = R(α/2)(w, P)<br>Pair magnitude preserved.<br>atan2 advances by α/2.<br>Twist advances by α.</p></div></div><p class="hb-caption">Valid for a nonzero (w, P) pair and a unit correction axis.</p></div>
```

The magnitude $\sqrt{w^2+P^2}$ is preserved, so a nonzero pair remains nonzero under this particular correction. This is why the fix is analytically exact rather than an iterative approximation.

## 10. Numeric example of the twist lemma

Choose a quaternion for a 30° twist about world −Y. Its pair is $w=\cos15^\circ=0.965926$, $P=\sin15^\circ=0.258819$. Add a 20° left turn about the same axis: $C=\cos10^\circ$, $S=\sin10^\circ$.

$$
w'=0.984808(0.965926)-0.173648(0.258819)=0.906308,
$$

$$
P'=0.984808(0.258819)+0.173648(0.965926)=0.422618.
$$

Now $2\operatorname{atan2}(0.422618,0.906308)=50^\circ$. We added 20°, exactly as expected. No matter what other quaternion components are present, the same two-number rotation applies if the axis is the same.

```{raw} html
<div class="hb-card"><div class="hb-title">Numerical proof: 30° twist + 20° = 50°</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Pair</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">w</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">P</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Twist</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Before</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.965926</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.258819</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">30°</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">After</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.906308</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.422618</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">50°</td></tr></tbody></table></div><p class="hb-caption">Both components rotate by 10° in the pair plane; output twist doubles its angle.</p></div>
```

```{raw} html
<iframe class="m25-frame" title="Experiment — the twist lemma" src="../_static/interactive/module-2.5/lemma-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Try a twist of 170° and add 30°. Its equivalent signed result is −160°; the wrapped change is +30°. That is not a failure of the lemma.

## 11. Why an arbitrary swing changes the measured twist

This distinction is the most important subtlety in the source lesson. A swing about unit axis $k$ perpendicular to the view $a$ is **not** the same rotation as a twist about $a$.

Write its half-angle sine and cosine as $S$ and $C$. Using the Hamilton product from Section 9 but replacing the turn axis with $k$ gives

$$
P'=CP+S D,\quad w'=Cw-S K,
$$

where $D=(k\times\mathbf v)\cdot a$ is a scalar triple product and $K=k\cdot\mathbf v$. The projection change is

$$
P'-P=(C-1)P+SD.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Perpendicular swing can change both inputs to atan2</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Projection</span><p>P′ = C P + S D<br>D = (k × v) · a<br>P′ − P = (C − 1)P + SD<br>k is perpendicular to a.</p></div><div class="hb-panel"><span class="hb-badge orange">Scalar</span><p>w′ = C w − S K<br>K = k · v<br>Twist depends on BOTH<br>Compare atan2(P′, w′).</p></div></div><p class="hb-caption">A determinant-only expression omits a cosine term and the scalar change.</p></div>
```

This corrects an incomplete expression in the supplied source: the cosine term must be retained, and the scalar component also changes. Twist depends on the **ratio or argument of the pair**, not on the projection alone. Nonzero determinant can contribute to a twist change, but it is not a universal if-and-only-if criterion. For nonzero initial and final pairs, equality of twist modulo 360° requires collinearity, expressed by

$$
wP'-Pw'=S(wD+PK)=0.
$$

When $k$ is parallel to $\mathbf v$, as in Example A, and perpendicular to the view, $P=D=0$; if the pair stays nonsingular the twist is zero before and after. In Example B, the general coupling changes the twist. In Example C, the old reference measured about the new view is different from the nominal reference: the swing also changes the twist about the **actual** view. We will calculate both, rather than assuming any one term explains everything.

```{raw} html
<div class="hb-card"><div class="hb-title">Twist conservation requires collinear nonzero pairs</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Invariant modulo 360°</span><p>wP′ − Pw′ = 0<br>Equiv.: S(wD + PK) = 0<br>Both pairs must be nonzero.</p></div><div class="hb-panel"><span class="hb-badge red">Not sufficient generally</span><p>D = 0 alone<br>Projection alone unchanged<br>A swing being “just aim”</p></div></div><p class="hb-caption">Example A is a special case; B and C require evaluating the residual.</p></div>
```

## 12. Measure the difference after swinging

Once $q_s$ actually points at the marker, measure its twist and the target's reference twist about the same $\hat v$.

$$
\delta=\operatorname{wrap}_{180}(T(q_s,\hat v)-T(t,\hat v)).
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Measure both twists on the same actual view</div><div class="m12-steps"><div class="m12-step"><b class="orange">Swing qs</b><br><span class="hb-caption">Twist(qs, view)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Target t</b><br><span class="hb-caption">Twist(t, view)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="">Subtract</b><br><span class="hb-caption">Signed diff</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Wrap</b><br><span class="hb-caption">δ in [−180°, 180°)</span></div></div><p class="hb-caption">The reference twist can change when view changes, even if t is constant.</p></div>
```

The reference itself can drift when the actual view changes, even if the target quaternion is constant. The measurement absorbs both effects without predicting them separately. Only the pair difference matters; it is specifically not a quaternion component subtraction, and not an error in global Euler roll.

The supplied source's pure-Python implementation uses two twist evaluations. No optimization loop is necessary for the geometric construction. Runtime cost depends on normalization, trigonometric implementation and overhead; the source's approximate operation-count claim is not a measured benchmark.

## 13. Wrap the correction to take the short way

Angles repeat every 360°. Suppose the swing produces twist +175° and the reference is −175°. Raw difference = +350°. The correction would be −350°, a needlessly long rotation. Wrapped difference is −10°, so the correct short correction is +10°.

$$
\operatorname{wrap}_{180}(x)=(x+180)\bmod 360-180.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">350° raw difference → −10° residual</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">Raw</span><p>Actual = 175°<br>Reference = −175°<br>Difference = +350°</p></div><div class="hb-panel"><span class="hb-badge green">Wrapped</span><p>(350 + 180) mod 360 − 180<br>Residual = −10°<br>Correction = +10°</p></div></div><p class="hb-caption">Angles differing by 360° represent the same twist.</p></div>
```

A correction of exactly 180° has two equally short directions; the chosen interval $[-180^\circ,180^\circ)$ selects one. Python's modulo gives the expression above directly. JavaScript uses remainder for negative numbers, so offline widgets use a double-modulo expression.

```{raw} html
<iframe class="m25-frame" title="Experiment — signed twist residual" src="../_static/interactive/module-2.5/wrap-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 14. The twist fix — cancel the measured difference

Construct a quaternion that rotates around the actual view by **minus** the measured difference:

$$
f=R_{\hat v}(-\delta),\qquad q_f=f\otimes q_s.
$$

The twist lemma says

$$
T(q_f,\hat v)\equiv T(q_s,\hat v)-\delta
\equiv T(t,\hat v)\pmod{360^\circ}.
$$

After wrapping, roll error is zero. Why did we use a minus sign? An error of −7.119° needs a +7.119° correction; an error of +5.596° needs a −5.596° correction. We undo the measured signed difference.

```{raw} html
<div class="hb-card"><div class="hb-title">The correction always opposes the measured residual</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Example B</span><p>δ = −7.119°<br>Fix = +7.119°<br>About actual view</p></div><div class="hb-panel"><span class="hb-badge green">Example C</span><p>δ = +5.596°<br>Fix = −5.596°<br>About actual view</p></div></div><p class="hb-caption">Construct the rotation quaternion in radians; left-multiply onto the swing result.</p></div>
```

## 15. Proof: the twist fix cannot undo correct aiming

The camera direction after the swing is already $\hat v$. The fix rotates about $\hat v$. A vector along its own rotation axis does not move under that rotation:

$$
\operatorname{forward}(q_f)
=R_{\hat v}(-\delta)\operatorname{forward}(q_s)
=R_{\hat v}(-\delta)\hat v=\hat v.
$$

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/fix-axis.svg" alt="A vector on the axis cannot move under its own rotation" loading="lazy"></figure>
```

This is the asymmetric relationship: re-aiming can change twist, but correcting twist **after aim is aligned** does not change centering. Correcting about an axis unrelated to the current camera direction would generally change aim.

The two knobs are pan/tilt (two directional degrees of freedom) and rotation around the view (one degree of freedom). Match the representation to the two metrics; the geometric solution is closed form.

```{raw} html
<div class="hb-card"><div class="hb-title">One closed-form construction, two angular requirements</div><div class="m12-steps"><div class="m12-step"><b class="blue">Actual view</b><br><span class="hb-caption">Normalize m − p</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Swing</b><br><span class="hb-caption">Centering = 0</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="">Measure δ</b><br><span class="hb-caption">Compare twists</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Twist fix</b><br><span class="hb-caption">Roll = 0</span></div></div><p class="hb-caption">Final distance from the checkpoint is unchanged; physical execution is separate.</p></div>
```

The algebra gives zero angular errors in the ideal, nondegenerate domain; the distance score is unchanged. It is not a guarantee that the robot is within a distance band, exactly realizes the command, or holds the required pose.

## 16. Guard the edge cases

| Situation | What to do / what the source describes |
|---|---|
| Actual position equals marker | No view exists. Source describes a zero-vector fallback and effectively returning target attitude; no meaningful aiming guarantee. |
| Start direction already aligned | Swing identity; measure twist as usual. |
| Exactly opposite directions | Choose a deterministic perpendicular axis for the half-turn. |
| Nearly opposite directions | Source describes a dot threshold $d<-1+10^{-9}$ and perpendicular fallback; an approximated 180° turn may leave a small residual angle. |
| Twist pair is zero | Twist undefined (perpendicular 180° case); a numeric atan2 value is not proof of roll correctness. |
| Near-zero correction | Fix is approximately identity. |
| Roundoff | Normalize and clamp; use angle tolerance; stable atan2 is useful for independent checks. |
| No target attitude | scorer may support target_q=None, but the source's aim_from_here requires a valid target quaternion. |

```{raw} html
<div class="hb-card"><div class="hb-title">Valid geometry and numerical guards</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">Undefined view</span><p>p = marker → no direction<br>Do not claim a valid aim.</p></div><div class="hb-panel"><span class="hb-badge orange">Opposite directions</span><p>Choose perpendicular axis<br>Check near-opposite residual.</p></div><div class="hb-panel"><span class="hb-badge red">Degenerate twist</span><p>w = P = 0 → undefined<br>No unique roll constraint.</p></div><div class="hb-panel"><span class="hb-badge green">Roundoff</span><p>Normalize and clamp<br>Angle tolerance 1e−4°.</p></div></div><p class="hb-caption">The ideal zero proof requires valid, nonsingular inputs.</p></div>
```

At a zero view or undefined twist, a production call site should explicitly handle invalid geometry; the educational calculator reports those conditions rather than presenting a fictitious perfect angle. Exact opposite direction can lead to singular twist; near-opposite logic may be approximate. These are not typical small errors near a checkpoint, but they matter when saying “any position.”

The source reports test_aim_fix checks angle errors below $10^{-4}$ degrees rather than equality to zero. At dot values near 1, arccos amplifies floating-point roundoff; an exact geometric construction may produce printed values of a few microdegrees.

## 17. Worked Example A — 9 cm sideways, level target (no twist fix)

The common setup is $c=(3,0,1)$ m, $m=(3,-0.5,1)$ m, $t=[0,0,-\sqrt2/2,\sqrt2/2]$ (camera faces nominal −Y). The actual position is $p=(3.09,0,1)$ m.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/example-a-geometry.svg" alt="Example A: pure sideways error in world XY" loading="lazy"></figure>
```

**Step 1 — Calculate the distance and view.**

$$
d=\|p-c\|=0.09\text{ m},\quad m-p=(-0.09,-0.5,0).
$$

The vector length is $\sqrt{0.09^2+0.5^2}=0.508035$ m, so $\hat v\approx(-0.177153,-0.984183,0)$.

**Step 2 — Evaluate the plain target.** Its forward is $(0,-1,0)$, so centering is $\arctan(0.09/0.5)=10.203974^\circ$. Distance is Lv3, centering Lv2, roll Lv3 (0°). Overall level is 2.

**Step 3 — Build the swing.** The cross product is $(0,0,-0.177153)$ and the dot is $0.984183$. Thus

$$
s=\operatorname{normalize}([0,0,-0.177153,1.984183])
\approx[0,0,-0.088929,0.996038].
$$

The left product $q_s=s\otimes t\approx[0,0,-0.767187,0.641423]$. Its forward vector is exactly $\hat v$ in the ideal calculation.

**Step 4 — Measure twist.** Both quaternion vector parts lie along world Z, perpendicular to the view in the XY plane. Therefore $T(q_s,\hat v)=T(t,\hat v)=0$ and $\delta=0$. The fix is identity.

```{raw} html
<div class="hb-card"><div class="hb-title">Example A: the twist fix is identity</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Stage</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Distance</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Centering</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Roll</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Level</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Plain target</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">9.00 cm</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10.204°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-red);font-weight:700;">Lv2</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">After swing</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">9.00 cm</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Lv3</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">After fix</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">9.00 cm</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Lv3</td></tr></tbody></table></div><p class="hb-caption">Ideal geometric zeroes; practical tolerance applies.</p></div>
```

Result: distance still 9 cm, centering 0°, roll 0°, overall Lv3. We upgraded the visit by rotating, without changing the sample position.

## 18. Worked Example B — out-of-plane error (the roll fix is essential)

Keep the same marker, checkpoint and level target. Move to $p=(3.07,0,1.07)$ m. This has both X and Z displacement relative to the nominal position.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/example-b-geometry.svg" alt="Example B: both lateral and vertical displacement" loading="lazy"></figure>
```

**Step 1 — Distance and view.** The checkpoint error is

$$
d=\sqrt{0.07^2+0.07^2}=0.098995\text{ m}.
$$

This is just inside Lv3 distance (about 1.005 mm margin to 10 cm). The marker vector is $(-0.07,-0.5,-0.07)$, whose length is $\sqrt{0.2598}\approx0.509706$ m. The unit view is $(-0.137334,-0.980958,-0.137334)$.

**Step 2 — Plain target.** Centering is $\operatorname{atan2}(\sqrt{0.07^2+0.07^2},0.5)=11.199149^\circ$ (the source's rounded result was 11.202°), roll 0°. Overall Lv2.

**Step 3 — Swing.** With $u=(0,-1,0)$, $u\times\hat v=(0.137334,0,-0.137334)$, and dot $=0.980958$. Normalize:

$$
s\approx[0.068996,0,-0.068996,0.995228],
$$

$$
q_s=s\otimes t\approx[0.048788,0.048788,-0.752520,0.654945].
$$

Centering is now zero.

**Step 4 — Twist.** The projection on the view for $q_s$ is

$$
P_s\approx(0.048788)(-0.137334)+(0.048788)(-0.980958)
+(-0.752520)(-0.137334)\approx0.048788.
$$

For $t$, the projection is $P_t=(-0.707107)(-0.137334)\approx0.097110$. The exact computed angles are

$$
T(q_s,\hat v)=8.520349^\circ,\qquad T(t,\hat v)=15.639497^\circ.
$$

Their wrapped difference is $\delta=-7.119148^\circ$. Swing-only roll error is 7.119148°, still Lv3 but with only $10-7.119148=2.880852^\circ$ of ideal roll margin. A disturbance during scoring could consume this margin; the source does not establish that a specific pulse necessarily would.

**Step 5 — Fix.** Add +7.119148° about $\hat v$ (the same axis used in both measurements). The correction quaternion and final quaternion are approximately

$$
f=[-0.008527,-0.060904,-0.008527,0.998071],
$$

$$
q_f=[0.089357,0.001972,-0.754098,0.650652].
$$

Both angular errors vanish ideally; distance still 9.8995 cm. Full 10° angular margin does not change the tiny distance margin.

```{raw} html
<div class="hb-card"><div class="hb-title">Example B: the swing leaves 7.119° roll error</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Stage</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Distance</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Centering</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Roll</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Level</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Plain target</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">9.8995 cm</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">11.199°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-red);font-weight:700;">Lv2</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">After swing</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">9.8995 cm</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">7.119°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Lv3</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">After fix</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">9.8995 cm</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Lv3</td></tr></tbody></table></div><p class="hb-caption">Swing-only roll margin = 2.881°. Corrected margin = 10°; distance margin ≈ 1.005 mm.</p></div>
```

## 19. Worked Example C — the target is rolled by 30°

The robot is again at $(3.09,0,1)$ m, but the nominal target camera has a 30° roll about its nominal view −Y:

$$
t=R_{-Y}(30^\circ)\otimes R_Z(-90^\circ)
\approx[0.183013,-0.183013,-0.683013,0.683013].
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Example C: same target quaternion, different reference twist</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Nominal position c</span><p>view₀ = (0, −1, 0)<br>Target t has 30° nominal roll.<br>Twist(t, view₀) = 30°</p></div><div class="hb-panel"><span class="hb-badge orange">Actual position p</span><p>view = (−.177153, −.984183, 0)<br>Same target t<br>Twist(t, view) = 24.404°</p></div></div><p class="hb-caption">Plain roll error = 0 because both actual and reference are t about the actual view.</p></div>
```

The nominal forward direction is unchanged. The actual view is the same as Example A; plain centering = 10.203974°, and plain roll error = 0 because both twist readings use $t$ and the same actual view.

**Step 1 — Reference about actual view.** Compute its projection:

$$
P_t=(0.183013)(-0.177153)+(-0.183013)(-0.984183)
+(-0.683013)(0)\approx0.147696.
$$

Thus $T(t,\hat v)=2\operatorname{atan2}(P_t,0.683013)=24.403883^\circ$. This differs from the nominal 30° reference even though the target quaternion is unchanged.

**Step 2 — Swing.** Same shortest swing as in A. Compose:

$$
q_s\approx[0.166012,-0.198563,-0.741046,0.619567].
$$

Its angle about the actual view is $2\operatorname{atan2}(0.166012,0.619567)=30.000000^\circ$. This equals the target's nominal twist. It does **not** equal the reference about the actual view. The determinant in Section 11 is also nonzero in this example; the swing changes twist from 24.403883° to 30° when measured consistently about $\hat v$.

**Step 3 — Fix.** $\delta=30-24.403883=+5.596117^\circ$. Left-multiply by a −5.596117° rotation about $\hat v$. The fix quaternion is approximately $[0.008648,0.048044,0,0.998808]$; the final quaternion is $[0.135570,-0.162151,-0.749856,0.626932]$. This brings measured twist back to 24.403883° and keeps centering zero.

```{raw} html
<div class="hb-card"><div class="hb-title">Example C: correct the +5.596° twist residual</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Stage</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Centering</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Twist</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Ref. twist</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Roll error</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Plain target</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10.204°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">24.404°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">24.404°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">After swing</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">30.000°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">24.404°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5.596°</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">After fix</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">24.404°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">24.404°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td></tr></tbody></table></div><p class="hb-caption">Final fix is −5.596° about the actual view; distance remains 9 cm.</p></div>
```

The three examples explain why delta must be **computed**, not assumed. A has no twist correction, B has a positive fix and C has a negative fix.

```{raw} html
<div class="hb-card"><div class="hb-title">Three examples, one construction</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Example</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Plain cen.</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Swing roll</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Signed δ</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Fix angle</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">A: planar</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10.204°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">0°</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">B: out of plane</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">11.199°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">7.119°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−7.119°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+7.119°</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">C: rolled target</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10.204°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5.596°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+5.596°</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−5.596°</td></tr></tbody></table></div><p class="hb-caption">All three finish with ideal centering = 0° and roll = 0°; distance is unchanged.</p></div>
```

```{raw} html
<iframe class="m25-frame" title="Experiment — complete aim_from_here construction" src="../_static/interactive/module-2.5/aim-calculator.html" height="1250" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The activity above reproduces all three examples and lets you change actual position and nominal target roll. It uses an independent, fully local implementation, not the repository's geometry.py.

## 20. Read aim_from_here line by line

Here is the supplied core function. Values are scalar-last XYZW. The function assumes valid project inputs.

~~~python
def aim_from_here(position, marker_position, target_q):
    view = v_unit(v_sub(marker_position, position))
    swing = q_shortest_arc(forward(target_q), view)
    q = q_normalize(q_mul(swing, target_q))
    delta = wrap_deg(q_twist_deg(q, view) -
                     q_twist_deg(target_q, view))
    fix = q_from_axis_angle(view, -math.radians(delta))
    return q_normalize(q_mul(fix, q))
~~~

| Operation | Why it is needed |
|---|---|
| subtract and unit | Build the sightline from actual position to marker |
| forward(target_q) | Transform body +X to world |
| shortest arc | Find the smallest world turn aligning the camera |
| first q_mul | Left application of that world turn |
| two q_twist_deg values | Measure actual and expected twist on the same axis |
| wrap_deg | Use the shortest equivalent signed difference |
| q_from_axis_angle | Construct the counter-rotation in radians |
| second q_mul | Apply world-axis twist correction |
| normalize | Remove quaternion-norm drift |

```{raw} html
<div class="hb-card"><div class="hb-title">The six lines of aim_from_here reuse earlier modules</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Vectors (2.3)</span><p>Subtract m − p, normalize<br>Dot and cross → shortest arc</p></div><div class="hb-panel"><span class="hb-badge orange">Frames (2.2)</span><p>Camera body +X to world<br>Left rotations use world axes</p></div><div class="hb-panel"><span class="hb-badge green">Quaternions (2.4)</span><p>Compose, normalize, twist<br>Axis-angle and wrap</p></div><div class="hb-panel"><span class="hb-badge blue">Scoring (1.2)</span><p>Centering and roll metrics<br>Validate candidate before use</p></div></div><p class="hb-caption">Constructs an attitude; does not send commands or allocate fan force.</p></div>
```

All eight steps are combinations of earlier modules. The algorithm produces an absolute attitude command for a given position, not a fan torque, motion command or proof that the robot is ready to report.

## 21. Call site 1 — deliberate edge targeting in v1.7

The nominal waypoint is the checkpoint centre. A visit can be judged Lv3 before reaching the exact centre if all its band conditions are satisfied. The source reports that study S1 explored saving time by stopping short and ending the turn slightly early.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/edge-target.svg" alt="Stop inside the scoring zone rather than at its centre" loading="lazy"></figure>
```

The key idea is to choose $p_{\rm cmd}$ near the centre, along the approach direction from the checkpoint toward the previous robot position. Then compute the ideal correct attitude for that chosen position. In the supplied code:

~~~python
u = g.v_unit(g.v_sub(p0, spec.position), [0.0, 0.0, 0.0])
p_cmd = g.v_add(spec.position, g.v_scale(u, shift))
q_aim = g.aim_from_here(
    p_cmd, spec.marker_position, spec.target_q)
turn = g.q_angle_deg(q0, q_aim)
q_cmd = g.q_slerp(q0, q_aim, 1.0 - early / turn)
ev = scorer.evaluate(p_cmd, q_cmd, spec)
~~~

The code excerpt omits any surrounding checks; do not divide by zero when turn is zero or extrapolate accidentally if early exceeds turn. A robust implementation verifies those constraints. The source describes shift up to 4 cm, early up to 4°, and candidate acceptance requiring Lv3, distance no more than half the radius, and centering/roll no more than 4.5° (or half a3 if smaller). The actual evaluator must validate each candidate.

```{raw} html
<div class="hb-card"><div class="hb-title">Validate edge candidate before sending motion</div><div class="m12-steps"><div class="m12-step"><b class="blue">p_cmd</b><br><span class="hb-caption">≤ 4 cm short</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">q_aim</b><br><span class="hb-caption">Aim from p_cmd</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">q_cmd</b><br><span class="hb-caption">Early Slerp</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Evaluate</b><br><span class="hb-caption">Lv3 required</span></div></div><p class="hb-caption">If the candidate fails, source describes reducing offset or reverting to centre.</p></div>
```

A fixed 4° early turn can affect centering and roll differently depending on the attitude path. It is a trade-off, not a universal independent roll or centering offset. The safety check prevents blindly assuming a candidate is acceptable.

## 22. Why a 4 cm offset can fail a 4.5° safety check

At the standard 0.5 m marker separation with a pure perpendicular 4 cm offset,

$$
\operatorname{cen}(t)=\arctan(0.04/0.5)=4.573921^\circ.
$$

The internal angle limit is $\min(4.5^\circ,10^\circ/2)=4.5^\circ$. Therefore it exceeds the safety limit by about 0.073921°. That is a very small difference, but a hard check still fails.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/edge-limit.svg" alt="4 cm sideways exceeds the 4.5° internal angle limit" loading="lazy"></figure>
```

At 4.5°, the largest pure lateral offset that would pass without re-aiming is

$$
0.5\tan(4.5^\circ)=0.039351\text{ m}=3.9351\text{ cm}.
$$

For an unrestricted position error with a fixed norm 4 cm, the maximum angular deviation is $\arcsin(0.04/0.5)\approx4.589^\circ$ (the line tangent to the offset sphere). The source's 4.574° is the **pure perpendicular case**, sufficient to demonstrate failure. A parallel component can change the remaining range.

```{raw} html
<iframe class="m25-frame" title="Experiment — compare pure lateral target with safety limit" src="../_static/interactive/module-2.5/edge-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Re-aiming at the chosen point removes the deliberate offset's ideal centering and roll errors before any early-turn adjustment. So the candidate can use more of the intended margin for saving time, subject to the actual safety check. Without the fix, an offset may be reduced or abandoned, sacrificing time. It is not true that every possible approach direction fails without re-aiming; for example, the pure parallel case introduces no centering error.

## 23. The arrival-error budget — calculate rather than assume

The source records v1.7's planned 4 cm position offset and 4° early rotation (reduced from S1's 5 cm and 6°) to leave room for actual arrival errors. It reports web arrival error up to 2.4 cm / 3.5° and report margins of 8 cm / 8° for that setup.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/budget-distance.svg" alt="Distance budget: planned shift plus arrival error" loading="lazy"></figure>
```

The distance triangle inequality yields $4+2.4=6.4$ cm, comfortably inside the 8 cm report margin if those bounds hold. For a pure lateral arrival error at 0.5 m, $\arctan(0.024/0.5)=2.748^\circ$. At a re-aimed point closer to the marker, range may be as low as 0.46 m, so a direction-change bound for an arbitrary 2.4 cm error is $\arcsin(0.024/0.46)\approx2.991^\circ$.

```{raw} html
<div class="hb-card"><div class="hb-title">Arrival angle budget is not a guaranteed pass</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">View-change estimate</span><p>Pure lateral at 0.5 m: 2.748°<br>At range ≥ 0.46 m:<br>asin(.024 / .46) ≤ 2.991°<br>Conditional geometric bound</p></div><div class="hb-panel"><span class="hb-badge red">Pessimistic stacking</span><p>Candidate centering: 4°<br>Arrival attitude: 3.5°<br>View change: 2.991°<br>= 10.491° &gt; 8° margin</p></div></div><p class="hb-caption">Check actual measured pose and roll independently.</p></div>
```

Be careful with the angle budget. The candidate may already have an early-turn error. A conservative centering bound using full attitude distance is candidate centering + arrival attitude error + actual view change. For example, $4+3.5+2.991=10.491^\circ$, above the 8° margin. This deliberately pessimistic aggregation is not a measured result and cannot establish a guaranteed pass. Twist error also needs its own evaluation and becomes ill-conditioned near a singular pair. Check the actual geometry and report only when the required measured bands and stillness hold.

```{raw} html
<iframe class="m25-frame" title="Experiment — conservative distance and centering budgets" src="../_static/interactive/module-2.5/budget-calculator.html" height="700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The engineering win is removing the planned offset's avoidable angular cost, not claiming that all possible errors fit. Logged results below are evidence of how the implementation performed in its tested conditions.

## 24. Call site 2 — repair an arrived attitude

In the source's JAXA path, the code may attempt an aim fix if navigation is available, the attempt cap has not been reached, and distance level is at least 1.

~~~python
if nav is not None and aim_fixes < MAX_AIM_FIXES and ev['distance_level'] >= 1:
    q_fix = g.aim_from_here(
        nav[0], spec.marker_position, spec.target_q)
    self.__send_move(spec.position, q_fix)
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">Repair attempt near a checkpoint</div><div class="m12-steps"><div class="m12-step"><b class="red">Evaluate</b><br><span class="hb-caption">Not held Lv3</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Read nav</b><br><span class="hb-caption">Measured pos</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Aim fix</b><br><span class="hb-caption">q_fix at nav[0]</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Send move</b><br><span class="hb-caption">spec.pos + q_fix</span></div></div><p class="hb-caption">Commanding spec.position may translate; verify new position, view and metrics.</p></div>
```

The calculation re-aims from nav[0], the measured position. The call then commands spec.position and q_fix. This is not literally a guarantee of unchanged position: the motion API may move the robot toward the checkpoint, shifting the actual view again. Nor does distance_level ≥ 1 alone mean the distance already meets Lv3. The intent is a cheap attitude repair near the checkpoint; actual motion and scores must be checked.

## 25. Call site 3 — continuously aiming during a fly-through

The source cites S8's pathplan.py fly-through prototype as a **conceptual extension**, not an established third literal function call. It plans attitude transitions in gaps and holds target attitude in judging zones while moving.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/fly-through.svg" alt="Conceptual extension: changing sightlines during motion" loading="lazy"></figure>
```

At time $t$, the position is $p(t)$, so the actual view is $\hat v(t)=\widehat{m-p(t)}$. Even a fixed target attitude may acquire a changing centering error as the robot moves. A continuously re-aiming trajectory can use the same geometry at successive times. Then the resulting changing orientation, angular rate and acceleration must be feasible with the available fan torque. A fly-through still needs to satisfy the actual judging rules; a single perfect angle sample is not enough.

The supplied source also distinguishes fan mode. Its fanctl.Leg uses plain spec.position and spec.target_q; source-observed L1 errors were 2–4 mm, and typical 2–5 mm errors produce a pure lateral leak of only 0.23–0.57° at 0.5 m. W12 reportedly had a maximum 0.167 m error during a leg, with a report at 0.012 m and logged centering ≤0.5°. Flight-path deviations and report-point errors are different measures. The reported 6° margin makes the simple target a reasonable design choice in those tested conditions; precision does not imply the correction would never be needed.

```{raw} html
<div class="hb-card"><div class="hb-title">Why the project can choose different aiming approaches</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Fan mode</span><p>Typical report error 2–5 mm<br>Lateral leak ≈ 0.23–0.57°<br>Plain target in source Leg</p></div><div class="hb-panel"><span class="hb-badge blue">JAXA / edge path</span><p>Deliberate offset up to 4 cm<br>Lateral leak ≈ 4.574°<br>Re-aim to preserve budget</p></div></div><p class="hb-caption">Source observations, not universal accuracy guarantees for either controller.</p></div>
```

## 26. Case study — evidence, time saved and attribution discipline

The source reports S1's Lv3 edge idea saved 8–10 s per run at identical points (about +3 points on a perfect Normal run). Lower-grade edges were rejected given then-unknown lower-band point values and the Very hard feasibility problem. This is a study estimate/observation, not guaranteed competition performance.

The supplied module reports 20 offline courses with simulated controller error using --err: every checkpoint Lv3, no fallbacks or aim fixes, same goals/checkpoints as v1.6. Mean time savings per level:

```{raw} html
<div class="hb-card"><div class="hb-title">Reported offline mean time saved by v1.7</div><div class="m12-barlabel"><span>Easy</span><b>6.0 s</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><div class="m12-barlabel"><span>Normal</span><b>1.9 s</b></div><div class="m12-track"><div style="background:#2563eb;width:31.67%"></div></div><div class="m12-barlabel"><span>Hard</span><b>4.8 s</b></div><div class="m12-track"><div style="background:#2563eb;width:80.00%"></div></div><div class="m12-barlabel"><span>Very hard</span><b>2.2 s</b></div><div class="m12-track"><div style="background:#2563eb;width:36.67%"></div></div><p class="hb-caption">20 offline courses with simulated controller error; values reported in source lesson.</p></div>
```

| Course | Source-reported mean time saved |
|---|---:|
| Easy | 6.0 s |
| Normal | 1.9 s |
| Hard | 4.8 s |
| Very hard | 2.2 s |

For web run W4, it reports 24 accepted band-3 reports, distances 2–5 cm, centering ≤4.2°, roll ≤2.6°. It also reports losing the Normal goal due to the planner's count-maximizing objective and a 12 s startup charged against the budget. These are distinct outcomes: successful checkpoint aiming does not ensure overall route completion.

```{raw} html
<div class="hb-card"><div class="hb-title">W4: accepted checkpoint reports, but goal is separate</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Checkpoint geometry</span><p>24 band-3 reports accepted<br>Distance 2–5 cm<br>Centering ≤ 4.2°<br>Roll ≤ 2.6°</p></div><div class="hb-panel"><span class="hb-badge red">Normal goal loss</span><p>Count-maximizing planner<br>12 s startup against budget<br>Aiming and route planning<br>are distinct concerns.</p></div></div><p class="hb-caption">Source-reported W4 evidence; no new flight logs or judge tests were executed.</p></div>
```

E5 CP2 reportedly accepted a Lv3 report while the robot was gliding the last 2 cm at about 2 cm/s. At constant speed that is 1 s of remaining travel. The log noted rising centering; a fixed orientation can become less aligned while position changes. This observation motivated SLOW_MPS and STILL_S rather than changing the aiming formula.

```{raw} html
<figure class="m25-figure"><img src="../_static/images/module-2.5/glide-example.svg" alt="A fixed orientation can drift off aim while moving" loading="lazy"></figure>
```

The source acknowledges W13 (v5.0 MPC, 203.51 point average), C1 (clock/undock experiment) and S8. According to its evidence update, C1 settled the previously open scoring clock question for the shipped judge.py: it starts on "Mission Start". S8 relates to attitude in judging zones. These are source-reported observations; the original logs, simulator, judge and repository are not supplied here. The current module does not independently confirm those tests.

## 27. Validation — what should be tested, and what the evidence means

The source's test_aim_fix reportedly tests 2,000 random poses in a Very hard course, filtered within 10 cm, asserting Lv3 after the fix and both angular errors below $10^{-4}$ degrees. It counts the initial sub-Lv3 poses. This tests the function in the relevant generated course geometry; it does not prove the distance band for arbitrary positions, prove nonsingular twist for all possible target orientations, or demonstrate physical control.

```{raw} html
<div class="hb-card"><div class="hb-title">Check the function across many valid poses</div><div class="m12-steps"><div class="m12-step"><b class="blue">Valid course</b><br><span class="hb-caption">Marker + target</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Plain eval</b><br><span class="hb-caption">Initial grade</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Apply fix</b><br><span class="hb-caption">New angles</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Verify</b><br><span class="hb-caption">Lv3, &lt; 1e−4°</span></div></div><p class="hb-caption">Source reports 2,000 test poses; offline lesson tests are independent math checks.</p></div>
```

A useful standalone property test uses a nominally aligned quaternion and a unit sightline near the nominal view. Randomize a physically valid roll, arbitrary unit direction and offsets; reject singular views/twist pairs rather than claiming those undefined metrics are zero. Compare both metrics before and after. Use wrapped angle differences and stable angle calculations in independent checks.

The offline activities in this package implement quaternion arithmetic independently. Their validation includes 1,000 twist-lemma samples and 1,000 aiming examples with nonsingular geometry. Run the supplied project tests separately in the repository if you want to reproduce the reported judge comparisons.

## 28. Labs A–F — practise before revealing the answers

### Lab A — Planar re-aiming by hand

Using $p=(3.09,0,1)$, calculate the distance band and actual line of sight. Build the shortest-arc quaternion. Multiply by the Z −90° target, and use forward to verify the output points at the marker. Calculate both twists and explain why delta is zero.

```{raw} html
<iframe class="m25-frame" title="Lab A solution" src="../_static/interactive/module-2.5/lab-a.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — The out-of-plane case

Use the actual position $(3.07,0,1.07)$ and the same target. Calculate distance, plain centering, the swing quaternion, the two twist projections and angles, delta and correction. Compare the swing-only roll margin to the full corrected roll margin. Distinguish that margin from distance margin.

```{raw} html
<iframe class="m25-frame" title="Lab B solution" src="../_static/interactive/module-2.5/lab-b.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — A target nominally rolled 30°

Use $p=(3.09,0,1)$ and world −Y roll 30° composed onto the nominal Z −90° target. Why is plain roll error zero even though the reference changes with position? Verify the reference about the actual view, swing twist, delta, and final corrected quaternion. Explain why the determinant-only interpretation in the original source is incomplete.

```{raw} html
<iframe class="m25-frame" title="Lab C solution" src="../_static/interactive/module-2.5/lab-c.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — Prove the twist lemma numerically (Python)

Use a seeded set of 1,000 random normalized quaternions, random unit axes and angles α between −180° and +180°. The project module must be importable to run this example. Skip singular or near-singular twist pairs; require 1,000 accepted cases, not 1,000 attempts. Compare modulo 360° at the boundary.

~~~python
import math, random
import geometry as g
rng = random.Random(25)

def dot(a, b):
    return sum(x*y for x,y in zip(a,b))

def pair_size(q, a):
    return math.hypot(q[3], dot(q[:3], a))

tested = 0
while tested < 1000:
    q = g.q_normalize([rng.gauss(0,1) for _ in range(4)])
    a = g.v_unit([rng.gauss(0,1) for _ in range(3)])
    alpha_deg = rng.uniform(-180,180)
    q2 = g.q_normalize(g.q_mul(
        g.q_from_axis_angle(a, math.radians(alpha_deg)), q))
    if min(pair_size(q,a), pair_size(q2,a)) < 1e-8:
        continue
    actual = g.q_twist_deg(q2,a)-g.q_twist_deg(q,a)
    assert abs(g.wrap_deg(actual-alpha_deg)) < 1e-6
    # Rotation about a always leaves a fixed, not arbitrary vectors.
    a2 = g.q_rotate(g.q_from_axis_angle(a, math.radians(alpha_deg)), a)
    assert max(abs(x-y) for x,y in zip(a,a2)) < 1e-9
    tested += 1
~~~

For a companion check, choose $a=\operatorname{forward}(q)$ and repeat the left turn: compare forward before and after. Then choose a different axis, and demonstrate that arbitrary forward directions are not generally invariant.

```{raw} html
<iframe class="m25-frame" title="Lab D expected results" src="../_static/interactive/module-2.5/lab-d.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E — Reproduce the aiming property on valid course geometry

Use 1,000 random offsets with norm at most 0.09 m around valid nominal checkpoints. Random roll can be composed around the nominal forward direction; do not set a random physically incompatible target attitude and assume the distance and twist remain meaningful. Check band configuration and exclude undefined twist cases; record their count rather than hiding them. In your actual project's test harness, use the course definition and scorer:

~~~python
# spec must come from a valid generated course.
# pos is a sampled point within the specified distance band.
plain = scorer.evaluate(pos, spec.target_q, spec)
q = g.aim_from_here(pos, spec.marker_position, spec.target_q)
ev = scorer.evaluate(pos, q, spec)
assert ev['level'] == 3
assert ev['centering_deg'] < 1e-4
assert ev['roll_deg'] < 1e-4
upgraded += int(plain['level'] < 3)
~~~

This is the core excerpt rather than a runnable course generator. Initialize upgraded to 0; use your existing course fixtures and validated sample loop. If a pose fails, retain the geometry and diagnose why. Distance is not affected by the aiming function, so the level assertion depends on the chosen positions and bands.

```{raw} html
<iframe class="m25-frame" title="Lab E expected results" src="../_static/interactive/module-2.5/lab-e.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F — Why v1.7 needed the function

Calculate pure lateral centering for 4 cm at 0.5 m. Compare it to 4.5°. Compute the largest pure sideways displacement without correction at that limit. For 2.4 cm arrival error, compute the 0.5 m lateral example and explain why that number is not a complete worst-case guarantee of the 8° report margin.

```{raw} html
<iframe class="m25-frame" title="Lab F solution" src="../_static/interactive/module-2.5/lab-f.html" height="170" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 29. Checkpoint quiz

Try all eight questions from the source lesson before expanding the explanations.

```{raw} html
<iframe class="m25-frame" title="Checkpoint quiz — eight questions" src="../_static/interactive/module-2.5/checkpoint-quiz.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 30. Running glossary

| Term | Plain meaning |
|---|---|
| Nominal checkpoint | Centre the generator expects |
| Actual position | Where the robot is, or a candidate position to aim from |
| View / line of sight | Unit arrow from the robot to the marker |
| Centering | Angular separation of camera forward and actual view |
| Roll metric | Wrapped difference of twists about the same actual view |
| Leak | Position deviation appearing as pointing error |
| Swing | Shortest world turn aligning forward with view |
| Twist | Rotation measured about a selected axis |
| Twist lemma | Left turn about an axis adds that turn to its twist, modulo 360°, if defined |
| Aim fix | Left turn about the aligned view by minus the measured twist delta |
| Edge targeting | Command a position short of the centre and test safety before motion |
| Degenerate geometry | A zero sightline or undefined twist; not a valid perfect score |
| Safety check | Evaluate the candidate against internal margins before commanding it |

## 31. Prepare for Module 2.6 — from geometry to dynamics

Now we can construct ideal attitudes. The next module asks how the robot actually reaches those attitudes while forces, inertia, velocity and limited fan performance matter. Newton's $a=F/m$ explains translational acceleration; Euler's rigid-body equation for body axes is

$$
I\alpha=\tau-\omega\times(I\omega).
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Next: can the robot reach the desired attitude?</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Geometry (this module)</span><p>Where should camera point?<br>Compute target quaternion<br>Ideal scoring metrics</p></div><div class="hb-panel"><span class="hb-badge green">Dynamics (Module 2.6)</span><p>Force → acceleration<br>Torque and inertia → spin<br>Fan lag, braking, integration</p></div></div><p class="hb-caption">Rigid-body equation: Iα = τ − ω × (Iω).</p></div>
```

The supplied teaser asks: the robot is spinning about its body nose at 0.5 rad/s and also turning around Z. Suppose fans command zero torque. Why can angular acceleration still be nonzero? Because the inertia-weighted angular velocity and angular velocity need not point in the same direction when body moments of inertia differ. Module 2.6 will develop that idea, numerical integration with 2 ms step, fan lag and braking distance, including a reported 21-second loss case study.

**Core takeaway:** Do not assume that the target attitude is correct from every position. Align the camera with the actual sightline, measure the twist residual on that same axis, and counter-rotate about it. Preserve the correct geometry, verify the resulting pose against the judge, and keep the motion controller responsible for executing it.
