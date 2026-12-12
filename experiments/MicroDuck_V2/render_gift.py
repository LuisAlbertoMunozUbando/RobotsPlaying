"""Reconstruction of the MicroDuck gift trial; run inside upstream scripts/."""
import argparse
import math
from pathlib import Path
import numpy as np
import torch
import mujoco
import mediapy
import velstand_bench as vb
from velstand_bench import Bench, OnnxMLP
from render_policy import VIEWER, _aim
from mjlab_microduck import layout
from mjlab.entity import EntityCfg

SIZE = 0.035
MASS = 0.030
FRICTION = 0.3

def gift_spec():
    spec = mujoco.MjSpec()
    gift = spec.worldbody.add_body(name="gift", pos=[0, 0, SIZE])
    gift.add_freejoint(name="gift_free")
    gift.add_geom(name="box", type=mujoco.mjtGeom.mjGEOM_BOX,
                  size=[SIZE]*3, mass=MASS, rgba=[.85,.03,.05,1],
                  friction=[FRICTION,.005,.0001], contype=1, conaffinity=1)
    for name, size in [("ribbon_x", [.007,.0355,.0355]),
                       ("ribbon_y", [.0355,.007,.0355])]:
        gift.add_geom(name=name, type=mujoco.mjtGeom.mjGEOM_BOX,
                      size=size, mass=0, rgba=[1,.8,.05,1], contype=0, conaffinity=0)
    return spec

def main():
    p = argparse.ArgumentParser()
    p.add_argument("onnx")
    p.add_argument("out")
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--trial", choices=["initial", "revised"], default="revised")
    args = p.parse_args()
    device = args.device
    distance, approach, push = (.25,.10,.15) if args.trial == "initial" else (.40,.20,.25)
    original = vb.ManagerBasedRlEnv
    def christmas_env(*a, **kw):
        kw["cfg"].scene.entities["gift"] = EntityCfg(
            spec_fn=gift_spec, init_state=EntityCfg.InitialStateCfg(pos=(distance,0,SIZE)))
        return original(*a, **kw)
    vb.ManagerBasedRlEnv = christmas_env
    try:
        env = vb.build_env(1, device, seed=0, render_mode="rgb_array", viewer={**VIEWER,"distance":1.1})
    finally:
        vb.ManagerBasedRlEnv = original
    try:
        policy = OnnxMLP(args.onnx, device)
        bench = Bench(env)
        env.reset()
        robot, gift = env.scene["robot"], env.scene["gift"]
        w,x,y,z = robot.data.root_link_quat_w[0].tolist()
        yaw = math.atan2(2*(w*z+x*y),1-2*(y*y+z*z))
        pos = robot.data.root_link_pos_w[0]
        gx = pos[0].item()+distance*math.cos(yaw)
        gy = pos[1].item()+distance*math.sin(yaw)
        gz = env.scene.env_origins[0,2].item()+SIZE
        pose = torch.tensor([[gx,gy,gz,1,0,0,0]],dtype=torch.float32,device=device)
        gift.write_root_link_pose_to_sim(pose)
        gift.write_root_link_velocity_to_sim(torch.zeros(1,6,device=device))
        _aim(env)
        body = torch.zeros(1,6,device=device)
        frames, trajectory = [], []
        for seconds,vx in [(2.,0.),(3.,approach),(8.,push),(2.,0.)]:
            for _ in range(int(seconds/bench.dt)):
                bench.set_commands(torch.tensor([[vx,0,0]],device=device),body)
                bench.mouth._command[:] = layout.MOUTH_CLOSED-layout.MOUTH_HOME
                obs = bench.refresh_obs()
                env.step(policy(obs["actor"]))
                frames.append(env.render())
                trajectory.append(gift.data.root_link_pos_w[0].detach().cpu().numpy().copy())
        Path(args.out).parent.mkdir(parents=True,exist_ok=True)
        mediapy.write_video(args.out,frames,fps=1/bench.dt)
        trajectory=np.asarray(trajectory)
        np.save(args.out+".trajectory.npy",trajectory)
        print("VIDEO:",args.out,"FRAMES:",len(frames),"FPS:",1/bench.dt)
        print("GIFT DISPLACEMENT:",np.linalg.norm(trajectory[-1,:2]-trajectory[0,:2]),"m")
    finally:
        env.close()
if __name__ == "__main__":
    main()