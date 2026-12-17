"""blender -b --factory-startup --python render.py -- [--stills 0.5,9.5] [--frames 0-120] [--out DIR]"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "kit")); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
import bpy
import scene  # builds everything
from rk import SC, finish_scene
import rk, char3d
fr = []
if opt("--stills"): fr += [int(round(float(x) * rk.SC.render.fps)) for x in opt("--stills").split(",")]
if opt("--frames"):
    a, b = [int(x) for x in opt("--frames").split("-")]; fr += list(range(a, b + 1))
if fr and not opt("--save"): char3d.FRAMES = fr
finish_scene()
out = opt("--out", os.path.join(HERE, "stills"))
os.makedirs(out, exist_ok=True)
if opt("--stills"):
    for t in [float(x) for x in opt("--stills").split(",")]:
        f = int(round(t * rk.SC.render.fps)); rk.SC.frame_set(f)
        rk.SC.render.filepath = os.path.join(out, "t%06.2f.jpg" % t); t0 = time.time()
        bpy.ops.render.render(write_still=True); print("still", t, "in %.1fs" % (time.time() - t0), "cam", tuple(round(c, 2) for c in rk.CAM.location))
if opt("--frames"):
    a, b = [int(x) for x in opt("--frames").split("-")]
    for f in range(a, b + 1):
        p = os.path.join(out, "f%05d.jpg" % f)
        if os.path.exists(p): continue
        rk.SC.frame_set(f); rk.SC.render.filepath = p; bpy.ops.render.render(write_still=True)
if opt("--save"): bpy.ops.wm.save_as_mainfile(filepath=opt("--save"))
