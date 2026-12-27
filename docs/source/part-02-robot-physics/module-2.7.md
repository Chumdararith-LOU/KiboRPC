# Module 2.7 — The Fan System: Allocation, Saturation and the Force Envelope

**Lesson 10 · Part 2 — Robot physics · Master track**

**Prerequisites:** Modules 2.1–2.6. **Suggested study time:** 2 hours.

In Module 2.6 we learned how a force makes the robot accelerate and how a torque changes its spin. But the robot does not have six independent magical motors named X, Y, Z, roll, pitch and yaw. It has **eight fans** pointing in fixed directions. Each has limited, nonnegative thrust. The controller asks for a six-number wrench; the fan manager must decide how much each fan should push.

The most important part of this lesson is not just the allocation formula. It is an unexpected protection rule: when four or more fan requests exceed their maximum, the system sends four fans to full and switches the others off. A command to move diagonally can suddenly become a sideways push.

By the end, you should be able to:

- Follow a body-frame wrench through allocation, common-mode removal, duty conversion, protection and physical realisation.
- Derive the twelve signed allocation columns and reconstruct the eight-by-six tables.
- Prove why equal thrust can be removed without changing a wrench, and calculate the headroom it saves.
- Calculate actuator duty, load, directional capacity and the centre-of-gravity torque bias.
- Work through the discontinuous saturation example, then apply safe load scaling.
- Understand the W6/P1/W12 evidence and why braking before releasing control matters.

**Project files:** `fans.py`, `fanctl.py` (`force_cap`, `torque_cap`, `_load_of`, `_peak_load`, `_joint_scale`, `_limit`), `ib2sim.py` (`command`, `step`), report §3 and logs W6/P1/W12. The independent teaching model reconstructs geometry from the supplied Module 2.7 sign tables and Module 2.3 dimensions. It is not a claim that the actual project arrays or flight logs were independently accessed.

## 1. Start with the simplest picture: eight one-way pushes

Imagine eight volunteers pushing a heavy object in fixed diagonal directions. Every volunteer can push, but none can pull. If someone pushes toward the right, a negative push on their card is impossible. To push left we ask the volunteers facing left.

```{raw} html
<figure class="m27-figure m27-photo"><img src="../_static/images/module-2.7/photos/axial-fans.jpg" alt="Real computer cooling fans. Analogy for individual fixed-direction actuators; not Int-Ball2 internal hardware." loading="lazy"><figcaption>Real computer cooling fans. Analogy for individual fixed-direction actuators; not Int-Ball2 internal hardware. Photo: <a href="https://commons.wikimedia.org/wiki/File:Delta-fan_hg.jpg">Hannes Grobe/AWI</a> · CC BY 3.0 <a href="https://creativecommons.org/licenses/by/3.0/">license</a>; reduced preview converted to JPEG.</figcaption></figure>
```

These are real axial computer fans, used as a physical analogy rather than a photograph of Int-Ball2's internal fan assembly. In the supplied robot model, each fan contributes a force along its own fixed body direction with authority up to 0.06 N (60 mN).

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/one-way.svg" alt="Fans provide nonnegative thrust in fixed directions" loading="lazy"></figure>
```

The robot wants two things simultaneously: translate to a checkpoint or goal and rotate its camera toward the marker. Some fans help the translation, some help rotation, and some cancel unwanted components. Allocation is the mathematics that coordinates them.

## 2. Six numbers in, eight numbers out

A wrench is not the number of fans. It is the combination of a three-dimensional force and a three-dimensional torque, in body axes here:

$$
y=(F_x,F_y,F_z,T_x,T_y,T_z)^T.
$$

Force is measured in N. Torque is measured in N·m. For example $(0.03,0.02,0.02,0.0005,0.0005,0.0005)$ asks for force in all three axes and a 0.5 mN·m torque in all three rotation axes.

```{raw} html
<div class="hb-card"><div class="hb-title">Six requested components → eight fan magnitudes</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Body wrench (6)</span><p>Fx, Fy, Fz (N)<br>Tx, Ty, Tz (N·m)</p></div><div class="hb-panel"><span class="hb-badge green">Fan magnitudes (8)</span><p>f0, f1, f2, f3<br>f4, f5, f6, f7<br>0 ≤ fᵢ ≤ 0.06 N</p></div></div><p class="hb-caption">Allocation maps six signed demands to eight nonnegative magnitudes.</p></div>
```

The eight output values $f_0,\ldots,f_7$ represent magnitudes in newtons. Indexing in this lesson uses **0–7**, not 1–8. If someone refers to fans 5–8 in a 1-based flight log, those mean indices 4–7.

## 3. The five-stage pipeline

```{raw} html
<div class="hb-card"><div class="hb-title">From desired wrench to robot acceleration</div><div class="m12-steps"><div class="m12-step"><b class="blue">Allocate</b><br><span class="hb-caption">Sign tables</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Shift</b><br><span class="hb-caption">Sub. min</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Duty</b><br><span class="hb-caption">Sqrt</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Protect</b><br><span class="hb-caption">Clip / top 4</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Realise</b><br><span class="hb-caption">Lag + noise</span></div></div><p class="hb-caption">The final body wrench enters the equations of motion in Module 2.6.</p></div>
```

| Stage | What happens |
|---|---|
| Allocation | Select the positive/negative weight columns and add fan demands |
| Common-mode removal | Subtract the minimum demand from all eight |
| PWM duty | Convert a desired thrust to duty using the square-root law |
| Protection | If at least four requests are strictly over the cap, top four full, rest off; otherwise clip only excess |
| Realisation | Fan dynamics, lag, noise and force limits produce the physical wrench |

The supplied source describes `fsm` as the allocation/protection stage and `prop`/ `thr` as realisation. The teaching simulator's `fans.saturate` operates in force units; this is equivalent to a monotonic PWM threshold under the stated map.

Protection is not a wrench optimiser. It does not know whether you intended to go toward a checkpoint or change orientation. It protects the actuator system according to its own rule. Even below saturation, the realised thrust may differ due to lag, noise, centre-of-gravity offset and model/parameter errors. Allocation is not reversible in general: multiple fan combinations can yield one wrench, and common-mode removal discards a redundant component.

## 4. Learn the eight directions

Each direction has the same absolute components but different signs:

$$
a=3.016721/4=0.75418025,quad
b=1.659196/4=0.414799,quad
c=2.036287/4=0.50907175.
$$

Their vector norms are approximately one (rounded geometry). Here $a,b,c$ are direction components, not accelerations or the centre of gravity.

| Fan index | VEC signs | Reconstructed POS signs |
|---:|---|---|
| 0 | − − − | + + + |
| 1 | − + − | + − + |
| 2 | − + + | + − − |
| 3 | − − + | + + − |
| 4 | + − + | − + − |
| 5 | + − − | − + + |
| 6 | + + − | − − + |
| 7 | + + + | − − − |

```{raw} html
<div class="hb-card"><div class="hb-title">Directions: all eight sign combinations</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Fan</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">VEC x</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">VEC y</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">VEC z</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">POS signs</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+++</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">1</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+−+</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+−−</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">++−</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">4</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−+−</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">5</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−++</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">6</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−−+</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">7</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−−−</td></tr></tbody></table></div><p class="hb-caption">a = .754180, b = .414799, c = .509072. POS signs opposite to VEC signs.</p></div>
```

We reconstruct positions using the sign pattern in the supplied layout and the earlier Module 2.3 positions:

$$
POS_i=(-s_x\cdot0.045,-s_y\cdot0.070,-s_z\cdot0.0555)\ \mathrm m,
\quad VEC_i=(s_xa,s_yb,s_zc).
$$

The offset used in the source is $CG=(0.001489,0.001363,0.000249)$ m. These are teaching-model values to the reported precision, not a new hardware measurement. The fans are not really mounted on a cube; the cuboid drawing is a coordinate sign schematic.

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/geometry.svg" alt="Coordinate sign layout (not a literal cubical robot)" loading="lazy"></figure>
```

## 5. Why force and torque are different objectives

A fan with magnitude $f_i$ supplies $f_iVEC_i$. The same push also produces a torque if its line of action does not pass through the centre of gravity. Remember the real wrench/lever-arm analogy from Module 2.3.

Define the moment arm coefficients:

$$
ARM_i=(POS_i-CG)\times VEC_i.
$$

The wrench realised by eight chosen magnitudes is

$$
F=\sum_{i=0}^7 f_iVEC_i,\qquad T_{CG}=\sum_{i=0}^7 f_iARM_i.
$$

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/arm-geometry.svg" alt="One fan creates both force and torque" loading="lazy"></figure>
```

Example fan 0. Its position is $(.045,.070,.0555)$, direction $(-a,-b,-c)$, force 0.06 N. About the geometric centre, the cross product yields $(-.01261368,-.01894878,+.03412666)$ m. Subtracting the CG offset in the lever gives approximately $(-.012023,-.019519,+.033716)$ m. At full fan force this produces torque approximately $(-.721,-1.171,+2.023)$ mN·m.

```{raw} html
<iframe class="m27-frame" title="Inspect an individual fan" src="../_static/interactive/module-2.7/fan-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 6. The allocation problem is a matrix equation

Stack the three force coefficients and three torque coefficients for each fan into a six-by-eight matrix:

$$
A=\begin{bmatrix}VEC_0&\cdots&VEC_7\\ ARM_0&\cdots&ARM_7\end{bmatrix},
\qquad Af=y_{CG},\quad 0\le f_i\le0.06.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Six rows × eight columns: A f = wrench</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Matrix A (6×8)</span><p>Each column is one<br>fan&#x27;s unit wrench.</p></div><div class="hb-panel"><span class="hb-badge orange">Vector f (8×1)</span><p>f0..f7 (N)<br>0 ≤ fᵢ ≤ 0.06</p></div><div class="hb-panel"><span class="hb-badge green">Wrench (6×1)</span><p>Fx, Fy, Fz, Tx, Ty, Tz<br>Rank 6 → nullity 2</p></div></div><p class="hb-caption">Two null-space directions allow shifting fan magnitudes with zero net wrench.</p></div>
```

Eight variables and six independent rows means rank six and nullity two **for this symmetric layout** (verified from the reconstructed coefficients). Rank is an actual condition; six rows alone do not prove independence. A plain pseudoinverse can return negative thrusts. One must respect the unilateral and upper-bound constraints.

The project uses a simple sign-split allocator based on torque about the **geometric centre**. Define $B$ similarly but with $POS_i\times VEC_i$ for torque. Then ideal table allocation solves $Bf=y$, and the delivered CG wrench has a small predictable torque offset. If an exact CG wrench is wanted, accounting for that offset is necessary before or within allocation. Section 20 returns to it.

## 7. One force column: derive +X from scratch

Take fans 4, 5, 6 and 7. All have $+a$ on X. Their Y and Z components cancel.

$$
VEC_4+VEC_5+VEC_6+VEC_7=(4a,0,0)=(3.016721,0,0).
$$

If each produces $f$ N, total X force is $3.016721f$. For $F_x=0.05$ N:

$$
f=\frac{0.05}{3.016721}=0.01657429\ \mathrm N.
$$

Each of four fans receives 16.574 mN, and the other four receive zero. Their total thrust is 66.297 mN, but X force is 50 mN because some thrust components cancel. They produce zero geometric-centre torque by symmetry; CG torque may be nonzero.

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/force-column.svg" alt="Pure +X: four equal pushes add on X" loading="lazy"></figure>
```

The per-unit weight is $1/3.016721=0.331485742$. This is where the seemingly magic 0.3315 comes from.

## 8. Why +Y needs more effort than +X

For +Y, use fans 1, 2, 6 and 7. Each has $+b$ on Y and its X/Z components cancel.

$$
F_y=4bf=1.659196f,\quad f=0.05/1.659196=0.03013508\ \mathrm N.
$$

The same 50 mN command needs 30.135 mN per busy fan instead of 16.574 mN. Y costs about 1.82 times the peak fan demand of X.

```{raw} html
<div class="hb-card"><div class="hb-title">50 mN request: peak fan effort differs by direction</div><div class="m12-barlabel"><span>+X</span><b>16.57 mN</b></div><div class="m12-track"><div style="background:#2563eb;width:27.62%"></div></div><div class="m12-barlabel"><span>+Y</span><b>30.14 mN</b></div><div class="m12-track"><div style="background:#d97706;width:50.22%"></div></div><div class="m12-barlabel"><span>+Z</span><b>24.55 mN</b></div><div class="m12-track"><div style="background:#16a34a;width:40.92%"></div></div><p class="hb-caption">60 mN per-fan cap; Y costs 1.82× the peak demand of X.</p></div>
```

At 60 mN maximum per fan, the pure-axis caps for the table allocator are:

$$
F_{x,max}=4a(0.06)=0.18100326\ \mathrm N,\quad
F_{y,max}=4b(0.06)=0.09955176\ \mathrm N,\quad
F_{z,max}=4c(0.06)=0.12217722\ \mathrm N.
$$

```{raw} html
<iframe class="m27-frame" title="One axis — how much fan effort?" src="../_static/interactive/module-2.7/axis-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This is the actuator anisotropy that made braking in Module 2.6 direction-dependent.

## 9. One torque column: derive +Z

Rotation needs force moments that add around one axis while total force cancels.

Take fans 0, 3, 6 and 7. Their VECs cancel in antipodal pairs (0,7) and (3,6). Their geometric-centre Z moment-arm components are all $+0.0341266625$ m.

$$
\sum (POS_i\times VEC_i)_z=4(0.0341266625)=0.13650665\ \mathrm m.
$$

For a 1 mN·m positive Z torque, each of the four contributes

$$
f=\frac{0.001}{0.13650665}=0.00732565\ \mathrm N.
$$

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/torque-column.svg" alt="Pure +Z torque: antipodal forces cancel, moments add" loading="lazy"></figure>
```

Because total force is zero, $CG\times F=0$ and the centre/CG torque distinction disappears for this pure torque column. For X the summed arm is just 0.050454712 m; for Y 0.075795100 m. Their torque caps are 3.0273, 4.5477 and 8.1904 mN·m respectively. Turning about camera X needs more fan load per unit torque.

```{raw} html
<div class="hb-card"><div class="hb-title">Different moment arms create different torque caps (mN·m)</div><div class="m12-barlabel"><span>X torque</span><b>3.03</b></div><div class="m12-track"><div style="background:#d97706;width:36.96%"></div></div><div class="m12-barlabel"><span>Y torque</span><b>4.55</b></div><div class="m12-track"><div style="background:#2563eb;width:55.52%"></div></div><div class="m12-barlabel"><span>Z torque</span><b>8.19</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">Pure torque caps at 60 mN on the selected four fans.</p></div>
```

## 10. Derive all twelve signed columns

Each signed wrench component chooses four fans. Use the sign of the appropriate coefficient in $B$, sum its magnitude on the four same-sign fans, and take its reciprocal. The positive and negative sets are complements. For force columns this cancels other force and centre-torque components; for torque columns it cancels all force and other torque components.

| Component | Positive set | Negative set | Contribution magnitude | Reciprocal |
|---|---|---|---:|---:|
| Fx | 4,5,6,7 | 0,1,2,3 | 3.016721 | 0.331486 |
| Fy | 1,2,6,7 | 0,3,4,5 | 1.659196 | 0.602702 |
| Fz | 2,3,4,7 | 0,1,5,6 | 2.036287 | 0.491090 |
| Tx | 1,3,4,6 | 0,2,5,7 | 0.050454712 | 19.819754 |
| Ty | 2,3,5,6 | 0,1,4,7 | 0.075795100 | 13.193465 |
| Tz | 0,3,6,7 | 1,2,4,5 | 0.136506650 | 7.325650 |

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/column-heatmap.svg" alt="The 12 signed allocation columns" loading="lazy"></figure>
```

Each force weight converts force in N to individual fan force in N (dimensionless). Torque weights have units 1/m. Each fan participates in six of twelve signed columns, one in either the positive or negative version of each of the six axes.

```{raw} html
<iframe class="m27-frame" title="Derive a signed weight column" src="../_static/interactive/module-2.7/column-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The table's rounded project values are approximately 0.3315, 0.6027, 0.4911, 19.8198, 13.1935 and 7.3257. Our model uses the derived, unrounded reciprocals of reconstructed geometry. Actual repository arrays may have additional rounding; compare them in Lab E.

## 11. Why two nonnegative tables?

A command may be negative, but a fan magnitude cannot be. For each of the six commanded components use

$$
y_k^+=\max(y_k,0),\qquad y_k^-=\max(-y_k,0).
$$

Thus $y=y^+-y^-$ with both parts nonnegative. $WP$ stores a weight at each fan included in the positive column; $WM$ stores its negative-set counterpart. Other entries are zero.

$$
f_{raw,i}=\sum_{k=0}^5(WP_{ik}y_k^+ + WM_{ik}y_k^-).
$$

```{raw} html
<div class="hb-card"><div class="hb-title">A negative command never needs a negative fan magnitude</div><div class="m12-steps"><div class="m12-step"><b class="orange">Signed y</b><br><span class="hb-caption">Fx = −50 mN</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Split</b><br><span class="hb-caption">y⁺=0, y⁻=50</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Select WM</b><br><span class="hb-caption">Fans 0–3</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Output</b><br><span class="hb-caption">16.57 mN ea</span></div></div><p class="hb-caption">Positive/negative parts multiply nonnegative column weights.</p></div>
```

Example $F=(-0.05,0.02,0)$ with no torque. Negative X uses fans 0–3 at 16.574 mN each; positive Y uses fans 1,2,6,7 at 12.054 mN each. Fans 1,2 get both shares, 28.628 mN each. Fan 4 and 5 are zero. All raw magnitudes are nonnegative.

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/sign-example.svg" alt="Add the contributions: −X and +Y" loading="lazy"></figure>
```

A nonnegative raw solution does not guarantee that every value is below 60 mN. That is what common-mode removal and load limiting address.

## 12. Why subtracting the minimum changes nothing physical

Suppose all eight fans are pushing. If they are balanced such that an equal push from every fan produces zero net wrench, we can remove that common amount.

First force:

$$
\sum VEC_i=0.
$$

The antipodal pairs are $(0,7),(1,4),(2,5),(3,6)$. Directions cancel pair by pair.

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/antipodal.svg" alt="Opposite fan directions cancel in pairs" loading="lazy"></figure>
```

Now torque. About the centre the first four cross products are:

| Fan | $POS_i\times VEC_i$ (m) |
|---|---|
| 0 | (−0.012614, −0.018949, +0.034127) |
| 1 | (+0.012614, −0.018949, −0.034127) |
| 2 | (−0.012614, +0.018949, −0.034127) |
| 3 | (+0.012614, +0.018949, +0.034127) |

Opposite fan pairs have both position and direction negated, so $(−p)\times(−v)=p\times v$. The four rows sum to zero, hence all eight sum to zero. The CG term also cancels because $\sum VEC_i=0$:

$$
\sum ARM_i=\sum POS_i\times VEC_i-CG\times\sum VEC_i=0.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Centre moment coefficients also sum to zero (m)</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Fan</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">X (m)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Y (m)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Z (m)</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">-0.012614</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">-0.018949</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+0.034127</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">1</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+0.012614</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">-0.018949</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">-0.034127</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">-0.012614</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+0.018949</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">-0.034127</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+0.012614</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+0.018949</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+0.034127</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Sum</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.000000</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.000000</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0.000000</td></tr></tbody></table></div><p class="hb-caption">Opposite corner repeats the cross product; CG force term cancels too.</p></div>
```

Therefore, for $c=\min f_{raw}$,

$$
A(f_{raw}-c\mathbf 1)=Af_{raw}-cA\mathbf 1=Af_{raw}.
$$

The minimum becomes zero, peak decreases by $c$ and total thrust decreases by $8c$. If the minimum is already zero, nothing changes. Within *the single all-ones shift direction* this is the greatest subtraction allowed without a negative magnitude. It does not prove globally minimum peak load over every possible allocation.

## 13. The second null direction: a useful deeper insight

A null-space vector is a combination of fan changes that generates zero wrench. Besides all ones, the reconstructed model has

$$
n=(-1,+1,-1,+1,-1,+1,-1,+1)^T.
$$

This is the product of each fan's three direction signs, and $An=0$. Its positive and negative groups each sum to zero wrench. With rank six these two independent vectors span the null space.

```{raw} html
<div class="hb-card"><div class="hb-title">Two independent wrench-free directions</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">All ones</span><p>[+1, +1, +1, +1, +1, +1, +1, +1]<br>Common shift; maps to zero wrench.</p></div><div class="hb-panel"><span class="hb-badge green">Alternating parity</span><p>[−1, +1, −1, +1, −1, +1, −1, +1]<br>Second null vector in the model.</p></div></div><p class="hb-caption">Adding any scalar multiple leaves force and torque unchanged.</p></div>
```

The project-described algorithm uses only the first direction. An alternate optimisation can shift even and odd groups independently while maintaining nonnegative demand. That is a mathematical demonstration, **not a proposed production change**: actual hardware constraints and protector behaviour must be considered and the real arrays verified. The project's `force_cap` is the cap of its chosen allocator; it cannot automatically claim to solve the globally optimal constrained allocation problem.

## 14. Worked example A: all six commanded components

Command $F=(0.03,0.02,0.02)$ N and $T=(0.0005,0.0005,0.0005)$ N·m. All six positive columns participate.

For example fan 0 appears in +Tz only, so

$$
f_{raw,0}=7.325650435(0.0005)=0.003662825\ \mathrm N.
$$

Fan 6 belongs to +Fx, +Fy, +Tx, +Ty and +Tz (but not +Fz):

$$
\begin{aligned}
f_{raw,6}={}&0.331485742(0.03)+0.602701549(0.02)\\
&+19.819754397(0.0005)+13.193464926(0.0005)\\
&+7.325650435(0.0005)\\
={}&0.042168038\ \mathrm N.
\end{aligned}
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Example A: fan 6 receives five contributions</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Force shares</span><p>Fx: 9.945 mN<br>Fy: 12.054 mN<br>Fz: 0 mN</p></div><div class="hb-panel"><span class="hb-badge green">Torque shares</span><p>Tx: 9.910 mN<br>Ty: 6.597 mN<br>Tz: 3.663 mN<br>Total: 42.168 mN</p></div></div><p class="hb-caption">All five nonzero per-unit weight shares add directly.</p></div>
```

Using unrounded reconstructed geometry, the raw and shifted fan forces in mN are:

| Fan | Raw (mN) | Subtract 3.662825 (mN) |
|---:|---:|---:|
| 0 | 3.662825 | 0 |
| 1 | 21.963908 | 18.301083 |
| 2 | 28.472562 | 24.809736 |
| 3 | 29.991233 | 26.328408 |
| 4 | 29.676248 | 26.013422 |
| 5 | 16.541305 | 12.878480 |
| 6 | 42.168038 | 38.505213 |
| 7 | 35.483227 | 31.820401 |

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/common-bars.svg" alt="Remove 3.663 mN from every fan" loading="lazy"></figure>
```

Total thrust goes from 207.959 to 178.657 mN, a **14.09% decrease**. Peak load moves from $42.168/60=0.702801$ to $38.505/60=0.641754$. That is 6.10 percentage points more headroom (not a six-percent relative reduction).

For X force, the positive group raw sum is 123.868817 mN, the negative group 84.090528 mN. Difference is 39.778289 mN; multiply by $a$ to get 30.000 mN. Each group loses $4(3.662825)$ mN, so their difference stays identical.

```{raw} html
<div class="hb-card"><div class="hb-title">Both X groups lose the same amount</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Before shift</span><p>+X group: 123.869 mN<br>−X group: 84.091 mN<br>Diff: 39.778 mN</p></div><div class="hb-panel"><span class="hb-badge green">After shift</span><p>+X group: 109.218 mN<br>−X group: 69.439 mN<br>Diff: 39.778 mN</p></div></div><p class="hb-caption">Subtracting 4 × 3.663 mN cancels in the difference; Fx stays 30 mN.</p></div>
```

An ideal independent parity-group shift could remove more total thrust in this exact reconstructed example (down to 127.143 mN), but peak remains 38.505 mN here. That example shows why the all-ones shift is a useful, not universally optimal, choice.

```{raw} html
<iframe class="m27-frame" title="Full six-component allocation" src="../_static/interactive/module-2.7/allocation-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 15. PWM duty is not force percentage

The source uses the model $f=0.06d^2$, where duty $d$ is a dimensionless fraction. Equivalently,

$$
d=K_J\sqrt f,\quad K_J=\frac1{\sqrt{0.06}}=4.082482905.
$$

This assumes thrust grows with speed squared and duty maps proportionally to speed in this model; actual motor/propeller calibration can differ. At 100% duty, force is 60 mN; at 50% duty, force is 15 mN, not 30 mN. At 70.71% duty the force is 30 mN.

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/pwm-curve.svg" alt="Thrust is quadratic in duty (not linear)" loading="lazy"></figure>
```

The exact duty for 95% force is $\sqrt{0.95}=0.9746794345$. Reported duty 0.9750 corresponds to $0.975^2\times0.06=0.0570375$ N or **95.0625%** force. This is close to the 95% cap, but it is not exactly equal. Rounding alone to four decimal places would give 0.9747 for the ideal exact cap; telemetry/model precision needs confirmation to explain the small discrepancy.

```{raw} html
<iframe class="m27-frame" title="Duty ↔ force conversion" src="../_static/interactive/module-2.7/pwm-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Because the map is strictly increasing for nonnegative force, a requested force strictly above 0.06 N corresponds to a requested duty strictly above 1. Do not confuse commanded duty with physical realised thrust after lag/noise.

## 16. Two regimes: clipping versus the saturation cliff

The supplied protection logic can be written in force units:

```python
over = sum(1 for x in f if x > FMAX)
if over >= N_SAT:                     # N_SAT = 4
    idx = sorted(range(8), key=lambda i: -f[i])
    out = [0.0] * 8
    for i in idx[:4]:
        out[i] = FMAX
    return out
return [min(x, FMAX) for x in f]
```

If 0–3 requests are strictly over, each of those is clipped only. If 4 or more are over, the four largest go to 60 mN, everyone else is set to zero. For equal demands, the stable sorting of index order resolves ties in this teaching implementation. Exactly 0.06 N is **not** strictly over.

```{raw} html
<div class="hb-card"><div class="hb-title">Two regimes, one discontinuous rule</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">0–3 requests &gt; 60 mN</span><p>Clip each over-limit fan only.<br>Other fans keep their values.</p></div><div class="hb-panel"><span class="hb-badge red">4+ requests &gt; 60 mN</span><p>Top four forced to 60 mN.<br>Other four switched OFF (0).</p></div></div><p class="hb-caption">Exactly 60 mN does not count as over the limit.</p></div>
```

There are $\binom84=70$ possible four-fan index selections, **at most** 70 distinct wrench outcomes. The reconstructed symmetric model has 69 distinct wrench vectors because both parity groups give identical zero wrench. Actual rounded coefficients may affect exact equality. The rule chooses the four largest demands; it does not choose the nearest wrench in any distance metric.

```{raw} html
<iframe class="m27-frame" title="Direct protection rule experiment" src="../_static/interactive/module-2.7/protector-calculator.html" height="1080" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 17. Worked example B: the catastrophic veer

Ask for $F=(0.10,0.10,0)$ N and zero torque. Here the +X and +Y columns overlap at fans 6 and 7.

Per +X share:

$$0.331485742(0.10)=0.033148574\ \mathrm N.$$

Per +Y share:

$$0.602701549(0.10)=0.060270155\ \mathrm N.$$

Before protection (minimum already zero):

| Index | Requested force (mN) | Over 60? | After protection (mN) |
|---:|---:|---|---:|
| 0 | 0 | No | 0 |
| 1 | 60.270 | Yes | 60 |
| 2 | 60.270 | Yes | 60 |
| 3 | 0 | No | 0 |
| 4 | 33.149 | No | 0 |
| 5 | 33.149 | No | 0 |
| 6 | 93.419 | Yes | 60 |
| 7 | 93.419 | Yes | 60 |

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/veer-bars.svg" alt="Mixed command: four fans hit the protection cliff" loading="lazy"></figure>
```

Four fans (1,2,6,7) are strictly over. Protection selects precisely the +Y set: 1,2,6,7. Fans 4,5 that would have contributed +X without +Y are off. Now X components cancel.

$$
F_{protected}=0.06(VEC_1+VEC_2+VEC_6+VEC_7)
=(0,0.09955176,0)\ \mathrm N.
$$

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/veer-vector.svg" alt="Requested diagonal force → protected sideways force" loading="lazy"></figure>
```

**The forward component is completely lost.** The desired vector was diagonal; the protected vector is along body +Y. Its direction is 45° from the requested direction in body XY. The resulting small CG torque is $(+0.024788,0,-0.148233)$ mN·m. This is the protected ideal command wrench, not the instantaneous lagged/noisy physical motion.

## 18. Why pure-axis overload can look harmless

A pure $F=(0.20,0,0)$ N command uses only fans 4–7 at 0.066297 N each. There are four over; the same set is sent to full. Its ideal force is $(0.181003,0,0)$ N. Direction is preserved but force magnitude is smaller, and the CG torque bias remains.

```{raw} html
<div class="hb-card"><div class="hb-title">Pure overload keeps direction; mixed overload may not</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Pure +X</span><p>Req: (200, 0, 0) mN<br>Prot: (181.00, 0, 0) mN<br>Same direction, smaller scale</p></div><div class="hb-panel"><span class="hb-badge red">Mixed +X/+Y</span><p>Req: (100, 100, 0) mN<br>Prot: (0, 99.55, 0) mN<br>Forward force drops to zero</p></div></div><p class="hb-caption">Both trigger the four-fan rule; surviving fan directions differ.</p></div>
```

For the mixed example at a common scale $s$ multiplying $(0.10,0.10,0)$, fans 6,7 first exceed the cap when $s>0.06/0.093419\approx0.6423$. Fans 1,2 cross when $s>0.06/0.060270\approx0.99552$. Just before the second threshold, the protector clips 6,7 and preserves fans 4,5. Just after, 4,5 become zero and X force collapses.

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/cliff-curve.svg" alt="Mixing X and Y: one forward component collapses" loading="lazy"></figure>
```

```{raw} html
<iframe class="m27-frame" title="Scale the mixed command through the cliff" src="../_static/interactive/module-2.7/cliff-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The discontinuity is in the protected **command**, not an instantaneous position jump. Fan lag and the robot's inertia smooth the physical response in time. The source's W6 observation is a measured consequence, discussed later.

## 19. Load is the busiest fan's demand

The project defines load **after common-mode removal and before protection**:

$$
\mathrm{load}(F,T)=\frac{\max_i\mathrm{allocate}(F,T)_i}{0.06}.
$$

One fan at 0.03 N means at least 50% load; all other values determine whether another fan is busier. It is a maximum demand fraction, not average duty, total thrust, battery power or percentage of wrench norm.

For example A, load is 0.641754. For the veer, it is $0.093419/0.06=1.556979$. Above 1 means at least one request over the limit, not automatically the four-fan shutdown.

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/load-gauge.svg" alt="Budget bands: plan 80%, limit 95%, full 100%" loading="lazy"></figure>
```

The runtime cap `LOAD_MAX=0.95` means every allocated force must be at most $0.95(0.06)=0.057$ N. If applied to every actual final command as described and the model agrees, then no commanded fan can exceed the strict 0.06 N threshold, let alone four. Noise and fan lag after protection do not retroactively alter its request count.

The planning cap `PLAN_LOAD=0.8` corresponds to 48 mN per busy fan. It leaves 12 mN to full and 9 mN to the runtime limit per fan. It reserves correction margin, but an actual runtime guard is still required.

## 20. Centre-of-gravity offset: why a force can create torque

A push through the geometric centre ideally causes no geometric-centre torque. The centre of gravity is offset by

$$CG=(0.001489,0.001363,0.000249)\ \mathrm m.$$

This is about 2.034 mm in length. Torque about CG is

$$
T_{CG}=\sum (POS_i-CG)\times f_iVEC_i
=T_{centre}-CG\times F.
$$

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/cg-bias.svg" alt="Moving the torque reference introduces a cross-product term" loading="lazy"></figure>
```

With $F=(0.03,0.02,0.02)$, the cross-product residual is

$$-CG\times F=(-0.02228,+0.02231,+0.01111)\ \mathrm{mN\,m}.$$

So example A delivers $(0.47772,0.52231,0.51111)$ mN·m, not exactly $(0.5,0.5,0.5)$. The common-mode shift leaves both the force and this residual torque unchanged.

For a nominal pure +X force of 0.181003 N:

$$
T_{CG}=(0,-0.045070,+0.246707)\ \mathrm{mN\,m}.
$$

A conservative magnitude bound using $\|CG\|\approx2.034$ mm and a force of 0.181 N is about 0.368 mN·m, roughly 12% of the X axis torque cap. Actual cross product depends on the angle and available direction; it vanishes if force is parallel to CG.

```{raw} html
<iframe class="m27-frame" title="Centre of gravity: measure and compensate bias" src="../_static/interactive/module-2.7/cg-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The source describes PD feedback and slow integral action absorbing this predictable bias. If adding a feedforward CG correction explicitly, ask for $T_{centre}=T_{desired,CG}+CG\times F$ and re-evaluate allocation/load, since the added torque consumes fan capacity. The actual project implementation must be checked before changing it.

## 21. Why directional capacity is exactly reciprocal load

Scale a nonzero wrench by a positive scalar $s$. The sign sets are unchanged. Raw magnitudes scale by $s$, minimum scales by $s$, and peak scales by $s$. Thus

$$
\mathrm{load}(sF,sT)=s\,\mathrm{load}(F,T),\quad s\ge0.
$$

If a unit direction $u$ has pure-force allocation load $\ell=\mathrm{load}(u,0)$, the scale at load 1 is $1/\ell$. This is an exact capacity for **this allocator and its reference convention**, not necessarily the global feasible wrench polytope or an exactly torque-free CG force.

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/homogeneity.svg" alt="Load grows linearly along a fixed wrench direction" loading="lazy"></figure>
```

```python
def force_cap(u_body):
    return 1.0 / fans.load(u_body, [0, 0, 0])
def torque_cap(axis):
    return 1.0 / fans.load([0, 0, 0], axis)
```

Normalize the supplied direction first. Zero direction is undefined for a capacity calculation; guard against division by zero. For +X, unit load $0.331486/0.06=5.52476$, capacity $1/5.52476=0.181003$ N.

## 22. Derive the force envelope

For a pure force with fixed body-frame components and zero geometric-centre torque, all eight sign combinations exist. One fan's signs match all nonzero components, another opposes all. The matching fan receives the sum of the three weighted magnitudes, while the opposing fan is idle. Thus

$$
\mathrm{load}(F,0)=\frac{w_x|F_x|+w_y|F_y|+w_z|F_z|}{0.06}.
$$

This is a weighted L1 constraint. For a unit direction $u$, the pure-force capacity is

$$
f_{cap}(u)=\frac{0.06}{w_x|u_x|+w_y|u_y|+w_z|u_z|}.
$$

```{raw} html
<figure class="m27-figure"><img src="../_static/images/module-2.7/force-envelope.svg" alt="Pure-force allocator envelope: XY slice" loading="lazy"></figure>
```

In the XY plane at a 45° direction, $u=(1/\sqrt2,1/\sqrt2,0)$, capacity is approximately 0.090831 N. For the 3D equal diagonal $(1,1,1)/\sqrt3$ it is 0.072914 N. The weakest direction over all unit 3D directions follows Cauchy–Schwarz:

$$
\min f_{cap}=\frac{0.06}{\sqrt{w_x^2+w_y^2+w_z^2}}=0.070992\ \mathrm N.
$$

It occurs where absolute unit components are proportional to the weights, approximately $(0.392215,0.713118,0.581059)$. This explains the 0.071 N weak direction reported in Module 2.6.

```{raw} html
<iframe class="m27-frame" title="Directional force envelope calculator" src="../_static/interactive/module-2.7/envelope-calculator.html" height="850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The diagram is a plane slice, not a picture of the physical sphere. For mixed force and torque all six columns interact, so use the actual allocation load instead of independently applying the pure-axis limits.

## 23. Why planning tests nine attitudes and four signs

The mission planner computes motion in world coordinates, but the fans are in body axes. While the robot turns, the same desired world force rotates through different body directions. Torque signs can likewise add or cancel demands on the same fan.

```{raw} html
<div class="hb-card"><div class="hb-title">Nine attitude samples × four sign cases = 36 evaluations</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">+F, +T</span><p>Sampled at 9 leg attitudes</p></div><div class="hb-panel"><span class="hb-badge green">+F, −T</span><p>Sampled at 9 leg attitudes</p></div><div class="hb-panel"><span class="hb-badge orange">−F, +T</span><p>Sampled at 9 leg attitudes</p></div><div class="hb-panel"><span class="hb-badge red">−F, −T</span><p>Sampled at 9 leg attitudes</p></div></div><p class="hb-caption">Worst evaluated allocation guides planning; sampling is not a continuous proof.</p></div>
```

The supplied `_load_of` evaluates nine attitude samples along a Slerp and four combinations of force/torque signs, a total of 36 evaluated cases. It takes the worst evaluated demand. The sign combinations represent possible phases of acceleration/braking and turning. `_joint_scale` searches for a common scale such that sampled load ≤ 0.8.

With fixed geometry and a wrench that scales homogeneously, direct division by peak load can find the scale; bisection is a flexible implementation when constructing the evaluated commands. Nine samples are not a mathematical guarantee for all intermediate times, disturbances or nonlinear control commands. Runtime limiting provides another protection layer.

## 24. The torque-first runtime limiter

Suppose a command requests more than the planned fan budget. Translation is reduced after first constraining torque:

1. Evaluate torque-only load.
2. If it exceeds $0.6\times0.95=0.57$, scale the requested torque so torque-only load is 0.57.
3. Hold that limited torque and find the largest translation scale between 0 and 1 giving combined load ≤ 0.95.

```{raw} html
<div class="hb-card"><div class="hb-title">Torque-first runtime guard</div><div class="m12-steps"><div class="m12-step"><b class="blue">Torque only</b><br><span class="hb-caption">Compute load</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Cap torque</b><br><span class="hb-caption">≤ 0.57</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Hold torque</b><br><span class="hb-caption">Bisect F scale</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Check output</b><br><span class="hb-caption">≤ 0.95</span></div></div><p class="hb-caption">Final allocation check prevents commanded saturation.</p></div>
```

The source excerpt:

```python
if fans.load([0,0,0], T) > LOAD_MAX*0.6:
    T = [x * (LOAD_MAX*0.6/fans.load([0,0,0],T)) for x in T]
lo, hi = 0.0, 1.0
for _ in range(20):
    mid = 0.5 * (lo + hi)
    if fans.load([x*mid for x in F], T) <= LOAD_MAX:
        lo = mid
    else:
        hi = mid
# The applied force scale must use the feasible lower endpoint.
```

For fixed bounded torque and positive translation scale, each raw demand is affine in that scale (fixed component signs). The peak-minus-minimum is convex. Thus the feasible set from zero scale is an interval; bisection can find its upper end even if load initially decreases due to cancellation. Twenty halvings give a force-scale resolution of about $9.54\times10^{-7}$.

```{raw} html
<iframe class="m27-frame" title="Runtime torque-first allocation limiter" src="../_static/interactive/module-2.7/limiter-calculator.html" height="1050" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

For example the veer command with zero torque can be scaled by $0.95/1.556979\approx0.610156$, delivering roughly $(0.061016,0.061016,0)$ N instead of losing the forward component. At this scale requested direction is preserved in force; CG bias and physical dynamics still apply. Attitude has priority but torque is itself capped to reserve translation authority. The 60% policy is an engineering choice.

## 25. Read the code in the order the robot executes it

```python
FMAX = 0.06
KJ = 4.082482905
N_SAT = 4
CG = [0.001489, 0.001363, 0.000249]

ARM = [_cross([p[i]-CG[i] for i in range(3)], v)
       for p, v in zip(POS, VEC)]

def allocate(F, T):
    y = list(F) + list(T)
    f = []
    for wp, wm in zip(WP, WM):
        f.append(sum(wp[k]*y[k] if y[k] > 0 else wm[k]*-y[k]
                     for k in range(6)))
    m = min(f)
    return [x-m for x in f]

def load(F, T):
    return max(allocate(F, T)) / FMAX

def wrench_of(fan_forces):
    F = [sum(f*v[k] for f,v in zip(fan_forces,VEC)) for k in range(3)]
    T = [sum(f*a[k] for f,a in zip(fan_forces,ARM)) for k in range(3)]
    return F, T
```

These excerpts match the supplied teaching source structure. `ARM` is calculated at import; `WP`/`WM` are the selected signed columns. `allocate` converts the wrench into forces; `load` measures headroom; `wrench_of` sums the contributions back to a CG wrench.

```{raw} html
<div class="hb-card"><div class="hb-title">One wrench goes through the simulator</div><div class="m12-steps"><div class="m12-step"><b class="blue">allocate</b><br><span class="hb-caption">WP/WM − min</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">load</b><br><span class="hb-caption">Peak / FMAX</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">saturate</b><br><span class="hb-caption">Protection</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">wrench_of</b><br><span class="hb-caption">Sum F and T</span></div></div><p class="hb-caption">Force rotates to world; torque stays body (Module 2.6).</p></div>
```

In `ib2sim.command`, the source counts requests with at least four demands above FMAX and stores the protected force vector. During `step`, fan lag/noise generates realised `ff` and

```python
Fb, Tb = fans.wrench_of(ff)
Fw = g.q_rotate(self.q, Fb)
```

World force and body torque then enter Module 2.6's dynamics. The source reports a physical/plugin hard cap at 0.06 N; the earlier offline `step` excerpt clips negative noisy thrust but does not show a post-noise upper clamp. Verify actual plugin/simulator implementation rather than assuming they are identical.

## 26. W6 to P1: why a hand-back created a shove

In the source-reported W6 runs, v2.0 handed control back mid-leg once in each web run: Normal 15.8 s, Hard 37.5 s and Very hard leg 9. On Very hard, an approximately 174 mN extra body +X push appeared in the first second of the problematic leg.

The real astronaut monitoring Int-Ball2 is shown for operational context, not a photograph of the W6 simulated event.

The team considered a competing publisher hypothesis and a saturation hypothesis. The reported P1 bag inspection found only `/krpc_user` and `/ctl_only` publishing `/ctl/wrench`; their own fan-mode peak duty was 0.975 with no reported saturation. This rules against an additional web-only publisher in the inspected data and points toward a post-handoff cause. A publisher list alone cannot prove all message timing or arbitration behaviour.

If fans 4–7 (1-based 5–8) are full and all others off,

$$
F=0.06(4a,0,0)=(0.18100326,0,0)\ \mathrm N.
$$

That is **181.003 mN**, close to the inferred 174 mN, a difference of 7.0 mN (~3.87%). The corresponding CG torque is approximately $(0,-0.0451,+0.2467)$ mN·m.

```{raw} html
<div class="hb-card"><div class="hb-title">W6 source-reported push vs predicted four-fan signature</div><div class="m12-barlabel"><span>Predicted +X</span><b>181.0 mN</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><div class="m12-barlabel"><span>Inferred extra +X</span><b>174 mN</b></div><div class="m12-track"><div style="background:#d97706;width:96.13%"></div></div><p class="hb-caption">Difference ≈ 7 mN (3.87%); supports the handoff hypothesis.</p></div>
```

This signature, the log evidence and the `STOP_MOVING` handoff hypothesis support a plausible mechanism: handing back a moving robot can provoke a large braking request, trigger protection and produce an unintended body-axis push. Fan lag, finite-difference inference, concurrent commands and other disturbances affect the numerical comparison. This is source-reported evidence, not proof that no alternative mechanism is possible.

## 27. The fixes: protect the actuator budget and release at rest

```{raw} html
<div class="hb-card"><div class="hb-title">Release only after the robot has stabilised</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge red">Moving handoff</span><p>Residual linear/angular speed<br>Receiver requests strong brake<br>Protection can distort wrench</p></div><div class="hb-panel"><span class="hb-badge green">Brake then release</span><p>Keep guarded command authority<br>Verify rest &amp; spin contract<br>Hand back once stabilised</p></div></div><p class="hb-caption">Conceptual control contract; verify thresholds against project code.</p></div>
```

- Keep the runtime load ceiling ≤0.95 for final commanded allocation.
- Plan at ≤0.80 on the evaluated sample set, leaving correction headroom.
- Brake to rest before control handoff (`brake_and_release`), and confirm the actual rest/spin conditions of the receiver's contract rather than simply setting the fan command to zero.

The source reports offline Very hard pulse tests improved from 3/10 perfect with seven hand-backs to 10/10 perfect and zero hand-backs. Web W7 onward reportedly had 30/30 Lv3 and zero hand-backs; W12 probe reported `overload_rows=0` and peak duty 0.9750 on three runs.

```{raw} html
<div class="hb-card"><div class="hb-title">Reported redesign outcomes</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge red">Offline v2.0</span><p>3/10 perfect<br>7 hand-backs</p></div><div class="hb-panel"><span class="hb-badge green">Offline v2.1</span><p>10/10 perfect<br>0 hand-backs</p></div><div class="hb-panel"><span class="hb-badge blue">Web W7 onward</span><p>30/30 Lv3<br>0 hand-backs<br>W12: 0 overload rows</p></div></div><p class="hb-caption">Source-reported results; not re-run inside this docs package.</p></div>
```

Those reported results are the evidence supporting the design. The 0.95 bound analytically prevents the specific request threshold when enforced; the source's measurements do not prove every future flight or external controller command is protected. Know exactly where a protection rule is discontinuous, then keep a verified command margin.

## 28. Practical labs — use the equations yourself

### Lab A (required) — Anisotropy by hand

Compute the peak loads for 0.05 N along X and Y. Find the corresponding full-force caps and explain the load difference.

```{raw} html
<iframe class="m27-frame" title="Lab A — directional effort" src="../_static/interactive/module-2.7/lab-a.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B (required) — Prove common-mode neutrality

List the four antipodal pairs. Compute the four centre cross products, sum them, and show the CG term vanishes. Reproduce example A raw and shifted magnitudes, loads, total thrust and X force. Verify the second null vector if you want an extension.

```{raw} html
<iframe class="m27-frame" title="Lab B — common-mode proof" src="../_static/interactive/module-2.7/lab-b.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C (required) — Create the veer

Use $F=(0.10,0.10,0)$ N and zero torque. Compute allocation per fan, count strict exceedances, find survivors and the protected CG wrench. Repeat with pure $F=(0.20,0,0)$. Explain why direction differs in one case and not the other.

```{raw} html
<iframe class="m27-frame" title="Lab C — veer" src="../_static/interactive/module-2.7/lab-c.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D (required) — Duty conversion

Compute $K_J$, the force at duty 0.975, and the exact duty at 95% force. State why the reported value is near rather than exactly equal to the ideal cap. Confirm that both remain below full duty.

```{raw} html
<iframe class="m27-frame" title="Lab D — duty" src="../_static/interactive/module-2.7/lab-d.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E (Python) — Derive the two tables

Run `python tools/fan_labs.py` from the extracted package. The lab reconstructs geometry, computes all centre cross products and CG arms, derives each of the twelve sets and reciprocals, then tests 100 seeded random wrenches scaled to load 0.9. Compare $F$ and $T_{centre}$ to the command, and CG torque against $T_{centre}-CG\times F$. Then compensate the reference explicitly and re-check the ideal result. Project-level verification requires the actual `fans.py` constants.

```{raw} html
<iframe class="m27-frame" title="Lab E — executable test" src="../_static/interactive/module-2.7/lab-e.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F (Python) — Map the limiter cliff

It is misleading to add newtons and newton-metres in an unscaled Euclidean norm. The included lab divides each wrench component by its single-axis cap, then uses this dimensionless relative error:

$$
E(s)=\frac{\|D^{-1}(W_{protected}(s)-W_{raw}(s))\|_2}{\|D^{-1}W_{raw}(s)\|_2}.
$$

Here $D=\mathrm{diag}$ of the six axis caps and $W_{raw}$ denotes the unsaturated allocated CG wrench, including its bias. Choose 5,000 seeded random six-dimensional directions, normalize each to load 1, then find the first load where $E>0.10$. This measures protection distortion, not CG bias or actual navigation error.

```{raw} html
<div class="hb-card"><div class="hb-title">Find the first 10% distortion boundary</div><div class="m12-steps"><div class="m12-step"><b class="blue">Normalize</b><br><span class="hb-caption">Load = 1</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Breakpoints</b><br><span class="hb-caption">60 mN cross</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Measure</b><br><span class="hb-caption">CG error</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">First cross</b><br><span class="hb-caption">Bisect cliff</span></div></div><p class="hb-caption">Zero error at load ≤ 1; watch for discontinuous cliffs.</p></div>
```

Instead of assuming monotonicity and bisecting the entire curve, use the breakpoints where individual requests cross 60 mN. Within each interval the protected result is affine in scale (or constant after the cliff), so the relative error has a norm of the form $\|b/s-a\|$. It is convex in $1/s$; test both interval endpoints and the right-hand jump at a threshold, bisect inside an interval that crosses 10%. Inspect the exact one-sided threshold due to the strict greater-than rule.

```{raw} html
<iframe class="m27-frame" title="Lab F — map the cliff" src="../_static/interactive/module-2.7/lab-f.html" height="180" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Unprotected wrench stays identical for load ≤1. Therefore a **protection-only** 10% distortion boundary cannot be below load 1, contrary to the original source's informal solution. It may be just above 1, or higher in either clipping or cliff regime. A pure-axis command can enter the four-fan branch as soon as load exceeds 1 but preserve direction; its relative magnitude error reaches 10% at load $1/0.9\approx1.11111$. In the mixed veer direction, the 10% threshold is about 1.09252 in gentle clipping, before the four-fan cliff. After the cliff at approximately 1.55 load the error jumps.

```{raw} html
<div class="hb-card"><div class="hb-title">5,000 seeded directions: first &gt;10% distortion (load)</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge green">Minimum</span><p>1.02490<br>No crossing below 1</p></div><div class="hb-panel"><span class="hb-badge blue">Median</span><p>1.11329<br>Model-specific</p></div><div class="hb-panel"><span class="hb-badge orange">Maximum</span><p>1.15970<br>34 cliff intervals</p></div></div><p class="hb-caption">Not a reason to exceed the 0.95 runtime load cap.</p></div>
```

For the included 5,000 directions the first boundaries had min ≈1.02490, median ≈1.11329, max ≈1.15970 under the stated metric and seed. 34 first crossings occurred in cliff intervals (including any direction-preserving transitions). The exact values are specific to the independent model, sampling distribution and error norm; they do not justify operating above 0.95.

## 29. Checkpoint quiz

Try all ten questions before revealing each explanation.

```{raw} html
<iframe class="m27-frame" title="Checkpoint quiz — ten questions" src="../_static/interactive/module-2.7/checkpoint-quiz.html" height="1000" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 30. Quick reference and glossary

```{raw} html
<div class="hb-card"><div class="hb-title">Six allocation relationships to remember</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Allocate &amp; Shift</span><p>fraw = WP y⁺ + WM y⁻<br>f = fraw − min(fraw)</p></div><div class="hb-panel"><span class="hb-badge orange">Duty &amp; Load</span><p>d = √(f / 0.06)<br>load = max(f) / 0.06</p></div><div class="hb-panel"><span class="hb-badge green">Cap</span><p>1 / load(unit dir.)</p></div><div class="hb-panel"><span class="hb-badge red">CG torque</span><p>Tcg = Tcentre − CG × F</p></div></div><p class="hb-caption">Respect units, reference axes and final command limits.</p></div>
```

| Quantity | Value |
|---|---:|
| Fan force cap | 0.06 N |
| Directional force caps X/Y/Z | 0.181003 / 0.099552 / 0.122177 N |
| Torque caps X/Y/Z | 3.0273 / 4.5477 / 8.1904 mN·m |
| Weakest allocator pure-force direction | 0.070992 N |
| Example A load before / after shift | 0.702801 / 0.641754 |
| Exact duty at 95% force | 0.974679 |
| Force at duty 0.975 | 0.0570375 N |
| Example B protected force | (0, 0.099552, 0) N |
| Protection threshold | at least four strictly over 0.06 N |
| Plan / runtime load | 0.80 / 0.95 |
| Torque-only runtime limit | 0.57 |

| Term | Plain English |
|---|---|
| Wrench | Force plus torque |
| Allocation | Convert a wrench into individual thrust magnitudes |
| Sign split | Separate positive and negative requests into nonnegative tables |
| Common mode | Equal thrust from all eight, which generates zero wrench here |
| Null space | Redundant fan-force changes that produce no wrench |
| Duty | Dimensionless drive fraction, squared in the thrust model |
| Clipping | Limit an individual force to its maximum |
| Saturation cliff | Four or more strictly over → top four full, all others off |
| Load | Maximum allocated magnitude divided by force cap |
| Allocator envelope | Set of requests achievable without clipping by this allocator |
| Parasitic torque | CG offset contribution $-CG\times F$ |
| Headroom | Margin between allocated demand and a limit |

## 31. Where are we going next?

```{raw} html
<div class="hb-card"><div class="hb-title">Next: JAXA&#x27;s pipeline &amp; ROS transport (Module 2.8)</div><div class="m12-steps"><div class="m12-step"><b class="blue">Wrench</b><br><span class="hb-caption">Allocated F, T</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">ROS (1.4)</b><br><span class="hb-caption">Topics/actions</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Pipeline (2.8)</b><br><span class="hb-caption">fsm→prop→thr</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Dynamics</b><br><span class="hb-caption">Real motion</span></div></div><p class="hb-caption">Building on Module 1.4 (ROS), Module 2.8 traces every stage from wrench to motion.</p></div>
```

You now have the complete physical stack: robot hardware, frames, vectors, quaternions, aiming, rigid-body dynamics and fan allocation.

Building on **Module 1.4 — ROS in Plain English**, we move next to **Module 2.8 — JAXA's Pipeline: From Wrench to Motion**. Consider the W6 question: our program publishes at 50 Hz while JAXA's controller publishes at 200 Hz. Does faster publishing necessarily mean that publisher wins, or does the subscriber receive interleaved messages under a particular communication policy? What are topics, services and actions, and what roles would they play when asking whether the robot has arrived?

Those are communication-layer questions, not dynamics equations. The next lesson will connect the physical stack to the judge, controller and navigation messages.
