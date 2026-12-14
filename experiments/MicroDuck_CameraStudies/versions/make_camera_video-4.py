#!/usr/bin/env python3
"""
Genera MicroDuck_CamaraCaja.mp4: repite el experimento V2.6 (cinco MicroDucks
que persiguen el regalo) sin modificar ningún archivo existente.

La cámara empieza con el encuadre original y, entre los segundos 10 y 15, se
acerca a la caja en la dirección de su movimiento hasta quedar a 3 veces su
lado (7 cm x 3 = 0.21 m), mirando hacia la caja.

Ejecutar en la Spark:
  cd ~/robotics/microduck_rl
  cp ~/Descargas/make_camera_video.py scripts/make_camera_video.py   # o desde donde lo copies
  MUJOCO_GL=egl uv run --frozen python scripts/make_camera_video.py
"""
import argparse
import math
import runpy
import sys
from collections import deque
from pathlib import Path

REPO = Path.home() / "robotics/microduck_rl"
ORIGINAL = REPO / "scripts/render_five_ducks_v26.py"     # no se modifica
POLICY = Path.home() / "robotics/microduck_policies/velstand.onnx"
OUT = Path.home() / "Descargas/santa_factory_output/V26cam/MicroDuck_CamaraCaja.mp4"
DEFAULT_SECONDS = 20
DEVICE = "cuda:0"
FPS = 50

SIDE = 0.07                    # lado de la caja (m)
CAM_FINAL = 9 * SIDE           # 0.63 m: triple de la distancia anterior (3 x 0.21 m)
CAM_START = 2.5                # distancia del encuadre original (m)
T_APPROACH = (10.0, 15.0)      # intervalo de acercamiento (s)
ELEVATION = -15.0              # grados; negativo = mirando desde arriba
DIR_WINDOW = 25                # frames (0.5 s) para estimar la dirección de movimiento

from mjlab.envs import manager_based_rl_env as mjenv  # noqa: E402

_orig_render = mjenv.ManagerBasedRlEnv.render
_state = {"frames": 0, "pos": deque(maxlen=DIR_WINDOW), "dir": (1.0, 0.0)}


def _set_camera(env, lookat, distance, azimuth, elevation):
    # El renderer de MJLab (offscreen_renderer.py) guarda la cámara en self._cam y
    # la recalcula desde self._cfg en update(); se escriben ambas para que el cambio
    # llegue a la imagen que se graba.
    off = getattr(env, "_offline_renderer", None)
    if off is None:
        raise RuntimeError("env._offline_renderer no existe; revisar la API de MJLab.")
    cfg = off._cfg
    cfg.lookat = tuple(lookat)
    cfg.distance = distance
    cfg.azimuth = azimuth
    cfg.elevation = elevation
    cam = off._cam
    cam.lookat[:] = lookat
    cam.distance = distance
    cam.azimuth = azimuth
    cam.elevation = elevation
    if abs(cam.distance - distance) > 1e-9:
        raise RuntimeError("La cámara del renderer no aceptó la distancia.")


def _camera_render(self, *args, **kwargs):
    gift = self.scene["gift"]
    gx, gy, _ = gift.data.root_link_pos_w[0].tolist()
    _state["pos"].append((gx, gy))
    if len(_state["pos"]) == DIR_WINDOW:
        x0, y0 = _state["pos"][0]
        dx, dy = gx - x0, gy - y0
        n = math.hypot(dx, dy)
        if n > 1e-4:
            _state["dir"] = (dx / n, dy / n)

    t = _state["frames"] / FPS
    _state["frames"] += 1

    t0, t1 = T_APPROACH
    s = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
    distance = CAM_START + s * (CAM_FINAL - CAM_START)
    dxn, dyn = _state["dir"]
    # La cámara queda delante de la caja, en la dirección del movimiento, y mira hacia atrás.
    azimuth = math.degrees(math.atan2(dyn, dxn) + math.pi)
    _set_camera(self, (gx, gy, 0.035), distance, azimuth, ELEVATION)

    if _state["frames"] % 50 == 1:
        cam = self._offline_renderer._cam
        print(f"[cam] t={t:5.2f}s caja=({gx:+.3f},{gy:+.3f}) "
              f"dist={cam.distance:.3f} az={cam.azimuth:.1f} "
              f"lookat={tuple(round(v, 3) for v in cam.lookat)}", flush=True)

    return _orig_render(self, *args, **kwargs)


mjenv.ManagerBasedRlEnv.render = _camera_render

parser = argparse.ArgumentParser(description="Video V2.6 con cámara que sigue la caja.")
parser.add_argument("--seconds", type=float, default=DEFAULT_SECONDS,
                    help=f"duración del video en segundos (por defecto {DEFAULT_SECONDS})")
parser.add_argument("--device", default=DEVICE, help="dispositivo de cómputo (por defecto cuda:0)")
args = parser.parse_args()

OUT.parent.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "scripts"))
sys.argv = [str(ORIGINAL), str(POLICY), str(OUT),
            "--device", args.device, "--seconds", str(args.seconds)]
print("Generando", OUT)
runpy.run_path(str(ORIGINAL), run_name="__main__")
print("Listo:", OUT)