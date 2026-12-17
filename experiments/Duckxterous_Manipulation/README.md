# 🦆🎈 Duckxterous Manipulation

### MicroDuck Balloon Rally V2.4 — Five robots, one balloon, cooperative recovery

**Research experiment · December 2026 · Luis Alberto Muñoz Ubando · Tecnológico de Monterrey**

> **What if five tiny robots tried to keep a floating balloon in play?**

Duckxterous Manipulation is a playful Physical AI research prototype in which five simulated **MicroDucks** surround a balloon, attempt to intercept it, and reorganize when the balloon leaves their original circle. The experiment combines a pretrained locomotion policy, a scripted multi-robot coordinator, MuJoCo/MJLab physics, and a lightweight phenomenological balloon model.

**Latest documented release:** **V2.4 — Slow Balloon & Out-of-Ring Recovery**

## Highlights

- 🦆 **Five MicroDucks:** independent locomotion using Pollen Robotics' **VelStand ONNX** baseline. The policy weights are not modified.
- 🎈 **Balloon-like motion:** reduced effective vertical acceleration and gradual horizontal/vertical drag; a configurable horizontal speed limit.
- 🥅 **Circle-based recovery:** once the balloon crosses the original formation radius, the coordinator assigns an interceptor to approach from *outside*, facing back toward the center.
- 💫 **Gentle floor rebounds:** vertical floor-bounce assistance can operate separately from head-contact assistance; orientation and horizontal momentum are preserved rather than reset.
- 🎲 **Contact variability:** an optional stochastic assisted-header model represents variable energy loss and small angular changes. It is **not** a deformable-body solver.
- 🎥 **EGL offscreen rendering:** reproducible MP4 visualizations on DGX Spark GB10.

## System architecture

```mermaid
flowchart TD
  P[VelStand ONNX policy] --> L[Five MicroDuck locomotion controllers]
  M[MuJoCo / MJLab / Warp] --> O[Measured robot and balloon states]
  O --> C[Scripted multi-robot coordinator]
  C --> T[Interceptor and reserve-ring targets]
  T --> L
  L --> M
  O --> D[Balloon drift and bounded horizontal speed]
  D --> M
  O --> R[Out-of-ring recovery]
  R --> C
  M --> V[EGL MP4 and diagnostic events]
```

## Operational modes and claims

| Setting | Meaning |
|---|---|
| `--mode physical` | Disables **assisted headers**. Any head-ball interaction should arise from physical collision, if the scene's collision geometries support it. |
| `--mode assisted` | Enables a proximity-triggered, explicitly nonphysical header impulse. |
| `--floor-assist on` | Independent **floor-only** vertical rebound assistance; this can be used with `--mode physical`. |
| `--round-reset-s 99999` | Avoids the scripted floor-time round reset during typical 60 s runs. |
| `--ball-xy-drag 2.0` | Stronger continuous damping in the horizontal plane, including physical mode in V2.4. |
| `--ball-xy-max-speed 0.22` | Bounds the balloon's horizontal speed (m/s). |
| `--recovery-radius 0.56` | The original formation radius (m) used to detect escapes. |
| `--recovery-margin 0.05` | Additional distance (m) before recovery starts. |
| `--recovery-offset 0.10` | Desired stand-off distance outside the balloon for recovery interception. |
| `--floor-center-blend 0.0` | Avoids abrupt direction changes caused by the floor rebound's inward correction. |

**Research integrity:** A successful physical-mode video does **not** establish learned dexterous manipulation, a trained header policy, confirmed MuJoCo head-ball contact, or a measured return rate. Recovery is currently **scripted target selection and locomotion**, not a demonstrated reliable physical header. The floor bounce can still be assisted.

## Reproduce the current experiment

The experiment **runs inside the upstream `microduck_rl` environment**, not from this repository by itself. Install the companion V2.4 Python scripts in the upstream `scripts/` directory and keep the policy file at the path below.

See [the full command](run_v24.sh) or execute:

```bash
cd ~/robotics/microduck_rl
uv run --frozen python scripts/make_balloon_rally.py --help | grep -E 'floor-assist|recovery-radius|ball-xy-max-speed'
uv run --frozen python scripts/make_balloon_rally.py --self-test
bash ~/robotics/RobotsPlaying/experiments/Duckxterous_Manipulation/run_v24.sh
```

The `run_v24.sh` script uses a 60 s physical-header trial with *floor-only* assistance, no scripted resets, slow horizontal drift, and outside-the-ring recovery.

**Companion code provenance:** the V2.4 implementation consists of `make_balloon_rally.py`, `rally_logic.py`, and `balloon_events.py`, developed separately under `~/robotics/microduck_rl/scripts/`. These three Python files are **not yet checked into this GitHub directory**; the command requires them to be installed in the upstream project. The external pretrained ONNX model is not redistributed here.

## Control interpretation

Let `p_b` denote measured balloon position, `c_0` the original ring center, and `r_0` the original radius. A recovery condition is

```text
|| p_b.xy - c_0.xy || > r_0 + recovery_margin
```

During recovery, an interceptor tries to reach a point on the **far side of the balloon**, with a heading toward `c_0`. Changing a target point does not itself impart momentum to the balloon. The horizontal drift model uses damping and a maximum planar speed, rather than teleporting the balloon into the ring.

## Suggested experimental metrics

| Metric | Intended measurement |
|---|---|
| Outside-ring time | Seconds with the balloon beyond the original radius |
| Recovery attempt count | Number of coordinator transitions into recovery mode |
| Physical head contacts | Verified collider-contact pairs and normal relative velocity |
| Center-return success | Fraction of escapes subsequently followed by a physical return |
| Mean horizontal speed | Measured planar balloon speed |
| Unnatural reversal count | Large one-step changes in velocity direction without an impact |

These are **proposed measurements**; no aggregate numerical results are claimed here.

## Version history

| Version | Engineering focus |
|---|---|
| V1.1–V1.7 | Balloon gravity, bouncing, mobile reserve formation, centered passes, aerodynamic effects |
| V1.8–V1.9 | Ball-state auditing, sound events, and more conservative head-contact diagnostics |
| V2.0 | Last-moment interceptor selection and active reception |
| V2.1 | Stochastic assisted-header energy loss and angle variation |
| V2.2 | Floor-bounce assistance independent of header mode |
| V2.3 | Smooth floor rebound preserving horizontal velocity and orientation |
| **V2.4** | **Slow X/Y balloon drift and cooperative out-of-ring recovery** |

## Papers and upstream acknowledgments

A companion technical whitepaper was developed in **Spanish and English** for this experiment; manuscript files should be deposited here with their figures before permanent GitHub links can be provided.

- [Pollen Robotics — MicroDuck](https://github.com/pollen-robotics/microduck)
- [Pollen Robotics — microduck_rl](https://github.com/pollen-robotics/microduck_rl)
- [Pollen Robotics — MicroDuck policy artifacts](https://huggingface.co/pollen-robotics/microduck-policies)
- [NVIDIA Warp](https://github.com/NVIDIA/warp)

This experiment is independently documented within **RobotsPlaying**. It does not claim endorsement by Pollen Robotics or NVIDIA.
