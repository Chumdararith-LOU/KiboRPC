# Module 5.3 — Station Geometry and Contact Physics

**Lesson 16 · Master track · Approximately 2 hours · Part 5 — Simulation**

A disturbance does not have to be enormous to cause a collision. If the robot's shell is already just four millimetres from a surface, even a small remaining downward acceleration can be enough. And an apparently gentle touch can make the robot spin because the friction acts away from its centre.

Today we will open the geometry subsystem that the physics twin used in Module 5.2: station.py, its mesh transform, the distance grid, cached wall planes, and the contact response. We will also examine the source-reported W10 incident, including two conflicting clearance numbers in the project documents.

**Prerequisites:** Modules 2.2–2.3 (frames and cross products), 2.6 (dynamics and impulse), 3.4 (web disturbances), and 3.5 (our physics twin).

**Learning outcomes**

- Understand the difference between centre-to-surface distance and skin-to-wall clearance.
- Derive the composite mesh-to-station transform, including scale and translation.
- Prove a conditional conservative screening bound for a nearest-node distance grid.
- Calculate friction, angular impulse, slip and braking time from first principles.
- Read the supplied station.py and _contact excerpts and identify hardening opportunities.
- Design a real-geometry test to resolve the reported clearance discrepancy.

The original lesson is preserved in reference/original-module-3.6.txt. The actual DAE, production files, course JSON, distance-grid cache and raw logs were not supplied. We will refer to their contents as described in the source and keep measured claims separate from teaching calculations.

## 1. Three questions the robot must ask about a wall

A floating robot navigates inside a complicated module, not an empty rectangular room. Real station racks, panels and equipment have edges and corners.

```{raw} html
<figure class="m36-figure m36-photo"><img src="../_static/images/module-3.6/photos/hoshide-racks.jpg" alt="JAXA astronaut Akihiko Hoshide working between equipment racks in Kibo during Expedition 65, August 2021." loading="lazy"><figcaption>JAXA astronaut Akihiko Hoshide working between equipment racks in Kibo during Expedition 65, August 2021. Photo: <a href="https://commons.wikimedia.org/wiki/File:ISS-65_Hoshide_pokes_his_head_out.jpg">NASA / Megan McArthur, ISS065-E-216078</a> · Public domain (NASA); resized preview.</figcaption></figure>
```

The geometry subsystem answers three closely related questions:

| Question | Answer | Why do we need it? |
|---|---|---|
| How far is my centre from the nearest surface? | Distance d, metres | Decide whether detailed geometry is needed |
| Which way is away from that surface? | A unit vector n | Project out and split velocity |
| Does my shell touch? | Compare d with radius r | Trigger a contact response |

```{raw} html
<div class="hb-card"><div class="hb-title">Three questions about the nearest surface</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Distance d</span><p>Centre to surface<br>Scalar in metres</p></div><div class="hb-panel"><span class="hb-badge green">Normal n</span><p>Unit vector away<br>Needed for impulse</p></div><div class="hb-panel"><span class="hb-badge orange">Skin gap d − r</span><p>Sphere r = 0.1 m<br>Negative → overlap</p></div></div><p class="hb-caption">Assumes an outside-side nearest surface.</p></div>
```

The twin approximates Int-Ball2 as a sphere of radius 0.100 m. Treating the robot as a point would allow its shell to intersect a wall even when its centre remains outside.

$$
c=d-r,\qquad r=0.100\ \mathrm m.
$$

Here c is signed **skin gap** under the assumed outside-surface interpretation. If the centre is 0.104 m from the deck, skin gap = 0.004 m = 4 mm. If centre distance = 0.210 m, skin gap = 0.110 m = 11 cm. A negative skin gap denotes overlap in this sphere model (assuming a valid outside-side nearest surface). At exactly zero the model is tangent; the source's penetration response requires depth greater than zero.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/clearance.svg" alt="Centre distance is not the skin gap" loading="lazy"></figure>
```

```{raw} html
<iframe class="m36-frame" title="Centre distance versus skin gap" src="../_static/interactive/module-3.6/clearance-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Analogy — a car's parking sensor

```{raw} html
<figure class="m36-figure m36-photo"><img src="../_static/images/module-3.6/photos/parking-sensor.jpg" alt="Real circular car parking sensors on a Renault Laguna rear bumper. Terrestrial analogy, not Int-Ball2 hardware." loading="lazy"><figcaption>Real circular car parking sensors on a Renault Laguna rear bumper. Terrestrial analogy, not Int-Ball2 hardware. Photo: <a href="https://commons.wikimedia.org/wiki/File:Parking_sensor-Renault_Laguna.jpg">Szkodnik 0526</a> · Released into the public domain by the author; resized preview.</figcaption></figure>
```

While reversing, a sensor warns you that something is nearby. You don't need a survey-grade measurement when the car is far from the wall. When the beep becomes urgent, you pay closer attention. The twin uses a coarse map to decide whether it needs a precise mesh query. It then reuses a local wall-plane approximation over short movements.

```{raw} html
<div class="hb-card"><div class="hb-title">Screen first, investigate only when necessary</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge green">Far away</span><p>Coarse grid<br>Skip exact query</p></div><div class="hb-panel"><span class="hb-badge orange">Getting close</span><p>Exact mesh query<br>Cache anchor</p></div><div class="hb-panel"><span class="hb-badge blue">Small move</span><p>Plane estimate<br>Refresh after 4 mm</p></div></div><p class="hb-caption">Grid screen carries a conditional mathematical bound.</p></div>
```

Unlike a physical parking sensor, the coarse distance field is precomputed from a geometry file. Its conditional error bound is mathematical, not a sensor specification.

## 2. Triangle meshes: building a geometric map

A triangle mesh represents the surface as vertices and triangle faces. A mesh is neither a point cloud nor automatically a filled solid. A nearest-point query asks which point on **any triangle** is closest, including face interiors and edges, not merely which vertex is nearest.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/mesh-surface.svg" alt="A mesh describes surfaces with triangle faces" loading="lazy"></figure>
```

A dense mesh might have a large number of triangles. A spatial query structure allows us to search efficiently, but thousands of repeated exact queries are still costly. The source mentions trimesh.proximity.ProximityQuery and on_surface.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/mesh-query.svg" alt="Closest point is not necessarily the closest vertex" loading="lazy"></figure>
```

The actual jpm.dae is the collision model referred to by the supplied lesson, distinct from the two real photos of Kibo shown above. Our mesh drawings are schematic, not a reconstruction of the real Kibo map.

## 3. Why the mesh and station frames must agree

Two maps of a city may use different origins, different directions for north, and different scales. Your position on the first map cannot be copied directly onto the second.

The source states that the team used corresponding AR-marker positions in the DAE and course JSON / cheat sheet to obtain the frame conversion. The marker coordinates exist in both frames. A transform should take each known mesh marker to the corresponding course coordinates.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/marker-fit.svg" alt="Fit a common set of markers in two coordinate frames" loading="lazy"></figure>
```

At least three non-collinear matched points determine a proper rigid transform in ideal noise-free 3D geometry (with known scale and consistent units); more points distributed through the region are preferable. With an unknown uniform positive scale, estimate a similarity transform. With noisy data, minimize the sum of squared residuals. Use known marker correspondences, not nearest arbitrary points.

$$
p_i\approx sRv_i+t,
\qquad \min_{R,t,s}\sum_i\|p_i-sRv_i-t\|^2,\quad R^TR=I,\ \det R=+1.
$$

The supplied report describes recognizing the signed-axis permutation and fitting the translation (least squares over all markers). If R and s are fixed, the least-squares translation is simply the mean residual:

$$
t=\bar p-sR\bar v.
$$

Suppose the scaled and rotated positions of three invented markers predict x coordinates 1, 2, 3 m and the corresponding observed x coordinates are 0.91, 1.89, 2.90 m. Their residuals are −0.09, −0.11, −0.10 m; optimal x offset = −0.10 m. Residuals after fitting are +0.01, −0.01, 0 m.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/fit-residuals.svg" alt="Fit translation using the average residual" loading="lazy"></figure>
```

For a general fit use a proper-rotation method (e.g. SVD with a determinant correction), verify scale, and reserve independently matched markers for validation. A low fit residual alone does not prove the mesh aligns everywhere. Check landmarks, dock (source says [0.2,0,0]), flight volume, symmetry ambiguity, normal directions and measurements. The report says the residuals are centimetre-scale; raw marker pairs and residuals are unavailable for independent checking here.

## 4. The exact transformation, step by step

Use a raw mesh vertex v. The source first scales it by s=1.0858, then applies the model-frame pose:

$$
D=\operatorname{diag}(-1,1,-1),\quad
t_u=(10.9358938,-2.3364698,4.8505872).
$$

$$
u=D(sv)+t_u.
$$

Then convert u to the project station frame:

$$
M=\begin{bmatrix}0&-1&0\\-1&0&0\\0&0&-1\end{bmatrix},\quad
t_o=(-3.47656,10.935894,5.643621).
$$

$$
p=M u+t_o.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Mesh to station coordinate chain</div><div class="m12-steps"><div class="m12-step"><b class="blue">Vertex</b><br><span class="hb-caption">mesh</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Scale</b><br><span class="hb-caption">1.0858</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Pose</b><br><span class="hb-caption">D+t_u</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Frame</b><br><span class="hb-caption">M+t_o</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Station</b><br><span class="hb-caption">iss_body</span></div></div><p class="hb-caption">Order matters when combining scale, rotation and translation.</p></div>
```

Notice that scale applies to raw geometry before the model pose. For a raw 2 m separation, scaled separation = 2.1716 m, an increase of 8.58%. Scale cannot be ignored: the distance field would use the wrong geometry.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/scale-example.svg" alt="8.58% scale enlargement of a 2 m separation" loading="lazy"></figure>
```

Both D and M are proper rotations, each with determinant +1. D is a 180° rotation about Y. M is a 180° rotation about the direction $(1,-1,0)/\sqrt2$. M negates z and swaps/negates x and y; the swap and three sign flips produce a positive determinant. A rotation can reverse the direction of two axes without mirroring the coordinate system.

```{raw} html
<div class="hb-card"><div class="hb-title">Determinant distinguishes rotation from reflection</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">D = diag(−1, 1, −1)</span><p>Two axis flips<br>det D = +1 (180° about Y)</p></div><div class="hb-panel"><span class="hb-badge green">M: swap + negate</span><p>Swap X/Y; negate all<br>det M = +1 (180° about 1,−1,0)</p></div></div><p class="hb-caption">Product is a proper rotation; positive scale preserves orientation.</p></div>
```

### Combine the two stages

Substitute u into p:

$$
p=sMDv+Mt_u+t_o.
$$

$$
MD=\begin{bmatrix}0&-1&0\\1&0&0\\0&0&1\end{bmatrix}=R_z(+90^\circ).
$$

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/rotation-90.svg" alt="Combined Rz(+90°) maps X to Y and Y to −X" loading="lazy"></figure>
```

Using all supplied digits, not the rounded intermediate values:

$$
Mt_u+t_o=(-1.1400902,\ 0.0000002,\ 0.7930338)\ \mathrm m.
$$

Hence the exact composited expression for the provided constants is

$$
\boxed{p=1.0858R_z(90^\circ)v+(-1.1400902,0.0000002,0.7930338)}.
$$

A convenient rounded teaching version is $1.0858R_z(90^\circ)v+(-1.14009,0,0.79303)$. The y translation is 0.2 μm because the two quoted y-related translations nearly cancel. This strongly suggests common pose constants; it is not proof of alignment, calibration precision or accuracy at the micrometre scale.

### Example: transform (1, 2, 0.5)

1. Scale: (1.0858, 2.1716, 0.5429).
2. Apply D: (−1.0858, 2.1716, −0.5429).
3. Add t_u: (9.8500938, −0.1648698, 4.3076872).
4. Apply M and add t_o: (−3.3116902, 1.0858002, 1.3359338).

Or simply rotate (+X maps to +Y; +Y maps to −X) then translate: the same numbers.

```{raw} html
<div class="hb-card"><div class="hb-title">Worked vertex: (1, 2, 0.5)</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Scale &amp; apply D</span><p>(−1.0858, 2.1716, −0.5429)</p></div><div class="hb-panel"><span class="hb-badge orange">Model translation</span><p>(9.8501, −0.1649, 4.3077)</p></div><div class="hb-panel"><span class="hb-badge blue">Composite R + scale</span><p>(−2.1716, 1.0858, 0.5429)</p></div><div class="hb-panel"><span class="hb-badge green">Station point</span><p>(−3.3117, 1.0858, 1.3359)</p></div></div><p class="hb-caption">Both routes agree to rounding.</p></div>
```

```{raw} html
<iframe class="m36-frame" title="Original transform versus composed transform" src="../_static/interactive/module-3.6/transform-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The same M appears in the project gravity mapping (Module 5.1). It corroborates the axis convention, but a shared assumption can also be shared error. For direction vectors omit translation, use appropriate scale for displacements, and for unit surface normals rotate and normalize (uniform positive scale preserves shape). Do not translate a normal vector as if it were a point.

```{raw} html
<div class="hb-card"><div class="hb-title">A point and a normal need different transforms</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Point p</span><p>Scale displacement<br>Rotate<br>Add translation</p></div><div class="hb-panel"><span class="hb-badge green">Unit normal n</span><p>Rotate normal<br>Normalize<br>No translation</p></div></div><p class="hb-caption">Positive uniform scale; nonuniform needs inverse-transpose.</p></div>
```

## 5. The distance field: a lookup table for empty space

Imagine placing a three-dimensional ruler grid in the module. At each grid node we store the distance from that node to the closest mesh surface. To screen a new position p, round to the nearest node and read the stored scalar.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/distance-field.svg" alt="A distance field stores numbers at spatial nodes" loading="lazy"></figure>
```

The grid uses x from −0.4 to 7.8 m, y from −1.3 to 1.3 m, and z from −0.6 to 2.2 m, with 0.04 m spacing (source-reported). Include endpoints. For an axis of length L and aligned step s, node count is L/s+1.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/grid-box.svg" alt="Station distance grid coverage (schematic)" loading="lazy"></figure>
```

| Axis | Length | Intervals | Nodes |
|---|---:|---:|---:|
| x | 8.2 m | 205 | 206 |
| y | 2.6 m | 65 | 66 |
| z | 2.8 m | 70 | 71 |

Total = 206 × 66 × 71 = 965,316 nodes. Float32 values alone need 3,861,264 bytes = 3.861 MB (decimal) = 3.682 MiB (binary). The source's rounded "3.7 MB" is approximately 3.7 MiB; distinguish raw size from the compressed NPZ. Batch size 20,000 gives ceil(965316/20000)=49 batches, last batch 5,316 points. The query point array and machinery may consume much more temporary memory.

```{raw} html
<div class="hb-card"><div class="hb-title">From axis lengths to cache size</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Node counts</span><p>206 × 66 × 71<br>965,316 samples</p></div><div class="hb-panel"><span class="hb-badge orange">Float32 bytes</span><p>3,861,264 B<br>3.682 MiB</p></div><div class="hb-panel"><span class="hb-badge green">Query batches</span><p>20,000 / batch<br>49 batches total</p></div></div><p class="hb-caption">Raw array size only.</p></div>
```

```{raw} html
<iframe class="m36-frame" title="Distance-grid memory and batching" src="../_static/interactive/module-3.6/grid-budget.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 6. The mathematical guarantee behind the cheap gate

A true unsigned distance to a fixed nonempty mesh is **1-Lipschitz**:

$$
|d(p)-d(q)|\le\|p-q\|.
$$

Imagine walking 3 cm in any direction. Your distance to the nearest surface can increase or decrease by at most 3 cm. Why? Let c_q be the nearest surface point to q. It is also a possible candidate for p. By the triangle inequality,

$$
d(p)\le\|p-c_q\|\le\|p-q\|+d(q).
$$

Exchange p and q, combine inequalities, and we have the result. The nearest triangle may change; the unsigned-distance inequality still holds.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/lipschitz-proof.svg" alt="Distance change is bounded by how far you move" loading="lazy"></figure>
```

For a cubic nearest-node grid with cell side s, the worst query is at cell centre, half the 3D diagonal from each corner.

$$
h_{max}=\sqrt{(s/2)^2+(s/2)^2+(s/2)^2}
=\frac{s\sqrt3}{2}.
$$

At s=0.04 m, the nearest node is at most 0.034641 m (34.641 mm) away.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/cell-diagonal.svg" alt="Worst-case nearest-node distance in a 4 cm cube" loading="lazy"></figure>
```

If stored node distances are exact, nearest-node lookup has at most this absolute error. For bounded numerical/cache distance error ε, add ε to the bound. The lookup must be inside the valid grid and in the correct coordinate frame. A clipped out-of-range node may be arbitrarily far from p; the guarantee no longer applies.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/node-error.svg" alt="The node sample bounds the exact query distance" loading="lazy"></figure>
```

### Two different gates, one theorem

The simulator's _contact uses coarse(p)>0.18 to skip detailed collision work. The analyst's clearance() uses coarse(p)>0.22 to return approximate skin gap without a normal.

- If coarse ≥0.18, exact d ≥0.18−0.034641=0.145359 m. The radius is 0.1 m, leaving at least 45.359 mm conditional skin gap for that queried centre.
- If coarse ≥0.22, exact d ≥0.185359 m, skin gap ≥85.359 mm. Returning coarse−r is still an approximation; its error can be as large as the grid error.

```{raw} html
<div class="hb-card"><div class="hb-title">Two conservative gates, two different margins</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Contact gate: 180 mm</span><p>180 − 34.64 = 145.36 mm<br>Minus 100 mm radius<br>Min skin gap 45.36 mm</p></div><div class="hb-panel"><span class="hb-badge green">Clearance gate: 220 mm</span><p>220 − 34.64 = 185.36 mm<br>Minus 100 mm radius<br>Min skin gap 85.36 mm</p></div></div><p class="hb-caption">Valid in-grid exact samples on outside-side geometry.</p></div>
```

```{raw} html
<iframe class="m36-frame" title="Conditional conservative nearest-node gate" src="../_static/interactive/module-3.6/gate-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The contact screening gate cannot falsely skip a contact **at that query** under these assumptions. It does not certify clearance on the full trajectory, during 10 ms between checks, near an invalid cache, through a crossed surface, or outside grid coverage. If we require at least 20 mm skin gap, the threshold for a certified lower bound needs to include that amount as well.

## 7. Caching a wall plane: why 4 mm matters

When close to the wall, ask exact(p) for d_c and a direction n, and remember the query position p_c. For small movements we approximate the distance using

$$
d(p)\approx d_c+(p-p_c)\cdot n.
$$

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/plane-update.svg" alt="Cache a flat wall plane and update by dot product" loading="lazy"></figure>
```

Example: flat floor, upward normal n=(0,0,1). At query centre height 0.104 m, move 3 mm downward: δp=(0,0,−0.003). New predicted d=0.101 m, so skin gap 1 mm. Moving 3 mm parallel to the plane leaves d unchanged. If the face stays nearest and we stay on the same side, this plane update is exact.

```{raw} html
<iframe class="m36-frame" title="Cached plane distance and smooth sagitta" src="../_static/interactive/module-3.6/plane-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

For a smooth circular surface of radius R, a chord/tangent lateral offset δ has sagitta $delta^2/(2R)$ at small δ/R. For δ=4 mm and R=0.1 m, sagitta ≈0.00008 m = 0.08 mm. Exact circular sagitta $R-\sqrt{R^2-\delta^2}$ ≈0.080032 mm. This illustrates curvature scale, not a universal bound for the signed/unsigned distance-field linearization at every offset.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/curvature.svg" alt="A tangent approximation to a smooth circular patch" loading="lazy"></figure>
```

At a sharp mesh edge, corner, nonunique nearest point or changed surface, normals can change abruptly. The error need not be quadratic. A cache of the wrong face can overestimate clearance and miss contact.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/corner-cache.svg" alt="A small move near an edge can change the nearest face" loading="lazy"></figure>
```

At 0.25 m/s with a check every 10 ms, straight-line displacement = 2.5 mm per check. After the first check, cache remains within 4 mm; after the second, 5 mm from original anchor exceeds the threshold. Query again. The anchor is the last exact query, not the last approximate check.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/cache-timing.svg" alt="Refresh relative to the last exact query anchor" loading="lazy"></figure>
```

```{raw} html
<iframe class="m36-frame" title="Displacement since last exact query" src="../_static/interactive/module-3.6/cache-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 8. Extracting a normal and correcting penetration

The actual closest point c on the mesh and centre p define a direction from c toward p:

$$
n=\frac{p-c}{\|p-c\|}.
$$

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/normal-vector.svg" alt="The normal candidate points from surface to centre" loading="lazy"></figure>
```

This is an outward-to-centre direction for the chosen side. It is not guaranteed to be an outward normal of a solid. The source's unsigned nearest-point query assumes the robot approaches from known free space. If p lies exactly on c, normalization is undefined; the source falls back to +Z. That is a placeholder, not a guaranteed correct normal.

The twin then calculates penetration depth r−d. When positive, it translates the centre by depth*n. This projection is geometric, not a simulation of shell deformation.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/projection.svg" alt="Move the centre out of penetration" loading="lazy"></figure>
```

On an isolated flat-face contact and correct-side normal, projection restores d≈r. Near multiple surfaces, a wrong normal or an intersecting obstacle, a single correction may not resolve all contacts. If the centre crosses the mesh, the unsigned distance can increase on the wrong side, and the vector from surface to centre can point deeper into solid. A 2.5 mm step is small compared with radius 100 mm but cannot prove global nonpenetration; speed spikes, teleporting, thin surfaces, corners and cache errors matter.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/side-crossing.svg" alt="Unsigned distance cannot distinguish the two sides" loading="lazy"></figure>
```

Engineering principle: verify bounds and normals, fail closed on uncertain geometry, use substepping or swept tests / robust signed free-space classification where relevant. Do not treat the toy sphere projection as a physical safety certification.

## 9. Contact physics: why a touch can spin the robot

A billiard ball grazing a cushion is a useful analogy. The wall pushes the ball away from itself; friction acts along its surface. That tangential force has a lever arm to the centre and changes angular velocity. The source twin assumes a spherical shape, zero normal restitution and friction coefficient μ=0.5, not measured contact material properties.

### Step 1: normal impulse

Let $v_n=v\cdot n$. If vn is negative, the centre approaches the wall. For zero restitution, remove the inward component using a normal impulse magnitude

$$
J_n=-m v_n,\qquad v'=v-v_n n.
$$

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/normal-impulse.svg" alt="Inelastic normal response removes inward velocity" loading="lazy"></figure>
```

An impulse is measured in N·s. It changes momentum, not directly position. If already separating (vn≥0), the supplied response projects if necessary and skips the inward impulse. No sustained static-contact friction model is implied.

### Step 2: calculate slip at the contact point

The vector from centre to contact is $r_w=-rn$. Convert w from body frame into world with q. At the contact point,

$$
v_c=v+\omega_w\times r_w,\qquad v_t=v_c-n(v_c\cdot n).
$$

The slip speed is $v_{ts}=\|v_t\|$. It includes both translational and rotational velocities. A sphere may be spinning enough to roll without slipping even when its centre moves.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/slip-velocity.svg" alt="Slip combines translation and rim motion" loading="lazy"></figure>
```

If slip is zero, there is no tangential impulse in this simple impact model. Otherwise, let $\hat t=v_t/\|v_t\|$, and use $\mathbf J_t=-J\hat t$.

### Step 3: derive effective contact mass

Assume isotropic inertia I for sizing. Translation responds by $\Delta v=-J\hat t/m$. The off-centre impulse also changes angular velocity:

$$
\Delta\omega=I^{-1}(r_w\times\mathbf J_t)
=\frac{rJ}{I}\hat b,\qquad \hat b=n\times\hat t.
$$

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/angular-impulse.svg" alt="An off-centre impulse creates angular momentum" loading="lazy"></figure>
```

At the contact point, this angular change produces another tangential velocity change. Since $(\hat b\times n)\cdot\hat t=1$,

$$
\Delta v_c\cdot\hat t=-\frac{J}{m}-\frac{r^2J}{I}
=-J\left(\frac{1}{m}+\frac{r^2}{I}\right).
$$

Define $m_{eff}$ so $\Delta v_c\cdot\hat t=-J/m_{eff}$:

$$
\boxed{m_{eff}=\frac{1}{1/m+r^2/I}=\frac{m}{1+mr^2/I}.}
$$

At m=3.216 kg, r=0.1 m, mean I=0.013559333 kg·m², mr²/I≈2.372; effective mass≈0.954 kg = 29.7% of actual mass. About 70.3% of the change of contact-point speed per given impulse is rotational, under this scalar approximation. The robot has not lost mass, and that percentage is not a general energy allocation.

```{raw} html
<div class="hb-card"><div class="hb-title">Contact-point effective mass vs actual mass (kg)</div><div class="m12-barlabel"><span>Actual mass</span><b>3.216 kg</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><div class="m12-barlabel"><span>Effective mass</span><b>0.954 kg</b></div><div class="m12-track"><div style="background:#d97706;width:29.66%"></div></div><p class="hb-caption">Translation and spin both respond at the contact point.</p></div>
```

### Step 4: friction cap and the two regimes

Coulomb caps friction impulse at μJn. The slip-stopping impulse is meff*vts. Choose the smaller:

$$
J=\min(\mu J_n,m_{eff}v_{ts}).
$$

```{raw} html
<div class="hb-card"><div class="hb-title">The smaller of two impulse caps wins</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">Friction-limited</span><p>μJn &lt; m_eff × slip<br>Residual slip remains</p></div><div class="hb-panel"><span class="hb-badge green">Slip-stopping</span><p>μJn ≥ m_eff × slip<br>Zero modeled slip</p></div></div><p class="hb-caption">Scalar model; equal at boundary.</p></div>
```

For μ=0.5, friction-limited if

$$
\frac{|v_n|}{v_{ts}}<\frac{m_{eff}}{\mu m}\approx0.593.
$$

If below threshold, friction cannot remove all slip. Above threshold, sufficient friction removes modeled slip. At equality both caps agree. For μ=0 there is no friction impulse; if slip=0, no tangential impulse is required. The formula assumes inward normal speed as a nonnegative magnitude and isotropic sizing.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/regime-map.svg" alt="Contact regimes for μ = 0.5" loading="lazy"></figure>
```

The actual state update uses full mass m for translation and diagonal body inertia for rotation. Compute world angular impulse $dL_w=r_w\times\mathbf J_t$, then rotate into body $dL_b=R(q)^T dL_w$ and divide each component by its principal inertia. Mean-inertia sizing is approximate; anisotropic updates can yield nonzero residual tangential motion even in the nominal slip-stopping branch.

```{raw} html
<div class="hb-card"><div class="hb-title">Use world angular impulse, then rotate into body</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">World contact</span><p>ΔL_w = r_w × J_t<br>Translate by J_t / m</p></div><div class="hb-panel"><span class="hb-badge green">Body angular update</span><p>ΔL_b = R(q)ᵀ ΔL_w<br>Δω_i = ΔL_b,i / I_i</p></div></div><p class="hb-caption">Mean inertia sizes J; diagonal inertia updates ω.</p></div>
```

## 10. Worked impact examples

Example A: inward speed 0.10 m/s, slip 0.10 m/s, initially no spin, μ=0.5 and the given mean inertia.

| Quantity | Calculation | Result |
|---|---|---:|
| Normal impulse | 3.216 × 0.10 | 0.3216 N·s |
| Coulomb cap | 0.5 × 0.3216 | 0.1608 N·s |
| Stop-slip cap | 0.9538 × 0.10 | ≈0.09538 N·s |
| Tangential impulse J | smaller cap | ≈0.09538 N·s |
| Centre deceleration Δv | J/m | ≈0.02966 m/s |
| Angular change Δω | rJ/I | ≈0.7034 rad/s (40.3°/s) |

```{raw} html
<div class="hb-card"><div class="hb-title">0.10 m/s approach: slip-stopping is smaller (N·s)</div><div class="m12-barlabel"><span>Coulomb μJn</span><b>0.16080</b></div><div class="m12-track"><div style="background:#2563eb;width:94.59%"></div></div><div class="m12-barlabel"><span>Slip-stopping cap</span><b>0.09538</b></div><div class="m12-track"><div style="background:#d97706;width:56.11%"></div></div><div class="m12-barlabel"><span>Chosen impulse</span><b>0.09538</b></div><div class="m12-track"><div style="background:#16a34a;width:56.11%"></div></div><p class="hb-caption">μ = 0.5; angular change ≈ 0.7034 rad/s.</p></div>
```

The centre speed becomes approximately 0.07034 m/s, and rim speed $r\Delta\omega$ also becomes 0.07034 m/s. With initially zero spin and single-axis slip, the contact-point slip becomes zero in this scalar model. We say the ball is instantaneously rolling without slipping, not that sustained rolling is guaranteed after impact.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/rolling-check.svg" alt="After impact, rim motion can cancel centre speed" loading="lazy"></figure>
```

Example B: normal approach 0.02 m/s with the same 0.10 m/s slip.

$$
J_n=0.06432,\quad \mu J_n=0.03216,\quad m_{eff}v_{ts}\approx0.09538\ \mathrm{N\,s}.
$$

Select J=0.03216. Centre velocity change = 0.0100 m/s, angular change ≈0.2372 rad/s = 13.59°/s. Residual slip = 0.10−0.0100−0.02372=0.06628 m/s (initially zero spin). Still sliding.

```{raw} html
<div class="hb-card"><div class="hb-title">0.02 m/s approach: friction is smaller (N·s)</div><div class="m12-barlabel"><span>Coulomb μJn</span><b>0.03216</b></div><div class="m12-track"><div style="background:#d97706;width:29.24%"></div></div><div class="m12-barlabel"><span>Slip-stopping cap</span><b>0.09538</b></div><div class="m12-track"><div style="background:#2563eb;width:86.71%"></div></div><div class="m12-barlabel"><span>Chosen impulse</span><b>0.03216</b></div><div class="m12-track"><div style="background:#16a34a;width:29.24%"></div></div><p class="hb-caption">Δω ≈ 0.2372 rad/s; remaining slip ≈ 0.0663 m/s.</p></div>
```

```{raw} html
<iframe class="m36-frame" title="Sphere contact impulse and remaining slip" src="../_static/interactive/module-3.6/impact-calculator.html" height="1200" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Does increasing friction always cause more spin?

No. Sweep μ at the same inputs. In the friction-limited regime, J and spin are proportional to μ. Once μJn reaches the slip-stopping cap, spin plateaus. The 0.10 m/s approach case is friction-limited at μ=0.25 (0.0804 N·s), not at μ=0.5 or 0.75. The 0.02 m/s approach remains friction-limited at all three sweep values.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/friction-sweep.svg" alt="Spin saturates once slip can be stopped" loading="lazy"></figure>
```

```{raw} html
<iframe class="m36-frame" title="Friction coefficient sweep — compare both impacts" src="../_static/interactive/module-3.6/friction-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 11. Why gravity produces translation but no direct spin in this model

A uniform gravitational acceleration acts throughout the body. Its net torque about the centre of mass is zero: $int r\times g\,dm=(\int r\,dm)\times g=0$. The supplied model applies gravity as a force in translation, not as a rotational torque term.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/gravity-torque.svg" alt="Uniform gravity acts through the centre of mass" loading="lazy"></figure>
```

This is a statement about the **uniform** gravity model and the centre of mass, not all real gravitational phenomena. Gravity gradients can produce torques in extended bodies. Even in the twin, a pulse can indirectly create spin by driving the robot into contact. It can also modify the controller's response.

How much torque would a direct angular acceleration need? For an approximately principal-axis change from rest of 0.75 rad/s in 0.5 s, using Ix=0.0136245 kg·m²,

$$
\tau=I_x\frac{\Delta\omega}{\Delta t}=0.02043675\ \mathrm{N\,m}=20.44\ \mathrm{mN\,m}.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Torque demand for 0.75 rad/s in 0.5 s (mN·m)</div><div class="m12-barlabel"><span>Logged fan high</span><b>1.1</b></div><div class="m12-track"><div style="background:#9ca3af;width:5.00%"></div></div><div class="m12-barlabel"><span>Full X authority</span><b>3.03</b></div><div class="m12-track"><div style="background:#2563eb;width:13.77%"></div></div><div class="m12-barlabel"><span>Full Z authority</span><b>8.19</b></div><div class="m12-track"><div style="background:#16a34a;width:37.23%"></div></div><div class="m12-barlabel"><span>Required about X</span><b>20.44</b></div><div class="m12-track"><div style="background:#dc2626;width:92.89%"></div></div><div class="m12-barlabel"><span>Airflow estimate</span><b>0.14</b></div><div class="m12-track"><div style="background:#d97706;width:1.00%"></div></div><p class="hb-caption">Same-axis demand assumption.</p></div>
```

The source reports logged fan torques 0.2–1.1 mN·m, full pure-axis capacities x=3.03 and z=8.19 mN·m, JAXA controller silent before handback, and an estimated airflow torque around 0.14 mN·m at a representative speed. Under those assumed conditions the direct fan/airflow torques are much smaller than 20.44 mN·m. The contact lever provides a plausible angular impulse. Check actual axis, duration, initial mixed-axis rate, estimator behavior, control ownership and force/torque traces before excluding mechanisms. Gyroscopic coupling and sensor artifacts are not eliminated by the one-axis arithmetic.

```{raw} html
<div class="hb-card"><div class="hb-title">A large contact impulse can produce spin</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Direct torque</span><p>20.44 mN·m × 0.5 s<br>≈ 0.01022 N·m·s</p></div><div class="hb-panel"><span class="hb-badge orange">Tangential contact</span><p>0.1 m × 0.1017 N·s<br>≈ 0.01017 N·m·s</p></div></div><p class="hb-caption">Angular momentum comparison (mean I vs Ix).</p></div>
```

At 0.1 m/s normal approach, friction-only ceiling $r\mu J_n/I≈1.186$ rad/s; however the actual slip-stopping cap at 0.1 m/s slip yields only 0.7034 rad/s. A reported ~45°/s corresponds to 0.7854 rad/s; the text also uses ~0.75 rad/s = 42.97°/s. They are approximate, different values. Producing 0.75 rad/s needs J≈0.1017 N·s, inward speed ≥0.06324 m/s at μ=.5 AND slip ≥0.1066 m/s. Do not use the Coulomb ceiling alone to assert an exact reproduction.

```{raw} html
<iframe class="m36-frame" title="Can both impulse caps produce the desired spin?" src="../_static/interactive/module-3.6/spin-target.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Ideal full-axis braking time from angular rate ω to zero is $t=I|\omega|/\tau_{max}$. For 0.75 rad/s about x: 3.37 s, about z: 1.20 s (different principal inertias). From 0.7034 rad/s about x: 3.16 s, z: 1.12 s. The source's W11 1.9 s brake lies between these illustrative pure-axis cases. It is consistent with variable or mixed-axis authority, not proof of one axis; load, target residual rate, other torque and controller settings matter.

```{raw} html
<div class="hb-card"><div class="hb-title">Ideal brake time from 0.75 rad/s</div><div class="m12-barlabel"><span>X axis</span><b>3.37 s</b></div><div class="m12-track"><div style="background:#2563eb;width:96.35%"></div></div><div class="m12-barlabel"><span>Reported W11 brake</span><b>1.90 s</b></div><div class="m12-track"><div style="background:#d97706;width:54.29%"></div></div><div class="m12-barlabel"><span>Z axis</span><b>1.20 s</b></div><div class="m12-track"><div style="background:#16a34a;width:34.16%"></div></div><p class="hb-caption">Different axes and initial conditions.</p></div>
```

```{raw} html
<iframe class="m36-frame" title="Ideal pure-axis torque demand and braking time" src="../_static/interactive/module-3.6/brake-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 12. Two clearance numbers, and a fought pulse

The supplied lesson identifies a discrepancy:

| Source-reported text | Interpreted quantity | Centre distance | Skin gap |
|---|---|---:|---:|
| Report §3: 11 cm between skin and deck | Skin gap | 0.210 m | 110 mm |
| Report §7 W10: 0.104 m against 0.100 m radius | Centre distance | 0.104 m | 4 mm |

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/two-clearances.svg" alt="Two reported clearances imply different centre heights" loading="lazy"></figure>
```

These are different by 106 mm of clearance. Could the first be a wording mistake (about centre distance instead of skin)? A different course/goal? A different geometry version? We cannot settle the actual W10 goal without its course and mesh. The 4 mm hypothesis is dynamically plausible under the following simple **initially at rest**, aligned-axis model.

A downward pulse of 0.131 N lasts 3 s. Body Z pure translation capacity 0.122 N, 95% load gives 0.1159 N opposing. Assume fixed alignment and full sustained opposition during the pulse.

$$
F_{net}=0.131-0.1159=0.0151\ \mathrm N,\qquad a=0.0151/3.216\approx0.0046953\ \mathrm{m/s^2}.
$$

No-contact free-flight sink after 3 s = $0.5at^2≈0.02113$ m. Unopposed sink = $0.5(0.131/3.216)3^2≈0.18330$ m.

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/pulse-forces.svg" alt="Fought pulse leaves a smaller downward net force" loading="lazy"></figure>
```

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/sink-graph.svg" alt="Ideal free-flight downward displacement" loading="lazy"></figure>
```

To close a gap C from rest with constant positive downward acceleration, $t_{hit}=\sqrt{2C/a}$.

| Fixed force assumption | 3 s sink, no contact | Time to 4 mm | Time to 110 mm |
|---|---:|---:|---:|
| Fully fought, 95% | 21.13 mm | 1.305 s | 6.845 s |
| Unopposed | 183.30 mm | 0.443 s | 2.324 s |

```{raw} html
<div class="hb-card"><div class="hb-title">Time to close reported gaps from rest</div><div class="m12-barlabel"><span>Fought, 4 mm</span><b>1.31 s</b></div><div class="m12-track"><div style="background:#2563eb;width:18.65%"></div></div><div class="m12-barlabel"><span>Fought, 110 mm</span><b>6.85 s</b></div><div class="m12-track"><div style="background:#dc2626;width:97.79%"></div></div><div class="m12-barlabel"><span>Unopp., 4 mm</span><b>0.44 s</b></div><div class="m12-track"><div style="background:#16a34a;width:6.33%"></div></div><div class="m12-barlabel"><span>Unopp., 110 mm</span><b>2.32 s</b></div><div class="m12-track"><div style="background:#d97706;width:33.20%"></div></div><div class="m12-barlabel"><span>Pulse duration</span><b>3.00 s</b></div><div class="m12-track"><div style="background:#9ca3af;width:42.86%"></div></div><p class="hb-caption">Fought 3 s pulse closes 4 mm, not 110 mm.</p></div>
```

```{raw} html
<iframe class="m36-frame" title="Downward pulse: sink, contact time and speed" src="../_static/interactive/module-3.6/pulse-calculator.html" height="1100" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The fought case reaches 4 mm within 3 s but not 110 mm. The unopposed case could reach either. So the fought scenario supports the 4 mm interpretation, but if alignment/authority/initial velocity differ, 110 mm might also be reachable.

### Important cross-check: speed at contact is not arbitrary

Under the same fully fought, initially-at-rest model, speed at 4 mm contact is $\sqrt{2aC}=0.00613$ m/s, not 0.1 m/s. Without opposition, contact speed at 4 mm would be approximately 0.0181 m/s. Even after the full 3 s of fully fought free flight, v≈0.0141 m/s. The 0.1 m/s normal-approach contact example is a **separate** hypothesized impact scenario; it requires other initial velocity, changing opposition, prior motion or other dynamics. We must use actual synchronized velocity and angular-rate traces to determine W10's contact impulse. A three-dimensional tracking error cannot be treated as a scalar sink or exact bracket for all real trajectories.

```{raw} html
<div class="hb-card"><div class="hb-title">4 mm gap: impact speed vs separate example (m/s)</div><div class="m12-barlabel"><span>Fought model</span><b>0.0061</b></div><div class="m12-track"><div style="background:#2563eb;width:6.13%"></div></div><div class="m12-barlabel"><span>Unopposed model</span><b>0.0181</b></div><div class="m12-track"><div style="background:#d97706;width:18.05%"></div></div><div class="m12-barlabel"><span>Separate example</span><b>0.1000</b></div><div class="m12-track"><div style="background:#dc2626;width:100.00%"></div></div><p class="hb-caption">0.1 m/s approach is not implied by the fought pulse.</p></div>
```

This distinction is exactly why model validation requires more than reproducing a plausible number.

## 13. W10 and W11: what the reported evidence tells us

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/w10-event.svg" alt="Hypothesized W10 sequence near the deck" loading="lazy"></figure>
```

The supplied report describes W10 Normal goal-leg tracking error 0.146 m, angular-rate spike approximately 45°/s, attitude error around 60°, and an abort/handback. It attributes the event to a downward gravity pulse near the deck.

A plausible mechanism is gravity-induced descent, contact with very low clearance, tangential impulse causing rotation, followed by attitude-abort logic. The reported twin replay of 0.13 m / 61° compared with web 0.13 m / 60° supports the mechanism; the 0.146 m tracking error is not necessarily the same metric as 0.13 m excursion. Raw data and metric definitions are absent here. The account is retrospective and not a conclusive causal proof.

```{raw} html
<div class="hb-card"><div class="hb-title">Evidence for the proposed mechanism</div><div class="m12-steps"><div class="m12-step"><b class="blue">Logs</b><br><span class="hb-caption">Pulse+att.</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Geom.</b><br><span class="hb-caption">Gap</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Mech.</b><br><span class="hb-caption">Impulse</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Replay</b><br><span class="hb-caption">.13m/61°</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Audit</b><br><span class="hb-caption">Raw logs</span></div></div><p class="hb-caption">Web signature: 0.13 m / 60° (retrospective n = 1).</p></div>
```

The source describes later v2.5 recovery: brake until spin below 0.05 rad/s, then re-fly. W11 reportedly saw 0.53 m / 60° error, a 1.9 s brake, then the goal re-flown and reported at 2 mm. This supports a useful recovery response in that case. Avoiding contact is also possible through planning, margins and disturbance-aware control; whether rules allow pose/path changes must be verified. Never use the offline model alone to authorize unsafe maneuvers or handback while moving.

```{raw} html
<div class="hb-card"><div class="hb-title">Reported v2.5 recovery concept</div><div class="m12-steps"><div class="m12-step"><b class="red">Detect</b><br><span class="hb-caption">Error</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Brake</b><br><span class="hb-caption">Spin</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Check</b><br><span class="hb-caption">|ω|&lt;.05</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Re-fly</b><br><span class="hb-caption">Goal</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Verify</b><br><span class="hb-caption">Pose</span></div></div><p class="hb-caption">Reported W11 success is case evidence.</p></div>
```

## 14. Read station.py and _contact in execution order

The following excerpts are based on the supplied text. The complete production code is not available in this package.

### 14.1 Constants and load

~~~python
MESH = os.environ.get("JPM_DAE", "/home/claude/ext/.../jpm.dae")
CACHE = os.path.join(HERE, "data", "jpm_distance_grid.npz")
LO, HI, STEP = [-0.4,-1.3,-0.6], [7.8,1.3,2.2], 0.04
ROBOT_R = 0.100
~~~

The environment variable lets the user override a machine-specific mesh path. A repository-relative, validated path is more portable. The cache stores precomputed distance samples; the actual mesh is still required for exact queries. The source excerpt loads the DAE before the cache branch, so cache presence alone does not show the DAE can be omitted.

~~~python
m = trimesh.load(MESH, force="mesh")
v = np.asarray(m.vertices) * 1.0858
ux = 10.9358938 - v[:,0]
uy = -2.3364698 + v[:,1]
uz = 4.8505872 - v[:,2]
ours = np.stack([-3.47656-uy, 10.935894-ux, 5.643621-uz], axis=1)
self.mesh = trimesh.Trimesh(vertices=ours, faces=m.faces, process=False)
self.query = trimesh.proximity.ProximityQuery(self.mesh)
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">Build the exact geometry query once</div><div class="m12-steps"><div class="m12-step"><b class="blue">Path</b><br><span class="hb-caption">JPM_DAE</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Load</b><br><span class="hb-caption">Tris</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Transform</b><br><span class="hb-caption">s,MD,t</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Trimesh</b><br><span class="hb-caption">Build</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Query</b><br><span class="hb-caption">Prox.</span></div></div><p class="hb-caption">Verify scene transforms, units and topology.</p></div>
```

force="mesh" requests mesh-form loading; verify scene-transform handling against your installed version and input. process=False disables typical Trimesh processing in that construction; it does not prove that all upstream loading or scene conversion preserved every original vertex/face. The transform must be consistent with the geometry source, units and course frame.

### 14.2 Grid creation and cache

~~~python
# Abridged source excerpt; ellipses denote omitted implementation.
if os.path.exists(CACHE):
    self.grid = np.load(CACHE)["d"]
else:
    axes = [np.arange(LO[k], HI[k]+1e-9, STEP) ...]
    P = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1,3)
    for i in range(0, len(P), 20000):
        _, d[i:i+20000], _ = self.query.on_surface(P[i:i+20000])
    self.grid = d.reshape(...).astype(np.float32)
    np.savez_compressed(CACHE, d=self.grid)
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">Distance-cache lifecycle</div><div class="m12-steps"><div class="m12-step"><b class="orange">Check</b><br><span class="hb-caption">ID+shape</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Grid</b><br><span class="hb-caption">Nodes</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Batch</b><br><span class="hb-caption">Exact</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Persist</b><br><span class="hb-caption">+meta</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Verify</b><br><span class="hb-caption">Spots</span></div></div><p class="hb-caption">Hardened lifecycle validates cache identity.</p></div>
```

Indexing="ij" preserves x,y,z axis order. Batching bounds the query slice size, not necessarily the full meshgrid allocation. Verify node counts, shape/dtype, units, finite nonnegative distances and cache values against exact queries. A stale file from another mesh/transform may look plausible but invalidate the grid proof.

### 14.3 Coarse and exact queries

~~~python
def coarse(self, p):
    i = np.clip(np.round((np.asarray(p)-LO)/STEP).astype(int),
                0, np.array(self.grid.shape)-1)
    return float(self.grid[i[0], i[1], i[2]])

def exact(self, p):
    c, d, _ = self.query.on_surface(np.asarray([p]))
    n = np.asarray(p) - c[0]
    nn = np.linalg.norm(n)
    return float(d[0]), (n/nn if nn > 1e-9 else np.array([0.,0.,1.]))
~~~

```{raw} html
<figure class="m36-figure"><img src="../_static/images/module-3.6/lookup-index.svg" alt="Round to the nearest aligned x node" loading="lazy"></figure>
```

The rounding chooses nearest node, clipping silently returns edge nodes. Example x=0.053 m: (0.053−(−0.4))/0.04=11.325; round to 11 ⇒ node x=−0.4+11×0.04=0.04. The x error is 0.013 m. Verify tie handling and bounds; the 3D bound is conditional on valid node selection. Clipping outside the grid is not reliably conservative; the boundary may not be near a wall. Reject or explicitly fall back to an exact query with valid geometry and free-space classification. The normal is point-to-closest-point direction, with +Z fallback when near zero.

```{raw} html
<iframe class="m36-frame" title="Nearest-grid index (one axis)" src="../_static/interactive/module-3.6/index-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 14.4 clearance() and the physics twin glue

~~~python
def clearance(self, p):
    if self.coarse(p) > ROBOT_R + 0.12:
        return self.coarse(p) - ROBOT_R, None
    d, n = self.exact(p)
    return d - ROBOT_R, n
~~~

The analyst's convenience returns a skin gap and possibly a normal. A far return is approximate and None normal is deliberate. For a precise clearance audit, call exact(p) and explicitly subtract r.

The physics twin's _contact uses coarse and exact directly, then updates the cached plane, projects the centre, removes inward velocity, applies tangential impulse and rotates angular impulse into body coordinates. It logs (t, depth, −vn, |w|), with final angular-speed norm (not necessarily its increment).

```{raw} html
<div class="hb-card"><div class="hb-title">From distance screen to angular-rate log</div><div class="m12-steps"><div class="m12-step"><b class="blue">Coarse</b><br><span class="hb-caption">&gt;0.18</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Exact</b><br><span class="hb-caption">d, n</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Project</b><br><span class="hb-caption">d × n</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Impulse</b><br><span class="hb-caption">N+slip</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Log</b><br><span class="hb-caption">t,d,vn,ω</span></div></div><p class="hb-caption">Use correct-side normal.</p></div>
```

The source mentions a duplicate coarse() call and unused NumPy import in _contact. Confirm with the actual repository; caching the scalar and removing an unused import should be behavior-preserving in ordinary conditions, but changing bounds/error handling or cache invalidation can change behavior and requires targeted regression tests.

## 15. A fidelity and hardening ledger

```{raw} html
<div class="hb-card"><div class="hb-title">Prioritize correctness of geometry before optimizing</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">Guard the model</span><p>Reject outside-grid input<br>Validate free-space side<br>Invalidate corner cache</p></div><div class="hb-panel"><span class="hb-badge green">Guard the artifact</span><p>Hash mesh + transform<br>Validate shape / finite vals<br>Exact spot checks</p></div></div><p class="hb-caption">Run targeted regressions after changing behavior.</p></div>
```

| Assumption / gap | Risk | Improvement |
|---|---|---|
| Correct-side unsigned distance | Centre crosses, normal points into solid | Validate free space; swept tests / robust classification |
| Static geometry and nearest face stable | Corner cache misses alternate face | Invalidate near features; exact queries; multi-contact checks |
| Valid grid within box | Silent clipping outside box | Reject invalid, nonfinite or out-of-bounds inputs |
| Cache matches exact mesh | Stale cache invalidates bound | Content hash and manifest of transform, bounds, grid shape, units, method/version; check numeric validity |
| Nominal sphere and mean I | Contact sizing approximate | Compare with anisotropic response / actual geometry |
| μ=.5, e=0 | Real material response unknown | Sensitivity sweep and measurements |
| Available mesh path | Machine-specific path breaks others | Repo-relative path plus env override, fail clearly if absent |
| Valid proximity normal | Zero-distance fallback arbitrary | Detect ambiguity and explicitly choose robust handling |

For cache identity, hash the **bytes** of the source mesh, along with all scale/transform constants, LO/HI/STEP, processing/query choices, software/schema version and referenced external geometry assets if applicable. Hashing just the pathname does not detect changed file contents. Store expected metadata and verify shape/dtype/finiteness and content/configuration before use; malformed or missing caches should be rebuilt or rejected according to an explicit policy. A matching hash cannot prove distance correctness if cache values were corrupted or generated incorrectly; validate data and compare sample exact queries.

## 16. Labs — from calculation to engineering

The package includes tools/station_geometry_labs.py, an independent standard-library teaching implementation. It does not load the absent real mesh, run the actual station.py or claim to reproduce W10.

### Lab A — Real clearance audit

Use the exact W10 course when available. Resolve actual goal pose in iss_body coordinates and matching DAE/cache identity. Instantiate Station from the authorized repository; call exact(p) to obtain centre distance and normal, subtract 0.1 m, and compare clearance(p). Audit three ordinary checkpoints, noting frame and whether each pose is the desired robot centre rather than marker location. Ordinary 0.5 m marker offsets do not guarantee 0.4 m skin clearance if other surfaces are closer.

```{raw} html
<iframe class="m36-frame" title="Lab A — Actual geometry audit" src="../_static/interactive/module-3.6/lab-a.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — Prove the grid gate

Derive Lipschitz, half-diagonal bound, both gate lower bounds, smooth-circle sagitta and number of nodes / bytes.

```{raw} html
<iframe class="m36-frame" title="Lab B — Grid and curvature" src="../_static/interactive/module-3.6/lab-b.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — Impact and effective mass

Derive effective contact mass, then compute J and angular change for vn=.10 and .02 m/s with slip=.10 m/s. Verify residual slip after impact under scalar assumptions.

```{raw} html
<iframe class="m36-frame" title="Lab C — Contact calculations" src="../_static/interactive/module-3.6/lab-c.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — Friction and torque audit

Sweep μ=.25, .50, .75, compare spin. Explain zero direct uniform-gravity torque and compute X/Z brake times for the example rate. Explain what measurements would be required to eliminate alternative causes.

```{raw} html
<iframe class="m36-frame" title="Lab D — Friction and torque" src="../_static/interactive/module-3.6/lab-d.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E — Pulse and clearance

Compute free-flight sink and contact times, then compute contact speed for each of the two gaps and each force assumption. Distinguish the impact exercise from the fought-pulse model.

```{raw} html
<iframe class="m36-frame" title="Lab E — Constant pulse closure" src="../_static/interactive/module-3.6/lab-e.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F — Harden the geometry cache

Implement a strict bounds check (not silent clip), validate mesh-content/config cache hash and metadata, use a portable path, and test your changes in the actual repo. Apart from behavior-preserving cleanup, stricter invalid-data handling intentionally changes behavior. Run test_offline.py and targeted tests on valid/invalid caches, feature changes and out-of-bounds positions; don't claim all tests passed before running them.

```{raw} html
<iframe class="m36-frame" title="Lab F — Harden the cache" src="../_static/interactive/module-3.6/lab-f.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Run teaching tests from the ZIP root:

~~~bash
python tools/station_geometry_labs.py
~~~

Optional cache identity example for a local authorized mesh:

~~~bash
python tools/station_geometry_labs.py --mesh /path/to/jpm.dae
~~~

It computes a teaching fingerprint using file bytes and explicit config; this is not an actual NPZ regeneration or validation of embedded geometry dependencies.

## 17. Checkpoint quiz

```{raw} html
<iframe class="m36-frame" title="Checkpoint — reveal each answer" src="../_static/interactive/module-3.6/checkpoint-quiz.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 18. Running glossary

| Term | Plain meaning |
|---|---|
| Triangle mesh | Connected triangle surfaces used for geometry queries |
| Correspondence | The same physical landmark in two coordinate maps |
| Similarity transform | Uniform positive scale, rotation, translation |
| Residual | Measured marker position minus predicted position (sign convention here) |
| Distance field | Distance from a point to the nearest surface |
| 1-Lipschitz | A distance field cannot change faster than you move |
| Coarse / exact query | Grid lookup versus precise mesh proximity |
| Skin gap | Centre distance minus sphere radius |
| Cached plane | Reuse the distance/normal at a recent exact query |
| Restitution | Bounciness of an impact; assumed zero here |
| Coulomb friction | Tangential impulse constrained by normal impulse |
| Effective contact mass | Relation between impact impulse and contact-point speed |
| Slip-stopping / friction-limited | Enough friction to stop slip / not enough |
| Angular impulse | Lever arm crossed with impulse, changes angular momentum |

## 19. Next — Module 5.4: Testing, Simulation and Forensic Tools

You have connected frames, body dynamics, fan allocation, navigation, communication, disturbances, the physics twin and station geometry. The next question is how a mission is evaluated rather than how the robot moves.

**Module 1.5 — Checkpoint anatomy and the three measurements** (and next in Part 5: **Module 5.4 — Testing, Simulation and Forensic Tools**). Distance, centering and roll are separate quantities; the supplied teaser says bands arrive per checkpoint in API JSON, with scorer._bands accepting radius, margin, threshold or distance for threshold, and level, score, point or points for level.

```{raw} html
<div class="hb-card"><div class="hb-title">Next: Part 5.4 forensics &amp; Module 1.5 judge metrics</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Distance</span><p>Position tol.</p></div><div class="hb-panel"><span class="hb-badge green">Centering</span><p>Pointing tol.</p></div><div class="hb-panel"><span class="hb-badge orange">Roll</span><p>Twist tol.</p></div></div><p class="hb-caption">Check actual schema, units and rules.</p></div>
```

Why would one field have several names? Possible compatibility with schema versions and payload producers, but actual API history requires evidence. A robust parser explicitly validates value types, units, bounds, missing/ambiguous fields and conflicting aliases, and returns a clear error or uses an authorized safe fallback. Do not silently invent score thresholds. Bring that reasoning to the next lesson.

---

**Evidence and reproducibility.** Projects logs, constants and implementation descriptions are from the supplied source lesson notes. The included photographs are genuine locally embedded images with credit and license links. The original teaching illustrations and calculators show formulas, assumptions and conceptual relationships; they are not reconstructed W10 trajectories. Verify real course geometry and project behavior in the actual repository.
