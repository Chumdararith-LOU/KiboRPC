# Module 2.9 — Navigation: the Robot's Delayed, Biased Senses

**Lesson 13 · Master track · 90–120 minutes**

In the last module, we followed a command from the controller through the fans to the physics simulator. Today we follow the information in the opposite direction: from the moving robot back to the controller.

Imagine that you are helping Int-Ball2 fly to a checkpoint. You ask it, "Where are you? How fast are you moving?" Its answer comes from navigation, not from perfect ground truth. It might tell you that it is standing still when it is moving, or moving when it is standing still. Before we can control it, we must understand the measurement.

**Prerequisites:** Modules 2.2 (coordinate frames), 2.6 (dynamics), 3.1–3.2 (ROS topics and the actuator pipeline).

## 0. What you will learn

By the end, you should be able to:

- Separate delay, bias and noise, and choose the right response to each.
- Explain why a known stationary dock is a useful calibration reference.
- Calculate the effect of measurement errors on position, attitude, force, and stillness.
- Understand the two stillness checks and the command-history predictor.
- Distinguish controller estimates from the reported pose used by the scorer.
- Recognize stale navigation and reason about the three timeout policies.
- Trace the actual source logic and test the calculations in a standalone lab.

The project-specific parameters, code excerpts, and L1/E5 observations in this lesson come from the supplied Lesson 13 snapshot (preserved unchanged in the ZIP). The pictures show real equipment; diagrams, numerical models and activities are teaching illustrations, not measured flight trajectories or certification of the official simulator.

## 1. The mystery: why does a stationary robot report movement?

Consider the robot before it starts the mission. It is mechanically held on the dock. Its actual translational velocity is zero. Nevertheless, the navigation message reports something like

$$
v_{\rm nav}=(-5.6,-4.3,+0.24)\ \mathrm{mm/s}.
$$

It looks as though the robot is drifting diagonally backward. But the robot is not moving. The number is a fixed measurement offset: **velocity bias**.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/phantom-speed.svg" alt="Stationary robot, nonzero measurement" loading="lazy"></figure>
```

Why is it roughly the same every run? The supplied simulator mirrors a fixed parameter in its navigation model, not a new random number for every sample. Random noise is added on top. While docked, we have a rare opportunity: we already know the correct velocity, zero. Whatever nonzero velocity remains after averaging is an estimate of the bias.

A simple analogy: place a digital scale on a table with nothing on it. If it reads 0.07 kg every time, the scale is not weighing an invisible object. Its zero is shifted. Tare the scale and use the difference.

The catch is that the bias affects the controller, not just the number on the display. In this lesson we will calculate how 7.06 mm/s of velocity bias can create 49 mN of unwanted force and about 10.6 mm of nominal steady position offset.

## 2. What navigation means inside Kibo

On Earth, a vehicle can use GPS. A wheeled robot can count wheel rotations. Inside a pressurized space-station cabin, a free-flying camera robot cannot rely on either. It estimates its location and motion using the surroundings and motion sensing. Visual features and markers are important reference information.

```{raw} html
<figure class="m33-figure m33-photo"><img src="../_static/images/module-3.3/photos/chessboard-views.jpg" alt="Real camera images of a checkerboard from different angles, an example of calibration using known geometry; not actual Int-Ball2 markers." loading="lazy"><figcaption>Real camera images of a checkerboard from different angles, an example of calibration using known geometry; not actual Int-Ball2 markers. Photo: <a href="https://commons.wikimedia.org/wiki/File:Multiple_chessboard_views.png">Brian moore81</a> · CC BY-SA 4.0 <a href="https://creativecommons.org/licenses/by-sa/4.0/">license</a>; resized preview converted to JPEG; image remains CC BY-SA 4.0.</figcaption></figure>
```

The checkerboard photographs illustrate the general idea of visual calibration against known geometry. They are not Int-Ball2's actual markers. Real visual estimators can have complex calibration, lighting and geometry errors. Our lesson's model deliberately simplifies these into fixed offsets, random jitter and delay.

The ROS topic /sensor_fusion/navigation carries an estimate: position and attitude (quaternion), linear velocity and angular velocity.

```{raw} html
<div class="hb-card"><div class="hb-title">One navigation message carries four quantities</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Position p</span><p>World X, Y, Z · metres</p></div><div class="hb-panel"><span class="hb-badge orange">Attitude q</span><p>Quaternion · body → world</p></div><div class="hb-panel"><span class="hb-badge green">Linear vel. v</span><p>World X, Y, Z · m/s</p></div><div class="hb-panel"><span class="hb-badge red">Angular vel. ω</span><p>Body X, Y, Z · rad/s</p></div></div><p class="hb-caption">Frame convention follows the supplied project snapshot.</p></div>
```

| Field | Meaning | Typical units | Frame under this project convention |
|---|---|---|---|
| Position p | Where the centre is estimated to be | m | World |
| Attitude q | How the robot is oriented | Unit quaternion | Body-to-world orientation |
| Linear velocity v | How fast position changes | m/s | World |
| Angular velocity ω | How fast the body rotates | rad/s | Body |

A message is an observation, not reality. The controller uses it to choose its next action; the judge uses reported pose for assessment. Their two purposes are different.

```{raw} html
<div class="hb-card"><div class="hb-title">The information returns to the controller</div><div class="m12-steps"><div class="m12-step"><b class="blue">Navigation</b><br><span class="hb-caption">Pose + twist</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Controller</b><br><span class="hb-caption">Predict + fix</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Fan pipe</b><br><span class="hb-caption">Motion</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Physics</b><br><span class="hb-caption">New state</span></div></div><p class="hb-caption">New state becomes the next navigation observation.</p></div>
```

## 3. Three errors, three different treatments

Imagine following a GPS route on Earth. The display can be slightly behind, shifted sideways, or jump around even when you are parked.

```{raw} html
<figure class="m33-figure m33-photo"><img src="../_static/images/module-3.3/photos/gps-receiver.jpg" alt="A real vehicle GPS receiver, illustrating that navigation is an estimate; the ISS cabin uses different sensing." loading="lazy"><figcaption>A real vehicle GPS receiver, illustrating that navigation is an estimate; the ISS cabin uses different sensing. Photo: <a href="https://commons.wikimedia.org/wiki/File:GPS_Receiver.JPG">Ankooshgawande</a> · Public domain; resized preview.</figcaption></figure>
```

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/three-errors.svg" alt="Different errors need different treatments" loading="lazy"></figure>
```

| Type | Example | Treatment | What does not work |
|---|---|---|---|
| Delay | Dot shows where you were 0.1 s ago | Predict forward from a timestamp | Simply averaging old readings |
| Bias | All readings shifted left by 5 mm | Calibrate against a known reference | Averaging more biased samples |
| Noise | Readings fluctuate around the same mean | Average / filter; choose sensible windows | Subtracting a different random value as if fixed |

Imagine a clock that is 10 minutes slow, another whose minute hand jumps randomly, and a video feed that arrives 10 seconds late. A single correction cannot fix all three.

For the GPS delay, use speed and known movement to advance the dot. For the offset, compare a stationary known reference. For jitter, combine several observations. These are conceptually different operations.

## 4. Our navigation measurement model

Write the three errors into the equations. For current simulator time t and modeled delay τ:

$$
\begin{aligned}
p_{\rm nav}(t)&=p(t-\tau_d)+b_p+\epsilon_p,\\
v_{\rm nav}(t)&=v(t-\tau_d)+b_v+\epsilon_v,\\
q_{\rm nav}(t)&=q(t-\tau_d),\\
\omega_{\rm nav}(t)&=\omega(t-\tau_d)+\epsilon_\omega.
\end{aligned}
$$

Here each ε represents a zero-mean random error; the given Gaussian standard deviations apply to each axis and each sample in the simplified model.

```{raw} html
<div class="hb-card"><div class="hb-title">How a reported position or velocity is built</div><div class="m12-steps"><div class="m12-step"><b class="blue">Past state</b><br><span class="hb-caption">t − 0.1 s</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Add bias</b><br><span class="hb-caption">Fixed vec.</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="red">Add noise</b><br><span class="hb-caption">Random</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Nav msg</b><br><span class="hb-caption">Reported</span></div></div><p class="hb-caption">Quaternion: delayed, without modeled random attitude error.</p></div>
```

| Parameter | Supplied value |
|---|---|
| Delay τd | 0.1 s |
| Position bias bp | (−2.1, −1.8, −0.07) mm |
| Velocity bias bv | (−5.6, −4.3, +0.24) mm/s |
| Position noise σp | 0.85 mm per axis |
| Velocity noise σv | 1.5 mm/s per axis |
| Angular velocity noise σω | 0.015°/s per axis = 0.0002618 rad/s |
| Quaternion errors | No attitude bias or random attitude noise modeled, but delayed |

The real robot can have attitude error as well. The absence of that term is a modeling assumption, not proof that its attitude sensor is perfect.

### 4.1 Calculate the three-dimensional bias magnitude

For velocity, use the length of the vector, not the sum of its components.

$$
\begin{aligned}
\|b_v\| &= \sqrt{(-5.6)^2+(-4.3)^2+(0.24)^2}\\
&=\sqrt{31.36+18.49+0.0576}\\
&=7.0645\ \mathrm{mm/s}=0.0070645\ \mathrm{m/s}.
\end{aligned}
$$

For position,

$$
\|b_p\|=\sqrt{4.41+3.24+0.0049}=2.7667\ \mathrm{mm}.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Bias components and lengths</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Velocity bias (mm/s)</span><p>X = −5.60, Y = −4.30, Z = +0.24<br>Length = 7.0645 mm/s</p></div><div class="hb-panel"><span class="hb-badge orange">Position bias (mm)</span><p>X = −2.10, Y = −1.80, Z = −0.07<br>Length = 2.7667 mm</p></div></div><p class="hb-caption">Length = square root of sum of squared components.</p></div>
```

The position bias consumes about 2.77/50 × 100 = 5.53% of a 50 mm internal margin. This is a scale comparison, not permission to ignore it near a threshold. The velocity bias is already 70.6% of the fan path's 10 mm/s stillness threshold before noise.

```{raw} html
<iframe class="m33-frame" title="Bias vector magnitude and tolerance share" src="../_static/interactive/module-3.3/bias-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 5. Delay: the robot is not where the message says it is

Suppose the robot cruises at 0.25 m/s and the measurement describes its position 0.1 s ago. It travels 0.25 × 0.1 = 0.025 m during that time, or 2.5 cm.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/delay-distance.svg" alt="At cruise, 0.1 s of delay means 2.5 cm" loading="lazy"></figure>
```

Now assume a constant acceleration along the same direction of 0.034 m/s². The new displacement becomes

$$
\Delta p=v_0\tau_d+\tfrac12 a\tau_d^2
=0.025+0.00017=0.02517\ \mathrm{m}.
$$

That is **25.17 mm**, or 50.34% of the internal 50 mm checkpoint reporting tolerance. The sign and direction depend on the actual movement; this worked example uses collinear positive acceleration.

The robot can also be rotating. If the angular speed is 0.5 rad/s about a fixed axis,

$$
\Delta\theta=0.5(0.1)=0.05\ \mathrm{rad}=\frac{0.05(180)}{\pi}=2.8648^\circ.
$$

That is 47.75% of a 6° internal angular margin.

```{raw} html
<div class="hb-card"><div class="hb-title">Motion over 100 ms vs internal margins</div><div class="m12-barlabel"><span>Position (50 mm)</span><b>50.34%</b></div><div class="m12-track"><div style="background:#2563eb;width:50.34%"></div></div><div class="m12-barlabel"><span>Attitude (6°)</span><b>47.75%</b></div><div class="m12-track"><div style="background:#d97706;width:47.75%"></div></div><p class="hb-caption">Full bar = 100% of each internal tolerance.</p></div>
```

These are not additional rule tolerances. They illustrate why using old state directly can be expensive during movement. A stationary robot has no travel from delay alone; bias and noise can still remain.

```{raw} html
<iframe class="m33-frame" title="Motion during delayed observation" src="../_static/interactive/module-3.3/delay-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 5.1 How does the simulator create a delayed state?

Imagine a security-camera recording. Instead of returning the newest video frame, open the recording from 100 ms earlier.

The simulator stores (time, position, velocity, quaternion, angular velocity) after every 2 ms step. It removes states older than the delay plus 50 ms of slack.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/history-buffer.svg" alt="Keep a rolling history, then look back 100 ms" loading="lazy"></figure>
```

The retained time span is 150 ms. Divide by 2 ms: 75 intervals; typically 75–76 records depending on endpoint inclusion and discrete timing. Look for the newest record whose timestamp is at or before t−0.1. After warmup, that gives an age between 100 and 102 ms (excluding the upper endpoint for uniform time steps). During startup, a target before the oldest entry falls back to the oldest available record; the full history may not exist.

### 5.2 Publication age: the hidden extra delay

The local dry run publishes navigation every 50 ms, nominally 20 Hz. The controller can run faster (50 Hz). It may reuse a message rather than receiving a new pose every control cycle.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/publication-age.svg" alt="A message can be reused before the next arrival" loading="lazy"></figure>
```

If a message arrived at 1.000 s but is used at 1.040 s, it already has 40 ms of extra reuse age, in addition to the 100 ms sensor model delay and any transport/queueing age. In a nominal 50 ms publication interval, up to nearly 50 ms extra reuse is possible. At cruise, 0.25 × 0.05 = 12.5 mm. Missing messages can make it much worse.

A callback arrival timestamp tells us when we received the message, not necessarily when the measurement describes the robot. A valid original measurement timestamp in a common time base would allow better state alignment. Check actual header semantics first; some headers describe publication rather than measurement time.

```{raw} html
<iframe class="m33-frame" title="Modeled sensor age plus arrival and reuse age" src="../_static/interactive/module-3.3/age-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 6. Bias calibration: why the dock matters

### 6.1 One reading, two unknowns

Ignore noise for a moment. Suppose the measured X velocity is +3 mm/s. Is the robot truly moving at +3 with zero bias? Or at +8 with −5 bias? Or standing still with +3 bias? All three give +3.

```{raw} html
<div class="hb-card"><div class="hb-title">Three possibilities produce the same +3 mm/s reading</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Moving</span><p>True: +3<br>Bias: 0<br>Read: +3</p></div><div class="hb-panel"><span class="hb-badge orange">Moving diff.</span><p>True: +8<br>Bias: −5<br>Read: +3</p></div><div class="hb-panel"><span class="hb-badge green">Stationary</span><p>True: 0<br>Bias: +3<br>Read: +3</p></div></div><p class="hb-caption">Known stationary truth separates the two unknowns.</p></div>
```

A single measurement with unknown true velocity cannot uniquely separate velocity and bias. More readings alone are not enough without additional assumptions, models or references. The dock supplies a known reference; it is not mathematically the only possible calibration method.

When the robot is mechanically fixed, vtrue = 0, so:

$$
v_{\rm nav}=0+b_v+\epsilon_v.
$$

Average the observations to estimate bv. We are not accessing secret simulator truth. We are using a physical known state, just as a scale is tared when empty.

```{raw} html
<div class="hb-card"><div class="hb-title">The dock gives a known stationary reference</div><div class="m12-steps"><div class="m12-step"><b class="green">Docked</b><br><span class="hb-caption">True v = 0</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Read v</b><br><span class="hb-caption">Bias+noise</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Average</b><br><span class="hb-caption">Est. bias</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Subtract</b><br><span class="hb-caption">Fixed v</span></div></div><p class="hb-caption">Robot must actually be stationary during sampling.</p></div>
```

### 6.2 Why averaging works for noise, not bias

Take five stationary X readings in mm/s: −5.0, −6.2, −5.5, −4.8, −6.5. Sum = −28.0. Divide by 5 = −5.6. Noise around a fixed mean tends to cancel; the mean itself does not disappear.

$$
\hat b_v=\frac1N\sum_{i=1}^N v_i.
$$

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/sample-mean.svg" alt="Five noisy samples around a fixed bias" loading="lazy"></figure>
```

For independent equal-variance samples, the variance of this mean is σ²/N. Standard error (SE) is σ/√N. This is per component, not a guarantee for the full three-dimensional residual.

| N | Per-axis SE (mm/s) | Nominal time at 20 Hz |
|---:|---:|---:|
| 10 | 0.4743 | 0.5 s |
| 100 | 0.1500 | 5 s |
| 200 | 0.1061 | 10 s |

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/averaging-curve.svg" alt="Independent sample mean gets more precise" loading="lazy"></figure>
```

N=100 gives a comparison of 7.0645/0.15 ≈ 47.1 between bias magnitude and one-axis standard error. The RMS magnitude of a three-axis residual is √3 × 0.15 ≈ 0.260 mm/s under this independent isotropic model. More averaging has diminishing returns, and correlated noise or real dock motion can prevent this ideal improvement.

```{raw} html
<iframe class="m33-frame" title="Stationary calibration precision" src="../_static/interactive/module-3.3/average-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 6.3 How the code collects samples

The supplied fan path keeps up to 200 pre-mission velocity samples. Engagement learns from the latest at most 100 if at least 10 exist. A 100-sample batch spans 99 intervals = 4.95 s from first to last at 20 Hz; roughly 5 s of collection. A very fast startup (<0.5 s) risks too few samples. Normal reported startup 2–12 s allows enough for the minimum check.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/calibration-queue.svg" alt="Keep 200 samples; learn from latest at most 100" loading="lazy"></figure>
```

The pre-mission gate is a practical proxy for docked and still, not a stationarity proof. Check the robot state, distinct fresh messages, the delayed sample's time, and physical constraints. Also inspect reset behavior on repeated engagement: if the running sums are not reset and overlapping samples are reused, they are not new independent data.

### 6.4 Which frame is the bias in?

The project uses world-frame linear velocity, so a world-fixed velocity offset can be subtracted as a fixed triple. If the robot rotates 90° around Z and a vector remains world +X, it appears body −Y, not body +X.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/frame-bias.svg" alt="A world-fixed bias changes body components on yaw" loading="lazy"></figure>
```

A fixed body-sensor bias *could* also be subtracted as a constant in its own frame; a fixed world bias expressed in changing body coordinates must be rotated appropriately. The key is using consistent frames, not that every body-frame bias is impossible to calibrate.

```{raw} html
<iframe class="m33-frame" title="World-fixed bias expressed in rotated body axes" src="../_static/interactive/module-3.3/frame-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 7. Stillness: how do we know we have actually stopped?

Arriving within a checkpoint position tolerance is not the same as being still. If you pass through the centre moving at 0.02 m/s, you will travel 2 cm in one second at the same speed. You could be eligible at one instant but drift during the judge's hold.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/pass-through.svg" alt="Passing the checkpoint is not being still" loading="lazy"></figure>
```

Two paths in the source use different measurements to judge whether the robot is slow.

### 7.1 Fan path: corrected instantaneous velocity

Subtract the estimated bias; measure the length of the corrected linear vector. Also check angular speed.

$$
\|v_{\rm nav}-\hat b_v\| < 0.010\ \mathrm{m/s},
\qquad
\|\omega_{\rm nav}\| < 0.020\ \mathrm{rad/s}.
$$

0.020 rad/s × 180/π = 1.1459°/s. Compare the 10 mm/s linear threshold to σv=1.5 mm/s per axis: 6.67. Compare 1.1459 to 0.015°/s per axis: 76.39. These ratios help choose thresholds, but comparing a vector-norm threshold to per-axis noise is not a probability of passing.

For example, if the reading is (−5.2, −4.8, 0.4) mm/s, subtract the nominal bias (−5.6, −4.3, 0.24). The corrected reading becomes (+0.4, −0.5, +0.16) and its magnitude is 0.660 mm/s. That is comfortably below 10 before accounting for residual calibration error.

### 7.2 JAXA path: infer average motion from two positions

The supplied JAXA path may work after control has been handed back, without using the custom velocity calibration. It takes two reported positions separated by at least 0.5 s, computes the net distance / actual elapsed time, and also checks quaternion angle / actual elapsed time.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/pose-difference.svg" alt="Constant position bias cancels in a difference" loading="lazy"></figure>
```

Think about measuring the length of a pen with a broken ruler: if the left end is at 2 cm and the right at 12 cm, length is 10 cm. It doesn't matter that the ruler starts at 2.

If the fixed X position bias is −2.1 mm, and true positions are 100 and 110 mm, the reported positions are 97.9 and 107.9. Difference = 10 mm, exactly the true difference. At Δ=0.5 s, speed component = 20 mm/s.

$$
\frac{(p_1+b_p)-(p_0+b_p)}{\Delta}=\frac{p_1-p_0}{\Delta}.
$$

Constant position bias cancels. Velocity bias is not involved in this measurement. However, a variable bias or two differently aged measurements may not cancel or align as intended.

### 7.3 Differencing increases noise

Two noisy readings have independent noise terms ε1 and ε0. The noise of their difference has variance σ²+σ²=2σ². Dividing by Δ gives:

$$
\sigma_{\hat v}=\frac{\sqrt2\,\sigma_p}{\Delta}.
$$

With σp=0.85 mm:

- Δ = 0.5 s: √2 × 0.85 / 0.5 = 2.404 mm/s.
- Δ = 0.1 s: 12.021 mm/s.
- Δ = 0.05 s: 24.042 mm/s.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/window-noise.svg" alt="Shorter pose windows amplify measurement noise" loading="lazy"></figure>
```

| Window | Per-axis standard deviation | Ratio 30 mm/s / σ |
|---:|---:|---:|
| 0.5 s | 2.404 mm/s | 12.48 |
| 0.1 s | 12.021 mm/s | 2.50 |
| 0.05 s | 24.042 mm/s | 1.25 |

A short window makes even tiny measurement jumps look like large velocities. A longer window reduces the noise but responds more slowly to actual changes. It can also hide motion that returns to the same position; average displacement is not proof of no motion throughout the interval.

```{raw} html
<iframe class="m33-frame" title="Noise from pose differencing" src="../_static/interactive/module-3.3/window-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

A subtle point: a signed velocity component at rest has mean zero, but the magnitude of a three-dimensional noisy vector is nonnegative. For independent Gaussian components of standard deviation σ, its expected magnitude is σ√(8/π). At 0.5 s that is about 3.84 mm/s, not zero. This distinction matters in Lab E.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/component-vs-norm.svg" alt="Signed components cancel; speeds remain nonnegative" loading="lazy"></figure>
```

### 7.4 Two stillness checks, one purpose

```{raw} html
<div class="hb-card"><div class="hb-title">Two measurements of slow motion</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Fan path</span><p>Bias-subtracted velocity norm<br>Linear &lt; 10 mm/s<br>Angular &lt; 0.02 rad/s</p></div><div class="hb-panel"><span class="hb-badge green">JAXA path</span><p>Reported pose diff / dt<br>Linear &lt; 30 mm/s<br>Angle/dt threshold (unspecified)</p></div></div><p class="hb-caption">JAXA angular limit numeric value is not supplied.</p></div>
```

For the JAXA angle check, use the shortest orientation difference between normalized quaternions (q and −q represent the same orientation), divided by actual dt. The supplied snapshot references STILL_TURN_DEG but does not specify a numeric value; inspect the repo rather than inventing one.

```{raw} html
<iframe class="m33-frame" title="Fan-path stillness vs pose-difference linear test" src="../_static/interactive/module-3.3/stillness-calculator.html" height="920" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 8. Prediction: rebuild the missing tenth of a second

The controller knows what it requested the fans to do in the past. Instead of pretending the delayed pose is current, it starts from the delayed state, then replays a short history of its command-derived accelerations.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/predictor-timeline.svg" alt="Advance delayed state using recorded commands" loading="lazy"></figure>
```

### 8.1 The motion mathematics

For a constant world acceleration a over one segment:

$$
p_{\rm end}=p_{\rm begin}+v_{\rm begin}h+\frac12 ah^2,\qquad
v_{\rm end}=v_{\rm begin}+ah.
$$

The control output is held between updates (zero-order hold, or ZOH). Suppose the current time is 1.00 s, the modeled measurement time is 0.90 s, and command acceleration changes at 0.94 s. Use two segments of 0.04 and 0.06 s. Work in mm and seconds.

Start with p=0, v=250 mm/s. First acceleration a1=34 mm/s².

$$
\begin{aligned}
p_1 &=250(0.04)+0.5(34)(0.04)^2=10.0272\ \mathrm{mm},\\
v_1 &=250+34(0.04)=251.36\ \mathrm{mm/s}.
\end{aligned}
$$

Second acceleration a2=−20 mm/s²:

$$
\begin{aligned}
\Delta p_2 &=251.36(0.06)+0.5(-20)(0.06)^2=15.0456\ \mathrm{mm},\\
p_2&=10.0272+15.0456=25.0728\ \mathrm{mm},\\
v_2&=251.36-20(0.06)=250.16\ \mathrm{mm/s}.
\end{aligned}
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Compute each segment using its own acceleration</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Segment</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Duration</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">End p (mm)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">End v (mm/s)</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Initial</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0 ms</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">250</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">a₁ = +34</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">40 ms</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10.0272</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">251.36</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">a₂ = −20</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">60 ms</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">25.0728</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">250.16</td></tr></tbody></table></div><p class="hb-caption">Acceleration in mm/s²; position relative to start.</p></div>
```

```{raw} html
<iframe class="m33-frame" title="Replay two constant-acceleration intervals" src="../_static/interactive/module-3.3/predictor-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 8.2 Why the history stores post-limit values

Imagine asking a car to accelerate at 10 m/s² when its engine can actually provide only 3 m/s². Predicting with 10 invents motion you never requested from the feasible actuator command.

In the source, the controller stores timestamp, modeled world linear acceleration computed from the post-limit body force, and modeled body angular acceleration. Convert body force into world with the attitude and divide by mass. For rotation in principal inertia axes:

$$
a_w=R(q)F_b/m,\qquad
\alpha_b=I^{-1}(T-\omega\times I\omega).
$$

The cross product is the gyroscopic coupling. Subtract it rather than using T/I blindly. It makes the stored acceleration a better estimate of the rigid-body rate change, provided the model, torque reference and inertia are correct. This is still a command-derived value, not a sensor observation of realized acceleration.

```{raw} html
<div class="hb-card"><div class="hb-title">Remember feasible commands, not wishful requests</div><div class="m12-steps"><div class="m12-step"><b class="blue">PD req</b><br><span class="hb-caption">Desired</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Limiter</b><br><span class="hb-caption">Feasible</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Model</b><br><span class="hb-caption">a, α</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">cmd_hist</b><br><span class="hb-caption">t, a, α</span></div></div><p class="hb-caption">Command-derived acceleration is not measured realized acceleration.</p></div>
```

### 8.3 Clip the history to the relevant interval

The supplied predictor estimates tnav=now−NAV_DELAY and prunes history older than tnav−0.2 s. Walk intervals in time order. For a command active from tc until the next timestamp, integrate only its intersection with [tnav, now]. Use max(tc,tnav) and min(tnext,now); skip empty intervals. Preserve the most recent command at or before tnav if it spans the start. A simple age-based prune may lose that command if held unusually long, so check coverage and ordering.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/interval-clipping.svg" alt="Integrate only the intersection with the replay window" loading="lazy"></figure>
```

For attitude, use body-frame angular velocity to make an incremental quaternion and right-multiply:

$$
q_{\rm end}=\operatorname{normalize}(q_{\rm begin}\otimes \Delta q_b),
\quad \Delta q_b=q(\omega_b,h).
$$

This is exact for constant angular velocity on the segment. With changing angular velocity the source's start-rate update is an approximation. Update ω with the stored body angular acceleration; normalize q to prevent numerical drift.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/quaternion-update.svg" alt="Body-frame rotation increment goes on the right" loading="lazy"></figure>
```

### 8.4 Do the operations in the right order

Correct the velocity bias **before** prediction. Otherwise, the predictor advances position using a velocity that includes a nonexistent movement. For the 7.0645 mm/s bias, that would add approximately 0.706 mm of false displacement over 0.1 s.

```{raw} html
<div class="hb-card"><div class="hb-title">Calibration precedes time extrapolation</div><div class="m12-steps"><div class="m12-step"><b class="blue">Delayed</b><br><span class="hb-caption">p,v,q,ω</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Sub. bias</b><br><span class="hb-caption">v − b̂</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Replay</b><br><span class="hb-caption">History</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Control</b><br><span class="hb-caption">Est. now</span></div></div><p class="hb-caption">Velocity calibration does not automatically remove position bias.</p></div>
```

Note what is *not* corrected by the velocity calibration: the constant position bias is still present in the starting pose. The controller's predicted pose, the raw reported pose, and true pose remain distinct.

## 9. What prediction cannot fix

A replay uses known commands and a model, not perfect realized force. The fan's lag, disturbances, noise, variable attitude and reference/limiter differences can produce residual error. Delayed state estimation errors also survive propagation.

### 9.1 First-order fan lag

Use the planned acceleration a=0.034 m/s², time constant τf=0.01 s, and window h=0.1 s. For a step from zero acceleration, ideal predicted acceleration starts immediately, while actual nominal acceleration is a(1−exp(−t/τf)).

The source's approximate displacement error:

$$
a\tau_f h=0.034(0.01)(0.1)=0.000034\ \mathrm{m}=0.034\ \mathrm{mm}.
$$

For this exact first-order step, integration gives:

$$
\Delta p_{\rm lag}=a\tau_f[h-\tau_f(1-e^{-h/\tau_f})]
=0.03060\ \mathrm{mm}.
$$

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/fan-lag.svg" alt="A first-order fan cannot jump to target immediately" loading="lazy"></figure>
```

### 9.2 An unmodeled disturbance pulse

If an unexpected constant force of 0.14 N acts for 0.1 s from the start of the window, with m=3.216 kg,

$$
\begin{aligned}
a_{\rm pulse} &=0.14/3.216=0.043532\ \mathrm{m/s^2},\\
\Delta v&=0.0043532\ \mathrm{m/s}=4.3532\ \mathrm{mm/s},\\
\Delta p&=\tfrac12a_{\rm pulse}(0.1)^2=0.21766\ \mathrm{mm}.
\end{aligned}
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Example displacement scales (mm)</div><div class="m12-barlabel"><span>Motion corrected</span><b>25.17</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><div class="m12-barlabel"><span>Pulse residual</span><b>0.218</b></div><div class="m12-track"><div style="background:#dc2626;width:1.00%"></div></div><div class="m12-barlabel"><span>Fan lag residual</span><b>0.031</b></div><div class="m12-track"><div style="background:#d97706;width:1.00%"></div></div><p class="hb-caption">Linear scale; lag/pulse values are illustrative, not worst-case bounds.</p></div>
```

Under these examples, the 25.17 mm motion correction is about 116 times the 0.218 mm pulse displacement. This is a comparison, not a guarantee of sub-millimetre prediction error. A disturbance after the measurement's effective timestamp is not predicted unless modeled; a disturbance before that timestamp may already be reflected in the observed state, subject to estimation error. Random fan noise may partly average out, but is not guaranteed to cancel.

```{raw} html
<iframe class="m33-frame" title="Step-lag and unmodeled pulse residuals" src="../_static/interactive/module-3.3/residual-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

A related frequency-domain comparison from Module 2.8: at comparison frequency ω=2.5 rad/s, pure delay contributes ωτd=0.25 rad ≈ 14.324° of phase loss. This frequency is not the 1.2 rad/s natural frequency used for the PD example below; do not interpret it alone as phase margin or stability proof.

## 10. Price of bias: why 7 mm/s is not harmless

A raw bias magnitude of 7.06 mm/s is below the 10 mm/s stillness threshold. In the noiseless case, the instantaneous linear test might pass. But control uses velocity continuously, not only for a pass/fail test.

### 10.1 Where the phantom acceleration comes from

Take a simple PD hover with reference position pref, reference velocity zero, kp=1.44 s⁻², kd=2.16 s⁻¹, m=3.216 kg. These match the source gain example (natural frequency 1.2 rad/s and damping ratio 0.9).

$$
a=k_p(p_r-p)-k_d(v+b_v).
$$

At true rest with position exactly at the reference (for this example ignore position bias, integral and external forces), the true velocity is zero. Therefore the controller incorrectly commands

$$
a_{\rm spur}=-k_db_v,\qquad \|a_{\rm spur}\|=2.16(0.0070645)=0.0152593\ \mathrm{m/s^2}.
$$

The direction is opposite to the measured bias. By Newton's second law,

$$
F_{\rm spur}=3.216(0.0152593)=0.049074\ \mathrm{N}=49.07\ \mathrm{mN}.
$$

```{raw} html
<div class="hb-card"><div class="hb-title">Sensor bias becomes a force command (mN)</div><div class="m12-barlabel"><span>Baseline disturbance</span><b>7 mN</b></div><div class="m12-track"><div style="background:#16a34a;width:12.73%"></div></div><div class="m12-barlabel"><span>Phantom command</span><b>49 mN</b></div><div class="m12-track"><div style="background:#dc2626;width:89.22%"></div></div><p class="hb-caption">m × kd × |bv|; unwanted force points opposite bias.</p></div>
```

Compare 0.01526/0.034≈44.9% of planned acceleration and 49.07/7≈7.0 times the baseline 7 mN disturbance. A small sensor offset becomes a meaningful command because the controller multiplies it by a gain.

### 10.2 Why the robot settles away from the target

In the simplified no-integral model, the robot moves opposite the bias until the spring-like position term balances the false velocity term. At equilibrium:

$$
k_p(p_r-p)=k_db_v,\qquad
\|p_r-p\|=\frac{2.16}{1.44}(7.0645)=10.5968\ \mathrm{mm}.
$$

Equilibrium p−pr points opposite bv. This uses a constant reported-position reference and isolates the velocity effect. If position bias is also present, true position has an additional offset; other disturbances, limits and control terms change the equilibrium.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/pd-balance.svg" alt="At equilibrium the position term balances the bias" loading="lazy"></figure>
```

A simple side-by-side isolated calculation:

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/pd-response.svg" alt="PD hover: displacement magnitude after start" loading="lazy"></figure>
```

10.60/50 × 100 = 21.19% of the 50 mm margin. Calibrating velocity removes the expected bias-induced command under our assumptions; finite-sample errors mean it is not exactly zero in every run.

```{raw} html
<iframe class="m33-frame" title="Velocity bias cost inside an isolated PD hover" src="../_static/interactive/module-3.3/control-price.html" height="870" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### 10.3 Could integral control remove it instead?

The source gives KI=0.4 and an integral acceleration cap I_MAX=0.02 m/s². Since 0.02 > 0.01526, the cap permits a correction as large as the phantom acceleration. If we froze the error at 0.0105968 m, the integral grows at 0.4 × 0.0105968 = 0.0042387 m/s² per second.

$$
t\approx\frac{0.0152593}{0.0042387}=3.6\ \mathrm{s}.
$$

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/integral-cost.svg" alt="Illustrative integral correction at fixed error" loading="lazy"></figure>
```

That is an illustrative fixed-error ramp time, not the true integral settling time, nor a guaranteed 3.6 s delay each leg. In a real closed loop the error changes, integral zone and anti-windup matter, and prior integral state may persist. Calibration removes a known source of persistent error before asking feedback to compensate for it.

## 11. The judge reads reported pose, not predicted truth

The same navigation topic feeds the controller and, in the supplied dry-run design, the judge. The dry-run publisher stores the generated reported position and quaternion as last_nav. This is useful: we can evaluate our internal scorer against the same kind of observation the referee uses.

```{raw} html
<div class="hb-card"><div class="hb-title">Same topic, two different jobs</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Controller</span><p>Correct velocity; predict<br>Choose safe commands</p></div><div class="hb-panel"><span class="hb-badge orange">Scorer / judge</span><p>Use reported p and q<br>Evaluate applicable rules</p></div></div><p class="hb-caption">Same navigation message does not guarantee identical timing or verdicts.</p></div>
```

Two distinct jobs:

- **Controller:** correct velocity bias, replay the modeled delay, calculate commands and keep motion safe.
- **Scorer:** use reported position and quaternion to mirror the judge's pose comparison.

Imagine a competition where both yourself and the judge read the same measuring tape. If you silently replace your ruler's numbers with a private corrected estimate, your calculated verdict may no longer match the referee's.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/judge-boundary.svg" alt="A small reported offset can change a threshold result" loading="lazy"></figure>
```

Example: in one dimension, target at 0, true position +49 mm, reported bias +2.77 mm, no other errors. Reported error becomes +51.77 mm. If our internal 50 mm tolerance is used, reported pose is outside while true is inside. These numbers illustrate a threshold, not the full grade rules.

The position bias magnitude is 5.53% of 50 mm. A 0.1 s source delay under equal fixed delay and comparable clocks can shift the truth interval seen during an ideal one-second hold earlier by 0.1 s. Neither is automatically harmless. Even two subscribers may have different arrival times, dropped samples and sample windows. Alignment with judge measurements is a strong design choice, not a guarantee of identical verdicts without verifying the judge algorithm, timing and conditions.

```{raw} html
<iframe class="m33-frame" title="Reported vs true pose at a threshold" src="../_static/interactive/module-3.3/judge-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 12. Staleness: when information stops coming

Delay is built into every new measurement. Staleness is the time since a new message was received (under the supplied callback convention). If messages stop, freshness gets worse continuously.

```{raw} html
<div class="hb-card"><div class="hb-title">Three receipt-age gates serve different layers</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge red">0.5 s — fan path</span><p>Missing / stale → FanAbort</p></div><div class="hb-panel"><span class="hb-badge orange">1.0 s — template</span><p>Pose helper returns None</p></div><div class="hb-panel"><span class="hb-badge blue">10 s — stock guard</span><p>INVALID_NAV (source E2)</p></div></div><p class="hb-caption">Separate policies; not a safety guarantee up to each timeout.</p></div>
```

| Policy | Threshold | Supplied code behavior |
|---|---:|---|
| Fan path NAV_STALE_S | 0.5 s | Missing or too-old navigation raises FanAbort('navigation stale') |
| User template NAV_STALE_S | 1.0 s | Pose helper returns None |
| Stock controller INVALID_NAV (E2) | 10 s | Source's last-resort invalid-navigation guard |

At 0.25 m/s, 0.5 s without a new receipt adds 125 mm of potential travel at constant speed. This is 2.5 times the 50 mm internal margin and 1.25 times a 100 mm Lv3 radius example. The last measurement itself may already have been 100 ms old, so total state age could be about 0.6 s plus transport. A timeout is a failure-detection policy, not permission to continue blind until it fires.

```{raw} html
<div class="hb-card"><div class="hb-title">At cruise (0.25 m/s), 0.5 s of missing receipts matters</div><div class="m12-barlabel"><span>Internal margin</span><b>50 mm</b></div><div class="m12-track"><div style="background:#16a34a;width:40.00%"></div></div><div class="m12-barlabel"><span>Lv3 radius ex.</span><b>100 mm</b></div><div class="m12-track"><div style="background:#2563eb;width:80.00%"></div></div><div class="m12-barlabel"><span>0.5 s travel</span><b>125 mm</b></div><div class="m12-track"><div style="background:#dc2626;width:100.00%"></div></div><p class="hb-caption">Last pose may already be older when received.</p></div>
```

```{raw} html
<iframe class="m33-frame" title="Unobserved travel after last receipt" src="../_static/interactive/module-3.3/stale-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The source treats stale navigation in the fan path as non-recoverable in that visit (FanAbort default). Brake/hold decisions need trustworthy feedback. Follow the approved safe abort/handoff contract and verify receiver status and freshness; do not assume handing a moving, unobserved robot to another controller is inherently safe.

## 13. Walk through the code, file by file

These excerpts are condensed for learning; the original source snapshot in reference/original-module-3.3.md contains the supplied snippets with their original wording. They are not production code replacements.

### 13.1 ib2sim.py — generate the observation

~~~python
# Keep simulator truth history (each physics step).
self.hist.append((self.t, list(self.p), list(self.v),
                  list(self.q), list(self.w)))
while self.hist and self.hist[0][0] < self.t - self.nav_delay - 0.05:
    self.hist.popleft()

# nav(): choose newest historical state at or before target.
target = self.t - self.nav_delay
rec = self.hist[0]
for r in self.hist:
    if r[0] <= target:
        rec = r
    else:
        break
_, p, v, q, w = rec
p = [p[i] + self.pos_bias[i] + self.rng.gauss(0, 0.00085)
     for i in range(3)]
v = [v[i] + self.vel_bias[i] + self.rng.gauss(0, 0.0015)
     for i in range(3)]
w = [w[i] + self.rng.gauss(0, math.radians(0.015))
     for i in range(3)]
return p, v, q, w
~~~

The position and velocity are delayed and noisy with fixed bias. The quaternion is delayed without added orientation noise in this model.

### 13.2 user_template.py + fanmode.py — collect stationary samples

~~~python
# Callback (pre-mission gate).
if not self.__mission_started:
    self.__fan.note_velocity([v.x, v.y, v.z])

# fanmode.py
def note_velocity(self, v):
    self.vel_samples.append(list(v))
    while len(self.vel_samples) > 200:
        self.vel_samples.popleft()

# engage: at most the latest 100, if >=10
if len(self.vel_samples) >= 10:
    for v in list(self.vel_samples)[-100:]:
        self.ctl.learn_bias(v)
~~~

Verify the collection gate against the delayed pose timestamp and stationary reference. The log writes the learned vector in mm/s so we can audit it.

### 13.3 fanctl.py — accumulate a mean

~~~python
def learn_bias(self, nav_v):
    self._bias_n += 1
    self._bias_sum = [self._bias_sum[k] + nav_v[k]
                      for k in range(3)]
    self.vel_bias = [x / self._bias_n for x in self._bias_sum]
~~~

The sum is kept incrementally; each new sample updates the estimate. Ensure reset semantics match whether this is a new stationary calibration or a continuation.

### 13.4 fanmode.py — validate and reorder

~~~python
def _nav(self):
    n = self.get_nav()
    if n is None or rospy.get_time() - n[4] > NAV_STALE_S:
        raise FanAbort('navigation stale')
    p, q, v, w = n[0], n[1], n[2], n[3]
    return p, v, q, w
~~~

The callback tuple is (p,q,v,w,t). The controller tuple is (p,v,q,w). Mixing q and v would produce nonsensical math. Note that freshness here is a receipt-time policy; review clock basis and timestamp monotonicity.

### 13.5 fanctl.py — subtract, then predict

~~~python
p0, v0, q0, w0 = nav
v0 = [v0[k] - self.vel_bias[k] for k in range(3)]
p, v, q, w = self._predict(now, p0, v0, q0, w0)
~~~

A teaching pseudocode version of the interval replay (including explicit clipping and coverage checks):

~~~python
t_nav = now - NAV_DELAY
# hist: sorted, with predecessor covering t_nav
# assert interval coverage and valid timestamps before replay
for i, (tc, a_w, al_b) in enumerate(hist):
    next_tc = hist[i+1][0] if i+1 < len(hist) else now
    dt = min(next_tc, now) - max(tc, t_nav)
    if dt <= 0:
        continue
    p = [p[k] + v[k]*dt + 0.5*a_w[k]*dt*dt
         for k in range(3)]
    v = [v[k] + a_w[k]*dt for k in range(3)]
    wn = norm(w)
    if wn > 0:
        q = q_normalize(q_mul(q, q_from_axis_angle(w, wn*dt)))
    w = [w[k] + al_b[k]*dt for k in range(3)]
~~~

Axis-angle helper must normalize its axis as appropriate. The source uses post-limit wrench estimates and gyroscopic correction (§8). Brake and wrench routines consume the navigation state for control; a stale gate protects the entry path.

### 13.6 user_template.py — alternate stillness check

~~~python
t1, p1, q1 = hist[-1]
old = [h for h in hist if t1 - h[0] >= STILL_WINDOW_S]
# Ensure old exists before use.
t0, p0, q0 = old[-1]
dt = t1 - t0
return (g.distance(p0, p1) / dt < STILL_SPEED
        and g.q_angle_deg(q0, q1) / dt < STILL_TURN_DEG)
~~~

Use actual elapsed time, not simply assume exactly 0.5 s. The distance-based test cancels constant position bias; it does not guarantee no intermediate motion.

### 13.7 dry_run.py — publish and store what the scorer observes

~~~python
np_, nv, nq, nw = self.phys.nav()
self.last_nav = (np_, nq)
# Navigation publication uses navigation fields.
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">Trace the source observation and correction chain</div><div class="m12-steps"><div class="m12-step"><b class="blue">ib2sim</b><br><span class="hb-caption">Delay+bias</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Callback</b><br><span class="hb-caption">Dock samp.</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">fanmode</b><br><span class="hb-caption">Freshness</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">fanctl</b><br><span class="hb-caption">Sub.+pred.</span></div></div><p class="hb-caption">dry_run also stores reported pose for judge-style assessment.</p></div>
```

## 14. Two case studies from the supplied project logs

### 14.1 L1 — the phantom velocity measured at the dock

The supplied lesson reports two local Gazebo runs with learned velocity-bias triples (−7.6, −4.6, +1.1) and (−5.5, −3.9, −1.4) mm/s. These are in the same general range as the nominal vector (−5.6, −4.3, +0.24). They are not identical.

```{raw} html
<div class="hb-card"><div class="hb-title">L1 learned bias: source observations (mm/s)</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Sample</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">X (mm/s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Y (mm/s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Z (mm/s)</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Nominal</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−5.6</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−4.3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+0.24</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">L1 run 1</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−7.6</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−4.6</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">+1.1</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">L1 run 2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−5.5</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−3.9</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">−1.4</td></tr></tbody></table></div><p class="hb-caption">Reported in the supplied lesson; not independently reproduced.</p></div>
```

The source reports 2–4 mm arrival accuracy, better than the isolated 10.6 mm no-calibration equilibrium prediction. This supports the value of calibration, but does not by itself prove that subtraction caused all of the improvement. Real dock motion, observation noise, controller terms and conditions can differ.

The lesson to carry forward: **price an error where it enters the control loop**, not simply by comparing raw numbers. A 7 mm/s error multiplied by kd costs 49 mN before considering other loop effects.

### 14.2 E5, CP2 — real drift is different from bias

The supplied note describes CP2 being reported while the robot glided its last 2 cm at about 2 cm/s, with Lv3 valid and “centering was rising.” At 20 mm/s, 20 mm takes one second at constant speed. That is actual reported motion in the case interpretation, not the stationary bias example.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/e5-glide.svg" alt="E5 CP2: actual movement is not calibration bias" loading="lazy"></figure>
```

Calibration helps distinguish real movement from systematic measurement offset. Stillness and the judge's required hold address actual motion. Do not infer that calibration alone guarantees arrival success.

## 15. Interactive labs

Try these without revealing the solutions, then compare your calculations with the activity. All activities work offline once hosted.

### Lab A — Calculate the phantom speed

Compute the norms of bv and bp and compare with 10 mm/s and 50 mm. Is a pass of the idealized linear stillness test guaranteed under noise?

```{raw} html
<iframe class="m33-frame" title="Lab A — Phantom speed" src="../_static/interactive/module-3.3/lab-a.html" height="300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab B — Price the error in the control law

Use kp=1.44, kd=2.16, m=3.216, KI=0.4. Compute unwanted acceleration, force, equilibrium error and illustrative integral ramp time. Draw the force direction.

```{raw} html
<iframe class="m33-frame" title="Lab B — Control price" src="../_static/interactive/module-3.3/lab-b.html" height="300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab C — Noise, sampling and observation windows

Find standard deviations at 0.5, 0.1 and 0.05 s and compare to 30 mm/s. Find SE for N=10,100,200. Explain the difference between component and norm.

```{raw} html
<iframe class="m33-frame" title="Lab C — Noise" src="../_static/interactive/module-3.3/lab-c.html" height="300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab D — What prediction buys

At 0.25 m/s, 0.034 m/s², 0.5 rad/s and 0.1 s, compute motion correction and margin fractions. Compare lag and 0.14 N pulse residuals. Distinguish these examples from a worst-case bound.

```{raw} html
<iframe class="m33-frame" title="Lab D — Prediction" src="../_static/interactive/module-3.3/lab-d.html" height="300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab E — Python experiment: measure noise and test PD hover

Run tools/navigation_labs.py from the extracted package using Python 3. It uses only the standard library. It generates 200 stationary three-axis samples, computes both signed pose differences and speeds, runs repeated independent bias estimates at different sample counts, then compares one-dimensional PD hover with and without bias subtraction (the scalar axis aligns with the nominal bias; the finite-sample estimate is projected onto it). The seeded output is repeatable, not flight data.

```{raw} html
<figure class="m33-figure"><img src="../_static/images/module-3.3/lab-pd.svg" alt="Lab E: displacement magnitude and expected equilibrium" loading="lazy"></figure>
```

```{raw} html
<iframe class="m33-frame" title="Lab E — Python verification" src="../_static/interactive/module-3.3/lab-e.html" height="300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

### Lab F — Staleness, frames and the judge

Compute unobserved travel after 0.5 s at 0.25 m/s. Rotate the nominal world bias into body coordinates for yaw +90°. Explain the controller/scorer distinction.

```{raw} html
<iframe class="m33-frame" title="Lab F — Staleness, frames and scorer" src="../_static/interactive/module-3.3/lab-f.html" height="300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 16. Checkpoint quiz

Answer each question in your own words first. Reveal an answer only once you've attempted it.

```{raw} html
<iframe class="m33-frame" title="Checkpoint quiz — reveal after answering" src="../_static/interactive/module-3.3/checkpoint-quiz.html" height="1000" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 17. Glossary

| Term | Plain meaning |
|---|---|
| Sensor fusion | Combine observations to estimate motion and pose |
| Delay | How far in the past the observation describes the robot |
| Receipt age / staleness | Time since the message arrived |
| Bias | Systematic offset in a measurement |
| Noise | Random sample-to-sample variation |
| Identifiability | Whether the unknown can be uniquely determined given evidence and assumptions |
| Calibration | Estimate a measurement error against a known reference |
| Standard error | Standard deviation of an estimator such as a sample mean |
| Pose differencing | Estimate average change from two poses |
| Zero-order hold (ZOH) | Hold a modeled value constant between changes |
| Prediction | Propagate a historical estimate forward with a motion model |
| Quaternion | Four-component orientation representation |
| Gyroscopic coupling | Joint effect of angular velocity and inertia on rotation |
| Reported pose | Pose measurement the scorer sees |
| Internal margin | Project-specific threshold used to reserve room before reporting |
| Fail-safe / abort | Controlled response to unavailable trustworthy feedback |

## 18. Remember these three rules

```{raw} html
<div class="hb-card"><div class="hb-title">Choose a different remedy for each error</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge blue">Delay</span><p>Old data<br>Replay to now</p></div><div class="hb-panel"><span class="hb-badge orange">Bias</span><p>Fixed offset<br>Calibrate</p></div><div class="hb-panel"><span class="hb-badge green">Noise</span><p>Random jitter<br>Average / filter</p></div></div><p class="hb-caption">Estimated current state is still not ground truth.</p></div>
```

Delay: extrapolate with known commands, and use valid timestamps. Bias: calibrate using a known reference and consistent frame. Noise: average and choose windows based on uncertainty. None of these makes navigation ground truth.

## 19. Next: Part 3 — Control Systems (and Module 5.1 — Web vs. Local)

We will investigate the web/local differences named by the source: gravity module, keep_pose_release, airflow and real-time factor (RTF).

The supplied lesson reports 22–27 samples during the web judge's nominal one-second hold, and RTF about 0.36. At 30 samples per simulator-second, one wall-second at RTF 0.36 corresponds to 0.36 simulator-second or approximately 10.8 samples, not 22–27. At 30 samples per simulator-second over one simulator-second, approximately 30. At 30 samples per wall-second over one simulator-second, approximately 83.3.

```{raw} html
<div class="hb-card"><div class="hb-title">One second and 30 Hz: which clocks? (samples)</div><div class="m12-barlabel"><span>Wall hold, sim-rate</span><b>10.8</b></div><div class="m12-track"><div style="background:#2563eb;width:12.71%"></div></div><div class="m12-barlabel"><span>Sim hold, sim-rate</span><b>30</b></div><div class="m12-track"><div style="background:#16a34a;width:35.29%"></div></div><div class="m12-barlabel"><span>Sim hold, wall-rate</span><b>83.3</b></div><div class="m12-track"><div style="background:#d97706;width:98.04%"></div></div><p class="hb-caption">RTF = 0.36; nominal intervals, not observed judge counts.</p></div>
```

```{raw} html
<iframe class="m33-frame" title="Hold sampling with separate clock bases" src="../_static/interactive/module-3.3/clock-calculator.html" height="720" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

These simple calculations alone cannot determine the judge's clock basis; endpoint count, actual rate, lost samples and clock definitions matter. Next module, inspect evidence instead of assuming that hold time and sample frequency share a clock.
