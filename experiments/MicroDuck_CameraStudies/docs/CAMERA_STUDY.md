# Camera Studies for Five MicroDucks Pursuing a Gift

**A technical supplement to the English LaTeX whitepaper** · Luis Alberto Muñoz Ubando · Tecnológico de Monterrey · December 2026

[![Illustrated video collection](../assets/video_gallery.svg)](https://drive.google.com/drive/folders/1vItCwNwQrWJErTHErpY-I3OBZI5-j7l3?usp=sharing)

**[View the nine experimental videos on Google Drive](https://drive.google.com/drive/folders/1vItCwNwQrWJErTHErpY-I3OBZI5-j7l3?usp=sharing).** This SVG is an illustration of the studies; the downloadable LaTeX/PDF uses the *actual supplied screenshot* on the first page.

## 1. Objective and simulation boundary

The experiments adapt how the **same class of five-duck physical simulation** is observed, without deliberately changing motor dynamics or retraining the original `velstand.onnx` policy. The baseline is `render_five_ducks_v26.py` running in an upstream MJLab/MuJoCo Warp environment with a shared gift and independently actuated MicroDucks. The camera wrappers are scripts, not replacements for the baseline. Their filename suffixes represent five archival stages of camera development.

```mermaid
flowchart TD
  M[Mac / SSH / SCP] --> S[NVIDIA DGX Spark GB10]
  S --> B[Baseline five-duck V2.6 simulation]
  B --> P[VelStand ONNX policy + BAM motors + MuJoCo Warp]
  P --> W[Shared state: five ducks and a gift]
  W --> C[Camera wrapper intercepts render call]
  C --> R[Active MJLab offscreen camera]
  R --> V[EGL frame rendering / MP4]
  V --> G[Videos on Google Drive]
```

## 2. Exact archival history

| Revision | Filename | Principal change | Final camera range | View |
|---|---|---|---:|---|
| 0 | [make_camera_video.py](../versions/make_camera_video.py) | First camera prototype; duration hard-coded to 20 s; changes `env.cfg.viewer`. | 0.21 m | Oblique |
| 1 | [make_camera_video-2.py](../versions/make_camera_video-2.py) | Adds `argparse` controls for `--seconds` and `--device`. | 0.21 m | Oblique |
| 2 | [make_camera_video-3.py](../versions/make_camera_video-3.py) | Correctly updates **active offscreen renderer camera** `_offline_renderer._cfg` and `_cam`, prints `[cam]` logs. | 0.21 m | Oblique |
| 3 | [make_camera_video-4.py](../versions/make_camera_video-4.py) | Triples final camera distance to leave more visible context. | 0.63 m | Oblique |
| 4 | [make_camera_video-5.py](../versions/make_camera_video-5.py) | Colors all five robot identities and sets a tracking overhead view with fixed azimuth. | 0.63 m | Overhead −90° |

Five genuine uploaded scripts are archived *as-is*. All passed syntax parsing. No current-user GB10 execution was performed during preparation of this publication.

## 3. Why the first camera failed to follow the gift

The initial prototype updated `env.cfg.viewer`, but MJLab's **offline renderer** maintains a separate `_cfg` and `_cam`. Mutating only the manager's original viewer configuration can have no visible effect. The later wrappers set the active camera state before calling the stored original `ManagerBasedRlEnv.render`.

```python
off = env._offline_renderer
off._cfg.lookat = (gift_x, gift_y, 0.035)
off._cfg.distance = distance
off._cfg.azimuth = azimuth
off._cfg.elevation = elevation
off._cam.lookat[:] = (gift_x, gift_y, 0.035)
off._cam.distance = distance
off._cam.azimuth = azimuth
off._cam.elevation = elevation
```

**Caution:** These are *private* members, and the implementation is tied to the observed MJLab version. Any upgrade can invalidate this integration; check camera logs and film frames, not merely the absence of Python exceptions.

## 4. Camera mathematics

The gift is a 7 cm cube. Camera look-at height is set to 3.5 cm. The zoom moves from 2.5 m to the selected final distance in the interval 10–15 seconds.

`u(t) = clip((t-10)/(15-10), 0, 1)`

`d(t) = (1-u(t))*2.5 + u(t)*d_final`

Earlier variants choose `d_final = 3*0.07 = 0.21 m`, whereas revised and overhead variants choose `d_final = 9*0.07 = 0.63 m`. A 25-frame recent-position window estimates horizontal gift motion. When it is nonzero, oblique camera azimuth follows `atan2(dy, dx) + π`. The overhead version uses fixed azimuth 90° and elevation −90° to maintain a stable presentation from above.

```mermaid
flowchart LR
  A[Read gift XYZ] --> B{Camera variant?}
  B -->|Oblique| C[Estimate heading from last 25 frames]
  B -->|Overhead| D[Set azimuth 90°, elevation -90°]
  C --> E[Look at gift + interpolate distance]
  D --> E
  E --> F[Update active camera config and free camera]
  F --> G[Render and encode MP4]
```

## 5. Five-color variant

The last supplied script assigns: blue to `robot`, green to `duck_2`, orange to `duck_3`, cyan to `duck_4`, purple to `duck_5`. It finds body descendants of each root body and changes rendering-model `geom_rgba` and `geom_matid`. **No mass, contact, joint, reward, or policy weights are changed.** This supports visual attribution but does not demonstrate behavioral negotiation or cooperation.

## 6. Reproduction commands

In the **Mac terminal**:

```bash
scp make_camera_video-5.py alberto@100.105.37.70:/home/alberto/robotics/microduck_rl/scripts/make_camera_video.py
ssh alberto@100.105.37.70
```

In the **Spark terminal**:

```bash
cd ~/robotics/microduck_rl
ls scripts/render_five_ducks_v26.py ~/robotics/microduck_policies/velstand.onnx
python3 -m py_compile scripts/make_camera_video.py
MUJOCO_GL=egl uv run --frozen python scripts/make_camera_video.py --seconds 50 --device cuda:0
ffprobe -v error -show_entries format=duration -of default=nw=1 ~/Descargas/santa_factory_output/V26cam/MicroDuck_CamaraCaja.mp4
```

Back in the **Mac terminal** (after exiting SSH, or use a separate terminal):

```bash
scp alberto@100.105.37.70:/home/alberto/Descargas/santa_factory_output/V26cam/MicroDuck_CamaraCaja.mp4 ~/Downloads/
open ~/Downloads/MicroDuck_CamaraCaja.mp4
```

Preserve each MP4 before the next run: all five archival wrappers use the same fixed output filename.

## 7. Nine video titles captured in the user's screenshots

`MicroDuck_CamaraPresentConflict.mp4`, `MicroDuck_CamaraTourningAndTgetdown.mp4`, `5MicroDucksColoured.mp4`, `MicroDuckMessi.mp4`, `MicroDuck_GiftDeliver.mp4`, `MicroDuck_PushingGift_V2.mp4`, `MicroDuck_PushingGift.mp4`, `MicroDuck_Christmas.mp4`, `MicroDuck_E01.mp4`.

The videos are [linked here](https://drive.google.com/drive/folders/1vItCwNwQrWJErTHErpY-I3OBZI5-j7l3?usp=sharing). These titles document the collection, not verified collision outcomes, task rewards, or winning robot identities.

## 8. Controlled extensions for future papers

| Topic | Change | Measurements |
|---|---|---|
| Smooth cinematic follow | Low-pass filter on camera look-at and heading | Camera jerk, visibility |
| Dynamic field of view | Zoom out with dense robot clusters | Occlusion rate, gift image area |
| Cinematic director | Switch cameras on detected event | Event coverage, video clarity |
| Visual agent identification | Persistent IDs, trajectories and colored bodies | Human annotation accuracy |
| Cooperative pushing | Assign roles and target pushing directions | Gift net displacement, energy, contacts |
| Competition and negotiation | Shared task protocol and explicit rewards | Goal completion, agreements |
| OpenUSD/RTX rendering | Replay time-stamped robot and gift transforms | Visual fidelity and synchronization |

Camera variations and new **multi-agent control policies** are different scientific interventions. The former affect the visual output, while the latter can change physical trajectories. Avoid attributing improvements in physical behavior to camera motion.

## 9. Licensing and provenance

MicroDuck policy and base robot code are upstream Pollen Robotics materials: [MicroDuck RL](https://github.com/pollen-robotics/microduck_rl), [MicroDuck policies](https://huggingface.co/pollen-robotics/microduck-policies). Preserve their licenses and document exact upstream commits. Original MP4s are linked from the author's Google Drive instead of duplicated in GitHub.

**Publication status:** five source variants plus README, linked SVG gallery and technical documentation are publicly archived; end-to-end replay on a fresh GB10 and quantitative comparison are future acceptance tasks.
