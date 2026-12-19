# MuJoCo acquisition prerequisites

This project uses the upstream Pollen Robotics [microduck_rl](https://github.com/pollen-robotics/microduck_rl) environment and pretrained VelStand ONNX. The V2.6 acquisition adapter was developed as a separate patch, distributed with the companion replication ZIP (rather than committed here), containing:

- `make_balloon_rally.py`: simulation and synchronized 10 Hz capture
- `rally_contact_metrics.py`: five closest-surface estimates, geometry quality and contact adapter
- `rally_logic.py` and `balloon_events.py`: coordination and balloon behavior
- `run_dataset_60min.sh`: full 3,600-second run and configurable 10-second pilot
- `check_dataset.py`: MP4 and CSV validation

These files must be placed in the working microduck_rl installation with the correct relative paths (generally Python scripts under `scripts/`, launch/verifier scripts in project root). The pilot should report **100/100/500** counts at 10 FPS; full dataset **36,000/36,000/180,000** if completed.

The complete 60-minute simulation is not a free-running real-physics benchmark: reduced gravity, horizontal drag and assisted floor bounce may affect motion. Solver contact records and proxy-geometry surface gaps are different annotations. See [replication protocol](../protocol/REPLICATION.md).
