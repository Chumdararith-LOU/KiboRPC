# Lesson 26 — Module 6.2: Feedback Control from Zero

In the last lesson, you learned **why to take the wheel** from JAXA's controller.

Now you are holding it. The robot waits for your first order.

In this one, you will learn **what force to send, 50 times a second.**

The most important principle of this module is:

> Follow the plan. Then correct only the surprises.

```{raw} html
<div class="m62-card"><div class="m62-title">Where free-flyers learn to push and stop</div><img class="m62-photo" src="../_static/images/module-6.2/photos/astrobee-granite-lab.jpg" alt="Black and white wide-angle photograph of an Astrobee robot, a cube with two dark side modules, standing in a NASA Ames laboratory built to look like the inside of the space station, with a NASA Silicon Valley banner behind it." loading="lazy"><p class="m62-caption">A real photograph: NASA’s Astrobee in the granite lab at NASA Ames. It is <b>not</b> Int-Ball2, and this lesson’s code was not tested on it. The blue “0” marks a surveyed point. Date not given. From <a href="https://github.com/nasa/astrobee/blob/master/localization/sparse_mapping/images/Point2.jpg">NASA’s Astrobee repository</a> (Apache 2.0).</p></div>
```

**You need:** Modules 6.1 (why we take over), 2.6 (dynamics) and 2.7 (fans).

**Where the numbers come from:** the gains and code excerpts come from the lesson notes. Fan layout, fan lag, noise and delay were checked in JAXA's public simulator code.

The graphs come from a small model built for this lesson. It moves along one line at a time. It is not flight data.

Flight results, such as a saved run or a wobble, are **reported by the notes**. They were not reproduced.

## 1. The problem: a goal is not a force

You know where you want the robot to be.

The fans do not understand places. They understand only **force** and **twist**.

So every 20 milliseconds you must pick six numbers. Three say how to push. Three say how to twist.

```{raw} html
<div class="m62-card"><div class="m62-title">From a goal to a push</div><div class="m62-flow"><div class="m62-panel"><b>Where the plan wants you</b><p class="m62-caption">and where you think you are</p></div><span class="m62-arrow">↓</span><div class="m62-panel"><b>The controller</b><p class="m62-caption">runs every 20 ms</p></div><span class="m62-arrow">↓</span><div class="m62-panel"><b>Three pushes, three twists</b><p class="m62-caption">shared out to eight fans</p></div></div></div>
```

**Your challenge:** the robot sits still, 10 cm beside its line. How hard should you push it back?

Keep your guess. Section 3 answers it.

## 2. Meet the six characters

Imagine you sit in a shopping cart, blindfolded.

A friend can see. Your job is to reach a chalk mark on the floor.

Your friend can help you in six ways.

```{raw} html
<div class="m62-card"><div class="m62-person"><svg class="m62-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14"/></svg><div><b>1. The Map</b><p>Feedforward. Pushes as the plan says.</p></div></div><hr><div class="m62-person"><svg class="m62-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h3l2-6 3 12 3-12 3 12 2-6h2"/></svg><div><b>2. The Spring</b><p>P. Pulls you toward the line.</p></div></div><hr><div class="m62-person"><svg class="m62-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v5M8 7h8v9H8zM12 16v3M9 22h6M12 19v3"/></svg><div><b>3. The Shock Absorber</b><p>D. Resists the wrong speed.</p></div></div><hr><div class="m62-person"><svg class="m62-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 8h14l-2 13H7zM5 8a7 5 0 0114 0"/></svg><div><b>4. The Bucket</b><p>I. Remembers a steady pull.</p></div></div><hr><div class="m62-person"><svg class="m62-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M19 5a10 10 0 010 14"/></svg><div><b>5. The Brake Curve</b><p>Limits how fast you chase.</p></div></div><hr><div class="m62-person"><svg class="m62-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12a8 8 0 11-3-6M17 2v4h-4"/></svg><div><b>6. The 20 ms Loop</b><p>Puts it all together, 50 times a second.</p></div></div></div>
```

The first four are the **four voices**. The last two keep them honest.

**Where the picture stops:** a real cart slows down by itself. A robot in space does not. If you stop pushing, it keeps going.

## 3. Character 1: The Spring

### 3.1 Picture it

A rubber band ties you to the chalk mark.

Go a little way off. It pulls gently.

Go far off. It pulls hard.

### 3.2 The rule

The distance you are off is called the **error**, $e$.

The spring asks for an acceleration that grows with the error.

$$a = k_p\,e$$

$k_p$ is the **stiffness**. Engineers write it with a second number, $\omega_n$.

$\omega_n$ says how quick the spring is. Bigger means quicker.

$$k_p = \omega_n^2 = 1.2^2 = 1.44$$

**A small correction to the source notes:** the textbook line there calls this result a force. With these gains it is an acceleration. Multiply by the mass, 3.216 kg, to get force.

### 3.3 Work the cases

Now answer the challenge.

$$a = 1.44 \times 0.10 = 0.144\ \text{m/s}^2$$

$$F = 3.216 \times 0.144 = 0.463\ \text{N}$$

The fans cannot do that. Their best pure push is 0.181 N.

| Error | Spring asks | Can the fans? |
|---|---|---|
| 1 cm | 46 mN | **Pass**: any direction |
| 3 cm | 139 mN | **Only near x** |
| 10 cm | 463 mN | **Fail**: no direction |

(1 N is 1000 mN.)

```{raw} html
<div class="m62-card"><div class="m62-title">Small errors fit, big ones do not</div><img class="m62-diagram" src="../_static/images/module-6.2/spring-ask.svg" alt="Three bars of the force a spring of stiffness 1.44 asks for: 46 millinewtons at 1 centimetre, 139 at 3 centimetres and 463 at 10 centimetres. The fans give at most 100 along y and 181 along x." loading="lazy"><p class="m62-caption">Dashed lines: the fans’ best pure push.</p></div>
```

### 3.4 The surprise

**A spring alone never stops.**

It pulls you toward the mark. You arrive at full speed. You fly past by the same distance.

Then it pulls you back. On paper, this goes on for ever.

You need a second voice. It must push against **speed**.

## 4. Character 2: The Shock Absorber

### 4.1 Picture it

You drag your feet on the floor.

The faster the cart rolls, the harder your feet brake.

A car's shock absorber does the same job.

### 4.2 The rule

Take away something that grows with speed, $v$.

$$a = k_p\,e - k_d\,v$$

How much braking is enough? A number called $\zeta$ (zeta) says.

$$k_d = 2\,\zeta\,\omega_n = 2 \times 0.9 \times 1.2 = 2.16$$

Put spring and shock together. You get the classic equation.

$$\ddot{x} + 2\zeta\omega_n\dot{x} + \omega_n^2 x = 0$$

| Symbol | Plain words |
|---|---|
| $x$ | how far you are from the mark |
| $\dot{x}$ | your speed |
| $\ddot{x}$ | your acceleration |

### 4.3 Work the cases

Start at rest, 10 cm off. Try five kinds of braking.

| $\zeta$ | Goes past by | Verdict |
|---|---|---|
| 0 | 10 cm | rings for ever |
| 0.3 | 3.7 cm | wobbles |
| **0.9** | **0.15 mm** | **quick and calm** |
| 1.0 | nothing | calm, a bit slower |
| 2.0 | nothing | sluggish |

```{raw} html
<div class="m62-card"><div class="m62-title">Three kinds of braking</div><img class="m62-diagram" src="../_static/images/module-6.2/damping.svg" alt="Three curves of distance from the mark over 10 seconds, all starting at 10 centimetres. With damping 0.3 the robot swings past to about minus 3.7 centimetres and wobbles. With 0.9 it glides in and settles by about 4 seconds. With 2.0 it creeps in slowly." loading="lazy"><p class="m62-caption">Ideal model, no fan limit.</p></div>
```

### 4.4 The surprise

**The fan lag is not what makes 0.9 behave well.**

The notes say 0.9 acts fully damped because of fan lag and time steps. But 0.9 already passes the mark by only 0.15%.

The fans take about 10 ms to respond. That moves $\zeta$ from 0.900 to 0.904. The 50 Hz steps change just as little.

### 4.5 How long does it take?

**A small correction to the source notes:** they give a rise time of $1.8 / 1.2 = 1.5$ s. That shortcut fits much weaker damping, near $\zeta = 0.5$.

With $\zeta = 0.9$, going from 10% to 90% of the way takes **2.4 s**. Settling within 2% takes **3.9 s**.

Turning uses a quicker spring, $\omega_n = 2.5$. Its times are 1.2 s and 1.9 s.

```{raw} html
<div class="m62-card"><div class="m62-title">How long it really takes</div><img class="m62-diagram" src="../_static/images/module-6.2/rise-time.svg" alt="A curve rising from 0 to 100 percent. It passes 10 percent and reaches 90 percent 2.4 seconds later. A dashed line 1.5 seconds after the 10 percent point shows the shortcut answer, where the curve is only about three quarters of the way." loading="lazy"><p class="m62-caption">Ideal model, one step from rest.</p></div>
```

**A second correction:** the notes say the judge needs 0.3 s of stillness. The judge holds for **1.0 s**. The 0.3 s is your controller's own stillness check, from the last lesson.

These gains belong to this course's controller. JAXA's own are softer: $\omega_n \approx 0.79$ and $\zeta \approx 0.71$.

### 4.6 Play

Make the spring stiffer. Then take away the braking.

```{raw} html
<iframe class="m62-frame" title="Tune the spring and the shock absorber" src="../_static/interactive/module-6.2/spring-damper.html" height="860" loading="lazy"></iframe>
```

## 5. The trick: ask for a speed, not a force

### 5.1 Picture it

Your friend could shout, "Push left, hard!"

Or your friend could shout, "Drift left at 6 cm each second."

The second order is easier to limit. You know what too fast means.

### 5.2 The rule

First, turn the error into a **correction speed**, $v_c$.

$$v_c = \frac{k_p}{k_d}\,e$$

Then push until your speed matches what you want.

$$a = k_d\,(v_r + v_c - v)$$

$v_r$ is the speed the plan asks for. Now expand it, one line at a time.

$$a = k_d\,(v_r - v) + k_d\,v_c$$

$$a = k_d\,(v_r - v) + k_p\,e$$

That last line is the ordinary spring and shock absorber. **Nothing changed.**

What changed is that you can now put a lid on $v_c$.

### 5.3 The code

This is cut down from the notes. The line that sets `n` was missing there.

```python
# simplified from the lesson notes
vc = [kp / kd * (pr[k] - p[k])
      for k in range(3)]
n = norm(vc)              # size of vc
cap = return_speed(pr, p, q)
if n > cap:
    vc = [x * cap / n for x in vc]
a = [ar[k]
     + kd * (vr[k] + vc[k] - v[k])
     + corr[k] for k in range(3)]
```

`p` and `v` are where you are and how fast. `pr`, `vr` and `ar` come from the plan.

### 5.4 Trace one order

You are 10 cm off along x. You already drift back at 2 cm/s.

| Step | Result |
|---|---|
| Ask: $0.667 \times 10$ cm | 6.7 cm/s |
| Lid | 6.0 cm/s |
| $a = 2.16 \times (0.06 - 0.02)$ | 0.086 m/s² |
| Force | 278 mN |
| Fans along x | 181 mN |
| Sent | scaled to 65% |

Even with the lid, this order is too big. A later step shrinks it to fit.

```{raw} html
<div class="m62-card"><div class="m62-title">A lid on the chase</div><img class="m62-diagram" src="../_static/images/module-6.2/vc-lid.svg" alt="Correction speed against error. A dashed line rises steadily to 20 centimetres per second at 30 centimetres. The allowed speed follows it up to 9 centimetres, then stays at 6, and rises a little beyond 17.5 centimetres." loading="lazy"><p class="m62-caption">Zero plan speed.</p></div>
```

### 5.5 The surprise

**The rewrite alone prevents no "derivative kick".**

A kick is a sudden spike in force. It happens when code measures how fast the **error** changes, and the target jumps.

The notes say the speed form stops it. But the two forms give the same number, always. Neither one differences the error.

What softens a jump in the target is the **lid**. A 1 m jump asks for at most 20 cm/s, not 67 cm/s.

### 5.6 Play

```{raw} html
<iframe class="m62-frame" title="Give one order" src="../_static/interactive/module-6.2/one-tick.html" height="860" loading="lazy"></iframe>
```

## 6. Character 3: The Map

### 6.1 Picture it

One driver sees a bend coming and turns early.

Another waits until the car drifts, then corrects.

The first driver has a **map**. Engineers call this **feedforward**.

### 6.2 The rule

The plan already knows the acceleration it needs, $a_r$. Just send it.

$$a = a_r + k_d\,(v_r + v_c - v)$$

The spring only pushes after you fall behind. The map pushes before.

### 6.3 Work the cases

Without the map, you trail by just enough to stretch the spring.

$$\text{lag} = \frac{a_r}{k_p}$$

| Plan's acceleration | You trail by |
|---|---|
| 0.005 m/s² | 3.5 mm |
| 0.010 m/s² | 6.9 mm |
| 0.020 m/s² | 1.4 cm |
| 0.030 m/s² | 2.1 cm |

```{raw} html
<div class="m62-card"><div class="m62-title">What the map is worth</div><img class="m62-diagram" src="../_static/images/module-6.2/map-lag.svg" alt="Distance behind a plan that speeds up at 0.03 metres per second squared, cruises and brakes. Without the plan’s acceleration the robot falls about 2 centimetres behind, catches up, and runs about 2 centimetres ahead while braking. With it the line stays near zero." loading="lazy"><p class="m62-caption">Plan: 1.5 m, top speed 0.2 m/s. No lids.</p></div>
```

### 6.4 The surprise

**"A few millimetres" is true only for a gentle plan.**

At 0.03 m/s², the number used in the notes' own story, you trail by 2.1 cm.

The map gives speed too. Drop that too, with no lid, and you trail a 20 cm/s plan by 30 cm.

With a perfect map and perfect fans, the other voices have nothing to do. Real fans are late and noisy. So the voices stay.

The turning loop has a map too. It is called `alr`.

### 6.5 Play

```{raw} html
<iframe class="m62-frame" title="Follow a moving plan" src="../_static/interactive/module-6.2/map-follow.html" height="700" loading="lazy"></iframe>
```

## 7. Character 4: The Bucket

### 7.1 Picture it

A steady wind pushes your cart.

Your spring holds you a little off the mark. It never quite wins.

So you keep a bucket. Each moment you are off, you pour a drop in.

The fuller the bucket, the harder you lean into the wind.

### 7.2 The rule

$$\text{bucket} = \text{bucket} + e \times dt$$

$$\text{corr} = K_I \times \text{bucket}$$

Engineers call this the **integral** term. $dt$ is one tick, 0.02 s.

### 7.3 Work the case

The notes say a steady 7 mN pull acts on the web simulator.

The spring rests where its force equals that pull.

$$e = \frac{0.007}{1.44 \times 3.216} = 0.0015\ \text{m}$$

That is 1.5 mm.

### 7.4 The surprise

**The 1.5 mm does not grow.**

**A small correction to the source notes:** they say it builds up on longer legs. A steady pull gives a steady offset. Ten legs still give 1.5 mm.

The bucket removes it. The notes give no $K_I$, so this example uses 0.3.

| Time | Spring and shock | With bucket |
|---|---|---|
| 5 s | 1.5 mm | 0.9 mm |
| 10 s | 1.5 mm | 0.18 mm |
| 20 s | 1.5 mm | under 0.01 mm |

```{raw} html
<div class="m62-card"><div class="m62-title">The bucket at work</div><img class="m62-diagram" src="../_static/images/module-6.2/bucket-learn.svg" alt="Distance off the line under a steady 7 millinewton pull. Without the bucket it rises to 1.5 millimetres and stays there. With the bucket it peaks lower and falls to nearly zero by about 20 seconds." loading="lazy"><p class="m62-caption">Model; the gain is our example.</p></div>
```

JAXA's public settings switch the bucket off: $K_I = 0$.

## 8. When the bucket overflows

### 8.1 The failure

Something holds the robot 2 cm off its line for 30 seconds.

The bucket fills and fills. Then the robot is freed.

The bucket is still full. It pushes the robot past the line. This is **windup**.

### 8.2 Three guards

The notes name two. The code has three.

| Guard | Rule |
|---|---|
| Maxed fans | do not pour |
| `I_ZONE_M` | pour only within 5 cm |
| `I_MAX` | adds at most 0.02 m/s² |

The unnamed one is the test `not self.limited`.

0.02 m/s² is 64 mN. It easily beats the 7 mN pull.

### 8.3 Where the lid goes matters

The excerpt hides the line that applies `I_MAX`. There are two ways to write it.

| Lid on | Past the line | Home in |
|---|---|---|
| only what pours out | 1.4 cm | 50 s |
| **the bucket itself** | 1.2 cm | **10 s** |

Home means staying within 2 mm. This uses the example $K_I = 0.3$.

```{raw} html
<div class="m62-card"><div class="m62-title">Where you put the lid</div><img class="m62-diagram" src="../_static/images/module-6.2/windup.svg" alt="Position after being held 2 centimetres off for 30 seconds. Both robots cross the line. With the lid only on the output it stays more than 1 centimetre past for over 40 seconds. With the lid on the bucket it returns to the line within about 10 seconds." loading="lazy"><p class="m62-caption">Held 2 cm off for 30 s, then freed.</p></div>
```

**The surprise: a lid on the output does not stop the filling.** Check which one your file does.

JAXA's own public code, with the bucket switched off, clamps the stored total. That is the second way.

Two more things to remember. Leaving the 5 cm zone **freezes** the bucket. It does not empty it.

And if the wind stops while the bucket is full, you rest up to 1.4 cm off until it drains.

### 8.4 Play

```{raw} html
<iframe class="m62-frame" title="Fill the bucket, then let go" src="../_static/interactive/module-6.2/bucket.html" height="720" loading="lazy"></iframe>
```

## 9. Character 5: The Brake Curve

### 9.1 Picture it

You see a red light far ahead. You can go fairly fast.

As it gets close, you must slow down. Each distance has a top speed.

### 9.2 The rule

To stop in a distance $d$, with braking $a$:

$$v = \sqrt{2\,a\,d}$$

The code keeps 3 cm spare. It promises only a share $\eta$ of the fans' force.

```python
# simplified from the lesson notes
if d <= 0.03:
    return 0.06
a = RET_ETA * force_cap(u) / MASS
v = sqrt(2 * a * (d - 0.03))
return max(0.06, min(0.20, v))
```

`u` is the direction home, seen by the robot. The last line keeps $v$ between 6 and 20 cm/s.

### 9.3 Work one case

A pulse leaves you 50 cm off along y. The fans give 100 mN that way.

The notes give no `RET_ETA`. This example uses 0.4.

$$a = 0.4 \times 0.100 / 3.216 = 0.0124\ \text{m/s}^2$$

$$v = \sqrt{2 \times 0.0124 \times 0.47} = 0.108\ \text{m/s}$$

So the lid opens to 10.8 cm/s. It closes again as you come home.

| Lid | Past the line | Home in |
|---|---|---|
| none | **10.4 cm** | 12.3 s |
| always 6 cm/s | none | 10.0 s |
| **brake curve** | **none** | **8.8 s** |

Here home means staying within 1 cm.

```{raw} html
<div class="m62-card"><div class="m62-title">Knocked 50 cm off</div><img class="m62-diagram" src="../_static/images/module-6.2/knock.svg" alt="Position against time after starting 50 centimetres off the line. With no speed lid the robot shoots about 10 centimetres past. With a fixed 6 centimetres per second it arrives gently. With the brake curve it arrives gently and about a second sooner." loading="lazy"><p class="m62-caption">Along y, 100 mN. Model.</p></div>
```

### 9.4 The surprise

**The robot never tries to stop 3 cm short.**

The lid never drops below 6 cm/s. Near the line, the spring finishes the job.

```{raw} html
<div class="m62-card"><div class="m62-title">The brake curve</div><img class="m62-diagram" src="../_static/images/module-6.2/brake-curve.svg" alt="Speed lid against distance. It is flat at 6 centimetres per second up to 17.5 centimetres, then rises in a gentle curve to 20 centimetres per second at about 1.6 metres. A dashed line for the plain spring climbs far more steeply." loading="lazy"><p class="m62-caption">Never below 6, never above 20 cm/s.</p></div>
```

### 9.5 What the curve cannot do

Promise less braking than you have. In this model, $\eta = 1.0$ passes the line by 1.3 cm. At 1.5 it passes by 8.7 cm.

The notes' pulse is 140 mN. That beats the fans along y and along z.

While such a pulse lasts, you cannot win. The curve only helps you return afterwards.

The notes report that version 2.2 survived a 0.78 m pulse this way. That run was not checked here.

### 9.6 Play

```{raw} html
<iframe class="m62-frame" title="Fly home after a knock" src="../_static/interactive/module-6.2/knock-back.html" height="860" loading="lazy"></iframe>
```

## 10. Character 6: The 20-millisecond Loop

### 10.1 Picture it

A cook follows one short recipe, over and over.

Your `wrench()` function is that recipe. It runs 50 times a second.

### 10.2 One tick

```{raw} html
<div class="m62-card"><div class="m62-title">One tick of wrench()</div><div class="m62-flow"><div class="m62-panel"><b>1. Clean and predict</b><p class="m62-caption">remove speed bias, look 0.1 s ahead</p></div><span class="m62-arrow">↓</span><div class="m62-panel"><b>2. Add the voices</b><p class="m62-caption">map + spring + shock + bucket</p></div><span class="m62-arrow">↓</span><div class="m62-panel"><b>3. Do the turn</b><p class="m62-caption">same idea, with angles</p></div><span class="m62-arrow">↓</span><div class="m62-panel"><b>4. Turn into forces</b><p class="m62-caption">mass × acceleration, robot’s view</p></div><span class="m62-arrow">↓</span><div class="m62-panel"><b>5. Fit the fans</b><p class="m62-caption">shrink if any fan passes 95%</p></div><span class="m62-arrow">↓</span><div class="m62-panel"><b>6. Write down what you sent</b><p class="m62-caption">the predictor reads it next tick</p></div></div></div>
```

The speed sensor reads about 7 mm/s wrong, so you subtract that first.

The position arrives about 0.1 s late, so you predict forward.

### 10.3 Turning works the same way

Turning has its own spring and shock, with $\omega_n = 2.5$.

$$k_p = 6.25 \qquad k_d = 4.5$$

Its lid is 0.2 rad/s. It acts only when the angle error passes 8.3°.

### 10.4 The extra twist

A spinning body can swing its own axis. You cancel that in advance.

$$T = I\,\alpha + \omega \times I\omega$$

**A small correction to the source notes:** the second part is a twist (a torque), not a force.

In JAXA's controller settings, the three inertia values are equal. Then this term is **exactly zero**.

Their simulator model uses slightly unequal values. At 0.2 rad/s the term is under 0.00003 N·m, which is tiny.

### 10.5 Remember what you really sent

The fans may not manage your order. Then `_limit` shrinks it.

Record the shrunk order, not the wish. The predictor believes that record.

In Section 5 you wished for 0.086 m/s² and sent 0.056.

$$(0.086 - 0.056) \times 0.1 = 0.003\ \text{m/s}$$

Record the wish, and your predicted speed is off by 3 mm/s.

### 10.6 One small wrinkle

The excerpt rotates the plan's turn speed, `wr`, into the robot's view. It does not rotate `alr`.

With a 5° angle error, about 9% of `alr` points the wrong way. That is small, but worth a look.

## 11. The case study: the orbit

### 11.1 What happened

The notes tell this story about version 2.0.

A pulse knocked the robot off. It came back, then circled the line slowly. The error stayed near 4 cm. The judge gave Lv2.

The notes blame the 10 ms fan lag and 20% noise. The fix was two lids. The orbit vanished in version 2.1.

The title calls it the v2.1 orbit. The text puts it in v2.0.

### 11.2 Do the sums

**Step 1.** The speed lid acts only beyond this distance.

$$0.06 / 0.667 = 0.09\ \text{m}$$

A 4 cm orbit never reaches 9 cm.

**Step 2.** The turn lid acts only beyond 8.3°.

**Step 3.** To wobble for ever, this spring and shock needs a delay of **0.57 s**. The fan lag is 0.01 s.

**Step 4.** In the model, with lag and noise, the wobble stays under 1 mm. It is the same with and without lids.

**Step 5.** The report limit for Lv3 is 10 cm. A 4 cm error alone would not give Lv2.

```{raw} html
<div class="m62-card"><div class="m62-title">Can lag make an orbit?</div><img class="m62-diagram" src="../_static/images/module-6.2/orbit.svg" alt="Position against time from 4 centimetres off. With a 10 millisecond lag and noise the robot returns and stays on the line. With an extra 0.8 second delay it keeps wobbling by a few centimetres." loading="lazy"><p class="m62-caption">One-axis model with noise. Starts 4 cm off.</p></div>
```

### 11.3 The surprise

**The stated cause does not produce the symptom.**

This does not mean the orbit never happened. It means its cause is **not yet known**.

| The claim | What the sums show |
|---|---|
| 10 ms lag made it | needs about 57 times more delay |
| The speed lid fixed it | the lid never acts at 4 cm |
| It cost a level | 4 cm is still inside Lv3 |

The lids do help with **big** knocks. You saw that in Section 9.

### 11.4 What to check in the logs

1. How old is the position when the order goes out?
2. Was the predictor switched on?
3. Which gains were really running?
4. What was the angle error at the report?
5. Was the speed bias removed?

For example, 0.8 s of extra delay gives a 2.6 cm wobble here. Lids do not change it.

Two mistakes to avoid, by name:

- **Naming a cause without testing it.**
- **Trusting a fix that cannot touch the symptom.**

### 11.5 Play

```{raw} html
<iframe class="m62-frame" title="Try to make an orbit" src="../_static/interactive/module-6.2/orbit.html" height="820" loading="lazy"></iframe>
```

## 12. Four short labs

```{raw} html
<iframe class="m62-frame" title="Four short labs" src="../_static/interactive/module-6.2/labs.html" height="900" loading="lazy"></iframe>
```

## 13. Checkpoint quiz

```{raw} html
<iframe class="m62-frame" title="Checkpoint quiz" src="../_static/interactive/module-6.2/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 14. Cheat sheet

**Rules**

1. The map says what the plan needs.
2. The spring pulls toward the line.
3. The shock absorber resists wrong speed.
4. The bucket removes a steady offset.
5. The lid limits how fast you chase.
6. Record what you really sent.

**Numbers**

| Name | Value |
|---|---|
| Loop rate | 50 Hz |
| Position $k_p$, $k_d$ | 1.44, 2.16 |
| Turning $k_p$, $k_d$ | 6.25, 4.5 |
| Speed lid | 0.06 to 0.20 m/s |
| Turn-rate lid | 0.2 rad/s |
| Bucket zone, limit | 5 cm, 0.02 m/s² |
| Brake spare | 3 cm |

**Formulas**

| Use | Formula |
|---|---|
| Gains | $k_p=\omega_n^2$, $k_d=2\zeta\omega_n$ |
| Lag without map | $a_r / k_p$ |
| Offset from a push | $F / (m\,k_p)$ |
| Brake curve | $\sqrt{2ad}$ |

**The whole module as one mission**

1. Read the sensors and remove the speed bias.
2. Predict 0.1 s ahead.
3. Ask the plan where you should be.
4. Send the plan's acceleration.
5. Add spring and shock, under the lid.
6. Add the bucket, if close and not maxed out.
7. Do the same for turning.
8. Turn force into the robot's view.
9. Shrink to fit the fans.
10. Record what you sent.

**Glossary**

| Word | Meaning |
|---|---|
| Error | gap between plan and robot |
| Wrench | force and twist together |
| Feedforward | pushing from the plan |
| Feedback | pushing from the error |
| Damping | braking that grows with speed |
| Integral | the bucket |
| Windup | an overfilled bucket |
| Saturation | fans at their limit |

## 15. Next: where does the plan come from?

Your loop needs a plan every tick: `pr, vr, ar, qr, wr, alr`.

The notes call these six numbers. They are six items, holding 19 numbers.

In Module 6.3 you will meet the `Leg` class. It makes those items, moving and turning together.

**Carry this question with you:** a move takes 15 s and a turn takes 5 s. How do you make both finish at the same moment?
