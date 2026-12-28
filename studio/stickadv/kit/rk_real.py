"""rk_real: the realism kit (owner, Dec 28: "extreme realism"). Import after rk_modern, then call realism(...) once:

    from rk_real import *
    realism(sky="day")                       # HDRI sky, procedural noise + dirt, AO, SSS, soft shadows, motion blur, grade
    fog(at, size, density)                   # volumetric light
    drive_rig(sem)                           # wheels spin, the body bounces / pitches / rolls from the root's own motion
    wheel_spray(sem, "dust"|"smoke"|"gravel"|"water", t0, t1)
    sim(...)                                 # Bullet rigid bodies, baked to STORY/physics.json (same motion on every machine)
    crumple(root, t, point, direction)       # metal folds in at the hit
    sparks / debris / smoke_burst / spill    # crash effects; spill = leaking liquid with a planar reflection
    face_zoom(t0, t1, person, "shocked")     # crash-zoom into the face with depth of field
    shake(t, amp, dur)                       # camera hit

Everything runs when the scene is finished (rk.HOOKS), so the root keys may come after these calls."""
import json, math, os, random
import bpy, bmesh
from mathutils import Vector as V, Matrix, Euler, noise as mnoise
import rk
from rk import key, light, fly, ball, box, group, _fcurves, _link
import char3d

HERE = os.path.dirname(os.path.abspath(__file__))
_SAMPLES = 1


def _frames():
    if char3d.FRAMES: return sorted(char3d.FRAMESET)
    return list(range(rk.SC.frame_start, rk.SC.frame_end + 2))


# ================================================================================================ the look
def realism(sky="day", sky_strength=1.0, sun_rot=None, blur=0.45, dirt=0.55, noise=1.0, ao=1.0, sun_soft=2.2, exposure=0.0):
    rk.REAL = True; char3d.LOGO_HATS = True
    sc = rk.SC; ee = sc.eevee
    for a, v in (("shadow_ray_count", 3), ("shadow_step_count", 10), ("shadow_resolution_scale", 1.0), ("fast_gi_distance", 6.0),
                 ("fast_gi_thickness_near", 0.4), ("volumetric_start", 0.2), ("volumetric_end", 140.0), ("volumetric_samples", 64),
                 ("volumetric_tile_size", "4"), ("use_volumetric_shadows", True), ("volumetric_shadow_samples", 8), ("clamp_volume_indirect", 4.0)):
        try: setattr(ee, a, v)
        except Exception: pass
    if blur:
        sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = blur; rk.BLUR = True
        try: sc.render.motion_blur_position = "START"       # START: a cut never smears two shots together
        except Exception: pass
        try: ee.motion_blur_steps = 2; ee.motion_blur_max = 48
        except Exception: pass
    try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = exposure   # film curve: bright skies and signs roll off instead of clipping
    except Exception as e: print("AgX skipped:", e)
    if sky: hdri(sky, sky_strength, sun_rot)
    rk.HOOKS.append(lambda: _materials(dirt, noise, ao))
    rk.HOOKS.append(lambda: _soft(sun_soft))


def hdri(name, strength=1.0, sun_rot=None):
    """a photographed sky (Poly Haven, CC0) that lights the scene; turned so its sun sits where the SUN lamp comes from"""
    w = rk.SC.world; nt = w.node_tree; bg = nt.nodes["Background"]
    img = bpy.data.images.load(os.path.join(HERE, "data", "hdri", name + ".hdr"), check_existing=True)
    ang = 0.0
    if sun_rot is not None:
        import numpy as np
        W, H = img.size; px = np.empty(W * H * 4, dtype=np.float32); img.pixels.foreach_get(px)
        lum = px.reshape(H, W, 4)[..., :3].sum(-1); y, x = np.unravel_index(lum.argmax(), lum.shape)
        d = Euler([math.radians(a) for a in sun_rot]).to_matrix() @ V((0, 0, 1))         # toward the lamp
        ang = ((x + 0.5) / W - 0.5) * 2 * math.pi + math.atan2(d.y, d.x) + math.pi
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, -ang)
    en = nt.nodes.new("ShaderNodeTexEnvironment"); en.image = img
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], en.inputs["Vector"])
    nt.links.new(en.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    for a, v in (("sun_threshold", 0.0),):
        try: setattr(w, a, v)
        except Exception: pass


def _soft(deg):
    for o in bpy.data.objects:
        if o.type != "LIGHT": continue
        try: o.data.use_shadow_jitter = True
        except Exception: pass
        if o.data.type == "SUN": o.data.angle = max(o.data.angle, math.radians(deg))
        elif o.data.type in ("POINT", "SPOT"): o.data.shadow_soft_size = max(o.data.shadow_soft_size, 0.12)


def _materials(dirt, noise, ao):
    """procedural noise (colour, roughness, bump), road dirt low on vehicles, ambient occlusion and subsurface scattering
    on every plain material of the scene; glowing, glass and picture materials are left alone"""
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.get("real") or m.name.startswith(("ink", "limb", "fx_")): continue
        nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
        if b is None: continue
        I = b.inputs; m["real"] = 1
        if I["Base Color"].is_linked or I["Roughness"].is_linked or I["Normal"].is_linked: continue
        ad = nt.animation_data
        if I["Emission Strength"].default_value > 0.35 or (ad and ad.action) or I["Alpha"].default_value < 1: continue
        col = tuple(I["Base Color"].default_value)[:3]; ro = I["Roughness"].default_value; me = I["Metallic"].default_value
        N = nt.nodes.new; Lk = nt.links.new
        def math_(op, a, c, clamp=False):
            n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
            for i, v in enumerate((a, c)):
                if hasattr(v, "links"): Lk(v, n.inputs[i])
                else: n.inputs[i].default_value = v
            return n.outputs[0]
        def mix(f, a, c, blend="MIX"):
            n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = blend; n.clamp_factor = True
            for i, v in ((0, f), (6, a), (7, c)):
                if hasattr(v, "links"): Lk(v, n.inputs[i])
                elif i == 0: n.inputs[0].default_value = v
                else: n.inputs[i].default_value = (*v[:3], 1)
            return n.outputs[2]
        tc = N("ShaderNodeTexCoord").outputs["Object"]
        def nz(scale, detail=4.0, rough=0.6):
            n = N("ShaderNodeTexNoise"); Lk(tc, n.inputs["Vector"]); n.inputs["Scale"].default_value = scale
            n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; return n.outputs[0]
        skin, cloth = m.name.startswith("skin_"), m.name.startswith("cloth_")
        if skin or cloth:
            fine = nz(90 if cloth else 40, 2.0)
            bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.16 if cloth else 0.03; bp.inputs["Distance"].default_value = 0.01
            Lk(fine, bp.inputs["Height"]); Lk(bp.outputs[0], I["Normal"])
            if skin:
                I["Subsurface Weight"].default_value = 0.45; I["Subsurface Radius"].default_value = (1.0, 0.38, 0.22); I["Subsurface Scale"].default_value = 0.05
                I["Emission Strength"].default_value = 0.05; I["Roughness"].default_value = 0.42
            else:
                I["Emission Strength"].default_value = 0.0
                try: I["Sheen Weight"].default_value = 0.25; I["Sheen Roughness"].default_value = 0.5
                except Exception: pass
            continue
        paint, chrome = ro < 0.4 and me < 0.6, me >= 0.6
        big, mid = nz(0.35, 5.0), nz(5.0, 6.0, 0.65)
        amt = noise * (0.10 if paint else 0.04 if chrome else 0.38)
        dark = tuple(c * (1 - amt) for c in col); lite = tuple(min(1, c * (1 + amt) + 0.01 * amt) for c in col)
        c = mix(math_("ADD", math_("MULTIPLY", big, 0.55), math_("MULTIPLY", mid, 0.45)), dark, lite)
        r_ = math_("ADD", ro - 0.5 * (0.10 if paint else 0.18), math_("MULTIPLY", mid, 0.10 if paint else 0.18), True)
        if paint and dirt:                         # road film: low on every panel, broken up by noise
            sep = N("ShaderNodeSeparateXYZ"); Lk(tc, sep.inputs[0])
            low = math_("SUBTRACT", 1.0, math_("DIVIDE", sep.outputs["Z"], 1.1), True)
            d = math_("MULTIPLY", math_("MULTIPLY", math_("POWER", low, 1.6), math_("MULTIPLY", mid, 1.7)), dirt, True)
            c = mix(d, c, (0.17, 0.125, 0.085)); r_ = math_("ADD", r_, math_("MULTIPLY", d, 0.6), True)
            try: I["Coat Weight"].default_value = 0.5; I["Coat Roughness"].default_value = 0.06
            except Exception: pass
        if ao:
            an = N("ShaderNodeAmbientOcclusion"); an.inputs["Distance"].default_value = 0.7; an.samples = 8
            k = math_("ADD", 1 - 0.6 * ao, math_("MULTIPLY", an.outputs["AO"], 0.6 * ao), True)
            cm = N("ShaderNodeCombineColor"); [Lk(k, cm.inputs[i]) for i in range(3)]
            c = mix(1.0, c, cm.outputs[0], "MULTIPLY")
        Lk(c, I["Base Color"]); Lk(r_, I["Roughness"])
        if not paint and not chrome:
            bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35 * noise; bp.inputs["Distance"].default_value = 0.03
            Lk(math_("ADD", nz(14.0, 8.0, 0.7), math_("MULTIPLY", mid, 0.6)), bp.inputs["Height"]); Lk(bp.outputs[0], I["Normal"])
            g = col[1] > col[0] * 1.15 and col[1] > col[2]               # leaves and grass let light through
            if g or min(col) > 0.6 or "snow" in m.name:
                I["Subsurface Weight"].default_value = 0.2; I["Subsurface Radius"].default_value = (0.5, 0.8, 0.25) if g else (0.6, 0.8, 1.0); I["Subsurface Scale"].default_value = 0.12


def fog(at, size=(120, 80, 14), density=0.006, col=(0.95, 0.93, 0.88), aniso=0.55, name="fx_fog"):
    """a volume box that catches the light: sun shafts, headlight cones, dusty air"""
    m = bpy.data.materials.new("fx_fog"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); p = nt.nodes.new("ShaderNodeVolumePrincipled")
    p.inputs["Color"].default_value = (*col, 1); p.inputs["Density"].default_value = density; p.inputs["Anisotropy"].default_value = aniso
    nt.links.new(p.outputs[0], o.inputs["Volume"])
    return box(size, V(at), m, bevel=0.0, name=name)


# ================================================================================================ camera
def shake(t, amp=0.12, dur=0.6): rk.SHAKES.append((t, amp, dur))


def flow(t0, t1, keys, lens=18, roll=0.0, into="cut", max_turn=190.0):
    """ONE unbroken camera for a whole scene (owner, Dec 28): it never stops and never cuts, it flies and swings from the thing being
    said to the next one. keys = [(t, eye, target[, lens]), ...]; eye / target are world points, or (anchor, offset) with
    anchor(t) -> point, so the camera can travel with a moving truck and then let go of it without a jump."""
    ks = [(k[0], k[1], k[2], k[3] if len(k) > 3 else lens) for k in keys]; T = [k[0] for k in ks]; n = len(ks)
    zero = lambda t: V((0, 0, 0))
    def split(e): return (e[0], V(e[1])) if isinstance(e, tuple) and callable(e[0]) else (zero, V(e))
    def track(col):
        an, of = zip(*[split(k[col]) for k in ks])
        # offsets are re-based so a change of anchor is a blend, not a leap: position = blended anchors + a smooth spline of offsets
        tan = []
        for i in range(n):
            if i in (0, n - 1): j = min(i, n - 2); tan.append((of[j + 1] - of[j]) / (T[j + 1] - T[j]) * 0.8 if an[j] is an[j + 1] else V((0, 0, 0)))
            else:
                a, b = T[i] - T[i - 1], T[i + 1] - T[i]; d0, d1 = (of[i] - of[i - 1]) / a, (of[i + 1] - of[i]) / b
                if an[i - 1] is not an[i]: d0 = d1
                if an[i + 1] is not an[i]: d1 = d0
                tan.append(V((0, 0, 0)) if (an[i - 1] is not an[i] and an[i + 1] is not an[i]) else (d0 * b + d1 * a) / (a + b))
        def at(t):
            i = max(0, min(n - 2, next((j for j in range(n - 1) if t < T[j + 1]), n - 2))); h = T[i + 1] - T[i]; u = max(0, min(1, (t - T[i]) / h))
            if an[i] is an[i + 1]:
                u2, u3 = u * u, u * u * u
                return an[i](t) + of[i] * (2 * u3 - 3 * u2 + 1) + tan[i] * h * (u3 - 2 * u2 + u) + of[i + 1] * (3 * u2 - 2 * u3) + tan[i + 1] * h * (u3 - u2)
            w = u * u * (3 - 2 * u)
            return (an[i](t) + of[i] + tan[i] * h * u) * (1 - w) + (an[i + 1](t) + of[i + 1] - tan[i + 1] * h * (1 - u)) * w
        return at
    E, G = track(1), track(2); m = max(8, int((t1 - t0) * 15)); ts = [t0 + (t1 - t0) * i / m for i in range(m + 1)]; dt = (t1 - t0) / m
    raw = [(E(t), G(t)) for t in ts]
    def sm(P): return [P[0]] + [(P[i - 1] + P[i] * 2 + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
    ey, tg = sm([a for a, _ in raw]), sm(sm([b for _, b in raw]))
    def L_(t):
        i = max(0, min(n - 2, next((j for j in range(n - 1) if t < T[j + 1]), n - 2))); u = max(0, min(1, (t - T[i]) / (T[i + 1] - T[i]))); w = u * u * (3 - 2 * u); return ks[i][3] * (1 - w) + ks[i + 1][3] * w
    worst, wt = 0, t0
    for i in range(m):
        a, b = tg[i] - ey[i], tg[i + 1] - ey[i + 1]
        if a.length > .01 and b.length > .01 and math.degrees(a.angle(b)) / dt > worst: worst, wt = math.degrees(a.angle(b)) / dt, ts[i]
    print(f"flow {t0:.2f}-{t1:.2f}: {n} stops, fastest turn {worst:.0f} deg/s at {wt:.2f} s" + ("  <- TOO FAST to read, give that move more time" if worst > max_turn else ""), flush=True)
    fly(t0, t1, ey, tg, lens=[L_(t) for t in ts], ease="linear", energy=0, into=into, roll=roll)


def head_at(p, t):
    k = p.k; return V(p.pos.at(t)) + V((0, 0, p.hip_z + p.body_h * 0.97 + p.R * 0.75))


def face_zoom(t0, t1, person, emotion=None, side=18.0, d0=2.7, d1=1.35, lens=(24, 28), into="cut", drop=0.05, blur=2.2, roll=0.0, up=0.10):
    """a snap push into the face as the emotion lands, then a slow creep; the background goes soft"""
    if emotion: person.expr(t0 + 0.12, emotion)
    dur = t1 - t0; eyes, tg = [], []
    n = 8
    for i in range(n + 1):
        u = i / n; t = t0 + dur * u; s = 1 - (1 - min(1, u / 0.45)) ** 3 if u < 0.45 else 1.0
        d = d0 + (d1 - d0) * s - 0.12 * max(0, u - 0.45); h = head_at(person, t)
        a = math.radians(person.yaw.at(t) + side * (1 - 0.5 * u))
        eyes.append(h + V((math.sin(a) * d, -math.cos(a) * d, up - drop * u))); tg.append(h + V((0, 0, -0.17)))     # aim low: the mouth stays above the caption line
    fly(t0, t1, eyes, tg, lens=[lens[0] + (lens[1] - lens[0]) * min(1, i / n / 0.45) for i in range(n + 1)], ease="linear", into=into, roll=roll, energy=0)
    rk.DOF.append((t0, t1, blur))


def stones(at, size, n=900, cols=("#8d8476", "#6f675b", "#a79d8c", "#57524a"), s=(0.015, 0.07), seed=3, name="stones"):
    """a bed of loose stones as one mesh (cheap): shoulders, ramps, yards"""
    r = random.Random(seed); bm = bmesh.new(); ms = [rk.M(c, rough=0.95) for c in cols]
    for i in range(n):
        k = r.uniform(*s) * (1.6 if r.random() < 0.06 else 1); M_ = Matrix.Translation((r.uniform(-.5, .5) * size[0], r.uniform(-.5, .5) * size[1], k * 0.25)) @ Euler((r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))).to_matrix().to_4x4() @ Matrix.Diagonal((k, k * r.uniform(.6, 1), k * r.uniform(.45, .8), 1))
        q = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=M_); mi = r.randrange(len(ms))
        for f in {f for v in q["verts"] for f in v.link_faces}: f.material_index = mi
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]
    o = _link(bpy.data.objects.new(name, me)); o.location = at; return o


# ================================================================================================ vehicles that move like vehicles
_CAB = ("_cab", "_roof", "_hood", "_grille", "_slat", "_bumper", "_hl", "_clear", "_sidewin", "_stack", "_mirror", "_arm", "_windshield", "_vent", "_aircleaner", "_acband", "_nose", "_fender", "_hstripe", "_fbox", "_hlring", "_hlpod", "_hllens", "_turn", "_apron", "_shield", "_stip", "_louver", "_ornpost", "_fog", "_tow")
_DET = {}


def _wheel_detail(r, w):
    """lug nuts, hand holes and tread blocks as one shared mesh (axle along Y)"""
    k = (round(r, 2), round(w, 2))
    if k in _DET: return _DET[k]
    bm = bmesh.new()
    def add(sz, M, mi):
        q = bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Diagonal((*sz, 1)))
        for f in {f for v in q["verts"] for f in v.link_faces}: f.material_index = mi
    for sd in (-1, 1):
        for i in range(10): add((0.035, 0.05, 0.035), Matrix.Rotation(i * math.tau / 10, 4, "Y") @ Matrix.Translation((r * 0.3, sd * (w / 2 + 0.02), 0)), 0)
        for i in range(6): add((r * 0.2, 0.012, r * 0.13), Matrix.Rotation((i + 0.5) * math.tau / 6, 4, "Y") @ Matrix.Translation((r * 0.45, sd * (w / 2 + 0.012), 0)), 1)
    n = 36
    for i in range(n):
        for j, y in enumerate((-w * 0.3, 0, w * 0.3)):
            add((0.02, w * 0.24, r * math.tau / n * 0.62), Matrix.Rotation((i + 0.5 * (j % 2)) * math.tau / n, 4, "Y") @ Matrix.Translation((r + 0.004, y, 0)), 1)
    me = bpy.data.meshes.new("wheel_detail"); bm.to_mesh(me); bm.free()
    me.materials.append(rk.M("#c9ced6", rough=0.2, metal=1.0)); me.materials.append(rk.M("#101012", rough=0.9)); _DET[k] = me
    return me


def rig_vehicle(root):
    """split a finished vehicle into spinning wheels + a sprung body + a cab that rocks. -> dict(wheels, body, cab)"""
    kids = [o for o in root.children]; tyres, rest = [], []
    for o in kids:
        base = o.name.split(".")[0]
        (tyres if base.endswith(("_w", "_tw", "_cw", "_wrim".replace("rim", ""), "_whl")) else rest).append(o)
    def loc(o): return (o.matrix_parent_inverse @ o.matrix_basis).to_translation()
    def bbc(o):                                   # mesh centre in root space
        M_ = o.matrix_parent_inverse @ o.matrix_basis; c = sum((V(v) for v in o.bound_box), V()) / 8; return M_ @ c
    W = []
    parts = [(o, bbc(o)) for o in rest if o.name.split(".")[0].endswith(("_rim", "_hub"))]
    for ty in tyres:
        c = bbc(ty); r = max(ty.dimensions.x, 0.3) / 2; w = ty.dimensions.z if ty.dimensions.z > 0.05 else 0.3
        e = _link(bpy.data.objects.new(root.name + "_axle", None)); e.parent = root; e.location = c
        mine = [ty] + [o for o, q in parts if (q - c).length < 0.2 and o.parent is root]
        for o in mine:
            M_ = o.matrix_parent_inverse @ o.matrix_basis; o.parent = e; o.matrix_parent_inverse = Matrix.Translation(c).inverted() @ M_ @ o.matrix_basis.inverted()
        d = _link(bpy.data.objects.new(root.name + "_detail", _wheel_detail(r, w))); d.parent = e
        W.append((e, r))
    body = _link(bpy.data.objects.new(root.name + "_body", None)); body.parent = root
    cab = _link(bpy.data.objects.new(root.name + "_cabrig", None)); cab.parent = body; piv = V((3.2, 0, 1.0)); cab.location = piv
    for o in [k for k in root.children if k not in (body,) and k not in [w[0] for w in W]]:
        isc = any(s in o.name for s in _CAB) and "_roofbar" not in o.name
        M_ = o.matrix_parent_inverse.copy()
        if isc: o.parent = cab; o.matrix_parent_inverse = Matrix.Translation(piv).inverted() @ M_
        else: o.parent = body; o.matrix_parent_inverse = M_
    return dict(wheels=W, body=body, cab=cab)


class _Path:
    """the root's keyed motion, readable at any time"""
    def __init__(self, root):
        self.c = {}; self.root = root; ad = root.animation_data
        if ad and ad.action:
            for fc in _fcurves(ad.action): self.c[(fc.data_path, fc.array_index)] = fc
    def loc(self, t):
        f = t * rk.SC.render.fps
        return V([self.c[("location", i)].evaluate(f) if ("location", i) in self.c else self.root.location[i] for i in range(3)])
    def yaw(self, t):
        fc = self.c.get(("rotation_euler", 2)); return fc.evaluate(t * rk.SC.render.fps) if fc else self.root.rotation_euler.z
    def vel(self, t, h=0.05): return (self.loc(t + h) - self.loc(t - h)) / (2 * h)


def drive_rig(veh, bounce=1.0, seed=1, lock=()):
    """wheels roll with the road, the body bounces with speed, dives under braking, squats on the gas, leans in turns"""
    root = veh["root"] if isinstance(veh, dict) else veh; R = rig_vehicle(root)
    def run():
        P = _Path(root); fps = rk.SC.render.fps; fr = _frames(); T0 = rk.SC.frame_start / fps - 1
        dist, tt, d = {}, T0, 0.0                       # signed distance along the vehicle's nose
        last = max(fr); f = int(T0 * fps); fr_set = set(fr)
        while f <= last:
            t = f / fps; y = P.yaw(t); v = P.vel(t); d += 0.0 if any(a <= t <= b for a, b in lock) else (v.x * math.cos(y) + v.y * math.sin(y)) / fps
            if f in fr_set: dist[f] = (d, v)
            f += 1
        for f in fr:
            if f not in dist: continue
            t = f / fps; d, v = dist[f]; y = P.yaw(t); fwd = V((math.cos(y), math.sin(y), 0)); sp = v.length
            acc = max(-9, min(9, (P.vel(t + 0.12) - P.vel(t - 0.12)).dot(fwd) / 0.24)); lat = (P.yaw(t + 0.1) - P.yaw(t - 0.1)) / 0.2 * sp
            k = bounce * min(1.0, sp / 9.0)
            n = lambda s, o: mnoise.noise(V((t * s, o + seed * 7.3, 0)))
            for e, r in R["wheels"]:
                e.rotation_euler = (0, d / r, 0); e.keyframe_insert("rotation_euler", frame=f)
            b, c = R["body"], R["cab"]
            b.location = (0, 0, 0.045 * k * n(5.0, 1) + 0.004 * math.sin(t * 75) * bounce)
            b.rotation_euler = (math.radians(max(-5, min(5, -lat * 0.5)) + 0.7 * k * n(3.1, 9)), math.radians(-acc * 0.14 + 0.35 * k * n(4.0, 4)), 0)
            c.location = V((3.2, 0, 1.0 + 0.05 * k * n(7.0, 5))); c.rotation_euler = (math.radians(0.9 * k * n(4.7, 12)), math.radians(-acc * 0.32 + 1.0 * k * n(5.6, 2)), 0)
            for o in (b, c): o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for o in [e for e, _ in R["wheels"]] + [R["body"], R["cab"]]: _linear(o)
    rk.HOOKS.append(run); return R


def _linear(o):
    ad = o.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            if "hide" not in fc.data_path:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


def sedan(col="#f2c230", name="sedan", at=(0, 0, 0), driver=False):
    """a modern car with a real body shape (lofted sides, wheel arches, glass, lights, mirrors). Front = +X, about 4.4 m. -> root at `at`"""
    from rk_modern import emit_mat, CHROME
    from rk_modern import PAINT; P, PM = [], PAINT(col); GL = __import__("rk_trucks").glass(); BLK = rk.M("#141518", rough=0.6)
    def loft(sections, m, nm, smooth=True):              # sections: (x, z_bottom, z_top, half_width_bottom, half_width_top, corner)
        bm = bmesh.new(); rings = []
        for x, z0, z1, w0, w1, c in sections:
            zm = z0 + (z1 - z0) * 0.55; pts = [(-w0 * .9, z0), (-w0, z0 + c), (-max(w0, w1), zm), (-w1, z1 - c), (-w1 * .86, z1 - c * .15), (-w1 * .4, z1 + .012), (w1 * .4, z1 + .012), (w1 * .86, z1 - c * .15), (w1, z1 - c), (max(w0, w1), zm), (w0, z0 + c), (w0 * .9, z0)]
            rings.append([bm.verts.new((x, y, z)) for y, z in pts])
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        for f in me.polygons: f.use_smooth = smooth
        o = _link(bpy.data.objects.new(nm, me)); me.materials.append(m); P.append(o); return o
    loft([(-2.20, .42, .84, .74, .70, .08), (-2.12, .30, .94, .84, .78, .08), (-1.7, .26, .99, .89, .82, .08), (-.9, .24, .97, .90, .85, .07), (.6, .24, .94, .90, .85, .07), (1.1, .25, .92, .90, .83, .07), (1.75, .27, .84, .88, .76, .08), (2.08, .31, .74, .82, .68, .08), (2.20, .38, .64, .70, .60, .07)], PM, name + "_body")
    loft([(-1.72, .9, 1.0, .74, .70, .03), (-1.05, .9, 1.40, .76, .60, .06), (-.35, .9, 1.47, .77, .60, .06), (.25, .9, 1.42, .77, .59, .06), (1.05, .86, .95, .74, .68, .03)], GL, name + "_glass")
    loft([(-1.16, 1.33, 1.43, .655, .58, .03), (-.35, 1.385, 1.505, .665, .59, .03), (.30, 1.34, 1.45, .655, .57, .03)], PM, name + "_top")
    for sy in (-1, 1):
        for x0, z0, x1, z1 in ((-1.7, .99, -1.08, 1.41), (-.36, .95, -.36, 1.46), (1.02, .93, .24, 1.43)):       # pillars
            A_, B_ = V((x0, sy * .745, z0)), V((x1, sy * .615, z1)); b = box(((B_ - A_).length, .05, .085), (0, 0, 0), PM, bevel=.015, origin="center", name=name + "_pil"); b.location = (A_ + B_) / 2; b.rotation_euler = (B_ - A_).to_track_quat("X", "Z").to_euler(); P.append(b)
        for x in (-1.36, 1.36):
            P.append(rk.cyl(.40, .05, V((x, sy * .865 - .025, .36)), BLK, rot=(-90, 0, 0), seg=36, name=name + "_arch"))
            P.append(rk.cyl(.335, .22, V((x, sy * .80 - .11, .335)), rk.M("#17181b", rough=.8), rot=(-90, 0, 0), seg=36, bevel=.03, name=name + "_whl"))
            P.append(rk.cyl(.21, .235, V((x, sy * .80 - .1175, .335)), CHROME, rot=(-90, 0, 0), seg=10, name=name + "_rim"))
        P.append(box((.30, .30, .10), V((2.02, sy * .55, .60)), emit_mat(name + "_hl", (1, .95, .85), .9), bevel=.03, name=name + "_hl"))
        P.append(box((.10, .36, .11), V((-2.17, sy * .52, .74)), emit_mat(name + "_brk", (1.0, .05, .03), .9), bevel=.02, name=name + "_tl"))
        P.append(box((.14, .20, .12), V((.72, sy * .96, .98)), PM, bevel=.04, name=name + "_mir"))
        P.append(box((.012, .01, .6), V((-.36, sy * .902, .34)), BLK, bevel=0, name=name + "_seam")); P.append(box((.16, .03, .03), V((-.22, sy * .90, .80)), CHROME, bevel=.01, name=name + "_hnd")); P.append(box((.16, .03, .03), V((.62, sy * .90, .79)), CHROME, bevel=.01, name=name + "_hnd"))
    SE = rk.M("#33363e", rough=.9)
    for x, w_ in ((.12, .46), (-.72, .50)):
        for sy in (-.36, .36): P += [box((.12, w_, .36), V((x - .12, sy, .93)), SE, bevel=.04, name=name + "_seat"), box((.08, .24, .12), V((x - .13, sy, 1.27)), SE, bevel=.03, name=name + "_seat")]
    P += [box((.26, 1.30, .08), V((.74, 0, .92)), SE, bevel=.03, name=name + "_dash"), rk.torus(.15, .016, V((.52, .36, 1.02)), BLK, rot=(0, 62, 0), name=name + "_steer"), box((.02, 1.36, .03), V((-.36, 0, .955)), SE, bevel=0, name=name + "_belt")]
    if driver:
        W_ = rk.M("#f7f6f2", rough=.5, emit=.12); P += [rk.ball(.19, V((.10, .36, 1.22)), W_, name=name + "_drv"), rk.ball(.17, V((.06, .36, .96)), rk.M("#3a6ea5", rough=.8), name=name + "_drv")] + [rk.ball(.024, V((.285, .36 + q, 1.24)), BLK, scale=(.4, 1, 1.5), name=name + "_drv") for q in (-.06, .06)]
    P += [box((.10, 1.5, .16), V((-2.17, 0, .36)), BLK, bevel=.03, name=name + "_bmp"), box((.10, 1.2, .16), V((2.15, 0, .36)), BLK, bevel=.03, name=name + "_grl"),
          box((.02, .40, .13), V((-2.225, 0, .56)), rk.M("#eef0ea", rough=.4), bevel=0, name=name + "_plate"), box((4.0, 1.5, .1), V((0, 0, .22)), BLK, bevel=0, name=name + "_under")]
    return group(name, P, at=V(at))


def patrol_car(name="patrol", at=(0, 0, 0), driver=False):
    """a black-and-white patrol car on the detailed sedan body, with a light bar. Front = +X. -> dict(root, blue, red); flash with kmat(blue / red, t, 22 or .4)"""
    from rk_modern import emit_mat, FONT
    root = sedan("#1b1d22", name, (0, 0, 0), driver); W_ = rk.M("#f4f4f0", rough=.35); BLK = rk.M("#141518", rough=.5)
    bl, rd = emit_mat(name + "_blue", (.1, .3, 1.0), 14.0), emit_mat(name + "_red", (1.0, .05, .05), 14.0)
    P = [box((.30, 1.16, .05), V((-.30, 0, 1.50)), BLK, bevel=.02, name=name + "_barbase"), box((.24, .52, .13), V((-.30, -.29, 1.55)), bl, bevel=.03, name=name + "_bar"), box((.24, .52, .13), V((-.30, .29, 1.55)), rd, bevel=.03, name=name + "_bar"),
         box((.08, .9, .34), V((2.24, 0, .38)), BLK, bevel=.03, name=name + "_push")]
    for sy in (-1, 1):
        P.append(box((1.66, .02, .50), V((-.14, sy * .905, .36)), W_, bevel=.0, name=name + "_panel"))
        P.append(rk.text("POLICE", V((-.14, sy * .922, .60)), .27, rk.M("#1b1d22", rough=.5), font=FONT, rot=(90, 0, 0 if sy < 0 else 180), extrude=.002, name=name + "_word"))
    g = group(name + "_kit", P, at=V((0, 0, 0))); g.parent = root; root.location = V(at); return dict(root=root, blue=bl, red=rd)


# ================================================================================================ particles
def _puff_mat(name, col, dens=0.75):
    """a soft camera-facing puff: round falloff x noise, faded by the object's alpha; lit by the scene, not glowing"""
    nm = "fx_puff_" + name
    if nm in bpy.data.materials: return bpy.data.materials[nm]
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; Lk = nt.links.new
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 1.0
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = 0.18
    tc = N("ShaderNodeTexCoord"); oi = N("ShaderNodeObjectInfo")
    ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; Lk(tc.outputs["Object"], ln.inputs[0])
    ad = N("ShaderNodeVectorMath"); ad.operation = "ADD"; Lk(tc.outputs["Object"], ad.inputs[0])
    sc = N("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = 40.0
    cx = N("ShaderNodeCombineXYZ"); [Lk(oi.outputs["Random"], cx.inputs[i]) for i in range(3)]; Lk(cx.outputs[0], sc.inputs[0]); Lk(sc.outputs[0], ad.inputs[1])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.7; nz.inputs["Detail"].default_value = 6; Lk(ad.outputs[0], nz.inputs["Vector"])
    def ma(op, a, c, cl=True):
        n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = cl
        for i, v in enumerate((a, c)):
            if hasattr(v, "links"): Lk(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[0]
    fall = ma("POWER", ma("SUBTRACT", 1.0, ln.outputs["Value"]), 1.3)
    a = ma("MULTIPLY", fall, ma("MULTIPLY", ma("SUBTRACT", nz.outputs[0], 0.22), 2.6))
    Lk(ma("MULTIPLY", ma("MULTIPLY", a, dens), oi.outputs["Alpha"]), b.inputs["Alpha"])
    try: m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True
    except Exception: pass
    return m


def _disc():
    if "fx_disc" in bpy.data.meshes: return bpy.data.meshes["fx_disc"]
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=20, radius=1.0); me = bpy.data.meshes.new("fx_disc"); bm.to_mesh(me); bm.free(); return me


def _life(o, tb, td):
    key(o, -1, hide=True); key(o, tb, hide=False); key(o, td, hide=True); rk._const([o])


KINDS = {"dust": ((0.50, 0.40, 0.28), 1.0), "smoke": ((0.74, 0.74, 0.76), 1.5), "steam": ((0.93, 0.94, 0.96), 1.3), "black": ((0.05, 0.05, 0.055), 0.8),
         "water": ((0.78, 0.83, 0.88), 0.4), "snow": ((0.95, 0.97, 1.0), 0.7)}


def _puff(kind, tb, life, p0, v0, r0, r1, rnd, drag=2.2, lift=0.35, alpha=1.0):
    col, dens = KINDS[kind]; me = _disc(); o = bpy.data.objects.new("fx_puff", me.copy() if False else me); _link(o)
    if not me.materials: me.materials.append(None)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = _puff_mat(kind, col, dens); o.visible_shadow = kind != "water"
    c = o.constraints.new("TRACK_TO"); c.target = rk.CAM; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"
    fps = rk.SC.render.fps; n = 6
    for i in range(n + 1):
        u = i / n; a = life * u; t = tb + a
        p = V(p0) + V(v0) * (1 - math.exp(-drag * a)) / drag + V((0, 0, lift * a))
        r = r0 + (r1 - r0) * (1 - (1 - u) ** 2); p.z = max(p.z, r * 0.25)
        o.location = p; o.scale = (r, r, r); o.color = (1, 1, 1, alpha * min(1, u * 8) * (1 - u) ** 1.2)
        o.keyframe_insert("location", frame=t * fps); o.keyframe_insert("scale", frame=t * fps); o.keyframe_insert("color", frame=t * fps)
    _linear(o); _life(o, tb, tb + life); return o


def wheel_spray(veh, kind="dust", t0=0.0, t1=None, rate=26, wheels=None, size=1.0, seed=3, chunks=True):
    """what the tyres throw up. dust | smoke (locked tyres) | water | snow | gravel (stones + dust)"""
    root = veh["root"] if isinstance(veh, dict) else veh
    def run():
        P = _Path(root); r = random.Random(seed); te = t1 if t1 is not None else rk.SC.frame_end / rk.SC.render.fps; t = t0
        ax = [(o.location.x, o.location.y) for o in root.children if o.type == "EMPTY" and "_axle" in o.name]     # from drive_rig
        W = wheels or ax or [(-1.5, 0.9), (-1.5, -0.9)]
        while t < te:
            v = P.vel(t); sp = v.length
            if sp > 1.0:
                y = P.yaw(t); lx, ly = r.choice(W); c, s = math.cos(y), math.sin(y); p = P.loc(t) + V((lx * c - ly * s, lx * s + ly * c, 0.12))
                k = min(1.0, sp / 12)
                vv = v * r.uniform(0.05, 0.3) + V((r.uniform(-1, 1), r.uniform(-1.6, 1.6), r.uniform(0.5, 2.0) * k))
                _puff("dust" if kind == "gravel" else kind, t, r.uniform(0.9, 1.7), p, vv, 0.18 * size, r.uniform(0.9, 1.7) * size, r, alpha=0.9 * k)
                if chunks and kind in ("gravel", "dust") and r.random() < (0.9 if kind == "gravel" else 0.25):
                    _ballistic([p], [-v * r.uniform(0.05, 0.3) + V((r.uniform(-2, 2), r.uniform(-2.5, 2.5), r.uniform(2, 5) * k))], t, (0.02, 0.06), rk.M("#7d7364", rough=0.95), r)
            t += r.uniform(0.6, 1.4) / rate
    rk.HOOKS.insert(0, run)


def _ballistic(ps, vs, t, size, m, r, life=1.6, floor=0.02, stretch=1.0, bounce=0.35):
    fps = rk.SC.render.fps
    for p, v in zip(ps, vs):
        s = r.uniform(*size); o = box((s * stretch, s, s * r.uniform(0.4, 1.0)), (0, 0, 0), m, bevel=0.0, origin="center", name="fx_bit"); p, v = V(p), V(v)
        w = V((r.uniform(-14, 14), r.uniform(-14, 14), r.uniform(-9, 9))); e = V((r.uniform(0, 6), 0, r.uniform(0, 6))); a = 0.0; dt = 1 / 60; i = 0
        while a <= life:
            if i % 2 == 0:
                o.location = p; o.rotation_euler = e if stretch == 1.0 else v.to_track_quat("X", "Z").to_euler()
                o.keyframe_insert("location", frame=(t + a) * fps); o.keyframe_insert("rotation_euler", frame=(t + a) * fps)
            v.z -= 9.81 * dt; p = p + v * dt; e = e + w * dt
            if p.z < floor + s / 2: p.z = floor + s / 2; v.z = -v.z * bounce; v.x *= 0.7; v.y *= 0.7; w *= 0.6
            a += dt; i += 1
        _linear(o); _life(o, t, t + life + (0.0 if stretch != 1.0 else 60))


def sparks(at, t, n=60, speed=9.0, direction=(0, 0, 0.4), life=0.7, seed=5):
    r = random.Random(seed); m = bpy.data.materials.get("fx_spark")
    if not m:
        import rk_modern; m = rk_modern.emit_mat("fx_spark", (1.0, 0.55, 0.12), 26.0)
    d = V(direction)
    for i in range(n):
        v = (V((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1)))).normalized() * r.uniform(0.25, 1) + d) * speed
        _ballistic([V(at)], [v], t + r.uniform(0, 0.12), (0.012, 0.022), m, r, life=life * r.uniform(0.5, 1.2), stretch=9.0, bounce=0.5)


def debris(at, t, cols=("#22262c", "#c9ced6", "#8a8f96"), n=50, speed=7.0, direction=(0, 0, 0.5), size=(0.03, 0.14), seed=6):
    r = random.Random(seed)
    for i in range(n):
        v = (V((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1)))).normalized() * r.uniform(0.2, 1) + V(direction)) * speed
        _ballistic([V(at) + V((r.uniform(-.4, .4), r.uniform(-.8, .8), r.uniform(-.3, .5)))], [v], t, size, rk.M(cols[i % len(cols)], rough=0.35, metal=0.3), r, life=2.6)


def smoke_burst(at, t, kind="smoke", n=22, speed=4.0, r1=2.0, life=2.4, spread=0.3, lift=0.5, seed=7):
    r = random.Random(seed)
    for i in range(n):
        v = V((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, .7)))).normalized() * r.uniform(0.2, 1) * speed
        _puff(kind, t + r.uniform(0, spread), life * r.uniform(0.7, 1.2), at, v, 0.25, r1 * r.uniform(0.6, 1.2), r, lift=lift)


def plume(at_fn, t0, t1, kind="steam", rate=14, up=2.2, r1=1.1, life=1.8, seed=8, alpha=0.9):
    """a steady column (radiator steam, hot brakes, stacks); at_fn(t) -> world point"""
    def run():
        r = random.Random(seed); t = t0
        while t < t1:
            _puff(kind, t, life * r.uniform(0.8, 1.2), at_fn(t), V((r.uniform(-.5, .5), r.uniform(-.5, .5), up * r.uniform(0.7, 1.2))), 0.12, r1 * r.uniform(0.7, 1.2), r, drag=1.2, lift=0.7, alpha=alpha)
            t += r.uniform(0.6, 1.4) / rate
    rk.HOOKS.insert(0, run)


# ================================================================================================ liquids
def spill(at, rx=2.4, ry=1.5, t0=0.0, t1=2.0, col="#0a0a0c", seed=4, mirror=True, t_end=None, name="fx_spill"):
    """a leak that spreads from t0 to t1: an irregular glossy pool with a planar reflection probe over it"""
    at = V(at); bm = bmesh.new(); n = 72; r = random.Random(seed); off = r.uniform(0, 50); c = bm.verts.new((0, 0, 0.018)); inn, out = [], []
    for i in range(n):
        a = i / n * math.tau; k = 0.78 + 0.42 * mnoise.noise(V((math.cos(a) * 1.4 + off, math.sin(a) * 1.4, 0))) + 0.14 * mnoise.noise(V((math.cos(a) * 5 + off, math.sin(a) * 5, 3)))
        inn.append(bm.verts.new((math.cos(a) * rx * k * 0.96, math.sin(a) * ry * k * 0.96, 0.016))); out.append(bm.verts.new((math.cos(a) * rx * k, math.sin(a) * ry * k, 0.0)))
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((c, inn[i], inn[j])); bm.faces.new((inn[i], out[i], out[j], inn[j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [setattr(p, "use_smooth", True) for p in me.polygons]
    m = bpy.data.materials.new("fx_liquid"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rk._hex(col), 1); b.inputs["Roughness"].default_value = 0.02; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.03
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    o = _link(bpy.data.objects.new(name, me)); me.materials.append(m); o.location = at
    key(o, -1, scale=(0.02, 0.02, 1)); key(o, t0, scale=(0.02, 0.02, 1)); key(o, t0 + (t1 - t0) * 0.4, scale=(0.62, 0.62, 1)); key(o, t1, scale=(1, 1, 1)); _life(o, t0, t_end or 9999)
    if mirror:
        try:
            pd = bpy.data.lightprobes.new(name + "_mirror", "PLANE"); pr = _link(bpy.data.objects.new(name + "_mirror", pd))
            pr.location = at + V((0, 0, 0.02)); pr.scale = (rx * 1.2, ry * 1.2, 1); pd.influence_distance = 0.12; _life(pr, t0, t_end or 9999)
        except Exception as e: print("planar probe skipped:", e)
    return o


# ================================================================================================ physics
def sim(tag, bodies, t0, t1, floor=0.0, gravity=9.81, story=None, substeps=20):
    """Bullet rigid bodies in a scratch scene, baked once to STORY/physics.json and replayed as keys (identical on every machine).
    bodies: dicts(ob, size, at, rot=(deg), mass, vel=(m/s), spin=(deg/s), friction, bounce, fixed=False, path=callable(t)->(loc, yaw_rad) for a driven body).
    `ob` may be None (invisible helper). `ob` pivot = the box's bottom centre unless pivot="center"."""
    story = story or rk.STORY; fn = os.path.join(story, "physics.json"); DB = json.load(open(fn)) if os.path.exists(fn) else {}
    fps = rk.SC.render.fps; F0, F1 = int(round(t0 * fps)), int(round(t1 * fps))
    sig = json.dumps([[list(map(float, b["size"])), [round(float(x), 3) for x in b["at"]], list(b.get("rot", (0, 0, 0))), b.get("mass", 1), list(b.get("vel", (0, 0, 0))), list(b.get("spin", (0, 0, 0))),
                       b.get("friction", .6), b.get("bounce", .2), bool(b.get("fixed")), [round(x, 3) for x in b["path"](t1)[0]] if b.get("path") else 0] for b in bodies] + [F0, F1, floor])
    if DB.get(tag, {}).get("sig") != sig:
        main = bpy.context.window.scene; S = bpy.data.scenes.new("sim_" + tag); bpy.context.window.scene = S; S.render.fps = fps
        pre = 4; S.frame_start = 1; S.frame_end = F1 - F0 + pre + 2; obs = []
        def mk(sz, at, rot):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); [setattr(v, "co", V((v.co.x * sz[0], v.co.y * sz[1], v.co.z * sz[2]))) for v in bm.verts]
            me = bpy.data.meshes.new("s"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("s", me); S.collection.objects.link(o)
            o.rotation_mode = "QUATERNION"; o.location = at; o.rotation_quaternion = Euler([math.radians(a) for a in rot]).to_quaternion(); return o
        bpy.ops.rigidbody.world_add(); S.rigidbody_world.substeps_per_frame = substeps; S.rigidbody_world.solver_iterations = 30; S.gravity = (0, 0, -gravity)
        S.rigidbody_world.point_cache.frame_end = S.frame_end
        def rb(o, b, active):
            bpy.context.view_layer.objects.active = o; [x.select_set(False) for x in S.objects]; o.select_set(True); bpy.ops.rigidbody.object_add(type="ACTIVE" if active else "PASSIVE")
            q = o.rigid_body; q.collision_shape = "BOX"; q.mass = b.get("mass", 1); q.friction = b.get("friction", .6); q.restitution = b.get("bounce", .2); q.use_margin = True; q.collision_margin = 0.01; q.use_deactivation = False; return q
        gx = V(bodies[0]["at"]); g = mk((400, 400, 2), (gx.x, gx.y, floor - 1.0), (0, 0, 0)); rb(g, dict(friction=.8), False)
        for b in bodies:
            zc = V((0, 0, 0)) if b.get("pivot") == "center" else V((0, 0, b["size"][2] / 2)); q0 = Euler([math.radians(a) for a in b.get("rot", (0, 0, 0))]).to_quaternion()
            o = mk(b["size"], V(b["at"]) + q0 @ zc, b.get("rot", (0, 0, 0))); q = rb(o, b, not b.get("fixed")); obs.append((o, zc))
            if b.get("path"):
                q.kinematic = True
                for f in range(1, S.frame_end + 1):
                    p, y = b["path"](t0 + (f - pre) / fps); qq = Matrix.Rotation(y, 4, "Z").to_quaternion(); o.location = V(p) + qq @ (zc + V(b.get("off", (0, 0, 0)))); o.rotation_quaternion = qq
                    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
                _linear(o)
            elif not b.get("fixed") and (V(b.get("vel", (0, 0, 0))).length > 0 or V(b.get("spin", (0, 0, 0))).length > 0):
                v = V(b.get("vel", (0, 0, 0))); w = V([math.radians(x) for x in b.get("spin", (0, 0, 0))])      # moving start: a keyed run-up, then released
                for f in range(1, pre + 1):
                    dt = (f - pre) / fps; o.location = V(b["at"]) + q0 @ zc + v * dt; o.rotation_quaternion = Euler(w * dt).to_quaternion() @ q0
                    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
                _linear(o); q.kinematic = True; q.keyframe_insert("kinematic", frame=1); q.keyframe_insert("kinematic", frame=pre - 1); q.kinematic = False; q.keyframe_insert("kinematic", frame=pre)
        tr = [[] for _ in obs]
        for f in range(1, S.frame_end + 1):
            S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            if f < pre: continue
            for i, (o, zc) in enumerate(obs):
                Mw = o.evaluated_get(dg).matrix_world; q = Mw.to_quaternion(); p = Mw.to_translation() - q @ zc; tr[i].append([round(x, 4) for x in (*p, *q)])
        bpy.context.window.scene = main; bpy.data.scenes.remove(S)
        DB[tag] = dict(sig=sig, f0=F0, tr=tr); json.dump(DB, open(fn, "w")); print(f"physics '{tag}': {len(bodies)} bodies, {len(tr[0])} frames baked", flush=True)
    tr = DB[tag]["tr"]
    for b, T in zip(bodies, tr):
        ob = b.get("ob")
        if ob is None or b.get("fixed") or b.get("path"): continue
        ob.rotation_mode = "QUATERNION"; prev = None
        for i, s in enumerate(T):
            q = Matrix.Identity(3).to_quaternion(); q[:] = s[3:7]
            if prev is not None and prev.dot(q) < 0: q.negate()
            prev = q.copy(); ob.location = s[:3]; ob.rotation_quaternion = q; ob.keyframe_insert("location", frame=F0 + i); ob.keyframe_insert("rotation_quaternion", frame=F0 + i)
        _linear(ob)
    return tr


def crumple(root, t, point, direction, depth=0.9, radius=1.7, cuts=9, dur=0.09, seed=2):
    """fold the sheet metal in at `point` (world, at the time of the hit) along `direction`: dense mesh + a shape key that snaps in.
    Call while the root still stands in its pose at the hit."""
    bpy.context.view_layer.update(); pw, dw = V(point), V(direction).normalized(); fps = rk.SC.render.fps
    for o in [x for x in root.children_recursive if x.type == "MESH" and not x.name.startswith("fx_")]:
        Mi = o.matrix_world.inverted(); p = Mi @ pw; d = (Mi.to_3x3() @ dw).normalized()
        c = sum((V(v) for v in o.bound_box), V()) / 8
        if (o.matrix_world @ c - pw).length > radius + max(o.dimensions) * 0.6: continue
        if o.data.users > 1: o.data = o.data.copy()
        me = o.data
        if max(o.dimensions) > 0.5:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.3], cuts=cuts, use_grid_fill=True); bm.to_mesh(me); bm.free()
            for q in me.polygons: q.use_smooth = False
        o.shape_key_add(name="Basis"); sk = o.shape_key_add(name="hit")
        for i, v in enumerate(me.vertices):
            w = o.matrix_world @ v.co; r = (w - pw).length; f = max(0.0, 1 - r / radius)
            if f <= 0: continue
            f = f * f * (3 - 2 * f); nn = mnoise.noise_vector(w * 2.6 + V((seed, 0, 0)))
            sk.data[i].co = v.co + d * depth * f * (0.75 + 0.5 * mnoise.noise(w * 1.7)) + (Mi.to_3x3() @ nn) * 0.22 * f
        sk.value = 0; sk.keyframe_insert("value", frame=t * fps); sk.value = 1; sk.keyframe_insert("value", frame=(t + dur) * fps)
