"""rk_modern: modern trucking world for the 3D route (kit/rk.py + kit/char3d.py, the astronaut-clone look, owner Dec 18:
"match this always ... just modern and truloader, make it intricate each video").

Everything is built from rk shapes with real materials (glossy paint, chrome, rubber, glass, emissive lights) so it sits
next to the char3d people the way the clone's ship and control room did. Vehicles point along +X at yaw 0 and are
grouped under one empty (key its location/rotation to drive them; keep a clear lane, nothing drives through anything).

    from rk import *
    setup(...)
    from rk_modern import *     # AFTER setup(): materials are made at import and setup() wipes the file
    night_sky(); rig = semi(V((0, 0, 0)), yaw=90); rig["root"] ...
"""
import math, os, random
import bpy
from mathutils import Vector as V, Matrix
from char3d import _fcurves
import rk
from rk import M, box, cyl, ball, text, light, group, plane, tube, key, rrect, torus

FONT = None
for _f in ("/usr/share/fonts/truetype/inter/Inter-ExtraBold.ttf", "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
    import os
    if os.path.exists(_f): FONT = _f; break
_here = os.path.dirname(os.path.abspath(__file__))
_archivo = os.path.join(_here, "..", "..", "..", "assets", "fonts", "ArchivoBlack-Regular.ttf")
if os.path.exists(_archivo): FONT = os.path.abspath(_archivo)

# ------------------------------------------------------------------------------------------------ materials
PAINT = lambda c: M(c, rough=0.22, metal=0.15, spec=0.6)          # glossy truck paint
CHROME = M("#d9dde3", rough=0.08, metal=1.0)
RUBBER = M("#141416", rough=0.8)
RIM = M("#b9bec6", rough=0.25, metal=0.9)
DARK = M("#1b1d22", rough=0.5)
GLASS = M("#0e1a28", rough=0.05, metal=0.2, spec=0.9)
ASPHALT = M("#1f2124", rough=0.85)
CONCRETE = M("#7d7b76", rough=0.8)
GRASS = M("#25391f", rough=0.9)
WHITE_LINE = M("#e8e6df", rough=0.6, emit=0.05)
YELLOW_LINE = M("#e0b52a", rough=0.6, emit=0.05)


def _clear_glass():
    m = bpy.data.materials.new("glass_clear"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.02, 0.05, 0.09, 1); b.inputs["Roughness"].default_value = 0.03
    b.inputs["Alpha"].default_value = 0.22
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    return m


GLASS_CLEAR = _clear_glass()


def emit_mat(name, col, strength):
    """an emissive material whose strength you can key: kmat(m, t, strength)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    c = rk._hex(col) if isinstance(col, str) else tuple(col)
    b.inputs["Base Color"].default_value = (*c[:3], 1)
    b.inputs["Emission Color"].default_value = (*c[:3], 1)
    b.inputs["Emission Strength"].default_value = strength; b.inputs["Roughness"].default_value = 0.35
    return m


def kmat(m, t, strength):
    """key a material's emission strength at time t (s)"""
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = strength
    b.inputs["Emission Strength"].keyframe_insert("default_value", frame=t * rk.SC.render.fps)


# ------------------------------------------------------------------------------------------------ world + sky
def night_sky(strength=1.0, tint=(0.03, 0.045, 0.1)):
    """procedural star field + deep blue night (no texture download)"""
    w = rk.SC.world; nt = w.node_tree; bg = nt.nodes["Background"]
    co = nt.nodes.new("ShaderNodeTexCoord"); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 420
    try: vo.feature = "F1"
    except Exception: pass
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (1, 1, 1, 1)
    cr.color_ramp.elements[1].position = 0.035; cr.color_ramp.elements[1].color = (0, 0, 0, 1)
    gr = nt.nodes.new("ShaderNodeSeparateXYZ"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(co.outputs["Generated"], vo.inputs["Vector"])
    nt.links.new(vo.outputs["Distance"], cr.inputs["Fac"])
    add = nt.nodes.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"; add.inputs["Factor"].default_value = 1.0
    add.inputs[6].default_value = (*tint, 1)
    nt.links.new(cr.outputs["Color"], add.inputs[7])
    nt.links.new(add.outputs[2], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    return w


def moon(at, r=6.0):
    m = emit_mat("moon", (0.95, 0.93, 0.85), 4.0); return ball(r, at, m, name="moon", seg=48)


# ------------------------------------------------------------------------------------------------ text boards
def board(at, w, h, lines, yaw=0.0, bg="#1d2a44", fg="#f4f4f0", emit=0.0, depth=0.06, frame="#0d0f14", size=None, name="board",
          post=0.0):
    """a sign/screen with its text CENTERED on the face (faces -Y at yaw 0). lines = ["TOP", "BIG", ...]. post = pole height."""
    objs = []
    bgm = emit_mat(name + "_bg", bg, emit) if emit else M(bg, rough=0.45)
    objs.append(box((w + 0.08, depth + 0.02, h + 0.08), at + V((0, 0.01, post)), M(frame, rough=0.4, metal=0.4), bevel=0.02, name=name + "_frame"))
    objs.append(box((w, depth, h), at + V((0, -0.014, post + 0.04)), bgm, bevel=0.01, name=name + "_face"))   # in front of the frame (no z-fight)
    n = len(lines); sz = size or min(h / (n + 0.6), w / max(4, max(len(l) for l in lines) * 0.62))
    fgm = emit_mat(name + "_fg", fg, 1.6 + emit) if emit else M(fg, rough=0.4, emit=0.2)
    for i, l in enumerate(lines):
        z = at.z + post + 0.04 + h / 2 + (n - 1) / 2 * sz * 1.15 - i * sz * 1.15
        objs.append(text(l, V((at.x, at.y - depth / 2 - 0.02, z)), sz, fgm, font=FONT, name=f"{name}_t{i}", extrude=0.004))
    if post:
        for sx in (-1, 1):
            objs.append(cyl(0.05, post + 0.1, at + V((sx * w * 0.35, 0.05, 0)), M("#8a8f96", rough=0.4, metal=0.8), seg=16, name=name + "_post"))
    g = group(name, objs, at=at); g.rotation_euler.z = math.radians(yaw)
    return g



# ------------------------------------------------------------------------------------------------ retention kit (owner, Dec 27)
def _windows(objs, windows):
    """hide objs (and their children) outside [(t0, t1), ...]"""
    allo = []
    for o in objs: allo += [o] + list(o.children_recursive)
    for o in allo:
        key(o, -1, hide=True)
        for a, b in windows: key(o, a, hide=False); key(o, b, hide=True)
    rk._const(allo)
    return allo


def cheat_card(at, title, rows, yaw=0.0, w=3.2, accent="#f2c230", bg="#0d1220", fg="#f4f4f0", row_h=0.46, post=0.0, name="cheat"):
    """the save-worthy end frame: an accent title bar + one row per fact (e.g. ["7 + 3 SPLIT", "8 + 2 SPLIT", "NEITHER COUNTS"]).
    Faces -Y at yaw 0. Hold it on screen ~2 s at the end so people screenshot/save."""
    o = V(at); n = len(rows); hb = 0.55
    top = board(o + V((0, 0, n * row_h + 0.12)), w, hb, [title], bg=accent, fg="#111215", emit=1.2, depth=0.04, post=post, name=name + "_title")
    body = board(o, w, n * row_h + 0.04, rows, bg=bg, fg=fg, emit=1.4, depth=0.04, post=post, name=name + "_rows")
    g = group(name, [top, body], at=o); g.rotation_euler.z = math.radians(yaw)
    return g


def mark(at, ok=True, size=0.6, yaw=0.0, name="mark"):
    """a glowing green check (ok) or red X, faces -Y at yaw 0; pop it on the right/wrong beat"""
    o = V(at); m = emit_mat(name + "_m", (0.15, 1.0, 0.35) if ok else ((0.95, 0.02, 0.02) if rk.REAL else (1.0, 0.12, 0.1)), 0.9 if rk.REAL else 4.0)
    t = size * 0.24; P = []
    if ok:
        a = box((t, t, size * 0.45), o + V((-size * 0.18, 0, -size * 0.1)), m, bevel=0.01, name=name + "_a", origin="center"); a.rotation_euler.y = math.radians(-45)
        b = box((t, t, size * 0.9), o + V((size * 0.12, 0, size * 0.05)), m, bevel=0.01, name=name + "_b", origin="center"); b.rotation_euler.y = math.radians(35)
        P = [a, b]
    else:
        for k, ang in enumerate((45, -45)):
            b = box((t, t, size), o, m, bevel=0.01, name=f"{name}_{k}", origin="center"); b.rotation_euler.y = math.radians(ang); P.append(b)
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return g


def counter(at, values, times, w=2.4, h=0.9, yaw=0.0, bg="#111215", fg="#f2c230", t_end=9999.0, name="count"):
    """a number that ticks on cue: values ["0", "4", "8", "11"] shown from times [t0, t1, t2, t3] (the last stays to t_end).
    Use it for the key number so the eye has something changing on screen."""
    o = V(at); G = []
    for i, (v, t0) in enumerate(zip(values, times)):
        t1 = times[i + 1] if i + 1 < len(times) else t_end
        b = board(o, w, h, [v], yaw=yaw, bg=bg, fg=fg, emit=1.8, depth=0.04, name=f"{name}{i}")
        _windows([b], [(t0, t1)]); G.append(b)
        key(b, t0 - 0.01, scale=(0.8, 0.8, 0.8)); key(b, t0 + 0.12, scale=(1.06, 1.06, 1.06)); key(b, t0 + 0.22, scale=(1, 1, 1))
    return G


def pips(at, n, times, yaw=0.0, gap=0.5, r=0.14, col=(1.0, 0.8, 0.1), name="pips"):
    """an open loop: n dim dots from the first frame; dot k lights at times[k] ("rule 1 of 3", "step 2 of 4").
    Viewers stay to see the row fill. Faces -Y at yaw 0."""
    o = V(at); P = []
    lit = emit_mat(name + "_on", col, 4.0); off = M("#2a2c30", rough=0.4)
    for k in range(n):
        x = (k - (n - 1) / 2) * gap
        d = ball(r, o + V((x, 0, 0)), off, name=f"{name}_off{k}"); P.append(d)
        on = ball(r * 1.08, o + V((x, -0.01, 0)), lit, name=f"{name}_on{k}"); P.append(on)
        _windows([on], [(times[k], 9999.0)] if k < len(times) else [])
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return g


def us_map(at, width=14.0, highlight=(), t_on=0.0, lift=0.35, base=("#2c3e5c", "#33476a", "#283955"), hi="#f2c230", hi_emit=2.2,
           depth=0.12, name="usmap"):
    """Dec 27 owner: a REAL map. The lower 48 (Albers USA, kit/data/us-states.json) as extruded 3D states lying flat on the
    ground at `at` (north = +Y), `width` metres coast to coast. States named in `highlight` ("California", ...) rise by `lift`
    and glow from t_on. Returns dict(root, states={name: obj}, center=lambda name: world point on top of that state).
    Fly the camera in from high above the whole map down onto the state (a zoom-in), or orbit low over it."""
    import json as _j, re as _re
    d = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "us-states.json")))
    k = width / d["w"]; o = V(at); hi_m = emit_mat(name + "_hi", hi, hi_emit)
    mats = [M(c, rough=0.6) for c in base]; side = M("#141c2b", rough=0.7)
    out = {}; cent = {}; objs = []
    plate = box((width * 1.06, d["h"] * k * 1.08, 0.04), o + V((0, 0, -0.04)), M("#0d1424", rough=0.8), bevel=0.0, name=name + "_plate")
    objs.append(plate)
    for i, st in enumerate(d["states"]):
        cu = bpy.data.curves.new(f"{name}_{st['id']}", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = depth / 2
        xs, ys = [], []
        for sub in _re.findall(r"M([^MZ]+)Z?", st["d"]):
            pts = [tuple(map(float, q.split(","))) for q in _re.split(r"L", sub.strip()) if "," in q]
            if len(pts) < 3: continue
            sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
            for j, (px, py) in enumerate(pts):
                x = (px - d["w"] / 2) * k; y = -(py - d["h"] / 2) * k; sp.points[j].co = (x, y, 0, 1); xs.append(x); ys.append(y)
        if not xs: continue
        ob = bpy.data.objects.new(f"{name}_{st['name']}", cu); bpy.context.scene.collection.objects.link(ob)
        ob.location = o + V((0, 0, depth / 2))
        is_hi = st["name"] in highlight
        cu.materials.append(hi_m if is_hi else mats[i % len(mats)])
        cent[st["name"]] = V(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0))
        if is_hi:
            z0 = ob.location.copy(); key(ob, -1, loc=z0.copy()); key(ob, t_on, loc=z0.copy())
            key(ob, t_on + 0.35, loc=z0 + V((0, 0, lift * 1.15))); key(ob, t_on + 0.55, loc=z0 + V((0, 0, lift)))
        out[st["name"]] = ob; objs.append(ob)
    root = group(name, objs, at=o)
    return dict(root=root, states=out, center=lambda nm, up=0.0: o + cent[nm] + V((0, 0, depth + (lift if nm in highlight else 0) + up)))

# ------------------------------------------------------------------------------------------------ vehicles
def wheel(at, r=0.52, w=0.32, name="wheel", hub=RIM):
    objs = [cyl(r, w, at + V((0, -w / 2, 0)), RUBBER, rot=(-90, 0, 0), seg=40, name=name, bevel=0.03)]
    objs.append(cyl(r * 0.58, w + 0.02, at + V((0, -w / 2 - 0.01, 0)), hub, rot=(-90, 0, 0), seg=28, name=name + "_rim"))
    objs.append(cyl(r * 0.18, w + 0.06, at + V((0, -w / 2 - 0.03, 0)), CHROME, rot=(-90, 0, 0), seg=16, name=name + "_hub"))
    return objs


def semi(at, yaw=0.0, cab="#c8352f", trailer="#ecebe6", tape=True, length=14.6, name="semi", logo=None, lights_on=True, tractor=True, **real):
    """a day-cab tractor + 53 ft dry van. Front of the cab points +X at yaw 0. Returns dict(root, tapeR, tapeW, head, parts,
    trailer_len, cab_x). tapeR/tapeW are the conspicuity tape materials (kmat them to make the tape flare in headlights)."""
    if rk.REAL and tractor:      # Dec 28: detailed trucks (glass, doors, cabin, driver, logo) replace the plain one in realism() scenes
        import rk_trucks
        return rk_trucks.truck(at, yaw=yaw, cab=cab, trailer=trailer, tape=tape, length=length, name=name, logo_on=logo is not False, lights_on=lights_on, **real)
    P = []; o = V(at)
    CAB = PAINT(cab); TR = M(trailer, rough=0.35, spec=0.5)
    # trailer (rear at o.x - length + 1, front at o.x + 1)
    tx0, tx1 = o.x - length + 1.0, o.x + 1.0; zt = 1.25; ht = 2.75; wt = 2.6
    P.append(box((length, wt, ht), V(((tx0 + tx1) / 2, o.y, o.z + zt)), TR, bevel=0.03, name=name + "_van"))
    for k in range(int(length / 1.2)):      # vertical ribs (logistic posts) on both sides
        x = tx0 + 0.6 + k * 1.2
        for sy in (-1, 1): P.append(box((0.05, 0.03, ht - 0.1), V((x, o.y + sy * (wt / 2 + 0.01), o.z + zt + 0.05)), M("#cfcfc8", rough=0.4, metal=0.5), bevel=0.0, name=name + "_rib"))
    P.append(box((length, wt - 0.1, 0.22), V(((tx0 + tx1) / 2, o.y, o.z + zt - 0.22)), DARK, bevel=0.01, name=name + "_rail"))
    # rear doors + bumper (ICC bar)
    P.append(box((0.05, wt - 0.06, ht - 0.12), V((tx0 - 0.02, o.y, o.z + zt + 0.06)), M("#dcdbd5", rough=0.35), bevel=0.01, name=name + "_doors"))
    P.append(box((0.04, 0.04, ht - 0.2), V((tx0 - 0.05, o.y, o.z + zt + 0.1)), CHROME, bevel=0.0, name=name + "_seam"))
    for sy in (-0.6, 0.6): P.append(box((0.06, 0.05, ht * 0.7), V((tx0 - 0.06, o.y + sy, o.z + zt + 0.4)), CHROME, bevel=0.0, name=name + "_bar"))
    P.append(box((0.18, wt - 0.2, 0.12), V((tx0 + 0.25, o.y, o.z + 0.45)), DARK, bevel=0.01, name=name + "_icc"))
    tl = emit_mat(name + "_tail", (1.0, 0.05, 0.03), 6.0 if lights_on else 0.4)
    for sy in (-1.05, 1.05): P.append(box((0.04, 0.3, 0.14), V((tx0 - 0.06, o.y + sy, o.z + zt + 0.12)), tl, bevel=0.01, name=name + "_taillight"))
    # landing gear + tandem axles
    for sy in (-0.9, 0.9): P.append(box((0.12, 0.12, zt - 0.2), V((tx1 - 3.6, o.y + sy, o.z + 0.2)), DARK, bevel=0.0, name=name + "_leg"))
    for ax in (tx0 + 1.6, tx0 + 2.9):
        for sy in (-1, 1): P += wheel(V((ax, o.y + sy * 1.0, o.z + 0.52)), name=name + "_tw")
        P.append(box((0.9, wt - 0.5, 0.3), V((ax, o.y, o.z + 0.7)), DARK, bevel=0.0, name=name + "_axle"))
    # mud flaps
    for sy in (-1, 1): P.append(box((0.03, 0.5, 0.6), V((tx0 + 3.6, o.y + sy * 1.0, o.z + 0.15)), RUBBER, bevel=0.0, name=name + "_flap"))
    # conspicuity tape: red/white blocks along the lower sides + upper rear corners + rear
    tR = emit_mat(name + "_tapeR", (0.85, 0.04, 0.04), 0.15); tW = emit_mat(name + "_tapeW", (0.95, 0.95, 0.92), 0.15)
    if tape:
        n = int(length / 0.3);
        for i in range(n):
            x = tx0 + 0.15 + i * 0.3; m = tR if i % 2 == 0 else tW
            if i % 4 in (0, 1):
                for sy in (-1, 1): P.append(box((0.3, 0.012, 0.055), V((x, o.y + sy * (wt / 2 + 0.035), o.z + zt + 0.08)), m, bevel=0.0, name=name + "_tape"))
        for k in range(8):
            m = tR if k % 2 == 0 else tW
            P.append(box((0.012, 0.3, 0.055), V((tx0 - 0.07, o.y - 1.05 + k * 0.3, o.z + zt + 0.02)), m, bevel=0.0, name=name + "_tape"))
            for sy in (-1, 1):
                P.append(box((0.012, 0.055, 0.3), V((tx0 - 0.07, o.y + sy * 1.22, o.z + zt + ht - 0.32 - (k % 4) * 0.3)), m, bevel=0.0, name=name + "_tape")) if k < 4 else None
    if logo:
        P.append(board(V(((tx0 + tx1) / 2, o.y - wt / 2 - 0.04, o.z + zt + 0.75)), 5.5, 1.3, [logo], bg=trailer, fg="#1769ff", depth=0.01, frame=trailer, name=name + "_logo"))
    # tractor: frame, fifth wheel, cab, hood, grille, bumper, stacks, tanks, mirrors, lights
    cx = o.x + 1.0
    if not tractor:      # a dropped trailer standing on its landing gear (Dec 18, tl-dock)
        for sy in (-0.9, 0.9): P.append(box((0.35, 0.3, 0.06), V((tx1 - 3.6, o.y + sy, o.z + 0.14)), DARK, bevel=0.0, name=name + "_pad"))
        root = group(name, [p for p in P if p is not None], at=o); root.rotation_euler.z = math.radians(yaw)
        return dict(root=root, tapeR=tR, tapeW=tW, head=None, tail=tl, trailer_len=length, cab_x=cx - o.x)
    P.append(box((6.2, 1.1, 0.35), V((cx + 1.8, o.y, o.z + 0.75)), DARK, bevel=0.01, name=name + "_frame"))
    P.append(cyl(0.55, 0.1, V((cx - 0.2, o.y, o.z + 1.0)), M("#2a2c30", rough=0.4, metal=0.6), seg=32, name=name + "_5th"))
    P.append(box((2.0, 2.45, 2.25), V((cx + 2.3, o.y, o.z + 1.05)), CAB, bevel=0.12, name=name + "_cab", seg=4))
    P.append(box((1.2, 2.2, 0.55), V((cx + 2.3, o.y, o.z + 3.28)), CAB, bevel=0.15, name=name + "_roof", seg=4))
    P.append(box((1.9, 2.1, 1.25), V((cx + 4.15, o.y, o.z + 1.0)), CAB, bevel=0.18, name=name + "_hood", seg=4))
    P.append(box((0.08, 1.3, 1.05), V((cx + 5.12, o.y, o.z + 1.08)), CHROME, bevel=0.03, name=name + "_grille"))
    for k in range(7): P.append(box((0.03, 1.2, 0.04), V((cx + 5.17, o.y, o.z + 1.18 + k * 0.13)), DARK, bevel=0.0, name=name + "_slat"))
    P.append(box((0.35, 2.4, 0.35), V((cx + 5.2, o.y, o.z + 0.55)), CHROME, bevel=0.06, name=name + "_bumper"))
    hl = emit_mat(name + "_head", (1.0, 0.95, 0.82), 9.0 if lights_on else 0.2)
    for sy in (-0.85, 0.85): P.append(box((0.08, 0.38, 0.2), V((cx + 5.12, o.y + sy, o.z + 1.0)), hl, bevel=0.02, name=name + "_hl"))
    amb = emit_mat(name + "_amber", (1.0, 0.55, 0.05), 5.0 if lights_on else 0.3)
    for k in range(5): P.append(box((0.08, 0.1, 0.05), V((cx + 2.6, o.y - 0.5 + k * 0.25, o.z + 3.58)), amb, bevel=0.01, name=name + "_clear"))
    for sy in (-1, 1):
        P.append(box((0.05, 0.02, 0.9), V((cx + 2.9, o.y + sy * 1.23, o.z + 2.0)), GLASS, bevel=0.0, name=name + "_sidewin"))
        P.append(box((0.6, 0.02, 1.2), V((cx + 2.0, o.y + sy * 1.23, o.z + 1.3)), M("#00000000"[:7], rough=0.5), bevel=0.0, name=name + "_door")) if False else None
        P.append(cyl(0.11, 2.6, V((cx + 1.15, o.y + sy * 1.0, o.z + 1.7)), CHROME, seg=20, name=name + "_stack"))
        P.append(cyl(0.34, 1.3, V((cx + 1.9, o.y + sy * 1.05, o.z + 0.62)), CHROME, rot=(0, 90, 0), seg=32, name=name + "_tank"))
        P.append(box((0.08, 0.05, 0.45), V((cx + 3.4, o.y + sy * 1.5, o.z + 2.1)), CHROME, bevel=0.01, name=name + "_mirror"))
        P.append(cyl(0.015, 0.32, V((cx + 3.4, o.y + sy * 1.24, o.z + 2.3)), CHROME, rot=(90 * sy, 0, 0), seg=8, name=name + "_arm"))
        for ax in (cx + 4.3, cx - 0.3, cx + 0.95): P += wheel(V((ax, o.y + sy * 1.02, o.z + 0.52)), name=name + "_cw")
    P.append(box((0.05, 2.1, 0.95), V((cx + 3.31, o.y, o.z + 2.05)), GLASS, bevel=0.0, rot=(0, -12, 0), name=name + "_windshield"))
    root = group(name, [p for p in P if p is not None], at=o); root.rotation_euler.z = math.radians(yaw)
    return dict(root=root, tapeR=tR, tapeW=tW, head=hl, tail=tl, trailer_len=length, cab_x=cx - o.x)


def pickup(at, yaw=0.0, col="#2f5d8a", name="pickup", lights_on=True, beams=True, **real):
    """a pickup truck (front +X). Returns dict(root, head, beams=[spot lights])"""
    if rk.REAL:
        import rk_trucks; return rk_trucks.pickup(at, yaw=yaw, col=col, name=name, lights_on=lights_on, beams=beams, **real)
    P = []; o = V(at); C = PAINT(col)
    P.append(box((5.4, 1.95, 0.75), V((o.x, o.y, o.z + 0.55)), C, bevel=0.1, name=name + "_body", seg=4))
    P.append(box((2.2, 1.85, 0.8), V((o.x + 0.3, o.y, o.z + 1.28)), C, bevel=0.14, name=name + "_cabin", seg=4))
    for sy in (-1, 1): P.append(box((1.7, 0.02, 0.5), V((o.x + 0.3, o.y + sy * 0.93, o.z + 1.4)), GLASS, bevel=0.0, name=name + "_win"))
    P.append(box((0.03, 1.6, 0.55), V((o.x + 1.42, o.y, o.z + 1.38)), GLASS, bevel=0.0, rot=(0, -25, 0), name=name + "_ws"))
    P.append(box((1.95, 1.7, 0.08), V((o.x - 1.65, o.y, o.z + 1.2)), DARK, bevel=0.0, name=name + "_bed"))
    P.append(box((0.12, 1.9, 0.45), V((o.x + 2.72, o.y, o.z + 0.65)), CHROME, bevel=0.04, name=name + "_grille"))
    hl = emit_mat(name + "_head", (1.0, 0.97, 0.88), 14.0 if lights_on else 0.2)
    for sy in (-0.7, 0.7): P.append(box((0.06, 0.32, 0.16), V((o.x + 2.72, o.y + sy, o.z + 0.98)), hl, bevel=0.02, name=name + "_hl"))
    tl = emit_mat(name + "_tail", (1.0, 0.04, 0.03), 4.0)
    for sy in (-0.85, 0.85): P.append(box((0.05, 0.15, 0.3), V((o.x - 2.72, o.y + sy, o.z + 1.0)), tl, bevel=0.01, name=name + "_tl"))
    for ax in (o.x + 1.7, o.x - 1.6):
        for sy in (-1, 1): P += wheel(V((ax, o.y + sy * 0.95, o.z + 0.42)), r=0.42, w=0.28, name=name + "_w")
    L = []
    if beams:
        for sy in (-0.7, 0.7):
            s = light("SPOT", V((o.x + 2.8, o.y + sy, o.z + 0.98)), 2600, col=(1, 0.95, 0.85), size=0.05, rot=(90, 0, -90), name=name + "_beam", spot=55)
            s.data.spot_blend = 0.6; P.append(s); L.append(s)
    root = group(name, P, at=o); root.rotation_euler.z = math.radians(yaw)
    return dict(root=root, head=hl, tail=tl, beams=L)


# ------------------------------------------------------------------------------------------------ roads + roadside
def road(at, length=200.0, width=7.4, axis="x", dashes=True, shoulder=1.2, name="road"):
    """two-lane road centred at `at` along X (axis='x') or Y. Asphalt, white edge lines, dashed yellow centre."""
    o = V(at); P = []; along = V((1, 0, 0)) if axis == "x" else V((0, 1, 0)); side = V((0, 1, 0)) if axis == "x" else V((1, 0, 0))
    sz = lambda a, s, h: (a, s, h) if axis == "x" else (s, a, h)
    P.append(box(sz(length, width + 2 * shoulder, 0.04), o, ASPHALT, bevel=0.0, name=name))
    for s in (-1, 1): P.append(box(sz(length, 0.14, 0.012), o + side * s * (width / 2 - 0.1) + V((0, 0, 0.04)), WHITE_LINE, bevel=0.0, name=name + "_edge"))
    if dashes:
        n = int(length / 9)
        for k in range(n):
            c = o + along * (-length / 2 + 4.5 + k * 9)
            for s in (-0.09, 0.09): P.append(box(sz(3.0, 0.1, 0.012), c + side * s + V((0, 0, 0.04)), YELLOW_LINE, bevel=0.0, name=name + "_dash"))
    return P


def ground(at, size=(400, 400), m=None, name="ground"):
    return box((size[0], size[1], 0.05), V(at) + V((0, 0, -0.06)), m or GRASS, bevel=0.0, name=name)


def tree(at, h=6.0, seed=1, col="#203a24", name="tree"):
    if rk.REAL: import rk_trucks; return rk_trucks.tree(at, h, name)
    r = random.Random(seed); o = V(at); P = [cyl(0.18 * h / 6, h * 0.5, o, M("#3b2a1e", rough=0.9), seg=12, r2=0.12 * h / 6, name=name + "_trunk")]
    for k in range(4):
        rr = h * r.uniform(0.18, 0.26); c = o + V((r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), h * (0.55 + 0.12 * k)))
        P.append(ball(rr, c, M(col, rough=0.85), name=name + "_leaf", seg=20, scale=(1, 1, 0.85)))
    return P


def pine(at, h=8.0, col="#15281a", name="pine"):
    if rk.REAL: import rk_trucks; return rk_trucks.pine(at, h, name)
    o = V(at); P = [cyl(0.16, h * 0.3, o, M("#3a2a1c", rough=0.9), seg=10, name=name + "_trunk")]
    for k in range(4):
        P.append(cyl(h * (0.28 - k * 0.055), h * 0.32, o + V((0, 0, h * (0.18 + k * 0.17))), M(col, rough=0.9), seg=14, r2=0.02, name=name + "_tier"))
    return P


def utility_pole(at, h=9.0, name="pole"):
    o = V(at); W = M("#4a3a2a", rough=0.9)
    P = [cyl(0.13, h, o, W, seg=12, r2=0.1, name=name), box((0.12, 2.2, 0.14), o + V((0, 0, h - 0.6)), W, bevel=0.0, name=name + "_arm")]
    for s in (-0.9, 0, 0.9): P.append(cyl(0.05, 0.16, o + V((0, s, h - 0.46)), M("#7aa7b8", rough=0.2, spec=0.8), seg=10, name=name + "_ins"))
    return P


def wires(p0, p1, sag=0.6, n=3, name="wire"):
    P = []
    for s in (-0.9, 0, 0.9)[:n]:
        a = V(p0) + V((0, s, 0)); b = V(p1) + V((0, s, 0)); mid = (a + b) / 2 - V((0, 0, sag))
        P.append(tube([a, (a + mid) / 2 - V((0, 0, sag * 0.4)), mid, (mid + b) / 2 - V((0, 0, sag * 0.4)), b], 0.012, M("#111111", rough=0.6), name=name))
    return P


def mailbox(at, yaw=0, col="#2b4c7e", name="mailbox"):
    o = V(at); P = [cyl(0.05, 1.05, o, M("#5a4632", rough=0.9), seg=10, name=name + "_post"),
                    box((0.5, 0.24, 0.24), o + V((0, 0, 1.05)), M(col, rough=0.35, metal=0.4), bevel=0.08, name=name),
                    box((0.03, 0.03, 0.22), o + V((0.1, 0.13, 1.2)), M("#c8352f", rough=0.4), bevel=0.0, name=name + "_flag")]
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def fence(a, b, posts=10, name="fence"):
    a, b = V(a), V(b); P = []; Wd = M("#6b5a46", rough=0.9)
    for k in range(posts):
        p = a.lerp(b, k / (posts - 1)); P.append(box((0.1, 0.1, 1.2), p, Wd, bevel=0.01, name=name + "_post"))
    for z in (0.45, 0.95): P.append(tube([a + V((0, 0, z)), b + V((0, 0, z))], 0.01, M("#8a8f96", rough=0.4, metal=0.8), name=name + "_wire", order=2))
    return P


def tufts(center, size=(20, 10), n=60, seed=3, col="#2f4a27", name="tuft", avoid=()):
    """small grass cones scattered on a patch (skips points inside any (cx, cy, r) in avoid)"""
    r = random.Random(seed); P = []; c = V(center)
    for k in range(n):
        p = c + V((r.uniform(-size[0] / 2, size[0] / 2), r.uniform(-size[1] / 2, size[1] / 2), 0))
        if any((p.x - ax) ** 2 + (p.y - ay) ** 2 < ar ** 2 for ax, ay, ar in avoid): continue
        h = r.uniform(0.18, 0.4)
        P.append(cyl(h * 0.35, h, p, M(col, rough=0.9), seg=6, r2=0.0, name=name, rot=(r.uniform(-12, 12), r.uniform(-12, 12), 0)))
    return P


def cone(at, name="cone"):
    o = V(at); return [cyl(0.2, 0.7, o, M("#ff6a13", rough=0.4), seg=24, r2=0.03, name=name),
                       cyl(0.13, 0.12, o + V((0, 0, 0.3)), M("#f4f4f0", rough=0.3, emit=0.3), seg=24, r2=0.1, name=name + "_band"),
                       box((0.45, 0.45, 0.04), o, M("#ff6a13", rough=0.5), bevel=0.01, name=name + "_base")]


# ------------------------------------------------------------------------------------------------ truck stop
def canopy(at, w=18.0, d=10.0, h=5.2, col="#c8352f", name="canopy"):
    """fuel canopy: roof slab with a coloured fascia, LED panels underneath (real area lights), 4 columns"""
    o = V(at); P = [box((w, d, 0.6), o + V((0, 0, h)), M("#e9e7e2", rough=0.5), bevel=0.03, name=name),
                    box((w + 0.1, d + 0.1, 0.4), o + V((0, 0, h + 0.15)), M(col, rough=0.35, emit=0.15), bevel=0.02, name=name + "_fascia")]
    led = emit_mat(name + "_led", (1.0, 0.98, 0.92), 14.0)
    for ix in range(4):
        for iy in range(2):
            p = o + V((-w / 2 + w * (ix + 0.5) / 4, -d / 2 + d * (iy + 0.5) / 2, h - 0.02))
            P.append(box((1.2, 1.2, 0.03), p, led, bevel=0.0, name=name + "_ledp"))
            P.append(light("AREA", p - V((0, 0, 0.05)), 2600, col=(1, 0.97, 0.9), size=1.4, rot=(0, 0, 0), name=name + "_area"))
    for sx in (-1, 1):
        for sy in (-1, 1): P.append(box((0.5, 0.5, h), o + V((sx * (w / 2 - 1.5), sy * (d / 2 - 1.5), 0)), M("#d8d6d0", rough=0.5), bevel=0.03, name=name + "_col"))
    return P


def pump(at, yaw=0.0, col="#c8352f", label="DIESEL", name="pump"):
    o = V(at); P = [box((1.6, 0.9, 0.25), o, CONCRETE, bevel=0.04, name=name + "_island"),
                    box((0.9, 0.55, 1.9), o + V((0, 0, 0.25)), M("#eeeeea", rough=0.35), bevel=0.05, name=name),
                    box((0.92, 0.57, 0.35), o + V((0, 0, 1.85)), M(col, rough=0.35, emit=0.2), bevel=0.03, name=name + "_top"),
                    box((0.5, 0.02, 0.32), o + V((0, -0.285, 1.15)), emit_mat(name + "_scr", (0.2, 0.9, 0.5), 3.0), bevel=0.0, name=name + "_screen"),
                    tube([o + V((0.4, -0.2, 1.4)), o + V((0.6, -0.4, 0.9)), o + V((0.55, -0.3, 0.5)), o + V((0.45, -0.25, 1.0))], 0.025, RUBBER, name=name + "_hose")]
    P.append(text(label, o + V((0, -0.29, 2.02)), 0.16, M("#ffffff", rough=0.3, emit=1.5), font=FONT, name=name + "_lbl"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def store(at, w=16.0, d=10.0, h=4.6, sign="TRUCK STOP", col="#1769ff", name="store"):
    """a lit convenience store: glass front with warm interior, shelves, sign across the top (faces -Y)"""
    o = V(at); P = [box((w, d, h), o + V((0, d / 2, 0)), M("#cfc9bd", rough=0.7), bevel=0.04, name=name),
                    box((w + 0.3, 0.6, 0.9), o + V((0, -0.2, h - 0.2)), M(col, rough=0.35, emit=0.4), bevel=0.03, name=name + "_fascia")]
    glow = emit_mat(name + "_in", (1.0, 0.9, 0.7), 2.5)
    for k in range(5):
        x = o.x - w / 2 + 1.6 + k * (w - 3.2) / 4
        P.append(box((2.4, 0.05, 2.6), V((x, o.y - 0.03, o.z + 0.4)), glow, bevel=0.0, name=name + "_win"))
        P.append(box((0.12, 0.08, 2.8), V((x + 1.3, o.y - 0.05, o.z + 0.3)), M("#2a2c30", rough=0.4, metal=0.6), bevel=0.0, name=name + "_mullion"))
    P.append(text(sign, o + V((0, -0.52, h + 0.25)), 0.55, emit_mat(name + "_sg", (1, 1, 1), 4.0), font=FONT, name=name + "_sign", extrude=0.02))
    return P


# ------------------------------------------------------------------------------------------------ office / study room
def desk(at, w=1.8, d=0.8, col="#6b4a32", name="desk"):
    o = V(at); P = [box((w, d, 0.06), o + V((0, 0, 0.74)), M(col, rough=0.4), bevel=0.01, name=name)]
    for sx in (-1, 1): P.append(box((0.06, d - 0.06, 0.74), o + V((sx * (w / 2 - 0.05), 0, 0)), M(col, rough=0.45), bevel=0.0, name=name + "_leg"))
    return P


def bar_chart(at, bars, h=2.6, w=3.6, yaw=0.0, name="chart", title=None, t_grow=None):
    """a standing board with bars [(label, value 0..1, colour)]; t_grow=(t0, t1) grows the bars on cue"""
    o = V(at); P = [box((w + 0.2, 0.08, h + 0.2), o + V((0, 0.05, 0.4)), M("#f4f2ec", rough=0.6), bevel=0.02, name=name)]
    n = len(bars); bw = w / (n * 1.6); B = []
    for i, (lbl, v, c) in enumerate(bars):
        x = o.x - w / 2 + w * (i + 0.5) / n
        b = box((bw, 0.06, max(0.02, v * (h - 0.9))), V((x, o.y - 0.02, o.z + 0.85)), M(c, rough=0.4, emit=0.25), bevel=0.01, name=name + "_bar")
        P.append(b); B.append(b)
        P.append(text(lbl, V((x, o.y - 0.03, o.z + 0.62)), 0.17, M("#1b1d22", rough=0.5), font=FONT, name=name + "_lbl"))
    if title: P.append(text(title, V((o.x, o.y - 0.03, o.z + h + 0.25)), 0.22, M("#1b1d22", rough=0.5), font=FONT, name=name + "_title"))
    for k in range(4): P.append(box((w, 0.005, 0.008), V((o.x, o.y - 0.012, o.z + 0.85 + k * (h - 0.9) / 3)), M("#c9c6bc", rough=0.6), bevel=0.0, name=name + "_grid"))
    for sx in (-1, 1): P.append(box((0.06, 0.06, 0.5), o + V((sx * w / 2, 0.1, 0)), M("#555", rough=0.5), bevel=0.0, name=name + "_leg"))
    if t_grow:
        for b in B:
            key(b, t_grow[0], scale=(1, 1, 0.02)); key(b, t_grow[1], scale=(1, 1, 1))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return g, B


def phone(at=V((0, 0, 0)), screen="TruLoader", col="#1769ff", name="phone"):
    """a phone with a lit app screen (hand it to a Person with p.hold)"""
    o = V(at); P = [box((0.08, 0.012, 0.16), o, M("#111215", rough=0.2, metal=0.6), bevel=0.008, name=name, origin="center"),
                    box((0.07, 0.002, 0.145), o + V((0, -0.0065, 0)), emit_mat(name + "_scr", col, 2.5), bevel=0.0, name=name + "_scr", origin="center"),
                    text(screen, o + V((0, -0.008, 0.0)), 0.014, M("#ffffff", rough=0.3, emit=2.0), font=FONT, name=name + "_t")]
    return group(name, P, at=o)


# ------------------------------------------------------------------------------------------------ day + ports (Dec 18, tl-box)
def day_sky(top=(0.18, 0.42, 0.95), horizon=(0.75, 0.86, 1.0), strength=1.0, warm=0.0):
    """bright gradient sky (zenith -> horizon), optional warm sunrise tint at the horizon"""
    w = rk.SC.world; nt = w.node_tree; bg = nt.nodes["Background"]
    co = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
    hz = tuple(h * (1 - warm) + c * warm for h, c in zip(horizon, (1.0, 0.62, 0.35)))
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (*hz, 1)
    cr.color_ramp.elements[1].position = 0.45; cr.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(co.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    return w


def sun(at, energy=4.0, rot=(-50, 15, 35), col=(1.0, 0.95, 0.86), name="sun"):
    return light("SUN", at, energy, col=col, size=1.5, rot=rot, name=name)


def water(at, size=(800, 800), col="#1f5f8a", name="water"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rk._hex(col), 1); b.inputs["Roughness"].default_value = 0.08
    for nm in ("Specular IOR Level",):
        if nm in b.inputs: b.inputs[nm].default_value = 0.8
    tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.6
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"]); nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
    return box((size[0], size[1], 0.1), V(at) + V((0, 0, -0.1)), m, bevel=0.0, name=name)


CONTAINER_COLS = ["#c8352f", "#1769ff", "#2f8a52", "#e07a2e", "#7a4fd0", "#d9b02a", "#3f8fa8", "#8a3b2a", "#5a6a7a"]


def container(at, yaw=0.0, col="#c8352f", length=12.2, name="box", logo=None, detail=True):
    """a corrugated steel shipping container (front = +X end doors), 2.44 m wide, 2.6 m tall"""
    o = V(at); C = M(col, rough=0.45, metal=0.35, spec=0.5); P = [box((length, 2.44, 2.6), o, C, bevel=0.03, name=name)]
    ribm = M(col, rough=0.5, metal=0.3)
    for k in range(int(length / 0.3) if detail else 0):
        x = o.x - length / 2 + 0.25 + k * 0.3
        for sy in (-1, 1): P.append(box((0.08, 0.03, 2.3), V((x, o.y + sy * 1.23, o.z + 0.15)), ribm, bevel=0.0, name=name + "_rib"))
    for sx in (-1, 1):
        P.append(box((0.05, 2.3, 2.4), V((o.x + sx * length / 2, o.y, o.z + 0.1)), M(col, rough=0.5, metal=0.3), bevel=0.0, name=name + "_door"))
        for sy in (-0.45, 0.45): P.append(box((0.07, 0.05, 2.3), V((o.x + sx * (length / 2 + 0.02), o.y + sy, o.z + 0.15)), CHROME, bevel=0.0, name=name + "_lockbar"))
    for sx in (-1, 1):
        for sy in (-1, 1): P.append(box((0.18, 0.18, 2.62), V((o.x + sx * (length / 2 - 0.09), o.y + sy * 1.13, o.z - 0.01)), DARK, bevel=0.0, name=name + "_post"))
    if logo: P.append(text(logo, V((o.x, o.y - 1.26, o.z + 1.3)), 0.6, M("#ffffff", rough=0.4), font=FONT, name=name + "_logo"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def container_stack(at, nx=4, ny=3, nz=3, yaw=0.0, seed=1, name="stack", gap=0.3, detail=False):
    r = random.Random(seed); o = V(at); G = []
    for ix in range(nx):
        for iy in range(ny):
            h = r.randint(1, nz)
            for iz in range(h):
                G.append(container(o + V((ix * (12.2 + gap), iy * (2.44 + gap), iz * 2.6)), col=r.choice(CONTAINER_COLS), name=f"{name}_c", detail=detail))
    g = group(name, G, at=o); g.rotation_euler.z = math.radians(yaw); return g


def ship(at, length=160.0, beam=21.0, hull="#2b2f36", deck="#7a3b2a", house_at=-0.4, name="ship", tanker=True):
    """a cargo ship / tanker on the water, bow +X: hull with red boot-top, deck, superstructure aft, mast, deck pipes"""
    o = V(at); P = []
    H = M(hull, rough=0.45, metal=0.3); RED = M("#9a2a22", rough=0.6)
    P.append(box((length, beam, 9.0), o + V((0, 0, -5.0)), H, bevel=0.6, name=name + "_hull", seg=3))
    P.append(box((length * 0.06, beam * 0.6, 8.8), o + V((length / 2 + length * 0.02, 0, -4.9)), H, bevel=1.2, name=name + "_bow", seg=3))
    P.append(box((length + 0.4, beam + 0.4, 1.4), o + V((0, 0, -5.0)), RED, bevel=0.2, name=name + "_boot"))
    P.append(box((length - 2, beam - 1.0, 0.3), o + V((0, 0, 3.9)), M(deck, rough=0.7), bevel=0.0, name=name + "_deck"))
    for sy in (-1, 1): P.append(box((length - 4, 0.12, 1.1), o + V((0, sy * (beam / 2 - 0.3), 4.2)), M("#d8d6d0", rough=0.5), bevel=0.0, name=name + "_rail"))
    hx = o.x + house_at * length
    P.append(box((14, beam - 3, 9), V((hx, o.y, o.z + 4.2)), M("#e9e7e2", rough=0.5), bevel=0.3, name=name + "_house"))
    P.append(box((10, beam - 1, 3), V((hx + 1, o.y, o.z + 13.2)), M("#e9e7e2", rough=0.5), bevel=0.2, name=name + "_bridge"))
    for k in range(7): P.append(box((1.0, 0.05, 1.2), V((hx + 5.6, o.y - (beam - 1) / 2 + 1 + k * 2.6, o.z + 14.0)), M("#1a2533", rough=0.1, spec=0.8), bevel=0.0, rot=(0, 0, 90), name=name + "_window"))
    P.append(cyl(1.6, 7, V((hx - 4, o.y, o.z + 13.2)), M("#2b2f36", rough=0.4), seg=24, name=name + "_funnel"))
    P.append(cyl(1.65, 1.5, V((hx - 4, o.y, o.z + 17.5)), M("#c8352f", rough=0.4), seg=24, name=name + "_funnelband"))
    P.append(cyl(0.3, 14, V((o.x + length * 0.42, o.y, o.z + 4)), M("#d8d6d0", rough=0.5), seg=12, name=name + "_mast"))
    if tanker:
        for sy in (-2.5, 0, 2.5): P.append(cyl(0.35, length * 0.6, V((o.x - length * 0.05, o.y + sy, o.z + 4.6)), M("#8a8f96", rough=0.4, metal=0.7), rot=(0, 90, 0), seg=12, name=name + "_pipe"))
    return group(name, P, at=o)


def gantry_crane(at, yaw=0.0, h=38.0, span=30.0, boom=55.0, col="#e04a1f", name="gantry"):
    """a ship-to-shore container crane: 4 legs on rails, a boom reaching out over the water (+Y), spreader + cab"""
    o = V(at); C = M(col, rough=0.4, metal=0.5); P = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(box((1.2, 1.2, h), o + V((sx * 8, sy * span / 2, 0)), C, bevel=0.05, name=name + "_leg"))
        P.append(box((1.0, span, 1.4), o + V((sx * 8, 0, h * 0.42)), C, bevel=0.05, name=name + "_tie"))
    P.append(box((17, span + 2, 2.2), o + V((0, 0, h)), C, bevel=0.05, name=name + "_top"))
    P.append(box((4.0, boom + span, 2.2), o + V((0, (boom - span) / 2 + span / 2 - span / 2, h + 2.2)), C, bevel=0.05, name=name + "_boom"))
    for k in range(6): P.append(tube([o + V((0, -span / 2, h + 9)), o + V((0, -span / 2 + 6 + k * (boom + span) / 6, h + 4.4))], 0.08, M("#2a2c30", rough=0.4, metal=0.7), name=name + "_stay", order=2))
    P.append(box((1.6, 6, 9), o + V((0, -span / 2, h + 2.2)), C, bevel=0.05, name=name + "_apex"))
    P.append(box((3.2, 3.4, 2.6), o + V((0, span / 2 + 6, h - 1.0)), M("#f4f4f0", rough=0.5), bevel=0.1, name=name + "_cab"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def old_truck(at, yaw=0.0, col="#2f5d4a", name="oldtruck", bed=True):
    """a 1930s flatbed truck: rounded fenders, round headlights, open cab, wooden bed (front +X)"""
    o = V(at); C = PAINT(col); P = []
    P.append(box((3.2, 1.6, 0.25), o + V((-1.0, 0, 0.75)), M("#6b4a32", rough=0.8), bevel=0.02, name=name + "_bed")) if bed else None
    for k in range(5): P.append(box((3.2, 0.05, 0.4), o + V((-1.0, -0.8 + k * 0.4, 1.0)), M("#7a5638", rough=0.85), bevel=0.0, name=name + "_slat")) if bed and k in (0, 4) else None
    P.append(box((1.3, 1.6, 1.5), o + V((1.1, 0, 0.7)), C, bevel=0.12, name=name + "_cab", seg=4))
    P.append(box((1.2, 1.5, 0.1), o + V((1.1, 0, 2.2)), M("#1b1d22", rough=0.6), bevel=0.04, name=name + "_roof"))
    P.append(box((1.5, 1.0, 0.85), o + V((2.4, 0, 0.75)), C, bevel=0.2, name=name + "_hood", seg=4))
    P.append(box((0.08, 0.9, 0.8), o + V((3.16, 0, 0.78)), CHROME, bevel=0.02, name=name + "_grille"))
    hl = emit_mat(name + "_hl", (1.0, 0.95, 0.8), 2.0)
    for sy in (-0.62, 0.62):
        P.append(cyl(0.14, 0.12, o + V((3.05, sy, 1.25)), CHROME, rot=(0, 90, 0), seg=20, name=name + "_lamp"))
        P.append(cyl(0.11, 0.02, o + V((3.17, sy, 1.25)), hl, rot=(0, 90, 0), seg=20, name=name + "_lens"))
        P.append(ball(0.5, o + V((2.4, sy * 1.0, 0.55)), C, scale=(1.3, 0.45, 0.55), name=name + "_fender"))
        P.append(ball(0.5, o + V((-1.6, sy * 1.0, 0.55)), C, scale=(1.2, 0.45, 0.5), name=name + "_fenderR"))
        for ax in (2.4, -1.6): P += wheel(V((o.x + ax, o.y + sy * 0.95, o.z + 0.45)), r=0.45, w=0.2, name=name + "_w")
    g = group(name, [p for p in P if p is not None], at=o); g.rotation_euler.z = math.radians(yaw); return g


def bale(at, name="bale"):
    """a cotton bale: off-white wrapped block with dark bands"""
    o = V(at); P = [box((1.1, 0.55, 0.7), o, M("#ece6d6", rough=0.95), bevel=0.06, name=name)]
    for x in (-0.33, 0, 0.33): P.append(box((0.04, 0.57, 0.72), o + V((x, 0, -0.01)), M("#3a2e24", rough=0.6), bevel=0.0, name=name + "_band"))
    return group(name, P, at=o)


def warehouse(at, w=40.0, d=20.0, h=10.0, col="#8a6a52", doors=4, sign=None, name="warehouse"):
    """brick-red dock warehouse (faces -Y): roller doors, a long sign, roof"""
    o = V(at); P = [box((w, d, h), o + V((0, d / 2, 0)), M(col, rough=0.8), bevel=0.05, name=name),
                    box((w + 1, d + 1, 0.5), o + V((0, d / 2, h)), M("#4a3a30", rough=0.7), bevel=0.05, name=name + "_roof")]
    for k in range(doors):
        x = o.x - w / 2 + w * (k + 0.5) / doors
        P.append(box((4.0, 0.1, 4.6), V((x, o.y - 0.05, o.z)), M("#6a6e74", rough=0.5, metal=0.5), bevel=0.0, name=name + "_door"))
        for z in range(12): P.append(box((4.0, 0.03, 0.04), V((x, o.y - 0.11, o.z + 0.3 + z * 0.36)), M("#55595f", rough=0.5), bevel=0.0, name=name + "_slat"))
    if sign: P.append(text(sign, V((o.x, o.y - 0.1, o.z + h - 1.5)), 1.4, M("#f4f2ec", rough=0.5), font=FONT, name=name + "_sign"))
    return P


def gull(at, name="gull"):
    o = V(at); W = M("#f4f4f0", rough=0.6)
    return [ball(0.12, o, W, scale=(1.6, 0.8, 0.7), name=name), box((0.5, 0.06, 0.02), o + V((0, -0.25, 0.05)), W, bevel=0.0, rot=(18, 0, 0), name=name + "_wingL"),
            box((0.5, 0.06, 0.02), o + V((0, 0.25, 0.05)), W, bevel=0.0, rot=(-18, 0, 0), name=name + "_wingR")]


# ------------------------------------------------------------------------------------------------ hazmat + responders (Dec 18, tl-placard)
def placard(at, yaw=0.0, cls="3", col="#d62b20", word="FLAMMABLE", size=0.7, name="placard"):
    """a hazmat diamond (red, class number, word) facing -Y at yaw 0"""
    o = V(at); P = [box((size, 0.02, size), o, M(col, rough=0.45, emit=0.15), bevel=0.0, rot=(0, 45, 0), name=name, origin="center"),
                    box((size * 1.06, 0.015, size * 1.06), o + V((0, 0.012, 0)), M("#f4f2ec", rough=0.5), bevel=0.0, rot=(0, 45, 0), name=name + "_rim", origin="center")]
    P.append(text(word, o + V((0, -0.02, 0.0)), size * 0.14, M("#ffffff", rough=0.4, emit=0.4), font=FONT, name=name + "_w"))
    P.append(text(cls, o + V((0, -0.02, -size * 0.42)), size * 0.2, M("#ffffff", rough=0.4, emit=0.4), font=FONT, name=name + "_n"))
    for k, (dx, dz) in enumerate(((-0.08, 0.18), (0.0, 0.26), (0.08, 0.18))):   # a little flame
        P.append(ball(size * 0.07, o + V((dx * size, -0.02, dz * size)), M("#ffffff", rough=0.4, emit=0.4), scale=(0.7, 0.3, 1.4), name=name + "_f"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def un_panel(at, number="1203", yaw=0.0, w=0.8, h=0.36, name="unpanel"):
    """the orange UN number panel (black border, black digits)"""
    return board(at, w, h, [number], yaw=yaw, bg="#ff7a12", fg="#111111", frame="#111111", depth=0.02, name=name)


def tanker(at, yaw=0.0, cab="#2f5d8a", length=12.5, name="tanker", lights_on=True, placards=True, roll=0.0):
    """a day cab + a polished stainless fuel tank trailer (oval tank on a frame) with hazmat placards (front +X).
    roll: degrees the whole rig lies over (a rollover)."""
    P = []; o = V(at)
    STEEL = M("#d8dde3", rough=0.12, metal=1.0); CAB = PAINT(cab)
    tx0, tx1 = o.x - length + 1.0, o.x + 1.0
    tank = cyl(1.12, length - 0.6, V((tx0 + 0.3, o.y, o.z + 2.05)), STEEL, rot=(0, 90, 0), seg=48, name=name + "_tank")
    tank.scale = (1.0, 1.18, 1.0); P.append(tank)
    for k in range(5): P.append(cyl(1.16, 0.08, V((tx0 + 1.2 + k * (length - 2.4) / 4, o.y, o.z + 2.05)), M("#aab0b8", rough=0.2, metal=1.0), rot=(0, 90, 0), seg=48, name=name + "_ring"))
    P.append(box((length - 1.5, 0.5, 0.12), V(((tx0 + tx1) / 2, o.y, o.z + 3.3)), M("#3a3d44", rough=0.4, metal=0.6), bevel=0.0, name=name + "_walk"))
    P.append(box((length - 0.4, 1.0, 0.3), V(((tx0 + tx1) / 2, o.y, o.z + 0.85)), DARK, bevel=0.0, name=name + "_frame"))
    for ax in (tx0 + 1.5, tx0 + 2.8):
        for sy in (-1, 1): P += wheel(V((ax, o.y + sy * 1.0, o.z + 0.52)), name=name + "_tw")
    tl = emit_mat(name + "_tail", (1.0, 0.05, 0.03), 5.0 if lights_on else 0.4)
    for sy in (-0.9, 0.9): P.append(box((0.05, 0.25, 0.14), V((tx0 - 0.02, o.y + sy, o.z + 1.0)), tl, bevel=0.0, name=name + "_taillight"))
    if placards:
        P.append(placard(V((tx0 - 0.05, o.y, o.z + 2.2)), yaw=-90, name=name + "_plR"))
        P.append(un_panel(V((tx0 - 0.07, o.y, o.z + 1.25)), yaw=-90, name=name + "_unR"))
        for sy in (-1, 1):
            P.append(placard(V((o.x - length * 0.45, o.y + sy * 1.34, o.z + 2.05)), yaw=0 if sy < 0 else 180, name=name + "_plS"))
    cx = o.x + 1.0
    P.append(box((6.2, 1.1, 0.35), V((cx + 1.8, o.y, o.z + 0.75)), DARK, bevel=0.01, name=name + "_tframe"))
    P.append(box((2.0, 2.45, 2.25), V((cx + 2.3, o.y, o.z + 1.05)), CAB, bevel=0.12, name=name + "_cab", seg=4))
    P.append(box((1.9, 2.1, 1.25), V((cx + 4.15, o.y, o.z + 1.0)), CAB, bevel=0.18, name=name + "_hood", seg=4))
    P.append(box((0.08, 1.3, 1.05), V((cx + 5.12, o.y, o.z + 1.08)), CHROME, bevel=0.03, name=name + "_grille"))
    P.append(box((0.35, 2.4, 0.35), V((cx + 5.2, o.y, o.z + 0.55)), CHROME, bevel=0.06, name=name + "_bumper"))
    P.append(box((0.05, 2.1, 0.95), V((cx + 3.31, o.y, o.z + 2.05)), GLASS, bevel=0.0, rot=(0, -12, 0), name=name + "_windshield"))
    for sy in (-1, 1):
        P.append(cyl(0.11, 2.6, V((cx + 1.15, o.y + sy * 1.0, o.z + 1.7)), CHROME, seg=20, name=name + "_stack"))
        P.append(cyl(0.34, 1.3, V((cx + 1.9, o.y + sy * 1.05, o.z + 0.62)), CHROME, rot=(0, 90, 0), seg=32, name=name + "_ftank"))
        for ax in (cx + 4.3, cx - 0.3, cx + 0.95): P += wheel(V((ax, o.y + sy * 1.02, o.z + 0.52)), name=name + "_cw")
    root = group(name, P, at=o); root.rotation_euler = (math.radians(roll), 0, math.radians(yaw))
    return dict(root=root, tail=tl)


def fire_engine(at, yaw=0.0, name="engine", lights=True):
    """a red pumper: cab, body with compartments, ladder on top, chrome, light bar (key the light bar emission to flash)"""
    o = V(at); R = PAINT("#c81e1e"); P = []
    P.append(box((9.0, 2.5, 2.3), o + V((-0.8, 0, 0.9)), R, bevel=0.08, name=name + "_body", seg=3))
    P.append(box((2.4, 2.5, 2.4), o + V((3.6, 0, 0.9)), R, bevel=0.14, name=name + "_cab", seg=4))
    P.append(box((0.05, 2.2, 1.0), o + V((4.82, 0, 2.0)), GLASS, bevel=0.0, name=name + "_ws"))
    for sy in (-1, 1):
        for k in range(4): P.append(box((1.6, 0.03, 1.4), o + V((-4.4 + k * 2.0, sy * 1.26, 1.15)), CHROME, bevel=0.0, name=name + "_door"))
        P.append(box((9.0, 0.05, 0.14), o + V((-0.8, sy * 1.27, 1.0)), M("#f4f2ec", rough=0.4, emit=0.2), bevel=0.0, name=name + "_stripe"))
        for ax in (3.4, -2.6, -4.0): P += wheel(o + V((ax, sy * 1.05, 0.52)), name=name + "_w")
    P.append(box((7.8, 0.5, 0.18), o + V((-0.8, 0, 3.3)), CHROME, bevel=0.0, name=name + "_ladder"))
    for k in range(14): P.append(box((0.05, 0.55, 0.05), o + V((-4.6 + k * 0.55, 0, 3.42)), CHROME, bevel=0.0, name=name + "_rung"))
    bar = emit_mat(name + "_bar", (1.0, 0.08, 0.05), 12.0 if lights else 0.5)
    P.append(box((0.4, 2.0, 0.18), o + V((3.6, 0, 3.3)), bar, bevel=0.03, name=name + "_lightbar"))
    P.append(box((0.3, 2.4, 0.35), o + V((4.9, 0, 0.55)), CHROME, bevel=0.06, name=name + "_bumper"))
    P.append(text("RESCUE 7", o + V((-0.8, -1.3, 1.9)), 0.42, M("#f2c230", rough=0.4, emit=0.3), font=FONT, name=name + "_name"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return dict(root=g, bar=bar)


def police_car(at, yaw=0.0, name="cop"):
    o = V(at); P = []; W_ = PAINT("#f4f4f0"); B = PAINT("#1b1d22")
    P.append(box((4.8, 1.85, 0.7), o + V((0, 0, 0.45)), B, bevel=0.15, name=name + "_body", seg=4))
    P.append(box((2.4, 1.7, 0.6), o + V((-0.2, 0, 1.1)), W_, bevel=0.18, name=name + "_cabin", seg=4))
    for sy in (-1, 1): P.append(box((4.5, 0.02, 0.4), o + V((0, sy * 0.93, 0.55)), W_, bevel=0.0, name=name + "_door"))
    bl = emit_mat(name + "_blue", (0.1, 0.3, 1.0), 14.0); rd = emit_mat(name + "_red", (1.0, 0.05, 0.05), 14.0)
    P.append(box((0.3, 0.6, 0.14), o + V((-0.2, -0.32, 1.72)), bl, bevel=0.02, name=name + "_lb"))
    P.append(box((0.3, 0.6, 0.14), o + V((-0.2, 0.32, 1.72)), rd, bevel=0.02, name=name + "_lr"))
    for ax in (1.5, -1.5):
        for sy in (-1, 1): P += wheel(o + V((ax, sy * 0.9, 0.4)), r=0.38, w=0.24, name=name + "_w")
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return dict(root=g, blue=bl, red=rd)


def puddle(at, rx=3.0, ry=2.0, col="#6a5a2a", name="puddle"):
    """a glossy spreading spill (key its scale to grow)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rk._hex(col), 1); b.inputs["Roughness"].default_value = 0.03
    b.inputs["Alpha"].default_value = 0.75
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    return ball(1.0, V(at), m, scale=(rx, ry, 0.01), name=name, seg=48)


def book(at=V((0, 0, 0)), col="#ff7a12", title="ERG", name="book", open_=False):
    """a paperback guidebook (closed, or open with a lit page)"""
    o = V(at); P = []
    if not open_:
        P.append(box((0.15, 0.025, 0.21), o, M(col, rough=0.6), bevel=0.004, name=name, origin="center"))
        P.append(text(title, o + V((0, -0.014, 0.03)), 0.035, M("#111111", rough=0.5), font=FONT, name=name + "_t"))
    else:
        for sx in (-1, 1):
            P.append(box((0.15, 0.01, 0.21), o + V((sx * 0.076, 0, 0)), M("#f6f1e2", rough=0.7), bevel=0.003, rot=(0, sx * 8, 0), name=name + "_page", origin="center"))
        P.append(text(title, o + V((0.076, -0.012, 0.05)), 0.03, M("#c81e1e", rough=0.5), font=FONT, name=name + "_t"))
        for k in range(6): P.append(box((0.11, 0.002, 0.008), o + V((0.076, -0.008, 0.01 - k * 0.022)), M("#444444", rough=0.6), bevel=0.0, name=name + "_line", origin="center"))
    return group(name, P, at=o)


# ------------------------------------------------------------------------------------------------ quarry (Dec 18, tl-liftaxle)
def dump_truck(at, yaw=0.0, col="#f2c230", name="dump", load=True, lift_axles=2):
    """a straight dump truck (front +X): cab, frame, steel box, gravel load (key dict['load'] z), 2 drive axles,
    `lift_axles` air-lift axles ahead of the drives (dict['lifts']: empties you key up/down: z +0.35 = raised)."""
    o = V(at); C = PAINT(col); BOX = M("#5a5f66", rough=0.45, metal=0.5); P = []
    P.append(box((8.4, 1.0, 0.35), o + V((0, 0, 0.75)), DARK, bevel=0.01, name=name + "_frame"))
    P.append(box((2.1, 2.45, 2.2), o + V((3.1, 0, 1.0)), C, bevel=0.14, name=name + "_cab", seg=4))
    P.append(box((1.6, 2.2, 1.2), o + V((4.7, 0, 0.95)), C, bevel=0.18, name=name + "_hood", seg=4))
    P.append(box((0.08, 1.4, 1.0), o + V((5.52, 0, 1.0)), CHROME, bevel=0.03, name=name + "_grille"))
    P.append(box((0.35, 2.4, 0.35), o + V((5.6, 0, 0.5)), CHROME, bevel=0.06, name=name + "_bumper"))
    P.append(box((0.05, 2.1, 0.95), o + V((4.12, 0, 2.0)), GLASS, bevel=0.0, rot=(0, -12, 0), name=name + "_ws"))
    for sy in (-1, 1):
        P.append(box((0.05, 0.02, 0.8), o + V((3.6, sy * 1.23, 2.0)), GLASS, bevel=0.0, name=name + "_sidewin"))
        P.append(cyl(0.11, 2.4, o + V((2.0, sy * 1.0, 1.5)), CHROME, seg=20, name=name + "_stack"))
        P += wheel(o + V((4.6, sy * 1.02, 0.55)), name=name + "_steer")
        for ax in (-2.6, -3.9): P += wheel(o + V((ax, sy * 1.02, 0.55)), name=name + "_drive")
    P.append(box((6.4, 2.5, 1.6), o + V((-1.2, 0, 1.15)), BOX, bevel=0.06, name=name + "_box"))
    for k in range(7):
        for sy in (-1, 1): P.append(box((0.1, 0.05, 1.5), o + V((-4.2 + k * 1.0, sy * 1.27, 1.2)), BOX, bevel=0.0, name=name + "_rib"))
    lo = ball(1.0, o + V((-1.2, 0, 2.6)), M("#9a8f80", rough=0.95), scale=(3.0, 1.15, 0.6), name=name + "_load", seg=24)
    P.append(lo)
    lifts = []
    for k in range(lift_axles):
        ax = 0.2 + k * 1.25; parts = []
        for sy in (-1, 1): parts += wheel(o + V((ax, sy * 1.02, 0.55)), r=0.5, name=name + f"_lift{k}")
        parts.append(box((0.3, 2.0, 0.2), o + V((ax, 0, 0.45)), DARK, bevel=0.0, name=name + f"_liftbeam{k}"))
        for sy in (-0.5, 0.5): parts.append(cyl(0.16, 0.35, o + V((ax, sy, 0.62)), M("#1b1d22", rough=0.7), seg=16, name=name + f"_airbag{k}"))
        lg = group(name + f"_liftaxle{k}", parts, at=o + V((ax, 0, 0))); lifts.append(lg); P.append(lg)
    root = group(name, P, at=o); root.rotation_euler.z = math.radians(yaw)
    for lg in lifts: lg.location = lg.location   # local, keyed by the scene
    return dict(root=root, load=lo, lifts=lifts)


def loader(at, yaw=0.0, col="#f2b632", name="loader"):
    """a front-end wheel loader (front +X) with a bucket on arms; dict['arm'] rotates about Y to lift the bucket"""
    o = V(at); C = PAINT(col); P = []
    P.append(box((3.6, 2.4, 1.3), o + V((-0.6, 0, 0.9)), C, bevel=0.15, name=name + "_body", seg=4))
    P.append(box((1.7, 1.9, 1.7), o + V((0.3, 0, 2.1)), C, bevel=0.12, name=name + "_cab", seg=4))
    for sx in (-1, 1): P.append(box((1.5, 0.02, 1.3), o + V((0.3, sx * 0.96, 2.3)), GLASS, bevel=0.0, name=name + "_win"))
    for ax in (1.2, -1.6):
        for sy in (-1, 1): P += wheel(o + V((ax, sy * 1.2, 0.85)), r=0.85, w=0.6, name=name + "_w")
    arm_parts = []
    for sy in (-0.7, 0.7): arm_parts.append(box((3.0, 0.25, 0.3), o + V((2.2, sy, 1.6)), C, bevel=0.03, rot=(0, 18, 0), name=name + "_arm"))
    arm_parts.append(box((1.1, 2.7, 1.0), o + V((3.7, 0, 0.7)), M("#5a5f66", rough=0.45, metal=0.5), bevel=0.05, name=name + "_bucket"))
    rocks = ball(0.6, o + V((3.7, 0, 1.25)), M("#9a8f80", rough=0.95), scale=(1.4, 1.9, 0.6), name=name + "_rocks", seg=16); arm_parts.append(rocks)
    arm = group(name + "_armg", arm_parts, at=o + V((0.8, 0, 1.6)))
    P.append(arm)
    root = group(name, P, at=o); root.rotation_euler.z = math.radians(yaw)
    return dict(root=root, arm=arm, rocks=rocks)


def gravel_pile(at, r=6.0, h=4.0, col="#9a8f80", name="pile"):
    return cyl(r, h, V(at), M(col, rough=0.95), seg=40, r2=0.4, name=name)


def quarry_wall(at, w=120.0, tiers=4, step=6.0, h=5.0, col="#b39a7a", name="qwall"):
    """terraced pit walls rising behind (+Y), each bench a bit lighter"""
    o = V(at); P = []
    for k in range(tiers):
        c = tuple(min(1.0, v * (1 + 0.06 * k)) for v in rk._hex(col))
        P.append(box((w, step, h * (k + 1)), o + V((0, k * step + step / 2, 0)), M("#%02x%02x%02x" % tuple(int(min(255, (v ** (1 / 2.2)) * 255)) for v in c), rough=0.95), bevel=0.3, name=name))
    return P


# ------------------------------------------------------------------------------------------------ oversize (Dec 18, tl-blade)
def turbine_blade(at, length=62.0, root_r=1.6, col="#f2f2ee", name="blade"):
    """a wind turbine blade lying along +X (root at `at`, tip toward +X): round root flange, swelling chord, long taper"""
    o = V(at); W_ = M(col, rough=0.3, spec=0.6); P = []
    P.append(cyl(root_r, 0.4, o, M("#8a8f96", rough=0.4, metal=0.7), rot=(0, 90, 0), seg=40, name=name + "_flange"))
    segs = 10
    for k in range(segs):
        x0 = 0.4 + k * (length - 0.4) / segs; x1 = 0.4 + (k + 1) * (length - 0.4) / segs
        r0 = root_r * (1.0 - 0.85 * (k / segs) ** 0.8); r1 = root_r * (1.0 - 0.85 * ((k + 1) / segs) ** 0.8)
        c = cyl(r0, x1 - x0, o + V((x0, 0, 0)), W_, rot=(0, 90, 0), seg=32, r2=r1, name=name + "_seg")
        # Dec 18: a slim airfoil, not a fat pipe: round at the root, then a flat, wide-ish chord (rot (0,90,0): local x = world z)
        c.scale = (1.0, 1.0, 1.0) if k == 0 else (0.42, 1.35, 1.0); P.append(c)
    P.append(box((length * 0.6, 0.06, 0.15), o + V((length * 0.45, 0, root_r * 0.5)), M("#c8352f", rough=0.4), bevel=0.0, name=name + "_stripe"))
    return group(name, P, at=o)


def blade_rig(at, yaw=0.0, cab="#1769ff", length=62.0, name="bladerig"):
    """tractor + a telescoping blade trailer: front dolly under the root, a long steel spine, a steerable rear dolly near
    the middle of the blade. Front +X. Returns dict(root, blade, length). The blade overhangs far behind the rear dolly."""
    o = V(at); P = []; CAB = PAINT(cab)
    cx = o.x
    P.append(box((6.2, 1.1, 0.35), V((cx + 1.8, o.y, o.z + 0.75)), DARK, bevel=0.01, name=name + "_frame"))
    P.append(box((2.0, 2.45, 2.25), V((cx + 2.3, o.y, o.z + 1.05)), CAB, bevel=0.12, name=name + "_cab", seg=4))
    P.append(box((1.2, 2.2, 0.55), V((cx + 2.3, o.y, o.z + 3.28)), CAB, bevel=0.15, name=name + "_roof", seg=4))
    P.append(box((1.9, 2.1, 1.25), V((cx + 4.15, o.y, o.z + 1.0)), CAB, bevel=0.18, name=name + "_hood", seg=4))
    P.append(box((0.08, 1.3, 1.05), V((cx + 5.12, o.y, o.z + 1.08)), CHROME, bevel=0.03, name=name + "_grille"))
    P.append(box((0.35, 2.4, 0.35), V((cx + 5.2, o.y, o.z + 0.55)), CHROME, bevel=0.06, name=name + "_bumper"))
    P.append(box((0.05, 2.1, 0.95), V((cx + 3.31, o.y, o.z + 2.05)), GLASS, bevel=0.0, rot=(0, -12, 0), name=name + "_windshield"))
    amb = emit_mat(name + "_amber", (1.0, 0.55, 0.05), 6.0)
    for k in range(5): P.append(box((0.08, 0.1, 0.05), V((cx + 2.6, o.y - 0.5 + k * 0.25, o.z + 3.58)), amb, bevel=0.01, name=name + "_clear"))
    for sy in (-1, 1):
        P.append(cyl(0.11, 2.6, V((cx + 1.15, o.y + sy * 1.0, o.z + 1.7)), CHROME, seg=20, name=name + "_stack"))
        for ax in (cx + 4.3, cx - 0.3, cx + 0.95): P += wheel(V((ax, o.y + sy * 1.02, o.z + 0.52)), name=name + "_cw")
    # front dolly + root cradle
    P.append(box((5.0, 2.5, 0.4), V((cx - 2.6, o.y, o.z + 1.1)), M("#3a3d44", rough=0.4, metal=0.6), bevel=0.02, name=name + "_dolly"))
    for ax in (cx - 1.4, cx - 2.6, cx - 3.8):
        for sy in (-1, 1): P += wheel(V((ax, o.y + sy * 1.02, o.z + 0.52)), name=name + "_dw")
    P.append(box((1.2, 3.0, 1.8), V((cx - 3.0, o.y, o.z + 1.5)), M("#f2c230", rough=0.4, metal=0.4), bevel=0.04, name=name + "_cradle"))
    # spine + rear steer dolly ~ 0.45 of the blade back
    rd = cx - 3.6 - length * 0.42
    P.append(box(((cx - 3.6) - rd, 0.5, 0.35), V(((cx - 3.6 + rd) / 2, o.y, o.z + 1.05)), M("#3a3d44", rough=0.4, metal=0.6), bevel=0.0, name=name + "_spine"))
    for ax in (rd + 1.2, rd, rd - 1.2):
        for sy in (-1, 1): P += wheel(V((ax, o.y + sy * 1.02, o.z + 0.52)), name=name + "_rw")
    P.append(box((3.6, 2.5, 0.4), V((rd, o.y, o.z + 1.1)), M("#3a3d44", rough=0.4, metal=0.6), bevel=0.02, name=name + "_rdolly"))
    P.append(box((1.0, 2.6, 1.2), V((rd, o.y, o.z + 1.5)), M("#f2c230", rough=0.4, metal=0.4), bevel=0.04, name=name + "_rcradle"))
    bl = turbine_blade(V((cx - 3.0, o.y, o.z + 2.6)), length=length, name=name + "_blade"); bl.rotation_euler.z = math.radians(180); P.append(bl)
    flag = M("#ff3b1f", rough=0.6, emit=0.4)
    P.append(box((0.05, 0.5, 0.5), V((cx - 3.0 - length + 0.3, o.y, o.z + 2.6)), flag, bevel=0.0, name=name + "_tipflag"))
    P.append(board(V((cx + 5.3, o.y - 0.0, o.z + 3.0)), 2.4, 0.5, ["OVERSIZE LOAD"], yaw=-90, bg="#f2c230", fg="#111111", depth=0.02, name=name + "_sign"))
    root = group(name, P, at=o); root.rotation_euler.z = math.radians(yaw)
    return dict(root=root, length=length)


def pilot_car(at, yaw=0.0, col="#f4f4f0", name="pilot"):
    """an escort pickup: OVERSIZE LOAD banner on a roof rack, amber light bar (dict['bar'] to flash), flag poles"""
    d = pickup(at, yaw=0.0, col=col, name=name, beams=False)
    o = V(at); P = []
    bar = emit_mat(name + "_bar", (1.0, 0.55, 0.05), 14.0)
    P.append(box((0.35, 1.6, 0.14), o + V((0.3, 0, 1.75)), bar, bevel=0.03, name=name + "_lightbar"))
    P.append(box((0.05, 1.9, 0.12), o + V((0.95, 0, 1.95)), M("#2a2c30", rough=0.4, metal=0.6), bevel=0.0, name=name + "_rack"))
    sg = board(o + V((0.98, 0, 1.75)), 1.9, 0.42, ["OVERSIZE LOAD"], yaw=-90, bg="#f2c230", fg="#111111", depth=0.02, name=name + "_sign")
    P.append(sg)
    for sy in (-0.95, 0.95):
        P.append(cyl(0.015, 1.6, o + V((-2.3, sy, 1.0)), M("#c9ccd2", rough=0.3, metal=0.8), seg=6, name=name + "_pole"))
        P.append(box((0.02, 0.4, 0.3), o + V((-2.3, sy - 0.2 * (1 if sy > 0 else -1), 2.4)), M("#ff3b1f", rough=0.6, emit=0.3), bevel=0.0, name=name + "_flag"))
    for p in P: p.parent = d["root"]; p.matrix_parent_inverse = Matrix.Translation(V(at)).inverted()
    d["root"].rotation_euler.z = math.radians(yaw); d["bar"] = bar
    return d


def wind_turbine(at, h=80.0, blade=40.0, name="wt", spin_from=0.0, spin_to=60.0, rps=0.15):
    """a white tower + nacelle + 3 blades; the rotor spins (keyed) between spin_from and spin_to seconds"""
    o = V(at); WH = M("#f2f2ee", rough=0.35); P = []
    P.append(cyl(2.4, h, o, WH, seg=32, r2=1.4, name=name + "_tower"))
    P.append(box((8, 3.2, 3.2), o + V((1.5, 0, h)), WH, bevel=0.5, name=name + "_nacelle"))
    hub = rk._link(bpy.data.objects.new(name + "_rotor", None)); hub.location = o + V((-2.8, 0, h + 1.6))
    parts = [ball(1.6, o + V((-3.2, 0, h + 1.6)), WH, scale=(1.4, 1, 1), name=name + "_hub")]
    for k in range(3):
        a = math.radians(90 + k * 120)
        b = box((0.5, 1.6, blade), o + V((-3.0, 0, h + 1.6)), WH, bevel=0.2, rot=(math.degrees(a) - 90, 0, 0), name=name + "_b", origin="bottom")
        parts.append(b)
    for p in parts: p.parent = hub; p.matrix_parent_inverse = Matrix.Translation(hub.location).inverted()
    hub.rotation_mode = "XYZ"
    key(hub, spin_from, rot=(0, 0, 0)); key(hub, spin_to, rot=(360 * rps * (spin_to - spin_from), 0, 0))
    ad = hub.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    P.append(hub)
    return group(name, P, at=o)


def traffic_light(at, yaw=0.0, arm=5.0, state="green", name="tlight"):
    o = V(at); G = M("#2a2c30", rough=0.4, metal=0.6); P = [cyl(0.12, 6.0, o, G, seg=12, name=name + "_pole"),
                                                          box((arm, 0.18, 0.18), o + V((arm / 2, 0, 5.8)), G, bevel=0.0, name=name + "_arm")]
    P.append(box((0.35, 0.4, 1.0), o + V((arm - 0.3, 0, 4.9)), M("#1b1d22", rough=0.4), bevel=0.04, name=name + "_head"))
    cols = {"red": (1, 0.1, 0.05), "yellow": (1, 0.7, 0.1), "green": (0.2, 1, 0.3)}
    for k, c in enumerate(("red", "yellow", "green")):
        P.append(ball(0.11, o + V((arm - 0.3, -0.21, 5.2 - k * 0.3)), emit_mat(f"{name}_{c}", cols[c], 9.0 if c == state else 0.3), name=name + "_lamp", seg=12))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


# ------------------------------------------------------------------------------------------------ rain + docks (Dec 18, tl-dock)
def rain(center, size=(60, 40), n=260, top=14.0, speed=18.0, seed=5, name="rain"):
    """falling rain streaks (thin emissive bars that loop forever via a CYCLES modifier)"""
    r = random.Random(seed); c = V(center); m = emit_mat(name + "_m", (0.75, 0.85, 1.0), 1.4)
    fps = rk.SC.render.fps; fall = top / speed
    for k in range(n):
        p = c + V((r.uniform(-size[0] / 2, size[0] / 2), r.uniform(-size[1] / 2, size[1] / 2), 0))
        d = box((0.012, 0.012, 0.55), p + V((0, 0, top)), m, bevel=0.0, rot=(4, 0, 0), name=name)
        ph = r.uniform(0, fall)
        d.location = p + V((0, 0, top)); d.keyframe_insert("location", index=2, frame=-ph * fps)
        d.location = p; d.keyframe_insert("location", index=2, frame=(fall - ph) * fps)
        fc = d.animation_data.action and [f for f in _fcurves(d.animation_data.action) if f.data_path == "location"][0]
        if fc:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
            try: fc.modifiers.new("CYCLES")
            except Exception: pass
    return m


def wet_ground(at, size=(200, 120), col="#26292e", name="wet"):
    """glossy wet asphalt (sharp reflections of lights) with a puddle noise in the roughness"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rk._hex(col), 1)
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 0.08
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[0].color = (0.03, 0.03, 0.03, 1)
    cr.color_ramp.elements[1].position = 0.6; cr.color_ramp.elements[1].color = (0.35, 0.35, 0.35, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Roughness"])
    return box((size[0], size[1], 0.05), V(at) + V((0, 0, -0.05)), m, bevel=0.0, name=name)


def dock_face(at, n=12, spacing=3.8, h=9.0, col="#8a8f96", lit=True, open_door=None, name="dock"):
    """a warehouse wall facing -Y with n dock doors (bumpers, lamps, numbers); open_door = index left open (dark)"""
    o = V(at); P = [box((n * spacing + 20, 30, h), o + V((0, 15, 0)), M(col, rough=0.75), bevel=0.05, name=name)]
    lampm = emit_mat(name + "_lamp", (1.0, 0.8, 0.5), 9.0 if lit else 0.3)
    for i in range(n):
        x = o.x + (i - (n - 1) / 2) * spacing
        door_open = (open_door == i)
        P.append(box((3.0, 0.1, 3.2), V((x, o.y - 0.05, o.z + 1.2)), M("#1b1d22" if door_open else "#5a6068", rough=0.5, metal=0.4), bevel=0.0, name=name + "_door"))
        for sx in (-1, 1): P.append(box((0.25, 0.3, 0.5), V((x + sx * 1.3, o.y - 0.2, o.z + 1.0)), RUBBER, bevel=0.03, name=name + "_bumper"))
        P.append(box((0.25, 0.25, 0.18), V((x, o.y - 0.15, o.z + 4.9)), lampm, bevel=0.02, name=name + "_lamp"))
        P.append(text(str(i + 1), V((x, o.y - 0.12, o.z + 5.6)), 0.55, M("#f2c230", rough=0.4, emit=0.6), font=FONT, name=name + "_num"))
        if lit: P.append(light("SPOT", V((x, o.y - 0.6, o.z + 4.8)), 380, col=(1.0, 0.8, 0.5), size=0.2, rot=(30, 0, 0), name=name + "_spot", spot=70))
    P.append(box((n * spacing + 20, 1.5, 1.2), o + V((0, -0.75, 0)), CONCRETE, bevel=0.02, name=name + "_ledge"))
    return P


def forklift(at, yaw=0.0, col="#f2b632", lights=False, name="fork"):
    """a forklift (forks toward +X): body, cage, mast, forks, counterweight"""
    o = V(at); C = PAINT(col); P = [box((2.2, 1.2, 1.0), o + V((0, 0, 0.3)), C, bevel=0.08, name=name + "_body"),
                                     box((0.6, 1.15, 0.9), o + V((-0.9, 0, 0.4)), M("#2a2c30", rough=0.5), bevel=0.06, name=name + "_cw")]
    for sx in (-0.5, 0.5):
        for sy in (-0.55, 0.55): P.append(box((0.05, 0.05, 1.2), o + V((sx, sy, 1.3)), DARK, bevel=0.0, name=name + "_cage"))
    P.append(box((1.2, 1.2, 0.06), o + V((0, 0, 2.5)), DARK, bevel=0.0, name=name + "_roof"))
    for sy in (-0.35, 0.35):
        P.append(box((0.1, 0.1, 2.6), o + V((1.2, sy, 0.1)), DARK, bevel=0.0, name=name + "_mast"))
        P.append(box((1.2, 0.12, 0.05), o + V((1.85, sy, 0.15)), M("#8a8f96", rough=0.4, metal=0.8), bevel=0.0, name=name + "_fork"))
    for ax in (0.6, -0.6):
        for sy in (-1, 1): P += wheel(o + V((ax, sy * 0.55, 0.3)), r=0.3, w=0.2, name=name + "_w")
    hl = emit_mat(name + "_hl", (1.0, 0.95, 0.8), 8.0 if lights else 0.0)
    P.append(box((0.05, 0.2, 0.12), o + V((1.15, 0.45, 2.3)), hl, bevel=0.0, name=name + "_lamp"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return dict(root=g, lamp=hl)


# ------------------------------------------------------------------------------------------------ winter truck stop (Dec 18, tl-idle)
def snow(center, size=(60, 40), n=320, top=12.0, speed=1.6, seed=7, name="snow"):
    """slow drifting snowflakes (small bright balls looping forever via a CYCLES modifier, with a little sideways drift)"""
    r = random.Random(seed); c = V(center); m = emit_mat(name + "_m", (0.95, 0.97, 1.0), 1.2)
    fps = rk.SC.render.fps; fall = top / speed
    for k in range(n):
        p = c + V((r.uniform(-size[0] / 2, size[0] / 2), r.uniform(-size[1] / 2, size[1] / 2), 0))
        d = ball(r.uniform(0.025, 0.05), p + V((0, 0, top)), m, name=name, seg=6)
        ph = r.uniform(0, fall); dx = r.uniform(-1.2, 1.2)
        d.location = p + V((0, 0, top)); d.keyframe_insert("location", frame=-ph * fps)
        d.location = p + V((dx, 0, 0)); d.keyframe_insert("location", frame=(fall - ph) * fps)
        for fc in [f for f in _fcurves(d.animation_data.action) if f.data_path == "location"]:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
            try: fc.modifiers.new("CYCLES")
            except Exception: pass
    return m


def snow_ground(at, size=(300, 200), col="#e8edf3", name="snowground"):
    """packed snow with soft bumps (bright, slightly blue)"""
    return box((size[0], size[1], 0.05), V(at) + V((0, 0, -0.05)), M(col, rough=0.6, spec=0.5), bevel=0.0, name=name)


def snowbank(at, l=8.0, w=1.6, h=0.8, seed=1, name="bank"):
    r = random.Random(seed); o = V(at); P = []
    for k in range(int(l / 1.2) + 1):
        P.append(ball(r.uniform(0.7, 1.0) * w / 2, o + V((-l / 2 + k * 1.2, r.uniform(-0.2, 0.2), 0)), M("#f2f5f9", rough=0.7),
                      scale=(1.3, 1.0, h / (w / 2) * 0.6), name=name, seg=16))
    return P


def exhaust(at, t0=0.0, t1=None, rate=3.0, rise=2.6, name="puff", seed=3):
    """idling exhaust: grey puffs that rise, grow and fade out of a stack tip, from t0 to t1 (s)"""
    t1 = rk.SC.frame_end / rk.SC.render.fps if t1 is None else t1
    r = random.Random(seed); o = V(at); P = []
    m = bpy.data.materials.get("puff_mat")
    if m is None:
        m = bpy.data.materials.new("puff_mat"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.82, 0.84, 0.88, 1); b.inputs["Roughness"].default_value = 1.0
        b.inputs["Alpha"].default_value = 0.35
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    n = max(1, int((t1 - t0) * rate))
    for k in range(min(n, 160)):
        ts = t0 + k / rate + r.uniform(0, 0.2)
        b = ball(0.12, o, m, name=name, seg=10)
        key(b, -1, loc=o, scale=0.01); key(b, ts, loc=o, scale=0.15)
        key(b, ts + 1.6, loc=o + V((r.uniform(-0.6, 0.6), r.uniform(-0.3, 0.3), rise)), scale=r.uniform(1.6, 2.4))
        key(b, ts + 1.7, scale=0.01)
        P.append(b)
    return P


def diner_booth(at, yaw=0.0, col="#c8352f", name="booth"):
    """a diner booth: table with napkin holder, two red bench seats with tall backs (table along X)"""
    o = V(at); S = M(col, rough=0.35, spec=0.6); P = []
    P.append(box((1.4, 0.8, 0.05), o + V((0, 0, 0.74)), M("#e9e5dc", rough=0.3), bevel=0.02, name=name + "_top"))
    P.append(cyl(0.06, 0.74, o, CHROME, seg=16, name=name + "_post"))
    for sy in (-1, 1):
        P.append(box((1.4, 0.55, 0.42), o + V((0, sy * 0.85, 0)), S, bevel=0.06, name=name + "_seat"))
        P.append(box((1.4, 0.18, 0.75), o + V((0, sy * 1.12, 0.42)), S, bevel=0.06, name=name + "_back"))
    P.append(box((0.12, 0.08, 0.12), o + V((0.5, 0.25, 0.79)), CHROME, bevel=0.01, name=name + "_napkins"))
    P.append(cyl(0.035, 0.15, o + V((0.38, 0.28, 0.79)), M("#c8352f", rough=0.3), seg=12, name=name + "_ketchup"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def diner(at, w=14.0, d=9.0, h=3.6, name="diner"):
    """diner interior: checker floor, counter with stools, pie case, booths along a window wall (window wall at y=+d/2)"""
    o = V(at); P = []
    for i in range(int(w / 0.6)):
        for j in range(int(d / 0.6)):
            P.append(box((0.6, 0.6, 0.02), o + V((-w / 2 + 0.3 + i * 0.6, -d / 2 + 0.3 + j * 0.6, -0.02)),
                         M("#f2efe8" if (i + j) % 2 else "#24262b", rough=0.4), bevel=0.0, name=name + "_tile"))
    P.append(box((w, 0.2, h), o + V((0, d / 2, 0)), M("#e8ddc8", rough=0.7), bevel=0.0, name=name + "_wallN"))
    P.append(box((0.2, d, h), o + V((-w / 2, 0, 0)), M("#e8ddc8", rough=0.7), bevel=0.0, name=name + "_wallW"))
    P.append(box((0.2, d, h), o + V((w / 2, 0, 0)), M("#e8ddc8", rough=0.7), bevel=0.0, name=name + "_wallE"))
    P.append(box((w, d, 0.1), o + V((0, 0, h)), M("#f4f2ec", rough=0.8), bevel=0.0, name=name + "_ceiling"))
    night = emit_mat(name + "_night", (0.12, 0.17, 0.32), 1.2)
    for k in range(4):
        P.append(box((2.6, 0.05, 1.4), o + V((-w / 2 + 2.2 + k * 3.3, d / 2 - 0.12, 1.0)), night, bevel=0.0, name=name + "_win"))
    P.append(box((w - 1, 0.25, 0.12), o + V((0, d / 2 - 0.2, 0.86)), M("#c8352f", rough=0.4), bevel=0.02, name=name + "_stripe"))
    P.append(box((7.0, 0.7, 1.05), o + V((1.5, -d / 2 + 2.0, 0)), M("#c8352f", rough=0.4), bevel=0.04, name=name + "_counter"))
    P.append(box((7.2, 0.8, 0.06), o + V((1.5, -d / 2 + 2.0, 1.05)), M("#e9e5dc", rough=0.3), bevel=0.02, name=name + "_countertop"))
    for k in range(7):
        x = o.x - 1.5 + k * 1.0
        P.append(cyl(0.04, 0.7, V((x, o.y - d / 2 + 2.75, o.z)), CHROME, seg=12, name=name + "_stoolpost"))
        P.append(cyl(0.2, 0.08, V((x, o.y - d / 2 + 2.75, o.z + 0.7)), M("#c8352f", rough=0.35), seg=20, name=name + "_stool"))
    P.append(box((1.2, 0.5, 0.5), o + V((4.2, -d / 2 + 2.0, 1.11)), GLASS_CLEAR, bevel=0.02, name=name + "_piecase"))
    for k in range(3):
        P.append(cyl(0.16, 0.06, o + V((3.85 + k * 0.35, -d / 2 + 2.0, 1.2)), M("#d9a050", rough=0.6), seg=16, name=name + "_pie"))
    for k in range(4):
        lt = emit_mat(name + "_pend", (1.0, 0.85, 0.6), 6.0)
        P.append(cyl(0.22, 0.25, o + V((-w / 2 + 2.2 + k * 3.3, d / 2 - 1.3, h - 0.9)), M("#c8352f", rough=0.4), seg=20, r2=0.06, name=name + "_shade"))
        P.append(ball(0.08, o + V((-w / 2 + 2.2 + k * 3.3, d / 2 - 1.3, h - 0.95)), lt, name=name + "_bulb", seg=12))
        light("POINT", o + V((-w / 2 + 2.2 + k * 3.3, d / 2 - 1.3, h - 1.1)), 120, col=(1.0, 0.82, 0.6), size=0.2, name=name + "_lamp")
    light("AREA", o + V((0, 0, h - 0.15)), 900, col=(1.0, 0.92, 0.8), size=w * 0.7, rot=(0, 0, 0), name=name + "_fill")
    return P


def bunk(at, yaw=0.0, name="bunk"):
    """a sleeper berth: mattress with blanket and pillow, back wall, curtain, small shelf and reading light (bed along X)"""
    o = V(at); P = []
    P.append(box((2.1, 1.0, 0.55), o, M("#3a3d44", rough=0.6), bevel=0.04, name=name + "_base"))
    P.append(box((2.0, 0.95, 0.16), o + V((0, 0, 0.55)), M("#dfe3ea", rough=0.8), bevel=0.06, name=name + "_mattress"))
    P.append(box((1.3, 0.97, 0.08), o + V((0.3, 0, 0.7)), M("#2f5d8a", rough=0.85), bevel=0.05, name=name + "_blanket"))
    P.append(box((0.45, 0.6, 0.14), o + V((-0.72, 0, 0.71)), M("#f4f4f0", rough=0.8), bevel=0.06, name=name + "_pillow"))
    P.append(box((2.4, 0.1, 2.1), o + V((0, 0.6, 0)), M("#5b4a3c", rough=0.7), bevel=0.02, name=name + "_wall"))
    P.append(box((2.4, 1.3, 0.1), o + V((0, 0.0, 2.05)), M("#4a4d55", rough=0.7), bevel=0.02, name=name + "_roof"))
    P.append(box((0.08, 1.2, 2.1), o + V((-1.2, 0, 0)), M("#4a4d55", rough=0.7), bevel=0.0, name=name + "_endA"))
    P.append(box((0.9, 0.25, 0.05), o + V((0.4, 0.45, 1.45)), M("#6b4a32", rough=0.6), bevel=0.01, name=name + "_shelf"))
    for k in range(5): P.append(box((0.05, 0.04, 0.6), o + V((1.15, -0.55 + k * 0.025, 0.7)), M("#8a2a2a", rough=0.9), bevel=0.0, rot=(0, 0, 0), name=name + "_curtain"))
    rl = emit_mat(name + "_rl", (1.0, 0.85, 0.6), 4.0)
    P.append(cyl(0.05, 0.05, o + V((-0.9, 0.5, 1.6)), rl, seg=12, rot=(90, 0, 0), name=name + "_readlamp"))
    light("POINT", o + V((-0.6, 0.2, 1.6)), 25, col=(1.0, 0.82, 0.6), size=0.1, name=name + "_rlight")
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def fuel_gauge(at, yaw=0.0, t_drop=None, name="gauge", v0=0.75, v1=0.72):
    """a round dash gauge (E..F) whose needle goes from v0 to v1 (0 = E, 1 = F) between t_drop=(t0, t1); faces -Y"""
    o = V(at); P = [cyl(0.32, 0.06, o, M("#16181c", rough=0.4), seg=40, rot=(90, 0, 0), name=name + "_bezel"),
                    cyl(0.28, 0.02, o + V((0, -0.035, 0)), emit_mat(name + "_face", (0.95, 0.95, 0.9), 0.8), seg=40, rot=(90, 0, 0), name=name + "_face")]
    for k in range(9):
        a = math.radians(-120 + k * 30)
        P.append(box((0.012, 0.01, 0.06 if k % 2 == 0 else 0.035), o + V((math.sin(a) * 0.23, -0.05, math.cos(a) * 0.23)), M("#1b1d22", rough=0.5),
                     bevel=0.0, rot=(0, math.degrees(a), 0), name=name + "_tick", origin="center"))
    P.append(text("E", o + V((-0.17, -0.05, -0.12)), 0.07, M("#c8352f", rough=0.5), font=FONT, name=name + "_E"))
    P.append(text("F", o + V((0.17, -0.05, -0.12)), 0.07, M("#1b1d22", rough=0.5), font=FONT, name=name + "_F"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    nd = box((0.014, 0.012, 0.22), V((0, 0, 0)), M("#e0401f", rough=0.3, emit=0.6), bevel=0.0, name=name + "_needle")
    piv = _link_empty(name + "_pivot", o + V((0, -0.06, 0)))
    nd.parent = piv; nd.location = (0, 0, 0)
    ang = lambda v: -120 + v * 240
    key(piv, -1, rot=(0, ang(v0), yaw)); 
    if t_drop: key(piv, t_drop[0], rot=(0, ang(v0), yaw)); key(piv, t_drop[1], rot=(0, ang(v1), yaw))
    return g, piv


def _link_empty(name, at):
    e = bpy.data.objects.new(name, None); rk.SC.collection.objects.link(e); e.location = at; return e


def bunk_heater(at, yaw=0.0, name="heater"):
    """a small diesel air heater: black box with a ducted outlet and a little controller dial"""
    o = V(at); P = [box((0.38, 0.16, 0.14), o, M("#1b1d22", rough=0.45), bevel=0.02, name=name),
                    cyl(0.04, 0.16, o + V((0.21, 0, 0.07)), M("#8a8f96", rough=0.4, metal=0.7), seg=12, rot=(0, 90, 0), name=name + "_duct"),
                    box((0.1, 0.02, 0.06), o + V((-0.1, -0.09, 0.05)), emit_mat(name + "_led", (1.0, 0.45, 0.1), 3.0), bevel=0.0, name=name + "_led")]
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def drum(at, col="#2f5d8a", name="drum"):
    """a 55-gallon steel drum"""
    o = V(at); P = [cyl(0.29, 0.88, o, M(col, rough=0.4, metal=0.4), seg=28, name=name)]
    for z in (0.29, 0.59): P.append(torus(0.295, 0.012, o + V((0, 0, z)), M(col, rough=0.35, metal=0.5), name=name + "_ring"))
    return P


# ------------------------------------------------------------------------------------------------ bananas & reefers (Dec 18, tl-banana)
GREEN_BANANA = (0.33, 0.55, 0.16); YELLOW_BANANA = (0.98, 0.82, 0.18); CHILLED_BANANA = (0.36, 0.33, 0.22)


def banana_mat(name="banana", col=GREEN_BANANA, turn=None, to=YELLOW_BANANA):
    """a banana peel material; turn=(t0, t1) changes its colour from col to `to` on cue (green -> yellow, or -> chilled grey)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.45
    inp = b.inputs["Base Color"]; inp.default_value = (*col, 1)
    if turn:
        fps = rk.SC.render.fps
        inp.keyframe_insert("default_value", frame=turn[0] * fps)
        inp.default_value = (*to, 1); inp.keyframe_insert("default_value", frame=turn[1] * fps)
    return m


def banana_bunch(at, m, n=6, yaw=0.0, size=1.0, name="bunch"):
    """a hand of bananas: n curved fingers (tubes) fanned from a crown, curving up at the tips, dark tips + stem"""
    o = V(at); k = size; P = []
    crown = ball(0.03 * k, o + V((0, 0, 0.03 * k)), M("#6a5a2a", rough=0.8), scale=(1.4, 1.0, 0.8), name=name + "_crown", seg=10); P.append(crown)
    P.append(cyl(0.014 * k, 0.06 * k, o + V((-0.03 * k, 0, 0.04 * k)), M("#5a4a2a", rough=0.8), seg=8, rot=(0, -70, 0), name=name + "_stem"))
    for i in range(n):
        a = math.radians((i - (n - 1) / 2) * 16); row = 1 if i % 2 else 0
        d = V((math.cos(a), math.sin(a), 0)); z0 = 0.03 * k + row * 0.025 * k
        pts = [o + V((0, 0, z0)) + d * 0.02 * k, o + V((0, 0, z0 + 0.02 * k)) + d * 0.11 * k, o + V((0, 0, z0 + 0.075 * k)) + d * 0.19 * k,
               o + V((0, 0, z0 + 0.15 * k)) + d * 0.22 * k]
        P.append(tube(pts, 0.021 * k, m, name=name + "_finger"))
        P.append(ball(0.006 * k, pts[-1] + V((0, 0, 0.003 * k)), M("#4a3a22", rough=0.8), name=name + "_tip", seg=6))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def banana_pallet(at, m, layers=6, top=True, name="bpallet", yaw=0.0):
    """a pallet of banana boxes (cardboard, open tops on the top layer show bunches)"""
    o = V(at); P = [box((1.2, 1.0, 0.14), o, M("#a88a5a", rough=0.8), bevel=0.01, name=name + "_pallet")]
    CB = M("#c9a46a", rough=0.85)
    for L in range(layers):
        for ix in range(2):
            for iy in range(2):
                P.append(box((0.56, 0.47, 0.24), o + V((-0.29 + ix * 0.58, -0.245 + iy * 0.49, 0.15 + L * 0.25)), CB, bevel=0.01, name=name + "_box"))
    if top:
        z = 0.15 + layers * 0.25
        for ix in range(2):
            for iy in range(2):
                P.append(banana_bunch(o + V((-0.35 + ix * 0.58, -0.25 + iy * 0.49, z - 0.02)), m, n=5, yaw=ix * 180 + iy * 25, size=1.3, name=name + "_bn"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def reefer_unit(at, yaw=0.0, temp="57°F", name="reefer"):
    """the refrigeration unit on a trailer's front wall, with a lit temperature display (faces -X of its own frame at yaw 0... i.e. it mounts on the front of a semi() trailer)"""
    o = V(at); P = [box((0.55, 2.3, 1.7), o, M("#e8e8e2", rough=0.5), bevel=0.06, name=name)]
    for k in range(6): P.append(box((0.02, 1.9, 0.05), o + V((0.28, 0, 0.35 + k * 0.17)), DARK, bevel=0.0, name=name + "_grille"))
    P.append(board(o + V((0.3, -0.55, 1.0)), 0.6, 0.32, [temp], bg="#0d1220", fg="#5ff07a", emit=1.6, depth=0.03, yaw=90, name=name + "_disp"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def trailer_interior(at, length=14.0, w=2.5, h=2.7, name="vanin"):
    """inside a reefer trailer (open at the -X end so a camera can look down it): ribbed white walls, a cold-air chute, blue light"""
    o = V(at); W = M("#e9eef2", rough=0.4, spec=0.5); P = []
    P.append(box((length, w, 0.06), o + V((length / 2, 0, -0.06)), M("#8a9096", rough=0.5, metal=0.4), bevel=0.0, name=name + "_floor"))
    for sy in (-1, 1): P.append(box((length, 0.06, h), o + V((length / 2, sy * w / 2, 0)), W, bevel=0.0, name=name + "_wall"))
    P.append(box((length, w, 0.06), o + V((length / 2, 0, h)), W, bevel=0.0, name=name + "_roof"))
    P.append(box((0.06, w, h), o + V((length, 0, 0)), W, bevel=0.0, name=name + "_front"))
    for k in range(int(length / 0.6)):
        for sy in (-1, 1): P.append(box((0.05, 0.04, h - 0.1), o + V((0.3 + k * 0.6, sy * (w / 2 - 0.04), 0.05)), M("#cfd6dc", rough=0.4, metal=0.4), bevel=0.0, name=name + "_rib"))
    P.append(box((length - 0.4, 0.5, 0.05), o + V((length / 2, 0, h - 0.08)), M("#c9d2da", rough=0.6), bevel=0.0, name=name + "_chute"))
    for k in range(4): light("AREA", o + V((1.5 + k * 3.4, 0, h - 0.15)), 45, col=(0.75, 0.88, 1.0), size=1.4, rot=(180, 0, 0), name=name + "_lamp")
    return P


def ripening_room(at, w=12.0, d=8.0, h=5.0, name="ripe"):
    """a sealed banana ripening room: insulated white walls, a roll-up door (at y=-d/2), ethylene pipe with nozzles, a wall display"""
    o = V(at); W = M("#dfe4e8", rough=0.6); P = []
    P.append(box((w, d, 0.05), o + V((0, 0, -0.05)), M("#9a9fa4", rough=0.6), bevel=0.0, name=name + "_floor"))
    P.append(box((w, 0.2, h), o + V((0, d / 2, 0)), W, bevel=0.0, name=name + "_back"))
    for sx in (-1, 1): P.append(box((0.2, d, h), o + V((sx * w / 2, 0, 0)), W, bevel=0.0, name=name + "_side"))
    P.append(box((w, d, 0.15), o + V((0, 0, h)), W, bevel=0.0, name=name + "_roof"))
    for sx in (-1, 1): P.append(box((w / 2 - 2.0, 0.2, h), o + V((sx * (w / 4 + 1.0), -d / 2, 0)), W, bevel=0.0, name=name + "_frontwall"))
    P.append(box((4.0, 0.2, 1.0), o + V((0, -d / 2, h - 1.0)), W, bevel=0.0, name=name + "_lintel"))
    pipe = M("#b8bec4", rough=0.3, metal=0.8)
    P.append(cyl(0.06, w - 1, o + V((-(w - 1) / 2, d / 2 - 0.6, h - 0.5)), pipe, seg=12, rot=(0, 90, 0), name=name + "_pipe"))
    nozzles = []
    for k in range(5):
        x = -w / 2 + 1.5 + k * (w - 3) / 4
        P.append(cyl(0.03, 0.2, o + V((x, d / 2 - 0.6, h - 0.72)), pipe, seg=8, name=name + "_nozzle")); nozzles.append(o + V((x, d / 2 - 0.6, h - 0.75)))
    for k in range(6):
        lt = box((2.2, 0.3, 0.06), o + V((-w / 2 + 1.6 + (k % 3) * (w - 3.2) / 2, -d / 4 + (k // 3) * d / 2, h - 0.12)), emit_mat(name + "_lt", (1.0, 0.95, 0.85), 6.0), bevel=0.0, name=name + "_light")
        P.append(lt)
        light("AREA", o + V((-w / 2 + 1.6 + (k % 3) * (w - 3.2) / 2, -d / 4 + (k // 3) * d / 2, h - 0.2)), 260, col=(1.0, 0.95, 0.88), size=2.2, rot=(180, 0, 0), name=name + "_lamp")
    return P, nozzles


def roll_door(at, w=4.0, h=4.0, t_close=None, name="rolldoor"):
    """a roll-up door that comes down between t_close=(t0, t1) (faces -Y)"""
    o = V(at); d = box((w, 0.08, h), o + V((0, 0, h)), M("#c8ccd0", rough=0.45, metal=0.5), bevel=0.0, name=name)
    for k in range(10): sl = box((w, 0.1, 0.03), o + V((0, -0.05, h + 0.2 + k * h / 10)), DARK, bevel=0.0, name=name + "_slat"); sl.parent = d; sl.matrix_parent_inverse = Matrix.Translation(d.location).inverted()
    if t_close:
        key(d, -1, loc=o + V((0, 0, h))); key(d, t_close[0], loc=o + V((0, 0, h))); key(d, t_close[1], loc=o + V((0, 0, 0)))
    return d


def produce_stand(at, m, w=2.4, name="produce"):
    """a supermarket produce table piled with bananas (material m) + a price sign"""
    o = V(at); P = [box((w, 1.1, 0.8), o, M("#6b4a32", rough=0.6), bevel=0.04, name=name),
                    box((w + 0.1, 1.2, 0.08), o + V((0, 0, 0.8)), M("#3a2a1e", rough=0.6), bevel=0.02, name=name + "_top")]
    for i in range(int(w / 0.3)):
        for j in range(3):
            P.append(banana_bunch(o + V((-w / 2 + 0.2 + i * 0.3, -0.35 + j * 0.35, 0.9 + (j % 2) * 0.04)), m, n=5, yaw=i * 37 + j * 71, size=1.4, name=name + "_bn"))
    g = group(name, P, at=o); return g


# ------------------------------------------------------------------------------------------------ city house move (Dec 19, tl-house)
def prism(w, d, h, at, m, name="prism"):
    """a gable roof block: base w (X) x d (Y) at `at` (bottom centre), ridge along Y at height h"""
    import bmesh
    o = V(at); bm = bmesh.new()
    pts = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (0, -d / 2, h), (-w / 2, d / 2, 0), (w / 2, d / 2, 0), (0, d / 2, h)]
    vs = [bm.verts.new(p) for p in pts]
    for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)): bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = rk._link(bpy.data.objects.new(name, me)); ob.location = o; ob.data.materials.append(m)
    return ob


def _sash(at, w, h, frame, name, lit=0.0):
    """a tall window facing -Y: white frame, dark glass (or warm lit), mullion cross, sill + crown"""
    o = V(at); F = M(frame, rough=0.5)
    gl = emit_mat(name + "_lit", (1.0, 0.82, 0.5), lit) if lit else GLASS
    P = [box((w + 0.16, 0.08, h + 0.16), o + V((0, 0, -0.08)), F, bevel=0.01, name=name + "_fr"),
         box((w, 0.04, h), o + V((0, -0.05, 0)), gl, bevel=0.0, name=name + "_gl"),
         box((0.05, 0.03, h), o + V((0, -0.08, 0)), F, bevel=0.0, name=name + "_mv"),
         box((w, 0.03, 0.05), o + V((0, -0.08, h * 0.55)), F, bevel=0.0, name=name + "_mh"),
         box((w + 0.34, 0.2, 0.08), o + V((0, -0.08, -0.14)), F, bevel=0.01, name=name + "_sill"),
         box((w + 0.4, 0.22, 0.16), o + V((0, -0.08, h + 0.08)), F, bevel=0.02, name=name + "_crown"),
         prism(w + 0.4, 0.22, 0.22, o + V((0, -0.08, h + 0.24)), F, name=name + "_ped")]
    return P


def victorian(at, yaw=0.0, body="#5e8fa8", trim="#f4efe2", accent="#c8352f", roof="#3a3d44", w=7.6, d=10.0, name="vic", lit=0.0, porch=True):
    """a two-storey San Francisco Italianate Victorian facing -Y at yaw 0: clapboard walls, a two-storey angled bay window,
    tall sash windows with crowns, corner boards, a bracketed cornice, a gable roof with fish-scale band and finial,
    and a front porch with columns (porch=False when it rides on a truck). Origin = bottom centre of the walls."""
    o = V(at); P = []; B = M(body, rough=0.6); T = M(trim, rough=0.5); A = M(accent, rough=0.45); R = M(roof, rough=0.7)
    H1, H2 = 3.3, 3.1; H = H1 + H2
    P.append(box((w, d, H), o, B, bevel=0.02, name=name + "_walls"))
    P.append(box((w + 0.12, d + 0.12, 0.7), o + V((0, 0, -0.7)), M("#8d8a83", rough=0.8), bevel=0.02, name=name + "_base"))
    for k in range(int(H / 0.22)):        # clapboard shadow lines on the front + sides
        z = o.z + 0.2 + k * 0.22
        P.append(box((w + 0.01, 0.012, 0.025), V((o.x, o.y - d / 2 - 0.006, z)), M("#000000", rough=0.9) if False else M(body, rough=0.75, spec=0.1), bevel=0.0, name=name + "_clap"))
        for sx in (-1, 1): P.append(box((0.012, d + 0.01, 0.025), V((o.x + sx * (w / 2 + 0.006), o.y, z)), M(body, rough=0.75, spec=0.1), bevel=0.0, name=name + "_clap"))
    for sx in (-1, 1):                    # corner boards
        for sy in (-1, 1): P.append(box((0.22, 0.22, H), V((o.x + sx * w / 2, o.y + sy * d / 2, o.z)), T, bevel=0.01, name=name + "_corner"))
    P.append(box((w + 0.3, d + 0.3, 0.2), o + V((0, 0, H1 - 0.05)), T, bevel=0.02, name=name + "_belt"))
    P.append(box((w + 0.9, d + 0.9, 0.42), o + V((0, 0, H)), T, bevel=0.03, name=name + "_cornice"))
    for k in range(9):                    # cornice brackets
        P.append(box((0.16, 0.36, 0.42), V((o.x - w / 2 + 0.3 + k * (w - 0.6) / 8, o.y - d / 2 - 0.25, o.z + H - 0.38)), A, bevel=0.02, name=name + "_brk"))
    # gable roof (ridge along Y), front gable face with fish-scale band + round vent + finial
    rh = w * 0.42
    P.append(prism(w + 0.9, d + 0.9, rh, o + V((0, 0, H + 0.42)), R, name=name + "_roof"))
    tri = prism(w - 0.4, 0.1, rh * 0.86, o + V((0, -d / 2 - 0.42, H + 0.42)), B, name=name + "_gable"); P.append(tri)
    for k in range(5):
        z = o.z + H + 0.6 + k * rh * 0.15; half = (w - 0.4) / 2 * (1 - (k * rh * 0.15 + 0.18) / (rh * 0.86))
        for j in range(max(1, int(half * 2 / 0.3))):
            P.append(ball(0.15, V((o.x - half + 0.15 + j * 0.3, o.y - d / 2 - 0.5, z)), A if k % 2 else T, scale=(1, 0.25, 0.8), name=name + "_scale", seg=10))
    P.append(cyl(0.38, 0.08, o + V((0, -d / 2 - 0.5, H + 0.42 + rh * 0.45)), T, rot=(90, 0, 0), seg=24, name=name + "_vent"))
    P.append(cyl(0.28, 0.1, o + V((0, -d / 2 - 0.53, H + 0.42 + rh * 0.45)), GLASS, rot=(90, 0, 0), seg=24, name=name + "_ventgl"))
    P.append(cyl(0.05, 0.9, o + V((0, -d / 2 - 0.45, H + 0.42 + rh * 0.86)), A, seg=8, name=name + "_finial"))
    P.append(ball(0.14, o + V((0, -d / 2 - 0.45, H + 0.42 + rh * 0.86 + 0.9)), M("#d8a93a", rough=0.3, metal=0.8), name=name + "_knob"))
    # chimney
    P.append(box((0.7, 0.9, 2.0), o + V((w * 0.22, d * 0.2, H + rh * 0.5)), M("#8a4a3a", rough=0.85), bevel=0.02, name=name + "_chim"))
    # two-storey angled bay on the left half of the front
    bx = o.x - w * 0.2; by = o.y - d / 2; bw = w * 0.46; bd = 0.9
    P.append(box((bw * 0.62, bd, H - 0.3), V((bx, by - bd / 2, o.z + 0.15)), B, bevel=0.02, name=name + "_bay"))
    for sx in (-1, 1):
        s = box((0.95, 0.12, H - 0.3), V((bx + sx * (bw * 0.31 + 0.2), by - bd * 0.45, o.z + 0.15)), B, bevel=0.02, rot=(0, 0, sx * 45), name=name + "_bayside"); P.append(s)
    for z0 in (0.75, H1 + 0.55):
        P += _sash(V((bx, by - bd - 0.02, o.z + z0)), 0.95, 1.9, trim, name + "_baywin", lit)
        for sx in (-1, 1):
            g = _sash(V((0, 0, 0)), 0.45, 1.8, trim, name + "_bayside_w", lit)
            grp = group(name + "_bsw", g, at=V((0, 0, 0))); grp.location = V((bx + sx * (bw * 0.31 + 0.24), by - bd * 0.45 - 0.1, o.z + z0 + 0.05)); grp.rotation_euler.z = math.radians(sx * 45); P.append(grp)
    P.append(box((bw * 0.62 + 1.2, bd + 0.4, 0.3), V((bx, by - bd / 2, o.z + H - 0.15)), T, bevel=0.02, name=name + "_baycap"))
    # right half: door (ground) + window (upper)
    dx = o.x + w * 0.24
    P.append(box((1.3, 0.1, 2.5), V((dx, by - 0.06, o.z + 0.1)), M("#6a3424", rough=0.45, spec=0.5), bevel=0.02, name=name + "_door"))
    for k in range(2): P.append(box((0.42, 0.04, 0.8), V((dx - 0.28 + k * 0.56, by - 0.12, o.z + 1.4)), GLASS, bevel=0.0, name=name + "_doorgl"))
    P.append(box((1.9, 0.16, 0.25), V((dx, by - 0.1, o.z + 2.65)), T, bevel=0.02, name=name + "_doorhead"))
    P.append(box((0.9, 0.04, 0.4), V((dx, by - 0.12, o.z + 2.95)), emit_mat(name + "_transom", (1.0, 0.8, 0.45), 1.2 + lit), bevel=0.0, name=name + "_transom"))
    P += _sash(V((dx, by - 0.02, o.z + H1 + 0.55)), 1.0, 1.9, trim, name + "_upwin", lit)
    for k in range(3):                    # side windows
        for z0 in (0.75, H1 + 0.55):
            g = _sash(V((0, 0, 0)), 0.9, 1.8, trim, name + "_sidewin", lit); grp = group(name + "_sw", g, at=V((0, 0, 0)))
            grp.location = V((o.x - w / 2 - 0.02, o.y - d / 2 + 2.2 + k * 2.6, o.z + z0)); grp.rotation_euler.z = math.radians(-90); P.append(grp)
            g = _sash(V((0, 0, 0)), 0.9, 1.8, trim, name + "_sidewin", lit); grp = group(name + "_sw", g, at=V((0, 0, 0)))
            grp.location = V((o.x + w / 2 + 0.02, o.y - d / 2 + 2.2 + k * 2.6, o.z + z0)); grp.rotation_euler.z = math.radians(90); P.append(grp)
    if porch:
        P.append(box((2.6, 1.8, 0.7), V((dx, by - 0.9, o.z - 0.7)), M("#8d8a83", rough=0.8), bevel=0.02, name=name + "_stoop"))
        for k in range(3): P.append(box((1.6, 0.4, 0.23), V((dx, by - 2.0 - k * 0.4, o.z - 0.7 + 0.46 - k * 0.23)), T, bevel=0.01, name=name + "_step"))
        for sx in (-1, 1): P.append(cyl(0.1, 2.7, V((dx + sx * 1.1, by - 1.6, o.z)), T, seg=16, name=name + "_col"))
        P.append(box((2.7, 1.8, 0.25), V((dx, by - 0.9, o.z + 2.7)), T, bevel=0.02, name=name + "_porchroof"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return g


def row_house(at, w=6.4, h=8.2, d=10.0, col="#e8d8b0", trim="#f4efe2", yaw=0.0, name="row", lit=0.0, seed=1):
    """a flat-front San Francisco row house facing -Y: bay window column, garage door, cornice with brackets, stoop"""
    r = random.Random(seed); o = V(at); P = []; B = M(col, rough=0.6); T = M(trim, rough=0.5)
    P.append(box((w, d, h), o + V((0, d / 2, 0)), B, bevel=0.02, name=name))
    P.append(box((w + 0.5, 0.7, 0.45), o + V((0, -0.2, h - 0.1)), T, bevel=0.03, name=name + "_cornice"))
    for k in range(6): P.append(box((0.14, 0.4, 0.4), V((o.x - w / 2 + 0.4 + k * (w - 0.8) / 5, o.y - 0.25, o.z + h - 0.5)), T, bevel=0.01, name=name + "_brk"))
    bx = o.x - w * 0.2
    P.append(box((w * 0.45, 0.8, h - 3.4), V((bx, o.y - 0.4, o.z + 2.9)), B, bevel=0.02, name=name + "_bay"))
    for z0 in (3.4, 5.9): P += _sash(V((bx, o.y - 0.82, o.z + z0)), 1.2, 1.7, trim, name + "_win", lit if r.random() < 0.5 else 0.0)
    P += _sash(V((o.x + w * 0.27, o.y - 0.02, o.z + 5.9)), 0.9, 1.7, trim, name + "_win2", lit if r.random() < 0.5 else 0.0)
    P += _sash(V((o.x + w * 0.27, o.y - 0.02, o.z + 3.4)), 0.9, 1.7, trim, name + "_win3", 0.0)
    P.append(box((2.6, 0.1, 2.4), V((bx, o.y - 0.05, o.z)), M(r.choice(["#3a3d44", "#6a3424", "#2f4a5a"]), rough=0.5), bevel=0.02, name=name + "_garage"))
    for k in range(5): P.append(box((2.5, 0.12, 0.03), V((bx, o.y - 0.06, o.z + 0.3 + k * 0.45)), M("#222428", rough=0.5), bevel=0.0, name=name + "_gline"))
    P.append(box((1.1, 0.1, 2.3), V((o.x + w * 0.27, o.y - 0.05, o.z + 0.5)), M(r.choice(["#c8352f", "#1d2a44", "#2f6a4a", "#d8a93a"]), rough=0.45), bevel=0.02, name=name + "_door"))
    for k in range(3): P.append(box((1.3, 0.35, 0.17), V((o.x + w * 0.27, o.y - 0.25 - k * 0.35, o.z + 0.34 - k * 0.17)), CONCRETE, bevel=0.01, name=name + "_step"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return g


def sidewalk(at, length, width=3.2, axis="x", name="walk", curb=-1):
    o = V(at); P = []
    sz = (length, width, 0.16) if axis == "x" else (width, length, 0.16)
    P.append(box(sz, o, M("#b9b5aa", rough=0.8), bevel=0.02, name=name))
    n = int(length / 1.6)
    for k in range(n):
        off = -length / 2 + k * 1.6
        P.append(box((0.02, width, 0.005) if axis == "x" else (width, 0.02, 0.005), o + (V((off, 0, 0.16)) if axis == "x" else V((0, off, 0.16))), M("#8f8b82", rough=0.9), bevel=0.0, name=name + "_seam"))
    P.append(box((length, 0.22, 0.2) if axis == "x" else (0.22, length, 0.2), o + (V((0, curb * width / 2, 0)) if axis == "x" else V((curb * width / 2, 0, 0))), M("#cfccc4", rough=0.7), bevel=0.02, name=name + "_curb"))
    return P


def parking_meter(at, col="#3a3d44", name="meter"):
    o = V(at); P = [cyl(0.05, 1.05, o, M("#5a5d64", rough=0.4, metal=0.7), seg=12, name=name + "_post"),
                    box((0.26, 0.2, 0.42), o + V((0, 0, 1.05)), PAINT(col), bevel=0.05, name=name + "_head"),
                    box((0.16, 0.02, 0.1), o + V((0, -0.105, 1.28)), emit_mat(name + "_scr", (0.4, 1.0, 0.5), 1.2), bevel=0.0, name=name + "_scr"),
                    ball(0.13, o + V((0, 0, 1.47)), PAINT(col), scale=(1, 0.75, 0.6), name=name + "_dome")]
    return group(name, P, at=o)


def street_lamp(at, h=7.5, yaw=0.0, lit=False, name="lamp"):
    """a cobra-head street light; the arm reaches +X at yaw 0"""
    o = V(at); G = M("#6a6e76", rough=0.35, metal=0.7)
    P = [cyl(0.12, h, o, G, seg=16, r2=0.08, name=name + "_pole"), box((2.2, 0.12, 0.12), o + V((1.1, 0, h - 0.1)), G, bevel=0.02, name=name + "_arm"),
         box((0.8, 0.36, 0.2), o + V((2.2, 0, h - 0.25)), G, bevel=0.06, name=name + "_head"),
         box((0.6, 0.26, 0.03), o + V((2.2, 0, h - 0.27)), emit_mat(name + "_bulb", (1.0, 0.85, 0.6), 12.0 if lit else 0.8), bevel=0.0, name=name + "_bulb")]
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return g


def city_bus(at, yaw=0.0, col="#c8352f", sign="DETOUR", name="bus"):
    """a 12 m city bus (front +X) with a lit destination sign"""
    o = V(at); P = []; C = PAINT(col); W_ = PAINT("#f4f2ec")
    P.append(box((12.0, 2.55, 2.4), o + V((0, 0, 0.45)), W_, bevel=0.18, name=name + "_body", seg=4))
    P.append(box((12.02, 2.57, 0.7), o + V((0, 0, 0.45)), C, bevel=0.15, name=name + "_skirt", seg=4))
    for sy in (-1, 1):
        for k in range(7): P.append(box((1.35, 0.03, 1.0), o + V((-5.0 + k * 1.55, sy * 1.28, 1.55)), GLASS, bevel=0.0, name=name + "_win"))
    P.append(box((0.04, 2.3, 1.3), o + V((6.0, 0, 1.4)), GLASS, bevel=0.0, name=name + "_ws"))
    P.append(board(o + V((6.05, 0, 2.55)), 2.0, 0.32, [sign], yaw=-90, bg="#111215", fg="#ffb21a", emit=2.5, depth=0.02, name=name + "_dest"))
    hl = emit_mat(name + "_hl", (1, 0.95, 0.85), 6.0)
    for sy in (-0.9, 0.9): P.append(box((0.05, 0.3, 0.16), o + V((6.0, sy, 0.75)), hl, bevel=0.01, name=name + "_hl"))
    for ax in (4.0, -3.6):
        for sy in (-1, 1): P += wheel(o + V((ax, sy * 1.15, 0.5)), r=0.5, w=0.3, name=name + "_w")
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return g


def dog(at, col="#c98a4a", yaw=0.0, name="dog"):
    """a small cartoon dog facing +X; returns (root, legs) - key root to walk it, legs bob via scene"""
    o = V(at); C = M(col, rough=0.7); P = []
    P.append(ball(0.2, o + V((0, 0, 0.36)), C, scale=(1.6, 0.85, 0.85), name=name + "_body"))
    P.append(ball(0.15, o + V((0.34, 0, 0.55)), C, scale=(1.1, 0.95, 1.0), name=name + "_head"))
    P.append(ball(0.07, o + V((0.48, 0, 0.52)), M("#e8d2b0", rough=0.7), scale=(1.3, 0.9, 0.8), name=name + "_snout"))
    P.append(ball(0.03, o + V((0.56, 0, 0.55)), M("#111111", rough=0.3), name=name + "_nose"))
    for sy in (-1, 1):
        P.append(ball(0.06, o + V((0.3, sy * 0.1, 0.68)), M("#5a3a22", rough=0.7), scale=(0.6, 0.6, 1.4), name=name + "_ear"))
        P.append(ball(0.022, o + V((0.44, sy * 0.06, 0.6)), M("#111111", rough=0.2), name=name + "_eye"))
    legs = []
    for lx in (0.2, -0.22):
        for sy in (-1, 1):
            l = cyl(0.04, 0.3, o + V((lx, sy * 0.09, 0.0)), C, seg=8, name=name + "_leg"); P.append(l); legs.append(l)
    P.append(cyl(0.025, 0.28, o + V((-0.32, 0, 0.42)), C, rot=(0, -55, 0), seg=8, name=name + "_tail"))
    P.append(box((0.04, 0.24, 0.04), o + V((0.24, 0, 0.5)), M("#c8352f", rough=0.5), bevel=0.0, name=name + "_collar"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return g, legs


def house_rig(at, yaw=0.0, cab="#f2c230", house=None, name="hrig"):
    """the house-move rig: a heavy-haul tractor (front +X) towing a steel beam frame on two multi-wheel dollies.
    The house (victorian(..., porch=False)) is parented onto the beams, its front facing -Y. Returns dict(root, house_at)."""
    o = V(at); P = []; CAB = PAINT(cab); ST = M("#3a3d44", rough=0.4, metal=0.6); YL = M("#f2c230", rough=0.4, metal=0.3)
    cx = o.x
    P.append(box((6.6, 1.1, 0.4), V((cx + 1.8, o.y, o.z + 0.75)), DARK, bevel=0.01, name=name + "_frame"))
    P.append(box((2.1, 2.5, 2.35), V((cx + 2.3, o.y, o.z + 1.05)), CAB, bevel=0.12, name=name + "_cab", seg=4))
    P.append(box((1.3, 2.25, 0.6), V((cx + 2.3, o.y, o.z + 3.38)), CAB, bevel=0.15, name=name + "_roof", seg=4))
    P.append(box((2.0, 2.15, 1.35), V((cx + 4.2, o.y, o.z + 1.0)), CAB, bevel=0.18, name=name + "_hood", seg=4))
    P.append(box((0.08, 1.35, 1.1), V((cx + 5.22, o.y, o.z + 1.08)), CHROME, bevel=0.03, name=name + "_grille"))
    for k in range(7): P.append(box((0.03, 1.25, 0.04), V((cx + 5.27, o.y, o.z + 1.18 + k * 0.13)), DARK, bevel=0.0, name=name + "_slat"))
    P.append(box((0.4, 2.5, 0.4), V((cx + 5.35, o.y, o.z + 0.5)), CHROME, bevel=0.06, name=name + "_bumper"))
    P.append(box((0.05, 2.15, 1.0), V((cx + 3.36, o.y, o.z + 2.05)), GLASS, bevel=0.0, rot=(0, -12, 0), name=name + "_ws"))
    for sy in (-1, 1):
        P.append(box((0.05, 0.02, 0.95), V((cx + 2.9, o.y + sy * 1.26, o.z + 2.0)), GLASS, bevel=0.0, name=name + "_sidewin"))
        P.append(cyl(0.12, 2.8, V((cx + 1.1, o.y + sy * 1.0, o.z + 1.7)), CHROME, seg=20, name=name + "_stack"))
        P.append(cyl(0.36, 1.4, V((cx + 1.9, o.y + sy * 1.08, o.z + 0.62)), CHROME, rot=(0, 90, 0), seg=32, name=name + "_tank"))
        P.append(box((0.08, 0.05, 0.5), V((cx + 3.4, o.y + sy * 1.55, o.z + 2.1)), CHROME, bevel=0.01, name=name + "_mirror"))
        for ax in (cx + 4.4, cx - 0.3, cx + 0.95): P += wheel(V((ax, o.y + sy * 1.04, o.z + 0.52)), name=name + "_cw")
    amb = emit_mat(name + "_amber", (1.0, 0.55, 0.05), 8.0)
    P.append(box((0.3, 1.8, 0.16), V((cx + 2.3, o.y, o.z + 3.98)), amb, bevel=0.03, name=name + "_bar"))
    P.append(board(V((cx + 5.45, o.y, o.z + 1.9)), 2.4, 0.5, ["OVERSIZE LOAD"], yaw=-90, bg="#f2c230", fg="#111111", depth=0.02, name=name + "_sign"))
    # tow bar + beam frame + dollies
    P.append(box((2.2, 0.3, 0.3), V((cx - 1.2, o.y, o.z + 0.9)), ST, bevel=0.0, name=name + "_tow"))
    L = 13.0; x1 = cx - 2.3; x0 = x1 - L; zb = 1.15
    for sy in (-2.4, 2.4): P.append(box((L, 0.4, 0.55), V(((x0 + x1) / 2, o.y + sy, o.z + zb)), M("#6a3a1e", rough=0.5, metal=0.5), bevel=0.02, name=name + "_beam"))
    for k in range(6): P.append(box((0.4, 6.0, 0.35), V((x0 + 0.8 + k * (L - 1.6) / 5, o.y, o.z + zb + 0.55)), ST, bevel=0.01, name=name + "_cross"))
    for dxc in (x0 + 2.2, x1 - 2.2):
        P.append(box((3.0, 5.2, 0.4), V((dxc, o.y, o.z + 0.75)), YL, bevel=0.03, name=name + "_dolly"))
        for ax in (dxc - 0.9, dxc + 0.9):
            for sy in (-2.2, -1.3, 1.3, 2.2): P += wheel(V((ax, o.y + sy, o.z + 0.38)), r=0.38, w=0.3, name=name + "_dw")
        for sy in (-1.6, 1.6): P.append(cyl(0.16, 0.55, V((dxc, o.y + sy, o.z + 1.0)), CHROME, seg=16, name=name + "_ram"))
    for sy in (-1, 1):
        P.append(box((0.06, 0.5, 0.5), V((x0 - 0.1, o.y + sy * 2.6, o.z + 1.6)), M("#ff3b1f", rough=0.6, emit=0.4), bevel=0.0, name=name + "_flag"))
    root = group(name, P, at=o)
    hat = V(((x0 + x1) / 2, o.y, o.z + zb + 0.9 + 0.7))
    if house is not None:
        house.location = hat
        house.parent = root; house.matrix_parent_inverse = Matrix.Translation(o).inverted()
    root.rotation_euler.z = math.radians(yaw)
    return dict(root=root, house_at=hat)


def bucket_truck(at, yaw=0.0, col="#f4f2ec", boom=(0.0, 0.0), t_boom=None, name="bucket"):
    """a utility bucket truck (front +X): the boom pivots up from boom[0] to boom[1] degrees over t_boom=(t0,t1).
    Returns dict(root, bucket) (bucket = the basket empty to parent a worker to)"""
    o = V(at); P = []; C = PAINT(col)
    P.append(box((2.2, 2.3, 2.0), o + V((2.6, 0, 0.6)), C, bevel=0.12, name=name + "_cab", seg=4))
    P.append(box((0.04, 2.0, 0.9), o + V((3.72, 0, 1.6)), GLASS, bevel=0.0, rot=(0, -10, 0), name=name + "_ws"))
    P.append(box((5.2, 2.4, 1.2), o + V((-1.4, 0, 0.6)), C, bevel=0.06, name=name + "_bed"))
    for k in range(4): P.append(box((1.1, 0.04, 0.9), o + V((-3.4 + k * 1.3, -1.22, 0.75)), M("#d9d6cc", rough=0.5), bevel=0.01, name=name + "_bin"))
    P.append(box((0.3, 2.0, 0.12), o + V((2.6, 0, 2.65)), emit_mat(name + "_amb", (1.0, 0.55, 0.05), 8.0), bevel=0.02, name=name + "_bar"))
    for ax in (2.8, -2.4):
        for sy in (-1, 1): P += wheel(o + V((ax, sy * 1.05, 0.5)), name=name + "_w")
    tur = cyl(0.45, 0.5, o + V((-1.0, 0, 1.8)), M("#3a3d44", rough=0.4, metal=0.6), seg=24, name=name + "_turret"); P.append(tur)
    piv = rk._link(bpy.data.objects.new(name + "_piv", None)); piv.location = o + V((-1.0, 0, 2.3))
    arm = box((6.5, 0.36, 0.36), V((0, 0, 0)), M("#f4f2ec", rough=0.4), bevel=0.04, name=name + "_arm"); arm.parent = piv; arm.location = (3.25, 0, -0.18)
    bk = box((0.95, 0.95, 1.0), V((0, 0, 0)), M("#f2c230", rough=0.45), bevel=0.04, name=name + "_basket"); bk.parent = piv; bk.location = (6.6, 0, -0.5)
    piv.rotation_mode = "XYZ"; piv.rotation_euler = (0, -math.radians(boom[0]), 0)
    if t_boom:
        key(piv, -1, rot=(0, -boom[0], 0)); key(piv, t_boom[0], rot=(0, -boom[0], 0)); key(piv, t_boom[1], rot=(0, -boom[1], 0))
    P.append(piv)
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return dict(root=g, piv=piv, basket=bk)


def paper_stack(at, n=12, col="#f4f2ec", name="papers", seed=3):
    r = random.Random(seed); o = V(at); P = []
    for k in range(n):
        P.append(box((0.3, 0.4, 0.012), o + V((r.uniform(-0.02, 0.02), r.uniform(-0.02, 0.02), k * 0.013)), M(col, rough=0.8), bevel=0.0, rot=(0, 0, r.uniform(-6, 6)), name=name))
    return P


def stamp_mark(at, word="APPROVED", col="#c8352f", yaw=0.0, name="stampmk"):
    """a rubber-stamp mark lying flat (text faces up); key its scale to 'stamp' it on"""
    o = V(at)
    t = text(word, o, 0.06, M(col, rough=0.6, emit=0.2), font=FONT, name=name, rot=(0, 0, yaw), extrude=0.001)
    return t


# ------------------------------------------------------------------------------------------------ high plains wind (Dec 19, tl-wind)
def snow_fence(at, length=60.0, h=3.0, yaw=0.0, name="sfence"):
    """a Wyoming snow fence: tall leaning timber frames with horizontal slats (faces -Y at yaw 0)"""
    o = V(at); W = M("#6a5038", rough=0.9); P = []
    n = int(length / 4)
    for k in range(n + 1):
        x = -length / 2 + k * 4
        P.append(box((0.12, 0.12, h * 1.05), o + V((x, 0, 0)), W, bevel=0.0, rot=(-12, 0, 0), name=name + "_post"))
        P.append(box((0.1, 0.1, h * 0.9), o + V((x, 0.9, 0)), W, bevel=0.0, rot=(30, 0, 0), name=name + "_brace"))
    for j in range(8):
        z = 0.5 + j * (h - 0.6) / 7
        P.append(box((length, 0.04, 0.16), o + V((0, -math.sin(math.radians(12)) * z, z)), M("#7a5c40", rough=0.9), bevel=0.0, rot=(-12, 0, 0), name=name + "_slat"))
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw); return g


def vms_gantry(at, span=16.0, lines=("CLOSED TO", "LIGHT TRUCKS"), yaw=0.0, name="vms", lit=True):
    """an overhead electronic message sign on a truss across the road (faces -Y at yaw 0); returns dict(root, face)"""
    o = V(at); G = M("#8a8f96", rough=0.4, metal=0.8); P = []
    for sx in (-1, 1):
        P.append(cyl(0.22, 7.2, o + V((sx * span / 2, 0, 0)), G, seg=16, name=name + "_leg"))
    for dz in (6.2, 7.0):
        for dy in (-0.3, 0.3): P.append(box((span, 0.12, 0.12), o + V((0, dy, dz)), G, bevel=0.0, name=name + "_chord"))
    for k in range(16):
        P.append(box((0.06, 0.06, 1.1), o + V((-span / 2 + k * span / 15, -0.3, 6.15)), G, bevel=0.0, rot=(0, 35 if k % 2 else -35, 0), name=name + "_web"))
    P.append(box((7.4, 0.5, 2.4), o + V((0, -0.7, 5.6)), M("#1b1d22", rough=0.4), bevel=0.04, name=name + "_box"))
    face = board(o + V((0, -0.98, 5.65)), 7.0, 2.1, list(lines), bg="#07080a", fg="#ffb21a", emit=3.2 if lit else 0.0, depth=0.02, frame="#1b1d22", name=name + "_face")
    P.append(face)
    g = group(name, P, at=o); g.rotation_euler.z = math.radians(yaw)
    return dict(root=g, face=face)


def tumbleweed(at, r=0.5, name="tumble", seed=1):
    rr = random.Random(seed); o = V(at); m = M("#a8875a", rough=0.95); P = []
    for k in range(9):
        a = rr.uniform(0, math.pi); b = rr.uniform(0, 2 * math.pi)
        P.append(torus(r * rr.uniform(0.7, 1.0), 0.025, o + V((0, 0, r)), m, rot=(math.degrees(a), 0, math.degrees(b)), name=name + "_ring"))
    return group(name, P, at=o + V((0, 0, r)))


def wind_arrow(at, length=3.0, col=(0.75, 0.9, 1.0), name="windarrow", emit=2.2):
    """a glowing arrow pointing +X (key its location to stream it)"""
    o = V(at); m = emit_mat(name + "_m", col, emit)
    P = [cyl(0.06, length, o, m, rot=(0, 90, 0), seg=10, name=name + "_shaft"),
         cyl(0.2, 0.5, o + V((length, 0, 0)), m, r2=0.0, rot=(0, 90, 0), seg=14, name=name + "_head")]
    return group(name, P, at=o)


def mesa(at, w=120.0, d=60.0, h=25.0, col="#b07a50", name="mesa", seed=1):
    """a far flat-topped butte (layered bands)"""
    rr = random.Random(seed); o = V(at); P = []
    for k in range(4):
        P.append(box((w * (1 - k * 0.06), d * (1 - k * 0.06), h / 4 + 0.1), o + V((0, 0, k * h / 4)), M(["#a86f48", "#c08a5c", "#9a6440", "#b98256"][(k + seed) % 4], rough=0.95), bevel=1.5, name=name))
    return P


def flag_pole(at, col="#c8352f", t0=0.0, t1=60.0, name="flag"):
    """a pole with a flag snapping in the wind (keyed flutter)"""
    o = V(at); P = [cyl(0.06, 8.0, o, M("#c9ccd2", rough=0.3, metal=0.8), seg=10, name=name + "_pole")]
    piv = rk._link(bpy.data.objects.new(name + "_piv", None)); piv.location = o + V((0, 0, 7.4)); piv.rotation_mode = "XYZ"
    f = box((1.8, 0.03, 1.0), V((0, 0, 0)), M(col, rough=0.6, emit=0.1), bevel=0.0, name=name + "_cloth", origin="center"); f.parent = piv; f.location = (0.9, 0, 0)
    k = 0; t = t0
    while t < t1:
        key(piv, t, rot=(0, (6 if k % 2 else -6), (14 if k % 2 else -10))); t += 0.18; k += 1
    P.append(piv)
    return group(name, P, at=o)


def freight_load(at, length=13.0, name="load", seed=2):
    """pallets of boxed freight filling a trailer floor (local +X along the trailer)"""
    rr = random.Random(seed); o = V(at); P = []
    n = int(length / 1.3)
    for k in range(n):
        for sy in (-0.55, 0.55):
            hgt = rr.uniform(1.4, 1.9)
            P.append(box((1.1, 1.0, 0.14), o + V((-length / 2 + 0.65 + k * 1.3, sy, 0)), M("#8a6440", rough=0.8), bevel=0.0, name=name + "_pal"))
            P.append(box((1.08, 0.98, hgt), o + V((-length / 2 + 0.65 + k * 1.3, sy, 0.14)), M(rr.choice(["#c9a774", "#b8945e", "#d4b483"]), rough=0.8), bevel=0.02, name=name + "_box"))
            P.append(box((1.1, 1.0, 0.03), o + V((-length / 2 + 0.65 + k * 1.3, sy, 0.14 + hgt * 0.6)), M("#3f5f8a", rough=0.6), bevel=0.0, name=name + "_strap"))
    return P


def nyc_map(at, width=30.0, depth=0.5, cols=None, name="nyc"):
    """New York City's five boroughs (true shapes, kit/data/nyc-boroughs.json) as extruded 3D slabs lying flat, north = +Y, `width`
    metres west to east. -> dict(states={borough: object}, p=lambda lon, lat, up=0: world point on top of the land)."""
    import json as _j
    d = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "nyc-boroughs.json")))["boroughs"]
    o = V(at); lon0, lat0 = -73.98, 40.705; k = width / 0.56; ky = k / math.cos(math.radians(lat0)); out = {}
    cols = cols or {"Manhattan": "#4b6d9c", "Brooklyn": "#3c5a86", "Queens": "#5478a6", "Bronx": "#3f6090", "Staten Island": "#4a6a98"}
    for b, polys in d.items():
        cu = bpy.data.curves.new(f"{name}_{b}", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = depth / 2; cu.bevel_depth = 0.02
        for pts in polys:
            sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
            for j, (x, y) in enumerate(pts): sp.points[j].co = ((x - lon0) * k, (y - lat0) * ky, 0, 1)
        cu.materials.append(M(cols[b], rough=0.6)); ob = bpy.data.objects.new(f"{name}_{b}", cu)
        bpy.context.scene.collection.objects.link(ob); ob.location = o + V((0, 0, depth / 2)); out[b] = ob
    return dict(states=out, p=lambda lon, lat, up=0.0: o + V(((lon - lon0) * k, (lat - lat0) * ky, depth + 0.02 + up)))
