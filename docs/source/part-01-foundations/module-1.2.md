# Module 1.2 — The Rules That Dictate Every Design Decision

In Module 1.1, we learned **what Kibo-RPC is, how Int-Ball2 operates, and how the competition calculates its score.**

In this module, we will learn how the judge decides whether the robot has successfully completed a checkpoint, why simply reaching a checkpoint is insufficient, and how these rules influence our software architecture.

The most important principle of this entire module is:

> Reaching a checkpoint, passing a checkpoint, and perfectly passing a checkpoint are three different things.

## 1. Understanding the five personalities of the judge

Imagine you are taking a university photography examination inside the International Space Station.

There are eight examination stations. At each station, you must position yourself correctly, point your camera at a target, and remain stationary.

However, your examiner has five very strict rules.

```{raw} html
<div class="m12-card"><div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg></div><div><b>1. The weakest-link grader</b><p>Your worst measurement determines your entire checkpoint grade.</p></div></div><hr><div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h4l2-3h4l2 3h4v14H4z"/><circle cx="12" cy="13" r="4"/></svg></div><div><b>2. The photo-finish camera</b><p>You must maintain your accuracy for one second, not just one instant.</p></div></div><hr><div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 018 0v3"/></svg></div><div><b>3. The one-shot lock</b><p>Once your grade is accepted, you cannot improve it.</p></div></div><hr><div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3h8v8a4 4 0 01-8 0zM8 5H4v3a4 4 0 004 4M16 5h4v3a4 4 0 01-4 4M12 15v6M7 21h10"/></svg></div><div><b>4. The completionist</b><p>You receive a large bonus only when every checkpoint passes.</p></div></div><hr><div class="m12-person"><div class="m12-iconbox"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 13V8M9 2h6M12 2v3M18 5l2-2"/></svg></div><div><b>5. The stopwatch</b><p>The faster you finish, the more valuable your earned points become.</p></div></div></div>
```

Let's study each of these rules individually.

## 2. Rule 1 — The weakest-link grading system

### 2.1 The three measurements

When Int-Ball2 reaches a checkpoint, the judge evaluates three things:

- **Distance:** Is the robot in the correct position?
- **Centering:** Is the camera pointing directly at the marker?
- **Roll:** Is the camera tilted sideways?

```{raw} html
<div class="m12-card"><div class="m12-title">Distance — Position accuracy</div><img class="m12-diagram" src="../_static/images/module-1.2/distance-position.svg" alt="Top view of Int-Ball2 displaced from the target checkpoint position, illustrating position error distance in centimetres"><p class="m12-caption">Distance measures the error between the robot's actual center and the desired checkpoint.</p><hr><div class="m12-title">Centering — Camera pointing accuracy</div><img class="m12-diagram" src="../_static/images/module-1.2/centering-angle.svg" alt="Top view of the camera line of sight offset from the target centre, illustrating camera centering angle error in degrees"><p class="m12-caption">Even at the correct position, the camera can point in the wrong direction.</p><hr><div class="m12-title">Roll — Camera tilt accuracy</div><img class="m12-diagram" src="../_static/images/module-1.2/roll-tilt.svg" alt="Front view of the camera frame rotated around the viewing axis, illustrating camera roll tilt error in degrees"><p class="m12-caption">The camera can point directly at the marker but still be rotated sideways.</p></div>
```

Think about taking a photograph with your smartphone.

You can stand in the correct location, point your phone directly at a building, but still hold your phone diagonally.

These are three independent measurements.

### 2.2 The grading thresholds

The judge uses the following default thresholds:

| Grade | Distance error | Centering error | Roll error |
|---|---:|---:|---:|
| Lv3 — Excellent | ≤ 10 cm | ≤ 10° | ≤ 10° |
| Lv2 — Good | ≤ 20 cm | ≤ 20° | ≤ 20° |
| Lv1 — Acceptable | ≤ 30 cm | ≤ 30° | ≤ 30° |
| Lv0 — Failed | > 30 cm | > 30° | > 30° |

Notice that **Lv3 is the best grade**, not Lv1.

Also, individual checkpoints can define different thresholds in their JSON specifications. These are the defaults.

### 2.3 How the weakest-link rule works

Suppose your university has three mandatory examinations.

| Subject | Grade |
|---|---|
| Mathematics | A |
| Programming | A |
| Networking | C |

Instead of averaging your grades, the university gives you an overall grade of **C**.

Kibo-RPC works exactly like that.

$$
L=\min(L_{\text{distance}},L_{\text{centering}},L_{\text{roll}})
$$

#### Example 1 — Perfect checkpoint

| Measurement | Value | Grade |
|---|---:|---|
| Distance | 0.04 m | Lv3 |
| Centering | 5° | Lv3 |
| Roll | 3° | Lv3 |

$$
L=\min(3,3,3)=3
$$

Result: **Lv3 — excellent.**

#### Example 2 — Position is excellent, but camera is tilted

| Measurement | Value | Grade |
|---|---:|---|
| Distance | 0.03 m | Lv3 |
| Centering | 2° | Lv3 |
| Roll | 24° | Lv1 |

$$
L=\min(3,3,1)=1
$$

Result: **Lv1.**

#### Example 3 — One measurement fails

| Measurement | Value | Grade |
|---|---:|---|
| Distance | 0.02 m | Lv3 |
| Centering | 31° | Lv0 |
| Roll | 1° | Lv3 |

$$
L=\min(3,0,3)=0
$$

Result: **The entire checkpoint fails.**

It does not matter how excellent the other two measurements are.

### 2.4 Interactive checkpoint grading calculator

Try changing each measurement to see how the judge determines the final grade.

```{raw} html
<iframe class="m12-frame" src="../_static/interactive/module-1.2/grading-calculator.html" title="grading calculator" width="100%" height="550" style="border:0; width:100%;" loading="lazy"></iframe>
```

## 3. How distance error can cause camera angle error

This is one of the more interesting mathematical concepts in this module.

The robot may pass the distance requirement but fail the centering requirement because of the same positioning error.

Imagine the AR marker is 50 cm away from the desired checkpoint.

The robot arrives 9 cm to the right of the correct position without adjusting its camera orientation.

```{raw} html
<div class="m12-card"><img class="m12-diagram" src="../_static/images/module-1.2/sideways-error.svg" alt="Right triangle diagram showing how a 10 centimetre sideways position offset at 1.0 metre target distance creates a 5.7 degree camera centering angle error"><p class="m12-caption">Top view, schematic: the actual camera direction (red) differs from the correct line of sight (blue).</p></div>
```

We can calculate the angle error with basic trigonometry.

$$
\tan(\theta)=\frac{\text{sideways error}}{\text{marker distance}}
$$

Substitute the values:

$$
\tan(\theta)=\frac{0.09}{0.5}=0.18
$$

$$
\theta=\tan^{-1}(0.18)=10.20^\circ
$$

Now evaluate the checkpoint:

| Measurement | Error | Grade |
|---|---:|---|
| Distance | 9 cm | Lv3 |
| Centering | 10.20° | Lv2 |
| Roll | 0° | Lv3 |

$$
\min(3,2,3)=2
$$

**The robot receives Lv2 even though its position is within the Lv3 distance limit!**

### 3.1 More examples

Assuming the camera maintains its original orientation and the sideways error is perpendicular to the marker direction:

| Sideways error | Angle calculation | Centering error | Final grade if roll is perfect |
|---|---|---:|---|
| 2 cm | arctan(0.02/0.5) | 2.29° | Lv3 |
| 5 cm | arctan(0.05/0.5) | 5.71° | Lv3 |
| 8 cm | arctan(0.08/0.5) | 9.09° | Lv3 |
| 9 cm | arctan(0.09/0.5) | 10.20° | Lv2 |
| 10 cm | arctan(0.10/0.5) | 11.31° | Lv2 |
| 20 cm | arctan(0.20/0.5) | 21.80° | Lv1 |

The maximum sideways error that allows 10° of centering error is:

$$
e=0.5\tan(10^\circ)
$$

$$
e=0.08816\text{ m}=8.82\text{ cm}
$$

Although the distance rule allows 10 cm, the centering rule effectively limits the sideways error to approximately 8.82 cm if the robot does not reorient its camera.

### 3.2 The software solution: `aim_from_here`

Instead of always using the checkpoint's predefined orientation, the robot calculates a new camera orientation from its actual position.

```{raw} html
<div class="m12-grid"><div class="m12-panel"><img class="m12-diagram" src="../_static/images/module-1.2/reaim-before.svg" alt="Top view before re-aiming, where the robot is shifted sideways and its camera misses the target centre"><b>Before re-aiming</b><p><span class="m12-badge orange">Potential Lv2</span></p><p class="m12-caption">Camera points in the predefined direction.</p></div><div class="m12-panel"><img class="m12-diagram" src="../_static/images/module-1.2/reaim-after.svg" alt="Top view after re-aiming, where the robot rotates slightly so its camera points directly back at the target centre"><b>After re-aiming</b><p><span class="m12-badge green">Potential Lv3</span></p><p class="m12-caption">Camera points toward the actual marker.</p></div></div>
```

The position of the robot does not change. Instead, it adjusts its orientation to reduce the centering and roll errors.

This is a particularly valuable optimization because we can improve the grade without demanding mathematically perfect positioning.

---

## 4. Rule 2 — The one-second hold

Reaching an accurate position is only half of the problem.

The other half is maintaining that position.

Imagine your professor asks you to demonstrate that you can balance on one leg.

Standing on one leg for a single millisecond proves nothing. You must maintain your balance while your professor observes you.

Kibo-RPC applies the same principle.

### 4.1 How the judge observes the robot

After the robot sends a checkpoint report, the judge evaluates its pose approximately 30 times during the next second.

This is called **30 Hz sampling**.

$$
\text{Sampling interval}=\frac{1}{30}
$$

$$
=0.0333\text{ seconds}=33.3\text{ ms}
$$

The judge records the worst grade across the entire observation period.

```{raw} html
<div class="m12-card"><div class="m12-title">Example A — Successful Lv3 hold</div><div class="m12-samples"><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div></div><div class="m12-barlabel m12-caption"><span>0 seconds</span><span>1 second</span></div><div class="m12-barlabel"><span>All 30 samples are Lv3.</span><span class="m12-badge green">Final: Lv3</span></div><hr><div class="m12-title">Example B — One inaccurate sample</div><div class="m12-samples"><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#eab308"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div></div><div class="m12-barlabel m12-caption"><span>0 seconds</span><span>1 second</span></div><div class="m12-barlabel"><span>29 Lv3 samples + 1 Lv2 sample.</span><span class="m12-badge orange">Final: Lv2</span></div><hr><div class="m12-title">Example C — One failed sample</div><div class="m12-samples"><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#dc2626"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div><div style="background:#16a34a"></div></div><div class="m12-barlabel m12-caption"><span>0 seconds</span><span>1 second</span></div><div class="m12-barlabel"><span>29 Lv3 samples + 1 failed sample.</span><span class="m12-badge red">Final: Failed</span></div><hr><div class="m12-legend"><span><i style="background:#16a34a"></i>Lv3</span><span><i style="background:#eab308"></i>Lv2</span><span><i style="background:#dc2626"></i>Lv0</span></div></div>
```

The important point is that the judge does **not calculate the average**.

Mathematically, if 29 samples are Lv3 and one sample is Lv2, the average would be:

$$
\frac{29(3)+1(2)}{30}
=\frac{89}{30}=2.967
$$

But the judge does not care about 2.967.

It calculates:

$$
\min(3,3,3,\ldots,2,\ldots,3)=2
$$

You receive Lv2.

This means there are actually two weakest-link operations:

- The worst of the three measurements at each instant.
- The worst instant across the entire hold.

## 5. Why reporting at 9 cm is dangerous

Let's revisit the question from Module 1.1.

Suppose the robot is 9 cm away from the checkpoint.

The distance requirement for Lv3 is 10 cm.

Technically, the robot is currently Lv3. But what happens if it is still moving?

### 5.1 Understanding residual velocity

Residual velocity means the robot still has some movement remaining after arriving at its destination.

Imagine riding a bicycle. When you stop pedaling, the bicycle does not immediately stop moving.

The same applies to Int-Ball2, except the robot cannot rely on normal ground friction to stop itself.

Suppose:

- Current distance error: 9 cm
- Outward velocity: 2 cm/s
- Judge observation time: 1 second

The basic formula is:

$$
\text{Final distance}=
\text{Initial distance}+\text{Velocity}\times\text{Time}
$$

$$
d=9+2(1)=11\text{ cm}
$$

| Time after report | Distance | Distance grade |
|---:|---:|---|
| 0.00 s | 9.0 cm | Lv3 |
| 0.25 s | 9.5 cm | Lv3 |
| 0.50 s | 10.0 cm | Lv3 |
| 0.75 s | 10.5 cm | Lv2 |
| 1.00 s | 11.0 cm | Lv2 |

Final judge verdict: **Lv2**, assuming the other measurements are Lv3.

The robot was correct when it reported, but incorrect while being evaluated.

### 5.2 Unsafe versus safe reporting

```{raw} html
<div class="m12-card"><div class="m12-title">Distance error during the judge's hold</div><img class="m12-diagram" src="../_static/images/module-1.2/distance-during-hold.svg" alt="Line graph of position error distance during the one-second hold, starting at 9 centimetres and drifting past the 10 centimetre Lv3 boundary into Lv2"></div>
```

Your team solves this problem by reporting only when the distance error is within **5 cm** and the residual velocity is below **1 cm/s**.

$$
d_{\text{final}}=5+1(1)=6\text{ cm}
$$

That leaves another 4 cm before reaching the Lv3 boundary.

### 5.3 Why not simply use 10 cm?

Because the calculated position is not necessarily the true physical position.

In the competition model, the navigation system has:

- Approximately 0.1 second of measurement delay.
- Approximately 2 mm of position bias.
- Approximately 0.85 mm of sample noise.
- Possible disturbances from simulation gravity pulses and wall collisions.

Consider a deliberately unfavorable example:

| Source of error | Distance |
|---|---:|
| Reported distance | 9.00 cm |
| Motion during the hold | 1.00 cm |
| Navigation delay at 1 cm/s | 0.10 cm |
| Position bias | 0.20 cm |
| Example measurement noise | 0.085 cm |
| Combined distance in this scenario | **10.385 cm** |

The robot could receive Lv2.

Now repeat with a 5 cm initial distance:

$$
5+1+0.10+0.20+0.085=6.385\text{ cm}
$$

Still comfortably inside Lv3.

These are illustrative error additions, not a prediction of the robot's exact error. Real errors can act in different directions, and disturbances can be larger.

**The engineering concept is called a safety margin.**

### 5.4 Interactive one-second hold simulator

Change the initial position and outward speed. Observe whether the robot can maintain Lv3 purely on distance.

```{raw} html
<iframe class="m12-frame" src="../_static/interactive/module-1.2/hold-simulator.html" title="hold simulator" width="100%" height="740" style="border:0; width:100%;" loading="lazy"></iframe>
```

---

## 6. Linear velocity versus angular velocity

This distinction is extremely important in robotics.

**Linear velocity** describes how quickly the robot changes its position.

**Angular velocity** describes how quickly the robot changes its orientation.

```{raw} html
<div class="m12-grid"><div class="m12-panel"><img class="m12-diagram" src="../_static/images/module-1.2/linear-motion.svg" alt="Diagram of linear translational velocity showing the robot body moving through space"><b>Linear motion</b><p>Position changes.</p><p>Unit: m/s</p></div><div class="m12-panel"><img class="m12-diagram" src="../_static/images/module-1.2/angular-motion.svg" alt="Diagram of angular rotational velocity showing the robot spinning in place around its centre"><b>Angular motion</b><p>Orientation changes.</p><p>Unit: rad/s</p></div></div>
```

A robot can be completely stationary in terms of position while still spinning rapidly.

Imagine a spinning basketball. Its center remains in the same place, but its orientation continuously changes.

Checking only linear velocity would incorrectly conclude that the basketball is stationary.

### 6.1 Converting radians to degrees

We know:

$$
\pi\text{ radians}=180^\circ
$$

Therefore:

$$
1\text{ radian}=\frac{180}{\pi}\approx57.296^\circ
$$

Your team's angular velocity threshold is:

```python
SLOW_RADPS = 0.02
```

Convert it:

$$
0.02\times\frac{180}{\pi}=1.146^\circ/\text{s}
$$

This means the robot must rotate slower than approximately 1.15° per second before reporting.

### 6.2 Example — Safe angular velocity

Suppose:

- Initial roll error = 6°
- Angular velocity = 0.02 rad/s
- Hold duration = 1 second

Then:

$$
\theta_{\text{final}}=6+1.146(1)
$$

$$
=7.146^\circ
$$

The robot remains within the 10° Lv3 limit.

It has approximately:

$$
10-7.146=2.854^\circ
$$

of angular margin.

### 6.3 Case study S6 — The spinning robot

Before v2.5, the software checked only linear velocity during settling.

Imagine the robot has:

- Position error = 3 cm
- Linear velocity = 0 m/s
- Initial roll error = 6°
- Angular velocity = 0.25 rad/s

The older controller considers this robot stationary because its linear velocity is zero.

But convert the angular velocity:

$$
0.25\times\frac{180}{\pi}=14.324^\circ/\text{s}
$$

Assuming rotation directly increases the roll error for one second:

$$
\theta_{\text{final}}=6+14.324=20.324^\circ
$$

| Measurement | Initial | After 1 second |
|---|---:|---:|
| Position error | 3 cm | 3 cm |
| Linear velocity | 0 | 0 |
| Roll error | 6° | 20.324° |
| Grade | Lv3 | Lv1 |

**A small correction to the source notes:** It classifies 20.3° as Lv2 in the Lab B solution. Based on the stated default thresholds, 20.3° is actually Lv1. The real S6 experiment reportedly received Lv2, but that does not mean it followed the exact hypothetical constant-rate calculation above.

The software solution remains correct:

```python
SLOW_RADPS = 0.02
```

The robot now checks both types of velocity.

```python
slow = (
    linear_velocity < 0.01
    and angular_velocity < 0.02
)
```

Both must be sufficiently low.

---

## 7. Why the robot waits another 0.3 seconds

Your software uses:

```python
STILL_S = 0.3
```

Why not report immediately when the robot meets every requirement?

Because meeting the requirements momentarily does not necessarily mean the robot has stabilized.

### Analogy — Parking a car

Imagine parking a car inside a small parking space.

At one instant, your car may be perfectly inside the parking space. However, you could still be slowly reversing.

You would not get out of the car until you were certain it had stopped.

The robot applies the same concept.

```{raw} html
<div class="m12-card"><div class="m12-title">Safe reporting timeline</div><img class="m12-diagram" src="../_static/images/module-1.2/settle-timeline.svg" alt="Timeline bar showing the robot settling inside safety limits and waiting 0.3 seconds for consecutive passing samples before reporting"></div>
```

For example:

| Time | Distance | Linear speed | Angular speed | Decision |
|---:|---:|---:|---:|---|
| 5.0 s | 4 cm | 0.008 m/s | 0.015 rad/s | Start settle timer |
| 5.1 s | 4 cm | 0.009 m/s | 0.014 rad/s | Continue waiting |
| 5.2 s | 4 cm | 0.015 m/s | 0.016 rad/s | Reset timer |
| 5.3 s | 4 cm | 0.006 m/s | 0.010 rad/s | Restart timer |
| 5.4 s | 4 cm | 0.005 m/s | 0.009 rad/s | Continue waiting |
| 5.5 s | 4 cm | 0.004 m/s | 0.008 rad/s | Continue waiting |
| 5.6 s | 4 cm | 0.004 m/s | 0.008 rad/s | Send report |

Notice what happened at 5.2 seconds.

The linear velocity exceeded 0.01 m/s, so the entire settle timer was restarted.

The conditions must remain true **continuously**, not merely become true for a short moment.

### 7.1 Complete reporting conditions

| Requirement | Maximum permitted by the judge for Lv3 | Our controller's preferred limit |
|---|---:|---:|
| Distance error | 10 cm | 5 cm |
| Centering error | 10° | 6° |
| Roll error | 10° | 6° |
| Linear velocity | No separate threshold stated | Below 1 cm/s |
| Angular velocity | No separate threshold stated | Below 0.02 rad/s |
| Pre-report settling | Not required by judge | 0.3 seconds |
| Post-report hold | 1 second | Maintain control |

The velocity and settling requirements are **our own software safeguards**, not additional official grading criteria.

This is how engineers design a robust system: they impose stricter internal requirements than the external minimum acceptance criteria.


## 8. Navigation bias — Why the robot cannot always trust its sensors

This section is particularly relevant to your robotics and ROS experience from BlindSense.

Imagine a digital weighing scale that always adds 2 kg to your actual weight.

| Actual weight | Sensor reading |
|---:|---:|
| 0 kg | 2 kg |
| 50 kg | 52 kg |
| 60 kg | 62 kg |

The scale has a systematic measurement error called **bias**.

The navigation system of Int-Ball2 has a similar problem.

According to the experiment measurements in this module, its velocity bias is approximately:

$$
b=(-5.6,-4.3,0.2)\text{ mm/s}
$$

These represent errors along the X, Y and Z axes.

### 8.1 Calculating the total velocity bias

We use the Euclidean norm:

$$
\|b\|=\sqrt{b_x^2+b_y^2+b_z^2}
$$

Substitute the values:

$$
=\sqrt{(-5.6)^2+(-4.3)^2+(0.2)^2}
$$

$$
=\sqrt{31.36+18.49+0.04}
$$

$$
=\sqrt{49.89}=7.06\text{ mm/s}
$$

Therefore, a perfectly stationary robot might report a speed of approximately 7.06 mm/s.

Our reporting threshold is 10 mm/s.

The bias alone consumes approximately:

$$
\frac{7.06}{10}\times100=70.6\%
$$

of the allowed velocity threshold.

That is a significant problem.

### 8.2 Solution 1 — Bias subtraction

Suppose the navigation system reports:

$$
v_{\text{measured}}=(-3.6,-4.3,0.2)
$$

And we already know the bias:

$$
b=(-5.6,-4.3,0.2)
$$

Then the estimated actual velocity is:

$$
v_{\text{corrected}}=v_{\text{measured}}-b
$$

$$
=(-3.6+5.6,-4.3+4.3,0.2-0.2)
$$

$$
=(2,0,0)\text{ mm/s}
$$

The corrected robot speed is only 2 mm/s.

This is the approach used in the custom fan controller.

### 8.3 Solution 2 — Calculate velocity from position history

Instead of asking the sensor directly how fast the robot is moving, we calculate it ourselves.

Suppose the robot moves along the X-axis:

| Time | Actual position | Measured position with +2 mm bias |
|---:|---:|---:|
| 1.0 s | 1.000 m | 1.002 m |
| 1.5 s | 1.003 m | 1.005 m |

Calculate the velocity from the measured position change:

$$
v=\frac{p_2-p_1}{t_2-t_1}
$$

$$
v=\frac{1.005-1.002}{1.5-1.0}
$$

$$
v=\frac{0.003}{0.5}=0.006\text{ m/s}
$$

The result is 6 mm/s, which matches the actual average velocity.

The constant position bias cancels during subtraction.

This explains why the JAXA autopilot path uses a history of positions to estimate stillness.

However, changing bias and random measurement noise may still introduce errors. A stationary position estimate is not automatically proof of perfect physical stillness.

---

## 9. Rule 3 — The one-shot lock

Imagine submitting a final examination paper.

There are two possible outcomes:

1. The examination office rejects your submission because you forgot to include your student ID. You are allowed to submit again.
2. The examination office accepts your paper and grades it C. You cannot take back the paper and rewrite your answers for an A.

That is how Kibo-RPC checkpoint reporting works.

```{raw} html
<div class="m12-card"><div class="m12-flow"><div class="m12-panel">Report checkpoint</div><span class="m12-arrow">↓</span><div class="m12-panel">Judge evaluates 1 s hold</div><img class="m12-diagram" src="../_static/images/module-1.2/one-shot-branch.svg" alt="Decision branch showing the one-shot lock: accepted grades Lv1 to Lv3 are locked permanently, while Lv0 allows a retry"><div class="m12-grid"><div><div class="m12-panel"><b class="red">Rejected: Lv0</b><p class="m12-caption">Checkpoint not passed</p></div><span class="m12-arrow">↓</span><div class="m12-panel"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 7v5h-5M4 17v-5h5M6 7a7 7 0 0112-1l2 6M18 17a7 7 0 01-12 1l-2-6"/></svg><br><b>Retry allowed</b></div></div><div><div class="m12-panel"><b class="green">Accepted: Lv1–3</b><p class="m12-caption">Checkpoint passed</p></div><span class="m12-arrow">↓</span><div class="m12-panel"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#d97706" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 018 0v3"/></svg><br><b>Grade permanently locked</b></div></div></div></div></div>
```

### 9.1 Example — Failed checkpoint

The robot reports:

- Distance: 32 cm
- Centering: 5°
- Roll: 2°

The result is Lv0.

The robot can reposition itself and try again.

Second attempt:

- Distance: 4 cm
- Centering: 3°
- Roll: 2°

The result is Lv3. Assuming a successful hold, the checkpoint is now permanently accepted.

### 9.2 Example — Accidentally accepted at Lv1

The robot reports:

- Distance: 25 cm
- Centering: 5°
- Roll: 2°

The result is Lv1.

The robot realizes its mistake, moves closer, and tries to report again at Lv3.

The judge rejects the new report because the checkpoint has already been accepted.

The original Lv1 grade remains permanent.

### 9.3 Why Lv1 can be worse than a rejection

| First result | Can retry? | Can eventually achieve Lv3? |
|---|---|---|
| Lv0 | Yes | Yes |
| Lv1 | No | No |
| Lv2 | No | No |
| Lv3 | No | Already achieved |

If sufficient mission time remains, a rejected report can actually be preferable to being permanently accepted at a lower grade.

However, if mission time is nearly exhausted, a lower-grade pass may be strategically valuable because it preserves the completion bonus.

This is why our general reporting policy is:

> Never report prematurely. Make sure the robot is safely within Lv3 before asking the judge to evaluate it.

---

## 10. Rule 4 — The strict completion gate

Remember the scoring formula from Module 1.1:

$$
S=(10N+30G)\left(1+\frac{300-T}{300}\right)
$$

Where:

- $N$: Number of Lv3 checkpoints, including the goal when it qualifies.
- $G$: Completion switch, either 0 or 1.
- $T$: Official finishing time in seconds.

The 30 points are a completion bonus. They are not automatically awarded simply for physically reaching the goal.

### 10.1 Analogy — Collecting eight keys

Imagine a video game with eight keys.

To open a treasure chest containing 30 extra gold coins, you must collect every key.

```{raw} html
<div class="m12-card"><p class="m12-caption">Scenario A — All checkpoints passed</p><div class="m12-keyrow"><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP1</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP2</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP3</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP4</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP5</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP6</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP7</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">Goal</p></div></div><div class="m12-panel"><div class="m12-center green"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="9" width="16" height="4"/><path d="M6 13v8h12v-8M12 9v12M12 9C4 9 5 2 9 4l3 5 3-5c4-2 5 5-3 5z"/></svg><div class="m12-kpi">+30 points</div>Completion bonus unlocked</div></div><hr><p class="m12-caption">Scenario B — One checkpoint skipped</p><div class="m12-keyrow"><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP1</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP2</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP3</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#dc2626" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M9 9l6 6m0-6-6 6"/></svg><p class="m12-caption">CP4</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP5</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP6</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#16a34a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">CP7</p></div><div><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="#9ca3af" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/></svg><p class="m12-caption">Goal</p></div></div><div class="m12-panel"><div class="m12-center"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 018 0v3"/></svg><div class="m12-kpi">0 bonus points</div>Completion bonus locked</div></div></div>
```

You cannot unlock 7/8 of the completion bonus.

It is either the entire 30 points or nothing.

### 10.2 Passed does not mean Lv3

This is an important distinction.

| Checkpoint result | Successfully passed? | Counts toward the known 10-point Lv3 term? |
|---|---|---|
| Lv3 | Yes | Yes |
| Lv2 | Yes | No |
| Lv1 | Yes | No |
| Lv0 | No | No |
| Skipped | No | No |

Lv1 and Lv2 are legitimate successful reports for the completion gate. Their exact point values remain unknown in the team's decoded scoring model.

We should not conclude that these grades are officially worth zero points. We only know they do not contribute to the known Lv3 term.

### 10.3 Compare three scenarios

For this calculation, use the team's simplified scoring model and assume the same finishing time of 180 seconds.

The multiplier is:

$$
M=1+\frac{300-180}{300}=1.4
$$

#### Scenario A — All eight checkpoints at Lv3

$$
B=8(10)+30=110
$$

$$
S=110(1.4)=154
$$

#### Scenario B — Seven Lv3 and one Lv1, all passed

$$
B_{\text{known}}=7(10)+30=100
$$

$$
S_{\text{known}}=100(1.4)=140
$$

The completion bonus is preserved.

#### Scenario C — Seven Lv3 counted and no completion bonus

$$
B=7(10)=70
$$

$$
S=70(1.4)=98
$$

```{raw} html
<div class="m12-card"><div class="m12-title">Score comparison at 180 seconds</div><div class="m12-barlabel"><span>All Lv3</span><b>154 pt</b></div><div class="m12-track"><div style="background:#16a34a;width:100.0%"></div></div><div class="m12-barlabel"><span>One Lv1 pass</span><b>140 pt</b></div><div class="m12-track"><div style="background:#2563eb;width:90.9090909090909%"></div></div><div class="m12-barlabel"><span>Incomplete mission</span><b>98 pt</b></div><div class="m12-track"><div style="background:#d97706;width:63.63636363636363%"></div></div><p class="m12-caption">Uses the known scoring model, excluding any unconfirmed Lv1 points.</p></div>
```

Skipping a checkpoint is enormously expensive.

There is also an important counting detail: under the strict goal rule, missing an ordinary checkpoint can cause the goal itself to be unvalidated. The planner's usual 7-versus-8 scoring example assumes seven Lv3 checkpoints are counted. If the goal's Lv3 points are also lost in a particular run, the penalty can be larger.

---

## 11. Rule 5 — The stopwatch

You have a total mission budget of 300 seconds.

The earlier you finish, the higher your score multiplier becomes.

$$
M=1+\frac{300-T}{300}
$$

### 11.1 Understanding the multiplier

| Finish time | Time remaining | Multiplier | Perfect Normal score |
|---:|---:|---:|---:|
| 0 s (theoretical) | 300 s | 2.00 | 220 |
| 60 s | 240 s | 1.80 | 198 |
| 120 s | 180 s | 1.60 | 176 |
| 150 s | 150 s | 1.50 | 165 |
| 180 s | 120 s | 1.40 | 154 |
| 240 s | 60 s | 1.20 | 132 |
| 300 s | 0 s | 1.00 | 110 |

```{raw} html
<div class="m12-card"><img class="m12-diagram" src="../_static/images/module-1.2/score-time-chart.svg" alt="Line chart of perfect mission score versus mission duration from 0 to 300 seconds for Normal 8-checkpoint, Hard 10-checkpoint, and Very hard 12-checkpoint courses"></div>
```

The relationship is linear. Every additional second costs the same number of points, provided the base score does not change.

### 11.2 How valuable is one second?

Expand the score formula:

$$
S=B\left(2-\frac{T}{300}\right)
$$

$$
S=2B-\frac{BT}{300}
$$

The change in score per second is:

$$
\frac{dS}{dT}=-\frac{B}{300}
$$

For a perfect Normal run:

$$
B=8(10)+30=110
$$

$$
\frac{110}{300}=0.3667\text{ points/second}
$$

| Time saved | Normal | Hard | Very hard |
|---:|---:|---:|---:|
| 1 s | 0.367 pt | 0.433 pt | 0.500 pt |
| 5 s | 1.83 pt | 2.17 pt | 2.50 pt |
| 10 s | 3.67 pt | 4.33 pt | 5.00 pt |
| 30 s | 11.00 pt | 13.00 pt | 15.00 pt |
| 60 s | 22.00 pt | 26.00 pt | 30.00 pt |

This is why the team spends considerable engineering effort optimizing movement, turning, settling and reporting.

Little improvements accumulate.

For example, suppose we optimize the software to save two seconds per checkpoint on a Very hard course.

$$
12\times2=24\text{ seconds saved}
$$

$$
24\times0.5=12\text{ additional points}
$$

Without changing the robot's hardware, the team gains 12 points.

---

## 12. When does the stopwatch actually start?

This is where the competition becomes more complicated.

In the team's notes, there is a discrepancy between the rulebook and the observed web simulator behavior.

- **Rulebook:** Timer starts when undocking is completed.
- **Observed web simulator:** Timer starts when the Mission Start event is received.

These events may happen at different times.

```{raw} html
<div class="m12-card"><div class="m12-title">Example mission timeline</div><img class="m12-diagram" src="../_static/images/module-1.2/mission-clock.svg" alt="Timeline comparing the official rulebook mission clock from undock to finish against the observed web simulator timing window"></div>
```

Assume a perfect Normal mission.

Under the rulebook clock:

$$
S=110\left(1+\frac{300-262}{300}\right)
$$

$$
S=123.93
$$

Under the observed web clock:

$$
S=110\left(1+\frac{300-250}{300}\right)
$$

$$
S=128.33
$$

The difference is:

$$
128.33-123.93=4.40\text{ points}
$$

But the larger danger is not losing those 4.4 points directly. It is that the planner might incorrectly believe there is insufficient time to visit another checkpoint.

That is exactly what happened in the W4 experiment.

### 12.1 Hard stops

Our robot does not wait until exactly 300 seconds to stop its mission.

The code sets internal deadlines:

```python
HARD_STOP_S = 285
GOAL_HARD_STOP_S = 294
```

| Internal deadline | Purpose |
|---|---|
| 285 seconds | General mission cutoff, allowing time for final operations |
| 294 seconds | Extended allowance for completing the goal |
| 300 seconds | Official mission time limit |

Since ROS communication, movement, server responses and judge evaluation can all introduce delays, relying on the absolute deadline would be dangerous.

These are internal time-management safeguards. The exact treatment of the clock in the official preliminary round still requires clarification according to the supplied module.

---

## 13. The finish-then-hold optimization

The final checkpoint has a special evaluation process.

Normally, you would expect the robot to:

1. Reach the goal.
2. Hold still.
3. Finish the mission.

However, the web scorer reportedly records the official finishing time immediately when it receives `mission_finished`.

The goal's one-second judge evaluation happens afterward.

This allows a different order.

```{raw} html
<div class="m12-card"><div class="m12-title">Traditional order</div><div class="m12-steps"><div class="m12-step"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21C7 15 4 12 4 8a8 8 0 0116 0c0 4-3 7-8 13z"/><circle cx="12" cy="8" r="2"/></svg><div>Arrive safely</div></div><span class="m12-right">→</span><div class="m12-step"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 13V8M9 2h6M12 2v3M18 5l2-2"/></svg><div>Extra hold</div></div><span class="m12-right">→</span><div class="m12-step"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 22V3m0 0c6-5 9 5 16 0v12c-7 5-10-5-16 0"/></svg><div>Finish</div></div></div><p class="m12-caption">The extra pre-finish wait consumes score-clock time.</p><hr><div class="m12-title">Optimized order</div><div class="m12-steps"><div class="m12-step"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21C7 15 4 12 4 8a8 8 0 0116 0c0 4-3 7-8 13z"/><circle cx="12" cy="8" r="2"/></svg><div>Arrive safely</div></div><span class="m12-right">→</span><div class="m12-step"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 22V3m0 0c6-5 9 5 16 0v12c-7 5-10-5-16 0"/></svg><div>Finish</div></div><span class="m12-right">→</span><div class="m12-step"><svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 13V8M9 2h6M12 2v3M18 5l2-2"/></svg><div>Hold for judge</div></div></div><p class="m12-caption">The observed web score clock stops before the required post-finish evaluation.</p></div>
```

The robot must already be accurately positioned and sufficiently stationary when it sends the finish event.

It then continues actively holding its pose for two seconds to allow sufficient time for the judge's evaluation.

The relevant code is:

```python
self.__finish()

self.__fan.hold(
    fanmode.FINISH_HOLD_S,
    self.__check_abort
)

self.__fan.release()
```

If this saves one second on a perfect Very hard mission, the benefit is:

$$
\Delta S=\frac{150}{300}(1)=0.5\text{ points}
$$

Small improvement, but practically free under the observed web scoring behavior.

It does not eliminate the physical hold requirement, and the same timing behavior should not be assumed for every competition environment without validation.


## 14. Decision calculus — Should the robot prioritize speed or completeness?

Now we get to the most interesting part of the module: making intelligent decisions based on the scoring system.

Imagine you are designing the route planner.

The robot has two options.

- Option A: Skip one checkpoint and finish quickly.
- Option B: Visit every checkpoint and finish more slowly.

Which one should it choose?

### 14.1 Worked example

```{raw} html
<div class="m12-grid"><div class="m12-panel"><b>Plan A — Fast but incomplete</b><img class="m12-diagram" src="../_static/images/module-1.2/route-incomplete.svg" alt="Schematic of an incomplete route with a skipped checkpoint that forfeits both the checkpoint points and the 30-point completion bonus"><p class="m12-caption">Time</p><div class="m12-kpi">200 s</div><p class="m12-caption">Final score</p><div class="m12-kpi">93.3 pt</div></div><div class="m12-panel"><b>Plan B — Slower but complete</b><img class="m12-diagram" src="../_static/images/module-1.2/route-complete.svg" alt="Schematic of a complete route visiting every checkpoint and the goal to earn the 30-point completion bonus"><p class="m12-caption">Time</p><div class="m12-kpi">240 s</div><p class="m12-caption">Final score</p><div class="m12-kpi green">132.0 pt</div></div></div>
```

#### Plan A — Seven Lv3 checkpoints, no completion bonus

$$
B_A=7(10)=70
$$

$$
M_A=1+\frac{300-200}{300}=1.3333
$$

$$
S_A=70(1.3333)=93.33
$$

#### Plan B — Eight Lv3 checkpoints with completion bonus

$$
B_B=8(10)+30=110
$$

$$
M_B=1+\frac{300-240}{300}=1.2
$$

$$
S_B=110(1.2)=132
$$

#### Comparison

$$
132-93.33=38.67\text{ points}
$$

Plan B is 40 seconds slower but earns approximately 38.7 more points.

**Being faster does not necessarily mean being better.**

### 14.2 How much is the last checkpoint actually worth?

Suppose the finishing time is 158.16 seconds, as in W12 Normal.

The multiplier is:

$$
M=1+\frac{141.84}{300}=1.4728
$$

An ordinary checkpoint is worth:

$$
10\times1.4728=14.728\text{ points}
$$

The final missing checkpoint unlocks both its own points and the completion bonus.

$$
(10+30)\times1.4728
$$

$$
=58.912\text{ points}
$$

```{raw} html
<div class="m12-card"><div class="m12-title">Marginal value at T = 158.16 seconds</div><div class="m12-barlabel"><span>One second saved</span><b>0.367 pt</b></div><div class="m12-track"><div style="background:#2563eb;width:0.623%"></div></div><div class="m12-barlabel"><span>10 seconds saved</span><b>3.67 pt</b></div><div class="m12-track"><div style="background:#2563eb;width:6.23%"></div></div><div class="m12-barlabel"><span>One additional Lv3</span><b>14.73 pt</b></div><div class="m12-track"><div style="background:#d97706;width:25%"></div></div><div class="m12-barlabel"><span>Last missing checkpoint + bonus</span><b>58.91 pt</b></div><div class="m12-track"><div style="background:#16a34a;width:100%"></div></div></div>
```

That is why the route planner should recognize the special value of completing the final missing checkpoint.

### 14.3 Break-even calculation

Suppose the robot can finish an incomplete Normal mission with seven counted Lv3 checkpoints in 150 seconds.

$$
S_A=70\left(2-\frac{150}{300}\right)
$$

$$
S_A=105
$$

How slowly could we finish a complete mission and still beat 105 points?

$$
110\left(2-\frac{T}{300}\right)>105
$$

Divide both sides by 110:

$$
2-\frac{T}{300}>0.9545
$$

$$
\frac{T}{300}<1.0455
$$

$$
T<313.64\text{ seconds}
$$

But the official maximum is 300 seconds.

Therefore, in this particular example, even finishing the complete mission at 300 seconds would beat the incomplete mission at 150 seconds.

$$
110>105
$$

This demonstrates how powerful the completion bonus is.

### 14.4 Interactive mission strategy calculator

Experiment with two different mission plans.

```{raw} html
<iframe class="m12-frame" src="../_static/interactive/module-1.2/mission-strategy.html" title="mission strategy" width="100%" height="720" style="border:0; width:100%;" loading="lazy"></iframe>
```

---

## 15. Real case study — W4 Normal: How the team lost approximately 35 points

This experiment demonstrates that a robot can fly beautifully and still perform poorly because its planning algorithm makes the wrong decision.

### 15.1 What happened in v1.7?

The robot had a Normal course with eight checkpoints.

However:

- Startup consumed 12 seconds.
- The predicted complete route required 274 seconds.
- The planner incorrectly included startup in the web mission clock.
- The planner applied an additional 5% timing buffer.
- The planner reserved another 15 seconds.

Let's calculate its predicted mission time.

#### Step 1 — Add startup time

$$
274+12=286\text{ seconds}
$$

#### Step 2 — Apply timing buffer

$$
286\times1.05=300.3\text{ seconds}
$$

#### Step 3 — Add reserve

$$
300.3+15=315.3\text{ seconds}
$$

The planner concludes that visiting every checkpoint is impossible.

The final estimate is greater than 300 seconds.

Therefore, the planner decides to skip checkpoint CP11.

*The module lists 314.7 seconds here, but the displayed inputs produce 315.3 seconds. Either way, the planner exceeds its budget threshold.*

### 15.2 What actually happened?

The robot eventually finished with:

- Seven counted Lv3 checkpoints.
- No completion bonus.
- Official finishing time of 225.8 seconds.

Calculate the score:

$$
B=7(10)=70
$$

$$
M=1+\frac{300-225.8}{300}
$$

$$
M=1.24733
$$

$$
S=70(1.24733)=87.31
$$

Final score: **87.3 points.**

Offline replay suggested visiting all eight checkpoints would have required approximately 266 seconds.

Calculate the alternative score:

$$
B=8(10)+30=110
$$

$$
M=1+\frac{300-266}{300}=1.11333
$$

$$
S=110(1.11333)=122.47
$$

Potential improvement:

$$
122.47-87.31=35.16\text{ points}
$$

```{raw} html
<div class="m12-card"><div class="m12-grid"><div class="m12-panel"><div class="m12-caption">Actual W4 score</div><div class="m12-kpi ">87.3 pt</div><div class="m12-caption">7 counted Lv3, no bonus</div></div><div class="m12-panel"><div class="m12-caption">Offline replay estimate</div><div class="m12-kpi green">122.5 pt</div><div class="m12-caption">All 8 Lv3 + bonus</div></div></div><p class="m12-caption">Actual performance</p><div class="m12-track"><div style="width:71.27%;background:#d97706"></div></div><p class="m12-caption">Estimated complete mission</p><div class="m12-track"><div style="width:100%;background:#16a34a"></div></div><div class="m12-title green m12-center">+40.3% potential score improvement</div><p class="m12-caption">The improvement is an offline replay estimate, not a second observed official result.</p></div>
```

### 15.3 The two software design mistakes

#### Mistake 1 — Wrong clock origin

The planner assumed that startup time counted against the official web mission budget.

It was optimizing using the wrong definition of available time.

#### Mistake 2 — Wrong optimization objective

The planner was primarily concerned with fitting as many checkpoints as possible into the time limit.

It failed to account properly for the disproportionate value of completing every checkpoint.

This is the difference between:

```python
maximize(number_of_checkpoints)
```

And:

```python
maximize(mission_score)
```

They are not equivalent.

### 15.4 The v1.8 solution

| Parameter | Before | After |
|---|---|---|
| Clock origin | Start signal | Mission Start |
| Timing padding | 1.05 | 1.03 |
| General reserve | 15 s | 6 s |
| Goal leg factor | — | 1.15 |
| Optimization objective | Checkpoint count | Expected mission score |

The goal leg still receives its own conservative timing factor.

The fundamental lesson is that the objective function and time estimates must match the system's real behavior.

This is not just a robotics concept. It applies to AI, machine learning, cloud resource allocation, logistics and almost every optimization problem.

---

## 16. Understanding the actual source code

Now that we understand the rules, the corresponding code becomes much easier to read.

### 16.1 `scorer.py` — Our own copy of the judge

First, we need to classify a single measurement.

```python
def classify(value, bands):
    for threshold, level in bands:
        if value <= threshold:
            return level

    return 0
```

Example:

```python
distance_bands = [
    (0.10, 3),
    (0.20, 2),
    (0.30, 1)
]

classify(0.15, distance_bands)
```

Execution:

| Iteration | Condition | Result |
|---|---|---|
| 1 | 0.15 ≤ 0.10 | False |
| 2 | 0.15 ≤ 0.20 | True |

The function returns `2`.

Then we classify all three measurements.

```python
distance_level = classify(distance, distance_bands)
center_level = classify(centering, angle_bands)
roll_level = classify(roll, angle_bands)

final_level = min(
    distance_level,
    center_level,
    roll_level
)
```

The purpose of `scorer.py` is to let the robot estimate what grade the judge would award **before submitting a report**.

Think of it as checking your answers with a mock marking scheme before submitting your university exam.

### 16.2 `dry_run.py` — Our simulated judge

The offline simulator reproduces the one-second hold.

```python
worst_level = 3

for sample in pose_samples:
    current_level = evaluate(sample)

    worst_level = min(
        worst_level,
        current_level
    )
```

Example:

```python
pose_levels = [3, 3, 3, 2, 3, 3]

worst_level = 3
```

| Evaluation | Current grade | Stored worst grade |
|---|---:|---:|
| 1 | 3 | 3 |
| 2 | 3 | 3 |
| 3 | 3 | 3 |
| 4 | 2 | 2 |
| 5 | 3 | 2 |
| 6 | 3 | 2 |

The final verdict remains Lv2.

Although the robot recovered afterward, the judge remembers the worst sample.

### 16.3 `fanmode.py` — Decide when it is safe to report

A simplified version of the report safety check:

```python
def is_safe(distance, centering, roll):
    return (
        distance <= 0.05
        and centering <= 6
        and roll <= 6
    )
```

Then we check whether the robot is moving slowly enough.

```python
def is_slow(linear_speed, angular_speed):
    return (
        linear_speed < 0.01
        and angular_speed < 0.02
    )
```

Finally:

```python
if is_safe(distance, centering, roll) and \
   is_slow(linear_speed, angular_speed):

    if settled_duration >= 0.3:
        report_checkpoint()
```

Notice that all the complicated rules we have studied can ultimately be translated into a few Boolean conditions.

### 16.4 `planner.py` — Calculate and maximize mission score

```python
def mission_score(
    n_passed,
    all_passed,
    finish_s
):
    base = 10 * n_passed

    if all_passed:
        base += 30

    multiplier = 1 + (300 - finish_s) / 300

    return base * multiplier
```

Example:

```python
plan_a = mission_score(7, False, 200)
plan_b = mission_score(8, True, 240)

print(plan_a)
print(plan_b)
```

Output:

```text
93.33333333333333
132.0
```

The planner selects Plan B if it is feasible.

### 16.5 How all the files work together

```{raw} html
<div class="m12-card"><div class="m12-flow"><div class="m12-panel"><b><code>planner.py</code></b><p class="m12-caption">Determine the route maximizing score</p></div><span class="m12-arrow">↓</span><div class="m12-panel"><b><code>user_template.py</code></b><p class="m12-caption">Coordinate the mission</p></div><span class="m12-arrow">↓</span><div class="m12-panel"><b><code>fanmode.py</code></b><p class="m12-caption">Move, aim and stabilize the robot</p></div><span class="m12-arrow">↓</span><div class="m12-panel"><b><code>scorer.py</code></b><p class="m12-caption">Predict checkpoint grade</p></div><span class="m12-arrow">↓</span><div class="m12-panel"><b>Report checkpoint</b><p class="m12-caption">Only after safe and stable conditions</p></div><span class="m12-arrow">↓</span><div class="m12-grid"><div class="m12-panel"><b><code>dry_run.py</code></b><p class="m12-caption">Offline simulated judge</p></div><div class="m12-panel"><b>JAXA judge</b><p class="m12-caption">Official environment</p></div></div></div></div>
```

---

## 17. Lab A — Hand-grading checkpoints

Try each exercise yourself before revealing its solution.

```{raw} html
<iframe class="m12-frame" src="../_static/interactive/module-1.2/lab-a.html" title="lab a" width="100%" height="1000" style="border:0; width:100%;" loading="lazy"></iframe>
```

## 18. Lab B — Calculating the drift budget

### Exercise 1

Initial distance:

$$
d_0=0.06\text{ m}
$$

Residual speed:

$$
v=0.01\text{ m/s}
$$

After one second:

$$
d=0.06+0.01(1)=0.07\text{ m}
$$

Answer: **Lv3**, assuming accurate orientation and constant outward velocity.

### Exercise 2

Initial distance:

$$
d_0=0.09\text{ m}
$$

After one second:

$$
d=0.09+0.01=0.10\text{ m}
$$

Answer: **Lv3 in the ideal calculation, but with zero remaining safety margin.**

Any additional positive distance error can demote the checkpoint.

### Exercise 3

Initial roll:

$$
\theta_0=6^\circ
$$

Angular velocity:

$$
\omega=0.02\text{ rad/s}
$$

Convert:

$$
0.02\times57.296=1.146^\circ/\text{s}
$$

After one second:

$$
\theta=6+1.146=7.146^\circ
$$

Answer: **Lv3.**

### Exercise 4

Angular velocity:

$$
\omega=0.25\text{ rad/s}
$$

Convert:

$$
0.25\times57.296=14.324^\circ/\text{s}
$$

After one second:

$$
\theta=6+14.324=20.324^\circ
$$

Answer: **Lv1** under the stated default thresholds and worst-direction constant-rate assumption.

The constant preventing this situation is:

```python
SLOW_RADPS = 0.02
```

---

## 19. Lab C — Compare three competing strategies

Consider a Normal course with eight checkpoints.

| Strategy | Grade | Time |
|---|---|---:|
| A | All eight Lv3 | 250 s |
| B | Seven counted Lv3, incomplete | 210 s |
| C | All eight Lv1 | 200 s |

### Strategy A

$$
S_A=(80+30)\left(1+\frac{50}{300}\right)
$$

$$
=110(1.1667)=128.33
$$

### Strategy B

$$
S_B=70\left(1+\frac{90}{300}\right)
$$

$$
=70(1.3)=91
$$

Difference:

$$
128.33-91=37.33\text{ points}
$$

Strategy A wins, despite being 40 seconds slower.

### Strategy C

We do not know how many points Lv1 is officially worth.

Let:

$$
x=\text{points per Lv1 checkpoint}
$$

Since all eight checkpoints passed, the 30-point completion bonus is preserved.

$$
S_C=(8x+30)\left(1+\frac{100}{300}\right)
$$

$$
S_C=(8x+30)(1.3333)
$$

For Strategy C to beat Strategy A:

$$
(8x+30)(1.3333)>128.33
$$

Divide both sides by $1.3333$:

$$
8x+30>96.25
$$

$$
8x>66.25
$$

$$
x>8.28125
$$

**Each Lv1 checkpoint would need to be worth more than 8.28 points for the strategy to win.**

```{raw} html
<iframe class="m12-frame" src="../_static/interactive/module-1.2/lv1-strategies.html" title="lv1 strategies" width="100%" height="390" style="border:0; width:100%;" loading="lazy"></iframe>
```

The assumption that Lv1 is worth more than 8.28 points appears strategically unattractive when Lv3 is worth 10 points and Lv1 has significantly looser accuracy requirements. However, the actual value remains unconfirmed.

The team's S1 experiment also found that aiming for Lv1 alone did not sufficiently solve the timing problem on the harder courses investigated.

Therefore, improving control and planning is preferable to deliberately pursuing low grades.

---

## 20. Lab D — Implement the one-second hold in Python

You can implement a simple simulation of the judge in approximately 15 lines of Python.

```python
def classify_distance(distance):
    if distance <= 0.10:
        return 3
    elif distance <= 0.20:
        return 2
    elif distance <= 0.30:
        return 1
    return 0


def hold_verdict(d0, velocity):
    worst = 3

    for i in range(31):
        time = i / 30.0
        distance = d0 + velocity * time
        level = classify_distance(distance)

        worst = min(worst, level)

    return worst
```

This simplified version checks 31 points, including both $t=0$ and $t=1$, with intervals of 1/30 second.

Test the function:

```python
print(hold_verdict(0.05, 0.01))
print(hold_verdict(0.09, 0.02))
print(hold_verdict(0.05, 0.30))
```

Expected output:

```text
3
2
0
```

### Deriving the maximum permissible velocity

Assume:

$$
d_0=0.05\text{ m}
$$

The maximum Lv3 distance is:

$$
d_{\max}=0.10\text{ m}
$$

The one-second hold requirement is:

$$
d_0+vT\leq d_{\max}
$$

Substitute:

$$
0.05+v(1)\leq0.10
$$

$$
v\leq0.05\text{ m/s}
$$

The theoretical limit is 5 cm/s.

However, the actual controller requires less than 1 cm/s.

Its velocity threshold is five times more conservative than the idealized theoretical limit, providing additional tolerance for uncertain measurements and disturbances.

---

## 21. Checkpoint quiz

Test your understanding of the entire module.

```{raw} html
<iframe class="m12-frame" src="../_static/interactive/module-1.2/checkpoint-quiz.html" title="checkpoint quiz" width="100%" height="2000" style="border:0; width:100%;" loading="lazy"></iframe>
```

---

## 22. Final cheat sheet

### Grading rules

| Concept | Formula or rule |
|---|---|
| Lv3 | Error ≤ 10 cm or 10° |
| Lv2 | Error ≤ 20 cm or 20° |
| Lv1 | Error ≤ 30 cm or 30° |
| Lv0 | Exceeds outermost threshold |
| Checkpoint grade | Minimum of distance, centering and roll grades |
| Hold verdict | Minimum grade during one-second observation |
| Re-report | Rejected reports may be retried; accepted reports are locked |
| Completion gate | Every checkpoint must pass and the goal must validate |

### Controller constants

| Constant | Value | Purpose |
|---|---:|---|
| `SAFE_DIST_M` | 0.05 m | Position safety margin |
| `SAFE_ANG_DEG` | 6° | Orientation safety margin |
| `SLOW_MPS` | 0.01 m/s | Maximum permitted settling speed threshold |
| `SLOW_RADPS` | 0.02 rad/s | Maximum permitted settling rotation threshold |
| `STILL_S` | 0.3 s | Pre-report stabilization |
| `FINISH_HOLD_S` | 2 s | Continue actively holding after finishing |
| `GOAL_HARD_STOP_S` | 294 s | Goal completion deadline |

### Essential mathematics

| Concept | Formula |
|---|---|
| Distance error | $\|p-c\|$ |
| Angular offset | $\arctan(e/r)$ for perpendicular sideways error |
| Distance after drift | $d_0+vt$ |
| Radians to degrees | $\theta\times180/\pi$ |
| Estimated velocity | $(p_2-p_1)/(t_2-t_1)$ |
| Base points | $B=10N+30G$ |
| Time multiplier | $M=2-T/300$ |
| Final score | $S=BM$ |
| Value of one second | $B/300$ |
| Marginal ordinary Lv3 value | $10M$ |
| Marginal last checkpoint value | $40M$, when it unlocks the bonus |

## 23. The entire module in one mission

Imagine Int-Ball2 has just arrived at checkpoint 5.

1. The robot calculates its distance from the desired checkpoint.
2. It recalculates the camera orientation using the marker's actual direction.
3. It reduces its position error to within 5 cm.
4. It reduces both angle errors to within 6°.
5. It cancels residual linear and angular movement.
6. It maintains these safe conditions for at least 0.3 seconds.
7. It submits a checkpoint report.
8. It actively maintains its pose throughout the judge's one-second evaluation.
9. The judge accepts the checkpoint at Lv3 and permanently locks it.
10. The robot moves toward the next checkpoint, following the route that maximizes expected mission score.
11. After completing every checkpoint, it safely arrives at the goal and submits Mission Finish.
12. It maintains its goal pose for the final judge evaluation.

That is the fundamental strategy behind this software.

**My main takeaway from this module:** Kibo-RPC is not primarily a racing competition. It is a precision-control, reliability and constrained-optimization competition in which speed provides an additional reward.

The winning robot is not necessarily the robot that flies fastest. It is the robot that achieves the highest expected score by balancing accuracy, completeness, stability, reliability and time.

