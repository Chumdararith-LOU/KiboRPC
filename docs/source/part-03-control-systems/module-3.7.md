# Module 3.7 — Braking and Handover

In the last lesson, the braking curve brought the robot back to its line.

Now it must **stop**. Sometimes to fly again, sometimes to give the robot away.

In this lesson, you will learn **how quiet is quiet enough, and who the answer is for.**

The most important principle of this module is:

> Stop only as well as the next step needs.

```{raw} html
<div class="m69-card"><div class="m69-title">At rest is a thing you make</div><img class="m69-photo" src="../_static/images/module-6.9/photos/int-ball2-at-rest.jpg" alt="A side view of an Int-Ball2 robot, a black and white ball with round camera rings and slotted vents, close beside grey and black equipment." loading="lazy" style="max-width:460px"><p class="m69-caption">An Int-Ball2 beside station equipment. The picture does not show whether it was docked, held or floating. A surface picture from <a href="https://github.com/jaxa/int-ball2_simulator">JAXA’s public Int-Ball2 simulator</a> (Apache 2.0), resized. No date is given.</p></div>
```

**You need:** Modules 2.7 (fan allocation), 3.2 (the last command holds), 6.2 (damping), 6.6 (prediction), 6.7 (`_limit`) and 6.8 (braking).

**Where the numbers come from:** the code and settings come from the lesson notes. We recomputed their arithmetic with the fan layout from JAXA's public simulator. Its clipping rule and controller gains come from the same code.

We also built **toys**: the notes' brake and gates, a 10 ms fan lag, a 0.1 s old spin reading. No noise. They are **not** your `fanctl.py`.

Flight results and scores are **reported by the notes** and were not reproduced.

## 1. The problem: stopping without wheels

A car stops and stays stopped. The floor holds it.

Int-Ball2 floats. Nothing holds it. It stops only if the fans push back.

The fans also keep their last order. Walk away without saying "off", and they keep blowing.

**Your challenge:** one brake checks speed and spin. Another checks only speed. Is one guard missing?

Keep your guess. Section 7 gives the answer.

## 2. Meet the six characters

Picture handing a car to a parking valet.

```{raw} html
<div class="m69-card"><div class="m69-person"><svg class="m69-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l-2 13H9zM9 16v5h6v-5M9 7h6M9 11h6"/></svg><div><b>1. The Pedal</b><p>brake(): push against motion.</p></div></div><hr><div class="m69-person"><svg class="m69-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6"/></svg><div><b>2. The Timer</b><p>Twelve seconds to stop.</p></div></div><hr><div class="m69-person"><svg class="m69-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21V4M20 21V4M4 8h16M4 14h16"/></svg><div><b>3. The Two Gates</b><p>Slow enough, and not spinning.</p></div></div><hr><div class="m69-person"><svg class="m69-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 18l6-10h6l6 10M9 8V4M15 8V4"/></svg><div><b>4. The Clipped Fans</b><p>What happens when you ask too much.</p></div></div><hr><div class="m69-person"><svg class="m69-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="7" r="3.5"/><path d="M5 21c0-5 3-8 7-8s7 3 7 8M9 14l3 3 3-3"/></svg><div><b>5. The Valet</b><p>Hand-over to JAXA’s controller.</p></div></div><hr><div class="m69-person"><svg class="m69-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="4.5"/><path d="M11.5 11.5L21 21M17 17l3-3M14 14l3-3"/></svg><div><b>6. The Keys</b><p>release(): let go safely.</p></div></div></div>
```

**Where the picture stops:** a valet's car rests on the ground. This robot keeps drifting until someone pushes.

## 3. Character 1: The Pedal

### 3.1 Picture it

You press the brake. You are not steering anywhere. You just want to stop.

### 3.2 The rule

`brake()` is the flying controller with three parts removed.

$$a = -k_d\,v, \qquad \alpha = -k_{da}\,\omega$$

$v$ is speed. $\omega$ is spin. $k_d = 2.16$ and $k_{da} = 4.5$.

```{raw} html
<div class="m69-card"><div class="m69-title">One term left</div><img class="m69-diagram" src="../_static/images/module-6.9/pedal.svg" alt="Four boxes. Feedforward, position and integral are crossed out as removed. Only damping, which opposes motion, is kept." loading="lazy"></div>
```

```python
# Simplified from the source notes
p, v, q, w = predict(now, nav)
a_cmd  = -KD  * v      # push
al_cmd = -KDA * w      # twist
F, T = limit(a_cmd, al_cmd)
record(F, T)
return F, T, norm(v)   # predicted
```

It still records each order. So the predictor has no gap when flying starts again.

### 3.3 Work the cases

At full speed, 0.25 m/s, the pedal asks for 0.54 m/s².

In the weakest direction the fans give 0.021 m/s². The request is 26 times too big.

So `_limit` cuts it down. The robot brakes as hard as it can.

### 3.4 The surprise

**The pedal only eases off at the very end.** In the weakest direction, the fans can give all it asks only below about 1 cm/s.

## 4. Character 2: The Timer

### 4.1 Picture it

A parking meter. You get a fixed time to finish.

### 4.2 The rule

`BRAKE_MAX_S = 12` seconds. The notes get it from the worst case:

$$t = \frac{V_{max}}{a_{brake}} = \frac{0.25}{0.95 \times 0.071 / 3.216} = 11.92\ \text{s}$$

The loop does not need a full stop. It needs under 2 cm/s, held for 0.5 s.

### 4.3 Work the cases

From full speed, no spin, in the toy:

| Direction | Gate passes after |
|---|---|
| weakest | 11.5 s |
| sideways | 8.3 s |
| up or down | 6.9 s |
| nose first | 4.8 s |

```{raw} html
<div class="m69-card"><div class="m69-title">Against the timer</div><img class="m69-diagram" src="../_static/images/module-6.9/stoptime.svg" alt="Five bars. Weakest 11.5 seconds, sideways 8.3, up or down 6.9, nose first 4.8. Weakest while spinning takes 12.8 seconds and crosses the 12 second limit." loading="lazy"><p class="m69-caption">Toy. The spinning case: 0.5 rad/s about the nose.</p></div>
```

```{raw} html
<iframe class="m69-frame" title="Race the timer" src="../_static/interactive/module-6.9/stop.html" height="1000" loading="lazy"></iframe>
```

### 4.4 The surprise

**12 s has only half a second to spare, and spin can use it up.**

Turning takes fan power away from stopping. Spinning at 0.5 rad/s about the nose, the toy needs 12.8 s.

**A small correction to the source notes:** they say 12 s is sized to stop from full speed in the worst direction. That holds with no spin. With spin, some cases run over.

Then `brake_to_rest` returns `False`, and the ladder hands back.

## 5. Character 3: The Two Gates

### 5.1 Picture it

Before you drive off: wheels still, steering still. Both, for a moment.

### 5.2 The rule

| Gate | Limit | Reads |
|---|---|---|
| speed | under 0.02 m/s | predicted |
| spin | under 0.05 rad/s | raw navigation |

Both must hold for 0.5 s without a break. A new flight plan assumes the robot **starts at rest**.

### 5.3 Work the cases

What does a little leftover spin cost the next leg? Attitude drift:

| Spin left | Axis | Notes | Toy |
|---|---|---|---|
| 0.05 rad/s | x, nose | 0.57° | 0.51° |
| 0.05 rad/s | z | **0.20°** | **0.44°** |
| 0.163 rad/s | x, nose | 6.0° | 6.1° |
| 0.75 rad/s | z | 45° | 45° |

The report margin is 6°. So 0.05 rad/s is safe by a wide gap.

**A small correction to the source notes:** they say the fans saturate, and give 0.20° about z. At 0.05 rad/s the z fans are far from full. The gains set the drift, not the fan limit. It is 0.44°.

```{raw} html
<div class="m69-card"><div class="m69-title">Leftover spin</div><img class="m69-diagram" src="../_static/images/module-6.9/drift.svg" alt="Drift against leftover spin about z. At 0.05 radians per second the toy gives 0.44 degrees and the notes 0.20. Near 0.15 the two lines meet." loading="lazy"><p class="m69-caption">Both use JAXA’s fan layout.</p></div>
```

```{raw} html
<iframe class="m69-frame" title="What leftover spin costs" src="../_static/interactive/module-6.9/drift.html" height="850" loading="lazy"></iframe>
```

Leftover speed costs little too. At 2 cm/s, in the weakest direction, the robot slides 9.7 mm. The margin is 50 mm.

### 5.4 Why read raw spin?

The raw reading is 0.1 s old. While braking, the true spin has already fallen:

$$\omega_{true} \approx \omega_{raw}\,e^{-4.5 \times 0.1} = 0.64\,\omega_{raw}$$

So the gate is about 1.6 times stricter than it looks.

**A small correction to the source notes:** they use 0.55, a straight-line shortcut. It gives 1.8 times. The smooth decay gives 0.64.

### 5.5 The surprise

**The rule is only half applied.** The notes say: predict for control, measure for commitment.

The spin gate measures. The speed gate, in the same line of code, **predicts**.

Also, "old means pessimistic" holds only while spin is falling. A push that adds spin breaks it.

## 6. Character 4: The Clipped Fans

### 6.1 Picture it

Eight singers asked to sing louder than they can. Some shout. Some are told to stop.

### 6.2 The rule

JAXA's public code clips like this:

```python
# Simplified from JAXA's fsm.cpp
if fans_over_limit >= 4:
    top_four = FULL
    others   = OFF
else:
    clip each fan at FULL
```

### 6.3 Work the cases

One big request on one axis:

| You ask for | You get |
|---|---|
| push along x | 181 mN along x |
| twist about x | 3.03 mN·m, no push |
| twist about y | 4.55 mN·m, no push |
| twist about z | 8.19 mN·m, no push |

So a too-big twist on **one axis** is harmless. It is just weaker than asked.

We also tried 24,000 too-big twists on mixed axes. **None made a stray push.** The notes are right about that.

```{raw} html
<div class="m69-card"><div class="m69-title">Clipped twist</div><img class="m69-diagram" src="../_static/images/module-6.9/clip.svg" alt="Two arrows. The asked twist points halfway between x and y. The delivered twist points along x only and is much shorter. No push results." loading="lazy"><p class="m69-caption">JAXA’s public clipping rule.</p></div>
```

```{raw} html
<iframe class="m69-frame" title="Ask too much" src="../_static/interactive/module-6.9/clip.html" height="1100" loading="lazy"></iframe>
```

### 6.4 The surprise

**A mixed twist can turn the wrong way.**

Ask equally for x and y, four times too hard. You get x only.

**A small correction to the source notes:** they say you get the maximum twist in the right direction. That holds for one axis. On mixed axes the direction was off by up to 91°.

Our own brake never gets here. `_limit` trims every order before the fans see it.

**A small correction to the source notes:** at 2 cm/s they size our request at 0.139 N and fear a distorted push. Our brake cannot do that. `_limit` keeps the busiest fan at 0.95 or less.

## 7. Character 5: The Valet

### 7.1 Picture it

The valet has their own rules. Your wheels need not be straight. The car must not be rolling.

### 7.2 The rule

`brake_and_release` hands the robot to JAXA's controller. The two brakes differ in five ways.

| | `brake_to_rest` | `brake_and_release` |
|---|---|---|
| spin gate | yes | no |
| stop request | checked | not checked |
| watches JAXA | yes | no |
| old navigation | gives up | releases anyway |
| ends with | True or False | always releases |

The next user differs. A new flight plan needs rest. JAXA's move accepts 0.10 m and 0.5 rad, held 3 s. We checked those in JAXA's public settings.

### 7.3 Work the cases

At hand-over, JAXA's controller damps what is left. With its public gain, 2 cm/s asks for:

$$3.216 \times 1.1152 \times 0.02 = 0.072\ \text{N}$$

The weakest direction can give 0.071 N. So the request just about fits.

| Speed at hand-over | JAXA's first push, worst error |
|---|---|
| 2 cm/s | 0.2° |
| 3 cm/s | 22° |
| 5 cm/s | 56° |
| 13 cm/s | 60° |

```{raw} html
<div class="m69-card"><div class="m69-title">Speed at hand-over</div><img class="m69-diagram" src="../_static/images/module-6.9/handover.svg" alt="Four bars of worst push direction error by speed. 2 centimetres per second 0.2 degrees, 3 gives 22, 5 gives 56 and 13 gives 60 degrees." loading="lazy"><p class="m69-caption">Worst of 6,000 random directions, JAXA’s public gain.</p></div>
```

```{raw} html
<iframe class="m69-frame" title="Hand the robot over" src="../_static/interactive/module-6.9/handover.html" height="1050" loading="lazy"></iframe>
```

So here is the answer to the challenge. The **speed** gate is the one that protects the push. Spin alone makes no stray push.

### 7.4 The surprise

**The request is not "nearly pure twist".** At the gate, the push is the bigger part.

**A small correction to the source notes:** they say JAXA's request is nearly all twist. The push at 2 cm/s is 72 mN, from JAXA's own gain. That is about all the weakest direction has.

With no spin check, the hand-over can also happen while spinning. Start still, spinning 0.75 rad/s: it releases after 0.5 s, still at 0.57.

With speed exactly zero, that makes no push. With 2 cm/s **and** 0.05 rad/s together, the cliff fires in about 5% of directions. The push can then be off by up to 0.14 N.

So "no spin gate" is a fair trade, not a proof of zero risk.

## 8. Character 6: The Keys

### 8.1 Picture it

You hand over the keys. You say "it's yours" out loud.

### 8.2 The rule

`release()` is not braking. It is letting go safely.

```python
# Simplified from the source notes
for _ in range(3):
    publish(ZERO, ZERO)
if active and keep_pose:
    try:    goal(KEEP_POSE)
    except: warn()
active = False    # even on failure
```

Three zeros, because one message can be lost. Then ask JAXA to hold the pose.

### 8.3 Work the cases

| Call | `active` before | Sends `KEEP_POSE`? |
|---|---|---|
| first | True | yes |
| second | False | no, only zeros |

So it is safe to call from several places.

```{raw} html
<iframe class="m69-frame" title="Hand over the keys" src="../_static/interactive/module-6.9/keys.html" height="600" loading="lazy"></iframe>
```

### 8.4 The surprise

**If the goal fails, nobody tries again.**

**A small correction to the source notes:** they say `try` keeps a later call from skipping the goal. It is the other way round. `active` becomes `False`, so later calls skip it.

A fix to discuss: set `active = False` only after the goal succeeds. Test it before you use it.

## 9. Three stops by hand

### 9.1 Stop A: full speed, weakest direction

| Step | Sum | Result |
|---|---|---|
| braking | $0.95 \times 0.071 / 3.216$ | 0.021 m/s² |
| down to 2 cm/s | $0.23 / 0.021$ | 10.97 s |
| add the hold | $+\,0.5$ | **11.47 s** |
| left on the timer | $12 - 11.47$ | 0.5 s |

### 9.2 Stop B: standing still, spinning 0.75 about z

| Gate | Releases after | Spin left |
|---|---|---|
| speed and spin | 2.5 s | under 0.01 |
| speed only | 0.5 s | 0.57 rad/s |

### 9.3 Stop C: is 2 cm/s safe to hand over?

| Step | Result |
|---|---|
| JAXA asks | 72 mN |
| weakest direction gives | 71 mN |
| fans clip | barely, if at all |

## 10. Case study: the ladder

### 10.1 When a fan leg fails

```{raw} html
<div class="m69-card"><div class="m69-title">The failure ladder</div><img class="m69-diagram" src="../_static/images/module-6.9/ladder.svg" alt="A flow chart. A recoverable fault with fewer than three tries leads to a stop of up to 12 seconds, then flying again. A failed stop or any other fault leads to hand back, release and the JAXA controller." loading="lazy"><p class="m69-caption">From the notes’ code.</p></div>
```

At most three brake-and-retry tries. Then JAXA flies the rest.

| Braking time, worst case | Seconds |
|---|---|
| three recoveries, 12 s each | 36 |
| the final hand-back | 12 |
| total braking, without the legs | **48** |

One failed stop can brake twice: up to 24 s. The clock is the real limit, not the retry count.

### 10.2 One permanent hand-back (run W10)

A pulse pushed the robot into the deck. It spun about 60°.

In the old version that fault could not recover. JAXA flew the rest. The notes report 157.37 points.

### 10.3 Two live recoveries (W11, W12)

The notes report W11: error 0.53 m and 60°. It stopped in 1.9 s, flew again and scored 171.51.

W12: error 0.44 m and 60°. It stopped and finished, 10 of 10.

**A small correction to the source notes:** they match W11's 1.9 s to a 2.1 s estimate. The 1.9 s includes the 0.5 s hold, and the starting spin is not given. The two cannot be compared.

### 10.4 The batch of 200

The notes report hand-backs falling from 6 to 0. The mean rose from 164.1 to 165.0.

$$\frac{0.9}{6/200} = 30\ \text{points per hand-back}$$

This assumes nothing else changed the mean.

The new version did not stop the pulse. It turned a lasting loss into a short one.

## 11. The code, in order

1. Read navigation and remove the speed bias.
2. Predict the state now.
3. Ask for push against speed, twist against spin.
4. Trim with `_limit` and record the order.
5. Check the gates. Reset the timer on any break.
6. After 0.5 s quiet, fly again **or** release.
7. `release`: three zeros, then `KEEP_POSE`.

**A small correction to the source notes:** their short 0.5 s snippet puts `else` under the wrong `if`. It belongs to the speed test.

**A small correction to the source notes:** they say the hold guards against a swing through zero. This brake has no spring, so alone it does not swing. The hold still guards against pulses and bad estimates.

`stop()` is reported as never called. We did not have the file to check.

## 12. All together

```{raw} html
<div class="m69-card"><div class="m69-title">How a stop ends</div><div class="m69-flow"><div class="m69-panel"><b>brake()</b><p class="m69-caption">push against speed and spin</p></div><span class="m69-arrow">↓</span><div class="m69-panel"><b>Gates</b><p class="m69-caption">quiet for 0.5 s without a break</p></div><span class="m69-arrow">↓</span><div class="m69-panel"><b>brake_to_rest</b><p class="m69-caption">fly the leg again</p></div><span class="m69-arrow">↓</span><div class="m69-panel"><b>brake_and_release</b><p class="m69-caption">or hand the robot to JAXA</p></div></div></div>
```

**The whole module in one line:**

$$\text{damp} \rightarrow \text{wait} \rightarrow \text{fly or let go}$$

| The brake does not cover | What handles it |
|---|---|
| a pulse stronger than the fans | the timer, then hand-back |
| a lost `KEEP_POSE` goal | nothing yet |
| stale navigation at hand-back | accepted risk |
| a fourth fault | JAXA's controller |

## 13. Labs

```{raw} html
<iframe class="m69-frame" title="Four short labs" src="../_static/interactive/module-6.9/labs.html" height="900" loading="lazy"></iframe>
```

## 14. Checkpoint quiz

```{raw} html
<iframe class="m69-frame" title="Checkpoint quiz" src="../_static/interactive/module-6.9/checkpoint-quiz.html" height="2000" loading="lazy"></iframe>
```

## 15. Cheat sheet

**Rules**

1. Braking uses only the damping terms.
2. A new plan needs low speed **and** low spin.
3. JAXA needs low speed.
4. Say "off" before you walk away.
5. A retry is bounded by the clock.

**Numbers**

| Name | Value |
|---|---|
| `BRAKE_SPEED` | 0.02 m/s |
| `RECOVER_SPIN` | 0.05 rad/s |
| hold time | 0.5 s |
| `BRAKE_MAX_S` | 12 s |
| recoveries | 3 |
| JAXA success | 0.10 m, 0.5 rad, 3 s |

**Glossary**

| Word | Meaning |
|---|---|
| Damping brake | force against motion, no target |
| Gate | a test that must pass first |
| Recovery | stop, then fly the leg again |
| Hand-back | JAXA flies the rest |
| Release | zeros, then hold pose |
| Cliff | clipping to four fans on, four off |

**Check your own setup.** The notes use 3.216 kg. JAXA's public simulator now loads 3.324 kg.

## 16. What's next

**The core controller sequence is complete.** You know why the controller exists, how it flies and how it lets go.

**Module 3.8 — Mission Software Architecture (`user_template.py`).** You step out to the program that owns the loop.

**A question to carry with you:** navigation arrives on one thread and the mission runs on another. What goes wrong without a lock? And why keep 2 s of history when the stillness test looks back 0.5 s?

When you are ready, move on to **Module 3.8**.
