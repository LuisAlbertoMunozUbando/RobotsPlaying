# 🐤 RobotsPlaying | MicroDuck Christmas

**From neural locomotion to physical object manipulation on NVIDIA DGX Spark**

Dr. Luis Alberto Muñoz Ubando · Tecnológico de Monterrey · December 2026

[Technical whitepaper (LaTeX)](docs/MicroDuck_Christmas_Whitepaper.tex) · [Gift renderer](experiments/MicroDuck_V2/render_gift.py)

## New: MicroDuck camera experiments (December 2026)

[![Five-duck visual-experiment gallery](experiments/MicroDuck_CameraStudies/assets/video_gallery.svg)](https://drive.google.com/drive/folders/1vItCwNwQrWJErTHErpY-I3OBZI5-j7l3?usp=sharing)

**[Camera studies: five archived make_camera_video.py versions](experiments/MicroDuck_CameraStudies/README.md)** · **[English technical study](experiments/MicroDuck_CameraStudies/docs/CAMERA_STUDY.md)** · **[Watch original videos on Google Drive](https://drive.google.com/drive/folders/1vItCwNwQrWJErTHErpY-I3OBZI5-j7l3?usp=sharing)**

The new research appendix documents active MJLab camera tracking, 0.21 m versus 0.63 m zoom, overhead visualization, and five distinct robot colors. The illustrations are marked conceptual; the actual video captures are in the linked collection. It does not modify the pretrained VelStand policy.

---

## Results at a glance

| Experiment | Duration | Outcome |
|---|---:|---|
| V1 — VelStand baseline | 21 s | Walking, turning and standing |
| V2 — initial gift trial | 15 s | No appreciable forward motion |
| V2 — revised gift trial | 15 s | Physical pushing reported by experimenter |

All videos use 960 × 720 rendering at 50 FPS. Quantitative displacement and contact-force validation remain pending. No new policy was trained.

## Architecture

```mermaid
flowchart TD
 M[Mac: SSH and video review] <-->|Tailscale / SSH| S[DGX Spark GB10]
 S --> J[Jupyter: setup and analysis]
 S --> U[uv project environment]
 U --> P[VelStand ONNX weights]
 P --> T[OnnxMLP PyTorch replica]
 T --> B[BAM M6 actuators]
 B --> W[MuJoCo Warp physics]
 W -->|Observations| T
 W --> R[EGL offscreen renderer]
 R --> V[MP4 and trajectory]
 S --> I[Isaac Sim Docker: separate USD experiment]
```

The final videos are MuJoCo/MJLab results, not Isaac Sim or Cosmos results. Isaac Sim was explored earlier for USD integration; its locomotion controller was not validated.

## 1. Setup on Spark (Linux ARM64)

Install Git, Python 3.12 and uv following the [official uv instructions](https://docs.astral.sh/uv/getting-started/installation/). Ensure the NVIDIA driver works with `nvidia-smi`. Run the following on Spark, not macOS.

```bash
mkdir -p ~/robotics
cd ~/robotics
git clone https://github.com/LuisAlbertoMunozUbando/RobotsPlaying.git
git clone https://github.com/pollen-robotics/microduck_rl.git
cd microduck_rl
git rev-parse HEAD
uv sync --frozen
uv run --frozen python -c "import torch,mujoco,bam; print(torch.__version__,torch.cuda.is_available(),mujoco.__version__,bam.__file__)"
```

The observed project used MJLab 1.3.0, Warp 1.12.0, Python 3.12, CUDA 12.9 and driver 580.178.04. BAM is distributed as better-actuator-models, imported as bam; upstream specifies branch xl330m288t-mg-rl and dependency overrides. Do not install arbitrary BAM versions into the system Python. Record the upstream commit and lockfile: the exact original commit is not yet archived here.

```bash
mkdir -p ~/robotics/microduck_policies ~/Descargas/santa_factory_output/results
cd ~/robotics/microduck_policies
wget https://huggingface.co/pollen-robotics/microduck-policies/resolve/main/manifest.json
wget https://huggingface.co/pollen-robotics/microduck-policies/resolve/main/velstand.onnx
sha256sum velstand.onnx manifest.json
```

## 2. V1 — reproduce the original locomotion video

```bash
cd ~/robotics/microduck_rl
MUJOCO_GL=egl uv run --frozen scripts/render_policy.py \
  velstand ~/robotics/microduck_policies/velstand.onnx \
  ~/Descargas/santa_factory_output/results/MicroDuck_Christmas.mp4 \
  --device cuda:0
```

The upstream renderer uses a seed-zero flat environment with backlash and the final domain-randomization curriculum. It disables external perturbations and selected termination rules. The scripted commands are 2 s standing, 4 s forward at 0.15 m/s, 3 s turning at +0.8 rad/s, 3 s at -0.8 rad/s, 3 s backward at -0.1 m/s, 4 s head motion and 2 s standing. The camera tracks the trunk and adjusts azimuth relative to the randomized initial heading.

## 3. V2 — reproduce gift pushing

```bash
cd ~/robotics/microduck_rl
cp ~/robotics/RobotsPlaying/experiments/MicroDuck_V2/render_gift.py scripts/
for trial in initial revised; do
  MUJOCO_GL=egl uv run --frozen scripts/render_gift.py \
    ~/robotics/microduck_policies/velstand.onnx \
    ~/Descargas/santa_factory_output/results/gift_${trial}.mp4 \
    --device cuda:0 --trial "$trial"
done
```

The renderer is a reconstruction of the tested script, not a fresh GPU-validated run. It adds an independent MJLab Entity before model compilation, with a free joint, 30 g mass, 7 cm cube, sliding friction parameter 0.3 and noncolliding decorative ribbons. It places the gift ahead of the robot using its initial yaw. After initialization no gift trajectory is commanded.

| Phase | Duration | Initial vx | Revised vx |
|---|---:|---:|---:|
| Stand | 2 s | 0 | 0 |
| Approach | 3 s | 0.10 | 0.20 |
| Push attempt | 8 s | 0.15 | 0.25 |
| Stop | 2 s | 0 | 0 |

Initial distance changes from 0.25 to 0.40 m. These changes were made together, so their individual causal effects are not isolated.

```mermaid
flowchart LR
 A[Stand 2 s] --> B[Approach 3 s] --> C[Push 8 s] --> D[Stop 2 s]
 C --> E[Free rigid body contact]
 E --> F[Record gift position]
```

## 4. Neural and physical control

The policy runs every 20 ms; four physics steps of 5 ms occur per policy step. The upstream OnnxMLP evaluates exported graph operations using PyTorch, including baked-in normalization. It maps legacy 61-input/14-output networks to the current 65-observation/15-action environment with mouth compatibility. Inspect the actual ONNX dimensions rather than assuming the policy version.

```mermaid
flowchart LR
 O[Angular velocity / gravity / joints / previous action / commands] --> N[Neural actor 50 Hz]
 N --> Q[Joint targets]
 Q --> A[BAM actuator dynamics 200 Hz]
 A --> P[Contact and rigid body dynamics]
 P --> O
```

BAM models voltage, torque, friction and mechanical backlash; firmware gain 200 is not a PhysX stiffness. The observed environment uses ten XL330 and five metal-gear XL330-M288-T actuator models. The gift is not part of the actor observation; this is scripted locomotion with physical interaction, not a vision-guided manipulation policy or an autonomous agent.

## 5. Mac: connect and retrieve results

Use your own Spark account and reachable host or Tailscale address.

```bash
ssh USER@SPARK_HOST
# Run Spark commands above, then exit SSH.
exit
scp USER@SPARK_HOST:~/Descargas/santa_factory_output/results/gift_revised.mp4 ~/Downloads/
open ~/Downloads/gift_revised.mp4
```

## 6. Jupyter on Spark: analyze the trajectory

Jupyter is optional for rendering; it is useful for reproducible parameter sweeps, numerical analysis and plots. Run in a kernel with NumPy and Matplotlib.

```python
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
p = Path.home() / "Descargas/santa_factory_output/results/gift_revised.mp4.trajectory.npy"
xyz = np.load(p)
t = np.arange(len(xyz)) * .02
d = np.linalg.norm(xyz[:, :2] - xyz[0, :2], axis=1)
plt.plot(t, d)
plt.xlabel("Time (s)")
plt.ylabel("Planar displacement (m)")
plt.show()
print("Net displacement:", d[-1])
```

The first stored sample follows the first physics step. Displacement alone is not proof of contact; inspect the video and add contact-force logging for quantitative validation.

## 7. Troubleshooting

| Symptom | Resolution |
|---|---|
| externally-managed-environment | Use uv project environment or Python venv, never system pip |
| No module named bam | Run through upstream uv environment |
| No module named pxr | OpenUSD belongs in separate scene-authoring environment |
| Entity has no write_root_pose_to_sim | Use write_root_link_pose_to_sim and write_root_link_velocity_to_sim |
| EGL_NOT_INITIALIZED at shutdown | Verify MP4 exists and decodes; distinguish cleanup from render failure |
| GB10 SM 12.1 warning | Record version; observed run completed despite warning |
| Robot stalls | Compare baseline and both gift trials; inspect commands and contact |

## 8. Provenance and limitations

Upstream: [MicroDuck](https://github.com/pollen-robotics/microduck), [MicroDuck RL](https://github.com/pollen-robotics/microduck_rl), [BAM](https://github.com/Rhoban/bam), [official policies](https://huggingface.co/pollen-robotics/microduck-policies). Respect upstream code and model licenses. The original videos and frame images are not yet hosted in this repository. The LaTeX source references those images; they must be added before compiling. No claim of completed Isaac Sim transfer, new training, or integrated agentic control is made.
