#!/usr/bin/env python3
"""
Genera MicroDuck_CamaraCaja.mp4: repite el experimento V2.6 (cinco MicroDucks
que persiguen el regalo) sin modificar ningún archivo existente.

- Cada MicroDuck tiene un color distinto (solo cambia el color; la física no).
- La cámara mira desde arriba (cenital) y sigue al regalo en todo momento.
- La distancia empieza en el encuadre original y, entre los segundos 10 y 15,
  se acerca hasta 0.63 m del regalo.

Ejecutar en la Spark:
  cd ~/robotics/microduck_rl
  MUJOCO_GL=egl uv run --frozen python scripts/make_camera_video.py --seconds 50
"""
import argparse
import runpy
import sys
from pathlib import Path

REPO = Path.home() / "robotics/microduck_rl"
ORIGINAL = REPO / "scripts/render_five_ducks_v26.py"     # no se modifica
POLICY = Path.home() / "robotics/microduck_policies/velstand.onnx"
OUT = Path.home() / "Descargas/santa_factory_output/V26cam/MicroDuck_CamaraCaja.mp4"
DEFAULT_SECONDS = 20
DEVICE = "cuda:0"
FPS = 50

SIDE = 0.07                    # lado de la caja (m)
CAM_FINAL = 9 * SIDE           # 0.63 m del regalo (triple de 0.21 m)
CAM_START = 2.5                # distancia del encuadre original (m)
T_APPROACH = (10.0, 15.0)      # intervalo de acercamiento (s)
ELEVATION = -90.0              # cenital: mirando directamente hacia abajo
AZIMUTH = 90.0                 # orientación fija de la imagen

# Orden igual a NAMES del script original: robot, duck_2, duck_3, duck_4, duck_5
DUCK_NAMES = ["robot"] + [f"duck_{i}" for i in range(2, 6)]
DUCK_COLORS = [
    (0.10, 0.45, 0.95, 1.0),   # azul
    (0.10, 0.75, 0.25, 1.0),   # verde
    (1.00, 0.50, 0.05, 1.0),   # naranja
    (0.10, 0.85, 0.90, 1.0),   # cian
    (0.65, 0.20, 0.90, 1.0),   # morado
]

from mjlab.envs import manager_based_rl_env as mjenv  # noqa: E402

_orig_render = mjenv.ManagerBasedRlEnv.render
_state = {"frames": 0, "colored": False}


def _set_camera(env, lookat, distance, azimuth, elevation):
    # El renderer de MJLab guarda la cámara en self._cam y la recalcula desde
    # self._cfg en update(); se escriben ambas para que el cambio llegue a la imagen.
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


def _color_ducks(env):
    import numpy as np

    model = env._offline_renderer._model
    body_parent = model.body_parentid
    for name, rgba in zip(DUCK_NAMES, DUCK_COLORS):
        root = env.scene[name].indexing.root_body_id
        # Cuerpos que descienden de la raíz del robot.
        members = set()
        for b in range(model.nbody):
            j = b
            while j > 0:
                if j == root:
                    members.add(b)
                    break
                j = body_parent[j]
        # Geometrías de esos cuerpos: color propio, sin material que lo sobrescriba.
        n_geoms = 0
        for g in range(model.ngeom):
            if int(model.geom_bodyid[g]) in members:
                model.geom_rgba[g] = np.array(rgba, dtype=np.float32)
                model.geom_matid[g] = -1
                n_geoms += 1
        print(f"[color] {name}: {n_geoms} geometrías en {rgba[:3]}", flush=True)


def _camera_render(self, *args, **kwargs):
    if not _state["colored"]:
        _color_ducks(self)
        _state["colored"] = True

    gift = self.scene["gift"]
    gx, gy, _ = gift.data.root_link_pos_w[0].tolist()

    t = _state["frames"] / FPS
    _state["frames"] += 1

    t0, t1 = T_APPROACH
    s = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
    distance = CAM_START + s * (CAM_FINAL - CAM_START)
    _set_camera(self, (gx, gy, 0.035), distance, AZIMUTH, ELEVATION)

    if _state["frames"] % 50 == 1:
        cam = self._offline_renderer._cam
        print(f"[cam] t={t:5.2f}s caja=({gx:+.3f},{gy:+.3f}) "
              f"dist={cam.distance:.3f} el={cam.elevation:.0f} "
              f"lookat={tuple(round(v, 3) for v in cam.lookat)}", flush=True)

    return _orig_render(self, *args, **kwargs)


mjenv.ManagerBasedRlEnv.render = _camera_render

parser = argparse.ArgumentParser(description="Video V2.6 con patos de colores y cámara cenital.")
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