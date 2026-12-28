"""the TruLoader mark as clean geometry (traced from the owner's logo, Dec 28). logo_mesh(w) faces -Y, centred on its origin."""
import math
import bpy, bmesh
from mathutils import Vector as V

_BLUE = [(390, 673, 5), (612, 435, 20), (893, 435, 22), (967, 539, 22), (778, 809, 26), (462, 809, 5), (566, 692, 20), (700, 692, 18), (808, 550, 2), (670, 550, 20), (557, 673, 18)]
_GOLD = [(284, 809, 5), (384, 692, 16), (530, 692, 5), (430, 809, 16)]
ASPECT = (809 - 435) / (967 - 284)


def _round(pts, n=5):
    out = []
    for i, (x, y, r) in enumerate(pts):
        p, a, b = V((x, y)), V(pts[i - 1][:2]), V(pts[(i + 1) % len(pts)][:2]); da, db = (a - p).normalized(), (b - p).normalized()
        k = min(r * 1.4, (a - p).length * .4, (b - p).length * .4); s, e = p + da * k, p + db * k
        for j in range(n + 1): t = j / n; out.append(s * (1 - t) ** 2 + p * 2 * t * (1 - t) + e * t * t)
    return out


def _mat(name, col, emit=0.12):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    c = tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in (int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .4; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit; return m


def logo_mesh(w=1.0, on_dark=False, depth=0.01):
    """on_dark: the blue shape turns white so it reads on a blue / dark / coloured surface"""
    key = f"tl_logo_{w:.3f}_{int(on_dark)}_{depth}"; me = bpy.data.meshes.get(key)
    if me: return me
    bm = bmesh.new(); s = w / (967 - 284); cx, cy = (967 + 284) / 2, (809 + 435) / 2
    for mi, pts in enumerate((_BLUE, _GOLD)):
        vs = [bm.verts.new(((p.x - cx) * s, 0, (cy - p.y) * s)) for p in _round(pts)]; es = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        fs = [f for f in bmesh.ops.triangle_fill(bm, use_beauty=True, edges=es)["geom"] if isinstance(f, bmesh.types.BMFace)]
        ex = bmesh.ops.extrude_face_region(bm, geom=fs)["geom"]
        for v in ex:
            if isinstance(v, bmesh.types.BMVert): v.co.y -= depth
        for f in bm.faces:
            if f.index == -1 or f.material_index == 0 and mi and all(v.co.x * 1 and (v in set(vs) or True) for v in f.verts): pass
        for f in fs + [g for g in ex if isinstance(g, bmesh.types.BMFace)]: f.material_index = mi
        ring = set(vs) | {g for g in ex if isinstance(g, bmesh.types.BMVert)}
        for f in bm.faces:
            if all(v in ring for v in f.verts): f.material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free()
    me.materials.append(_mat("fx_tl_white", "#ffffff") if on_dark else _mat("fx_tl_blue", "#0069ff")); me.materials.append(_mat("fx_tl_gold", "#ffc107")); return me


def is_dark(col):
    try: r, g, b = (int(col[i:i + 2], 16) for i in (1, 3, 5)); return .3 * r + .59 * g + .11 * b < 185
    except Exception: return True


def logo(at=(0, 0, 0), w=1.0, yaw=0.0, on_dark=False, tilt=0.0, name="tl_logo", depth=0.01):
    o = bpy.data.objects.new(name, logo_mesh(w, on_dark, depth)); bpy.context.scene.collection.objects.link(o)
    o.location = at; o.rotation_euler = (math.radians(tilt), 0, math.radians(yaw)); return o
