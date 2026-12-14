# MicroDuck Camera Studies | Five Robots, One Gift

**Luis Alberto Muñoz Ubando — Tecnológico de Monterrey (December 2026)**

[![MicroDuck experiments gallery](assets/video_gallery.svg)](https://drive.google.com/drive/folders/1vItCwNwQrWJErTHErpY-I3OBZI5-j7l3?usp=sharing)

**[Watch the original videos on Google Drive](https://drive.google.com/drive/folders/1vItCwNwQrWJErTHErpY-I3OBZI5-j7l3?usp=sharing)** · [Read the technical study](docs/CAMERA_STUDY.md) · [Browse archived Python versions](versions/)

The image above is an **illustrative overview** of the supplied video collection, not an actual composite of extracted frames. The complete downloadable whitepaper (PDF and LaTeX) embeds the **real screenshot** of the nine video tiles on page 1.

## Why this research matters

Five physically interacting MicroDucks pursue a gift in a shared MuJoCo Warp / MJLab simulation running on NVIDIA DGX Spark GB10. Their VelStand neural locomotion policy and BAM actuator model remain unchanged while these experiments modify **only the presentation layer**: dynamic camera, tracking, zoom, overhead views and distinct colors. See the [technical study](docs/CAMERA_STUDY.md) for physics/visualization separation, camera mathematics, provenance, and future agent-coordination research.

## Source version history

| Historical original file | Behavior | Final distance | Status |
|---|---|---:|---|
| [make_camera_video.py](versions/make_camera_video.py) | First gift-following prototype, fixed 20-second duration | 0.21 m | Changes only env.cfg.viewer; not confirmed to drive active renderer |
| [make_camera_video-2.py](versions/make_camera_video-2.py) | Adds --seconds and --device command-line arguments | 0.21 m | Same camera-target limitation |
| [make_camera_video-3.py](versions/make_camera_video-3.py) | Corrects offscreen camera: modifies _offline_renderer._cfg and _cam, logs [cam] | 0.21 m | Direct camera control |
| [make_camera_video-4.py](versions/make_camera_video-4.py) | Triples final viewing distance while retaining motion-oriented azimuth | 0.63 m | Oblique follow |
| [make_camera_video-5.py](versions/make_camera_video-5.py) | Assigns blue/green/orange/cyan/purple duck identities and uses top-down follow | 0.63 m | Overhead, -90 degree elevation |

All five **original files are archived byte-for-byte**, not overwritten or silently renamed. Numeric suffixes are local revision filenames, not simulation version labels.

## Run the overhead five-color variant

**Prerequisites:** existing `~/robotics/microduck_rl/scripts/render_five_ducks_v26.py` and `~/robotics/microduck_policies/velstand.onnx` on the Spark, plus the MJLab project's frozen `uv` environment. These five wrappers do not contain the baseline V2.6 physics simulator.

**Mac terminal:**

```bash
scp make_camera_video-5.py alberto@100.105.37.70:/home/alberto/robotics/microduck_rl/scripts/make_camera_video.py
ssh alberto@100.105.37.70
```

**Spark terminal:**

```bash
cd ~/robotics/microduck_rl
python3 -m py_compile scripts/make_camera_video.py
MUJOCO_GL=egl uv run --frozen python scripts/make_camera_video.py --seconds 50 --device cuda:0
```

**Mac terminal (new tab, or after exit from SSH):**

```bash
scp alberto@100.105.37.70:/home/alberto/Descargas/santa_factory_output/V26cam/MicroDuck_CamaraCaja.mp4 ~/Downloads/
open ~/Downloads/MicroDuck_CamaraCaja.mp4
```

The script always writes `MicroDuck_CamaraCaja.mp4` to the same output path. Rename or archive old files before repeating to avoid overwrites. These wrappers use **private MJLab renderer attributes** and should be revalidated if MJLab is upgraded.

## Experimental videos in the provided screenshots

`MicroDuck_CamaraPresentConflict.mp4`, `MicroDuck_CamaraTourningAndTgetdown.mp4`, `5MicroDucksColoured.mp4`, `MicroDuckMessi.mp4`, `MicroDuck_GiftDeliver.mp4`, `MicroDuck_PushingGift_V2.mp4`, `MicroDuck_PushingGift.mp4`, `MicroDuck_Christmas.mp4`, and `MicroDuck_E01.mp4`.

These are **observed filenames**, not proven outcome labels. Videos are stored in [the author's Drive folder](https://drive.google.com/drive/folders/1vItCwNwQrWJErTHErpY-I3OBZI5-j7l3?usp=sharing).

## Research extensions

- Smooth camera following and event-based cinematic director.
- Explicit task metric for who pushed or delivered the present.
- Identity tracking, collision/contact event overlays.
- Cooperative pushing, competition, role negotiation and coalitions.
- OpenUSD trajectory replay and RTX visualization in Isaac Sim.

**Verification:** Syntax parsing of all five sources passed. No end-to-end fresh GB10 simulation is claimed for this publication. The camera scripts reuse an existing baseline; changing the camera does not train a policy or demonstrate an autonomous agent.
