# Kibo-RPC 7th Engineering Handbook

Technical documentation for the Int-Ball2 autonomous flight stack, physics model,
control systems, mission planning, simulation tooling, and optimization results.

Built from the team's v2.6 competition submission (`frozen/krpc_v2.6_SUBMIT.zip`,
9 Python 3.6 files in `users/catkin_ws/src/krpc_user/scripts/`), the JAXA
simulator v1.2 source, local Docker Gazebo runs, and probed web-simulator
rosbags.

## Handbook Map

| Part | Section | Modules | Focus |
| --- | --- | --- | --- |
| 1 | [Part 1 — Foundations](part-01-foundations/index.md) | 7 (`1.1–1.7`) | Scoring rules, repository layout, ROS interfaces, checkpoint grading, mirror-judge hold, and startup race protection |
| 2 | [Part 2 — Robot Physics](part-02-robot-physics/index.md) | 9 (`2.1–2.9`) | Int-Ball2 hardware, coordinate frames, vectors, quaternions, aiming, rigid-body dynamics, fan allocation, JAXA's pipeline, and delayed navigation |
| 3 | [Part 3 — Control Systems](part-03-control-systems/index.md) | 9 (`3.1–3.9`) | Direct `/ctl/wrench` control, feedback tracking, `Leg` trajectories, delay prediction, braking curves, handover, mission architecture, and web robustness |
| 4 | [Part 4 — Mission Planning](part-04-mission-planning/index.md) | 4 (`4.1–4.4`) | Bang-coast-bang motion models, Held–Karp TSP routing, budgeted orienteering with go-home checks, and score-optimal planning (`plan_route_score`) |
| 5 | [Part 5 — Simulation](part-05-simulation/index.md) | 4 (`5.1–5.4`) | Web-only disturbances, the `ib2sim.py` 6-DOF physics twin, JPM station contact mesh physics, and offline forensic tools |
| 6 | [Part 6 — Optimization](part-06-optimization/index.md) | 3 (`6.1–6.3`) | Lv3 edge targeting, fan-aware caps/sampling/scaling, and co-balanced legs (`v2.4`) |

## Quick Start Reading Paths

- **Full course (recommended for new members):** read Parts 1 → 6 in order (`36` modules). Each module builds on the physics and software contracts before it.
- **Flight-controller deep dive:** start with [Module 2.1](part-02-robot-physics/module-2.1.md) and [Module 2.7](part-02-robot-physics/module-2.7.md), then read [Part 3](part-03-control-systems/index.md) and [Modules 6.2–6.3](part-06-optimization/module-6.2.md).
- **Competition rules & scoring first:** read [Modules 1.1–1.2](part-01-foundations/module-1.1.md) and [Modules 1.5–1.7](part-01-foundations/module-1.5.md), then [Part 4](part-04-mission-planning/index.md).
- **Competition forensics & empirical evidence:** jump directly to [Case Studies](case-studies/index.md), [Experiments](experiments/index.md), [Glossary](glossary/index.md), and [References](references/index.md).

## v2.6 Submission Snapshot

The locked handbook flight stack is **v2.6** (`krpc_user/scripts/`, Python 3.6.9 for ROS Melodic). Post-v2.6 R&D runs (`v3.0-dev` fly-through and `v5.0–v5.1` MPC) are tracked separately in [Experiments](experiments/index.md).

| Metric | Value | Source |
| --- | --- | --- |
| Consecutive perfect web sweeps (`v2.3–v2.6`) | `12 / 12` (all Lv3 + goal) | Web simulator `W9–W12` |
| `v2.6` web sweep (`W12`) | Normal `162.0`, Hard `173.0`, Very hard `188.1` (avg **`174.4 pt`**) | `W12` judge `duration_sec` + decoded formula |
| Realistic offline benchmark (`v2.6`, 200 pulsed runs) | `165.0 pt` mean, `199 / 200` perfect, `0` hand-backs (`172.9 pt` calm) | `ib2sim.py` + recorded 3-axis web gravity + JPM contact |
| Key score formula (decoded from `W3` dashboards) | `Score = (10 × N_Lv3 + 30 × G) × (1 + (300 − T) / 300)` | Within `0.1 pt` of dashboard Final Scores |
| Stress audit coverage (`v2.6`) | Judge `×2` slower, nav delay `0.2 s`, mass `±10 %`, pulses `×1.3`, late judge start | `dry_run.py` stress suite |

```{toctree}
:maxdepth: 2
:caption: Core Handbook

part-01-foundations/index
part-02-robot-physics/index
part-03-control-systems/index
part-04-mission-planning/index
part-05-simulation/index
part-06-optimization/index
```

```{toctree}
:maxdepth: 2
:caption: Empirical & Reference

case-studies/index
experiments/index
glossary/index
references/index
```
