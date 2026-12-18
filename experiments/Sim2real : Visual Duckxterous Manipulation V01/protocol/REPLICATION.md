# Replication protocol — Visual Duckxterous Manipulation V01

## System
- NVIDIA DGX Spark GB10 with Python/uv/PyTorch/CUDA, MuJoCo Warp and EGL rendering.
- Upstream `microduck_rl` and pretrained MicroDuck VelStand ONNX locomotion controller.
- V2.6 patched generator: `make_balloon_rally.py`, `rally_contact_metrics.py`, `rally_logic.py`, `balloon_events.py`, `run_dataset_60min.sh`, `check_dataset.py`. These are companion files from the separately versioned experiment; **do not assume they are bundled here**.
- 200 Hz physics, 50 Hz control, 10 Hz RGB/labels.
- 3,600 simulated seconds, five robots, one balloon; physics settings may include gravity scale 0.065, drag, floor-assist, scripted coordination.

## First — collect a pilot
```bash
cd ~/robotics/microduck_rl
find . -name 'run_dataset_60min.sh' -o -name 'check_dataset.py'
# Adapt scripts/ prefix if files are in repository root:
DUCKX_SECONDS=10 DUCKX_BASENAME=duckxterous_pilot bash scripts/run_dataset_60min.sh
uv run --frozen --with opencv-python-headless python scripts/check_dataset.py \
  ~/Descargas/santa_factory_output/BalloonRally/DatasetV26/duckxterous_pilot.mp4
```
Expected successful pilot: **PASS, 100 frames at 10 fps, 100 global rows, 500 per-duck rows**; timestamps near 0.02–9.92 s. Verify MP4 is finalized (no `moov atom not found`).

## Full dataset
```bash
cd ~/robotics/microduck_rl
bash scripts/run_dataset_60min.sh 2>&1 | tee \
 ~/Descargas/santa_factory_output/BalloonRally/DatasetV26/run_60min.log
uv run --frozen --with opencv-python-headless python scripts/check_dataset.py \
 ~/Descargas/santa_factory_output/BalloonRally/DatasetV26/duckxterous_60min.mp4
```
If your installation has the launch script in project root, remove `scripts/` from its name. Do not launch two copies or copy a still-open MP4.

## Train from clean Jupyter kernel
Place the standalone V2.7 notebook beside `duckxterous_60min.mp4`, `duckxterous_60min.dataset.csv`, and `duckxterous_60min.per_duck.csv`. The notebook uses the local working directory: inspect its configuration cell before running. Run all cells after restarting the kernel. It produces a separate directory `duckxterous_v27_comparison_results` containing checkpoints, per-epoch metrics, Hampel audit, Kalman diagnostic and comparison video.

### Invariants
1. MP4 frame ID maps to one global row and **five** per-duck rows; check monotonic timestamps.
2. Preserve original unmodified CSV. Any corrected labels are **training only**.
3. Keep original validation and test ground truth unchanged and use chronological blocks in V2.7.
4. Select best epoch and Kalman parameters using validation; do not tune on final test.
5. Record the exact NMAE denominator and stratified errors: zero, 0–5 cm and >5 cm.
6. Distinguish physical contact telemetry from distance-threshold pseudo-contacts.
7. Record approximate collider geometry labels and `physical_contact_label_valid`; unknown is not no-contact.
8. Report absolute MAE cm, NMAE %, calibration/coverage, contact metrics and time-to-event delay.
9. Re-run with independent scene seeds and camera views before sim-to-real claims.
10. Archive SHA-256 hashes of files, policy, code, model checkpoints and dataset.

## Required provenance manifest
Record repository commit, upstream code commit, generator version, Python and CUDA/PyTorch/MuJoCo versions, driver, scene seed, camera intrinsics/extrinsics and rendered FPS, dynamic parameters, contact-label source, codec and row counts, dataset SHA-256 checksums, split indices, training seed, optimizer/epoch/early-stop settings, inference-time allowable inputs, test metrics and error bars over runs.

## Transparency note
The educational working paper includes **preliminary approximate values read off research plots**. These are not substitutes for an exact metrics CSV. V01 is a *simulated* benchmark and does not yet establish real-world manipulation.
