# 🦆🎈 Sim2Real: Visual Duckxterous Manipulation V01

**An open, playful Physical AI / computer-vision challenge**  
**Luis Alberto Muñoz Ubando — Tecnológico de Monterrey | December 2026**

> **Five little robots. One balloon. Can vision learn the geometry of contact?**

## Why this project?
The starting point is intentionally accessible: a red balloon and five simulated MicroDuck robots playing a cooperative balloon rally. The difficult research problem is not drawing a yellow line in a video; it is estimating *physical* object state, three-dimensional separation, impending contact and uncertainty **from camera images alone**.

MuJoCo is the **teacher**. It logs privileged 3D geometry, surface-distance labels, velocities and physical-contact diagnostics during training-data generation. A future model must operate on **video alone** (no simulator states or CSV inputs at inference time). This is an early, fun entry point to Physical AI, video tracking and sim-to-real research—not a claim of successful autonomous dexterous manipulation.

## Open challenge
**Can an RGB-only model predict the balloon's three-dimensional trajectory, its distance to each of five moving robots, and the possibility of physical contact with reliable generalization to new scenes and cameras?**

The initial 10%-NMAE target **has not been achieved**. That negative result is a central part of the educational challenge.

## Experiment evolution
| Stage | Data / method | What we learned |
|---|---|---|
| V1 | 600 s; 600 distance labels (1 Hz); scalar CNN | Some visual correlation, large held-out error |
| V2.6 | 3,600 simulated s; 10 Hz RGB and GT; 5 robot distances | 36,000 image/GT pairs, 180,000 robot-specific rows; temporal overfit persisted |
| V2.7 E0 | Baseline CNN on same V2.6 video | Approximate validation best ~3.2 cm MAE in screenshots |
| V2.7 E1 | AdamW + dropout + augmentation + early stopping | Tested settings did not improve the visible validation curves |
| V2.7 E2 | E1 + conservatively audited training labels | Near-identical cleaned/raw label trace; little visible gain |
| V2.7 E3 | E2 prediction + causal Kalman filter | Often overlapped the raw prediction; systematic biases remain |
| V3 (proposed) | Segmentation, 3D tracking, impact-aware temporal fusion | **Not yet validated** |

Values above are approximate readings from research screenshots, **not** final archived metrics. Validate against CSV before formal citation.

## The main research idea

```mermaid
flowchart LR
  S[MuJoCo / Warp: five MicroDucks and balloon] --> R[RGB video 10 FPS]
  S --> G[Privileged geometry and contact ground truth]
  R --> N[Visual CNN / future temporal tracker]
  G --> L[Supervised training and audit]
  N --> L
  N --> O[Five distances + contact risk + future tracking]
  O --> T[Proposed safe real-camera tests]
```

**The key rule:** privileged simulation ground truth is **training supervision**, never an inference-time feature.

## Start here
- [LaTeX technical manuscript](paper/Visual_Duckxterous_Sim2Real_V01.tex) — hypotheses, formal task, diagrams, Kalman, loss functions, evidence and replicability.
- [Replication protocol](protocol/REPLICATION.md) — hardware, data contract, checks, commands and caveats.
- [Dataset V2.6 provenance](protocol/DATASET_V26_ORIGINAL_README.md) — data-generation adapter notes.
- [Previous experiment](../Duckxterous_Manipulation/README.md) — cooperative balloon rally and dynamics.
- [MicroDuck upstream](https://github.com/pollen-robotics/microduck) and [microduck_rl upstream](https://github.com/pollen-robotics/microduck_rl).

## How to clone
```bash
git clone https://github.com/LuisAlbertoMunozUbando/RobotsPlaying.git
cd RobotsPlaying
# See experiments/Sim2real : Visual Duckxterous Manipulation V01/
```

**GitHub path note:** this exact user-requested directory name includes spaces and a colon, so it is not portable to native Windows filenames. On Linux/macOS it works normally; Windows users may use WSL.

## Dataset contract
The 60-minute experiment is expected to write, *when completed and verified*:

```text
duckxterous_60min.mp4                # 36,000 frames at 10 FPS
duckxterous_60min.dataset.csv        # 36,000 rows: one GT/frame
duckxterous_60min.per_duck.csv       # 180,000 rows: 5 distances/frame
duckxterous_60min.proximity.csv
duckxterous_60min.contacts.jsonl
duckxterous_60min.contacts.summary.json
duckxterous_60min.json
duckxterous_60min.npz
```
The video, CSV data, proprietary/non-redistributable policy weights, and GB10-specific original simulator patch are not assumed to be distributable from this folder. A cloned directory alone is **not sufficient** to reproduce numerical model results until the versioned dataset and upstream runner are supplied. See [replication protocol](protocol/REPLICATION.md).

## Scientific integrity
- A **2D image connector line** is not a 3D metric distance.
- Collision-proxy surface distances can be approximate, especially for mesh-like geometry.
- Floor bounce may be assisted and gravity reduced; avoid presenting the rally as a physical-system validation.
- A 70/15/15 chronological split measures temporal holdout, not transfer to independent scenes or real hardware.
- NMAE can be misleading when many target distances are zero; always report centimetre MAE, contact F1, latency and the normalization denominator.
- No successful real robot sim-to-real deployment is claimed.

## Participate
Fork or clone the repository, reproduce the baseline, and propose the next ablation: color/shape tracking, multi-object association, calibrated geometry, Bayesian state estimation, auxiliary contact supervision, temporal CNNs or multi-view sensing. Report *failed experiments too*. The point is to turn a playful scene into a rigorous Physical AI teaching and research benchmark.

**Challenge:** *Clone the robots. Track the balloon. Challenge the physics.* 🎈🦆
