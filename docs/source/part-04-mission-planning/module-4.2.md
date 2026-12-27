# Module 4.2 — TSP and Held–Karp: Optimal Routing

**Lesson 21 · Master track · 2–2.5 hours · Part 4: Mission Planning**

Imagine Int-Ball2 knows how to fly between any two checkpoints. It still has a difficult decision: which checkpoint should it visit first, second, third, and so on? Travelling in the order in which the course lists checkpoints can waste time crossing the same corridor repeatedly. This lesson turns the physics of Module 5.1 into a globally optimal **order for a fixed set of stops**, using a surprisingly small dynamic-programming notebook.

**Prerequisites:** Module 4.1 (motion profiles and leg-time model), 2.4 (quaternion angle), 2.7 (allocation weights), 1.7 (startup and clocks).

**Project files discussed:** planner.py (plan_route, route_time, cost matrix), test_offline.py (optimality and speed tests), fans.py (WP/WM), fanctl.py (Leg).

**Evidence boundary:** source Lesson 21 is preserved exactly in reference/original-module-5.2.txt. This lesson is an intentional simplification and mathematical correction. The project implementation, official rules, actual course data and raw W/E/S/C logs were not supplied. Reported performances are not independently reproduced. The rounded allocation-column data are from the supplied Module 2.7 notes and the current Module 5.2 notes; the six-column fixture is educational, not the actual production fan table. All examples and tests are offline.

**Learning goals:** formulate fixed-end routing, explain greedy failure, derive the Held–Karp state and transition, use bitmasks, reconstruct the answer, audit costs and complexity, understand conditional symmetry, and test against brute-force oracles.

## 1. From motion prediction to a route

Module 4.1 answered: “How many seconds would it take to move and rotate from pose i to pose j?” This module answers: “Which sequence of poses minimizes the total of those estimates?”

```{raw} html
<div class="hb-card"><div class="hb-title">First price each leg; then choose the global order</div><div class="m12-steps"><div class="m12-step"><b class="blue">Motion</b><br><span class="hb-caption">i → j</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Matrix</b><br><span class="hb-caption">sec/edge</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Held–Karp</b><br><span class="hb-caption">Min time</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Execute</b><br><span class="hb-caption">Feedback</span></div></div><p class="hb-caption">The model predicts; the planner chooses; the controller executes.</p></div>
```

The notes report W13 (v5.0 MPC) with a 203.51 pt average and 157.54 s for one Very hard run. That is a source-reported controller development; the notes state the same Held–Karp search underlies earlier versions. An unchanged algorithm does not imply an unchanged cost matrix, route, speed or objective. Keep routing, model prediction and controller quality separate.

## 2. Why this is not the textbook round-trip TSP

The classic Travelling Salesperson Problem (TSP) often means visiting all cities and returning to the starting city. Here the dock and goal are distinct fixed endpoints. Ordinary checkpoints can be visited in any order. The goal must be final in the modeled mission; confirm the actual competition rule version.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/path-vs-cycle.svg" alt="Round trip versus fixed-end path" loading="lazy"></figure>
```

Let 0 be the dock, 1 through n be ordinary stops, and n+1 be the goal. For n=11 there are 13 nodes but only 11 reorderable checkpoints. The fixed start and goal are not in the DP bitmask. If n=0, the solution is directly dock → goal, cost c[0][1].

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/fixed-ends.svg" alt="Eleven ordinary stops; thirteen total nodes" loading="lazy"></figure>
```

The goal of this lesson is not to decide which stops to skip, or whether a route fits the remaining mission time. It is to price the best full-set route under a static additive model. Subset and time-budget decisions come in Module 5.3. No physical trip is executed by the solver.

## 3. List order and greedy are not global planning

If the input ids are a spatially arbitrary numbering, following IDs in that order can zig-zag. The figure is a conceptual example, not the original E1 course.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/zigzag.svg" alt="List order can cross a corridor repeatedly" loading="lazy"></figure>
```

A nearest-neighbour heuristic selects the cheapest next unvisited stop. Another version selects smallest distance instead of estimated time; they can differ when attitudes change. With identical attitudes and a fixed monotone translational model they choose the same next stop. Greedy is useful as a fast baseline, an upper bound if the route is feasible, or a heuristic for large instances. It has no general fixed-end optimality guarantee. The final goal matters even when it is not available as a next ordinary stop.

## 4. Analogy — the supermarket notebook

```{raw} html
<figure class="m52-figure m52-photo"><img src="../_static/images/module-5.2/photos/supermarket.jpg" alt="Real supermarket frozen-food aisle, 21 January 2016; shopping-route analogy." loading="lazy"><figcaption>Real supermarket frozen-food aisle, 21 January 2016; shopping-route analogy. Photo: <a href="https://commons.wikimedia.org/wiki/File:FrozenFoodSupermarket.jpg">Raysonho @ Open Grid Scheduler / Grid Engine</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized copy.</figcaption></figure>
```

You enter a supermarket at one door and must leave from another. Your shopping list includes A, B and C, in any order. If two shoppers have completed A and B and are both at B, the one who used less time can do the exact same remaining shopping as the other, **if** travel costs and available choices are unchanged. With only those two stops each last uniquely determines their prefix; with three or more stops distinct prefixes can share a state.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/shopping-map.svg" alt="Shopping list versus walking order" loading="lazy"></figure>
```

```{raw} html
<figure class="m52-figure m52-photo"><img src="../_static/images/module-5.2/photos/notebook.jpg" alt="A real notebook and pencil, 4 January 2017; analogy for dynamic programming memory." loading="lazy"><figcaption>A real notebook and pencil, 4 January 2017; analogy for dynamic programming memory. Photo: <a href="https://commons.wikimedia.org/wiki/File:A_notebook.jpg">Jan Kahánek</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized copy.</figcaption></figure>
```

Instead of copying complete routes, write one row per (set completed, current location). Keep only the lowest elapsed cost and a pointer to its predecessor. The slower prefix is dominated. This is the central idea, not memorizing every permutation.

```{raw} html
<div class="hb-card"><div class="hb-title">Notebook stores one minimum per state</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Visited set</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Last</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Min cost</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Prev</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">{A, B, C}</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">C</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">32 min</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">B</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">{A, B, C}</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">A</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Other state</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">…</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">{A, B}</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">B</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Other state</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">A</td></tr></tbody></table></div><p class="hb-caption">Each row is identified by BOTH visited set and last stop.</p></div>
```

## 5. Analogy — a layover and the state sufficiency assumption

```{raw} html
<figure class="m52-figure m52-photo"><img src="../_static/images/module-5.2/photos/airport.jpg" alt="Real CDG airport terminal gates K32 and K33, 13 May 2014; layover analogy." loading="lazy"><figcaption>Real CDG airport terminal gates K32 and K33, 13 May 2014; layover analogy. Photo: <a href="https://commons.wikimedia.org/wiki/File:CDG_terminal_gates_K32_and_K33.jpg">Ypsilon from Finland</a> · CC0 1.0 <a href="https://creativecommons.org/publicdomain/zero/1.0/">license</a>; resized copy.</figcaption></figure>
```

Two example itineraries visit A,B,C in different orders and end at C:

- S → A → B → C costs 32 min.
- S → B → A → C costs 37 min.
- Same future from C takes 18 min.

The outcomes are 50 and 55 min. Keep the 32 min prefix, because the other can never beat it for that identical future.

```{raw} html
<div class="hb-card"><div class="hb-title">Same state, same future: cheaper prefix wins</div><div class="m12-barlabel"><span>Prefix 32 + future 18</span><b>50 min</b></div><div class="m12-track"><div style="background:#16a34a;width:90.91%"></div></div><div class="m12-barlabel"><span>Prefix 37 + future 18</span><b>55 min</b></div><div class="m12-track"><div style="background:#d97706;width:100.00%"></div></div><p class="hb-caption">If the future is identical, the 5 min advantage persists.</p></div>
```

For a fixed k-element set ending at a particular member, there are **(k−1)!** possible orders, not k!. Across all possible last stops there are k!. The key is equivalence of future choices and costs. If arrival time changes a flight schedule, batteries deplete differently, velocity depends on previous legs, collision constraints are path-dependent, or residual momentum matters, the state may no longer be sufficient. A richer state or different planner is needed.

```{raw} html
<div class="hb-card"><div class="hb-title">When can we discard a prefix?</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">State is sufficient</span><p>Same visited set &amp; last node<br>Static additive costs</p></div><div class="hb-panel"><span class="hb-badge orange">History matters</span><p>Time windows / battery<br>Residual velocity / risk<br>Augment the state</p></div></div><p class="hb-caption">A proof about the model is not proof about all real dynamics.</p></div>
```

This is a Markov-style property of the modeled state: history matters only through its accumulated cost and the state variables that fully determine future choices. It is not a guarantee about the real robot.

## 6. The cost matrix: seconds, not metres

For each pair of poses i,j, precompute one scalar:

$$
c[i][j]=\operatorname{move\_time}(p_i,q_i,p_j,q_j).
$$

Module 4.1’s baseline MotionModel uses translation time plus rotation time and settle (plus any constant overhead configured). The concurrent FanModel uses max(push,turn) plus stop overhead when simultaneous motion is feasible. The same distance can cost different times because orientation and directional capacity affect the model.

```{raw} html
<div class="hb-card"><div class="hb-title">From pose pair to one time cost</div><div class="m12-steps"><div class="m12-step"><b class="blue">Distance</b><br><span class="hb-caption">‖pⱼ − pᵢ‖</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Turn</b><br><span class="hb-caption">θ(qᵢ, qⱼ)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Profile</b><br><span class="hb-caption">Sum / max</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Settle</b><br><span class="hb-caption">+ per leg</span></div></div><p class="hb-caption">Fixed attitude costs may distinguish equal-distance legs.</p></div>
```
```{raw} html
<iframe class="m52-frame" title="Build a leg price from translation and turn" src="../_static/interactive/module-5.2/leg-calculator.html" height="1300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

A fixed-set route with n ordinary checkpoints has n+1 legs. If every non-self entry includes 3 s of settle, then the route already contains 3(n+1) s; adding it again double-counts. Under the quoted convention a self-edge costs settle (plus any overhead), but it is never used for a distinct ordinary stop order. A teaching matrix may instead have zero diagonal; the diagonal is irrelevant for this problem.

```{raw} html
<div class="hb-card"><div class="hb-title">A cost matrix includes the final edge</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">From \ To</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">S</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">A</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">B</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">G</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">S</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cSA</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cSB</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cSG</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">A</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cAS</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cAB</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cAG</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">B</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cBS</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cBA</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cBG</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">G</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cGS</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cGA</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">cGB</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">—</td></tr></tbody></table></div><p class="hb-caption">Each route sums only chosen directed edges; diagonal unused.</p></div>
```

Mathematically, for permutation $\pi$ of ordinary nodes:

$$
J(\pi)=c[0][\pi_1]+\sum_{k=1}^{n-1}c[\pi_k][\pi_{k+1}]+c[\pi_n][n+1].
$$

For a given static matrix this objective is additive, with the goal leg explicitly included. It minimizes **estimated** time, not measured score, safety risk or the official judge's acceptance probability.

## 7. Hand-checkable greedy counterexample

Use S=0, A=+.4, B=−.5 and G=+3.0 metres. Equal attitudes, acceleration .010, cap .20, settle 3 s. All referenced leg lengths are below the switch $d^*=.20^2/.010=4$ m. Time per leg is $20\sqrt d+3$ s.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/greedy-geometry.svg" alt="Nearest first is not necessarily best overall" loading="lazy"></figure>
```

S is .4 m from A and .5 m from B, so greedy first visits A.

| Order | Distances (m) | Flight seconds | Settle | Total |
|---|---|---|---:|---:|
| S,A,B,G | .4,.9,3.5 | 12.649 + 18.974 + 37.417 | 9 | 78.039350 |
| S,B,A,G | .5,.9,2.6 | 14.142 + 18.974 + 32.249 | 9 | 74.364833 |

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/greedy-routes.svg" alt="Two feasible orders; one global minimum" loading="lazy"></figure>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Greedy loses 3.6745 seconds</div><div class="m12-barlabel"><span>S, A, B, G</span><b>78.039 s</b></div><div class="m12-track"><div style="background:#dc2626;width:97.55%"></div></div><div class="m12-barlabel"><span>S, B, A, G</span><b>74.365 s</b></div><div class="m12-track"><div style="background:#16a34a;width:92.96%"></div></div><p class="hb-caption">Both include three 3 s settles; difference is 0.8 m travel.</p></div>
```

Greedy loses 3.674518 s and travels 4.8 m instead of 4.0 m. Notice the more expensive first movement can yield a cheaper full route. The exact second total rounds to **74.36 s** (the supplied notes used 74.37 from rounding intermediate numbers).

```{raw} html
<iframe class="m52-frame" title="Greedy versus global optimum on a line" src="../_static/interactive/module-5.2/greedy-calculator.html" height="1800" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 8. A four-stop counterexample, and why stopping costs time

Construct S=0, A=−1.0, B=−.9, C=.2, D=1.2, G=3.0, with the same equal-attitude motion model. All traversed lengths ≤4 m. Greedy picks C, then D, B, A, and finally G. The optimum over the 24 possible orders is C,B,A,D,G.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/four-stop-routes.svg" alt="Four-stop counterexample: greedy loses 11.509 s" loading="lazy"></figure>
```

| Order | Distances | Estimated total |
|---|---|---:|
| C,D,B,A,G | .2,1,2.1,.1,4 | 119.251581 s |
| C,B,A,D,G | .2,1.1,.1,2.2,1.8 | 107.742614 s |

Difference 11.508967 s, with five 3 s settles in each route. This is a reproducible synthetic example, not a claim about E1.

For nonnegative lengths x,y, $\sqrt{x+y}\le\sqrt x+\sqrt y$. E.g. 2 m straight at .010 (triangle) takes 28.284 s flight; two 1 m rest-to-rest segments take 40 s flight, plus an extra settle if each stops. More generally the ideal profile time is increasing, concave and zero at zero distance, so it is subadditive. But mandatory checkpoint stops cannot simply be omitted in this fixed-set problem. Feasibility and geometry determine which edges are valid.

```{raw} html
<div class="hb-card"><div class="hb-title">Extra rest-to-rest stops cost flight time</div><div class="m12-barlabel"><span>One 2 m leg</span><b>28.284 s</b></div><div class="m12-track"><div style="background:#16a34a;width:70.71%"></div></div><div class="m12-barlabel"><span>Two 1 m legs</span><b>40.000 s</b></div><div class="m12-track"><div style="background:#d97706;width:100.00%"></div></div><p class="hb-caption">Flight alone at a = .010, v = .20 cap.</p></div>
```

## 9. Why brute force gets expensive

There are n choices first, n−1 second, until one remains: n! complete orders. Each needs n+1 edge lookups including the dock/goal edges.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/permutation-tree.svg" alt="Three stops: six leaves in the permutation tree" loading="lazy"></figure>
```

For n=3: 3!=6 orders, 4 edges per route, 24 lookups. Easy. For n=11: 11!=39,916,800 orders, 12 edges each, 479,001,600 lookups, before loop and summation overhead. Also the partial prefixes proliferate: $\sum_{k=1}^n n!/(n-k)!$ (108,505,111 for 11). The DP collapses these histories into just 11,264 valid states, not literally 99.4% of a single comparable operation measure.

```{raw} html
<div class="hb-card"><div class="hb-title">Many histories collapse into fewer states</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge orange">Brute-force prefixes</span><p>n = 11: 108,505,111<br>All partial permutations</p></div><div class="hb-panel"><span class="hb-badge green">DP valid states</span><p>11,264 states<br>Visited set + last</p></div></div><p class="hb-caption">Distinct objects; neither count alone is a runtime benchmark.</p></div>
```

We do not need to evaluate every order to prove optimality. We must keep the best prefix for every distinct relevant state.

## 10. A bitmask is a checklist

Assign bit 0 to ordinary stop 1, bit 1 to stop 2, and so on. The displayed binary digits are written most-significant first, so stop 1 is the rightmost bit.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/bitmask-checklist.svg" alt="Binary mask 101 means stops 1 and 3 visited" loading="lazy"></figure>
```

With 3 stops, 101₂=5 means stops 1 and 3 visited, stop 2 still available. Test, add and clear stop 2 using:

~~~python
bit = 1 << 1         # zero-based index 1 represents stop 2
mask & bit           # 5 & 2 == 0: absent
mask | bit           # 5 | 2 == 7: add stop
7 ^ bit              # 7 ^ 2 == 5: clear a set bit
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">Test, add and clear one bit</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Operation</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Binary</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Decimal</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Mask</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">101</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Test stop 2: AND</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">101 &amp; 010 = 000</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Add stop 2: OR</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">101 | 010 = 111</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">7</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Clear set bit: XOR</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">111 ^ 010 = 101</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">5</td></tr></tbody></table></div><p class="hb-caption">XOR toggles; clear only if the selected bit is set.</p></div>
```
```{raw} html
<iframe class="m52-frame" title="Translate the checklist into bits" src="../_static/interactive/module-5.2/bitmask-calculator.html" height="1300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

There are $2^n$ possible subsets including empty. The full mask is $(1\ll n)-1$. A valid nonempty state has its last node *inside* its visited subset. The dense storage contains invalid cells, normally left as infinity. With n=11 there are 2,048 rows and 11 columns =22,528 cells per table.

## 11. The complete Held–Karp recurrence

Define $D(M,\ell)$ as the minimum prefix cost from the dock, visiting exactly set M and ending at ordinary stop ℓ in M.

```{raw} html
<div class="hb-card"><div class="hb-title">A valid state has its last inside the visited set</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Valid: (101, C)</span><p>Visited A and C<br>Last C is present<br>Can relax to B</p></div><div class="hb-panel"><span class="hb-badge red">Invalid: (101, B)</span><p>Last B is absent<br>Keep value ∞<br>Not reachable</p></div></div><p class="hb-caption">Mask alone loses location; last alone loses visited set.</p></div>
```

**Base:** $D(\{k\},k)=c[0][k]$. Only one possible first leg for that state.

**Pull recurrence:** for sets with more than one member,

$$
D(M,\ell)=\min_{j\in M\setminus\{\ell\}}\{D(M\setminus\{\ell\},j)+c[j][\ell]\}.
$$

**Answer:** $J^*=\min_{\ell\in U}\{D(U,\ell)+c[\ell][G]\}$, where U is the full ordinary set. Goal is not a DP state; it is the last edge.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/recurrence-pull.svg" alt="Pull the minimum from all predecessor states" loading="lazy"></figure>
```
```{raw} html
<div class="hb-card"><div class="hb-title">The final goal edge can change the winner</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Full state</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Prefix</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Goal edge</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Total</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">ABC, A</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">43</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">25</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">68</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">ABC, B</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">39</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">14</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">53</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">ABC, C</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">33</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">16</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">49</td></tr></tbody></table></div><p class="hb-caption">Minimum 49, last C. Goal appended outside DP.</p></div>
```

**Proof by substitution:** if a minimum-cost full route contains a prefix that is not the best prefix for its state, replace it with the cheaper one. The visited set and last node are unchanged, so the suffix is still feasible and costs the same under the model. The full route improves, contradicting optimality. By induction singletons are correct, and each larger set is assigned the minimum over all its possible final predecessors. The final minimum checks all possible last stops.

## 12. Push form and why numeric mask order works

The quoted code uses a forward relaxation (push):

~~~python
for mask in range(1, 1 << n):
    for last in range(n):
        base = best[mask][last]
        if base == inf:
            continue
        for nxt in range(n):
            bit = 1 << nxt
            if mask & bit:
                continue
            m2 = mask | bit
            val = base + c[last+1][nxt+1]
            if val < best[m2][nxt]:
                best[m2][nxt] = val
                parent[m2][nxt] = last
~~~

```{raw} html
<div class="hb-card"><div class="hb-title">Two implementations of the same recurrence</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Pull</span><p>For target (M, last)<br>Scan predecessors<br>Write minimum</p></div><div class="hb-panel"><span class="hb-badge green">Push</span><p>For finite state<br>Try unvisited node<br>Relax destination</p></div></div><p class="hb-caption">Both exact for static additive costs in topological order.</p></div>
```

If the bit b is unset, setting it adds exactly $2^b$ to the integer. Hence $M\,|\,(1\ll b)>M$. All predecessor masks are numerically smaller, so increasing numeric masks is a topological order. It need not be sorted by popcount. In particular, 3=011 contains two stops, but 4=100 contains one: numeric order still works.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/mask-dag.svg" alt="Dependency graph: setting a bit increases the mask" loading="lazy"></figure>
```
```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/numeric-order.svg" alt="Numeric order is topological, even without sorting by size" loading="lazy"></figure>
```

Decreasing masks would process larger masks before their predecessors. Singleton bases are still finite; they can push to some size-2 entries *after those rows have been scanned*. They are not propagated normally to full larger sets. With n≥3 the shown single reverse pass cannot generally build the answer; for n=1 or 2 special cases can still work. Do not say every entry stays infinity.

```{raw} html
<iframe class="m52-frame" title="Try a forward relaxation" src="../_static/interactive/module-5.2/transition-calculator.html" height="1300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 13. Worked example — cost matrix for three stops

Let S=0, A=1, B=2, C=3, G=4. The supplied illustrative costs are symmetric, in seconds (arbitrary diagonal zero; S↔G unused in the three-stop problem, set 30 for the editable teaching matrix).

| From / to | S | A | B | C | G |
|---|---:|---:|---:|---:|---:|
| S | 0 | 10 | 15 | 20 | 30 |
| A | 10 | 0 | 12 | 18 | 25 |
| B | 15 | 12 | 0 | 11 | 14 |
| C | 20 | 18 | 11 | 0 | 16 |
| G | 30 | 25 | 14 | 16 | 0 |

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/example-network.svg" alt="Illustrative five-node routing graph" loading="lazy"></figure>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Five-node example costs (seconds)</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">From \ To</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">S</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">A</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">B</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">C</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">G</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">S</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">15</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">20</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">30</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">A</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">12</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">18</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">25</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">B</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">15</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">12</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">11</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">14</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">C</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">20</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">18</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">11</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">16</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">G</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">30</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">25</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">14</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">16</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">0</td></tr></tbody></table></div><p class="hb-caption">S↔G = 30 added as unused teaching-matrix entry.</p></div>
```

There are three singleton states: A=10, B=15, C=20. All other cells initially infinity.

```{raw} html
<div class="hb-card"><div class="hb-title">Base case: singleton masks</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Mask</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">A</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">B</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">C</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">001</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">10</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">∞</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">∞</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">010</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">∞</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">15</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">∞</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">100</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">∞</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">∞</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">20</td></tr></tbody></table></div><p class="hb-caption">Direct from S; invalid cells remain ∞.</p></div>
```

## 14. Fill the size-2 rows

| Set | Last | Prefix | Cost |
|---|---|---|---:|
| A,B | A | S,B,A | 15+12=27 |
| A,B | B | S,A,B | 10+12=22 |
| A,C | A | S,C,A | 20+18=38 |
| A,C | C | S,A,C | 10+18=28 |
| B,C | B | S,C,B | 20+11=31 |
| B,C | C | S,B,C | 15+11=26 |

```{raw} html
<div class="hb-card"><div class="hb-title">Size-2 prefixes: different last nodes are distinct states</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Mask</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">A</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">B</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">C</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">011</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">27</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">22</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">∞</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">101</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">38</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">∞</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">28</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">110</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">∞</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">31</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">26</td></tr></tbody></table></div><p class="hb-caption">Fixed two-node set + last has only one order.</p></div>
```

There is exactly one path to each size-2 state (for its fixed last); 22 and 27 are different states, so neither may be discarded against the other. The original notes mistakenly said those two had the same future. They end at B and A respectively. Real competition between prefixes starts at size 3.

## 15. Fill the full-mask row and choose the final leg

Compute full-set value ending at A:

$$D(ABC,A)=\min(31+12,\,26+18)=43.$$

Ending at B: $\min(38+12,28+11)=39$.

Ending at C: $\min(27+18,22+11)=33$.

```{raw} html
<div class="hb-card"><div class="hb-title">Full mask 111: compare predecessor candidates</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Last</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Option 1</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Option 2</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Min</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">A</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">31 + 12 = 43</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">26 + 18 = 44</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">43</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">B</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">38 + 12 = 50</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">28 + 11 = 39</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">39</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">C</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">27 + 18 = 45</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">22 + 11 = 33</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">33</td></tr></tbody></table></div><p class="hb-caption">Goal edge not yet counted.</p></div>
```

Now the final edge to G:

| Last | Best prefix | Goal edge | Total |
|---|---:|---:|---:|
| A | 43 | 25 | 68 |
| B | 39 | 14 | 53 |
| C | 33 | 16 | **49** |

```{raw} html
<div class="hb-card"><div class="hb-title">Complete route cost depends on the final edge</div><div class="m12-barlabel"><span>End at A</span><b>68 s</b></div><div class="m12-track"><div style="background:#d97706;width:100.00%"></div></div><div class="m12-barlabel"><span>End at B</span><b>53 s</b></div><div class="m12-track"><div style="background:#2563eb;width:77.94%"></div></div><div class="m12-barlabel"><span>End at C</span><b>49 s</b></div><div class="m12-track"><div style="background:#16a34a;width:72.06%"></div></div><p class="hb-caption">Minimum includes the goal leg; winner C.</p></div>
```

At state (ABC,C), the paths S,B,A,C=45 and S,A,B,C=33 **are** comparable; same set and same last. Keep 33, and remember predecessor B. Notice the best prefix to C could lose overall if C→G were very expensive; the final edge must always be included.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/state-competition.svg" alt="Two histories enter exactly the same full-state cell" loading="lazy"></figure>
```
```{raw} html
<iframe class="m52-frame" title="Inspect any cell of the three-stop notebook" src="../_static/interactive/module-5.2/table-explorer.html" height="1650" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 16. Recover the route — backward, then reverse

Start from full mask 111₂ and winning last C. Follow stored predecessor B, clear C bit to reach 011₂. Follow predecessor A, clear B bit to reach 001₂. At A predecessor is sentinel −1 (“came from start”); clear A to reach zero. Collected order [C,B,A]; reverse to [A,B,C] and append goal. Internal indices are zero-based; caller IDs need not be consecutive.

```{raw} html
<div class="hb-card"><div class="hb-title">Walk backward through parent pointers</div><div class="m12-steps"><div class="m12-step"><b class="blue">111, C</b><br><span class="hb-caption">Prev B</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">011, B</b><br><span class="hb-caption">Prev A</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">001, A</b><br><span class="hb-caption">Prev −1</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">000</b><br><span class="hb-caption">Reverse</span></div></div><p class="hb-caption">Clear known bit with XOR; C, B, A reverses to A, B, C.</p></div>
```
```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/optimal-route.svg" alt="Reconstructed optimum: 49 seconds" loading="lazy"></figure>
```

Brute force gives all six totals:

| Order | Total |
|---|---:|
| A,B,C | 49 |
| A,C,B | 53 |
| B,A,C | 61 |
| B,C,A | 69 |
| C,A,B | 64 |
| C,B,A | 68 |

```{raw} html
<div class="hb-card"><div class="hb-title">Brute-force oracle: all six permutations</div><div class="m12-barlabel"><span>ABC</span><b>49 s</b></div><div class="m12-track"><div style="background:#16a34a;width:70.00%"></div></div><div class="m12-barlabel"><span>ACB</span><b>53 s</b></div><div class="m12-track"><div style="background:#2563eb;width:75.71%"></div></div><div class="m12-barlabel"><span>BAC</span><b>61 s</b></div><div class="m12-track"><div style="background:#2563eb;width:87.14%"></div></div><div class="m12-barlabel"><span>BCA</span><b>69 s</b></div><div class="m12-track"><div style="background:#2563eb;width:98.57%"></div></div><div class="m12-barlabel"><span>CAB</span><b>64 s</b></div><div class="m12-track"><div style="background:#2563eb;width:91.43%"></div></div><div class="m12-barlabel"><span>CBA</span><b>68 s</b></div><div class="m12-track"><div style="background:#2563eb;width:97.14%"></div></div><p class="hb-caption">Confirms minimum of the teaching matrix.</p></div>
```
```{raw} html
<iframe class="m52-frame" title="Editable exact route solver — symmetric or directed" src="../_static/interactive/module-5.2/matrix-solver.html" height="1800" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

If a directed matrix has no feasible full route (some edges unavailable), return infinity and no order rather than reconstruct an arbitrary state. The quoted project case assumes finite costs. The teaching solver supports asymmetric costs and explicit unavailable directed edges.

## 17. Count the states and transitions — exactly

For any last stop, the remaining n−1 bits can be chosen freely, so valid state count is $n2^{n-1}$. Equivalently sum $\binom nk k$ over k.

```{raw} html
<div class="hb-card"><div class="hb-title">Count states by fixing one last node</div><div class="m12-steps"><div class="m12-step"><b class="blue">Last</b><br><span class="hb-caption">n choices</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Require</b><br><span class="hb-caption">Bit = 1</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Others</b><br><span class="hb-caption">2^(n−1)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Total</b><br><span class="hb-caption">n·2^(n−1)</span></div></div><p class="hb-caption">For n = 11: 11 × 1,024 = 11,264 valid states.</p></div>
```

For a directed pair (last,next), choose the last among n and next among n−1; enforce last present, next absent; each of the n−2 other bits is free. Hence $n(n-1)2^{n-2}$ valid attempted relaxations in a complete finite graph (n≥2; zero for n≤1). Successful updates can be fewer.

```{raw} html
<div class="hb-card"><div class="hb-title">Count transitions by fixing two different nodes</div><div class="m12-steps"><div class="m12-step"><b class="blue">Last</b><br><span class="hb-caption">n</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Next</b><br><span class="hb-caption">n−1</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Others</b><br><span class="hb-caption">2^(n−2)</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Total</b><br><span class="hb-caption">n(n−1)2^(n−2)</span></div></div><p class="hb-caption">For n = 11: 11 × 10 × 512 = 56,320 relaxations.</p></div>
```

For n=11:

| Quantity | Count |
|---|---:|
| Complete orders | 39,916,800 |
| Brute-force edge lookups | 479,001,600 |
| Valid nonempty states | 11,264 |
| Valid attempted relaxations | 56,320 |
| Dense cells in one table | 22,528 |
| Dense cell count + attempted relaxations | 78,848 |
| Whole mask loops skip empty row: scans | 22,517 |
| Inner membership checks, full graph | 123,904 |
| Final candidate evaluations | 11 |

```{raw} html
<div class="hb-card"><div class="hb-title">The n = 11 operation-count ledger</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Quantity</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Count</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Orders</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">39,916,800</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Brute edge lookups</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">479,001,600</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Valid states</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">11,264</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Attempted relaxations</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">56,320</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Dense cells (one table)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">22,528</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Simplified DP proxy</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">78,848</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">Inner membership checks</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">123,904</td></tr></tbody></table></div><p class="hb-caption">479,001,600 / 78,848 = 6,075× proxy ratio.</p></div>
```

The source's simplified proxy compares 479,001,600 edge lookups to 78,848 (dense cells + valid transitions): ratio **6,075 exactly**. It excludes failed membership checks, initialization, goal min, arithmetic, memory, and matrix construction, and compares different units of work. It is not measured execution speed. The previous 161 figure compared factorial count with $2^nn^2$, a complexity-scale expression, not consistent counters.

```{raw} html
<iframe class="m52-frame" title="Operation counts, not a measured speedup" src="../_static/interactive/module-5.2/count-calculator.html" height="1300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 18. The growth curve and memory cliff

| n | Brute lookups | Transitions + cells | Ratio (proxy) |
|---:|---:|---:|---:|
| 4 | 120 | 112 | 1.071 |
| 5 | 720 | 320 | 2.25 |
| 6 | 5,040 | 864 | 5.833 |
| 7 | 40,320 | 2,240 | 18 |
| 8 | 362,880 | 5,632 | 64.432 |
| 9 | 3,628,800 | 13,824 | 262.5 |
| 10 | 39,916,800 | 33,280 | 1,199.423 |
| 11 | 479,001,600 | 78,848 | 6,075 |

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/growth-log.svg" alt="Factorial enumeration vs exponential DP (log scale)" loading="lazy"></figure>
```
```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/ratio-growth.svg" alt="Proxy advantage grows sharply with n" loading="lazy"></figure>
```

In the simplified proxy, n=4 is the first positive n≥2 where the ratio exceeds 1; actual crossover is implementation dependent. $2^nn^2>n!$ for n=1 through 7 and reverses at n=8. Comparing a bound/scale expression with orders is misleading. Standard time complexity $O(n^2 2^n)$; dense storage $O(n2^n)$.

Using the source's rough **32 bytes per cell per table** for two tables (not measured Python memory), decimal MB:

| n | estimated memory | Relative proxy work to n=11 |
|---:|---:|---:|
| 11 | 1.442 MB | 1× |
| 15 | 31.457 MB | 28.052× |
| 18 | 301.990 MB | 314.182× |
| 20 | 1,342.177 MB | 1,529.351× |
| 24 | 25,769.804 MB | 34,470× |
| 25 | 53,687.091 MB | 74,473× |

```{raw} html
<div class="hb-card"><div class="hb-title">Memory grows beyond the practical Python range (GB)</div><div class="m12-barlabel"><span>n = 11</span><b>0.001 GB</b></div><div class="m12-track"><div style="background:#16a34a;width:1.00%"></div></div><div class="m12-barlabel"><span>n = 15</span><b>0.031 GB</b></div><div class="m12-track"><div style="background:#16a34a;width:1.00%"></div></div><div class="m12-barlabel"><span>n = 18</span><b>0.302 GB</b></div><div class="m12-track"><div style="background:#16a34a;width:1.00%"></div></div><div class="m12-barlabel"><span>n = 20</span><b>1.342 GB</b></div><div class="m12-track"><div style="background:#16a34a;width:2.49%"></div></div><div class="m12-barlabel"><span>n = 24</span><b>25.770 GB</b></div><div class="m12-track"><div style="background:#d97706;width:47.72%"></div></div><div class="m12-barlabel"><span>n = 25</span><b>53.687 GB</b></div><div class="m12-track"><div style="background:#dc2626;width:99.42%"></div></div><p class="hb-caption">32 bytes/cell/table × 2 tables; exceeds 32 GB at n = 25.</p></div>
```

With this arithmetic alone, n=25 is the first exceeding 32 decimal GB; real available RAM, lists/objects, allocator, OS and other processes can change the limit. A 32 GiB machine also cannot hold the estimated 53.687 GB at n=25. Time often becomes impractical before memory. Earlier source estimate of ~10,000× work for n=20 is inconsistent with this proxy; it is ~1,529×.

```{raw} html
<iframe class="m52-frame" title="Estimate the memory and work cliff" src="../_static/interactive/module-5.2/memory-calculator.html" height="1300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 19. A symmetric matrix is possible — but not required

For a constant baseline MotionModel using Euclidean distance, symmetric quaternion angle, equal acceleration/rate limits, identical settle and overhead in both directions, $c[i][j]=c[j][i]$. It can be anisotropic in a more detailed model, and asymmetry is allowed by Held–Karp.

```{raw} html
<div class="hb-card"><div class="hb-title">Mirror a matrix only after verifying symmetry</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Full 13 × 13</span><p>169 entries<br>Required if directed</p></div><div class="hb-panel"><span class="hb-badge green">Symmetric upper triangle</span><p>91 incl. diagonal<br>78 off-diagonal</p></div></div><p class="hb-caption">DP works without mirroring.</p></div>
```

13×13 full evaluations=169. If symmetry has been verified, upper triangle including diagonal contains $13(14)/2=91$ independent entries, or 78 distinct non-self pairs excluding diagonal. Some are not needed for fixed endpoints. That is a possible optimization, not necessary for correctness. Avoid using mirrored values in an unverified directional model.

```{raw} html
<iframe class="m52-frame" title="Compare matrix storage/evaluation counts" src="../_static/interactive/module-5.2/matrix-count-calculator.html" height="1300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 20. The fan allocation complement property

The supplied Module 2.7 column data give the following positive fan index sets (0-based), negative sets being their complements. The weights are rounded educational values, common to both directions for a component.

| Component k | Positive fans | Negative fans | w_k |
|---|---|---|---:|
| Fx | 4,5,6,7 | 0,1,2,3 | .3315 |
| Fy | 1,2,6,7 | 0,3,4,5 | .6027 |
| Fz | 2,3,4,7 | 0,1,5,6 | .4911 |
| Tx | 1,3,4,6 | 0,2,5,7 | 19.8198 |
| Ty | 2,3,5,6 | 0,1,4,7 | 13.1935 |
| Tz | 0,3,6,7 | 1,2,4,5 | 7.3257 |

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/fan-complements.svg" alt="Six rounded columns: every fan has exactly one sign" loading="lazy"></figure>
```

Each fan lies in exactly one sign group per component, so WP[i,k]+WM[i,k]=w_k in this fixture. For a wrench vector $y=(F_x,F_y,F_z,T_x,T_y,T_z)$:

$$a_i(y)=\sum_k \big(WP_{ik}\max(y_k,0)+WM_{ik}\max(-y_k,0)\big).$$

Switching every sign swaps WP/WM. Sum the two raw results: $a_i(y)+a_i(-y)=\sum_k w_k|y_k|=C$, independent of i. Thus $a_i(-y)=C-a_i(y)$.

```{raw} html
<div class="hb-card"><div class="hb-title">Global wrench inversion reflects raw allocations</div><div class="m12-steps"><div class="m12-step"><b class="blue">Raw aᵢ</b><br><span class="hb-caption">Pos/neg</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Swap</b><br><span class="hb-caption">WP ↔ WM</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Sum</b><br><span class="hb-caption">wₖ const</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Result</b><br><span class="hb-caption">C − aᵢ(y)</span></div></div><p class="hb-caption">C = Σ wₖ |yₖ|. Holds for supplied complement fixture.</p></div>
```

After common-mode subtraction ($a_i-\min a$), the maximum is $\max a-\min a$. The reversed raw allocation is a reflection: its maximum C−min a and minimum C−max a, so the same range.

$$
\operatorname{load}(-y)=\operatorname{load}(y)=\frac{\max a-\min a}{F_{\max}}.
$$

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/range-reflection.svg" alt="Reflection preserves max minus min" loading="lazy"></figure>
```

For a small numeric example $F=(.04,.03,0)$ N, T=0, C=.3315(.04)+.6027(.03)=.031341 N. Raw a: [0, .018081, .018081, 0, .013260, .013260, .031341, .031341]. Reversed raw: C−a. With Fmax=.06 N, both normalized loads=.52235. Individual fans differ; the maximum after min-subtraction matches.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/fan-example.svg" alt="Mixed wrench fixture: reflected per-fan raw forces" loading="lazy"></figure>
```
```{raw} html
<iframe class="m52-frame" title="Verify complement reflection using the rounded fixture" src="../_static/interactive/module-5.2/allocation-calculator.html" height="1650" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

This is an algebraic property of the **rounded fixture** and stated min-removal load rule. Validate exact deployed WP/WM and physical model before using the property operationally.

## 21. Conditional symmetry of the fan leg; exact-sign caveat

The notes give a plausible conditional reversal argument. Reverse a straight leg from i→j to j→i: the world displacement negates, distance stays the same; shortest relative angular motion reverses its axis while angle magnitude remains unchanged (careful with quaternion conventions and antipodal/180° degeneracy). Under reversed matched attitudes, body push/turn commands must be shown to transform consistently. Effective inertia using squared axis components is unchanged for axis reversal. A symmetric attitude sample grid yields the same sampled set in reverse order if slerp and conventions agree.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/reverse-leg.svg" alt="Reversing a leg reverses matched directions" loading="lazy"></figure>
```
```{raw} html
<div class="hb-card"><div class="hb-title">Four worst-case sign combinations are invariant</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Original</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Global inverse</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">(+F, +T)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">(−F, −T)</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">(+F, −T)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">(−F, +T)</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">(−F, +T)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">(+F, −T)</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">(−F, −T)</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">(+F, +T)</td></tr></tbody></table></div><p class="hb-caption">Set equality does not guarantee real schedule reverses.</p></div>
```

If the planner tests the same matched directions and the same four sign combinations, has symmetric authority/inertia/dynamics and limits, uses a reversal-invariant balance/optimization, and adds the same settle, then the calculated duration is symmetric. The complete actual implementation is not present, so this is a conditional proof, not a verified production theorem. Verify degenerate quaternion paths, axis conversion, sign conventions, exact limits, directional conditions and sampling.

**Important correction:** the notes claim S9's exact-sign load check necessarily breaks symmetry. But the proved complement identity already says exact simultaneous global wrench inversion has the same load. Dropping a worst-case sign maximization **may** break reversal symmetry if the reversed schedule no longer corresponds to a global sign inversion at matched attitudes, if phase/relative sign choices, coupling, or directional/temporal constraints differ. It does not automatically break symmetry. A counterexample to the claim is a single force command with a complementary table and global sign reversal: equal load even without checking all four sign combinations.

```{raw} html
<div class="hb-card"><div class="hb-title">Exact-sign planning is not automatically asymmetric</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge green">Global inversion</span><p>load(y) = load(−y)<br>Complement identity</p></div><div class="hb-panel"><span class="hb-badge orange">May become asymmetric</span><p>Relative phase/sign changes<br>Direction-dependent limits</p></div></div><p class="hb-caption">Test actual reversed Leg duration before mirroring.</p></div>
```

Use the algorithm on directed matrices and treat symmetry only as a separately tested optimization.

## 22. Implementation and performance engineering

The source builds nodes [start] + ordinary stops + [goal], handles n=0 explicitly, creates dense best/parent arrays, initializes singleton costs and relaxes all unvisited next stops. Adding 1 maps DP index to ordinary node index in c. After the full-mask min, backtrack parent pointers, reverse, and map zero-based ordinary indices to original keys. Strict less-than keeps the first minimum encountered; the final tuple min ties by index. Determinism is conditional on stable input order, loop order and numeric arithmetic; it is not a guarantee of lexicographically smallest optimal route.

```{raw} html
<div class="hb-card"><div class="hb-title">End-to-end Held–Karp implementation</div><div class="m12-steps"><div class="m12-step"><b class="blue">Matrix</b><br><span class="hb-caption">Static</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Init</b><br><span class="hb-caption">Singletons</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Relax</b><br><span class="hb-caption">Masks ↑</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Goal</b><br><span class="hb-caption">Add edge</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Walk</b><br><span class="hb-caption">Backtrack</span></div></div><p class="hb-caption">Check n = 0, ∞, missing route, ties, key mapping.</p></div>
```

A route_time function independently sums the selected edges; check both reconstructed total and equality to brute force on small cases.

```{raw} html
<div class="hb-card"><div class="hb-title">Two independent assertions catch different mistakes</div><div class="hb-grid"><div class="hb-panel"><span class="hb-badge blue">Re-sum returned path</span><p>Check all ordinary stops<br>Start &amp; goal fixed<br>Matches stored total</p></div><div class="hb-panel"><span class="hb-badge green">Brute force</span><p>Enumerate small cases<br>Compare global optimum<br>Include directed cases</p></div></div><p class="hb-caption">Model physics tested separately.</p></div>
```

Matrix building and search are different workloads. A source-reported 9 sampled attitudes ×4 signs gives 36 load checks per sweep. An illustrative assumed 41 sweeps yields 1,476 calls/leg and 249,444 for 169 evaluations. This is not a verified upper bound: actual control flow, repeated routines, early exits, bisection and sample construction matter. Benchmark actual FanModel separately; the source speed test uses cheap MotionModel. Pre-start work consumes wall time and may affect official limits; use verified timing and permitted sequence.

```{raw} html
<div class="hb-card"><div class="hb-title">Separate matrix construction from subset search</div><div class="m12-steps"><div class="m12-step"><b class="blue">Attitudes</b><br><span class="hb-caption">9 samp.</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Signs</b><br><span class="hb-caption">4/sweep</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Sweeps</b><br><span class="hb-caption">41 toy</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">169 edges</b><br><span class="hb-caption">249,444</span></div></div><p class="hb-caption">36 × 41 × 169 calls under assumed loop count.</p></div>
```
```{raw} html
<iframe class="m52-frame" title="Estimate matrix-construction calls" src="../_static/interactive/module-5.2/workload-calculator.html" height="1300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 23. Case study — distinguish validation levels

The supplied E1 notes report 2/8 checkpoints, no goal, 216.5 s, arbitrary list order and 30 s move timeouts. E2 reports 8/8 Lv3 plus goal in 262.9 s after routing/model changes; E3 reports 8/10. These are not controlled comparisons: timeouts, calibration, control, course differences and scoring can affect results. The photos/diagrams here are conceptual.

```{raw} html
<div class="hb-card"><div class="hb-title">Source-reported early mission results</div><div class="wy-table-responsive"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Run</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Checkpoint report</th><th style="text-align:left;padding:7px 9px;border-bottom:2px solid var(--hb-border)">Time / goal</th></tr></thead><tbody><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">E1</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">2/8</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">216.5 s; no goal</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">E2</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">8/8 Lv3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">262.9 s; goal</td></tr><tr><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);font-weight:600;">E3</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">8/10</td><td style="padding:6px 9px;border-bottom:1px solid var(--hb-border);">Different Hard course</td></tr></tbody></table></div><p class="hb-caption">Observations, not an isolated routing experiment.</p></div>
```

The supplied W1 notes describe another team's Normal route [1,2,3,5,10,8,9,12], with modeled 264 s versus reported 262.3 s. Difference 1.7 s / 262.3 ≈0.648%. This one agreement is useful external corroboration but does not prove global objective accuracy, independent method, actual course comparability or robust prediction. The algorithm's proof pertains to the specified static matrix, not a live run.

```{raw} html
<div class="hb-card"><div class="hb-title">Separate four kinds of validation evidence</div><div class="m12-steps"><div class="m12-step"><b class="green">Proof</b><br><span class="hb-caption">Static</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="blue">Oracle</b><br><span class="hb-caption">Small n</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="orange">Calib.</b><br><span class="hb-caption">Measured</span></div><span class="m12-right">&rarr;</span><div class="m12-step"><b class="green">Live</b><br><span class="hb-caption">Rules</span></div></div><p class="hb-caption">One route match does not prove global physical optimality.</p></div>
```

Source-reported 40 oracle cases with orientations are stronger for testing the implementation's **specification**, and reported route/time agreement is evidence about model calibration. Neither proves all implementation behavior or physical performance. Random orientations exercise angle-dependent costs, but testing an oracle that uses the same move_time could miss a shared missing-angle bug; include an independent known-angle expected cost and independent model tests.

```{raw} html
<iframe class="m52-frame" title="Compare a reported modeled and actual time" src="../_static/interactive/module-5.2/evidence-calculator.html" height="1300" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 24. Labs and checkpoint quiz

**Lab A — Fill the notebook.** Reproduce all singleton, pair and full states and the final parent walk.

```{raw} html
<iframe class="m52-frame" title="Lab A — Fill the notebook" src="../_static/interactive/module-5.2/lab-a.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab B — Break greedy.** Check the two-stop example and the four-stop example above; calculate their cost differences.

```{raw} html
<iframe class="m52-frame" title="Lab B — Greedy counterexamples" src="../_static/interactive/module-5.2/lab-b.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab C — Dependency order.** Work out 5 OR 2; explain why descending numeric order is invalid in general.

```{raw} html
<iframe class="m52-frame" title="Lab C — Dependency order" src="../_static/interactive/module-5.2/lab-c.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab D — Count exactly.** Compute n=7,9,11 states, relaxations, cells and ratio. Compare actual nested-loop membership checks.

```{raw} html
<iframe class="m52-frame" title="Lab D — Exact counts" src="../_static/interactive/module-5.2/lab-d.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab E — Symmetry.** Verify all six rounded columns and the load reflection on 200 synthetic wrenches. The bundled synthetic reversal test also evaluates 50 toy pose pairs with invariant rotation samples and four signs; it is not actual fanctl.Leg. Verify real Leg separately using authorized code. Explain why exact-sign alone does not imply asymmetry.

```{raw} html
<iframe class="m52-frame" title="Lab E — Complement symmetry" src="../_static/interactive/module-5.2/lab-e.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab F — Implement and test.** Write held_karp independently. Compare 200 symmetric and 200 directed random matrices (n=1..7) against all permutations, track relaxations, verify objective and reconstructed route and handle no-stop/ties/unreachable cases. Run tools/routing_labs.py from the ZIP root.

```{raw} html
<iframe class="m52-frame" title="Lab F — Test exact planning" src="../_static/interactive/module-5.2/lab-f.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Lab G — The cliff.** Estimate memory for n=15,18,20,24,25; run optional benchmark using the supplied synthetic matrix. Extrapolation is proxy-based, not timing guarantee.

```{raw} html
<iframe class="m52-frame" title="Lab G — Memory and benchmark" src="../_static/interactive/module-5.2/lab-g.html" height="450" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

**Checkpoint quiz:** explain each before revealing.

```{raw} html
<iframe class="m52-frame" title="Checkpoint quiz — answer before revealing" src="../_static/interactive/module-5.2/checkpoint-quiz.html" height="1700" loading="lazy" style="width:100%;border:0;display:block"></iframe>
```

## 25. Glossary and next module

| Term | Meaning |
|---|---|
| Fixed-end TSP path | Visit all ordinary stops, start and end at specified distinct nodes |
| Cost matrix | Static edge-time predictions, possibly directed |
| Greedy / nearest neighbour | Pick local cheapest next stop; no global guarantee |
| State | Visited set + current last stop, sufficient under static additive costs |
| Bitmask | Binary checklist stored as integer |
| Relaxation | Try an edge and update if total prefix cost improves |
| Held–Karp | Exact subset dynamic program for the given TSP matrix |
| Topological order | Process prerequisites before states that depend on them |
| Parent pointer | Predecessor that produced a recorded minimum |
| Column complement | WP+WM constant in each wrench component over fans |
| Oracle | Independent exhaustive reference for small-instance checks |

**Next — Module 4.3: Budgets, orienteering and the go-home rule.** The notes report all-stop route median 317 s (Hard), 368 s (Very hard), versus a 300 s budget. Those medians need the actual data for verification. Held–Karp computes best prefix costs for each subset already, so the subset decision can reuse those states rather than solving 2,048 independent full problems.

```{raw} html
<figure class="m52-figure"><img src="../_static/images/module-5.2/next-subset.svg" alt="Next lesson: choose a feasible subset" loading="lazy"></figure>
```

The source's illustrative rule: leave for candidate only if elapsed + pad(candidate cost + goal cost) + reserve ≤ budget (and any applicable goal factor/obligations are accounted for). The actual runtime needs permitted start, verified clock, current pose, safe move, required hold/finish and uncertainty. If planning and live rules estimate differently, a route may be planned but rejected in flight. Matching assumptions improves consistency, not a guarantee of execution. Module 5.3 develops the budgeted objective.
