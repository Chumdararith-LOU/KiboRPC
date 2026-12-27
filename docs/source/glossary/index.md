# Glossary

Alphabetical quick-reference of terms, constants, and acronyms used across the
Kibo-RPC 7th Engineering Handbook. Every entry links to the module that defines
or derives it.

---

## A

**`aim_from_here`**
: Function that computes a target quaternion pointing body `+X` from the robot's *actual* position straight at the AR marker while preserving target twist (roll) about that line. Eliminates centering error caused by sideways position offset (`5.4 cm` offset at `0.5 m` range adds `6°` centering error if uncompensated). See [Module 2.5](../part-02-robot-physics/module-2.5.md).

**Anisotropy**
: Direction-dependent capability. Although Int-Ball2 is spherical externally, its 8 diagonal fans produce `0.181 N` along `±X`, `0.122 N` along `±Z`, `0.0996 N` along `±Y`, and only `0.071 N` in the weakest diagonal direction (`2.55×` ratio). See [Module 2.1](../part-02-robot-physics/module-2.1.md).

**ArUco Marker**
: Fiducial `4×4` dictionary square marker (`0.02 m` side length, OpenCV 3.3.1, IDs `1–12`) placed inside Kibo. Each checkpoint sits `0.5 m` from its marker along the marker normal (`±20°` yaw, `±15°` pitch, random `±180°` roll). See [Module 1.5](../part-01-foundations/module-1.5.md).

## B

**Bang-Coast-Bang Profile**
: Rest-to-rest motion profile consisting of constant acceleration, optional constant-velocity cruise (`V_MAX = 0.25 m/s`, `W_MAX = 0.5 rad/s`), and constant deceleration. Short moves are *triangular* (no cruise); long moves are *trapezoidal*. See [Module 4.1](../part-04-mission-planning/module-4.1.md).

**Body Frame (`body`)**
: Coordinate frame attached to Int-Ball2 itself: `+X` forward (camera optical axis), `+Y` left, `+Z` up. Rotates with the robot. See [Module 2.2](../part-02-robot-physics/module-2.2.md).

## C

**Centering Angle**
: Angle between body `+X` (rotated by the robot's attitude) and the vector from the **robot centre** to the AR marker position. The judge measures from robot centre, ignoring the `0.14 m` camera offset. See [Module 1.5](../part-01-foundations/module-1.5.md).

**CG (Center of Gravity)**
: Point where the robot's mass balances; `ib2.urdf` places a `~1.5 mm` CG offset relative to the geometric origin, producing slight parasitic torque during pure translation. See [Module 2.6](../part-02-robot-physics/module-2.6.md).

**Checkpoint Bands (`Lv1 / Lv2 / Lv3`)**
: Per-checkpoint accuracy thresholds returned by `/mission/get_checkpoints`. Typical values: **Lv3** `0.10 m / 10° / 10°`, **Lv2** `0.20 m / 20° / 20°`, **Lv1** `0.30 m / 30° / 30°` (position / centering / roll). See [Module 1.2](../part-01-foundations/module-1.2.md).

**Completion Gate ($G$)**
: Binary switch (`0` or `1`) in the score formula. Under simulator v1.2, $G = 1$ **only if every checkpoint in the course (including the goal marker 12) passed** and `mission_finished` passes its 1 s hold inside `300 s`. Missing one checkpoint forfeits the `+30` base goal bonus. See [Module 1.1](../part-01-foundations/module-1.1.md) and [Module 1.2](../part-01-foundations/module-1.2.md).

## D

**Direct Fan Control (`/ctl/wrench`)**
: Bypassing JAXA's move-then-turn position controller (`ctl_only`) by publishing body-frame force (`N`) and torque (`N·m`) directly to `/ctl/wrench` at `50 Hz` while JAXA's controller is held in `STAND_BY`. See [Module 3.1](../part-03-control-systems/module-3.1.md).

## E

**Edge Targeting (`v1.7`)**
: Stopping up to `4 cm` short on the approach side and up to `4°` early in rotation (re-aimed via `aim_from_here`), keeping a margin for arrival error inside Lv3 (`0.10 m / 10°`). Saves `~8–10 s` per run on the stock controller. See [Module 6.1](../part-06-optimization/module-6.1.md).

## F

**Fan Allocation (`fsm`)**
: JAXA's node that maps a requested 6-axis body wrench onto the 8 non-reversible fan forces (`f = Wp·y⁺ + Wm·y⁻`, subtracting the minimum so all forces are `≥ 0`) and converts to PWM (`pwm = 4.0825·√f`). See [Module 2.7](../part-02-robot-physics/module-2.7.md).

**Fan Saturation Rule (`N_SAT = 4`, `FMAX = 0.06 N`)**
: Rule inside JAXA's `fsm` allocator: if **4 or more** fans exceed `pwm = 1.0` (`0.06 N`), the 4 highest-demand fans snap to full thrust and **the other 4 switch off**. Our controller enforces `LOAD_MAX = 0.95` so this rule never fires. See [Module 2.7](../part-02-robot-physics/module-2.7.md).

**Feedforward + PD Control**
: Control law combining a model-based *feedforward* wrench (from the planned acceleration $\ddot{r}$ and angular acceleration $\dot{\omega}$) with *proportional–derivative* feedback on position/velocity error (plus integral `KI = 0.4` inside `I_ZONE_M = 0.05 m`). See [Module 3.2](../part-03-control-systems/module-3.2.md) and [Module 3.5](../part-03-control-systems/module-3.5.md).

## G

**Go-Home Rule**
: Runtime safety check before flying to a candidate checkpoint: only depart if `elapsed + pad × (leg_time + goal_time) + reserve ≤ 300 s` (`FAN_PAD = 1.05`, `GO_HOME_RESERVE_S = 6 s`). See [Module 4.3](../part-04-mission-planning/module-4.3.md).

**Gravity Module (`krpc_gravity_module`)**
: Web-simulator-only disturbance node that re-sets Gazebo gravity every second on all three axes (`101` pulses across `15` probed runs, peak `0.043 m/s²` ≈ `0.138 N` on `3.216 kg`, duration `1–16 s`). Maps to our frame as `m · (−g_y, −g_x, −g_z)`. Never read from `/rosout` in flight code. See [Module 5.1](../part-05-simulation/module-5.1.md).

## H

**Hand-Back vs. Self-Recovery**
: *Hand-back* (`brake_and_release`) yields the rest of the mission to JAXA's controller (used only on non-recoverable faults such as stale nav or `> 8` standby overrides). *Self-recovery* (`v2.5`, `brake_to_rest`) brakes to rest in fan mode and re-flies the leg up to `MAX_RECOVERIES = 3` times. See [Module 3.7](../part-03-control-systems/module-3.7.md) and [Module 3.9](../part-03-control-systems/module-3.9.md).

**Headroom (`PLAN_LOAD = 0.80`)**
: Fraction of maximum single-fan capacity reserved for nominal leg plans (`80 %`), leaving `20 %` headroom for feedback corrections, fan noise, and gravity pulses. See [Module 3.9](../part-03-control-systems/module-3.9.md) and [Module 6.2](../part-06-optimization/module-6.2.md).

**Held–Karp Dynamic Programming**
: Exact dynamic-programming algorithm for the Traveling Salesman Problem (TSP) that reduces $N!$ permutations (e.g. $11! = 39{,}916{,}800$) to $O(N^2 2^N)$ states (`subset, last_checkpoint`). Used in `planner.py`. See [Module 4.2](../part-04-mission-planning/module-4.2.md).

**Hold Window (`1.0 s`)**
: Simulator v1.2 judging window triggered by `checkpoint_passed` or `mission_finished`. The judge samples `/sensor_fusion/navigation` for `1.0 s` (22–27 samples on the web); every sample must stay inside the outer band, and the **lowest level** across all samples wins. See [Module 1.6](../part-01-foundations/module-1.6.md).

## I

**`ib2sim.py`**
: Our offline 6-DOF physics twin modeling Int-Ball2 mass/inertia, JAXA's fan allocation and saturation rule, `0.01 s` lag, `20 %` noise, `0.1 s` nav delay/bias, recorded 3-axis web gravity, and JPM wall contact. See [Module 5.2](../part-05-simulation/module-5.2.md).

**Inertia Tensor ($I$)**
: Diagonal `3×3` rotational-resistance matrix for Int-Ball2 (`ib2.urdf`): `diag(0.0136245, 0.0139967, 0.0130568) kg·m²` about `(X, Y, Z)`. Connects torque and angular acceleration via $\tau = I\alpha$ (plus gyroscopic coupling $\omega \times I\omega$). See [Module 2.1](../part-02-robot-physics/module-2.1.md) and [Module 2.6](../part-02-robot-physics/module-2.6.md).

**`iss_body` (World Frame)**
: Station-fixed coordinate frame used by `/sensor_fusion/navigation`, checkpoints, and `MOVE_TO_ABSOLUTE_TARGET`. Origin is at the Docking Station (`(0.200, 0, 0)` start pose); safe area spans `x: 0.2–7.0`, `y: −0.8–0.85`, `z: 0.0–1.68 m`. See [Module 2.2](../part-02-robot-physics/module-2.2.md).

## J

**`judge_link.py` (Readiness Gate)**
: Startup check (`v1.4`) that verifies `/kibo_rpc_judge` is subscribed to non-latched `/gs/data` (via ROS master subscriber list + `getBusInfo`) before sending `mission_start`. Prevents the `E6` lost-start bug. See [Module 1.7](../part-01-foundations/module-1.7.md).

## K

**`keep_pose_release` (KPR)**
: Web-simulator-only node that publishes a `/ctl/command` goal `8 ms` after our first command following Mission Start, preempting it (`TERMINATE_ABORTED`). Mitigated by retry logic (`v1.5`) and standby monitoring (`v2.0+`). See [Module 5.1](../part-05-simulation/module-5.1.md).

**`KEEP_POSE` / `STAND_BY` / `STOP_MOVING`**
: `/ctl/command` handover types (`10`, `0`, `20`). `STAND_BY` silences JAXA's controller (one zero wrench, then idle) so our `/ctl/wrench` loop can fly. `KEEP_POSE` holds position at mission end. `STOP_MOVING` assumes rest and can saturate fans if sent at speed. See [Module 2.8](../part-02-robot-physics/module-2.8.md) and [Module 3.7](../part-03-control-systems/module-3.7.md).

## L

**`Leg` Class (Balanced Legs, `v2.4`)**
: Simultaneous straight-line translation and single-axis rotation sharing one common duration `T`. Balanced legs solve via binary search for the shortest `T` where translation `≤ 80 %`, rotation `≤ 80 %`, and combined fan load `≤ 80 %`, saving `17–28 s` per course. See [Module 3.3](../part-03-control-systems/module-3.3.md) and [Module 6.3](../part-06-optimization/module-6.3.md).

## M

**Microgravity**
: Near-weightlessness caused by continuous free-fall around Earth. Removes *apparent weight* (`31.55 N` → `~0 N`) and floor friction, **not** mass (`3.216 kg`) or inertia — stopping requires active opposing thrust. See [Module 2.1](../part-02-robot-physics/module-2.1.md).

**Mirror-Judge Philosophy (`scorer.py`)**
: Re-implementing the judge's exact distance, centering, roll, and level rules locally on `/sensor_fusion/navigation` so the robot only reports when it knows it passes with margin (`0.05 m / 6°`). See [Module 1.6](../part-01-foundations/module-1.6.md).

## N

**Navigation Bias & Delay**
: Simulated `/sensor_fusion/navigation` lags real motion by **`0.1 s`** and adds fixed biases (position `~2 mm`, velocity `(−5.6, −4.3, 0.24) mm/s`) plus Gaussian noise. Our controller learns velocity bias while docked and predicts `0.1 s` ahead. See [Module 2.9](../part-02-robot-physics/module-2.9.md) and [Module 3.4](../part-03-control-systems/module-3.4.md).

## O

**One-Change Rule**
: Experimental discipline adopted `2026-11-21`: change one variable per version and run a baseline comparison before proceeding, preventing bundled regressions like `E4`. See [Experiments](../experiments/index.md).

**One-Shot Lock**
: Simulator v1.2 rule: once a checkpoint is *accepted* (even at Lv1), it cannot be re-reported to upgrade its grade. Only a *failed* report may be retried. See [Module 1.2](../part-01-foundations/module-1.2.md).

**Orienteering (Time-Budgeted Routing)**
: Choosing the best **subset** and ordering of checkpoints that fits within `300 s` plus the goal leg (`v1.2`), instead of attempting all checkpoints and running out of time mid-course. See [Module 4.3](../part-04-mission-planning/module-4.3.md).

**Overlap Departure (`OVERLAP`, `v2.3`)**
: Starting the next leg immediately after submitting a checkpoint report while ramping the trajectory clocks (`0.7/s`, `0.8 s` look-ahead) so the reference stays inside `5 cm` and `6°` until the verdict returns. Disabled for the first report (`OVERLAP_FIRST = False`, `v2.4`). See [Module 3.8](../part-03-control-systems/module-3.8.md).

## P

**Path-Following Clock Pause**
: Waiting the translational reference clock `tau` whenever the robot lags more than `10 cm` behind the plan (while the turn clock `tau_rot` runs independently), preventing wind-up and overshoot after a gravity pulse. See [Module 3.3](../part-03-control-systems/module-3.3.md) and [Module 3.9](../part-03-control-systems/module-3.9.md).

**Principal Axes**
: Body axes along which the inertia tensor is diagonal (zero off-diagonal products of inertia). A pure torque about one principal axis initially accelerates rotation solely about that axis (gyroscopic coupling still arises when spinning on multiple axes simultaneously). See [Module 2.1](../part-02-robot-physics/module-2.1.md).

## Q

**Quaternion (`[x, y, z, w]`)**
: Four-number unit-norm representation of 3D orientation without gimbal lock. ROS/API order is **vector-first `[x, y, z, w]`** (Eigen constructor uses `(w, x, y, z)`). Angle between attitudes `a` and `b` is $2 \arccos(|a \cdot b|)$. See [Module 2.4](../part-02-robot-physics/module-2.4.md).

## R

**Real-Time Factor (RTF)**
: Ratio of simulated seconds to wall-clock seconds. Local Docker runs around `0.5×` on Apple Silicon; the JAXA web simulator runs around `0.36×`. Scores use sim time, though the web hold window behaves like wall-clock time (`22–27` samples). See [Module 5.1](../part-05-simulation/module-5.1.md).

**Return-Speed Braking Curve (`v2.2`)**
: Dynamic cap on correction speed when displaced from the plan: $v_{\text{ret}} = \min(0.20,\; \sqrt{2a(d - 0.03)})$ with `a = 40 %` of directional push (`RET_ETA = 0.4`, floor `VC_MAX = 0.06 m/s`). Replaces the slow constant `6 cm/s` creep after a pulse. See [Module 3.6](../part-03-control-systems/module-3.6.md).

**Roll Angle (Twist about Line of Sight)**
: Difference between the robot's and target's twist angle around the vector from robot centre to AR marker, wrapped to `±180°`. Computed from the swing-twist decomposition: $2\operatorname{atan2}(q_{xyz}\cdot\hat{a},\, w)$. See [Module 1.5](../part-01-foundations/module-1.5.md) and [Module 2.4](../part-02-robot-physics/module-2.4.md).

## S

**SafeArea**
: Valid bounding box inside Kibo where checkpoints are generated: `min [0.2, −0.8, 0.0]`, `max [7.0, 0.85, 1.68] m`. See [Module 1.5](../part-01-foundations/module-1.5.md).

**Score Formula**
: Formula decoded within `0.1 pt` from `W3` (`v1.6`) dashboard Final Scores:

  $$S = (10\,N_{\text{Lv3}} + 30\,G)\left(1 + \frac{300 - T}{300}\right)$$

  where $N_{\text{Lv3}}$ counts Lv3 checkpoints (goal marker 12 included), $G \in \{0, 1\}$ is the completion gate, and $T$ is judge time from Mission Start (`s`). Lv2/Lv1 point values were not observed on the dashboard. See [Module 1.1](../part-01-foundations/module-1.1.md).

**Settle Gate (`SLOW_MPS`, `SLOW_RADPS`, `STILL_S`)**
: Criteria required before submitting a checkpoint report: position error `< 0.05 m`, angle error `< 6°`, linear speed `< 0.01 m/s`, **and** turn rate `< 0.02 rad/s` (added in `v2.5`) held continuously for `0.3 s`. See [Module 3.7](../part-03-control-systems/module-3.7.md) and [Module 3.8](../part-03-control-systems/module-3.8.md).

**SLERP**
: Spherical Linear Interpolation between two unit quaternions along the shortest great-circle arc at constant angular speed. Used for smooth rotational references and early-stop edge targeting (`v1.7`). See [Module 2.4](../part-02-robot-physics/module-2.4.md) and [Module 6.1](../part-06-optimization/module-6.1.md).

**Station Contact Mesh (`jpm.dae`)**
: JAXA's Kibo JPM collision mesh scaled by `1.0858`. Used in `sim/station.py` (precomputed distance grid `jpm_distance_grid.npz`) to model inelastic sphere–wall collisions with friction `0.5` — reproducing the `W10` deck-contact spin. See [Module 5.3](../part-05-simulation/module-5.3.md).

## W

**Weakest-Link Grading**
: Rule stating that a checkpoint's grade is `min(position_level, centering_level, roll_level)`. Two Lv3 scores and one Lv2 score still earn **Lv2**. See [Module 1.2](../part-01-foundations/module-1.2.md).

**Wrench**
: Combined 6-element vector `[Fx, Fy, Fz, τx, τy, τz]` containing linear force (`N`) and rotational torque (`N·m`) expressed in the `body` frame. Published on `/ctl/wrench` as `geometry_msgs/WrenchStamped`. See [Module 2.6](../part-02-robot-physics/module-2.6.md) and [Module 3.5](../part-03-control-systems/module-3.5.md).

## Z

**Zero-Order Hold (ZOH)**
: Holding the most recently commanded wrench constant until the next message arrives. JAXA's fan plugin holds the last duty command automatically, so a missed cycle repeats the previous force. See [Module 2.8](../part-02-robot-physics/module-2.8.md) and [Module 3.4](../part-03-control-systems/module-3.4.md).
