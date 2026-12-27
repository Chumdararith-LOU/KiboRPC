# Module 4.4 — Score-Optimal Planning (plan_route_score)

**Lesson 23 · Master track · 90–120 minutes · Part 4: Mission Planning**

Int-Ball2 may know the quickest way to visit many checkpoints. Does that automatically mean it will earn the highest score? No. The route planner must compare the actual reward of each admissible candidate, not just the number of checkpoints.

Module 4.2 computed optimal fixed-subset routes using Held–Karp. Module 4.3 added a time budget and the go-home rule. Module 4.4 changes final selection: **first find modeled feasible plans, then maximize expected score**.

```{raw} html
<div class="hb-card"><div class="hb-title">From leg cost to expected score</div><div class="m12-steps"><div class="m12-step"><b class="blue">4.1 motion</b><br><span class="hb-caption">Leg est.</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">4.2 routing</b><br><span class="hb-caption">Held–Karp</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">4.3 budget</b><br><span class="hb-caption">Prune</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">4.4 score</b><br><span class="hb-caption">Maximize</span></div></div><p class="hb-caption">Feasibility and objective are distinct.</p></div>
```

Prerequisites: motion/leg timing (5.1), Held–Karp (5.2), orienteering and gates (5.3), score/goal and clock (1.2, 4.1–4.3). Files discussed: planner.py (mission_score, plan_route_score), user_template.py (timing constants), reported W4/W5 experiment notes.

**Evidence boundary:** supplied lesson preserved unchanged in the ZIP; teaching text intentionally reworked and corrected. Actual project code, current official rulebook, raw logs and judge traces unavailable. The formula and constants are the source's decoded scoring model, not independently verified official rules. Assume all passed checkpoints qualify as Lv3 including goal, and valid modeled finish 0–300 seconds. Actual report/hold conditions, score clock and penalties are separate.

## 1. Optimizing a proxy versus optimizing actual reward

```{raw} html
<div class="hb-card"><div class="hb-title">Count is a proxy; score is the objective</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Count first</span><p>Most ordinary stops<br>Earliest finish on tie<br>Higher count always wins</p></div><div class="hb-panel"><span class="hb-badge green">Score first</span><p>Base + bonus points<br>× time multiplier<br>Earlier finish on tie</p></div></div><p class="hb-caption">Policies may select different eligible routes.</p></div>
```

Count-first planning ranks routes by (ordinary count, negative finish time). This is **lexicographic**: more stops beats fewer, regardless of finish, provided both options meet the applicable gates. Only when counts match does the earlier finish win.

| Route | Ordinary count | Finish (s) | Count-first rank |
|---|---:|---:|---|
| A | 5 | 100 | third |
| B | 6 | 260 | second |
| C | 6 | 240 | first |

The choice is C. Count-first cannot deliberately skip a feasible all-stop route merely to save time; the higher count always wins. The source wording about skipping to save time confuses count-first with count-per-hour or speed-first. An all-stop route may instead be rejected by a feasibility gate, as in W4's arithmetic.

```{raw} html
<div class="hb-card"><div class="hb-title">Lexicographic comparison: count then finish</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Route</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Ordinary count</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Finish</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Rank</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">A</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">100 s</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">3</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">B</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">6</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">260 s</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">2</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">C</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">6</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">240 s</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">1</td></tr></tbody></table></div><p class="hb-caption">C beats B on finish and A on count.</p></div>
```

A score planner may favor a longer route if the extra modeled reward outweighs time cost. It may also deliberately choose fewer passes if the much faster route has a better score. Both are consequences of the objective.

## 2. Analogy — a freelance photographer

Imagine a photographer contracted for eight specific shots. Each good photo earns $10; delivering every required photo adds $30. The client also rewards early completion using a time multiplier.

| Plan | Photos | Base pay | Multiplier | Total pay |
|---|---:|---:|---:|---:|
| Take 7 and leave | 7 | $70 | 1.20 | $84 |
| Finish all 8 | 8 | $110 | 1.10 | $121 |

The eighth photo is not merely another $10. It unlocks $30, so at equal time it adds $40 in base value. Despite a smaller multiplier, the full portfolio pays $37 more. Speed-first or efficiency-first may miss that. Count-maximization also chooses all eight **if feasible**; score-first compares both rewards explicitly.

```{raw} html
<div class="hb-card"><div class="hb-title">The complete portfolio pays more (analogy in USD)</div><div class="m12-barlabel"><span>7 photos × 1.20</span><b>USD 84</b></div><div class="m12-track"><div style="background:#d97706;width:69.42%"></div></div><div class="m12-barlabel"><span>8 photos + bonus × 1.10</span><b>USD 121</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">Full portfolio pays USD 37 more despite finishing later.</p></div>
```

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/bonus-unlock.svg" alt="Final required photo unlocks the bonus" loading="lazy"></figure>
```

Reverse the trade-off: photograph seven rapidly at multiplier 1.80, total $126; complete eight much later at multiplier 1.066667, total about $117.33. Count-first takes all eight; score-first takes seven.

```{raw} html
<div class="hb-card"><div class="hb-title">Sometimes the smaller portfolio wins (analogy in USD)</div><div class="m12-barlabel"><span>7 photos × 1.80</span><b>USD 126</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><div class="m12-barlabel"><span>8 photos + bonus × 1.0667</span><b>USD 117.33</b></div><div class="m12-track"><div style="background:#d97706;width:93.12%"></div></div><p class="hb-caption">Count-first picks 8; score-first picks 7.</p></div>
```

## 3. Counting convention — ordinary stops versus total passed

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/count-layout.svg" alt="The fixed goal counts only if it qualifies" loading="lazy"></figure>
```

- $n$: required **ordinary** checkpoints, excluding goal.
- $k$: ordinary checkpoints passed, $0\le k\le n$.
- $N=n+1$: required total, including goal.
- $m=k+1$: total passed including the qualifying goal.

Source mixes “8 ordinary CPs + Goal” with arithmetic implying eight checkpoints **including** goal. W4 score 87.3 at 225.8 s with seven passed, and full base 110, are consistent with eight total ($n=7$ ordinary), not nine. Use that convention for main examples. We also show the literal nine-total alternative.

```{raw} html
<div class="hb-card"><div class="hb-title">Do not mix the two counting conventions</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Interpretation</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Ordinary n</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Total N</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Complete base</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">W4 arithmetic</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">7</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">8</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">110 pt</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Literal source Lab A</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">8</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">9</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">120 pt</td></tr></tbody></table></div><p class="hb-caption">10 pt per qualified checkpoint + 30 pt completion bonus.</p></div>
```

The goal must really qualify. Adding 1 in a planned mission-score call assumes the goal passes; it is not an award for merely commanding a visit. If an ordinary checkpoint fails its required report, actual passed count differs from the planned mask.

## 4. Derive the scoreboard

```{raw} html
<div class="hb-card"><div class="hb-title">Score = base points × time multiplier</div><div class="m12-steps"><div class="m12-step"><b class="blue">Count</b><br><span class="hb-caption">10(k+1)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Bonus</b><br><span class="hb-caption">+30 all</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Factor</b><br><span class="hb-caption">2−T/300</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Score</b><br><span class="hb-caption">B × M</span></div></div><p class="hb-caption">Goal must qualify; valid finish T ≤ 300 s.</p></div>
```

Assume Lv3 passing value $q=10$, completion bonus $b=30$, limit $L=300$ s. Given k ordinary and qualifying goal:

$$
B(k)=q(k+1)+b\,\mathbf{1}[k=n]
$$

$$
M(T)=1+\frac{L-T}{L}=2-\frac{T}{L},
\qquad S(k,T)=B(k)M(T).
$$

B is base points; M dimensionless multiplier; T expected score-clock finish in seconds. Indicator 1 only when all required checks qualify under modeled gate, otherwise 0. Source function:

~~~python
def mission_score(n_passed, all_passed, finish_s,
                  cp_points=10.0, goal_bonus=30.0, limit=300.0):
    return (cp_points * n_passed +
            (goal_bonus if all_passed else 0.0)) * (
                1.0 + (limit - finish_s) / limit)
~~~

The helper computes an algebraic number; legality is separate. A finish beyond limit is outside the valid model domain even if its algebraic score is positive. Actual scoring may have further constraints and grades.

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/multiplier-line.svg" alt="Valid multiplier decreases from 2 to 1" loading="lazy"></figure>
```

At T=150, M=1.5. At T=300, M=1.0, **not zero**. Mathematical extrapolation reaches zero at 600 s, but that cannot be a valid mission under 300 s deadline. The formula does not predict an actual disqualification score.

```{raw} html
<iframe class="m54-frame" title="Compute expected mission score" src="../_static/interactive/module-5.4/mission-score.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 5. Completion bonus: a cliff in count, not time

```{raw} html
<div class="hb-card"><div class="hb-title">Base points jump at completion (N = 8)</div><div class="m12-barlabel"><span>5 total</span><b>50</b></div><div class="m12-track"><div style="background:#2563eb;width:45.45%"></div></div><div class="m12-barlabel"><span>6 total</span><b>60</b></div><div class="m12-track"><div style="background:#2563eb;width:54.55%"></div></div><div class="m12-barlabel"><span>7 total</span><b>70</b></div><div class="m12-track"><div style="background:#2563eb;width:63.64%"></div></div><div class="m12-barlabel"><span>8 total</span><b>110</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">Last stop adds 40 base points; others add 10.</p></div>
```

For N=8 including goal, m=7 passed earns base70. Complete eight earns $80+30=110$. The final missing ordinary checkpoint adds 40 base **only if it completes the gate**. Earlier ordinary stops add 10 base at fixed finish.

At T=240, M=1.2: m=6 gives 60×1.2=72; m=7 gives 84; m=8 gives 132.

```{raw} html
<div class="hb-card"><div class="hb-title">Same 240 s finish, different qualified count (M = 1.2)</div><div class="m12-barlabel"><span>6 total</span><b>72 pt</b></div><div class="m12-track"><div style="background:#2563eb;width:54.55%"></div></div><div class="m12-barlabel"><span>7 total</span><b>84 pt</b></div><div class="m12-track"><div style="background:#2563eb;width:63.64%"></div></div><div class="m12-barlabel"><span>8 total</span><b>132 pt</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">Last required stop adds 48 modeled points at M = 1.2.</p></div>
```

Final jump 84→132 =48 modeled points at identical time. Bonus changes discretely with passed count; score as a function of time for a fixed qualified set is linear and continuous.

```{raw} html
<iframe class="m54-frame" title="Explore reward unlocked by an additional pass" src="../_static/interactive/module-5.4/cliff-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 6. How much is a second worth?

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/score-lines.svg" alt="Score decreases linearly at fixed base" loading="lazy"></figure>
```

For a fixed base B, the constant slope is

$$
\frac{\partial S}{\partial T}=-\frac{B}{L}.
$$

Incomplete base70 loses 0.233333 points per extra second. Complete base110 loses 0.366667 per second. Save 10 seconds on the same route: gain 2.3333 or 3.6667 respectively, if both finishes are valid.

```{raw} html
<div class="hb-card"><div class="hb-title">Saving ten seconds on the same route</div><div class="m12-barlabel"><span>Base 70</span><b>+2.333 pt</b></div><div class="m12-track"><div style="background:#2563eb;width:63.64%"></div></div><div class="m12-barlabel"><span>Base 110</span><b>+3.667 pt</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">Same checkpoints; both finish times valid.</p></div>
```

Improving flight time remains valuable after route optimization. Accelerating a complete route may earn more points per second saved than improving an incomplete one.

```{raw} html
<iframe class="m54-frame" title="Value of saving seconds at fixed base" src="../_static/interactive/module-5.4/time-value.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 7. Main worked example — compare two routes

Use eight **total** required, including goal. A passes seven total at 200 s; B all eight at 240 s.

```{raw} html
<div class="hb-card"><div class="hb-title">Main example: eight total required</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">A: partial</span><p>7 total passed<br>Finish 200 s<br>Base 70</p></div><div class="hb-panel"><span class="hb-badge green">B: full</span><p>8 total passed<br>Finish 240 s<br>Base 110</p></div></div><p class="hb-caption">Both include a qualifying goal.</p></div>
```

A: base 7×10=70, remaining time 100 s, multiplier 1+100/300=4/3. Score $70(4/3)=93.333333$. B: complete base 8×10+30=110, remaining60, multiplier1.2; score132.

```{raw} html
<div class="hb-card"><div class="hb-title">Main example: B wins by 38.6667 points</div><div class="m12-barlabel"><span>A: 70 × 1.3333</span><b>93.33</b></div><div class="m12-track"><div style="background:#2563eb;width:70.71%"></div></div><div class="m12-barlabel"><span>B: 110 × 1.2</span><b>132.00</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">Eight total including goal.</p></div>
```

B wins by 38.666667 points (about 41.43% above A). Compare scores, not merely count.

If taking supplied Lab A literally (“7 ordinary + goal” versus “8 ordinary + goal”), n=8 and N=9. A passes eight total, base80, score106.666667. B nine total, base120, score144. B wins by37.333333. Both conventions are correct under their own counts; do not mix them.

```{raw} html
<div class="hb-card"><div class="hb-title">Literal nine-total interpretation</div><div class="m12-barlabel"><span>A: 8 passed, 200 s</span><b>106.67</b></div><div class="m12-track"><div style="background:#2563eb;width:74.07%"></div></div><div class="m12-barlabel"><span>B: 9 passed, 240 s</span><b>144.00</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">B wins by 37.3333; tie at 333.333 s (invalid).</p></div>
```

```{raw} html
<iframe class="m54-frame" title="Compare expected score and count" src="../_static/interactive/module-5.4/compare-routes.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 8. Solve the finish-time threshold where routes tie

Let A have base $B_A$, finish $T_A$, score $S_A$. B has positive base $B_B$. Solve

$$
B_B(2-T_B/L)=S_A\quad\Rightarrow\quad
T_B^*=L(2-S_A/B_B).
$$

Eight-total example: $S_A=93.333333$, $B_B=110$.

$$T_B^*=300(2-93\frac{1}{3}/110)=345.454545\text{ s}.$$

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/tie-outside.svg" alt="Tie is outside the allowed finish domain" loading="lazy"></figure>
```

This is outside valid 0–300 s range. Even slowest valid B at 300 earns 110, more than A's 93.3333. A 345.45-second finish is **not legal**; threshold is only algebraic. Literal nine-total case: $300(2-106.666667/120)=333.333333$ s, also outside.

```{raw} html
<div class="hb-card"><div class="hb-title">Interpret a computed crossing time</div><div class="hb-grid3"><div class="hb-panel"><span class="hb-badge red">Below 0</span><p>B never beats A<br>on valid domain</p></div><div class="hb-panel"><span class="hb-badge blue">0 to 300 s</span><p>B wins earlier<br>A wins later</p></div><div class="hb-panel"><span class="hb-badge green">Above 300 s</span><p>B wins everywhere<br>on valid domain</p></div></div><p class="hb-caption">Feasibility may narrow the interval further.</p></div>
```

If T*<0, no valid B can beat A; if within [0,300], B wins strictly when earlier than tie; if greater than300, every valid B beats A. Actual margin gates further restrict eligible finishes.

```{raw} html
<iframe class="m54-frame" title="Solve B finish at score equality" src="../_static/interactive/module-5.4/tie-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 9. Genuine counterexample: fewer passes can beat a feasible full route

Bonus does not automatically make every feasible full route optimal. Same eight-total course:

- A passes seven total at 60 s. Base70, multiplier1.8, score126.
- B passes all eight at 280 s. Base110, multiplier1.066667, score117.333333.

```{raw} html
<div class="hb-card"><div class="hb-title">Counterexample: fewer passed, higher score</div><div class="m12-barlabel"><span>A: 7 total, 60 s</span><b>126.00</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><div class="m12-barlabel"><span>B: 8 total, 280 s</span><b>117.33</b></div><div class="m12-track"><div style="background:#d97706;width:93.12%"></div></div><p class="hb-caption">Both pass Stage 2 (p = 1.03, reserve 6 s). A wins by 8.67 pt.</p></div>
```

Both fit 300. With p=1.03, reserve6, gf=1, t0=0, Stage 2 gates67.8 and294.4. Both pass. B ties A at 256.363636 s; B finishes later, so A wins by8.666667.

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/tie-inside.svg" alt="A real score crossing within the time limit" loading="lazy"></figure>
```

Construct a precise directed course on S, ordinary 1..7 and G: chain S→1→2→3→4→5→6, five seconds each; each of 1..6 can reach G in30; 6→7 costs210; 7→G40; S→G30. All other non-diagonal edges unavailable.

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/chain-course.svg" alt="Directed teaching course: two eligible choices" loading="lazy"></figure>
```

A: six 5-s edges +30=60. B: 30+210+40=280. Final B Stage1 =30+1.03(210+40)+6=293.5 (pass). Earlier departures also pass. Count selects B (7 ordinary); score chooses A (6 ordinary). Included solver verifies every admissible subset/order. Synthetic static costs with intentional unavailable edges.

General boundary when full route finishes at300: its score $10N+30$. One-missing route can beat it only if

$$
T_A<300\left(2-\frac{N+3}{N-1}\right),\quad N>1.
$$

N=8 threshold 128.571429 s. N≤5 threshold nonpositive (equality at N=5, t=0), so no strictly earlier valid one-missing finish beats a full route at deadline. Assumes stated Lv3 formula and no additional penalties.

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/full-at-deadline.svg" alt="One-missing threshold vs total required count" loading="lazy"></figure>
```

```{raw} html
<iframe class="m54-frame" title="One-missing route versus complete at deadline" src="../_static/interactive/module-5.4/deadline-threshold.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 10. Decide whether a detour is worth its time

```{raw} html
<div class="hb-card"><div class="hb-title">Extra reward versus extra time penalty</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Gain</span><p>ΔB × old multiplier<br>Completion may add 40<br>Evaluated at old finish</p></div><div class="hb-panel"><span class="hb-badge orange">Cost</span><p>New base × ΔT / limit<br>Paid on new base<br>Larger base → steeper slope</p></div></div><p class="hb-caption">Net score change = reward − extra time cost.</p></div>
```

A has base $B_A$, finish $T_A$. B adds base $\Delta B$ and takes $\Delta T$ extra. Expand:

$$
S_B-S_A=\Delta B(2-T_A/L)
-\frac{(B_A+\Delta B)\Delta T}{L}.
$$

Reward of new checkpoint/bonus minus extra time penalty on the **new total base**. Extra-time tie threshold:

$$
\Delta T^*=\frac{L\Delta B(2-T_A/L)}{B_A+\Delta B}.
$$

Base70 at200; completion adds40. Threshold145.454545 s; raw remaining time only100, so any valid completion beats A. Base70 at60; completion threshold196.363636; a 220-second detour loses score. Gate checks always come first.

```{raw} html
<div class="hb-card"><div class="hb-title">Maximum additional time for fixed reward gain</div><div class="m12-barlabel"><span>Old 200 s, tie allowance</span><b>145.45 s</b></div><div class="m12-track"><div style="background:#16a34a;width:74.07%"></div></div><div class="m12-barlabel"><span>Old 200 s, raw left</span><b>100 s</b></div><div class="m12-track"><div style="background:#2563eb;width:50.93%"></div></div><div class="m12-barlabel"><span>Old 60 s, tie allowance</span><b>196.36 s</b></div><div class="m12-track"><div style="background:#d97706;width:100.00%"></div></div><p class="hb-caption">Base 70 → 110. Margin gates may tighten further.</p></div>
```

```{raw} html
<iframe class="m54-frame" title="Value added versus extra travel time" src="../_static/interactive/module-5.4/detour-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 11. Two questions: admissibility and value

```{raw} html
<div class="hb-card"><div class="hb-title">First admit, then rank</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">Feasibility</span><p>Padded remaining plan<br>Reserve &amp; goal factor<br>Reject over limit</p></div><div class="hb-panel"><span class="hb-badge green">Expected value</span><p>Unpadded expected finish<br>Base × time factor<br>Pick highest score</p></div></div><p class="hb-caption">Stage 1 and Stage 2 must both pass.</p></div>
```

Question 1: Will the predicted route pass budget rule? Use pessimistic margins. Question 2: How valuable is it expected to be? Use expected finish and score formula.

Stage 1 (5.3), before adding ordinary j:

$$t+p(c_{ij}+g_fc_{jG})+r\le L.$$

Stage 2, when selecting candidate state at last node:

$$
F=t+g_fc_{\ell G},\qquad
G_2=t_0+p(F-t_0)+r\le L.
$$

p=padding, gf=goal factor, r=reserve, t0=elapsed at planning origin. Model prefix is part of remaining plan. Candidate **score time is F**, not G2. Stage1 must also pass along its path. Model checks not guarantee of physical success.

```{raw} html
<div class="hb-card"><div class="hb-title">One expected finish, two downstream uses</div><div class="m12-steps"><div class="m12-step"><b class="">Raw t</b><br><span class="hb-caption">Elapsed</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">+ gf·goal</b><br><span class="hb-caption">Leg</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Exp. F</b><br><span class="hb-caption">Score</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Gate</b><br><span class="hb-caption">Pad+res</span></div></div><p class="hb-caption">Stage 2 pads F − t₀, not already elapsed t₀.</p></div>
```

## 12. Goal factor versus pad — worked calculation

```{raw} html
<div class="hb-card"><div class="hb-title">Goal-specific inflation belongs in F</div><div class="m12-barlabel"><span>Raw goal leg</span><b>40 s</b></div><div class="m12-track"><div style="background:#2563eb;width:86.96%"></div></div><div class="m12-barlabel"><span>Adjusted 1.15 × 40</span><b>46 s</b></div><div class="m12-track"><div style="background:#d97706;width:100.00%"></div></div><p class="hb-caption">Adds 6 s to expected finish; pad/reserve filter separately.</p></div>
```

t0=12 s, predicted remaining ordinary travel210, raw final goal40. Raw total262. Goal factor1.15 adds6, expected F=268. p1.03, r6: Stage2 $12+1.03(268-12)+6=281.68$ (18.32 s slack). All eight qualifying: expected score $110(2-268/300)=121.733333$.

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/dual-ledger.svg" alt="Stage 2 gate for expected finish 268 s" loading="lazy"></figure>
```

Wrongly scoring with281.68 yields116.717333, 5.016 lower than expected-score model. Pessimistic margin filters; goal-specific inflation stays in expected finish because model assumes the goal takes longer. “Realistic” means nominal estimate, not actual measurement.

```{raw} html
<iframe class="m54-frame" title="Expected finish versus whole-plan gate" src="../_static/interactive/module-5.4/gate-score.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Ranking can also change with incorrect objective. A base70 F110, B base110 F285, p1.03/r6/start0: gates119.3,299.55 both pass. Expected scores114.3333,115.5 (B wins); gate-as-time gives112.1633,110.165 (A wins). Accidentally scoring padding changes your objective.

```{raw} html
<div class="hb-card"><div class="hb-title">Wrongly scoring gate time can reverse rank</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Route</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">F</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Gate</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Expected score</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Gate-as-time</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">A partial</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">110</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">119.30</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">114.333</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">112.163</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">B complete</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">285</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">299.55</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">115.500</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">110.165</td></tr></tbody></table></div><p class="hb-caption">Correct expected objective picks B; padded score picks A.</p></div>
```

```{raw} html
<iframe class="m54-frame" title="Show why ranking by gate time is different" src="../_static/interactive/module-5.4/ranking-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 13. Same Held–Karp notebook, changed terminal selection

```{raw} html
<div class="hb-card"><div class="hb-title">Same subset notebook, new final decision</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">DP population</span><p>Stage 1 checks each leg<br>Keep min raw prefix<br>Store parent pointer</p></div><div class="hb-panel"><span class="hb-badge green">Terminal choice</span><p>Add adjusted home<br>Stage 2 checks full plan<br>Compare expected score</p></div></div><p class="hb-caption">No repeated searches required.</p></div>
```

For static additive costs, minimum raw prefix in each admissible state (mask,last) suffices if feasibility monotone in time and reward depends on mask, qualifying goal and finish instead of path history.

Same state implies identical count and last→goal cost. Earlier prefix admits every continuation of later feasible prefix, gives no later Stage2 total and no lower expected score at same base. This is dominance from 5.3.

```{raw} html
<div class="hb-card"><div class="hb-title">Earlier time dominates within the same state</div><div class="m12-barlabel"><span>Same base 70, F = 160</span><b>102.67</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><div class="m12-barlabel"><span>Same base 70, F = 195</span><b>94.50</b></div><div class="m12-track"><div style="background:#d97706;width:92.05%"></div></div><p class="hb-caption">Same mask &amp; last, identical future → earlier raw wins.</p></div>
```

No need to rebuild DP per objective candidate. Fill reachable minimum-time notebook once, test each candidate's Stage2, score and remember best; reconstruct with parent pointers. If report levels, residual velocity, battery, time windows or history change costs/reward, a richer state/constraint may be needed.

## 14. Code reading — selection loop

```{raw} html
<div class="hb-card"><div class="hb-title">Selection over every reachable terminal state</div><div class="m12-steps"><div class="m12-step"><b class="blue">State</b><br><span class="hb-caption">M, last, t</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">+ home</b><br><span class="hb-caption">Exp. F</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Stage 2</b><br><span class="hb-caption">≤ L?</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Compare</b><br><span class="hb-caption">Best</span></div></div><p class="hb-caption">Parent reconstruction follows the winning state.</p></div>
```

Source-described snippet (ordinary indexing is zero-based; matrix includes start and goal):

~~~python
home = [goal_factor * c[i][gi] for i in range(n + 2)]
fin0 = t_start + home[0]
choice = (mission_score(1, n == 0, fin0), fin0, 0, -1)
for (mask, last), (t, _) in best.items():
    fin = t + home[last + 1]
    if t_start + pad * (fin - t_start) + reserve > time_limit:
        continue
    cnt = bin(mask).count("1")
    sc = mission_score(cnt + 1, cnt == n, fin)
    if (sc > choice[0] + 1e-9 or
            (abs(sc - choice[0]) <= 1e-9 and fin < choice[1])):
        choice = (sc, fin, mask, last)
~~~

Tuple: score, expected finish, mask, last. Comparator uses first two explicitly, not lexicographic comparison of entire tuple. cnt+1 assumes qualifying goal, cnt==n models strict completion gate. Empty mask zero, last sentinel -1.

```{raw} html
<div class="hb-card"><div class="hb-title">Store four values in the winning tuple</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">score</span><p>Primary objective</p></div><div class="hb-panel"><span class="hb-badge blue">finish</span><p>Tie-breaker</p></div><div class="hb-panel"><span class="hb-badge">mask</span><p>Visited set (backtrack)</p></div><div class="hb-panel"><span class="hb-badge">last</span><p>Final stop (backtrack)</p></div></div><p class="hb-caption">mask and last reconstruct the route.</p></div>
```

The snippet initializes direct-goal baseline without Stage2 check. It is fallback intent, not guaranteed feasible. Teaching solver checks baseline gate for valid comparison and flags an infeasible fallback if no candidate fits. This is an educational defensive distinction, not a project-code change.

## 15. Walk through terminal selection

Recall 5.3 boundary fixture: n=3 ordinary; p1.05/gf1/r6/start0. Three pair states and three singletons survive. Goal-only F100 score16.666667.

```{raw} html
<div class="hb-card"><div class="hb-title">Boundary fixture: selection across masks</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Ordinary set</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">F (s)</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Stage 2</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Score</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Empty</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">100</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">111</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">16.667</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">1</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">160</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">174</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">29.333</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">200</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">216</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">26.667</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">210</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">226.5</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">26.000</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">1, 2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">240</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">258</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">36.000</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">1, 3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">260</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">279</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">34.000</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">3, 2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">250</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">268.5</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">35.000</td></tr></tbody></table></div><p class="hb-caption">Goal factor 1, p = 1.05, reserve 6, t₀ = 0.</p></div>
```

Candidate 1,2 F240 gate258 score36. Candidate1,3 F260 score34. Candidate3,2 F250 score35. All pass Stage2, choose1,2. Full mask unreachable under Stage1. Singleton1 F160 score29.3333, so it cannot replace36. Maximum spans all evaluated masks.

```{raw} html
<div class="hb-card"><div class="hb-title">Highest eligible score wins</div><div class="m12-barlabel"><span>Direct G</span><b>16.67</b></div><div class="m12-track"><div style="background:#9ca3af;width:46.30%"></div></div><div class="m12-barlabel"><span>1 + G</span><b>29.33</b></div><div class="m12-track"><div style="background:#2563eb;width:81.48%"></div></div><div class="m12-barlabel"><span>2 + G</span><b>26.67</b></div><div class="m12-track"><div style="background:#2563eb;width:74.07%"></div></div><div class="m12-barlabel"><span>3 + G</span><b>26.00</b></div><div class="m12-track"><div style="background:#2563eb;width:72.22%"></div></div><div class="m12-barlabel"><span>1, 2 + G</span><b>36.00</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><div class="m12-barlabel"><span>1, 3 + G</span><b>34.00</b></div><div class="m12-track"><div style="background:#d97706;width:94.44%"></div></div><div class="m12-barlabel"><span>3, 2 + G</span><b>35.00</b></div><div class="m12-track"><div style="background:#d97706;width:97.22%"></div></div><p class="hb-caption">Select 1, 2 at 240 s.</p></div>
```

Same score? Prefer faster finish, a secondary objective. Count-first could choose differently on the chain fixture in Section9.

```{raw} html
<iframe class="m54-frame" title="Editable score-first versus count-first solver" src="../_static/interactive/module-5.4/matrix-solver.html" height="2450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Editable JSON matrix presets: boundary, no margin, genuine count-vs-score, blocked goal, zero ordinary. Both choices and independent enumeration; null unavailable directed edge, 2–9 nodes. Score uses both stages; source count variant uses Stage1 and raw gf1. Comparing objectives with different eligibility/goal factor does not isolate objective. Chain case sets gf1 and both candidate routes pass both stages.

## 16. Floating-point numbers — exact equality can be brittle

```{raw} html
<div class="hb-card"><div class="hb-title">Two near-equal times yield distinct floats</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Route A</span><p>150.0000000000 s<br>165.0 points<br>Earlier finish</p></div><div class="hb-panel"><span class="hb-badge blue">Route B</span><p>150.0000000001 s<br>164.99999999996334<br>Later finish</p></div></div><p class="hb-caption">Analytic gap ≈ 3.667 × 10⁻¹¹, not zero.</p></div>
```

Eight total qualify, base110. A finishes150.0000000000; B150.0000000001 s. Analytic score difference:

$$\Delta S=110/300\times10^{-10}=3.6666667\times10^{-11}.$$

Python binary64 with source formula order:

~~~python
a = 110 * (1 + (300 - 150.0) / 300)
b = 110 * (1 + (300 - 150.0000000001) / 300)
print(repr(a), repr(b), a-b)
# 165.0 164.99999999996334 3.666400516522117e-11
~~~

Distinct numbers. At165, spacing between neighboring binary64 numbers about $2.84217\times10^{-14}$, so separation roughly1290 ULPs (units in last place), **not** beyond double precision. Tiny difference may be practically meaningless to this model.

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/ulp-scale.svg" alt="Tolerance is much larger than float spacing" loading="lazy"></figure>
```

Literal nine total base120: scores180.0 and approximately179.99999999996; difference about4×10⁻¹¹. Both examples are distinct yet within tolerance.

## 17. Epsilon tie-breaking — the actual comparison

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/epsilon-band.svg" alt="Absolute epsilon band around incumbent" loading="lazy"></figure>
```

Absolute tolerance $\varepsilon=10^{-9}$ points. Candidate score greater than incumbent by more than epsilon wins even if slower. If $|S_c-S_b|\le\varepsilon$, earlier finish wins. Same finish in band: keep incumbent. Below by more than epsilon: reject.

| Incumbent | Candidate | Decision |
|---|---|---|
| 165.0 at150.0000000001 | 164.99999999996 at150 | earlier within band→candidate |
| 165.0 at150 | 165.00000000004 at150.0000000001 | later within band→incumbent |
| 165.0 at150 | 165.00001 at190 | score wins despite slower finish |

Comparator-only examples, not necessarily same-base routes. Actual Lab B same-base pair: A earlier and microscopically higher; A wins regardless of examination order. Tolerance changes policy, not arithmetic.

```{raw} html
<div class="hb-card"><div class="hb-title">Pairwise comparison as written in the source</div><div class="m12-steps"><div class="m12-step"><b class="green">Δs &gt; ε?</b><br><span class="hb-caption">Update</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">|Δs| ≤ ε?</b><br><span class="hb-caption">No: keep</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">T &lt; Tbest?</b><br><span class="hb-caption">Update</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="">Else</b><br><span class="hb-caption">Retain</span></div></div><p class="hb-caption">Do not treat epsilon as exact float equality.</p></div>
```

```{raw} html
<iframe class="m54-frame" title="Compare binary64 scores and source tolerance" src="../_static/interactive/module-5.4/epsilon-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 18. Subtle limitation — pairwise tolerance is not transitive

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/epsilon-chain.svg" alt="Pairwise epsilon chaining can drift" loading="lazy"></figure>
```

A score100, B=100−0.7e−9, C=100−1.4e−9, successively earlier finishes A100 s, B90, C80. Sequential A→B→C: B replaces A within epsilon, then C replaces B within epsilon, yet C is more than epsilon below A. Different evaluation order can change outcome.

This is an abstract comparator example, not claimed to be generated by given bases. A deterministic alternative, if appropriate for real repo, is first find global max score; choose earliest finish among all candidates within epsilon of that maximum; use stable key if finishes equal. Both comparators included for education. Do not silently change production policy.

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/global-band.svg" alt="Global tolerance band avoids sequential drift" loading="lazy"></figure>
```

```{raw} html
<iframe class="m54-frame" title="Explore tolerance chaining" src="../_static/interactive/module-5.4/epsilon-chain.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 19. Straight home: essential fallback, not guarantee

With n>0, direct goal with zero ordinary has assumed one passed, no bonus: modeled score $10(2-F/300)$ if F valid. At F100 score16.666667. If n=0, goal-only is complete: base40, F100 score66.666667.

```{raw} html
<div class="hb-card"><div class="hb-title">Zero ordinary stops: two different bases</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">n &gt; 0</span><p>One assumed goal pass<br>No completion bonus<br>Base 10, F100 → 16.67</p></div><div class="hb-panel"><span class="hb-badge green">n = 0</span><p>All required qualified<br>Completion bonus applies<br>Base 40, F100 → 66.67</p></div></div><p class="hb-caption">Goal must actually qualify.</p></div>
```

Suppose elapsed290, raw goal20. Without margins finish310. gf1.15 gives F313; pad1.03/r6 gate $290+1.03(23)+6=319.69$. Direct route exists as intent but fails budget. Cannot guarantee report, valid score or stop-clock. Unavailable goal, unsafe motion, stale navigation, abort, report or hard-stop may also defeat it.

```{raw} html
<div class="hb-card"><div class="hb-title">Direct home can still exceed the deadline (limit 300 s)</div><div class="m12-barlabel"><span>Expected finish w/ gf</span><b>313 s</b></div><div class="m12-track"><div style="background:#dc2626;width:97.91%"></div></div><div class="m12-barlabel"><span>Whole gate w/ pad + res</span><b>319.69 s</b></div><div class="m12-track"><div style="background:#dc2626;width:100.00%"></div></div><p class="hb-caption">Elapsed 290, raw goal 20, gf 1.15, pad 1.03, reserve 6.</p></div>
```

```{raw} html
<iframe class="m54-frame" title="Check goal-only fallback" src="../_static/interactive/module-5.4/home-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Teaching planner flags no model-feasible candidates. Actual robot follows authorized abort, hard-stop, finish/report and hold logic. Source reports goal required and has a hold; don't bypass them. Multiplier at valid finish300 is still1.

## 20. W4 Normal — reconstruct the 12-second startup offset

```{raw} html
<figure class="m54-figure m54-photo"><img src="../_static/images/module-5.4/photos/stop-clock.jpg" alt="Real laboratory stop clock, 21 February 2023; clock-origin analogy, not the simulator or judge clock." loading="lazy"><figcaption>Real laboratory stop clock, 21 February 2023; clock-origin analogy, not the simulator or judge clock. Photo: <a href="https://commons.wikimedia.org/wiki/File:Stop_clock.jpg">SAHAYA RAJAN S</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized JPEG.</figcaption></figure>
```

Source W4 v1.7: old planning offset12 s, raw all-eight estimate274, pad1.05, reserve15. Under eight-total convention CP11 reportedly dropped, seven passed including goal at reported judge225.8 s. Old check:

$$12+1.05(274)+15=314.7>300.$$

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/w4-old.svg" alt="W4 old whole-plan arithmetic" loading="lazy"></figure>
```

Same raw future with planning offset0 from Mission Start gives $1.05(274)+15=302.7$ seconds, **2.7 s over**. The source says 299.7; this is an arithmetic error. Correcting clock alone does not make this whole-plan check pass. Even a whole-plan pass would not prove all Stage1 checks pass. Count-first cannot select full if eligibility rejects it; immediate arithmetic cause clock offset plus margins, not intentional preference for seven. Objective improvement is separate.

```{raw} html
<div class="hb-card"><div class="hb-title">Changing only clock origin buys 12 s (limit 300 s)</div><div class="m12-barlabel"><span>Old offset 12</span><b>314.7 s</b></div><div class="m12-track"><div style="background:#dc2626;width:100.00%"></div></div><div class="m12-barlabel"><span>Offset 0</span><b>302.7 s</b></div><div class="m12-track"><div style="background:#dc2626;width:96.19%"></div></div><p class="hb-caption">Clock-only still fails: 302.7 &gt; 300 s.</p></div>
```

Reported score $70(2-225.8/300)=87.313333$ →87.3. Reported spare62 differs from 300−225.8=74.2; subtracting separate startup12 yields62.2. Plausible reconciliation, not verified clock alignment. Confirm events /ib2_user/start, Mission Start, reporting and actual judge clock.

```{raw} html
<div class="hb-card"><div class="hb-title">Spare time depends on clock origin</div><div class="m12-barlabel"><span>300 − 225.8</span><b>74.2 s</b></div><div class="m12-track"><div style="background:#2563eb;width:100.00%"></div></div><div class="m12-barlabel"><span>Minus startup 12</span><b>62.2 s</b></div><div class="m12-track"><div style="background:#d97706;width:83.83%"></div></div><div class="m12-barlabel"><span>Source reported</span><b>≈62 s</b></div><div class="m12-track"><div style="background:#9ca3af;width:83.56%"></div></div><p class="hb-caption">Reconciliation only; verify actual timestamps.</p></div>
```

## 21. v1.8 — isolate each effect

Source changes: use Mission Start, score objective, pad1.03/reserve6/goal factor1.15. Rounded raw route274, illustrative raw goal portion40; gf adds6; F≈280. Stage2 $1.03(280)+6=294.4$ (5.6 s slack). If all eight qualify: $110(2-280/300)=117.333333$.

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/w4-new.svg" alt="Revised modeled full route fits Stage 2" loading="lazy"></figure>
```

| Arithmetic scenario | Gate (s) | Slack (s) |
|---|---:|---:|
| Old offset12, p1.05/r15, raw future | 314.70 | −14.70 |
| Clock-only, offset0 | 302.70 | −2.70 |
| New p/r, raw gf1 | 288.22 | 11.78 |
| New p/r, expected adjusted F280 | 294.40 | 5.60 |

```{raw} html
<div class="hb-card"><div class="hb-title">Separate clock and margin changes (limit 300 s)</div><div class="m12-barlabel"><span>Old offset + margins</span><b>314.7 s</b></div><div class="m12-track"><div style="background:#dc2626;width:100.00%"></div></div><div class="m12-barlabel"><span>Clock-only</span><b>302.7 s</b></div><div class="m12-track"><div style="background:#dc2626;width:96.19%"></div></div><div class="m12-barlabel"><span>New pad/res, raw goal</span><b>288.22 s</b></div><div class="m12-track"><div style="background:#16a34a;width:91.59%"></div></div><div class="m12-barlabel"><span>New + adj. goal</span><b>294.4 s</b></div><div class="m12-track"><div style="background:#16a34a;width:93.55%"></div></div><p class="hb-caption">Individual arithmetic scenarios from rounded source inputs.</p></div>
```

Reported actual87.3 versus modeled117.3333 difference30.03; using recomputed87.313333 gives30.02. **Not 30 confirmed recovered points from a measured rerun.** Source describes a course expectation/replay; no W5 result supplied here. Multiple variables changed including margins. Need paired evidence to attribute changes, confirm controller unchanged and verify actual result.

```{raw} html
<div class="hb-card"><div class="hb-title">Reported actual versus modeled replay</div><div class="m12-barlabel"><span>Reported 7 total</span><b>87.30</b></div><div class="m12-track"><div style="background:#d97706;width:74.40%"></div></div><div class="m12-barlabel"><span>Modeled all 8 @ 280 s</span><b>117.33</b></div><div class="m12-track"><div style="background:#16a34a;width:100.00%"></div></div><p class="hb-caption">Difference ≈ 30.03 pt (expected, not re-measured).</p></div>
```

```{raw} html
<iframe class="m54-frame" title="W4 clock offset, margin and score comparison" src="../_static/interactive/module-5.4/w4-ledger.html" height="1750" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 22. Macro planning versus flight controller

In a race, strategy chooses which path is valuable/legal; athlete controls actual motion. The result is actual qualifying finish, not the prediction.

```{raw} html
<div class="hb-card"><div class="hb-title">Planning and control form different layers</div><div class="m12-steps"><div class="m12-step"><b class="green">Objective</b><br><span class="hb-caption">Subset</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Route</b><br><span class="hb-caption">Matrix</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Control</b><br><span class="hb-caption">Motion</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Judge</b><br><span class="hb-caption">Reports</span></div></div><p class="hb-caption">Controller change can shift assumed costs and margins.</p></div>
```

With new controller (source mentions fan, W13 MPC and S8 fly-through), leg cost and prediction error can change. If fly-through carries residual velocity to next leg, static matrix and minimum-time state may require enrichment. Score can remain objective, but clock, budget, reports and cost assumptions need validation.

## 23. Practice — labs and checkpoint quiz

```{raw} html
<figure class="m54-figure m54-photo"><img src="../_static/images/module-5.4/photos/trophy.jpg" alt="Anthony Cup trophy, 12 May 2002; general award analogy, not a KiboRPC prize." loading="lazy"><figcaption>Anthony Cup trophy, 12 May 2002; general award analogy, not a KiboRPC prize. Photo: <a href="https://commons.wikimedia.org/wiki/File:Anthony_Cup.jpg">Polomad</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized JPEG.</figcaption></figure>
```

- **Lab A:** calculate both count conventions, score difference, tie time.
```{raw} html
<iframe class="m54-frame" title="Lab A — Count convention and threshold" src="../_static/interactive/module-5.4/lab-a.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab B:** compute binary64 score and epsilon decision, distinguish tolerance from machine precision.
```{raw} html
<iframe class="m54-frame" title="Lab B — Epsilon and precision" src="../_static/interactive/module-5.4/lab-b.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab C:** compare nominal score and gated feasibility; demonstrate ranking flip.
```{raw} html
<iframe class="m54-frame" title="Lab C — Feasibility and score" src="../_static/interactive/module-5.4/lab-c.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab D (extra):** reproduce directed chain and prove smaller feasible subset can outscore full.
```{raw} html
<iframe class="m54-frame" title="Lab D — A full route can lose" src="../_static/interactive/module-5.4/lab-d.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab E (extra):** goal-only fallback with zero ordinary and insufficient budget.
```{raw} html
<iframe class="m54-frame" title="Lab E — Straight home" src="../_static/interactive/module-5.4/lab-e.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab F (extra):** W4 clock, margin and score ledgers; arithmetic vs causal evidence.
```{raw} html
<iframe class="m54-frame" title="Lab F — Correct W4 arithmetic" src="../_static/interactive/module-5.4/lab-f.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab G (extra):** epsilon chaining and deterministic global band; run independent Python verification.
```{raw} html
<iframe class="m54-frame" title="Lab G — Pairwise epsilon policy" src="../_static/interactive/module-5.4/lab-g.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m54-frame" title="Checkpoint quiz — answer before revealing" src="../_static/interactive/module-5.4/checkpoint-quiz.html" height="1950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 24. Glossary and next lesson

| Term | Meaning |
|---|---|
| Lexicographic objective | Rank primary criterion first; secondary only on tie. |
| Scalar objective | Rank combined number, e.g., score. |
| Ordinary checkpoint | Stop excluding fixed goal; needed for all-pass gate. |
| Total passed | Ordinary passed plus qualified goal. |
| Base points | Checkpoint values plus completion bonus if eligible. |
| Completion cliff | Discrete bonus jump at final required qualification. |
| Time multiplier | 2−T/L on valid finish interval. |
| Stage2 | Whole remaining plan budget with pad and reserve. |
| Goal factor | Adjust goal leg in expected finish; included in score. |
| Epsilon | Absolute score tolerance, not precision. |
| Fallback | Direct goal when no ordinary chosen; check estimated validity. |
| ULP | Spacing between nearby representable floats at given magnitude. |

```{raw} html
<div class="hb-card"><div class="hb-title">Next: target the checkpoint safely (Module 6.1)</div><div class="m12-steps"><div class="m12-step"><b class="blue">Plan</b><br><span class="hb-caption">Stops</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Target</b><br><span class="hb-caption">Aim</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Margin</b><br><span class="hb-caption">Buffer</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Pass</b><br><span class="hb-caption">Lv3</span></div></div><p class="hb-caption">Module 6.1 covers edge targeting and tolerance; Part 5 covers Simulation.</p></div>
```

**Module 6.1 — Edge targeting and tolerance study** (and next in sequence: **Part 5 — Simulation**). Source teaser: Lv3 modeled distance band 0.10 m, target offset 0.06 m. Margin 0.04 m. If actual pos error norm at most 0.024 m, worst-case distance by triangle inequality is 0.084 m (0.016 m margin). Outward error 0.02 → 0.08 m (within band); outward error 0.05 → 0.11 m (outside). Direction matters; attitude, hold and judge conditions separate. Reported error bounds are not universal guarantees. Edge targeting needs validated uncertainty.

```{raw} html
<figure class="m54-figure"><img src="../_static/images/module-5.4/edge-teaser.svg" alt="Target offset and outward position error" loading="lazy"></figure>
```

```{raw} html
<iframe class="m54-frame" title="Preview tolerance geometry for next module" src="../_static/interactive/module-5.4/edge-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Takeaway:** maximize expected score among candidates passing modeled feasibility, without mistaking an algebraic result, planned goal, tolerance or replay estimate for verified judge outcome.
