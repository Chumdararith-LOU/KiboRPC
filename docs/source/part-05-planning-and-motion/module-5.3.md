# Module 5.3 — Budgets, Orienteering & the Go-Home Rule

**Lesson 22 · Master track · 2–2.5 hours · Part 5: Planning and motion**

In Module 5.2, we found the cheapest route that visits every checkpoint. But suppose Int-Ball2 has only five minutes and that route takes six. A robot that knows the shortest full route still needs to answer a more important question: **which checkpoints should I attempt, and when must I return to the goal?**

```{raw} html
<figure class="m53-figure m53-photo"><img src="../_static/images/module-5.3/photos/int-ball2-nasa-2024.jpg" alt="Actual Int-Ball2 floating in Kibo, 27 February 2024." loading="lazy"><figcaption>Actual Int-Ball2 floating in Kibo, 27 February 2024. Photo: <a href="https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg">NASA Johnson Space Center</a> · Public domain (NASA); resized copy.</figcaption></figure>
```

This lesson makes the planner's promise and the live controller's enforcement consistent. We will use a five-node course small enough to solve by hand, then see exactly how the same Held–Karp notebook can evaluate all subsets.

**Prerequisites:** 5.1 (leg-time prediction), 5.2 (Held–Karp), 4.1–4.3 (reporting, clock), 1.2 (strict completion gate).

**Project files discussed:** planner.py (plan_route_budget, plan_route_score, ok), user_template.py (__fly_course, __retry_fits, timing constants), test_offline.py (test_score_planner_is_optimal).

**Evidence boundary:** the supplied Lesson 22 is retained byte-for-byte in the ZIP. We explain its reported logic and recompute its examples; the actual code, current rulebook, logs and course files were not supplied. All worked examples and interactive activities are static/offline models, not flight results or guarantees. The score model assumes every visited checkpoint earns Lv3 including goal, a 30-point completion bonus only for all required checkpoints, and the lesson's time multiplier. Verify actual rule version, clock origin, report conditions, goal hold and hard stop in the repository.

## 1. From route ordering to choosing what fits

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/boundary-overview.svg" alt="All checkpoints versus a feasible subset" loading="lazy"></figure>
```

Last time: given eleven ordinary checkpoints, find the cheapest order. This time: choose both **which** checkpoints and **their order** within a deadline. This is called **orienteering**, a prize-collecting route problem.

The supplied study reports median fastest full routes of 317 s (Hard) and 368 s (Very hard) against a 300 s limit. These are model-study values, not demonstrated durations on every course. Even the best full order can be infeasible.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/reported-full.svg" alt="Reported median fastest full-route time" loading="lazy"></figure>
```

The planner can choose a smaller subset and still reach the goal. The goal is special: it is not an ordinary optional stop. It is always the final destination and, under the modeled rule, counts as a scoring checkpoint. Start/dock is not scored in this example.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/fixed-goal.svg" alt="The goal is fixed; ordinary stops are optional" loading="lazy"></figure>
```

## 2. Analogy — walk home before sunset

```{raw} html
<figure class="m53-figure m53-photo"><img src="../_static/images/module-5.3/photos/trail.jpg" alt="Real Mount Vernon Trail mile-zero marker, 8 April 2009. Trailhead analogy, not the hypothetical route." loading="lazy"><figcaption>Real Mount Vernon Trail mile-zero marker, 8 April 2009. Trailhead analogy, not the hypothetical route. Photo: <a href="https://commons.wikimedia.org/wiki/File:MountVernonTrail_MileZero.jpg">Bobco85</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized JPEG.</figcaption></figure>
```

Imagine you leave a trailhead at 3:00 p.m. and must return to your car by 4:00 p.m. You have 60 minutes. There are scenic viewpoints at different distances. At each junction, ask: "if I visit the next viewpoint, can I still go straight back before dark?"

Suppose 32 minutes have passed. The viewpoint is 12 minutes away and the return is 15 minutes. Add a 4-minute buffer: 32+12+15+4=63 minutes. **Do not take that branch**. Instead, return from the current junction when feasible.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/hiking-branch.svg" alt="At a junction, check the proposed detour" loading="lazy"></figure>
```

A planner that sends you along this branch despite knowing the same costs and deadline is making a promise its own enforcement rejects. A planner that rejects a branch because of an excessive buffer may also lose a viewpoint unnecessarily. Buffers are risk controls, not actual trail segments.

## 3. Analogy — fuel, traffic and flight connections

```{raw} html
<figure class="m53-figure m53-photo"><img src="../_static/images/module-5.3/photos/taxis.jpg" alt="Real taxis lined up in Seattle. Fuel-budget analogy." loading="lazy"><figcaption>Real taxis lined up in Seattle. Fuel-budget analogy. Photo: <a href="https://commons.wikimedia.org/wiki/File:Taxis_lining_up.jpg">Jan Tik</a> · CC BY 2.0 <a href="https://creativecommons.org/licenses/by/2.0/">license</a>; resized preview.</figcaption></figure>
```

A taxi driver has a limited supply of fuel. They need enough for the passenger's trip, the trip back to the depot, and a reserve. Traffic or uncertainty may inflate both future leg estimates. The fuel already burned should not be inflated again.

```{raw} html
<figure class="m53-figure m53-photo"><img src="../_static/images/module-5.3/photos/fuel-gauge.jpg" alt="Real car dashboard with speedometer, tachometer, fuel indicator and temperature gauge, 21 January 2006." loading="lazy"><figcaption>Real car dashboard with speedometer, tachometer, fuel indicator and temperature gauge, 21 January 2006. Photo: <a href="https://commons.wikimedia.org/wiki/File:Tach-sped-gauges.jpg">Max Kramer (uploader)</a> · Public domain (author dedication); resized JPEG.</figcaption></figure>
```

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/fuel-budget.svg" alt="Fuel reserve analogy" loading="lazy"></figure>
```

If a booking agent accepts a 20-minute connection while the airport's applicable policy needs 45 minutes, the second flight may be impossible. If the agent unnecessarily requires 120 minutes for a connection that would work in 60, opportunities are lost. The lesson uses this analogy, not an actual airport rule.

```{raw} html
<figure class="m53-figure m53-photo"><img src="../_static/images/module-5.3/photos/airport.jpg" alt="Real CDG airport terminal gates K32 and K33, 13 May 2014. Layover analogy, not a connection-policy source." loading="lazy"><figcaption>Real CDG airport terminal gates K32 and K33, 13 May 2014. Layover analogy, not a connection-policy source. Photo: <a href="https://commons.wikimedia.org/wiki/File:CDG_terminal_gates_K32_and_K33.jpg">Ypsilon from Finland</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized copy.</figcaption></figure>
```

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/promise-enforcement.svg" alt="The promise must match enforcement" loading="lazy"></figure>
```

The same conceptual feasibility rule should be implemented at planning and execution, while execution uses newly measured conditions. Deliberately different conservative policies must be documented, not mistaken for identical behavior.

## 4. The score and the completion cliff

Let $n$ be the number of ordinary stops, $k$ the number visited, and assume the goal is successfully scored at Lv3. The simplified score model used in this lesson is

$$
B(k)=10(k+1)+30\,\mathbf{1}[k=n],\qquad M(T)=2-\frac{T}{300},\qquad S=B(k)M(T).
$$

We use this formula only for valid modeled finishes in $[0,300]$ s in the score demonstrations. A candidate that cannot reach the goal in time is not a valid scored completion. The model intentionally excludes intermediate lower levels, other penalties and actual judge outcomes.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/score-cliff.svg" alt="Completion cliff at identical 240 s finish" loading="lazy"></figure>
```

Example: $n=3$, finish at 240 s. Visit two ordinary stops plus goal: base 30, multiplier 1.2, score 36. Visit all three plus goal at that same finish: base 70, score 84. The last missing ordinary checkpoint is worth 10+30=40 base points **if it turns an otherwise incomplete mission into a complete one**. Skipping an additional checkpoint once the gate is already lost costs only 10 base points at fixed finish; actual score differences also depend on time.

```{raw} html
<iframe class="m53-frame" title="Explore the checkpoint completion cliff" src="../_static/interactive/module-5.3/score-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The graph shows why missing the final required checkpoint can be expensive. It is not a proof that every possible all-stop route commands a higher score than every partial route, nor that every skip costs 40 points.

## 5. One Held–Karp pass covers all subsets

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/subset-lattice.svg" alt="One notebook spans every subset" loading="lazy"></figure>
```

The notebook from 5.2 already stores a state for each nonempty visited subset and last node: $D[M,\ell]$. For three ordinary stops, the masks are 000 (empty), 001, 010, 011, 100, 101, 110, 111. The empty route is handled separately. For eleven ordinary stops, $2^{11}=2,048$ subsets including empty.

For a full route, choose from the full mask only. For budget planning, select from **all** eligible masks and last nodes. You don't run Held–Karp once per mask.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/selection-change.svg" alt="Same DP states, different terminal selection" loading="lazy"></figure>
```

The exact full finite graph count of valid nonempty states is $n2^{n-1}$; valid forward transition attempts are $n(n-1)2^{n-2}$ for $n\ge2$. With $n=11$, these are 11,264 and 56,320. Dense cells per table are $n2^n=22,528$.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/subset-counts.svg" alt="Counting the full eleven-stop table" loading="lazy"></figure>
```

## 6. How much work does reuse save?

Remember that Module 5.2 distinguished counts from measured runtime. Use the **same** proxy for both methods: dense cells per table + valid transitions,

$$
P(k)=k2^k+k(k-1)2^{k-2}\quad(k\ge2),\qquad P(0)=0,\ P(1)=2.
$$

If you independently solve every subset, for each size $k$ there are $\binom{n}{k}$ subsets. The sum is

$$
\sum_{k=0}^n \binom{n}{k}P(k)
=2n3^{n-1}+n(n-1)3^{n-2}\quad(n\ge2).
$$

For eleven stops, the one-pass proxy is 78,848, and the repeated-subset proxy is 3,464,208, so the ratio is **43.9353×**. The source's 9,959,598 is the sum of the looser scale $k^2 2^k$; comparing it to 78,848 mixes counting definitions. Using that scale consistently gives 9,959,598 / 247,808 ≈40.19×.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/count-comparison.svg" alt="Consistent proxy: reused versus repeated" loading="lazy"></figure>
```

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/middle-lattice.svg" alt="Repeated solves peak near the middle" loading="lazy"></figure>
```

The biggest contribution to the consistent repeated-work sum is size 8: 165 subsets × 5,632 = 929,280. It is not the full set. There are many possible middle-sized groups.

```{raw} html
<iframe class="m53-frame" title="Compare one pass with repeated subsets" src="../_static/interactive/module-5.3/count-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

No runtime ratio is guaranteed. Dense scans, inner membership checks, matrix construction, dictionary overhead and pruning all affect execution.

## 7. The go-home inequality — translate each term

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/go-home-geometry.svg" alt="Before leaving i, budget both future legs" loading="lazy"></figure>
```

Suppose the robot is at node $i$, considering checkpoint $j$, with goal $G$. Let $c(i,j)$ be the modeled duration of the leg including whatever settle convention is used. Define $h(j)=g_f c(j,G)$, where $g_f$ inflates only the goal leg. Let $p$ be padding, $r$ reserve, $L$ limit. The standard gate is

$$
t+p\big(c(i,j)+g_fc(j,G)\big)+r\le L.
$$

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/gate-terms.svg" alt="Read the inequality from left to right" loading="lazy"></figure>
```

| Symbol | Plain English | Units |
|---|---|---|
| $t$ | elapsed time at decision (measured live, modeled during planning) | s |
| $c(i,j)$ | predicted next leg | s |
| $c(j,G)$ | predicted direct goal leg | s |
| $g_f$ | goal-specific factor | dimensionless |
| $p$ | general future prediction margin | dimensionless |
| $r$ | extra time allowance for omitted overhead | s |
| $L$ | modeled budget, often 300 | s |

Example: $t=180$, next leg 40 s, goal leg 45 s, $p=1.03$, $g_f=1.15$, reserve 6 s. First calculate adjusted goal $51.75$. Future total $40+51.75=91.75$. Padded future $94.5025$. Gate $180+94.5025+6=280.5025$ s. Slack $19.4975$ s, so the model accepts this departure.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/gate-waterfall.svg" alt="Worked gate: 280.5025 s fits" loading="lazy"></figure>
```

```{raw} html
<iframe class="m53-frame" title="Compute the next-leg plus return gate" src="../_static/interactive/module-5.3/gate-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Equality is accepted in the mathematical inequality. In implementation, time sources, rounding, cancellation and judge semantics must be verified; a margin inequality does not prove collision-free flight or successful goal reporting.

## 8. Why only the future is padded

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/past-future.svg" alt="Do not inflate time already spent" loading="lazy"></figure>
```

At a live decision, the last 12 seconds were already measured. Applying 5% uncertainty to those 12 seconds adds 0.6 s unnecessarily. Prediction uncertainty belongs to future estimates. During offline planning, however, the earlier prefix is a **raw predicted** elapsed time; it is not a measurement. Stage 1 intentionally accumulates modeled prefix time without padding it. Stage 2 later hedges the whole remaining plan.

The notes give a W4 replay calculation: startup offset 12 s, remaining raw estimate 274 s, padding 1.05 and reserve 15 s.

$$
12+1.05(274)+15=314.7\ \text{s}>300.
$$

Wrong alternative: $(12+274)1.05+15=315.3$ s. The difference is 0.6 s, exactly $(1.05-1)12$. Both reject this case, but only the first matches the supplied arithmetic.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/w4-padding.svg" alt="W4 arithmetic: past must remain unpadded" loading="lazy"></figure>
```

```{raw} html
<iframe class="m53-frame" title="Pad the future, not the pre-plan elapsed" src="../_static/interactive/module-5.3/padding-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 9. The prefix rule is stronger than just a finish check

A conventional orienteering solver may check only the total route length. Here each departure is also checked against direct escape to goal. A future route via other checkpoints can be cheaper than a direct modeled edge if the time matrix is nonmetric (e.g. attitude/obstacle/model effects), and margins can make a direct return allowance more demanding. Even if a complete raw finish is within the limit, a prefix check can reject it.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/prefix-vs-total.svg" alt="Raw finish is not the departure gate" loading="lazy"></figure>
```

For example, prefix time 100 s, next leg 40, then direct goal 150, pad 1.05, reserve 6: gate = $100+1.05(190)+6=305.5$, although the raw direct finish is 290. A later two-leg continuation may be different, but the live rule checks the escape route available now. Model validity and feasibility of that actual escape must still be separately established.

## 10. Why one minimum-time representative is enough

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/dominance-state.svg" alt="Two histories, same visited set and last" loading="lazy"></figure>
```

Two paths reach the same state (visited set $M$, final node $\ell$). Prefix A took 120 s; prefix B took 155 s. Consider identical next leg 30 s and goal estimate 60 s, $p=1.05$, $r=6$.

A: $120+1.05(90)+6=220.5$ seconds. B: $155+1.05(90)+6=255.5$ seconds. A is always 35 seconds better at this check. If B passes, A passes; if B fails, A might still pass. Future raw increments are the same, so A stays no later for every common continuation.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/dominance-slack.svg" alt="Earlier prefix keeps its 35-second advantage" loading="lazy"></figure>
```

For the same mask and final node, the final home adjustment is identical. A has the same checkpoint base points and no later predicted finish, so its time-scaled score is at least as high. Count-then-finish also prefers A.

**Proof conditions:** static finite or unavailable nonnegative edge times; fixed nonnegative factors/reserve; deadline comparison monotone in elapsed time; objective depends on subset and nonincreasing finish. History-dependent battery, actual residual velocity, report levels, forbidden orderings, time windows or a reward for longer elapsed time can invalidate state sufficiency. Add relevant state if those effects matter. Pruning one infeasible arrival does not mean nobody can reach that state via a better predecessor.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/state-boundary.svg" alt="Dominance needs a sufficient state" loading="lazy"></figure>
```

## 11. Stage 1 — prune before inserting a state

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/dp-insertion.svg" alt="Insert only feasible transitions" loading="lazy"></figure>
```

Store only reachable feasible entries in a dictionary. For each ordinary stop $j$ that passes the gate from start, insert $(1\ll j,j)$ with raw elapsed $t_0+c(S,j)$ (using zero-based ordinary indices). For increasing nonempty masks, examine each existing state, try each unvisited stop, and only insert if the new leg passes. When two feasible candidates lead to exactly the same key, choose smaller raw time and save its parent.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/prune-flow.svg" alt="Rejected transition is not inserted" loading="lazy"></figure>
```

A pruned transition cannot participate in an admissible route under the stated rule. The reachable set can shrink when the budget is tight, although the source's implementation still loops over masks; pruning doesn't eliminate the outer scan. Worst-case complexity remains $O(n^2 2^n)$, with sparse storage potentially using fewer entries.

```{raw} html
<iframe class="m53-frame" title="Try one gated DP transition" src="../_static/interactive/module-5.3/relax-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 12. Stage 2 — hedge the complete remaining plan

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/stage-two.svg" alt="Two distinct feasibility horizons" loading="lazy"></figure>
```

The source describes two planners:

- Budget/count planner: Stage 1 at every visited ordinary checkpoint, raw goal factor 1 and count-then-finish selection.
- Score planner: Stage 1 with goal factor, and a second full-remaining-plan inequality when selecting a state.

Let $t_0$ be elapsed when planning began, $t_{prev}$ the stored prefix just before the final ordinary stop, and $S=c(i,j)+g_fc(j,G)$. Final modeled finish $F=t_{prev}+S$. Stage 1 final gate is $A=t_{prev}+pS+r$. Stage 2 asks

$$B=t_0+p(F-t_0)+r\le L.$$

Subtract:

$$
B-A=(p-1)(t_{prev}-t_0).
$$

For $p\ge1$ and $t_{prev}\ge t_0$, Stage 2 is at least as conservative; it is strictly stronger when $p>1$ and the modeled prefix after planning start is positive. If $p=1$ or no modeled prefix has elapsed, they coincide. If an intentionally optimistic $p<1$ were allowed, this ordering reverses; the teaching solver restricts $p\ge1$.

Example from the notes: $t_0=0$, $t_{prev}=200$, $S=85$, $p=1.05$, reserve 6. Stage 1 = 295.25 (pass); Stage 2 = 305.25 (fail). Raw finish 285. Difference = 10.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/stage-gap.svg" alt="A raw 285-second finish passes only Stage 1" loading="lazy"></figure>
```

```{raw} html
<iframe class="m53-frame" title="Compare final Stage 1 with whole-plan Stage 2" src="../_static/interactive/module-5.3/stage-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Now shift planning start to $t_0=40$. The same case's Stage 2 is $40+1.05(285-40)+6=303.25$, not 305.25; difference 8. The earlier 40 s is already elapsed before the planning run. Stage 2 is extra conservatism for risk, not a physical law.

## 13. The selection objective — more stops is not always more score

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/objectives.svg" alt="Decide what the planner maximizes" loading="lazy"></figure>
```

The source budget planner ranks candidates by $(k,-F)$: maximize ordinary stop count, and if equal choose earlier raw finish. The score planner ranks by modeled score using $k+1$ because goal counts, and $k=n$ to activate completion bonus. Its expected finish includes goal factor, not pad or reserve.

Straight home (empty ordinary subset) is always an operational candidate in the notes. The educational tools also include it; if its estimated return fails the relevant budget gate, flag it as an **urgent/infeasible model fallback**, not a guaranteed successful route. Returning to goal may still be the required action; actual mission safety, status and hard stop govern it.

Counterexample to count-first: there are three ordinary stops in the modeled course, but all three cannot fit. Candidate A visits one ordinary stop plus goal at 30 s. Candidate B visits two plus goal at 260 s.

- A: $(20)(1.9)=38$ points.
- B: $(30)(1.133333)=34$ points.

Count chooses B; score chooses A. Both pass a whole-plan margin of 1.05 and reserve 6 at start 0, with suitable static costs. A concrete directed teaching matrix is provided in the interactive solver: S→A=10, A→G=20, A→B=200, B→G=50, S→G=40; remaining useful edges unavailable, including ordinary C. Then B's final gate is $10+1.05(250)+6=278.5$; Stage 2 279 s.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/count-vs-score.svg" alt="Fewer stops can earn a higher score" loading="lazy"></figure>
```

The last-required-stop bonus and time multiplier motivate score optimization, but count-first is not universally wrong just because a bonus exists (with equal finish or when completion wins anyway the choices may agree). Keep objectives explicit.

## 14. Real algorithm — the whole notebook in one pass

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/sparse-table.svg" alt="Only reachable DP keys need storage" loading="lazy"></figure>
```

Teaching pseudocode (ordinary indices are 0-based; matrix nodes use S=0, ordinary k+1, G=n+1):

~~~python
home = [gf * c[i][goal] for i in range(n + 2)]
def ok(t, i, j):
    return t + pad * (c[i][j] + home[j]) + reserve <= limit

best = {}
for k in range(n):
    if ok(t_start, 0, k + 1):
        best[1 << k, k] = (t_start + c[0][k + 1], -1)
for mask in range(1, 1 << n):
    for last in range(n):
        if (mask, last) not in best:
            continue
        t, _ = best[mask, last]
        for nxt in range(n):
            if mask & (1 << nxt):
                continue
            if not ok(t, last + 1, nxt + 1):
                continue
            key = (mask | (1 << nxt), nxt)
            v = t + c[last + 1][nxt + 1]
            if key not in best or v < best[key][0]:
                best[key] = (v, last)
~~~

Each added bit increases the mask integer, so the predecessor is processed before its successor. After filling the table, scan every reachable cell. For score mode apply Stage 2, then compare score and earlier modeled finish (document the numerical tie-break). For budget mode compare count and earlier raw finish with gf=1 to reflect the source version. Walk parent pointers backward, reverse and append goal as in 5.2.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/solver-pipeline.svg" alt="All subsets, one search" loading="lazy"></figure>
```

This is educational pseudocode, not a verbatim extraction or patch. Included Python and JavaScript implement a finite/infinite-edge variant, validate inputs, explicitly report the empty fallback and compare with enumeration.

## 15. Worked boundary course — read the matrix

The supplied notes contain an excellent small counterexample. Here is the complete symmetric static matrix (seconds; settle already included).

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/course-matrix.svg" alt="The five-node boundary course (seconds)" loading="lazy"></figure>
```

| From / to | S | 1 | 2 | 3 | G |
|---|---:|---:|---:|---:|---:|
| S | 0 | 80 | 140 | 120 | 100 |
| 1 | 80 | 0 | 100 | 90 | 80 |
| 2 | 140 | 100 | 0 | 70 | 60 |
| 3 | 120 | 90 | 70 | 0 | 90 |
| G | 100 | 80 | 60 | 90 | 0 |

$L=300$, $p=1.05$, $g_f=1$, reserve 6, $t_0=0$. Six complete permutations are possible. Sum raw edge costs including final goal.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/full-orders.svg" alt="All six complete orders, including goal" loading="lazy"></figure>
```

| Order | Total (s) |
|---|---:|
| 1,2,3 | 340 |
| 1,3,2 | **300** |
| 2,1,3 | 420 |
| 2,3,1 | 380 |
| 3,1,2 | 370 |
| 3,2,1 | 370 |

Even the optimal full order fits only at exactly 300 raw seconds, with zero slack. It is not an admissible route under the margins.

## 16. Fill the pruned DP notebook manually

**Singletons:** from S, gate check into 1 is 174, into 2 is 216, into 3 is 226.5 s. All pass. Store raw prefixes 80, 140, 120 (not padded totals).

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/singleton-table.svg" alt="Initialize the three singleton states" loading="lazy"></figure>
```

**Pairs:** try all six ordered transitions. The state $(\{1,2\},2)$ stores 180, from 1→2. Its reverse would store 240 at final 1, but is rejected because 335 >300. The other calculations:

| Order | Final gate (s) | Stored raw prefix if accepted |
|---|---:|---:|
| 1→2 | 254 | 180 |
| 1→3 | 275 | 170 |
| 2→1 | 335 | — |
| 2→3 | 314 | — |
| 3→1 | 304.5 | — |
| 3→2 | 262.5 | 190 |

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/pair-gates.svg" alt="Check all six two-stop prefixes" loading="lazy"></figure>
```

**Triples:** only three size-two states survived; each gives one attempt. 1,2→3: $180+1.05(70+90)+6=354$. 1,3→2: $170+1.05(70+60)+6=312.5$. 3,2→1: $190+1.05(100+80)+6=385$. All fail. The other three full orders already failed at the pair stage; no triple can survive.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/triple-pruned.svg" alt="Every reachable triple attempt fails" loading="lazy"></figure>
```

The notebook contains six nonempty states out of twelve. Initial attempts: 3, forward transition attempts into unvisited stops: 6 from singletons + 3 from pairs = 9; six accepted states (3+3), six failed forward attempts, no triple. With no pruning, forward attempts =12. A failed prefix need not be continued.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/pruned-notebook.svg" alt="Six nonempty reachable states" loading="lazy"></figure>
```

```{raw} html
<iframe class="m53-frame" title="Recompute the pruned three-stop DP table" src="../_static/interactive/module-5.3/notebook-explorer.html" height="1850" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 17. Finish each candidate and choose the winner

Select empty fallback and six reachable states, add homeward leg and apply Stage 2 for score mode. The three two-stop options are:

| Ordinary subset | Best admissible order | Prefix | Finish | Stage 2 | Score |
|---|---|---:|---:|---:|---:|---:|
| 1,2 | S→1→2 | 180 | 240 | 258 | **36.0** |
| 1,3 | S→1→3 | 170 | 260 | 279 | 34.0 |
| 2,3 | S→3→2 | 190 | 250 | 268.5 | 35.0 |

Singleton finishes 160, 200, 210 give scores 29.3333, 26.6667, 26.0. Empty returns in 100 s for 16.6667. No full mask. Winner in either mode with this matrix: **S→1→2→G**, finish 240, two ordinary stops and goal (three successful checkpoints), modeled score 36.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/candidate-scores.svg" alt="Compare feasible candidates by modeled score" loading="lazy"></figure>
```

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/winning-route.svg" alt="Budgeted optimum: 240 seconds" loading="lazy"></figure>
```

Backtrack from mask 011, last=2, parent=1. Clear bit 2 → 001, last=1, parent sentinel. Reverse collected sequence → 1,2; append goal.

## 18. Why an optimistic full-route planner can lose points

The unbudgeted planner selects S→1→3→2→G. The live check permits 1 (174), then 3 (275), but it rejects 2 (312.5). It goes home from 3, arriving at $170+90=260$ s. It scored two ordinary stops plus goal, same count as the budgeted route, but later.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/live-mismatch.svg" alt="Full plan fails at its third departure" loading="lazy"></figure>
```

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/route-comparison.svg" alt="Same visited count, different finish" loading="lazy"></figure>
```

- Budgeted route: 240 s, score 36.
- Optimistic plan enforced live: 260 s, score 34.

The optimistic route spent 90 s on the 1→3 leg that the other route avoided, but that is not 90 s of net waste: the alternative 1→2 costs 100 s and the final home legs differ; it collected checkpoint 3 in place of 2. The **net finish disadvantage is 20 s**, and the score loss is 2 points in this toy example.

```{raw} html
<iframe class="m53-frame" title="Compare planned choice and full order with live gate" src="../_static/interactive/module-5.3/route-simulator.html" height="1900" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Change pad to 1 and reserve to 0, and the fastest full route becomes feasible at 300 raw seconds, worth 70 points in the idealized model. Compare 70 vs 36, a 34-point opportunity difference; it does not establish that eliminating margins is safe.

## 19. Margin is an allocation, not a delay

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/margin-ledger.svg" alt="Margin may reject a route without adding a wait" loading="lazy"></figure>
```

Padding and reserve are not instructions to wait. They influence whether a route is predicted feasible. If a route remains selected, they need not add any physical flight time. They may indirectly change travel time by changing route choice. Under a fixed finite set of candidate routes, score selection changes at feasibility boundaries, making opportunity cost discontinuous.

For the worked course with $p=1.05$, Stage 2 on the 240 s route gives $252+r\le300$, so reserve up to 48 s still passes Stage 2. At exactly 48 s it passes; above 48 s that route fails this test even if several prefix checks pass. The next smaller eligible route may win, depending on all constraints.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/margin-step.svg" alt="Modeled best score as reserve increases" loading="lazy"></figure>
```

```{raw} html
<iframe class="m53-frame" title="Find the selected route at different reserves" src="../_static/interactive/module-5.3/margin-explorer.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

At reserve 6, even if the raw 300 s all-stop route has zero slack, no positive margin or reserve can accept it under Stage 2. A narrow modeled fit should be managed with measured errors, not by assuming the time formula is exact.

## 20. Constants and calibration — treat evidence carefully

```{raw} html
<figure class="m53-figure m53-photo"><img src="../_static/images/module-5.3/photos/stopwatch.jpg" alt="Real mechanical stopwatch, 7 October 2007. Calibration analogy, not actual run timing." loading="lazy"><figcaption>Real mechanical stopwatch, 7 October 2007. Calibration analogy, not actual run timing. Photo: <a href="https://commons.wikimedia.org/wiki/File:Stoppuhr.jpg">Ulfbastel</a> · Public domain (author dedication); resized copy.</figcaption></figure>
```

The source reports these configuration values and observations. Verify versions and actual controller behavior in the authorized repository.

| Parameter | Reported value | Source note |
|---|---:|---|
| GO_HOME_FACTOR (JAXA pad) | 1.03 | Whole mission ratios .95, 1.03, 1.03, .973, .991, .974 |
| GOAL_LEG_FACTOR | 1.15 | Five goal-leg ratios 1.11, 1.10, 1.20, 1.13, 1.13 |
| FAN_PAD | 1.05 | Offline ratio around .96; L1 close match; W7 undisturbed legs around .7 s over model |
| FAN_GOAL_FACTOR | 1.0 | L1 6.6 m goal: plan 40.1 s, actual 40.2 s |
| GO_HOME_RESERVE_S | 6 (previously 15) | v1.8 clock/policy change |
| TIME_LIMIT_S | 300 | Source rule interpretation |
| GOAL_HARD_STOP_S | 294 | Source local goal hard-stop policy |

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/ratio-observations.svg" alt="Reported ratios and chosen factors" loading="lazy"></figure>
```

Average five goal-leg ratios = 1.134, max 1.20; 1.15 does not cover the maximum alone. General pad 1.03 multiplies the goal factor, yielding $1.03\times1.15=1.1845$. For a raw 50 s goal, adjusted $59.225$ s versus observed-ratio example $60$ s: remaining shortfall 0.775 s. If considering goal factor alone, the shortfall is 2.5 s. Reserve 6 can cover this specific difference but might already be needed for other uncertainty. No statistical guarantee follows from five observations.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/goal-factor-bars.svg" alt="Budget a raw 50-second goal leg" loading="lazy"></figure>
```

```{raw} html
<iframe class="m53-frame" title="Compare goal factors and sample error" src="../_static/interactive/module-5.3/calibration-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

L1 ratio = $40.2/40.1=1.0024938$, not exactly 1.0. A gf of 1 is a policy choice supported by that one observation, not a universal assertion that FanModel never runs long. Padding and reserve should be calibrated jointly, accounting for drift, model switching, timeout and outliers.

## 21. Live enforcement — not just a table lookup

```{raw} html
<figure class="m53-figure m53-photo"><img src="../_static/images/module-5.3/photos/kibo-pm-interior.jpg" alt="Real Kibo pressurized module interior, 7 June 2008. Context, not competition geometry or E4/W4 flight evidence." loading="lazy"><figcaption>Real Kibo pressurized module interior, 7 June 2008. Context, not competition geometry or E4/W4 flight evidence. Photo: <a href="https://commons.wikimedia.org/wiki/File:Kibo_PM_interior.jpg">NASA S124-E-07017</a> · Public domain (NASA); resized copy.</figcaption></figure>
```

The planner estimated from fixed checkpoint poses; the live mission uses current navigation pose and measured elapsed clock. For every **ordinary checkpoint before the goal**, source-described flow:

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/live-flow.svg" alt="Recompute at each ordinary departure" loading="lazy"></figure>
```

1. Check abort/cancellation; get valid fresh navigation and actual elapsed.
2. Select model and pad/goal factor for current controller.
3. Predict current-to-candidate and candidate-to-goal. If the gate fails, break and attempt goal; otherwise visit candidate and update controller mode/result.
4. Goal is outside the ordinary-stop loop; source says goal gets tried under a distinct hard-stop policy (294 s) and goal retries bypass ordinary retry-fit screening. The actual command, cancellation, required hold and report logic remain binding. This is neither guaranteed return nor an invitation to ignore abort/safety conditions.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/nav-correction.svg" alt="Drift changes the live gate decision" loading="lazy"></figure>
```

Why actual pose matters: planning t=175, next=40, home=45, pad1.05, reserve6 yields 270.25. After a disturbance, measured t=190 and next=60, home still 45: $190+1.05(105)+6=306.25$ → reject. The same inequality makes a different decision because the inputs changed.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/model-switch.svg" alt="Hand-back means a new prediction model" loading="lazy"></figure>
```

If the robot hands back from fan control to JAXA, recompute using the appropriate JAXA estimates and margins. The source estimates a large relative timing difference, but ratio is not universal; do not hard-code "2×". Align the budget planner's gf=1 caveat with whichever live policy actually applies.

```{raw} html
<iframe class="m53-frame" title="Recompute after changed elapsed time and position" src="../_static/interactive/module-5.3/live-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 22. Break vs continue — an offline risk experiment

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/break-continue.svg" alt="A later checkpoint might still fit" loading="lazy"></figure>
```

The source ordinary-stop loop uses break, not continue. At failed checkpoint j, break stops attempting optional checkpoints and returns to goal. Continue skips j but examines later stops. If the route is now different, the timing gate needs recomputing from the actual position. A purely modeled example can show a later stop fitting:

Set t=200, current A, next B costs 55, B→G 45, later C costs 20, C→G 40, A→G 60. With pad 1.05, reserve 6: B gate 311 (fail), C gate 269 (pass). Break goes home at model time 260; continue could visit C and reach G at 260 in the toy costs. Real visit uncertainty/settle, eligibility and missed-goal risk matter. If full completion is already impossible the bonus is already lost; saying every retry risks exactly 40 points oversimplifies the rule.

```{raw} html
<iframe class="m53-frame" title="What if a later checkpoint could fit?" src="../_static/interactive/module-5.3/break-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Keep experiments offline. Evaluating 20 or 200 simulated paired runs with no additional missed goals is useful evidence, not proof of zero risk. Source route experiment requires authorized simulator/course data; the included toy experiment measures only deterministic model outcomes with optional synthetic perturbations. Do not modify actual robot or deploy changes from this lesson.

## 23. Case studies — optimistic vs pessimistic mismatch

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/case-e4.svg" alt="E4: planner promised all ordinary stops" loading="lazy"></figure>
```

E4 (v1.1, Hard, local Gazebo, source report): unconstrained full-order planner plus live gate ×1.15. Far stops early, subsequent middle stops rejected. Source reports 7 of 10 including goal, all Lv3, 244.3 s. Relative to 300, 55.7 s remain. E5 after adding budget-aware planning: 9 of 10, 254.9 s. This is consistent with better route selection, not a controlled causal proof from the reported summary alone.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/e4-e5.svg" alt="Reported checkpoint count: E4 versus E5" loading="lazy"></figure>
```

W4 (v1.7, Normal, web, source report): 12 s startup offset, 1.05 margin, 15 s reserve and count objective. Remaining raw full estimate 274 s. Old check 314.7 rejected a checkpoint. The reported seven-checkpoint route finished at 225.8 s with 87.3 points. $70(2-225.8/300)=87.3133$ matches. $300-225.8=74.2$ s; source says 62 s spare, which is consistent approximately with subtracting a separate 12 s startup offset (62.2 s), but verify clock definitions before equating them.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/w4-ledger.svg" alt="W4 old versus revised replay budgets" loading="lazy"></figure>
```

Revised illustrative calculation from Mission Start, pad 1.03, reserve 6: $1.03(274)+6=288.22$. This is **without** additional goal factor if 274 is raw. If the raw goal leg is 40 s, gf1.15 gives adjusted F=280, Stage 2 $1.03(280)+6=294.4$ (still passes), providing 5.6 s model slack. Actual prefix checks must also pass.

```{raw} html
<iframe class="m53-frame" title="Reconstruct old and revised W4 ledgers" src="../_static/interactive/module-5.3/w4-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

Source replay score: raw F=274, eight checkpoint completions base 110 gives 119.5333. With adjusted F=280, gives 117.3333, near reported ≈118; exact source inputs were not supplied. Counterfactual all eight at 266 s gives 122.4667, not measured. Compare 87.3 actual to 122.47 modeled counterfactual: ≈35.17 points, not 59. The nominal final-stop cliff is 40 base points at equal finish, multiplied by time factor; it is not the actual cross-route difference.

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/w4-scores.svg" alt="W4 score arithmetic, not a causal experiment" loading="lazy"></figure>
```

The source says all eight are planned in W4 replay and eight other web course counts did not drop. Unverified replay counts do not guarantee score or mission safety across all future courses. The design lesson is maintain a common clock contract, cost model, parameters and gate shape. Intentional extra Stage 2 checks and real-time information differ for a reason.

## 24. Practice — interactive solver, labs and quiz

```{raw} html
<iframe class="m53-frame" title="Editable subset planner — score versus count" src="../_static/interactive/module-5.3/matrix-solver.html" height="2400" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

The editable JSON matrix accepts directed edges and null for unavailable legs; choose objective, parameters and start time. It calculates the full route without gating, one-pass budget/score result, pruned reachable states and a brute-force oracle covering **all subsets and orders including the empty route**. It treats a direct-home candidate that fails the model gate as an explicit fallback if no feasible route exists. Use presets for the worked boundary course, count-vs-score, and a nonzero-start case.

- **Lab A:** run the boundary matrix with and without margin; follow actual live rejection and calculate scores.
```{raw} html
<iframe class="m53-frame" title="Lab A — Boundary course" src="../_static/interactive/module-5.3/lab-a.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab B:** reconstruct the old and revised W4 ledger, including goal-factor effect.
```{raw} html
<iframe class="m53-frame" title="Lab B — W4 ledger" src="../_static/interactive/module-5.3/lab-b.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab C:** prove dominance and find a counterexample to its objective assumption.
```{raw} html
<iframe class="m53-frame" title="Lab C — Dominance" src="../_static/interactive/module-5.3/lab-c.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab D:** calculate a stage gap at nonzero start and identify when stages coincide.
```{raw} html
<iframe class="m53-frame" title="Lab D — Stage gap" src="../_static/interactive/module-5.3/lab-d.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab E:** count surviving states/attempts and verify against exhaustive enumeration on generated static matrices. Included Python provides seeded toy matrices, not real Hard/Very hard course generator or JAXA MODEL. Adapt only to authorized project course and model if needed.
```{raw} html
<iframe class="m53-frame" title="Lab E — Pruning and oracle" src="../_static/interactive/module-5.3/lab-e.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab F:** test break vs continue in the toy matrix plus paired seeded experiments; interpret results as model-only.
```{raw} html
<iframe class="m53-frame" title="Lab F — Break vs continue" src="../_static/interactive/module-5.3/lab-f.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

- **Lab G (extra):** derive the consistent 43.9353× proxy and compare the objective counterexample.
```{raw} html
<iframe class="m53-frame" title="Lab G — Counting and objectives" src="../_static/interactive/module-5.3/lab-g.html" height="600" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

```{raw} html
<iframe class="m53-frame" title="Checkpoint quiz — reveal after answering" src="../_static/interactive/module-5.3/checkpoint-quiz.html" height="1950" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 25. Glossary and next lesson

| Term | Meaning |
|---|---|
| Orienteering | Choose subset and order to maximize value within budget. |
| Prefix | Partial route ending at the current visited checkpoint. |
| Go-home gate | Check next leg plus direct-goal estimate and margin before departure. |
| Raw prefix time | Actual elapsed live, or simulated elapsed accumulated in the planned path. |
| Padding | Multiplier for estimated future work. |
| Goal factor | Extra factor applied to goal-leg prediction. |
| Reserve | Fixed slack for omitted uncertainty/overhead, not a commanded hold. |
| Dominance | Earlier representative of the same sufficient state is no worse under the stated assumptions. |
| Pruning | Reject transition/state that cannot meet the modeled feasibility rule. |
| Stage 1 / 2 | Per-departure gate / whole-plan margin from planning start. |
| Lexicographic | Compare count first, then earlier finish. |
| Completion cliff | Losing completion bonus when not all required checkpoints qualify. |
| Fallback | Return-to-goal action if no feasible scoring route remains; no feasibility guarantee. |

```{raw} html
<figure class="m53-figure"><img src="../_static/images/module-5.3/next-module.svg" alt="Next: select a route by official score" loading="lazy"></figure>
```

**Module 5.4 — Score-optimal planning.** We already introduced why score is not identical to count. The next module explores the time multiplier and completion gate with more detailed optimization.

Teaser: Normal-style example, A visits seven checkpoints including goal and finishes at 200 s: $70(2-200/300)=93.3333$. B visits all eight including goal and finishes at 240 s: $110(2-240/300)=132$. B wins by 38.6667. Solve the hypothetical equality: $110(2-T/300)=93.3333$, so $T=345.4545$ s. That is outside the modeled 300 s deadline: any valid all-eight completion beats this particular A, under the stated simplified score. Do not interpret that extrapolated time as a valid completion threshold.

```{raw} html
<iframe class="m53-frame" title="Compare partial and complete score" src="../_static/interactive/module-5.3/teaser-calculator.html" height="1450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Takeaway:** plan a route using the same feasibility concepts the robot will enforce, reserve time to reach the goal, and select the route by the score objective you actually care about. Validate model predictions against real measured outcomes before changing margins.
