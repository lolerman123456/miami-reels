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
if opt("--frames") and opt("--handles", "1") != "0":
    a, b = [int(x) for x in opt("--frames").split("-")]
    fr += [c + k for (c, i) in rk.cuts() if a <= c <= b for k in range(rk.DISSOLVE)]
if fr and not opt("--save"): char3d.FRAMES = fr
finish_scene()
try:
    import gpu; gpu.init() if hasattr(gpu, "init") else None; print("GPU", gpu.platform.renderer_get(), flush=True)
except Exception as e: print("GPU?", e)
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
        rk.SC.frame_set(f); rk.SC.render.filepath = p; _t = time.time(); bpy.ops.render.render(write_still=True); print("frame", f, "%.1fs" % (time.time() - _t), flush=True)
if opt("--frames") and opt("--handles", "1") != "0":
    from mathutils import Vector as V
    a, b = [int(x) for x in opt("--frames").split("-")]
    todo = [(c, i) for (c, i) in rk.cuts() if a <= c <= b]
    for (c, i) in todo:
        for k in range(rk.DISSOLVE):
            f = c + k; p = os.path.join(out, "h%05d.jpg" % f)
            if os.path.exists(p): continue
            rk.SC.frame_set(f)
            e, g, l, roll, home = rk.pose_out(i, f / rk.SC.render.fps)
            rk.CAM.animation_data_clear(); rk.CAM.data.animation_data_clear()
            rk.CAM.location = e; q = (g - e).to_track_quat("-Z", "Y").to_euler(); rk.CAM.rotation_euler = q; rk.CAM.data.lens = l
            for L in [o for o in bpy.data.objects if o.type == "LIGHT"]:
                if L.animation_data: L.animation_data_clear()
                L.hide_render = (round(L.location.x / 1000.0), round(L.location.y / 1000.0)) != home
            rk.SC.render.filepath = p; bpy.ops.render.render(write_still=True)
    json.dump({"cuts": rk.cuts(), "dissolve": rk.DISSOLVE}, open(os.path.join(out, "edit_%d.json" % a), "w"))
if opt("--save"): bpy.ops.wm.save_as_mainfile(filepath=opt("--save"))
