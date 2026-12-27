# Case Studies

Nine documented engineering incidents from the Kibo-RPC 7th development cycle
(local Docker Gazebo runs `E1–E6`, web simulator sweeps `W1–W11`, and the
`v2.6` stress audit). Each postmortem follows the same four-part structure:
**Symptom → Root Cause → Arithmetic & Evidence → Fix & Takeaway**.

All numbers below are copied from `KiboRPC 7th — Technical Report v1.0 to v2.6.md`
and `kibo-rpc-experiment-log.md`. Local runs (`E*`), web runs (`W*`), and offline
stress tests are labeled explicitly.

---

## 1. E1 — Baseline Run: Only 2 of 8 Checkpoints (Local Gazebo)

- **Symptom:** The team baseline (`2026-11-21`, run `20261121093747`) finished at `216.5 s` with **`2 / 8` checkpoints** and **no goal**.
- **Root Cause:** Six structural defects stacked together: no pose verification before calling `checkpoint_passed`, flying checkpoints in list order (zig-zagging), a hard `30 s` move timeout (too short for long legs), no 5-minute mission clock or goal fallback, unbounded `wait_for_service` calls, and a `/ib2_user/stop` handler that did not track `__action_active` to cancel in-flight moves.
- **Arithmetic & Evidence:** Measured baseline physics from `localization_history.txt` showed JAXA's controller peaked at `0.197 m/s`, accelerated around `0.010–0.014 m/s²`, paused `1.5–2 s` between translation and rotation, and stopped `1.0–1.5 cm` from target. Long legs exceeded the `30 s` timeout before arriving.
- **Fix & Takeaway:** `v1.0` introduced Held–Karp routing, mirror-judge pose checks (`scorer.py`), `aim_from_here`, finite timeouts, and a mission clock (`E2` jumped to **`8 / 8 Lv3 + goal` in `262.9 s`**). **Lesson:** verify every rule the judge checks before reporting, and bound every ROS wait.
- **Related modules:** [Module 1.1](../part-01-foundations/module-1.1.md), [Module 1.2](../part-01-foundations/module-1.2.md), [Module 4.2](../part-04-mission-planning/module-4.2.md).

## 2. E4 — Hard Run: 56 Seconds Left Unused (Local Gazebo)

- **Symptom:** `v1.1` on Hard (`2026-11-21`, run `20261121144256`) scored **`7 / 10` at `244.3 s`**, leaving **`56 s` of unused time** on the table.
- **Root Cause:** `v1.1` combined two changes at once: raising time padding to `1.15×` and keeping an all-9 route plan that flew to the far end early, then ran out of padded budget and dropped middle checkpoints late.
- **Arithmetic & Evidence:** Compared with `E3` (`8 / 10` at `265.3 s`), the early-report rule reduced report delay from `3.4 s` to `2.0 s`, but the `1.15×` padding masked real slack and broke routing trade-offs. Because multiple edits shipped together, the regression could not be isolated cleanly.
- **Fix & Takeaway:** Adopted the **One-Change Rule** (`2026-11-21`: one change per version with a baseline run before the next) and introduced time-budgeted orienteering (`v1.2`), raising Hard to **`9 / 10` at `254.9 s`** in `E5` (under sim v1.0 rules). **Lesson:** bundle changes and you lose traceability; budget the route before departing.
- **Related modules:** [Module 1.3](../part-01-foundations/module-1.3.md), [Module 4.3](../part-04-mission-planning/module-4.3.md).

## 3. E6 — Very Hard Run: Judge Ignored the Entire Mission (Local Gazebo)

- **Symptom:** `v1.3` on Very hard (`2026-11-21`, run `20261121161010`) ran out the full `600 s` watchdog with **no `result.json` and empty `data.log`**, even though the robot actually flew **`9 / 12` Lv3 + goal in `256.3 s`**.
- **Root Cause:** A startup race inside the simulator. `krpc_api_node` published `"Mission Start"` on `/gs/data` at `16:11:18.996`, **3.7 s before** `/kibo_rpc_judge` subscribed (`16:11:22.656`). Because `/gs/data` is non-latched (keeps no history), the start message vanished and the judge rejected all 9 reports and the finish (`"received before mission start"`).
- **Arithmetic & Evidence:** In `E5`, the judge happened to connect `~6 s` before Mission Start, hiding the race. In `E6`, our node signaled ready `~1 s` before the judge finished connecting, creating a `3.7 s` gap.
- **Fix & Takeaway:** `v1.4` added `judge_link.py`, a readiness gate checking the ROS master subscriber list and `getBusInfo` before calling `mission_start` (waits up to `45 s` if a judge node is registered; `5 s` fallback otherwise). In `E7`, the judge connected `5.3 s` before Mission Start and scored **`9 / 12` at `253.9 s`**. **Lesson:** an RPC service returning success does not prove a downstream non-latched subscriber received the message.
- **Related modules:** [Module 1.7](../part-01-foundations/module-1.7.md).

## 4. W1 — First Web Sweep: Instant First-Move Aborts (Web Simulator)

- **Symptom:** `v1.4.1` on the web simulator (`2026-11-21`) lost the **very first checkpoint** in all three runs (Normal `5 / 8`, Hard `7 / 10`, Very hard `8 / 12`). On Normal, the goal leg also aborted mid-flight after `23 s` (`0.59 m` short), forfeiting the goal.
- **Root Cause:** Two distinct web behaviors absent from the local Docker package:
  1. The web-only `keep_pose_release` node sends its own `/ctl/command` goal **`8 ms`** after our first command following Mission Start, preempting it (`TERMINATE_ABORTED`, `"after 0.0 s"`).
  2. JAXA's collision detector (`dtc.cpp`) interprets a disturbance burst followed by calm as a collision and aborts the active move mid-flight.
- **Arithmetic & Evidence:** `v1.4.1` had no retry logic: it waited `6 s`, saw the robot still at the dock, and skipped the checkpoint. In `W2`, retrying a failed move after `0.5 s` (up to `2` retries) fired on all three runs (`6 / 6` web runs saw the instant first-move abort) and cost only `~0.5 s` instead of a full checkpoint.
- **Fix & Takeaway:** `v1.5` added bounded retries (`0.5 s` gap, `2` retries, go-home checked before retrying non-goal stops). `W2` jumped to **Normal `8 / 8 + goal` (`256.0 s`)**, Hard `9 / 10`, Very hard `8 / 12`, with every report at band 3. **Lesson:** web simulators contain nodes and disturbances absent locally; always retry transient command aborts.
- **Related modules:** [Module 1.7](../part-01-foundations/module-1.7.md), [Module 5.1](../part-05-simulation/module-5.1.md).

## 5. W4 — Normal Run: Skipping a Checkpoint Worth ~35–40 pt with 62 s to Spare (Web Simulator)

- **Symptom:** `v1.7` on Normal (`2026-11-22`) passed all 24 reported checkpoints across the three runs at band 3, yet Normal scored only **`7 / 8`, `87.3 pt`** (CP11 planned skip) and finished at `225.8 s` — **62 s early** under the 300 s budget.
- **Root Cause:** Two interacting planning bugs carried over since `v1.2`:
  1. Our planner billed a **`12.0 s` startup delay** (servers ready at `+10.3 s`) against the 300 s mission clock, even though the web scorer measures `T` from **Mission Start**.
  2. The planner maximized **checkpoint count** instead of the **official score formula**, so it did not see that the final checkpoint unlocks the `+30 pt` completion bonus (`10 + 30 = 40` base points).
- **Arithmetic & Evidence:** The all-8 route was estimated at `274 s`. Billing `12 s` startup turned that into `286 s`; padded `×1.05 + 15 s` reserve yielded **`314.7 s > 300 s`**, forcing a skip. In reality the 7-checkpoint route ran at `0.973×` estimate. All 8 would have finished near `266 s` official time (`≈ 122 pt` instead of `87.3 pt` — **~35 pt lost**).
- **Fix & Takeaway:** `v1.8` anchored the budget, go-home rule, and hard stops to **Mission Start**, tuned `GOAL_LEG_FACTOR = 1.15`, padding `1.03`, reserve `6 s`, and switched to `planner.plan_route_score`. **Lesson:** optimize the exact scoring function and clock the judge actually uses.
- **Related modules:** [Module 1.2](../part-01-foundations/module-1.2.md), [Module 4.4](../part-04-mission-planning/module-4.4.md).

## 6. W6 — v2.0 Web Sweep: Mid-Leg Hand-Backs from Hidden Gravity Pulses (Web Simulator)

- **Symptom:** The first direct-fan controller (`v2.0`, `2026-11-23`) matched local Gazebo beautifully (`L1`: Normal `156.9 pt`, Very hard `188.9 pt`), yet on the web every single run **handed back to JAXA's controller once mid-leg** (Normal `15.8 s`, Hard `37.5 s`, Very hard leg 9). Average score fell to `~121 pt` (Hard `8 / 10`, `85.7 pt`).
- **Root Cause:** Rosbag probing (`wrench.csv`, `duty.csv`, `/ctl/status`, `/rosout`) disproved the "second `/ctl/wrench` publisher" hypothesis and exposed **three** real causes:
  1. Web-only `krpc_gravity_module` re-sets Gazebo gravity every second, creating pulses up to `0.044 m/s²` (**`0.14 N`** on `3.216 kg`) — **almost `2×`** the fans' weakest directional push (`0.071 N`).
  2. `v2.0` planned at **`95 %` fan load** (`LOAD_MAX`), leaving no headroom for corrections or disturbances.
  3. Handing back directly to `STOP_MOVING` while moving at speed tripped JAXA's fan saturation rule (`N_SAT = 4`), shoving the robot unexpectedly.
- **Arithmetic & Evidence:** Across 15 probed web runs, `101` pulses were logged (`4–11` per run; `x: 39`, `y: 27`, `z: 35`), lasting `1–16 s`, with peak `0.043 m/s²` (`0.138 N`). In the Gazebo frame, gravity `g` pushes the robot in our frame with `m · (−g_y, −g_x, −g_z)`.
- **Fix & Takeaway:** `v2.1` capped planned fan load at **`PLAN_LOAD = 0.80`** (`20 %` headroom), added path-following clock waiting (`> 10 cm` lag), capped correction speeds (`6 cm/s`, `0.2 rad/s`), restricted integral action to within `5 cm`, raised settle timeout to `60 s`, and **braked to rest before any hand-back**. `W7` achieved the **first perfect web sweep: `30 / 30 Lv3`, `3 / 3` goals, `166.5 pt` avg**. **Lesson:** probe telemetry before guessing root causes; always leave actuator headroom for unmodeled disturbances.
- **Related modules:** [Module 2.7](../part-02-robot-physics/module-2.7.md), [Module 3.6](../part-03-control-systems/module-3.6.md), [Module 3.7](../part-03-control-systems/module-3.7.md), [Module 5.1](../part-05-simulation/module-5.1.md).

## 7. W10 — Normal Goal Leg: Deck Contact and Uncommanded Spin (Web Simulator)

- **Symptom:** `v2.4` Normal (`2026-11-24`) set a team record average (`177.3 pt`, Very hard `197.7 pt`), but on the Normal goal leg at `t = 149 s` the robot sank **`0.146 m`**, spun **`45°/s` (`0.75 rad/s`)**, tripped the `60°` tracking abort, and handed back to JAXA's controller (recovering cleanly to `8 / 8 Lv3`, `170.8 s`).
- **Root Cause:** Earlier probes only read gravity's `x` component. Reading all three axes (`x`, `y`, `z`) revealed a **3 s, `0.13 N` downward z-pulse** that drove the robot into the Kibo deck. The goal checkpoint has only `~11 cm` between the robot's skin and the deck.
- **Arithmetic & Evidence:** Station mesh clearance dropped to **`0.104 m` against a `0.100 m` sphere radius**. Producing a `0.75 rad/s` spin requires roughly **`20 mN·m`** of torque — more than **double** the fans' maximum `8.19 mN·m` z-torque (and our command was only `0.2–1.1 mN·m`). Ruled out: JAXA's controller (silent until hand-back) and airflow (`≤ 0.027 N`). Replaying the exact W10 Normal course and gravity recording in `ib2sim.py` + `station.py` reproduced **`0.13 m / 61°`** versus the web's **`0.13 m / 60°`**.
- **Fix & Takeaway:** `v2.5` added **fan-mode self-recovery** (`brake_to_rest` until speed `< 0.02 m/s` and spin `< 0.05 rad/s` for `0.5 s`, then re-fly up to `MAX_RECOVERIES = 3` times) and added **`SLOW_RADPS = 0.02 rad/s`** to the settle gate (because offline replay `S6` caught a post-recovery goal report going out mid-spin and drifting `14°` in roll). Realistic offline hand-backs fell from **`6` to `0`**, and `W11` Hard validated self-recovery live (braking in `1.9 s` and finishing Goal 12 at `2 mm`). **Lesson:** reproduce the failure offline on the exact course before writing a fix.
- **Related modules:** [Module 3.9](../part-03-control-systems/module-3.9.md), [Module 5.2](../part-05-simulation/module-5.2.md), [Module 5.3](../part-05-simulation/module-5.3.md), [Module 5.4](../part-05-simulation/module-5.4.md).

## 8. W11 — Very Hard Goal Leg: 21 Seconds Lost to Braking Physics (Web Simulator)

- **Symptom:** `v2.5` Very hard (`2026-11-25`) finished perfectly (`12 / 12 Lv3`, `223.9 s`, `188.1 pt`), with **zero recoveries**, yet the goal leg ran **`21 s` over plan**.
- **Root Cause:** A **3 s sideways gravity pulse** struck while the robot was already cruising at `~0.17 m/s`, pushing along a weak fan axis where full braking achieves only `~0.02 m/s²`.
- **Arithmetic & Evidence:** Applying constant-deceleration kinematics:

  $$d_{\text{stop}} = \frac{v^2}{2a} \approx \frac{0.17^2}{2 \times 0.02} \approx 0.72\text{ m}, \qquad t_{\text{stop}} = \frac{v}{a} \approx \frac{0.17}{0.02} = 8.5\text{ s}$$

  The robot slid `~0.7 m` along the wall while applying full opposing fan force — nothing in software was broken.
- **Fix & Takeaway:** Study `S7` tested "faster recovery" changes (lower torque share, pausing the turn clock, re-planning once at rest if `> 0.25 m` off), and **rejected all three** (first two identical; re-plan `−0.01 pt`). **Lesson:** distinguish software bugs from hardware physics limits; tuning cannot beat $d = v^2/(2a)$.
- **Related modules:** [Module 2.1](../part-02-robot-physics/module-2.1.md), [Module 3.6](../part-03-control-systems/module-3.6.md), [Module 3.9](../part-03-control-systems/module-3.9.md).

## 9. Stress Audit — Slow Judge Verdict Triggered Full Fallback (Offline Stress Test)

- **Symptom:** During the `v2.6` pre-submission robustness audit (`dry_run.py --jlag`), a **calm Normal run** collapsed from **`148 s` to `281 s`** (`100.3 pt`).
- **Root Cause:** `REPORT_WAIT_S` was `6.0 s`. Under a slow simulated judge (`> 6 s` first response, compared with `2.7–3.7 s` normally), the report timed out, was treated as a non-recoverable failure, and handed the entire remaining mission to JAXA's slower controller.
- **Arithmetic & Evidence:** Raising the verdict wait avoided premature fallback: under `--weblag --jlag=0.3,8.0,0.2` (over `8 s` latency on the first report), `v2.6` Normal finished in **`155.0 s` (`163.2 pt`, `8 / 8 Lv3`, `0` aborts, worst hold `0.026 m / 3.1°`)**. Across the slow-judge batch, offline mean jumped from **`100.3 pt` to `161.0 pt`**.
- **Fix & Takeaway:** `v2.6` raised **`REPORT_WAIT_S = 15.0 s`** in `fanmode.py` and updated `user_template.py` so a rejected or unanswered report (`level == 0`) uses the fan-mode retry budget (`MAX_RECOVERIES = 3`) instead of handing back immediately. **Lesson:** stress-test assumptions about external service timing before locking a submission.
- **Related modules:** [Module 3.8](../part-03-control-systems/module-3.8.md), [Module 3.9](../part-03-control-systems/module-3.9.md), [Module 5.4](../part-05-simulation/module-5.4.md).

---

## Forensic Checklist — Methods That Worked

These four investigative habits traced every major bug above (from Technical Report §7):

| Method | Tool / Log Source | What It Reveals |
| --- | --- | --- |
| **Pose history as a time series** | `localization_history.txt` anchored to checkpoint arrivals | Distance off the straight line, speed, and clearance to the JPM mesh right when a leg goes wrong |
| **Align all clocks to Mission Start** | `/rosout`, `judge.log`, `wrench.csv`, `user_program_output.log` | Exact judge-time offset so pulses, aborts, and holds line up to the millisecond |
| **Rotate commands into the world frame** | Body-frame `/ctl/wrench` + logged quaternion | Shows which world axis the controller was fighting — how the downward `z` pulse in `W10` was spotted |
| **Reproduce before fixing** | `dry_run.py --cheat=<cheat_sheet.json> --gravity` | Confirms the hypothesized mechanism matches logged amplitude/spin before touching production code |

> **Evidence boundary:** Remember that `krpc_gravity_module` values in `/rosout` are used **strictly offline** to validate physics and replay failures. The flight program never reads `/rosout` or ground-truth simulator state.
