# References

Primary documents, ROS interface contracts, v2.6 source-code map, and
mathematical references behind the Kibo-RPC 7th Engineering Handbook.

---

## 1. Official JAXA Documentation & Key Dates

| Document | Version / Source | Notes |
| --- | --- | --- |
| **Kibo-RPC 7th Guidebook** | v1.0 (JAXA, `2026-07-06`) | Competition overview, eligibility, schedule. *Known quirk:* mentions Python `2.7.17`; use Python `3.6.9` per the Programming Manual and ROS Melodic templates |
| **Kibo-RPC 7th Rulebook** | v1.0 (JAXA, `2026-10-05`) | Mission scenario, scoring rules, 10-run average preliminary evaluation |
| **Programming Manual** | v1.0 (JAXA, `2026-10-05`) | API contract, ROS setup, robustness rules; local workspace copies: `docs/ProgrammingManual.md` (EN) and `docs/ProgrammingManual_ja.md` (JA) |
| **Simulator v1.2 Release** | Branch `sim-v1.2` (`2026-11-22`) | Added `1.0 s` hold judging, real `checkpoint_passed` verdicts, strict all-CPs goal rule, and latched `/ib2_user/start` |

| Key Date | Milestone |
| --- | --- |
| `2027-01-20 12:00 JST` | Official question deadline (`z-krpc7@ml.jaxa.jp`) |
| `2027-01-20 23:59 JST` | Preliminary program submission deadline |
| `2027-01-21 → 2027-02-17` | Preliminary round period (10 auto-runs, average score) |
| Early Mar → mid-Apr `2027` | Finalist program modification window (ISS-final sim mid-Mar) |
| Early May `2027` | ISS Final Round run on real Int-Ball2 |
| June `2027` | Final Round event and results announcement |

---

## 2. Kibo-RPC 7th ROS Interface Quick Reference

Core topics, services, and actions (ROS 1 Melodic, Python `3.6.9` / C++14):

| Name | Kind | Type | Purpose |
| --- | --- | --- | --- |
| `/mission/get_checkpoints` | Service | `krpc_ib2_msgs/CheckPoints.srv` | Returns JSON string of checkpoints, bands, markers, and `goalpoint_id` |
| `/event/mission_start` | Service | `krpc_ib2_msgs/MissionStart.srv` | Signals mission start (starts judge clock on `/gs/data`) |
| `/event/checkpoint_passed` | Action | `krpc_ib2_msgs/CheckpointPassed.action` | Triggers `1.0 s` judge hold; returns real verdict in sim v1.2 |
| `/event/mission_finished` | Service | `krpc_ib2_msgs/MissionFinished.srv` | Completion report at GoalPoint (triggers final `1.0 s` goal hold) |
| `/sensor_fusion/navigation` | Topic | `ib2_msgs/Navigation` | Pose (`iss_body`), `twist.linear` (`iss_body`), `twist.angular` (`body`), `0.1 s` delay |
| `/ctl/command` | Action | `ib2_msgs/CtlCommand.action` | JAXA controller commands (`STAND_BY = 0`, `KEEP_POSE = 10`, `STOP_MOVING = 20`, `MOVE_TO_ABSOLUTE_TARGET = 40`) |
| `/ctl/wrench` | Topic | `geometry_msgs/WrenchStamped` | Direct body-frame force (`N`) and torque (`N·m`) input (`50 Hz` in `v2.6`) |
| `/ctl/status` | Topic | `ib2_msgs/CtlStatus` | Controller state (`10 Hz`) monitored during fan-mode flight |
| `/ib2_user/start` | Topic | `platform_msgs/UserLogic` | Mandatory mission entry point (latched in sim v1.2) |
| `/ib2_user/stop` | Service | `platform_msgs/StopProcessingUserNode` | Mandatory shutdown handler; cancel active goals and return `0` / `255` |
| `/ib2_user/ready` | Param | `bool` | Mandatory `True` flag before `/ib2_user/start` is published |

---

## 3. v2.6 Flight Stack Source Map (`2,168` lines)

All submitted files live under `users/catkin_ws/src/krpc_user/scripts/` and are
validated with `ast.parse(..., feature_version=(3, 6))`:

| File | Lines | Role | Handbook Modules |
| --- | --- | --- | --- |
| `user_template.py` | `664` | ROS node, start/stop handlers, mission flow, go-home rule, recovery budget, v1.x fallback | [Module 1.3](../part-01-foundations/module-1.3.md), [Module 3.8](../part-03-control-systems/module-3.8.md), [Module 6.1](../part-06-optimization/module-6.1.md) |
| `fanmode.py` | `444` | `FanModel`, `FanAbort`, `FanPilot` (`engage`, `visit`, overlap ramp, `brake_to_rest`, `release`) | [Module 3.7](../part-03-control-systems/module-3.7.md), [Module 3.8](../part-03-control-systems/module-3.8.md), [Module 3.9](../part-03-control-systems/module-3.9.md) |
| `fanctl.py` | `353` | Balanced `Leg` trajectory planner, `FanController` (prediction, PD+FF, return curve, load limiter) | [Module 3.3](../part-03-control-systems/module-3.3.md), [Module 3.4](../part-03-control-systems/module-3.4.md), [Module 3.5](../part-03-control-systems/module-3.5.md), [Module 3.6](../part-03-control-systems/module-3.6.md), [Module 6.3](../part-06-optimization/module-6.3.md) |
| `planner.py` | `225` | Held–Karp TSP table, `plan_route_score`, `mission_score`, `MotionModel` | [Module 4.1](../part-04-mission-planning/module-4.1.md), [Module 4.2](../part-04-mission-planning/module-4.2.md), [Module 4.3](../part-04-mission-planning/module-4.3.md), [Module 4.4](../part-04-mission-planning/module-4.4.md) |
| `geometry.py` | `178` | Vector & quaternion helpers (`[x, y, z, w]`), `q_slerp`, `aim_from_here` | [Module 2.3](../part-02-robot-physics/module-2.3.md), [Module 2.4](../part-02-robot-physics/module-2.4.md), [Module 2.5](../part-02-robot-physics/module-2.5.md) |
| `startup_probe.py` | `101` | Logging-only startup timeline diagnostics | [Module 1.7](../part-01-foundations/module-1.7.md) |
| `scorer.py` | `85` | Mirror-judge implementation (distance, centering, roll, level) | [Module 1.5](../part-01-foundations/module-1.5.md), [Module 1.6](../part-01-foundations/module-1.6.md) |
| `fans.py` | `66` | Copy of JAXA's fan allocation, `load`, `saturate`, `wrench_of` | [Module 2.7](../part-02-robot-physics/module-2.7.md), [Module 6.2](../part-06-optimization/module-6.2.md) |
| `judge_link.py` | `52` | Readiness gate confirming judge subscription to `/gs/data` | [Module 1.7](../part-01-foundations/module-1.7.md) |

### Test & Forensic Tooling (`users/catkin_ws/src/krpc_user/`, not submitted)

| Path | Purpose |
| --- | --- |
| `tests/test_offline.py` | Unit tests for judge rules, course generation, and Held–Karp vs. brute force |
| `tests/dry_run.py` | Closed-loop ROS-free runner with `--kpr`, `--weblag`, `--gravity`, `--cheat`, `--jlag`, `--judge-fail` |
| `sim/ib2sim.py` | 6-DOF Int-Ball2 physics twin with fan pipeline, lag, noise, nav delay/bias, and gravity replay |
| `sim/station.py` + `sim/data/jpm_distance_grid.npz` | JPM collision-mesh distance grid and inelastic wall-contact physics |
| `sim/data/web_gravity.json` | `15` recorded 3-axis web gravity time series (`x, y, z` per second) |
| `tools/probe_bag.py`, `tools/summarize_runs.py` | Rosbag extraction (`wrench.csv`, `duty.csv`, `ctl_status.csv`, `/rosout`) and run summaries |

---

## 4. Repository Reports & Mathematical References

- **`KiboRPC 7th — Technical Report v1.0 to v2.6.md`** — End-to-end engineering narrative, version tables, root causes, rejected hypotheses, `v2.6` constants, and open questions for JAXA.
- **`kibo-rpc-experiment-log.md`** — Raw chronological log of local runs (`E1–E7`, `L1`), web sweeps (`W0–W14`), probes, and offline ablations (`S1–S8`, `C1`).
- **`kibo-rpc-7th-reference-notes.md`** — Distilled official rules, marker coordinates (IDs `1–12`), ROS API summary, simulator v1.2 changes, and JAXA fan/controller parameters.
- **`docs/HANDBOOK_RULEBOOK.md`** — Authoring and visual standards governing all 36 modules in this handbook (validated by `docs/tools/check_handbook_rules.py`).
- **Yan-Bin Jia, *Quaternions and Rotations*** (Com S 477/577 lecture notes, Iowa State University, 2013) — Mathematical reference for unit quaternions, rotation composition, and swing-twist decomposition used in [Module 2.4](../part-02-robot-physics/module-2.4.md).
- **JAXA `int-ball2_simulator` (branch `melodic`)** — Reference source for `ctl_only` (`ctl.yaml`), `fsm` (`thrust_allocator.cpp`), `airflow`, `ib2.urdf`, and `jpm.dae`.
