# Notebook reproduction

The original validated V2.6 and standalone V2.7 Jupyter notebooks are included in the **complete companion replication ZIP** distributed with the associated whitepaper. They are not yet checked into this GitHub subdirectory. Do not expect to run the experiment by cloning this repository alone.

## Inputs
- `duckxterous_60min.mp4`
- `duckxterous_60min.dataset.csv`
- `duckxterous_60min.per_duck.csv`

The standalone V2.7 notebook contains all imports, preprocessing, CNN definitions, E0/E1/E2 training, E3 causal Kalman and output export. Place inputs in the configured notebook directory, restart the kernel, then run all cells. Results go to `duckxterous_v27_comparison_results/` so the V2.6 baseline outputs are not overwritten.

**Paper source:** [Visual Duckxterous whitepaper](../paper/Visual_Duckxterous_Sim2Real_V01.tex).

**Data note:** A video drawn with a visual line to a duck is not 3D metric ground truth. Keep training-only cleaning isolated from the evaluation blocks.
