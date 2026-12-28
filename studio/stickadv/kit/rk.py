"""rk: the 'real 3D' scene kit that goes with char3d (owner Dec 17: reference Shorts look fully 3D-rendered, glossy
floors, soft real light, bloom, cameras that glide). Eevee with ray-traced reflections and soft shadows, Standard
colour, a compositor glare for the glow. Shapes, materials, lights, a keyframed camera, text and world helpers.

    from rk import *
    setup(fps=30, dur=61.3, res=(1080, 1920))
    ...build sets...
    cam_shot(t0, t1, keys=[(t, eye, target, lens), ...])   # one camera, keyed eye + look-at target per shot
"""
import math, os, random
import bpy, bmesh
from mathutils import Vector as V, Euler, Matrix
from char3d import mat, outline, sphere, _link, _hex, tube_curve, _fcurves

ASSET = os.environ.get("RK_ASSETS", os.path.expanduser("~/.cache/stickman-studio/remake"))
SC = None
CAM = None
SHOTS = []
HOOKS = []     # run by finish_scene() before the bake (rk_real)
SHAKES = []    # (t, amp m, dur) camera hits
DOF = []       # (t0, t1, fstop) shots with a soft background, focus on the look-at point
REAL = BLUR = False
STORY = "."


def setup(fps=30, dur=60.0, res=(1080, 1920), pct=None, samples=None):
    global SC, CAM
    bpy.ops.wm.read_factory_settings(use_empty=True)
    SC = bpy.context.scene; SC.render.fps = fps
    SC.frame_start, SC.frame_end = 0, int(round(dur * fps)) - 1
    SC.render.resolution_x, SC.render.resolution_y = res
    SC.render.resolution_percentage = int(pct or os.environ.get("RK_RES", "100"))
    SC.render.engine = "BLENDER_EEVEE"
    ee = SC.eevee
    for a, v in (("taa_render_samples", int(samples or os.environ.get("RK_SAMPLES", "32"))), ("use_raytracing", True),
                 ("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 8), ("use_fast_gi", True),
                 ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("ray_tracing_method", "SCREEN"), ("use_volumetric_shadows", True),
                 ("volumetric_tile_size", "8")):
        try: setattr(ee, a, v)
        except Exception: pass
    try:
        ee.ray_tracing_options.resolution_scale = "2"; ee.ray_tracing_options.trace_max_roughness = 0.6
    except Exception: pass
    vs = SC.view_settings
    try: vs.view_transform = "Standard"; vs.look = "None"
    except Exception: pass
    vs.exposure = 0.0; vs.gamma = 1.0
    SC.render.film_transparent = False
    SC.render.image_settings.file_format = "JPEG"; SC.render.image_settings.quality = 95
    w = bpy.data.worlds.new("world"); SC.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.01, 1)
    CAM = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); _link(CAM); SC.camera = CAM
    CAM.data.sensor_width = 24; CAM.data.sensor_fit = "VERTICAL"; CAM.data.clip_start = 0.02; CAM.data.clip_end = 6000
    CAM.rotation_mode = "XYZ"
    _glare()
    return SC


def _glare(threshold=0.9, strength=0.55, size=0.7):
    """Blender 5 compositor: a bloom glow on everything bright (screens, LEDs, the sun, glitter), like the references"""
    try:
        tree = bpy.data.node_groups.new("rk_comp", "CompositorNodeTree"); SC.compositing_node_group = tree
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = tree.nodes.new("CompositorNodeRLayers"); gl = tree.nodes.new("CompositorNodeGlare"); out = tree.nodes.new("NodeGroupOutput")
        for nm, vs in (("Type", ("BLOOM", "Bloom")), ("Quality", ("HIGH", "High"))):
            if nm in gl.inputs:
                for v in vs:
                    try: gl.inputs[nm].default_value = v; break
                    except Exception: pass
        for nm, v in (("Threshold", threshold), ("Strength", strength), ("Size", size)):
            if nm in gl.inputs: gl.inputs[nm].default_value = v
        tree.links.new(rl.outputs["Image"], gl.inputs["Image"]); tree.links.new(gl.outputs[0], out.inputs[0])
    except Exception as e:
        print("bloom skipped:", e)


# ------------------------------------------------------------------------------------------------ shapes
def M(col, rough=0.5, metal=0.0, emit=0.0, spec=0.4):
    return mat(f"m_{col}_{rough}_{metal}_{emit}", col, rough=rough, metal=metal, emit=emit, spec=spec)


def box(size, at, m, bevel=0.02, rot=(0, 0, 0), name="box", origin="bottom", seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2] + (size[2] / 2 if origin == "bottom" else 0)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = _link(bpy.data.objects.new(name, me)); ob.location = at; ob.rotation_euler = [math.radians(a) for a in rot]
    ob.data.materials.append(m)
    if bevel:
        b = ob.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"
        for p in me.polygons: p.use_smooth = True
        try: ob.data.set_sharp_from_angle(angle=math.radians(40))
        except Exception: pass
    return ob


def cyl(r, h, at, m, seg=40, r2=None, rot=(0, 0, 0), name="cyl", cap=True, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    for v in bm.verts: v.co.z += h / 2
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = _link(bpy.data.objects.new(name, me)); ob.location = at; ob.rotation_euler = [math.radians(a) for a in rot]
    ob.data.materials.append(m)
    try: ob.data.set_sharp_from_angle(angle=math.radians(50))
    except Exception: pass
    if bevel:
        b = ob.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    return ob


def ball(r, at, m, scale=(1, 1, 1), name="ball", seg=32):
    ob = sphere(name, r, m, seg=seg, ring=max(8, seg // 2), scale=scale); ob.location = at; return ob


def torus(R, r, at, m, rot=(0, 0, 0), name="torus", scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=16, location=at,
                                     rotation=[math.radians(a) for a in rot])
    ob = bpy.context.object; ob.name = name; ob.scale = scale; ob.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return ob


def tube(points, r, m, name="tube", order=3):
    ob = tube_curve(name, len(points), r, m)
    sp = ob.data.splines[0]; sp.order_u = min(order, len(points))
    for i, p in enumerate(points): sp.points[i].co = (*p, 1)
    return ob


def rrect(w, h, r, depth, at, m, rot=(0, 0, 0), hole=None, name="rrect"):
    """a rounded rectangle slab (window frames, screens); hole=(w,h,r) cuts a rounded hole through it"""
    def outline_pts(w, h, r, n=8):
        pts = []
        for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
            for k in range(n + 1):
                a = math.radians(a0 + 90 * k / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts
    bm = bmesh.new()
    outer = outline_pts(w, h, r)
    if hole:
        inner = outline_pts(*hole)
        vo = [bm.verts.new((x, 0, y)) for x, y in outer]; vi = [bm.verts.new((x, 0, y)) for x, y in inner]
        n = len(vo)
        for i in range(n):
            bm.faces.new([vo[i], vo[(i + 1) % n], vi[(i + 1) % n], vi[i]])
    else:
        vs = [bm.verts.new((x, 0, y)) for x, y in outer]; bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = _link(bpy.data.objects.new(name, me)); ob.data.materials.append(m)
    so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = depth; so.offset = 0
    b = ob.modifiers.new("bev", "BEVEL"); b.width = min(0.02, depth / 3); b.segments = 3; b.limit_method = "ANGLE"
    ob.location = at; ob.rotation_euler = [math.radians(a) for a in rot]
    for p in me.polygons: p.use_smooth = True
    return ob


def text(s, at, size, m, rot=(90, 0, 0), align="CENTER", font=None, extrude=0.0, name="text", spacing=1.0):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.align_x = align; cu.align_y = "CENTER"; cu.size = size
    cu.extrude = extrude; cu.space_character = spacing
    if font:
        try: cu.font = bpy.data.fonts.load(font, check_existing=True)
        except Exception: pass
    ob = _link(bpy.data.objects.new(name, cu)); cu.materials.append(m)
    ob.location = at; ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def img_mat(path, name=None, emit=0.0, rough=0.5, alpha=False, tint=None):
    m = bpy.data.materials.new(name or os.path.basename(path)); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    return m


def plane(w, h, at, m, rot=(90, 0, 0), name="plane"):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for lp, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = (u, v)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = _link(bpy.data.objects.new(name, me)); ob.data.materials.append(m)
    ob.location = at; ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def light(kind, at, energy, col=(1, 1, 1), size=1.0, rot=(0, 0, 0), name="light", spot=None):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = col
    if kind == "AREA": L.size = size
    elif kind in ("POINT", "SPOT"): L.shadow_soft_size = size
    elif kind == "SUN": L.angle = math.radians(size)
    if kind == "SPOT" and spot: L.spot_size = math.radians(spot)
    ob = _link(bpy.data.objects.new(name, L)); ob.location = at; ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def aim(ob, target):
    d = V(target) - ob.location; ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); return ob


def group(name, objs, at=(0, 0, 0)):
    e = _link(bpy.data.objects.new(name, None)); e.location = at
    inv = Matrix.Translation(V(at)).inverted()
    for o in objs:
        o.parent = e; o.matrix_parent_inverse = inv
    return e


# ------------------------------------------------------------------------------------------------ animation
def key(ob, t, **attrs):
    """key ob's location / rotation (deg) / scale / hide at time t (s). key(ob, 2.0, loc=(x,y,z), rot=(..), scale=..)"""
    f = t * SC.render.fps
    if "loc" in attrs: ob.location = attrs["loc"]; ob.keyframe_insert("location", frame=f)
    if "rot" in attrs: ob.rotation_euler = [math.radians(a) for a in attrs["rot"]]; ob.keyframe_insert("rotation_euler", frame=f)
    if "scale" in attrs:
        s = attrs["scale"]; ob.scale = (s, s, s) if isinstance(s, (int, float)) else s; ob.keyframe_insert("scale", frame=f)
    if "hide" in attrs:
        ob.hide_render = attrs["hide"]; ob.keyframe_insert("hide_render", frame=f)
        ob.hide_viewport = attrs["hide"]; ob.keyframe_insert("hide_viewport", frame=f)


def show(ob, t_on=None, t_off=None, kids=True):
    obs = [ob] + (list(ob.children_recursive) if kids else [])
    for o in obs:
        if t_on is not None:
            key(o, -1, hide=True); key(o, t_on, hide=False)
        else:
            key(o, -1, hide=False)
        if t_off is not None:
            key(o, t_off, hide=True)
    _const(obs)


def _const(obs):
    for o in obs:
        ad = o.animation_data
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                if "hide" in fc.data_path:
                    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


def ease_keys(ob, kind="BEZIER"):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            if "hide" in fc.data_path: continue
            for kp in fc.keyframe_points:
                kp.interpolation = kind
                if kind == "BEZIER": kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


DISSOLVE = 8   # frames


def cam_shot(t0, t1, keys, roll=0.0, into="dissolve"):
    """keys = [(t, eye, target, lens_mm), ...] inside [t0, t1]; the first key's view is the cut-in view.
    The camera is keyed per frame (smooth ease between keys, a tiny handheld drift on top)."""
    SHOTS.append((t0, t1, keys, roll))
    INTO[t0] = into


INTO = {}


def joins_as_dissolve(i, sh=None):
    """Dec 18 (tl-tape review): a dissolve between two framings of the SAME subject shows a ghost double of the person
    for 8 frames, so joins whose look-at points are within 2.5 m of each other become hard cuts automatically."""
    sh = sh or sorted(SHOTS, key=lambda s: s[0])
    if INTO.get(sh[i][0], "dissolve") != "dissolve": return False
    a = V(sh[i - 1][2][-1][2]); b = V(sh[i][2][0][2])
    return (a - b).length > 2.5


def cuts():
    """[(cut_frame, outgoing_shot_index)] for every dissolve join"""
    fps = SC.render.fps; sh = sorted(SHOTS, key=lambda s: s[0]); out = []
    for i in range(1, len(sh)):
        if joins_as_dissolve(i, sh): out.append((int(round(sh[i][0] * fps)), i - 1))
    return out


def pose_out(i, t):
    """camera of shot i at time t, continuing its last move past the shot's end (for dissolve handles)"""
    t0, t1, keys, roll = sorted(SHOTS, key=lambda s: s[0])[i]
    if t <= t1 or len(keys) < 2: e, g, l = _cam_at(keys, min(t, t1))
    else:
        dt = 1.0 / SC.render.fps
        e1, g1, l1 = _cam_at(keys, t1); e0, g0, l0 = _cam_at(keys, t1 - dt)
        k = (t - t1) / dt; e, g, l = V(e1) + (V(e1) - V(e0)) * k, V(g1) + (V(g1) - V(g0)) * k, l1
    return V(e), V(g), l, roll, (round(V(keys[0][1]).x / 1000.0), round(V(keys[0][1]).y / 1000.0))


def _bake_cam():
    fps = SC.render.fps
    SHOTS.sort(key=lambda s: s[0]); last = set()
    for i, (t0, t1, keys, roll) in enumerate(SHOTS):
        f0 = int(round(t0 * fps)); f1 = int(round(t1 * fps)) - 1
        if i == len(SHOTS) - 1: f1 = SC.frame_end
        import char3d; prev_e = None; last.add(f1)
        for f in range(f0, f1 + 1):
            if char3d.FRAMES and f not in char3d.FRAMESET: continue
            t = f / fps
            eye, tgt, lens = _cam_at(keys, t)
            drift = V((0.006 * math.sin(t * 1.3 + i), 0.004 * math.cos(t * 1.7 + i), 0.005 * math.sin(t * 0.9 + 2 * i)))
            CAM.location = V(eye) + drift
            kick = 0.0
            for (ts, amp, sd) in SHAKES:
                if ts <= t < ts + sd: kick += amp * (1 - (t - ts) / sd) ** 2
            q = (V(tgt) - CAM.location).to_track_quat("-Z", "Y"); e = q.to_euler(); e.rotate_axis("Z", math.radians(roll))
            if kick:
                CAM.location += V((math.sin(t * 91), math.sin(t * 77 + 1), math.sin(t * 103 + 2))) * kick * 0.5
                e.rotate_axis("X", kick * 0.22 * math.sin(t * 83)); e.rotate_axis("Z", kick * 0.3 * math.sin(t * 69 + 1))
            if f > f0 and prev_e is not None: e.make_compatible(prev_e)
            prev_e = e.copy()
            CAM.rotation_euler = e; CAM.data.lens = lens
            if DOF:
                fs = next((x for a, b, x in DOF if a - 1e-3 <= t0 < b), 128.0); CAM.data.dof.use_dof = True
                CAM.data.dof.focus_distance = max(0.2, (V(tgt) - CAM.location).length - 0.25); CAM.data.dof.aperture_fstop = fs
                CAM.data.dof.keyframe_insert("focus_distance", frame=f); CAM.data.dof.keyframe_insert("aperture_fstop", frame=f)
            CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_euler", frame=f)
            CAM.data.keyframe_insert("lens", frame=f)
    for ad in (CAM.animation_data, CAM.data.animation_data):
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                for kp in fc.keyframe_points:     # each frame keyed; linear inside a shot only when motion blur reads between frames, never across cuts
                    kp.interpolation = "LINEAR" if BLUR and int(round(kp.co.x)) not in last else "CONSTANT"


SPLINE = {}     # id(keys) -> ease kind: shots whose keys are waypoints of ONE fluid move (no stop at each key)


def _cr(p0, p1, p2, p3, u):
    """uniform Catmull-Rom between p1 and p2"""
    u2, u3 = u * u, u * u * u
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)


def _glide(u, kind):
    if kind == "linear": return u
    sm = u * u * (3 - 2 * u)
    if kind == "smooth": return sm                     # eases in and out
    if kind == "snap": return 1 - (1 - u) ** 2.4       # fast start, long settle
    if kind == "flow": return 0.85 * u + 0.15 * sm     # "flow": near-constant speed, never parks (owner Dec 18: constant motion)
    return 0.55 * u + 0.45 * sm                        # "glide": already moving on frame 1, soft landing


def _spline_at(keys, t, kind):
    t0, t1 = keys[0][0], keys[-1][0]
    u = _glide(min(1.0, max(0.0, (t - t0) / max(1e-4, t1 - t0))), kind)
    n = len(keys) - 1; x = u * n; i = min(n - 1, int(x)); f = x - i
    def pick(j, k): return V(keys[max(0, min(n, j))][k])
    e = _cr(pick(i - 1, 1), pick(i, 1), pick(i + 1, 1), pick(i + 2, 1), f)
    g = _cr(pick(i - 1, 2), pick(i, 2), pick(i + 1, 2), pick(i + 2, 2), f)
    l = keys[i][3] + (keys[i + 1][3] - keys[i][3]) * f
    return e, g, l


CAM_ENERGY = 0.0   # deg/s: minimum orbit speed every fly() gets when its own move is small (stories set it; owner Dec 18 "constant motion")
CAM_EASE = "glide"


def _energize(eyes, targets, dur, energy):
    """if the eye barely travels compared with its distance to the subject, swing it around the subject (Z axis)
    so the frame is always moving: total swing = energy * dur degrees, centred on the planned path"""
    d = max(0.3, (V(eyes[0]) - V(targets[0])).length)
    travel = sum((V(eyes[k + 1]) - V(eyes[k])).length for k in range(len(eyes) - 1))
    need = math.radians(energy * dur) * d
    if travel >= need: return eyes
    swing = math.radians(energy * dur) * (1 - travel / max(1e-6, need))
    out = []
    n = max(1, len(eyes) - 1)
    for k, (e, g) in enumerate(zip(eyes, targets)):
        a = swing * (k / n - 0.5); v = V(e) - V(g)
        out.append(V(g) + V((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), v.z)))
    return out


def fly(t0, t1, eyes, targets, lens=22.0, ease=None, into="dissolve", roll=0.0, energy=None):
    """ONE fluid camera move through waypoints (Catmull-Rom spline, no stops): fly-overs, sweeps past objects, push-throughs.
    eyes/targets: lists of points (targets may be one point). lens: one value or a list per waypoint.
    ease: glide (moving from frame 1, soft landing) | smooth | snap | linear."""
    if not isinstance(targets, (list, tuple)) or (len(targets) and isinstance(targets[0], (int, float))): targets = [targets] * len(eyes)
    if len(targets) == 1: targets = list(targets) * len(eyes)
    lenses = lens if isinstance(lens, (list, tuple)) else [lens] * len(eyes)
    ease = ease or CAM_EASE
    energy = CAM_ENERGY if energy is None else energy
    if energy > 0:
        if len(eyes) == 2:     # give a 2-point move a middle waypoint so the swing is an arc, not a chord
            eyes = [V(eyes[0]), V(eyes[0]).lerp(V(eyes[1]), 0.5), V(eyes[1])]
            targets = [V(targets[0]), V(targets[0]).lerp(V(targets[-1]), 0.5), V(targets[-1])]
            lenses = [lenses[0], (lenses[0] + lenses[-1]) / 2, lenses[-1]]
        eyes = _energize(eyes, targets, t1 - t0, energy)
    n = len(eyes) - 1
    keys = [(t0 + (t1 - t0) * k / max(1, n), V(eyes[k]), V(targets[k]), float(lenses[k])) for k in range(len(eyes))]
    SPLINE[id(keys)] = ease
    cam_shot(t0, t1, keys, roll=roll, into=into)
    return keys


def orbit(t0, t1, center, radius, az0, az1, h0=1.7, h1=None, look_z=1.4, lens=22.0, r1=None, ease=None, into="dissolve", n=8, roll=0.0):
    """circle around a subject in one fluid move. az in degrees: 0 = camera south of center (looking north), 90 = east.
    radius -> r1 and height h0 -> h1 change along the way (spiral in/out, crane up/down while circling)."""
    c = V(center); h1 = h0 if h1 is None else h1; r1 = radius if r1 is None else r1
    eyes, tg = [], []
    for k in range(n + 1):
        u = k / n; a = math.radians(az0 + (az1 - az0) * u); r = radius + (r1 - radius) * u
        eyes.append(c + V((math.sin(a) * r, -math.cos(a) * r, h0 + (h1 - h0) * u)))
        tg.append(c + V((0, 0, look_z)))
    return fly(t0, t1, eyes, tg, lens=lens, ease=ease, into=into, roll=roll, energy=0)


def _cam_at(keys, t):
    if id(keys) in SPLINE: return _spline_at(keys, t, SPLINE[id(keys)])
    if t <= keys[0][0]: return keys[0][1], keys[0][2], keys[0][3]
    for (ta, ea, ga, la), (tb, eb, gb, lb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            u = (t - ta) / max(1e-4, tb - ta)
            u = 1 - (1 - u) ** 2.2 if len(keys) == 2 else u * u * (3 - 2 * u)      # snap then settle
            return V(ea).lerp(V(eb), u), V(ga).lerp(V(gb), u), la + (lb - la) * u
    k = keys[-1]
    return k[1], k[2], k[3]


def _set_lights():
    """each light is on only while the camera is near its own set (sets sit ~1000 m apart); keeps shadows in budget"""
    fps = SC.render.fps
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    def home(p): return (round(p.x / 1000.0), round(p.y / 1000.0))
    spans = []
    for (t0, t1, keys, roll) in SHOTS:
        spans.append((t0, home(V(keys[0][1]))))
    spans.sort()
    for L in lights:
        hm = home(L.location); last = None
        for (t0, h) in spans:
            hide = h != hm
            if hide != last:
                L.hide_render = hide; L.keyframe_insert("hide_render", frame=max(0, int(round(t0 * fps))) if last is not None else 0)
                last = hide
        try:
            L.data.use_custom_distance = True; L.data.cutoff_distance = 80.0
        except Exception: pass
    _const(lights)


def finish_scene():
    import char3d
    if char3d.FRAMES:
        if BLUR: char3d.FRAMES = sorted(set(char3d.FRAMES) | {f + 1 for f in char3d.FRAMES})     # the shutter reads into the next frame
        char3d.FRAMESET = set(char3d.FRAMES)
    for h in HOOKS: h()
    from char3d import bake_people
    bake_people()
    _bake_cam()
    _set_lights()
