"""char3d: true-3D cartoon people (owner Dec 17: "they still feel flat ... 3D not flat characters, hands that actually hold
objects"). Modelled on the reference Shorts: a white sphere head with a drawn face (3D strokes on the sphere), a clay hair
cap, a bean-shaped body in a coloured jumpsuit (collar, buttons, patches), thin black tube arms/legs that bend smoothly,
black ball hands and feet, a black inverted-hull outline on everything. Motion is procedural and baked per frame:
idle breathing + sway, blinks, walks, gestures, floating, talking, expression swaps, and props held in a hand (parented to
the hand, so they move with it).

    from char3d import *
    c = Person("newguy", at=V(0, 0, 0), yaw=0, outfit="#f2c230", hair="#b07a3c")
    c.expr(0.0, "happy"); c.pose(0.0, "hips"); c.pose(2.0, "point", side=1); c.walk(3.0, 5.0, V(2, 0, 0))
    c.say(1.0, 2.5); c.hold("r", some_object)          # the object rides in the right hand
    ...
    bake_people()                                      # call once at the end of the scene (before render)

yaw 0 = the character faces -Y (toward a camera standing south). Hand/foot targets are in the character's own frame:
+x = the character's left side as seen by a viewer facing it (screen right), -y = forward, z up from the floor.
"""
import math, random
import bpy, bmesh
from mathutils import Vector as V, Matrix, Euler

FPS = 30
PEOPLE = []
_MATS = {}


def _fps():
    try: return bpy.context.scene.render.fps
    except Exception: return FPS


def _link(ob):
    bpy.context.scene.collection.objects.link(ob); return ob


def mat(name, col, rough=0.55, emit=0.0, spec=0.3, outline=False, metal=0.0):
    key = (name, col, rough, emit, outline, metal)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    c = col if isinstance(col, tuple) else _hex(col)
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for nm in ("Specular IOR Level", "Specular"):
        if nm in b.inputs: b.inputs[nm].default_value = spec
    if emit:
        for nm in ("Emission Color", "Emission"):
            if nm in b.inputs: b.inputs[nm].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = emit
    if outline:
        m.use_backface_culling = True
        try: m.use_backface_culling_shadow = True
        except Exception: pass
        b.inputs["Base Color"].default_value = (0.015, 0.015, 0.02, 1); b.inputs["Roughness"].default_value = 1.0
    _MATS[key] = m
    return m


def _hex(h):
    h = h.lstrip("#")
    if len(h) in (3, 4): h = "".join(c * 2 for c in h[:3])
    def lin(c):
        c = int(c, 16) / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(h[0:2]), lin(h[2:4]), lin(h[4:6]))


INK = "#141417"


def outline(ob, w=0.016):
    """inverted hull: a black rim that shows only around the silhouette (backface culled)"""
    if ob.type != "MESH": return
    ob.data.materials.append(mat("ink_outline", INK, outline=True))
    sm = ob.modifiers.new("ink", "SOLIDIFY"); sm.thickness = w; sm.offset = 1.0; sm.use_flip_normals = True
    sm.material_offset = len(ob.data.materials) - 1; sm.use_rim = False


def _mesh_from_bm(bm, name, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = _link(bpy.data.objects.new(name, me))
    ob.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return ob


def sphere(name, r, m, seg=40, ring=24, scale=(1, 1, 1), cut=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    for v in bm.verts: v.co = V((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    if cut:
        kill = [v for v in bm.verts if not cut(v.co)]
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
    return _mesh_from_bm(bm, name, m)


def bean(name, w, d, h, m, taper=0.1):
    """the body: a soft capsule (round top and bottom), a little wider at the hips, flatter front to back"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=30, radius=w / 2)
    off = (h - w) / 2
    for v in bm.verts:
        x, y, z = v.co
        z2 = z + off if z > 0 else z - off
        zz = (z2 + h / 2) / h
        k = 1.0 + taper * (0.5 - zz) * 2
        v.co = V((x * k, y * k * d / w, z2))
    return _mesh_from_bm(bm, name, m)


def tube_curve(name, npts, r, m):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4
    cu.use_fill_caps = True; cu.resolution_u = 10
    sp = cu.splines.new("NURBS"); sp.points.add(npts - 1); sp.order_u = 3; sp.use_endpoint_u = True
    ob = _link(bpy.data.objects.new(name, cu)); cu.materials.append(m)
    return ob


def _hair_mat(col):
    """clay hair with darker drawn strands (wave bands) like the reference"""
    key = ("hairstrand", col)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new("hair_" + col); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    c = _hex(col); dk = tuple(x * 0.6 for x in c)
    w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 16.0; w.inputs["Distortion"].default_value = 2.5
    w.inputs["Detail"].default_value = 2.0; w.bands_direction = "Z"
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = 0.62; r.color_ramp.elements[0].color = (*c, 1)
    r.color_ramp.elements[1].position = 0.85; r.color_ramp.elements[1].color = (*dk, 1)
    nt.links.new(w.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    for nm in ("Specular IOR Level", "Specular"):
        if nm in b.inputs: b.inputs[nm].default_value = 0.15
    _MATS[key] = m; return m


# ------------------------------------------------------------------------------------------------ faces
# strokes in face space: x right, y up, units of head radius; filled shapes are ellipses (cx, cy, rx, ry, rot)
FACES = {
    "neutral": dict(eyes=("dot", 0.11), brows=(0.0, 0.0), mouth="line"),
    "happy":   dict(eyes=("arc_up", 0.0), brows=(0.06, 0.0), mouth="open_smile"),
    "grin":    dict(eyes=("arc_up", 0.0), brows=(0.04, 0.0), mouth="teeth"),
    "laugh":   dict(eyes=("arc_up", 0.0), brows=(0.08, 0.0), mouth="big_open"),
    "smug":    dict(eyes=("lid", 0.0), brows=(0.04, -0.12), mouth="smirk"),
    "shocked": dict(eyes=("ring", 0.0), brows=(0.14, 0.0), mouth="o"),
    "stare":   dict(eyes=("ring", 0.0), brows=(0.04, 0.0), mouth="line"),
    "angry":   dict(eyes=("dot", 0.1), brows=(-0.04, 0.22), mouth="teeth"),
    "worried": dict(eyes=("dot", 0.11), brows=(0.06, -0.2), mouth="wave"),
    "sad":     dict(eyes=("dot", 0.1), brows=(0.02, -0.25), mouth="frown"),
    "sleep":   dict(eyes=("arc_down", 0.0), brows=(-0.02, 0.0), mouth="small_o"),
    "determined": dict(eyes=("dot", 0.1), brows=(-0.02, 0.15), mouth="line"),
    "talk":    dict(eyes=("dot", 0.11), brows=(0.03, 0.0), mouth="open_smile"),
}


def _on_head(x, y, R, lift=0.004):
    zz = 1 - x * x - y * y
    zz = math.sqrt(max(zz, 0.0001))
    return V((x * R, -zz * R, y * R)) * (1 + lift / R)


class Face:
    """one expression: black strokes and filled shapes stuck on the head sphere (children of the head)"""
    def __init__(self, person, kind):
        self.p, self.kind, self.parts = person, kind, []
        R = person.R; ink = mat("face_ink_flat", INK, rough=1.0, spec=0.0); spec = FACES[kind]
        ew, eh = 0.25, 0.12                                         # eye centres
        etype, esz = spec["eyes"]
        for s in (-1, 1):
            cx = s * ew
            if etype == "dot":
                self._blob(cx, eh, esz * 0.62, esz, ink, "eye")
            elif etype == "ring":                                    # wide open: white eyeball, black rim, pupil
                self._blob(cx, eh, 0.13, 0.15, mat("eyewhite", "#ffffff", rough=0.4), "eyeball", ring=ink, lift=0.006)
                self._blob(cx, eh - 0.01, 0.05, 0.06, ink, "eye", lift=0.011)
            elif etype == "arc_up":
                self._stroke([(cx - 0.085, eh - 0.025), (cx, eh + 0.05), (cx + 0.085, eh - 0.025)], ink, "eye")
            elif etype == "arc_down":
                self._stroke([(cx - 0.085, eh + 0.02), (cx, eh - 0.04), (cx + 0.085, eh + 0.02)], ink, "eye")
            elif etype == "lid":
                self._stroke([(cx - 0.12, eh + 0.01), (cx + 0.12, eh + 0.01)], ink, "eye")
                self._blob(cx + 0.02, eh - 0.03, 0.05, 0.045, ink, "eye")
            lift, tilt = spec["brows"]
            if s > 0 and kind == "smug": lift += 0.08                  # one raised brow
            inner, outer = eh + 0.24 + lift - tilt * 0.5 * 1, eh + 0.24 + lift + tilt * 0.5
            self._stroke([(cx - s * 0.09, inner), (cx, (inner + outer) / 2 + 0.025), (cx + s * 0.09, outer)], ink, "brow", r=0.012)
        mo = spec["mouth"]; my = -0.3
        dark = mat("mouth_dark", "#3a1414", rough=0.6)
        if mo == "line": self._stroke([(-0.09, my), (0.0, my - 0.01), (0.09, my)], ink, "mouth")
        elif mo == "smirk": self._stroke([(-0.1, my), (0.05, my - 0.005), (0.12, my + 0.05)], ink, "mouth")
        elif mo == "frown": self._stroke([(-0.11, my - 0.03), (0, my + 0.03), (0.11, my - 0.03)], ink, "mouth")
        elif mo == "wave": self._stroke([(-0.12, my), (-0.06, my + 0.03), (0, my), (0.06, my - 0.03), (0.12, my)], ink, "mouth")
        elif mo == "o": self._blob(0, my - 0.04, 0.08, 0.11, dark, "mouth", ring=ink)
        elif mo == "small_o": self._blob(0, my, 0.04, 0.05, dark, "mouth", ring=ink)
        elif mo == "open_smile": self._half(0, my + 0.03, 0.11, 0.1, dark, ink)
        elif mo == "big_open": self._half(0, my + 0.05, 0.2, 0.2, dark, ink)
        elif mo == "teeth":
            self._half(0, my + 0.03, 0.18, 0.12, dark, ink)
            w = mat("teeth", "#f4f4f0", rough=0.5)
            self._blob(0, my - 0.0, 0.14, 0.03, w, "teeth", lift=0.009)
        for ob in self.parts: ob.parent = person.head

    def _stroke(self, pts2, m, kind, r=0.0095):
        R = self.p.R
        ob = tube_curve(f"{self.p.name}_{self.kind}_{kind}", len(pts2), r * R / 0.27, m)
        for i, (x, y) in enumerate(pts2):
            ob.data.splines[0].points[i].co = (*_on_head(x, y, R), 1)
        if len(pts2) == 2: ob.data.splines[0].order_u = 2
        self.parts.append(ob)
        rr = r * R / 0.27
        for (x, y) in (pts2[0], pts2[-1]):                          # round ends like a marker stroke
            cap = sphere(f"{self.p.name}_{self.kind}_{kind}cap", rr, m, seg=12, ring=8); cap.location = _on_head(x, y, R); self.parts.append(cap)

    def _blob(self, cx, cy, rx, ry, m, kind, ring=None, lift=0.006):
        R = self.p.R
        ob = sphere(f"{self.p.name}_{self.kind}_{kind}", 1.0, m, seg=20, ring=12, scale=(rx * R, 0.012, ry * R))
        n = _on_head(cx, cy, R, 0).normalized()
        ob.location = n * (R + lift - 0.004)
        ob.rotation_euler = n.to_track_quat("-Y", "Z").to_euler()
        self.parts.append(ob)
        if ring:
            rg = sphere(f"{self.p.name}_{self.kind}_{kind}rim", 1.0, ring, seg=20, ring=12, scale=(rx * R + 0.007, 0.008, ry * R + 0.007))
            rg.location = n * (R + lift - 0.007); rg.rotation_euler = ob.rotation_euler; self.parts.append(rg)

    def _half(self, cx, cy, rx, ry, m, ink):
        """an open mouth: the lower half of an ellipse, dark inside, black rim, flat top edge"""
        R = self.p.R
        bm = bmesh.new(); n = 18
        ring = [(cx + rx * math.cos(math.pi + math.pi * k / n), cy + ry * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)]
        vs = [bm.verts.new(_on_head(x, y, R, 0.005)) for (x, y) in ring]
        c = bm.verts.new(_on_head(cx, cy - ry * 0.4, R, 0.005)); bm.faces.new([c] + vs[::-1])
        ob = _mesh_from_bm(bm, f"{self.p.name}_{self.kind}_mouth", m); self.parts.append(ob)
        st = tube_curve(f"{self.p.name}_{self.kind}_mrim", len(ring) + 1, 0.012 * R / 0.27, ink)
        for i, (x, y) in enumerate(ring + [ring[0]]): st.data.splines[0].points[i].co = (*_on_head(x, y, R, 0.006), 1)
        st.data.splines[0].order_u = 2; self.parts.append(st)


# ------------------------------------------------------------------------------------------------ poses
POSES = {   # hand targets (char frame) for (+x side, -x side); None = rest
    "rest":   ((0.21, 0.02, 0.6), (-0.21, 0.02, 0.6)),
    "hips":   ((0.2, 0.03, 0.86), (-0.2, 0.03, 0.86)),
    "point":  ((0.52, -0.3, 1.28), None),
    "raise":  ((0.22, -0.05, 1.78), None),
    "wave":   ((0.34, -0.06, 1.55), None),
    "shrug":  ((0.36, -0.14, 1.02), (-0.36, -0.14, 1.02)),
    "hold":   ((0.16, -0.27, 0.98), None),
    "hold2":  ((0.13, -0.3, 1.0), (-0.13, -0.3, 1.0)),
    "chin":   ((0.06, -0.3, 1.27), None),
    "facepalm": ((0.04, -0.3, 1.48), None),
    "reach":  ((0.3, -0.5, 1.08), None),
    "fist":   ((0.3, -0.25, 1.4), None),
    "cross":  ((-0.1, -0.16, 1.02), (0.1, -0.15, 0.99)),
    "headset": ((0.2, -0.1, 1.52), None),
    "float":  ((0.4, -0.05, 1.3), (-0.42, 0.0, 1.2)),
    "salute": ((0.12, -0.2, 1.62), None),
    "press":  ((0.18, -0.42, 0.9), None),
}


# Dec 18 (owner: "Valf is the type of speed I want: camera fast, characters move fast, everything faster and more playful").
# Stories set these after import: TEMPO speeds up every gesture / look / turn (durations / TEMPO), quicker walk steps and idle;
# BOUNCE adds playful life: idle bopping, bigger walk bob, squash on gestures, overshoot ("pop") on every eased move.
TEMPO = 1.0
BOUNCE = 0.0


def _ease(u):
    u = min(1, max(0, u))
    if BOUNCE > 0 and 0 < u < 1:      # easeOutBack: lands with a small overshoot, then settles
        c = 1.0 + 1.6 * BOUNCE; v = u - 1
        return 1 + (c + 1) * v * v * v + c * v * v
    return u * u * (3 - 2 * u)


class Track:
    """keyed values with smooth eased transitions (each change takes `dur` s, ending at the key time + dur)"""
    def __init__(self, v0):
        self.keys = [(-1e9, v0, 0.0)]

    def set(self, t, v, dur=0.3):
        self.keys.append((t, v, dur)); self.keys.sort(key=lambda k: k[0])

    def at(self, t):
        prev = self.keys[0][1]
        for (tk, v, d) in self.keys[1:]:
            if t < tk: break
            u = 1.0 if d <= 0 else _ease((t - tk) / d)
            prev = _lerp(prev, v, u)
        return prev


def _lerp(a, b, u):
    if a is None or b is None or isinstance(a, str) or isinstance(b, str): return b if u >= 0.5 else a
    if isinstance(a, (tuple, list, V)): return V(a).lerp(V(b), u)
    return a + (b - a) * u


class Person:
    def __init__(self, name, at=V((0, 0, 0)), yaw=0.0, outfit="#f2c230", hair="#a86b34", hair_style="short",
                 height=1.0, skin="#f7f6f2", hat=None, hat_color="#24345a", collar=True, patches=("flag", "tag"),
                 tag_text="", trim=None, seed=1):
        self.name, self.R, self.k = name, 0.3 * height, height
        self.rnd = random.Random(seed)
        self.root = _link(bpy.data.objects.new(f"p3_{name}", None))
        self.body = _link(bpy.data.objects.new(f"p3_{name}_body", None)); self.body.parent = self.root
        self.head = _link(bpy.data.objects.new(f"p3_{name}_head", None)); self.head.parent = self.body
        k = height
        self.hip_z, self.body_h, self.body_w = 0.52 * k, 0.62 * k, 0.385 * k
        self.head.location = (0, 0, self.body_h * 0.97 + self.R * 0.82)
        skin_m = mat(f"skin_{skin}", skin, rough=0.5, spec=0.3, emit=0.18)
        hm = sphere(f"{name}_headmesh", self.R, skin_m, scale=(1.0, 0.97, 1.04)); hm.parent = self.head; outline(hm, 0.03 * k)
        cloth = mat(f"cloth_{outfit}", outfit, rough=0.6, spec=0.25, emit=0.05)
        bd = bean(f"{name}_bodymesh", self.body_w, self.body_w * 0.72, self.body_h, cloth)
        bd.location = (0, 0, self.body_h / 2); bd.parent = self.body; outline(bd, 0.028 * k)
        self.parts = [hm, bd]
        if hair_style and hair_style != "none":
            self._hair(hair, hair_style)
        if hat: self._hat(hat, hat_color)
        if collar: self._collar(outfit, trim)
        for ptc in patches: self._patch(ptc, tag_text)
        ink = mat("limb_ink", INK, rough=0.55, spec=0.35)
        self.limbs = {nm: tube_curve(f"{name}_{nm}", 3, 0.024 * k, ink) for nm in ("armL", "armR", "legL", "legR")}
        self.hands, self.feet = {}, {}
        for s in ("L", "R"):
            e = _link(bpy.data.objects.new(f"p3_{name}_hand{s}", None)); self.hands[s] = e
            hb = sphere(f"{name}_handball{s}", 0.046 * k, ink, seg=20, ring=12); hb.parent = e
            f = _link(bpy.data.objects.new(f"p3_{name}_foot{s}", None)); self.feet[s] = f
            fb = sphere(f"{name}_shoe{s}", 1.0, ink, seg=20, ring=12, scale=(0.05 * k, 0.085 * k, 0.035 * k)); fb.parent = f
            fb.location = (0, -0.03 * k, 0.03 * k)
        # state
        self.pos = Track(V(at)); self.yaw = Track(float(yaw)); self.lean = Track(V((0, 0, 0)))
        self.headrot = Track(V((0, 0, 0))); self.hand = {"L": Track(None), "R": Track(None)}
        self.pose_name = Track("rest"); self.float_amt = Track(0.0); self.z_off = Track(0.0)
        self.walks, self.talks, self.waves, self.shakes, self.pops = [], [], [], [], []
        self.faces, self.expr_keys = {}, [(-1e9, "neutral")]
        self.blink_off = self.rnd.uniform(0, 3)
        self.vis = [(-1e9, True)]
        PEOPLE.append(self)

    # ---------------- build helpers
    def _hair(self, col, style):
        R = self.R; hm = _hair_mat(col)
        def keep(c):
            # front hairline high and tufty, back low
            a = math.atan2(c.x, -c.y)
            wav = 0.06 * math.sin(a * 11) + 0.035 * math.sin(a * 23 + 1.3)
            return c.z > R * (0.3 + 0.36 * max(0.0, -c.y / R) + wav * max(0.0, -c.y / R)) - R * 0.25 * max(0, c.y / R)
        hr = sphere(f"{self.name}_hair", R * 1.035, hm, seg=128, ring=64, scale=(1.0, 0.98, 1.05), cut=keep)
        tex = bpy.data.textures.new(f"{self.name}_hairtex", "CLOUDS"); tex.noise_scale = 0.06
        dm = hr.modifiers.new("tuft", "DISPLACE"); dm.texture = tex; dm.strength = 0.03; dm.mid_level = 0.5
        so = hr.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.02
        hr.parent = self.head; outline(hr, 0.014); self.parts.append(hr)
        if style == "bun":
            b = sphere(f"{self.name}_bun", R * 0.32, hm); b.location = (0, R * 0.35, R * 0.95); b.parent = self.head; outline(b, 0.009)
        if style == "spiky":
            for k in range(5):
                a = -0.5 + k * 0.25
                sp = sphere(f"{self.name}_tuft{k}", R * 0.16, hm, scale=(0.7, 0.7, 1.5))
                sp.location = (math.sin(a) * R * 0.6, -R * 0.2, R * 0.95 + 0.02 * (k % 2)); sp.rotation_euler = (0.4, a, 0)
                sp.parent = self.head; outline(sp, 0.008)

    def _hat_logo(self, col, ay, az, cz, w=0.66, dz=0.40):
        """the TruLoader mark on the front panel of the hat, lying on the crown's surface (owner, Dec 28)"""
        from tl_logo import logo, is_dark
        R = self.R; y = ay * math.sqrt(1 - (dz / az) ** 2); n = (y / ay ** 2, dz / az ** 2); L = math.hypot(*n); tilt = math.degrees(math.atan2(n[1], n[0]))
        o = logo((0, -(y + 0.035 * n[0] / L) * R, (cz + dz + 0.035 * n[1] / L) * R), w * R, 0, is_dark(col), tilt=-tilt, name=f"{self.name}_hatlogo", depth=0.012 * R); o.parent = self.head

    def _hat(self, kind, col):
        R = self.R; hm = mat(f"hat_{col}", col, rough=0.6)
        if kind in ("cap", "police_cap"):
            crown = sphere(f"{self.name}_capcrown", R * 1.06, hm, scale=(1.05, 1.05, 0.75), cut=lambda c: c.z > R * 0.05)
            crown.location = (0, 0, R * 0.42); crown.parent = self.head; outline(crown, 0.01)
            br = sphere(f"{self.name}_capbrim", R * 0.75, mat("brim", "#101418", rough=0.4), scale=(1.0, 0.7, 0.07))
            br.location = (0, -R * 0.62, R * 0.48); br.rotation_euler = (math.radians(-12), 0, 0); br.parent = self.head; outline(br, 0.008)
            if LOGO_HATS and kind == "cap": self._hat_logo(col, 1.113, 0.795, 0.42)
            else:
             badge = sphere(f"{self.name}_capbadge", R * 0.14, mat("gold", "#e3b341", rough=0.3, metal=0.8), scale=(1, 0.3, 1))
             badge.location = (0, -R * 0.98, R * 0.72); badge.parent = self.head
        elif kind == "fedora":     # Dec 18: 1930s-50s hat (crown + brim + band)
            crown = sphere(f"{self.name}_fcrown", R * 0.78, hm, scale=(1.0, 0.92, 0.62), cut=lambda c: c.z > -R * 0.1)
            crown.location = (0, 0, R * 0.92); crown.parent = self.head; outline(crown, 0.01)
            band_ = sphere(f"{self.name}_fband", R * 0.8, mat("fband", "#141417", rough=0.5), scale=(1.0, 0.93, 0.12))
            band_.location = (0, 0, R * 0.9); band_.parent = self.head
            br = sphere(f"{self.name}_fbrim", R * 1.25, hm, scale=(1.0, 0.95, 0.05)); br.location = (0, 0, R * 0.82); br.parent = self.head; outline(br, 0.008)
            if LOGO_HATS: self._hat_logo(col, 0.745, 0.50, 0.92, w=0.5, dz=0.24)
        elif kind == "flatcap":    # newsboy / dock cap
            crown = sphere(f"{self.name}_fccrown", R * 1.04, hm, scale=(1.08, 1.12, 0.5), cut=lambda c: c.z > R * 0.05)
            crown.location = (0, -R * 0.06, R * 0.55); crown.rotation_euler = (math.radians(-8), 0, 0); crown.parent = self.head; outline(crown, 0.01)
            br = sphere(f"{self.name}_fcbrim", R * 0.6, hm, scale=(1.0, 0.6, 0.07)); br.location = (0, -R * 0.78, R * 0.5)
            if LOGO_HATS: self._hat_logo(col, 1.24, 0.60, 0.55, w=0.5, dz=0.26)
            br.rotation_euler = (math.radians(-10), 0, 0); br.parent = self.head; outline(br, 0.008)
        elif kind == "hardhat":
            crown = sphere(f"{self.name}_hhcrown", R * 1.08, hm, scale=(1.0, 1.05, 0.72), cut=lambda c: c.z > R * 0.02)
            crown.location = (0, 0, R * 0.45); crown.parent = self.head; outline(crown, 0.01)
            br = sphere(f"{self.name}_hhbrim", R * 1.22, hm, scale=(1.0, 1.05, 0.05)); br.location = (0, 0, R * 0.47); br.parent = self.head; outline(br, 0.008)
            if LOGO_HATS: self._hat_logo(col, 1.134, 0.778, 0.45)
            ridge = sphere(f"{self.name}_hhridge", R * 0.2, hm, scale=(0.5, 4.2, 0.5)); ridge.location = (0, 0, R * 1.2); ridge.parent = self.head
        elif kind == "headset":
            band = bpy.data.curves.new(f"{self.name}_band", "CURVE"); band.dimensions = "3D"; band.bevel_depth = 0.012
            sp = band.splines.new("NURBS"); sp.points.add(4); sp.order_u = 3; sp.use_endpoint_u = True
            for i, a in enumerate((-90, -45, 0, 45, 90)):
                r = math.radians(a); sp.points[i].co = (math.sin(r) * R * 1.07, 0.05 * R, math.cos(r) * R * 1.07, 1)
            ob = _link(bpy.data.objects.new(f"{self.name}_headset", band)); band.materials.append(mat("hs", "#202024")); ob.parent = self.head
            for s in (-1, 1):
                cup = sphere(f"{self.name}_cup{s}", R * 0.24, mat("hs", "#202024"), scale=(0.55, 1, 1)); cup.location = (s * R * 1.02, 0, 0); cup.parent = self.head; outline(cup, 0.008)
            mic = tube_curve(f"{self.name}_mic", 3, 0.006, mat("hs", "#202024"))
            for i, p in enumerate(((-R * 1.02, -0.05, -0.05), (-R * 0.9, -R * 0.7, -R * 0.45), (-R * 0.35, -R * 1.0, -R * 0.42))):
                mic.data.splines[0].points[i].co = (*p, 1)
            mic.parent = self.head

    def _collar(self, outfit, trim):
        R = self.R; c = trim or outfit
        m = mat(f"collar_{c}", c, rough=0.7); z = self.body_h * 0.95; d = self.body_w * 0.36
        for s in (-1, 1):
            bm = bmesh.new()
            vs = [bm.verts.new(p) for p in ((0, -d - 0.004, z - 0.11), (s * 0.12 * self.k, -d * 0.86 - 0.004, z + 0.015), (s * 0.02, -d * 0.96 - 0.004, z + 0.02))]
            bm.faces.new(vs if s > 0 else vs[::-1])
            ob = _mesh_from_bm(bm, f"{self.name}_collar{s}", m); ob.parent = self.body
            so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.012; outline(ob, 0.006)
        for i in range(2):
            bt = sphere(f"{self.name}_btn{i}", 0.016 * self.k, mat("btn", "#f4f4f0"), scale=(1, 0.5, 1))
            bt.location = (0, -self.body_w * 0.355, z - 0.15 - 0.07 * i); bt.parent = self.body; outline(bt, 0.004)

    def _patch(self, kind, text):
        z = self.body_h * 0.78; d = self.body_w * 0.35
        if kind == "flag":
            p = _link(bpy.data.objects.new(f"{self.name}_flag", None)); p.parent = self.body
            base = sphere(f"{self.name}_flagbg", 1, mat("flagw", "#f4f4f0"), seg=4, ring=2, scale=(0.045, 0.004, 0.03))
            for i in range(3):
                st = sphere(f"{self.name}_flagst{i}", 1, mat("flagr", "#c8202e"), seg=4, ring=2, scale=(0.045, 0.003, 0.004))
                st.location = (0, -0.002, -0.018 + 0.018 * i); st.parent = base
            bl = sphere(f"{self.name}_flagbl", 1, mat("flagb", "#1d3170"), seg=4, ring=2, scale=(0.02, 0.003, 0.014))
            bl.location = (-0.025, -0.003, 0.014); bl.parent = base
            base.location = (-0.1 * self.k, -d - 0.005, z); base.rotation_euler = (0, 0, math.radians(12)); base.parent = self.body
        elif kind == "tag":
            tg = sphere(f"{self.name}_tag", 1, mat("tag", "#f4f1e6", rough=0.8), seg=4, ring=2, scale=(0.075, 0.004, 0.028))
            tg.location = (0.09 * self.k, -d - 0.006, z - 0.05); tg.rotation_euler = (0, 0, math.radians(-14)); tg.parent = self.body
            if text:
                cu = bpy.data.curves.new(f"{self.name}_tagtxt", "FONT"); cu.body = text; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.size = 0.032
                t = _link(bpy.data.objects.new(f"{self.name}_tagtxt", cu)); cu.materials.append(mat("face_ink", INK, rough=0.7))
                t.rotation_euler = (math.radians(90), 0, 0); t.location = (0, -0.006, 0); t.parent = tg

    # ---------------- actions (times in seconds)
    def expr(self, t, kind):
        self.expr_keys.append((t, kind)); self.expr_keys.sort(key=lambda k: k[0])
        if kind not in self.faces: self.faces[kind] = Face(self, kind)

    def pose(self, t, kind, side=1, dur=0.32):
        """a gesture: hand targets eased in over dur. side=1 uses the +x hand for one-handed poses, -1 the -x hand"""
        dur = dur / TEMPO; a, b = POSES[kind]
        if BOUNCE > 0 and t > 0: self.pops.append(t)
        A, B = ("L", "R") if side > 0 else ("R", "L")
        def mir(p): return None if p is None else V((p[0] * side, p[1], p[2]))
        self.hand[A].set(t, mir(a), dur)
        self.hand[B].set(t, mir(b) if b is not None else None, dur)
        self.pose_name.set(t, kind, 0)
        if kind == "wave": self.waves.append((t + dur, A))

    def hand_to(self, t, s, p, dur=0.3):
        """move one hand ('L' = +x side, 'R' = -x side) to a char-frame point (None = rest)"""
        self.hand[s].set(t, None if p is None else V(p), dur / TEMPO)

    def look(self, t, yaw=0.0, pitch=0.0, roll=0.0, dur=0.35):
        self.headrot.set(t, V((math.radians(pitch), math.radians(roll), math.radians(yaw))), dur / TEMPO)

    def lean_to(self, t, pitch=0.0, roll=0.0, dur=0.4):
        self.lean.set(t, V((math.radians(pitch), math.radians(roll), 0)), dur / TEMPO)

    def turn(self, t, yaw, dur=0.35): self.yaw.set(t, float(yaw), dur / TEMPO)

    def liven(self, t0, t1, every=1.3, seed=None, poses=("raise", "point", "shrug", "hips", "wave", "chin", "cross", "rest", "fist"),
              faces=("happy", "talk", "grin", "smug", "shocked", "laugh", "neutral")):
        """keep a background person busy and playful: a new gesture, face and head turn every ~`every` s (owner Dec 18: everything faster)"""
        r = random.Random(seed if seed is not None else hash(self.name) & 0xffff)
        t = t0 + r.uniform(0, every)
        while t < t1:
            self.pose(t, r.choice(poses), side=r.choice((1, -1)))
            self.expr(t, r.choice(faces)); self.look(t, yaw=r.uniform(-40, 40), pitch=r.uniform(-8, 8))
            if r.random() < 0.45: self.say(t, t + r.uniform(0.6, 1.4))
            t += every * r.uniform(0.6, 1.3) / TEMPO

    def walk(self, t0, t1, to, hz=1.6, face=True):
        p0 = self.pos.at(t0)
        self.pos.set(t0, V(p0), 0); self.pos.set(t0 + 0.001, V(to), t1 - t0 - 0.001)
        if face:
            d = V(to) - V(p0)
            if d.length > 0.05:
                self.turn(t0 - 0.15, math.degrees(math.atan2(d.x, -d.y)), 0.25)
        self.walks.append((t0, t1, hz))

    def move(self, t0, t1, to):
        self.pos.set(t0, V(self.pos.at(t0)), 0); self.pos.set(t0 + 0.001, V(to), max(0.001, t1 - t0 - 0.001))

    def jump(self, t, to):
        """teleport (put it on a hard cut)"""
        self.pos.set(t, V(to), 0)

    def say(self, t0, t1): self.talks.append((t0, t1))

    def floaty(self, t, amt=1.0, dur=0.8): self.float_amt.set(t, amt, dur)

    def rise(self, t, dz, dur=0.6): self.z_off.set(t, dz, dur)

    def shake(self, t0, t1, amp=4.0): self.shakes.append((t0, t1, amp))

    def hide(self, t): self.vis.append((t, False)); self.vis.sort(key=lambda k: k[0])

    def show(self, t): self.vis.append((t, True)); self.vis.sort(key=lambda k: k[0])

    def hold(self, side, ob, offset=(0, -0.05, 0), rot=(0, 0, 0)):
        """the object rides in that hand from now on (coherent grip: it moves with the hand)"""
        ob.parent = self.hands[side]; ob["held"] = 1; ob.location = offset; ob.rotation_euler = Euler([math.radians(a) for a in rot])
        return ob

    # ---------------- bake
    def _state(self, t):
        pos = V(self.pos.at(t)); yaw = math.radians(self.yaw.at(t)); lean = V(self.lean.at(t))
        fl = self.float_amt.at(t); zo = self.z_off.at(t)
        walking = None
        for (a, b, hz) in self.walks:
            if a <= t <= b: walking = (t - a, hz * (TEMPO ** 0.5))
        breath = math.sin(t * 2 * math.pi * 0.35 * TEMPO + self.blink_off)
        bob = 0.0; stride = 0.0; ph = 0.0
        if walking:
            ph = walking[0] * walking[1] * 2 * math.pi
            bob = abs(math.sin(ph)) * 0.035 * (1 + 1.5 * BOUNCE) * self.k; stride = 1.0
        elif BOUNCE > 0:                     # playful idle bop (each person on their own beat)
            bob = BOUNCE * 0.022 * self.k * abs(math.sin(t * 2 * math.pi * 0.9 * TEMPO + self.blink_off * 2.1))
        z_float = fl * (0.12 * math.sin(t * 1.3 + self.blink_off) + 0.25)
        return dict(pos=pos, yaw=yaw, lean=lean, fl=fl, zo=zo + z_float, bob=bob, stride=stride, ph=ph, breath=breath)

    def _bake_frame(self, f, t):
        s = self._state(t); k = self.k
        self.root.location = s["pos"] + V((0, 0, s["zo"] + s["bob"])); self.root.rotation_euler = (0, 0, s["yaw"])
        sway = 0.025 * (1 + BOUNCE) * math.sin(t * 1.1 * TEMPO + self.blink_off) * (1 - 0.6 * s["stride"])
        tw = 0.0
        for (a, b, amp) in self.shakes:
            if a <= t <= b: tw += math.radians(amp) * math.sin((t - a) * 40) * (1 - (t - a) / (b - a))
        lean = s["lean"]
        self.body.location = (0, 0, self.hip_z - 0.04 * k)
        self.body.rotation_euler = (lean.x + 0.03 * s["stride"] + 0.04 * s["fl"] * math.sin(t * 0.9), lean.y + sway * 0.5 + tw, sway * 0.4)
        sq = 1 + 0.012 * s["breath"]
        for tp in self.pops:                 # squash-and-stretch pop on every gesture
            if tp <= t <= tp + 0.35: sq += 0.07 * BOUNCE * math.sin((t - tp) / 0.35 * math.pi) * math.cos((t - tp) / 0.35 * math.pi * 2)
        self.body.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        hr = V(self.headrot.at(t))
        talk = any(a <= t <= b for (a, b) in self.talks)
        nod = 0.05 * (1 + BOUNCE) * math.sin(t * 7.0 * TEMPO) if talk else 0.0
        self.head.rotation_euler = (hr.x + nod + 0.03 * math.sin(t * 0.8 + 1), hr.y + 0.04 * math.sin(t * 0.6 + self.blink_off), hr.z + 0.05 * math.sin(t * 0.5))
        for ob in (self.root, self.body, self.head):
            ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
        self.body.keyframe_insert("scale", frame=f)
        # visibility: faces swap on the expression, blinks hide the eyes, the whole person can hide; keyed only on change
        cur = "neutral"
        for (tk, kind) in self.expr_keys:
            if t >= tk: cur = kind
        blink = ((t + self.blink_off) % 3.3) < 0.1
        vis = True
        for (tk, v) in self.vis:
            if t >= tk: vis = v
        want = {}
        for kind, fc in self.faces.items():
            on = kind == cur and vis
            for ob in fc.parts:
                h = not on
                if on and blink and "eye" in ob.name and FACES[kind]["eyes"][0] == "dot": h = True
                want[ob] = h
        if not hasattr(self, "_rest"):
            fp = {o for fc in self.faces.values() for o in fc.parts}
            roots = [self.root] + list(self.limbs.values()) + list(self.hands.values()) + list(self.feet.values())
            allo = set()
            for r in roots:
                allo.add(r); allo.update(r.children_recursive)
            self._rest = [o for o in allo if o not in fp and not o.get("held")]
            self._last = {}
        for ob in self._rest: want[ob] = not vis
        for ob, h in want.items():
            if self._last.get(ob) != h:
                ob.hide_render = h; ob.hide_viewport = h
                ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)
                self._last[ob] = h
        # limbs (world space)
        self._mw = self._world(t, s)
        bodyM = self._mw @ Matrix.Translation((0, 0, 0))
        root = Matrix.Translation(self.root.location) @ Euler(self.root.rotation_euler).to_matrix().to_4x4()
        bodyw = root @ Matrix.Translation(self.body.location) @ Euler(self.body.rotation_euler).to_matrix().to_4x4()
        def W_(p, M=root): return M @ V(p)
        sh_z = self.body_h * 0.8; sh_x = self.body_w * 0.43
        for side, sx in (("L", 1), ("R", -1)):
            S = W_((sx * sh_x, 0, sh_z), bodyw)
            tgt = self.hand[side].at(t)
            rest = V((sx * 0.21 * k, 0.02, 0.6 * k))
            if tgt is None: tgt = rest
            tgt = V(tgt)
            if s["stride"] and self.hand[side].at(t) is None:
                tgt = tgt + V((0, 0.12 * math.sin(s["ph"] + (0 if sx > 0 else math.pi)), 0.03))
            if s["fl"] > 0.01:
                tgt = tgt + V((0.05 * math.sin(t * 1.7 + sx), 0.03 * math.cos(t * 1.3), 0.06 * math.sin(t * 1.1 + sx))) * s["fl"]
            if tgt.z < 0.5 * k and s["fl"] < 0.01: tgt.z = 0.5 * k
            # idle micro-motion
            tgt = tgt + V((0.006 * math.sin(t * 2 + sx), 0, 0.008 * math.sin(t * 1.6 + sx)))
            for (tw0, wside) in self.waves:
                if wside == side and t >= tw0 and self.pose_name.at(t) == "wave":
                    tgt = tgt + V((0.07 * math.sin((t - tw0) * 2 * math.pi * 2.2), 0, 0))
            H = W_(tgt)
            self.hands[side].location = H; self.hands[side].keyframe_insert("location", frame=f)
            self.hands[side].rotation_euler = self.root.rotation_euler; self.hands[side].keyframe_insert("rotation_euler", frame=f)
            pole = (bodyw.to_3x3() @ V((sx * 0.8, 0.5, -0.6))).normalized()
            self._limb(self.limbs["arm" + side], S, H, 0.32 * k, pole, f)
            Hp = W_((sx * 0.09 * k, 0, 0.02), bodyw)
            fx = sx * 0.11 * k; fy = 0.0; fz = 0.0
            if s["stride"]:
                a = s["ph"] + (0 if sx > 0 else math.pi)
                fy = -0.14 * k * math.sin(a); fz = max(0, math.cos(a)) * 0.07 * k
            if s["fl"] > 0.01:
                fy += 0.08 * math.sin(t * 1.2 + sx) * s["fl"]; fz += 0.15 * s["fl"] + 0.05 * math.sin(t * 1.5 + sx) * s["fl"]
            F = W_((fx, fy, fz - s["bob"] - s["zo"] * (1 - s["fl"])))
            self.feet[side].location = F; self.feet[side].rotation_euler = self.root.rotation_euler
            self.feet[side].keyframe_insert("location", frame=f); self.feet[side].keyframe_insert("rotation_euler", frame=f)
            self._limb(self.limbs["leg" + side], Hp, F + V((0, 0, 0.035 * k)), 0.262 * k,
                       (root.to_3x3() @ V((sx * 0.15, -1.0, 0.0))).normalized(), f)

    def _world(self, t, s): return Matrix.Identity(4)

    def _limb(self, ob, A, B, seg, pole, f):
        d = (B - A).length; mid = (A + B) / 2
        if d < 2 * seg:
            h = math.sqrt(max(seg * seg - (d / 2) ** 2, 0))
            ax = (B - A).normalized() if d > 1e-4 else V((0, 0, 1))
            pv = (pole - ax * pole.dot(ax)); pv = pv.normalized() if pv.length > 1e-4 else V((1, 0, 0))
            mid = mid + pv * h * 1.15
        sp = ob.data.splines[0]
        for i, p in enumerate((A, mid, B)):
            sp.points[i].co = (*p, 1); sp.points[i].keyframe_insert("co", frame=f)


LOGO_HATS = False      # realism() turns it on: caps and hard hats carry the TruLoader mark
FRAMES = None   # set to a list of frame numbers to bake only those (render chunks / stills)


def bake_people(t0=0.0, t1=None, step=1):
    sc = bpy.context.scene; f0, f1 = sc.frame_start, sc.frame_end
    if t1 is not None: f1 = int(t1 * _fps())
    frames = sorted(set(FRAMES)) if FRAMES else list(range(int(t0 * _fps()), f1 + 1, step))
    for p in PEOPLE:
        for f in frames:
            p._bake_frame(f, f / _fps())
    # constant interpolation for visibility keys, smooth for motion
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                if "hide" in fc.data_path:
                    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    for cu in bpy.data.curves:
        ad = cu.animation_data
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


def _fcurves(action):
    try:
        return list(action.fcurves)
    except Exception:
        out = []
        for layer in getattr(action, "layers", []):
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
        return out
