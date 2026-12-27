# Module 1.5 — Checkpoint Anatomy and the Three Measurements

**Lesson 17 · Master track · 90–120 minutes · Part 1: Foundations**

The robot may fly exactly where we asked it to fly, yet receive a lower checkpoint grade. Why? Because arriving at a location, accurately aiming a camera, and keeping the camera's roll aligned are three different requirements. This module connects the physical measurements from Part 2 to the grading logic in scorer.py.

**Prerequisites:** Module 1.4 (ROS services) and Part 2, Modules 2.3–2.5 (vectors, quaternions, aiming). We will read the supplied excerpts of scorer.py, the geometry helpers and the course-loading contract. This lesson adapts the original Lesson 17 source notes. All specific project observations below are source-reported, not independent inspection of the official judge.

**By the end you should be able to:**

- Explain the physical meaning of every essential checkpoint field.
- Calculate distance, centering and roll errors with vectors and quaternions.
- Convert those measurements into individual grades and the final weakest-link grade.
- Understand the actual alias cascades and design a defensive parser without silently inventing rules.
- Explain why an action result cannot substitute for checking the judge's acceptance criteria.

## 1. Why this lesson matters — the photography exam

Imagine participating in a photography competition. The examiner puts a mark on the floor, points to a subject displayed on a wall and tells you to stand on the mark. Your job is to take a correctly framed, level photo.

```{raw} html
<figure class="m41-figure m41-photo"><img src="../_static/images/module-4.1/photos/photographer.jpg" alt="A photographer framing a subject; an analogy for position, aim and roll." loading="lazy"><figcaption>A photographer framing a subject; an analogy for position, aim and roll. Photo: <a href="https://commons.wikimedia.org/wiki/File:Photographer_focusing_camera_(Unsplash).jpg">Joseph Chan</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized preview.</figcaption></figure>
```

The judge asks three separate questions. Did you stand on the prescribed mark? Is the subject centered? Is the camera twisted sideways compared with the required orientation?

```{raw} html
<div class="hb-card"><div class="hb-title">One checkpoint, three separate tests</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Distance</span><p>Hover centre error<br>Metres<br>Not marker distance</p></div><div class="hb-panel"><span class="hb-badge green">Centering</span><p>Camera points at target<br>Degrees<br>Forward vs sightline</p></div><div class="hb-panel"><span class="hb-badge orange">Roll</span><p>Twist about sightline<br>Degrees<br>Reference alignment</p></div></div><p class="hb-caption">The final grade depends on every required metric.</p></div>
```

The robot performs a similar task in 3D microgravity. It must place its centre at the checkpoint's target position, aim its camera at the marker, and match the required twist alignment. These are geometric criteria. The analogue of a level horizon is the desired roll reference, not necessarily the station floor, because the robot is free to rotate in three dimensions.

```{raw} html
<figure class="m41-figure m41-photo"><img src="../_static/images/module-4.1/photos/camera-viewfinder.jpg" alt="Looking into a real camera viewfinder; composition analogy, not Int-Ball2 imagery." loading="lazy"><figcaption>Looking into a real camera viewfinder; composition analogy, not Int-Ball2 imagery. Photo: <a href="https://commons.wikimedia.org/wiki/File:Look_into_the_view_finder_of_a_camera.jpg">Christian Barmala</a> · CC BY 2.0 <a href="https://creativecommons.org/licenses/by/2.0/">license</a>; resized published preview.</figcaption></figure>
```

| Metric | Meaning | Unit |
|---|---|---|
| Distance | Robot centre vs prescribed hover centre | m |
| Centering | Angle between the camera's forward direction and marker line of sight | degrees |
| Roll | Wrapped twist difference about the marker line of sight, as in the supplied scorer | degrees |

A centered image can still be tilted. A level image can still be off-center. A beautiful photo may be taken from the wrong physical position. A grade depends on the required quantities, not appearance alone.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/camera-comparison.svg" alt="A centered target can still have the wrong roll" loading="lazy"></figure>
```

## 2. Checkpoint anatomy: the position is not the marker

```{raw} html
<figure class="m41-figure m41-photo"><img src="../_static/images/module-4.1/photos/kibo-pm-interior.jpg" alt="Kibo pressurized module interior shortly after installation on the ISS, 7 June 2008. Real environment context, not course checkpoint coordinates." loading="lazy"><figcaption>Kibo pressurized module interior shortly after installation on the ISS, 7 June 2008. Real environment context, not course checkpoint coordinates. Photo: <a href="https://commons.wikimedia.org/wiki/File:Kibo_PM_interior.jpg">NASA, S124-E-07017</a> · Public domain (NASA); cropped preview as published.</figcaption></figure>
```

Kibo contains target surfaces and hovering locations. Do not confuse the two. Think about a hula hoop hanging in front of a bullseye on a wall: fly through or hover at the hoop's centre, then look at the bullseye.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/checkpoint-geometry.svg" alt="Hover at c; aim toward the marker m" loading="lazy"></figure>
```

Let c be the desired robot centre, m the marker position, p the actual robot centre and q the actual attitude. q* denotes the target attitude supplied by the course. A common nominal standoff in the source examples is 0.5 m; this is not a universal checkpoint constant.

```{raw} html
<figure class="m41-figure m41-photo"><img src="../_static/images/module-4.1/photos/swarmie-apriltag.jpg" alt="NASA Swarmathon robot and a cube bearing a visual fiducial, 19 April 2017. Real marker analogy; not the KiboRPC course marker." loading="lazy"><figcaption>NASA Swarmathon robot and a cube bearing a visual fiducial, 19 April 2017. Real marker analogy; not the KiboRPC course marker. Photo: <a href="https://commons.wikimedia.org/wiki/File:KSC-20170419-PH_KLS01_0056_(34139872896).jpg">NASA / Kim Shiflett</a> · Public domain (NASA); resized preview.</figcaption></figure>
```

The real photo shows a NASA Swarmathon robot and a cube bearing an AprilTag, a terrestrial example of a visual fiducial. It is not a Kibo-RPC checkpoint or the actual marker family used by the project. The drawings in this lesson use generic target symbols, not reproduced marker codes.

A checkpoint is a data structure describing the desired geometry **and** its rubric. An invented teaching JSON example based on the supplied parser shape:

~~~json
{
  "checkpoint_id": 5,
  "position": [2.0, 0.0, 0.8],
  "marker_pose": {
    "position": [2.5, 0.0, 0.8]
  },
  "score_bands": [
    {"radius": 0.10, "level": 3},
    {"radius": 0.20, "level": 2},
    {"radius": 0.30, "level": 1}
  ],
  "attitude": {
    "quaternion": [0, 0, 0, 1],
    "centering_bands": [
      {"angle": 10, "level": 3},
      {"angle": 20, "level": 2},
      {"angle": 30, "level": 1}
    ],
    "roll_bands": [
      {"angle": 10, "level": 3},
      {"angle": 20, "level": 2},
      {"angle": 30, "level": 1}
    ]
  }
}
~~~

In this JSON example, the quaternion is shown in **xyzw** order (identity). The supplied lesson does not establish the actual serialized quaternion convention; inspect geometry.py and the API before ingesting real data. In the math and offline teaching calculators we explicitly use **wxyz** (identity = (1,0,0,0)) and a body-to-world active rotation. Convert at the boundary if needed, not halfway through a calculation.

```{raw} html
<div class="hb-card"><div class="hb-title">Read checkpoint fields as physical quantities</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">checkpoint_id</span><p>Identify checkpoint to report<br>position → desired centre c</p></div><div class="hb-panel"><span class="hb-badge green">marker_pose</span><p>position → visual target m<br>Not hover point</p></div><div class="hb-panel"><span class="hb-badge orange">score_bands</span><p>Distance threshold / level<br>Units: m</p></div><div class="hb-panel"><span class="hb-badge blue">attitude</span><p>quaternion → q*<br>centering_bands, roll_bands (deg)</p></div></div><p class="hb-caption">Illustrative schema matching the supplied excerpt; verify exact serialization.</p></div>
```

The checkpoint ID connects geometry, grading and reporting. The position specifies the desired hover centre (not the marker). marker_pose gives the marker position; attitude includes the target quaternion and angular bands. The supplied scorer reads the distance list under score_bands. The exact structure and units must be validated against the version you actually use.

## 3. Where do the grading thresholds come from?

The course-loading workflow retrieves checkpoint definitions through the mission API (the notes refer to /mission/get_checkpoints and user_template.py::__load_course). The course includes metric-specific thresholds. We should not assume all checkpoints use identical numbers.

```{raw} html
<div class="hb-card"><div class="hb-title">Course service supplies geometry and grading rubric</div><div class="m12-steps"><div class="m12-step"><b class="blue">Mission API</b><br><span class="hb-caption">Checkpoint list</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Course loader</b><br><span class="hb-caption">Resolve fields</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Spec</b><br><span class="hb-caption">c, m, q* + bands</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Scorer</b><br><span class="hb-caption">Estimated pose</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Grade</b><br><span class="hb-caption">Minimum</span></div></div><p class="hb-caption">Do not hard-code official thresholds from the teaching defaults.</p></div>
```

Throughout this lesson we use the default example:

| Level | Distance error | Centering error | Roll error |
|---|---:|---:|---:|
| Lv3 | ≤0.10 m | ≤10° | ≤10° |
| Lv2 | ≤0.20 m | ≤20° | ≤20° |
| Lv1 | ≤0.30 m | ≤30° | ≤30° |
| 0 | >0.30 m | >30° | >30° |

```{raw} html
<div class="hb-card"><div class="hb-title">Default illustrative distance thresholds</div><div style="display:flex;border-radius:6px;overflow:hidden;border:1px solid var(--hb-border)"><div style="flex:1;background:#16a34a;color:#fff;text-align:center;font-weight:700;padding:10px 4px;font-size:.95rem">Lv3</div><div style="flex:1;background:#2563eb;color:#fff;text-align:center;font-weight:700;padding:10px 4px;font-size:.95rem">Lv2</div><div style="flex:1;background:#d97706;color:#fff;text-align:center;font-weight:700;padding:10px 4px;font-size:.95rem">Lv1</div><div style="flex:1;background:#dc2626;color:#fff;text-align:center;font-weight:700;padding:10px 4px;font-size:.95rem">0</div></div><div style="display:flex;justify-content:space-between;font-size:.82rem;color:var(--hb-muted);margin-top:5px"><span>0</span><span>.10</span><span>.20</span><span>.30</span><span>metres</span></div><p class="hb-caption">Threshold endpoints belong to the band on their left; failure extends beyond 0.30 m.</p></div>
```

The first band whose threshold is **greater than or equal to** the measurement is selected from thresholds sorted numerically ascending. For these distance bands, 0.1000 m is Lv3, 0.1001 m is Lv2, and 0.3001 m is 0. These are ideal arithmetic comparisons. Floating-point roundoff and estimation uncertainty require deliberate boundary handling and an operational margin, not arbitrary rounding up.

```{raw} html
<div class="hb-card"><div class="hb-title">Default illustrative angular thresholds</div><div style="display:flex;border-radius:6px;overflow:hidden;border:1px solid var(--hb-border)"><div style="flex:1;background:#16a34a;color:#fff;text-align:center;font-weight:700;padding:10px 4px;font-size:.95rem">Lv3</div><div style="flex:1;background:#2563eb;color:#fff;text-align:center;font-weight:700;padding:10px 4px;font-size:.95rem">Lv2</div><div style="flex:1;background:#d97706;color:#fff;text-align:center;font-weight:700;padding:10px 4px;font-size:.95rem">Lv1</div><div style="flex:1;background:#dc2626;color:#fff;text-align:center;font-weight:700;padding:10px 4px;font-size:.95rem">0</div></div><div style="display:flex;justify-content:space-between;font-size:.82rem;color:var(--hb-muted);margin-top:5px"><span>0</span><span>10</span><span>20</span><span>30</span><span>degrees</span></div><p class="hb-caption">Used separately for centering and roll in examples; actual course bands may differ.</p></div>
```

```{raw} html
<iframe class="m41-frame" title="Classify a measurement using three sorted bands" src="../_static/interactive/module-4.1/band-calculator.html" height="950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The example's grade levels are not necessarily points. A level-to-point mapping, multipliers or bonuses need the official rule/score table. The source mentions a seven-point loss in one example; we cannot derive that point value from the three thresholds alone.

## 4. Metric 1 — Distance error in metres

The robot's position p and checkpoint centre c are expressed in the same world frame. Compute vector error e=p−c and then its Euclidean length:

$$
d=\|p-c\| = \sqrt{(p_x-c_x)^2+(p_y-c_y)^2+(p_z-c_z)^2}.
$$

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/distance-vector.svg" alt="Measure distance to the hover centre, not the marker" loading="lazy"></figure>
```

Example: c=(2,0,0.8) and p=(2.03,0.04,0.8). Error vector = (0.03,0.04,0), so $d=\sqrt{0.03^2+0.04^2}=0.05$ m = 5 cm, Lv3 in the example. Do not add the axis magnitudes: 3 cm + 4 cm = 7 cm is not the direct Euclidean distance.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/distance-triangle.svg" alt="A 3–4–5 cm right triangle" loading="lazy"></figure>
```

If error along x, y, z is 0.06 m each, the total distance is $\sqrt3(0.06)=0.103923$ m. Every individual axis is within 0.10 m, but the total goes outside the Lv3 sphere. This is why independently checking |dx|, |dy|, |dz| against the radius is incorrect.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/distance-3d.svg" alt="Three individually small axis errors can exceed the sphere" loading="lazy"></figure>
```

```{raw} html
<iframe class="m41-frame" title="Euclidean 3D distance to checkpoint centre" src="../_static/interactive/module-4.1/distance-calculator.html" height="950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Distance is to the prescribed hovering point, not to the wall or the marker. It also is not skin-to-wall clearance (Part 5, Module 5.3). A high distance grade does not imply a collision-free location or time-stable hold.

## 5. Metric 2 — Centering: is the camera looking at the marker?

A camera's forward direction is a vector; the marker's line of sight is another vector. Centering is the angle between them, not the difference in their endpoint coordinates.

For the project convention in the supplied geometry notes, the camera looks along body +X. Use the normalized body-to-world quaternion q:

$$
\hat f=R(q)(1,0,0)=q\otimes(0,1,0,0)\otimes\bar q.
$$

The last expression is a pure quaternion in wxyz notation; take its vector part. Here $\bar q$ is quaternion conjugate, not the course target $q^*$.

$$
v=m-p,\qquad \hat v=\frac{v}{\|v\|},\qquad
\theta_c=\cos^{-1}(\operatorname{clamp}(\hat f\cdot\hat v,-1,1)).
$$

Convert the acos output from radians to degrees. Both vectors must be normalized, finite and in the same frame. If p=m (zero line of sight), the centering angle is undefined. Reject the evaluation or use an explicitly authorized fallback; it is not automatically perfect.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/centering-vectors.svg" alt="Centering is the angle between two unit vectors" loading="lazy"></figure>
```

Example: camera forward = (1,0,0), marker sightline = (0.98480775,0.17364818,0). Dot product ≈0.98480775 = cos(10°). Centering is approximately 10°, the inclusive Lv3 boundary in the default example. Dot zero means 90°; dot −1 means the camera points backward at 180° error.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/dot-angle.svg" alt="The dot product encodes the angle" loading="lazy"></figure>
```

```{raw} html
<iframe class="m41-frame" title="Angle between forward vector and marker line of sight" src="../_static/interactive/module-4.1/centering-calculator.html" height="950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### How much does a sideways movement hurt aiming?

Assume c=(0,0,0), m=(0.5,0,0), and nominal forward +X. The robot moves laterally to p=(0,0.09,0), but keeps its course attitude.

Distance d=0.09 m: Lv3.

The new line of sight is (0.50,−0.09,0). The centering error is

$$
\theta_c=\tan^{-1}\left(\frac{0.09}{0.50}\right)=10.204^\circ.
$$

Centering becomes Lv2 even though distance is Lv3. In this planar pure-yaw example with identity target and zero roll, the twist error is zero.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/drift-aim.svg" alt="A 9 cm lateral drift makes the nominal aim miss" loading="lazy"></figure>
```

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/centering-curve.svg" alt="Short standoff amplifies angular error" loading="lazy"></figure>
```

The critical sideways offset for 10° at 0.50 m axial distance is $0.50\tan10^\circ=0.0881635$ m (8.816 cm). At 5 cm offset, centering≈5.711°. At 15 cm offset, centering≈16.699°. Nearer targets are more angle-sensitive. If there is also axial displacement, replace 0.50 by the actual along-forward separation and handle behind-camera cases.

```{raw} html
<iframe class="m41-frame" title="How lateral displacement changes the aiming angle" src="../_static/interactive/module-4.1/lateral-calculator.html" height="950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 6. Quaternion refresher and the roll measurement

Centering does not constrain rotation about the viewing axis. You can aim a camera perfectly at a target and then twist it by 25°. The camera is still aiming correctly, but the image is tilted.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/roll-comparison.svg" alt="Rotation about the sightline changes roll, not aim" loading="lazy"></figure>
```

A unit quaternion in the teaching convention is $(w,x,y,z)=(w,\mathbf v_q)$:

$$
q=\left(\cos(\phi/2),\ \hat a\sin(\phi/2)\right)
$$

for rotation angle φ about axis a. The supplied roll calculation projects the quaternion vector onto the **world-space line-of-sight unit axis** used by the scorer, and extracts a twist angle using

$$
\operatorname{twist}(q,\hat v)=2\operatorname{atan2}(\mathbf v_q\cdot\hat v,w).
$$

Convert to degrees. This is a swing–twist-style component of the absolute orientation. For a pure rotation around the given axis, it returns that rotation modulo full turns. For general orientations the supplied metric is a difference of two absolute twists about the same viewing axis; do not silently replace it by a full quaternion geodesic angle or a different image-roll convention.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/twist-projection.svg" alt="Project quaternion vector part onto sight axis" loading="lazy"></figure>
```

The projected twist quaternion (scalar w, axis-parallel component) is undefined when both are zero, e.g. an exact 180° swing about a perpendicular axis. Close to this degeneracy, twist can be ill-conditioned. The actual geometry helper's behavior must be inspected. The offline teaching implementation rejects singular cases. Ensure camera forward-axis and quaternion handedness/ordering agree with the production helper.

### Worked example: pure roll around +X

Let the robot point along +X, with actual roll +25° and target roll +5°. Quaternions in wxyz order:

$$
q=(\cos12.5^\circ,\sin12.5^\circ,0,0)
\approx(0.976296,0.216440,0,0).
$$

$$
q^*=(\cos2.5^\circ,\sin2.5^\circ,0,0)
\approx(0.999048,0.043619,0,0).
$$

If sightline is (1,0,0), twist(q)=25°, twist(q*)=5°. Difference 20°, so roll error = 20° (Lv2 at the default inclusive boundary, subject to numerical roundoff). Centering remains 0° in this pure roll example.

```{raw} html
<div class="hb-card"><div class="hb-title">Pure roll around +X: subtract target twist</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Actual +25°</span><p>q = (0.976296, 0.216440, 0, 0)<br>twist = 25°</p></div><div class="hb-panel"><span class="hb-badge green">Target +5°</span><p>q* = (0.999048, 0.043619, 0, 0)<br>twist = 5°</p></div></div><p class="hb-caption">Roll error = |wrap(25° − 5°)| = 20° (wxyz convention).</p></div>
```

```{raw} html
<iframe class="m41-frame" title="Quaternion twist difference around one axis" src="../_static/interactive/module-4.1/twist-calculator.html" height="1500" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 7. Why angles need wrapping

Angles live on a circle. 359° is only 2° from 1°, not 358°. If our code subtracts their numbers and takes an absolute value without wrapping, it thinks a nearly perfect roll is severely wrong.

Use

$$
\operatorname{wrap}_{deg}(a)=((a+180)\bmod360)-180.
$$

This maps finite angles into the half-open interval [−180°,180°). The signed roll difference is wrapped first and then its magnitude taken:

$$
\theta_r=\left|\operatorname{wrap}_{deg}\left(
\operatorname{twist}(q,\hat v)-\operatorname{twist}(q^*,\hat v)
\right)\right|.
$$

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/wrap-circle.svg" alt="359° and 1° are close on a circle" loading="lazy"></figure>
```

| Input | Wrapped |
|---:|---:|
| 350° | −10° |
| −190° | +170° |
| 180° | −180° |
| −358° | +2° |

For actual roll 359°, target 1°, raw difference = +358°; wrap = −2°, absolute = 2°. Reversing actual/target gives +2° wrapped and the same absolute error. q and −q represent the same rotation; projected atan2 twist may differ by 360°, so wrapping resolves the representation difference when projection is nonsingular.

```{raw} html
<div class="hb-card"><div class="hb-title">A half-open interval of signed angles</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Input (°)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Wrapped (°)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Interpretation</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">350</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−10</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10° backward</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">−190</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">170</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">170° forward</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">180</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−180</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Boundary convention</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">−358</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Two degrees forward</td></tr></tbody></table></div><p class="hb-caption">Wrap to [−180°, 180°), then take magnitude for roll error.</p></div>
```

```{raw} html
<iframe class="m41-frame" title="Wrap angles before computing magnitude" src="../_static/interactive/module-4.1/wrap-calculator.html" height="950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 8. Put all geometry together: one pose, three numbers

The teaching example uses wxyz order and +X forward. c=(0,0,0), m=(0.50,0,0), p=(0,0.09,0), q=(1,0,0,0), q*=(1,0,0,0). Calculation:

- d=0.09 m → Lv3.
- forward=(1,0,0), view=(0.98418,−0.17715,0) approximately. Centering=10.204° → Lv2.
- Both projected twists are 0°, roll=0° → Lv3.

```{raw} html
<div class="hb-card"><div class="hb-title">From a reported pose to three geometric measurements</div><div class="m12-steps"><div class="m12-step"><b class="blue">p and c</b><br><span class="hb-caption">Euclidean norm</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">q and m−p</b><br><span class="hb-caption">Forward dot view</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">q and q*</b><br><span class="hb-caption">Twists + wrap</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Bands</b><br><span class="hb-caption">Classify each</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Final</b><br><span class="hb-caption">Minimum</span></div></div><p class="hb-caption">All coordinates in a consistent frame; angular metrics assume valid inputs.</p></div>
```

The final grade is Lv2 under default bands. Try the pose-based calculator below. It accepts c, m, p, q and q* explicitly via separate coordinate fields, normalizes each quaternion, computes forward and world view, then evaluates all three metrics with the illustrative bands. It is not the official geometry.py or judge.

```{raw} html
<iframe class="m41-frame" title="Evaluate a pose from coordinates and quaternions" src="../_static/interactive/module-4.1/pose-calculator.html" height="1900" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 9. The weakest-link rule

A checkpoint is graded using the worst participating metric grade. With the example's 0/1/2/3 levels, the source rule can be written simply:

$$
L_{final}=\min(L_d,L_c,L_r).
$$

If any participates at level 0, the minimum is already 0. If a criterion is legitimately disabled or absent per verified rules, the supplied code uses the minimum of participating grades instead. Missing or invalid data must not silently disable a required criterion in a hardened system.

```{raw} html
<div class="hb-card"><div class="hb-title">The lowest participating grade determines the result</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge green">Distance</span><p>Lv3</p></div><div class="hb-panel"><span class="hb-badge orange">Centering</span><p>Lv2 → sets Final</p></div><div class="hb-panel"><span class="hb-badge green">Roll</span><p>Lv3</p></div></div><p class="hb-caption">Final = Lv2. Not an average; raising an already higher grade may not change the result.</p></div>
```

Think of a chain. Two strong links do not make the chain strong if one link is weak. Improving a grade that is already above the minimum may make no difference. Improve the bottleneck, then check the other criteria again.

```{raw} html
<div class="hb-card"><div class="hb-title">A chain is limited by its weakest required link</div><div class="m12-steps"><div class="m12-step"><b class="green">Distance</b><br><span class="hb-caption">Lv3</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Roll</b><br><span class="hb-caption">Lv0 — broken link</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Centering</b><br><span class="hb-caption">Lv3</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Final</b><br><span class="hb-caption">Minimum = 0</span></div></div><p class="hb-caption">A failed required metric is not rescued by two perfect ones.</p></div>
```

Consider five states with the defaults:

| State | Distance | Centering | Roll | Levels (D,C,R) | Final |
|---|---:|---:|---:|---|---|
| A — perfect geometry | 0.00 m | 0° | 0° | 3,3,3 | Lv3 |
| B — distance drift | 0.15 m | 0° | 0° | 2,3,3 | Lv2 |
| C — stale nominal aim | 0.09 m | 10.204° | 0° | 3,2,3 | Lv2 |
| D — large roll | 0.05 m | 5° | 25° | 3,3,1 | Lv1 |
| E — invalid roll grade | 0.08 m | 8° | 35° | 3,3,0 | 0 |

```{raw} html
<div class="hb-card"><div class="hb-title">Five pose scenarios under the illustrative rubric</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">State</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">D</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">C</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">R</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Final</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">A — perfect</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-green);font-weight:700;">Lv3</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">B — drift</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-red);font-weight:700;">Lv2</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">C — nominal aim</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);color:var(--hb-red);font-weight:700;">Lv2</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">D — bad roll</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">1</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Lv1</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">E — failed roll</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td></tr></tbody></table></div><p class="hb-caption">Grades only; point conversion requires a separate authorized rule table.</p></div>
```

D is not rescued by good distance and centering. E scores level 0 even though two metrics are Lv3. If both D and C are level 2, improving only D to 3 leaves final level 2.

```{raw} html
<iframe class="m41-frame" title="Weakest-link grade with a configurable rubric" src="../_static/interactive/module-4.1/grade-calculator.html" height="1500" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Try changing each metric, then change the band thresholds. Observe that the same pose can be graded differently by a different rubric. The provided practice calculator uses three-level monotone bands and rejects invalid/nonascending threshold triples.

## 10. The purpose of aim_from_here: fix the angle at the position you actually have

When the controller references the nominal course attitude while p drifts, the camera may keep pointing along the old ray. The marker now lies in another direction. Instead compute the desired forward direction as

$$
\hat f_{desired}=\frac{m-p_{estimated}}{\|m-p_{estimated}\|}.
$$

Use a pointing quaternion and choose the appropriate twist about this ray to match target twist under the scorer's convention. For example, for p=(0,0.09,0), m=(0.5,0,0), desired yaw about world Z ≈−10.204°. Ideal geometric centering then becomes zero. The distance remains 0.09 m. The target roll may be maintained by appropriately adjusting twist around the sight axis.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/aim-correction.svg" alt="Recompute the pointing direction from the actual pose" loading="lazy"></figure>
```

In a teaching construction, first rotate body +X to the normalized sight vector (choose a deterministic perpendicular axis for the exact-opposite case). Compute the target's twist about that same view axis and the pointing quaternion's current twist. Apply their wrapped difference as a world-axis rotation around the sightline. This retains forward direction because rotation about the sightline leaves the sightline unchanged. When twists are nonsingular and conventions match, it matches the source formula. Validate actual aim_from_here implementation, mounting, target visibility, controller orientation limits and exact judge metric.

```{raw} html
<div class="hb-card"><div class="hb-title">Ideal geometric aim-from-here construction</div><div class="m12-steps"><div class="m12-step"><b class="blue">Current est.</b><br><span class="hb-caption">p_est</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Sight axis</b><br><span class="hb-caption">normalize m−p</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Point</b><br><span class="hb-caption">+X → sight</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Twist</b><br><span class="hb-caption">Match q* twist</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Command</b><br><span class="hb-caption">Desired q</span></div></div><p class="hb-caption">Requires nonsingular twists, consistent conventions, visibility, and tracking.</p></div>
```

```{raw} html
<iframe class="m41-frame" title="Ideal aim-from-here (lateral offset and nominal roll)" src="../_static/interactive/module-4.1/aim-calculator.html" height="950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This corrects C's **grade** ideally from (3,2,3) to (3,3,3), not its physical position to scenario A. It cannot repair 0.15 m distance drift; that still caps the grade at Lv2. It cannot guarantee actual centering or roll from delayed/biased/noisy estimated position, imperfect attitude tracking, actuator limits or a singular target twist. The source's statement that aim_from_here makes both attitude metrics zero is an ideal kinematic goal, not an operational guarantee.

```{raw} html
<div class="hb-card"><div class="hb-title">Ideal geometry is not guaranteed actual performance</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Ideal reference</span><p>Point exactly at marker<br>Match desired twist<br>Distance unchanged</p></div><div class="hb-panel"><span class="hb-badge orange">Actual robot</span><p>Delayed noisy nav<br>Finite tracking error<br>Limits and disturbances</p></div></div><p class="hb-caption">Local estimated grade is not necessarily the judge grade.</p></div>
```

## 11. The parser: why several keys appear to mean the same thing

A course can contain slightly different JSON vocabulary depending on producers, versions or compatibility layers. The supplied lesson attributes this to API evolution and several simulator nodes (generate_objects.py, krpc_api_node, judge.py). That is a plausible explanation, but the actual release history is not included or independently verified. Design a parser for documented aliases, not arbitrary typos.

```{raw} html
<div class="hb-card"><div class="hb-title">Threshold aliases depend on the metric</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Distance key: radius</span><p>radius → margin → distance<br>threshold is not a fallback<br>Example: 0.10 m</p></div><div class="hb-panel"><span class="hb-badge green">Angular key: angle</span><p>angle → margin → threshold<br>distance is not a fallback<br>Example: 10°</p></div></div><p class="hb-caption">Level aliases: level → score → point → points.</p></div>
```

Read the actual _bands excerpt carefully. It has a **metric-dependent** threshold cascade:

| Metric key supplied | Checked threshold names in order |
|---|---|
| radius (distance call) | radius → margin → distance |
| angle (centering / roll call) | angle → margin → threshold |
| level | level → score → point → points |

The narrative mentions radius, margin, threshold and distance together. In the pasted implementation, threshold is only the final fallback when key=="angle"; a distance band containing only threshold is **not** accepted by that exact code. Conversely, distance is not a fallback for the angle call. A typo raduis is not recognized.

A direct lookup b["radius"] can raise KeyError if absent. A cascade supplies another key when the preferred key is missing. Note that dict.get(key, fallback) uses the fallback only when key is **absent**. If radius exists with None, it returns None rather than the margin value. Conflicting aliases are not checked by the source cascade.

```{raw} html
<div class="hb-card"><div class="hb-title">A key with None is different from an absent key</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Absent radius</span><p>{&quot;margin&quot;: 0.2}<br>Fallback → 0.2<br>Conversion succeeds</p></div><div class="hb-panel"><span class="hb-badge red">Present radius = None</span><p>{&quot;radius&quot;: null, &quot;margin&quot;: 0.2}<br>get returns None<br>float(None) raises TypeError</p></div></div><p class="hb-caption">The source skips that row; strict parsing should diagnose invalid/conflicting aliases.</p></div>
```

~~~python
# Taken from the supplied lesson.
def _bands(objs, key):
    out = []
    if not isinstance(objs, list):
        return out
    for b in objs:
        if not isinstance(b, dict):
            continue
        thr = b.get(key, b.get("margin",
                    b.get("threshold" if key == "angle" else "distance")))
        lvl = b.get("level", b.get("score",
                    b.get("point", b.get("points"))))
        try:
            out.append((float(thr), int(lvl)))
        except (TypeError, ValueError):
            continue
    out.sort(key=lambda t: t[0])
    return out
~~~

Read the steps in execution order: ensure list, skip non-dictionary rows, choose aliases, convert types, skip caught bad rows, then sort by threshold. Example: [{"margin":"0.20","score":"2"},{"radius":0.10,"level":3},{"distance":0.30,"points":1}] becomes [(0.10,3),(0.20,2),(0.30,1)]. The unsorted input is acceptable to this excerpt.

```{raw} html
<div class="hb-card"><div class="hb-title">The supplied _bands function</div><div class="m12-steps"><div class="m12-step"><b class="blue">List?</b><br><span class="hb-caption">Nonlist → []</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Object?</b><br><span class="hb-caption">Skip other rows</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Aliases</b><br><span class="hb-caption">Choose fields</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Convert</b><br><span class="hb-caption">float, int</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Sort</b><br><span class="hb-caption">Ascending t</span></div></div><p class="hb-caption">TypeError/ValueError caught; not complete schema validation.</p></div>
```

```{raw} html
<div class="hb-card"><div class="hb-title">Sort numeric thresholds before classifying</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">Unsorted input</span><p>(0.20, Lv2)<br>(0.10, Lv3)<br>(0.30, Lv1)</p></div><div class="hb-panel"><span class="hb-badge green">Ascending thresholds</span><p>(0.10, Lv3)<br>(0.20, Lv2)<br>(0.30, Lv1)</p></div></div><p class="hb-caption">For x = 0.15 m, first threshold ≥ x is 0.20 → Lv2.</p></div>
```

### What defensive parsing does not guarantee

The try/except catches TypeError and ValueError in conversion but not all invalid input. float("nan") and float("inf") are accepted by Python. int(float("inf")) raises OverflowError, not covered by the displayed exception tuple. int(2.9) truncates to 2; int(True) is 1. Negative thresholds, duplicate thresholds, reversed grade order and partial valid lists are not expressly rejected. Parsing a malformed record may leave a valid-looking but wrong rubric, which can be worse than an explicit error.

```{raw} html
<div class="hb-card"><div class="hb-title">Conversion success does not guarantee a valid rubric</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge red">Nonfinite</span><p>float(&quot;nan&quot;) accepted<br>float(&quot;inf&quot;) accepted<br>int(inf) can raise</p></div><div class="hb-panel"><span class="hb-badge orange">Coercion</span><p>int(2.9) → 2<br>int(True) → 1<br>Negative values</p></div><div class="hb-panel"><span class="hb-badge blue">Structure</span><p>Duplicate thresholds<br>Conflicting aliases<br>Missing band</p></div></div><p class="hb-caption">Validate finiteness, integral level, and actual schema.</p></div>
```

A hardened parser uses the official metric alias set and explicit policy:

1. Validate list and object shape, accepted aliases and finite numeric values (reject bool).
2. If multiple aliases are present, require equivalent valid values, or report a conflict.
3. Sort ascending, reject duplicates or nonmonotone grading, validate legal levels and completeness against the actual known schema.
4. Report invalid definitions clearly; do not crash the mission loop, skip required scoring, or guess a threshold. A controlled failure/retrieval/retry or separately authorized fallback is different from pretending a checkpoint passed.

```{raw} html
<div class="hb-card"><div class="hb-title">A safer teaching validation policy</div><div class="m12-steps"><div class="m12-step"><b class="blue">Shape</b><br><span class="hb-caption">List of objects</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Aliases</b><br><span class="hb-caption">Check conflict</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Types</b><br><span class="hb-caption">Finite / legal</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Order</b><br><span class="hb-caption">Unique / monotone</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Outcome</b><br><span class="hb-caption">Valid or error</span></div></div><p class="hb-caption">Teaching contract requires Lv3/2/1; official schema may differ.</p></div>
```

The independent offline strict parser in this package accepts the exact metric-specific aliases above and requires three distinct positive bands for levels 3,2,1 as an **explicit teaching contract**. The official API may allow other valid structures; do not deploy this teaching validator unchanged until checking the schema.

```{raw} html
<iframe class="m41-frame" title="Editable rubric parser: compare source-like and strict behavior" src="../_static/interactive/module-4.1/parser-lab.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Four aliases in a lab versus the actual parser

A general helper can be written:

~~~python
def safe_get(d, keys, default=None):
    if not isinstance(d, dict):
        return default
    for key in keys:
        if key in d:
            return d[key]
    return default
~~~

With keys=["radius","margin","threshold","distance"], a generic teaching helper does return .30 for {"threshold":.30,"points":1}. But this is deliberately broader than _bands(...,"radius") in the supplied source. To simulate the source accurately, pass only the three metric-specific threshold aliases. safe_get alone does not validate values.

## 12. CheckpointSpec — from JSON into a usable object

The original excerpt begins:

~~~python
class CheckpointSpec(object):
    def __init__(self, cp):
        self.id = int(cp.get("checkpoint_id",
                      cp.get("checkpointid", cp.get("id"))))
        self.position = [float(c) for c in cp["position"]]
        mp = cp.get("marker_pose", {})
        self.marker_position = [float(c) for c in
                                mp.get("position", [0.0, 0.0, 0.0])]
        att = cp.get("attitude") or {}
        q = att.get("quaternion")
        self.target_q = g.q_normalize([float(c) for c in q]) if q else None

        self.distance_bands = (_bands(cp.get("score_bands"), "radius")
                               or list(DEFAULT_DISTANCE_BANDS))
        self.centering_bands = _bands(att.get("centering_bands"), "angle")
        self.roll_bands = _bands(att.get("roll_bands"), "angle")
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">CheckpointSpec normalizes fields into a model</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Geometry</span><p>id via aliases<br>position → c<br>marker_position → m<br>target_q → reference</p></div><div class="hb-panel"><span class="hb-badge green">Scoring rubric</span><p>distance_bands<br>centering_bands<br>roll_bands<br>Keep metric ownership explicit</p></div></div><p class="hb-caption">Normalize quaternion and types only after validating dimensions and units.</p></div>
```

- id: accepts checkpoint_id, checkpointid or id; invalid/missing conversion can still raise.
- position: required; the excerpt does not validate exactly three finite coordinates.
- marker_position: defaults to the world origin if absent. For an attitude-scored checkpoint this could produce a meaningless or wrong line of sight.
- target_q: absent quaternion becomes None; normalize a supplied quaternion, but check length, finite values and nonzero norm before doing this.
- distance_bands: empty parse result falls back to DEFAULT_DISTANCE_BANDS.
- centering_bands / roll_bands: the displayed excerpt does **not** apply DEFAULT_ANGLE_BANDS even though that constant exists in the lesson. Empty lists remain empty.

```{raw} html
<div class="hb-card"><div class="hb-title">The source uses different fallback behavior by metric</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Distance</span><p>Empty parse list<br>→ DEFAULT_DISTANCE_BANDS<br>Default explicitly applied</p></div><div class="hb-panel"><span class="hb-badge orange">Centering / roll</span><p>Empty parse list stays empty<br>DEFAULT_ANGLE_BANDS declared<br>But not used here</p></div></div><p class="hb-caption">Missing required angular bands must not silently improve an official score.</p></div>
```

Distinguish an absent optional field from an invalid field that is required. In production, a default is appropriate only when the official schema/rules authorize it. Verify unique IDs, units, frame, data provenance, required metrics and course version before flight. Do not rely on aliases to fix upstream data silently.

## 13. evaluate — the actual grade aggregation shown in the source

Verbatim `classify()` and `evaluate()` from `users/catkin_ws/src/krpc_user/scripts/scorer.py`:

~~~python
def classify(value, bands):
    """Same rule as judge.py: first band whose threshold >= value."""
    for thr, lvl in bands:
        if value <= thr:
            return lvl
    return 0


def evaluate(position, q, spec, attitude_scored=True):
    """Predict the judge's verdict for the robot at (position, q).

    Returns a dict: distance, centering_deg, roll_deg, the three levels and
    `level` (0 = fail). `attitude_scored=False` mimics SIM_MODE=beginners.
    """
    d = g.distance(position, spec.position)
    d_lvl = classify(d, spec.distance_bands)
    out = {"distance": d, "distance_level": d_lvl,
           "centering_deg": None, "centering_level": None,
           "roll_deg": None, "roll_level": None}
    levels = [d_lvl]
    if attitude_scored and spec.target_q is not None and (spec.centering_bands or spec.roll_bands):
        view = g.v_unit(g.v_sub(spec.marker_position, position))
        cen = g.angle_between_deg(g.forward(q), view)
        roll = abs(g.wrap_deg(g.q_twist_deg(q, view) - g.q_twist_deg(spec.target_q, view)))
        out["centering_deg"], out["roll_deg"] = cen, roll
        if spec.centering_bands:
            out["centering_level"] = classify(cen, spec.centering_bands)
            levels.append(out["centering_level"])
        if spec.roll_bands:
            out["roll_level"] = classify(roll, spec.roll_bands)
            levels.append(out["roll_level"])
    out["level"] = 0 if any(l == 0 for l in levels) else min(levels)
    return out
~~~

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/evaluate-flow.svg" alt="Evaluate a checkpoint with participating metrics" loading="lazy"></figure>
```

The excerpt always includes distance, conditionally computes angular metrics when attitude_scored and target_q are present, and adds each angular level only when its bands are nonempty. This is why missing target or bands can yield an optimistically high **local** grade even when a real judge requires attitude.

```{raw} html
<div class="hb-card"><div class="hb-title">Missing data can falsely raise a local grade</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">All required bands</span><p>Distance Lv3<br>Centering Lv2<br>Roll Lv3 → Final Lv2</p></div><div class="hb-panel"><span class="hb-badge red">Centering omitted</span><p>Distance Lv3<br>No centering grade added<br>Roll Lv3 → Final Lv3</p></div></div><p class="hb-caption">Illustration of source conditional aggregation, not an authorized bypass.</p></div>
```

The flag can support distance-only modes in a local model. The source states attitude scoring is enabled in the actual competition context, but verify the actual course/rules/version rather than assuming this universally. A local mirror-scorer is a decision aid: it does not replace the judge or enforce its hold, validity or score-clock behavior.

### 13.1 Technical code — ROS course loader and geometry helpers

In `users/catkin_ws/src/krpc_user/scripts/user_template.py`, `__load_course()` calls the `/mission/get_checkpoints` service, parses the JSON payload into `CheckpointSpec` objects, and separates the `goalpoint_id` checkpoint from regular stops:

~~~python
def __load_course(self):
    res = self.__call_service('/mission/get_checkpoints', self.__checkpoints)
    if res is None or not res.success:
        rospy.logerr('no checkpoints')
        return None
    rospy.loginfo('course json: %s', res.message)
    data = json.loads(res.message)
    cps = data.get('checkpoints', data.get('Checkpoints', []))
    specs = [scorer.CheckpointSpec(cp) for cp in cps]
    goal_id = data.get('goalpoint_id')
    goal = [s for s in specs if s.id == goal_id]
    if not goal:
        rospy.logerr('goal %s not among checkpoints', goal_id)
        return None
    stops = [s for s in specs if s.id != goal_id]
    rospy.loginfo('course: %d checkpoints + goal %d', len(stops), goal_id)
    return stops, goal[0]
~~~

And the pure-Python helpers that `scorer.evaluate()` calls live in `users/catkin_ws/src/krpc_user/scripts/geometry.py`:

~~~python
def angle_between_deg(a, b):
    """Angle between two vectors, in degrees (0..180)."""
    ua, ub = v_unit(a), v_unit(b)
    d = max(-1.0, min(1.0, v_dot(ua, ub)))
    return math.degrees(math.acos(d))

def q_twist_deg(q, axis):
    """Signed twist of q about a unit axis, in degrees (Module 5.8).

    Same formula as the simulator's judge.
    """
    x, y, z, w = q_normalize(q)
    if w < 0.0:
        x, y, z, w = -x, -y, -z, -w
    return math.degrees(2.0 * math.atan2(x * axis[0] + y * axis[1] + z * axis[2], w))

def wrap_deg(a):
    """Wrap an angle into [-180, 180)."""
    return (a + 180.0) % 360.0 - 180.0

def forward(q):
    """World direction the robot's front (body +x) points to."""
    return q_rotate(q, BODY_X)

def aim_from_here(position, marker_position, target_q):
    """Attitude that points body +x at the marker from `position` while
    keeping the target's twist about the line of sight."""
    view = v_unit(v_sub(marker_position, position))
    swing = q_shortest_arc(forward(target_q), view)
    q = q_normalize(q_mul(swing, target_q))
    delta = wrap_deg(q_twist_deg(q, view) - q_twist_deg(target_q, view))
    fix = q_from_axis_angle(view, -math.radians(delta))
    return q_normalize(q_mul(fix, q))
~~~

**Worked dictionary trace (example inputs with default bands `0.1/0.2/0.3 m` and `10/20/30°`):**
- Distance `d = 0.062 m` → `distance_level = 3` (`0.062 <= 0.1`)
- Centering `cen = 11.4°` → `centering_level = 2` (`10.0 < 11.4 <= 20.0`)
- Roll `roll = 1.8°` → `roll_level = 3` (`1.8 <= 10.0`)
- Aggregation → `levels = [3, 2, 3]`, returned dict has `"level": 2` (weakest link wins).

## 14. Case study — controller success is not judge success

Source report: early v1.0/v1.1 used JAXA stock controller in ctl_only. The team sent MOVE_TO_ABSOLUTE_TARGET and initially reported when the action returned TERMINATE_SUCCESS. The source gives controller tolerances of 0.10 m and 0.5 rad (28.648°) over 3 s. These are source-reported action criteria, not independently validated here, and may refer to a total orientation error rather than the separate centering and roll measurements.

```{raw} html
<div class="hb-card"><div class="hb-title">Action result and judge grade answer different questions</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Movement controller</span><p>Did the action settle?<br>Reported: 0.10 m / 0.5 rad<br>Reported hold 3 s</p></div><div class="hb-panel"><span class="hb-badge green">Checkpoint judge</span><p>Distance, centering, roll<br>Per-checkpoint grade bands<br>Required evaluation hold</p></div></div><p class="hb-caption">Source-reported controller values; orientation metrics may differ.</p></div>
```

The judge's illustrative Lv3 angular bands are 10°. Converting:

$$
0.5\ \mathrm{rad}\times180/\pi=28.6479^\circ,\qquad
10^\circ\times\pi/180=0.174533\ \mathrm{rad}.
$$

So the controller's reported angular tolerance is about 2.865 times the illustrative individual Lv3 threshold. They do not necessarily measure the same angle.

```{raw} html
<div class="hb-card"><div class="hb-title">Reported controller angle versus illustrative Lv3 angle</div><div class="m12-barlabel"><span>Lv3 individual threshold</span><b>10.00°</b></div><div class="m12-track"><div style="background:#16a34a;width:33.33%"></div></div><div class="m12-barlabel"><span>Controller tolerance (0.5 rad)</span><b>28.65°</b></div><div class="m12-track"><div style="background:#d97706;width:95.49%"></div></div><p class="hb-caption">0.5 rad = 28.648°; magnitude comparison, not proof of identical metric.</p></div>
```

```{raw} html
<iframe class="m41-frame" title="Controller tolerance versus individual judge angle metric" src="../_static/interactive/module-4.1/success-calculator.html" height="950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### What happened in E5 CP5?

The supplied lesson reports success at 0.08 m distance, about 22° attitude error, and a judge result Lv2. Under the **default bands** in this lesson, if 22° were one of the individual centering or roll errors, it would classify as Lv1, not Lv2. The report may instead describe total quaternion attitude error, a specific course with different bands, or a different sampled estimate. We cannot resolve which without the E5 course payload, pose/metric traces, timestamps and actual judge record.

```{raw} html
<div class="hb-card"><div class="hb-title">E5 CP5: reported result and unresolved detail</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Source-reported</span><p>Move SUCCESS<br>Distance 0.08 m<br>Attitude error ~22°<br>Judge: Lv2</p></div><div class="hb-panel"><span class="hb-badge orange">Needs verification</span><p>22° as individual metric<br>Default bands → Lv1<br>Total angle may differ<br>Read actual payload + logs</p></div></div><p class="hb-caption">Establishes a mismatch of contracts, not the exact metric or root cause.</p></div>
```

This discrepancy does not weaken the lesson: action success and checkpoint grading use different acceptance criteria. It simply means the precise grade cannot be reverse-engineered from one total-attitude number.

### The improved workflow

After the controller reports success, check the current scored geometry independently; if the verified goal grade is insufficient, correct aiming/position within allowed time and authority, wait until the required stability/hold conditions are satisfied, and report using the documented protocol. Respect all required conditions before and after reporting, even if the action returns early.

```{raw} html
<div class="hb-card"><div class="hb-title">A movement result is only the beginning of verification</div><div class="m12-steps"><div class="m12-step"><b class="blue">Move result</b><br><span class="hb-caption">SUCCESS</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Evaluate</b><br><span class="hb-caption">Current nav</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Correct</b><br><span class="hb-caption">If grade low</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Stabilize</b><br><span class="hb-caption">Required hold</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Report</b><br><span class="hb-caption">Verified</span></div></div><p class="hb-caption">Use actual rule and safety criteria; no timer or action-result shortcut.</p></div>
```

The supplied account mentions a roughly five-second gap between move success and report in the JAXA path. Treat that as an observed/implemented timing description, not a universal mandated wait, proof of saved points, or a safe replacement for measured hold verification. The next module formalizes the hold condition.

## 15. Labs — apply the lesson yourself

Run the standalone Python teaching implementation from the extracted ZIP root (no ROS or external modules):

~~~bash
python tools/checkpoint_labs.py
~~~

It verifies mathematical examples, strict band parsing, quaternion sign invariance, wrap and grade behavior using independent code. Source excerpt behavior is also modeled for comparison, not claimed to be production code.

### Lab A — Weakest link

With defaults, evaluate the three source scenarios: (0.05 m,15°,5°), (0.25 m,5°,5°), and (0.08 m,8°,35°). Predict individual and final grades before revealing. Add an exact-boundary case.

```{raw} html
<iframe class="m41-frame" title="Lab A — Weakest link" src="../_static/interactive/module-4.1/lab-a.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — Defensive parsing

Use the helper with radius/level, margin/score, threshold/points, and garbage. Compare broad helper output, displayed source _bands radius behavior, and the strict teaching validator's response. Test null preferred alias, conflicting aliases, wrong type, nonfinite value and duplicate thresholds. Explain why invalid does not mean optional.

```{raw} html
<iframe class="m41-frame" title="Lab B — Parser contracts" src="../_static/interactive/module-4.1/lab-b.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — Twist wrap

Calculate wrap_deg(350), wrap_deg(−190), and actual 359° vs target 1°. Try q and −q. Explain twist singularity and why wrapping must happen before taking the absolute value.

```{raw} html
<iframe class="m41-frame" title="Lab C — Wrap angles and quaternion signs" src="../_static/interactive/module-4.1/lab-c.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Extension — inspect real course

When your authorized repository/course JSON is available, inspect user_template.py::__load_course and scorer.py, verify metric-specific aliases, units, quaternion convention, band completeness and actual default policy. Compute manual expected metrics/levels for an observed pose and compare the production scorer and actual logged judge output on the same frame/timestamp. Do not call the judge or report fictitious checkpoints during a lesson.

## 16. Checkpoint quiz

```{raw} html
<iframe class="m41-frame" title="Checkpoint — answer before revealing" src="../_static/interactive/module-4.1/checkpoint-quiz.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 17. Running glossary

| Term | Plain meaning |
|---|---|
| Checkpoint | Desired hover centre, marker, orientation and grading definition |
| Marker / fiducial | Visual reference target, distinct from the hover centre |
| Band | Threshold and associated grade level |
| Weakest link | Minimum of participating metric grades |
| Centering | Angle between forward camera vector and marker line of sight |
| Roll / twist | Rotation component about sight axis, defined here by projected twists |
| Wrap | Map a cyclic angle to [−180°,180°) |
| Defensive parsing | Validate alternate field names and reject/handle malformed data explicitly |
| Mirror scorer | Local estimated grade, not the official judge |
| Action success | Result of a movement contract, not proof of a checkpoint's score |

## 18. Next — Module 1.6: the mirror judge and the hold

Distance, centering and roll define the grade at an instant. The next question is whether the robot maintains them through the required evaluation period. The source teaser mentions STILL_S, SAFE_DIST_M and a one-second hold window. Verify the actual clock, sampling, judge checks and official rules.

```{raw} html
<figure class="m41-figure"><img src="../_static/images/module-4.1/next-hold.svg" alt="A delayed position estimate consumes remaining margin" loading="lazy"></figure>
```

You report an estimated distance of 0.09 m. The data is 0.1 s old, and the robot is drifting directly away at 0.02 m/s. Assuming constant velocity and no other errors, it may now be at 0.092 m (2 mm farther), still inside a 0.10 m radius. It has only 8 mm remaining and would cross the boundary 0.4 s from now at the same outward rate. This is why instant Lv3 is not equivalent to defensibly stable Lv3. If velocity direction differs, error evolution differs. Bring that arithmetic to Module 1.6.

---

**Evidence and reproducibility:** Historical details and code excerpts are attributed to the supplied Module 4.1 notes. Photos are real local JPEGs with source and license attribution, while the vector illustrations and interactive calculators are independent educational schematics. The actual production scorer, API version and judge logs were not supplied and have not been independently verified.
