"""three_export.py : bake a finished 3D story (rk route) into one folder that studio/three/render.html can draw.

  BLENDER -b --factory-startup --python kit/three_export.py -- STORY OUT

The story's own scene.py builds everything exactly as for a Blender render (trucks, people, physics, particles, camera); no pixel is
rendered here. OUT gets: scene.json (tables), geo.bin (deduplicated meshes), anim.bin (per-frame transforms), sky.bin, lut.bin."""
import json, math, os, sys, time, hashlib
import numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]
STORY, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1]); os.makedirs(OUT, exist_ok=True)
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, KIT); sys.path.insert(0, STORY)
import bpy, rk, char3d
T0 = time.time(); rk.STORY = STORY
src = os.path.join(STORY, "scene.py"); exec(compile(open(src, encoding="utf-8").read(), src, "exec"), {"__name__": "__scene__", "__file__": src})
rk.finish_scene(); SC = rk.SC; fps = SC.render.fps; N = SC.frame_end + 1
print(f"built in {time.time()-T0:.0f} s, {len(bpy.data.objects)} objects, {N} frames", flush=True)

# ---------------------------------------------------------------- materials
MATS, mid = [], {}
def matrow(m):
    if m is None: return dict(n="none", c=[.8, .8, .8], r=.5, m=0, s=.4, e=[0, 0, 0], es=0, t="plain", a=1)
    b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
    if b is None: return dict(n=m.name, c=[.8, .8, .8], r=.5, m=0, s=.4, e=[0, 0, 0], es=0, t="skip", a=0)
    I = b.inputs; ad = m.node_tree.animation_data; nm = m.name
    img = [n.image.filepath for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    ro, me = I["Roughness"].default_value, I["Metallic"].default_value; es = I["Emission Strength"].default_value
    if nm.startswith("ink"): t = "ink"
    elif nm.startswith("fx_liquid"): t = "liquid"
    elif nm.startswith("skin_"): t = "skin"
    elif nm.startswith("cloth_"): t = "cloth"
    elif I["Alpha"].default_value < 1 or I["Transmission Weight"].default_value > .3: t = "glass"
    elif not m.get("real") or es > .35 or (ad and ad.action): t = "plain"
    else: t = "paint" if ro < .4 and me < .6 else "chrome" if me >= .6 else "rough"
    col = [float(x) for x in I["Base Color"].default_value[:3]]
    if I["Base Color"].is_linked and all(abs(x - .8) < 1e-4 for x in col):       # colour drawn by nodes (hair strands ...): use the mean of its ramp
        q, seen, el = [I["Base Color"].links[0].from_node], set(), None
        while q and el is None:
            k = q.pop(0)
            if k.name in seen: continue
            seen.add(k.name)
            if k.type == "VALTORGB": el = [e.color[:3] for e in k.color_ramp.elements]
            q += [l.from_node for i_ in k.inputs for l in i_.links]
        if el: w = [.75] + [.25 / max(1, len(el) - 1)] * (len(el) - 1); col = [float(sum(a * e[j] for a, e in zip(w, el)) / sum(w)) for j in range(3)]
        else: print("WARNING three_export: material", nm, "gets its colour from nodes I can't read; it will be drawn light grey", flush=True)
    if img: print("WARNING three_export: material", nm, "uses an image texture; three.js draws its plain colour", flush=True)
    return dict(n=nm, c=col, r=float(ro), m=float(me), s=float(I["Specular IOR Level"].default_value),
                e=[float(x) for x in I["Emission Color"].default_value[:3]], es=float(es), t=t, a=float(I["Alpha"].default_value), img=img)
def mat_id(m):
    k = m.name if m else None
    if k not in mid: mid[k] = len(MATS); MATS.append(matrow(m))
    return mid[k]

# ---------------------------------------------------------------- geometry (evaluated: bevels, outlines, crumple, limbs)
GEO, ghash, blob = [], {}, []; off = 0
def add_geo(ob, dg):
    global off
    oe = ob.evaluated_get(dg)
    try: me = oe.to_mesh()
    except RuntimeError: return -1
    if me is None or not len(me.polygons): oe.to_mesh_clear(); return -1
    me.calc_loop_triangles(); nl, nv, nt = len(me.loops), len(me.vertices), len(me.loop_triangles)
    co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    lv = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", lv)
    no = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3)
    tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", tl)
    tm = np.empty(nt, np.int32); me.loop_triangles.foreach_get("material_index", tm)
    slots = [s.material for s in oe.material_slots] or [None]
    ids = np.array([mat_id(m.original if m else None) for m in slots], np.int32)
    lm = np.zeros(nl, np.int32); lm[tl] = np.repeat(ids[np.clip(tm, 0, len(ids) - 1)], 3)
    oe.to_mesh_clear()
    q = (np.clip(no, -1, 1) * 32767).astype(np.int16)
    rec = np.zeros(nl, dtype=[("p", "<f4", 3), ("n", "<i2", 3), ("m", "<u2")]); rec["p"] = co[lv]; rec["n"] = q; rec["m"] = lm
    u, inv = np.unique(rec, return_inverse=True); idx = inv.reshape(-1)[tl].astype(np.uint32)
    raw = u.tobytes() + idx.tobytes(); h = hashlib.md5(raw).digest()
    if h in ghash: return ghash[h]
    lo, hi = u["p"].min(0), u["p"].max(0); ghash[h] = len(GEO)
    GEO.append([off, len(u), len(idx)]); blob.append(raw); off += len(raw); return ghash[h]

SC.frame_set(0); dg = bpy.context.evaluated_depsgraph_get()
obs = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT") and not o.name.startswith(("fx_puff", "fx_fog")) and SC.objects.get(o.name) is o]
puffs = [o for o in bpy.data.objects if o.name.startswith("fx_puff")]
fogs = [o for o in bpy.data.objects if o.name.startswith("fx_fog")]
def deforms(o):
    if o.type == "MESH": return bool(o.data.shape_keys and o.data.shape_keys.animation_data)
    return o.type == "CURVE" and bool(o.data.animation_data or (o.data.shape_keys))
flip = [o for o in obs if deforms(o)]; fs = set(flip); rigid = [o for o in obs if o not in fs]
print(len(rigid), "rigid,", len(flip), "deforming,", len(puffs), "puffs", flush=True)

# objects hidden on frame 0 have no evaluated mesh then: unhide for the geometry pass only
cache = {}
def static_geo(o):
    k = (o.data.name, tuple((m.type, m.name, getattr(m, "width", 0), getattr(m, "thickness", 0)) for m in o.modifiers), tuple(s.material.name if s.material else "" for s in o.material_slots), tuple(o.scale) if o.modifiers else 0)
    if k not in cache or cache[k] < 0: cache[k] = add_geo(o, dg)
    return cache[k]
RG = [static_geo(o) for o in rigid]
n = len(rigid); TRS = np.zeros((N + 1, n, 10), np.float32); VIS = np.zeros((N + 1, n), np.uint8)
FG = np.full((N + 1, len(flip)), -1, np.int32); FT = np.zeros((N + 1, len(flip), 10), np.float32)
PF = np.zeros((N + 1, len(puffs), 5), np.float32); ES = {}
CAM = []; LT = [o for o in bpy.data.objects if o.type == "LIGHT"]; LV = []
def trs(M): l, q, s = M.decompose(); return (*l, q.x, q.y, q.z, q.w, *s)
am = [m for m in bpy.data.materials if m.use_nodes and m.node_tree.animation_data and m.node_tree.animation_data.action and m.node_tree.nodes.get("Principled BSDF")]
t1 = time.time()
for f in range(N + 1):
    SC.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); A = TRS[f]; v = VIS[f]
    for i, o in enumerate(rigid):
        if o.hide_render: continue
        if RG[i] < 0:
            RG[i] = static_geo(o)
            if RG[i] < 0: continue
        v[i] = 1; A[i] = trs(o.matrix_world)
    for i, o in enumerate(flip):
        if not o.hide_render: FG[f, i] = add_geo(o, dg); FT[f, i] = trs(o.matrix_world)
    for i, o in enumerate(puffs):
        if not o.hide_render: PF[f, i] = (*o.location, o.scale[0], o.color[3])
    for m in am: ES.setdefault(mat_id(m), []).append(round(float(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value), 4))
    c = rk.CAM; d = c.data; CAM.append([*trs(c.matrix_world)[:7], d.lens, d.dof.focus_distance if d.dof.use_dof else 0, d.dof.aperture_fstop if d.dof.use_dof else 128])
    LV.append([0 if o.hide_render else 1 for o in LT])
    if f % 60 == 0: print(f"frame {f}/{N} {time.time()-t1:.0f} s, {len(GEO)} meshes, {off/1e6:.0f} MB", flush=True)
# keep only moving objects per frame
used = VIS.any(0); mv = np.zeros(n, bool)
for i in np.where(used)[0]:
    a = TRS[VIS[:, i] == 1, i]; mv[i] = VIS[:, i].min() == 0 or np.abs(a - a[0]).max() > 1e-5
st = np.where(used & ~mv)[0]; mo = np.where(mv)[0]; RG = np.array(RG)
with open(os.path.join(OUT, "geo.bin"), "wb") as fh: [fh.write(b) for b in blob]
with open(os.path.join(OUT, "anim.bin"), "wb") as fh:
    for a in (TRS[0][st], TRS[:, mo], VIS[:, mo].astype(np.float32), FG.astype(np.float32), FT, PF): fh.write(np.ascontiguousarray(a, np.float32).tobytes())

# ---------------------------------------------------------------- sky, turned like the world shader; film curve as a lookup table
W = SC.world.node_tree; env = next((x for x in W.nodes if x.type == "TEX_ENVIRONMENT"), None); sky = None
if env:
    im = env.image; w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    ang = -next(x for x in W.nodes if x.type == "MAPPING").inputs["Rotation"].default_value[2]; px = np.roll(px, -int(round(ang / (2 * math.pi) * w)), 1)
    px[..., 3] = 1; np.clip(px, 0, 60000).astype(np.float16).tofile(os.path.join(OUT, "sky.bin")); sky = [w, h, float(W.nodes["Background"].inputs["Strength"].default_value)]
S = 48; ax = np.where(np.arange(S) == 0, 0, 2.0 ** (-10 + 16 * np.arange(S) / (S - 1))).astype(np.float32)       # log2 shaper: 2^-10 .. 2^6
b_, g_, r_ = np.meshgrid(ax, ax, ax, indexing="ij"); L = np.stack([r_, g_, b_, np.ones_like(r_)], -1).reshape(S, S * S, 4) if False else np.stack([r_, g_, b_, np.ones_like(r_)], -1).reshape(S * S, S, 4)
im = bpy.data.images.new("lut", S, S * S, float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"; im.pixels.foreach_set(L.reshape(-1).astype(np.float32)); im.update()
s = SC.render.image_settings; s.file_format = "PNG"; s.color_depth = "16"; s.color_mode = "RGB"; p = os.path.join(OUT, "lut.png"); im.save_render(p, scene=SC)
q = bpy.data.images.load(p); q.colorspace_settings.name = "Non-Color"; o_ = np.empty(S * S * S * 4, np.float32); q.pixels.foreach_get(o_); (np.clip(o_, 0, 1) * 255 + .5).astype(np.uint8).tofile(os.path.join(OUT, "lut.bin")); os.remove(p)

cuts = sorted(int(round(x[0] * fps)) for x in rk.SHOTS)
json.dump(dict(fps=fps, frames=N, shutter=SC.render.motion_blur_shutter if SC.render.use_motion_blur else 0, cuts=cuts, mats=MATS, emis=ES, geo=GEO, stat=[int(RG[i]) for i in st], move=[int(RG[i]) for i in mo], nflip=len(flip),
               puffs=[dict(k=o.material_slots[0].material.name.replace("fx_puff_", ""), c=[float(x) for x in o.material_slots[0].material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3]]) for o in puffs],
               dens={k: v[1] for k, v in __import__("rk_real").KINDS.items()} if rk.REAL else {}, cam=CAM, sensor=rk.CAM.data.sensor_width, lut=S, sky=sky, bg=[float(x) for x in W.nodes["Background"].inputs["Color"].default_value[:3]],
               lights=[dict(n=o.name, k=o.data.type, e=float(o.data.energy), c=list(o.data.color), m=[float(x) for r in o.matrix_world for x in r], size=float(getattr(o.data, "size", 0) or 0), ang=float(getattr(o.data, "angle", 0) or 0), spot=float(getattr(o.data, "spot_size", 0) or 0)) for o in LT], lvis=LV,
               fog=[dict(at=list(o.location), dim=list(o.dimensions), d=float(next(x for x in o.data.materials[0].node_tree.nodes if x.type == "PRINCIPLED_VOLUME").inputs["Density"].default_value), c=[float(x) for x in next(x for x in o.data.materials[0].node_tree.nodes if x.type == "PRINCIPLED_VOLUME").inputs["Color"].default_value[:3]]) for o in fogs],
               names=[rigid[i].name for i in mo][:0]), open(os.path.join(OUT, "scene.json"), "w"))
tri = lambda ids: sum(GEO[i][2] // 3 for i in ids if i >= 0)
print("images:", sorted({x for m in MATS for x in m.get("img", [])}), "lights:", [(o.name, o.data.type) for o in LT][:12])
print(f"EXPORT DONE in {time.time()-T0:.0f} s: {len(st)} still + {len(mo)} moving objects, {len(GEO)} meshes, {len(MATS)} materials, {tri(RG[st])+tri(RG[mo]):,} triangles, geo {off/1e6:.0f} MB")
