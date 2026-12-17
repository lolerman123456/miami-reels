"""render crew portraits (our own characters) for the hull windows: blender -b --factory-startup --python portraits.py"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "kit"))
from mathutils import Vector as V
from rk import *
import rk
from char3d import Person, bake_people
import char3d
setup(dur=1.0, res=(400, 500), pct=100, samples=16)
rk.SC.world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.42, 0.25, 1)
box((4, 0.2, 3), V((0, 1.2, 0)), M("#c9a46a", rough=0.6, emit=0.3), bevel=0, name="bg")
light("AREA", V((0, -2, 2.5)), 300, size=3, rot=(40, 0, 0))
for name, kw in (("ng", dict(outfit="#f2c11d", hair="#b07a3c", tag_text="NEW GUY", seed=2)),
                 ("capt", dict(outfit="#c8352f", hair_style="none", hat="cap", hat_color="#24345a", seed=31)),
                 ("nav", dict(outfit="#7a4fd0", hair="#7a4a2a", hair_style="bun", seed=32))):
    for o in list(bpy.data.objects):
        if o.name.startswith("p3_") or "_" in o.name and o.name.split("_")[0] in ("ng", "capt", "nav"): bpy.data.objects.remove(o)
    char3d.PEOPLE.clear()
    p = Person(name, at=V((0, 0, 0)), **kw); p.expr(0, "happy" if name == "ng" else "neutral"); char3d.FRAMES = [0]; bake_people()
    rk.SC.frame_set(0)
    rk.CAM.location = (0, -1.6, 1.45); aim(rk.CAM, (0, 0, 1.38)); rk.CAM.data.lens = 50
    rk.SC.render.filepath = os.path.join(HERE, f"port_{name}.jpg"); bpy.ops.render.render(write_still=True)
