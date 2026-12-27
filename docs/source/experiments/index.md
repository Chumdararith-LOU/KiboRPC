# Experiments

Empirical record of local Docker Gazebo runs (`E1–E7`, `L1`), web-simulator
sweeps (`W1–W12`), realistic offline benchmarks, rejected ideas, and post-v2.6
R&D (`C1`, `S8`, `W13–W14`).

All figures are drawn directly from `KiboRPC 7th — Technical Report v1.0 to v2.6.md`
and `kibo-rpc-experiment-log.md`. Local runs, web runs, and offline simulations
are labeled separately.

---

## 1. Methodology & Acceptance Bar

### The One-Change Rule (agreed `2026-11-21`)

After `v1.1` bundled multiple edits and hid the cause of a regression (`E4`),
every version made **one change** and received a baseline run before the next.
When web tickets ran scarce (from `v2.1`), closely related changes were
occasionally shipped together — but each was still ablated separately offline
first.

### Six Test Layers (cheapest to most realistic)

1. **`tests/test_offline.py`** — unit tests for judge pose rules, course generation, and planner optimality against brute force.
2. **`tests/dry_run.py` (kinematic mode, `v1.x`)** — runs the real `user_template.py` against fake ROS, fake v1.2 judge, and fault flags (`--abort`, `--err`, `--slow`, `--goal-slow`, `--kpr`).
3. **`sim/ib2sim.py` (6-DOF physics mode, `v2.0`)** — models JAXA's fan allocation, `N_SAT = 4` saturation rule, `0.01 s` fan lag, `20 %` noise, and `0.1 s` nav delay/bias. Matched local Gazebo within `−0.2` to `+0.1 s` per leg.
4. **Web-like judge timing (`v2.3`)** — `--weblag` starts the hold `0.3 s` after report (`+2.7 s` on first report) and answers `0.2 s` later; prints `HOLDS` worst-pose summaries.
5. **Realistic disturbances (`v2.5`)** — `--gravity` replays the `15` recorded 3-axis web gravity series from chosen start points (`--gstart`); `station.py` enforces inelastic JPM wall contact (`0.1 m` sphere, friction `0.5`).
6. **Stress audit (`v2.6`)** — sweeps `--jlag`, `--hold`, `--navdelay`, `--mass`, `--fanscale`, `--gscale`, and late judge start.

### Standard A/B Acceptance Criteria

The standard offline A/B runs **`40` courses (`10` per level) × `5` gravity start points = `200` pulsed runs**, plus **`40` calm runs** (`8` parallel workers). A candidate is adopted only if:

1. Its mean score is higher than the baseline.
2. It has **no more** imperfect runs or hand-backs.
3. The worst pose seen by the judge stays inside Lv3 margins (`0.10 m`, `10°` centering, `10°` roll).

---

## 2. Local Gazebo Milestones (`E1–E7`, `L1`)

Note: `E1–E7` ran under **simulator v1.0** rules. Goal counts marked with `*`
would fail under simulator v1.2's strict rule requiring *every* checkpoint to
pass before earning the goal bonus.

| Run | Version | Level | Scored (Lv3) | Goal | Judge Time | Key Lesson |
| --- | --- | --- | --- | --- | --- | --- |
| `E1` | baseline | Normal | `2 / 8` | no | `216.5 s` | 30 s timeout too short; list-order zig-zag; measured JAXA controller `~0.010–0.014 m/s²` |
| `E2` | `v1.0` | Normal | **`8 / 8`** | **yes** | `262.9 s` | Held–Karp + mirror-judge + `aim_from_here` works; refit `a ≈ 0.010 m/s²`, `α ≈ 0.18 rad/s²`, `~3 s` settle |
| `E3` | `v1.0` | Hard | `8 / 10` | yes\* | `265.3 s` | Translate-then-turn confirmed; goal leg (`6.39 m`, `179°`) hit `60 s` timeout |
| `E4` | `v1.1` | Hard | `7 / 10` | yes\* | `244.3 s` | `1.15×` padding cost a checkpoint (`56 s` unused) → One-Change Rule |
| `E5` | `v1.2` | Hard | **`9 / 10`** | yes\* | `254.9 s` | Time-budgeted orienteering works; real/estimate `0.96` across 39 legs |
| `E6` | `v1.3` | Very hard | `0` (flew `9 / 12`) | — | — | Judge missed non-latched Mission Start by `3.7 s` → `judge_link.py` |
| `E7` | `v1.4` | Very hard | **`9 / 12`** | yes\* | `253.9 s` | Readiness gate confirmed (`5.3 s` margin before Mission Start) |
| `L1` | `v2.0` | Normal | **`8 / 8`** | **yes** | **`172.2 s`** (`156.9 pt`) | First live Gazebo proof of `/ctl/wrench`; `2–4 mm` accuracy |
| `L1` | `v2.0` | Very hard | **`12 / 12`** | **yes** | **`222.3 s`** (`188.9 pt`) | Legs matched `ib2sim.py` within `−0.2` to `+0.1 s`; first verdict `3.7 s` |

---

## 3. Web Simulator Scoreboard (`W1–W12`, sim v1.2 rules)

Each web run is a **different random course and gravity-pulse realization**, so
columns are not strictly like-for-like. Rankings among `v2.3–v2.6` rest on the
paired offline benchmark in Section 4 below.

### Phase 1 (`v1.4.1–v1.8`, JAXA motion controller)

| Run | Version | Normal | Hard | Very hard | All Lv3 + Goal |
| --- | --- | --- | --- | --- | --- |
| `W1` | `v1.4.1` | `63.7` (`5/8`) | `82.7` (`7/10`) | `89.9` (`8/12`) | `0 / 3` |
| `W2` | `v1.5` | `126.1` (`256.0 s`) | `95.0` (`9/10`) | `93.3` (`8/12`) | `1 / 3` |
| `W3` | `v1.6` | `134.1` (`234.4 s`) | `93.2` (`8/10`) | `102.0` (`9/12`) | `1 / 3` |
| `W4` | `v1.7` | `87.3` (`7/8`) | `92.9` (`8/10`) | `98.6` (`9/12`) | `0 / 3` |
| `W5` | `v1.8` | `80.7` (`7/8`) | `94.7` (`8/10`) | `95.9` (`9/12`) | `0 / 3` |

*Note:* `W3` (`v1.6`) dashboard Final Scores decoded the official formula within `0.1 pt`.

### Phase 2 (`v2.0–v2.6`, direct `/ctl/wrench` fan controller)

| Run | Version | Normal | Hard | Very hard | All Lv3 + Goal | 3-Course Avg |
| --- | --- | --- | --- | --- | --- | --- |
| `W6` | `v2.0` | `117.7` (`279.1 s`) | `85.7` (`8/10`, `278.6 s`) | `159.4` (`281.2 s`) | `2 / 3` | `~120.9 pt` |
| `W7` | `v2.1` | `146.2` (`201.4 s`) | `173.9` (`198.7 s`) | `179.4` (`241.2 s`) | **`3 / 3`** | `166.5 pt` |
| `W8` | `v2.2` | `150.7` (`189.1 s`) | `158.1` (`235.3 s`) | `183.5` (`233.0 s`) | **`3 / 3`** | `164.1 pt` |
| `W9` | `v2.3` | `155.0` (`177.4 s`) | **`178.9`** (`187.1 s`) | `185.6` (`228.9 s`) | **`3 / 3`** | `173.2 pt` |
| `W10` | `v2.4` | `157.4` (`170.8 s`) | `176.9` (`191.8 s`) | **`197.7`** (`204.5 s`) | **`3 / 3`** | **`177.3 pt`** |
| `W11` | `v2.5` | **`165.6`** (`148.5 s`) | `171.5` (`204.2 s`) | `188.1` (`223.9 s`) | **`3 / 3`** | `175.0 pt` |
| **`W12`** | **`v2.6`** | `162.0` (`158.2 s`) | `173.0` (`200.8 s`) | `188.1` (`223.7 s`) | **`3 / 3`** | **`174.4 pt`** |

Rosbag probes confirmed **`0` fan overload events** (`N_SAT = 4`, peak duty capped at `0.9750`) during user flight across `W7–W12`, and **`0` hand-backs** across `W11–W12` (including two live fan-mode self-recoveries).

---

## 4. Realistic Offline Benchmark (`v2.3–v2.6`)

`40` courses (`10` per level) × `5` recorded 3-axis web gravity start points
(`200` pulsed runs), JPM wall contact on, web-like judge timing, plus `40` calm runs:

| Version | Mean (with pulses) | Perfect | Hand-backs | Calm (`40` runs) |
| --- | --- | --- | --- | --- |
| `v2.3` | `157.4 pt` | `200 / 200` | `7` | `164.0 pt` |
| `v2.4` | `164.1 pt` | `197 / 200` | `6` | `173.2 pt` |
| **`v2.5 = v2.6`** | **`165.0 pt`** | **`199 / 200`** | **`0`** | **`172.9 pt`** |

By difficulty level, `v2.6` averages: **Easy `138.6 pt`**, **Normal `157.9 pt`**,
**Hard `175.9 pt`**, **Very hard `187.6 pt`**. The single imperfect run (`1 / 200`)
is a pulse hitting during the first report's `~3 s` hold, which cannot be foreseen
at report time.

**Stress audit highlights (`v2.6`):**
- Slow judge (`--weblag --jlag=0.3,8.0,0.2`): `155.0 s` / `163.2 pt` on Normal seed 1 (`8 / 8 Lv3`, `0` aborts); across the slow-judge batch, mean jumped from `100.3 pt` (`v2.5`) to **`161.0 pt`**.
- Rejected report (`--judge-fail=1` / `=3`): re-flown in fan mode (`153.5 s` / `163.7 pt`, `0` hand-backs).
- Model mismatch (`--mass=1.15 --fanscale=0.85 --navdelay=0.2`): `219.0 s` / `139.7 pt`, `8 / 8 Lv3`, `0` aborts.

---

## 5. Ideas Tested and Rejected

Half the hypotheses tested were rejected on measured numbers (paired against the
version current at the time, from Technical Report §8):

| Idea | Measured Result | Verdict |
| --- | --- | --- |
| Aim for Lv2 / Lv1 so all CPs fit (`S1`) | Saves only `1–4 s` per stop; Hard fits `6 / 30` at Lv1; Very hard never fits | Rejected (`v1.7` kept free Lv3 edge) |
| Load cap `0.6` + freeze reference when behind (first `v2.1`) | Slower and still handed back (overshoot on restart) | Replaced by path following at `0.80` |
| Bolder return (`65 %` braking, `0.25 m/s`) | 1 Very hard hand-back (`−85 pt`) | Kept `40 %` / `0.20 m/s` |
| Hard stop of next leg during overlap (first `v2.3`) | Fan saturation on stop/restart (`0.072 m / 8.2°` calm) | Replaced by smooth `0.7/s` ramp |
| Pulse-aware hold (block report at load `≥ 0.6`) | `−1.5 pt` per run (`−0.4 pt` at `0.85`, failure returned) | Rejected (~`1 / 200` risk ≈ `0.1 pt/run`) |
| Balanced legs at load cap `0.75` | `+6.7 pt` vs `+8.0 pt` at `0.80`, no fewer failures | Kept `0.80` |
| Gentler turn cap (`60 %` vs `80 %` torque) | Identical scores | Kept `80 %` |
| Faster recovery after pulse (`S7`) | Torque cap never binds; re-plan `−0.01 pt` | Rejected (braking physics limit) |
| Lower top speed (`0.15` / `0.12 m/s`) | `−2.4 pt` / `−4.8 pt` | Rejected |
| Nose-first flight (`S9`: aim strong `±x` axis along path) | Only `0.0–0.6 s` saved per course; `0–3 %` of legs choose it | Rejected |
| Load cap `0.85` / overlap first / `+0.30 m/s` (`S9`) | `−0.09 pt` / `+0.24 pt` (`198/200`) / `−0.25 pt` (`197/200`) | Rejected |

---

## 6. Post-v2.6 Experimental Research (`R&D`, not in v2.6)

`v2.6` is the locked handbook architecture covered in Parts 1–6. The repository
experiment log also documents three later research tracks:

### C1 — Clock & Undock Test (`2026-12-08`, real `judge.py` testbench)

- Tested moving before `/event/mission_start` against the actual shipped `judge.py`.
- Findings: the clock starts **only** on the `/gs/data` `"Mission Start"` string; `"Undocking..."` does nothing (`UNDOCK_START` commented out); early movement detection (`ib2HasMoved`) is commented out in the shipped simulator; early checkpoint reports are rejected (`"mission not started"`).
- **Rulebook caveat:** this is purely a simulator gap — the official Rulebook states the timer starts at undock, so moving early carries disqualification risk under human review.

### S8 — `v3.0-dev` Continuous Fly-Through (`2026-12-05`, offline prototype)

- Unwired prototype (`pathplan.py` + `flythrough.py`) combining post-CP1 legs with `0.20 m` Hermite corner blends, `0.08 m/s` pass speed inside zones, and time-scaled rate gating (`ṙ ≤ 0.4 s⁻¹`).
- Offline (`IB2Sim`, seeds `1–5`, `--nocontact`):
  - **Calm (`15` runs):** `150 / 150 Lv3`, mean Normal `143.6 s` (`167.4 pt`), Hard `163.6 s` (`189.1 pt`), Very hard `189.6 s` (`205.2 pt`).
  - **Recorded 3-axis gravity (`15` runs):** `149 / 150 Lv3`, mean Normal `166.3 s` (`159.0 pt`), Hard `201.3 s` (`172.7 pt`), Very hard `224.0 s` (`185.6 pt`).

### W13 & W14 — `v5.0` / `v5.1` MPC (`glide` + `libkrpc_mpc.so`, `2026-12-25`, web simulator)

*Note:* Logged from `user_program_output.log`; rosbag extraction (`reconstruct_web_logs.py` / `probe_bag.sh`) was not yet run on the `.simulation.bag.zip` archives when recorded.

| Run | Version | Normal | Hard | Very hard | 3-Course Avg | Solver & Tracking |
| --- | --- | --- | --- | --- | --- | --- |
| `W13` | `v5.0` | `105.21 s` (`181.42 pt`) | `120.25 s` (`207.89 pt`) | `157.54 s` (`221.23 pt`) | `203.51 pt` | `937` solves, `0` failed, `7–9 ms` mean, `≤ 5 mm / 0.6°` |
| `W14` | `v5.1` | `119.39 s` (`176.22 pt`) | `124.52 s` (`206.04 pt`) | **`140.81 s` (`229.59 pt`)** | **`203.95 pt`** | `955` solves, `0` failed, `8–10 ms` mean, `≤ 7 mm / 0.8°` |

Both sweeps scored **`30 / 30 Lv3`, `3 / 3` goals, `Illegal: False`**, absorbing
pulses up to `144 mN` (`W14` Very hard, CP11) while holding `1–4 mm` tracking.
