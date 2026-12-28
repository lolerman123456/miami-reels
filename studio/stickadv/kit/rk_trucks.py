"""rk_trucks (owner, Dec 28: "windows, doors, cabins, different truck brands, sizes, builds, colours, the logo on the trucks").
With realism() on, rk_modern.semi() and pickup() come from here automatically.

    truck(at, model="longnose", sleeper=1.6, cab="#c8352f", stripe="#f4f4f0", trailer_type="reefer", trailer="#f4f4f0")
    models:   longnose (classic long square hood, stacks) | aero (sloped modern highway tractor) | vocational (blocky day cab) | cabover (flat face)
    sleeper:  0 day cab | 1.2 mid | 1.8 big sleeper           trailer_type: van | reefer | flatbed | container | None (bobtail)
    length:   14.6 = 53 ft | 8.0 = 28 ft pup                  driver: a stickman at the wheel (hat with the logo)
    box_truck(at, ...)   pickup(at, ...)   fleet(k) -> ready-made varied settings
The silhouettes are inspired by real American trucks but carry no maker's badge: only TruLoader's own logo is used."""
import math, random
import bpy, bmesh
from mathutils import Vector as V, noise as mnoise
import rk
from rk import M, box, cyl, ball, torus, tube, group, light, text, _link
import rk_modern as km
from rk_modern import PAINT, CHROME, DARK, RUBBER, emit_mat, wheel
from tl_logo import logo, is_dark

INT = M("#4a4e57", rough=0.85); SEAT = M("#30343c", rough=0.9); BLK = M("#111215", rough=0.55); STEEL = M("#8e949c", rough=0.35, metal=0.85)
FLEET = [dict(model="longnose", sleeper=1.6, cab="#b3202a", stripe="#f2efe6", trailer_type="van", trailer="#f0efe9"),
         dict(model="aero", sleeper=1.8, cab="#f1f1ec", stripe="#0069ff", trailer_type="reefer", trailer="#f4f4f0"),
         dict(model="vocational", sleeper=0, cab="#e8a013", stripe="#17181b", trailer_type="flatbed"),
         dict(model="cabover", sleeper=0, cab="#1f7a4c", stripe="#f2c230", trailer_type="container", trailer="#c4552d"),
         dict(model="aero", sleeper=1.2, cab="#0069ff", stripe="#ffc107", trailer_type="van", trailer="#f0efe9"),
         dict(model="longnose", sleeper=1.2, cab="#2b1d4d", stripe="#c9a24a", trailer_type="flatbed"),
         dict(model="aero", sleeper=1.8, cab="#23262b", stripe="#e2e4e8", trailer_type="van", trailer="#d9dadc"),
         dict(model="longnose", sleeper=0, cab="#e8641b", stripe="#f7f3e8", trailer_type="reefer", trailer="#f4f4f0")]
def fleet(k): return dict(FLEET[k % len(FLEET)])


# ------------------------------------------------------------------------------------------------ geometry helpers
def glass(tint=(0.05, 0.09, 0.12), alpha=0.30):
    m = bpy.data.materials.get("fx_window")
    if m: return m
    m = bpy.data.materials.new("fx_window"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint, 1); b.inputs["Roughness"].default_value = 0.02; b.inputs["Specular IOR Level"].default_value = 0.9
    fr = nt.nodes.new("ShaderNodeLayerWeight"); fr.inputs["Blend"].default_value = 0.35; mp = nt.nodes.new("ShaderNodeMapRange")          # see-through head on, reflective at a glance
    mp.inputs["To Min"].default_value = alpha; mp.inputs["To Max"].default_value = 0.9; nt.links.new(fr.outputs["Facing"], mp.inputs["Value"]); nt.links.new(mp.outputs[0], b.inputs["Alpha"])
    try: m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True
    except Exception: pass
    return m


def rounded(pts, r=0.06, n=4):
    out = []
    for i, p in enumerate(pts):
        p, a, b = V(p), V(pts[i - 1]), V(pts[(i + 1) % len(pts)]); k = min(r, (a - p).length * .45, (b - p).length * .45); s, e = p + (a - p).normalized() * k, p + (b - p).normalized() * k
        for j in range(n + 1): t = j / n; out.append(tuple(s * (1 - t) ** 2 + p * 2 * t * (1 - t) + e * t * t))
    return out


def grow(pts, d):
    c = sum((V(p) for p in pts), V((0, 0))) / len(pts); return [tuple(V(p) + V((math.copysign(d, p[0] - c.x), math.copysign(d, p[1] - c.y)))) for p in pts]


def plate(pts, holes, O, U, W, th, m, name):
    """a flat panel with window holes: 2D points (u, w) -> O + U*u + W*w, thickness th along U x W"""
    bm = bmesh.new(); O, U, W = V(O), V(U), V(W); N = U.cross(W).normalized() * th; es = []
    for loop in [pts] + list(holes):
        vs = [bm.verts.new(O + U * p[0] + W * p[1]) for p in loop]; es += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    fs = [f for f in bmesh.ops.triangle_fill(bm, use_beauty=True, edges=es)["geom"] if isinstance(f, bmesh.types.BMFace)]
    for g in bmesh.ops.extrude_face_region(bm, geom=fs)["geom"]:
        if isinstance(g, bmesh.types.BMVert): g.co += N
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); return _link(bpy.data.objects.new(name, me))


def loft(o, sections, m, name, seg=4):
    """a smooth body through rounded sections (x, z bottom, z top, half width bottom, half width top, corner radius)"""
    bm = bmesh.new(); rings = []
    for x, z0, z1, w0, w1, r in sections:
        pts = rounded([(-w0, z0), (w0, z0), (w1, z1), (-w1, z1)], r * 1.5, seg); rings.append([bm.verts.new((x, y, z)) for y, z in pts])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    try: me.set_sharp_from_angle(angle=math.radians(38))
    except Exception: pass
    me.materials.append(m); ob = _link(bpy.data.objects.new(name, me)); ob.location = o; return ob


def fender(o, x, y, z, r, w, a0, a1, m, name, th=0.035):
    """a curved mudguard over a wheel, a0..a1 degrees (0 = front, 90 = top)"""
    bm = bmesh.new(); n = 18; L = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); L.append([bm.verts.new((x + math.cos(a) * q, y + s * w / 2, z + math.sin(a) * q)) for q, s in ((r, -1), (r, 1), (r + th, 1), (r + th, -1))])
    for a, b in zip(L, L[1:]):
        for i in range(4): j = (i + 1) % 4; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(L[0]); bm.faces.new(L[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    ob = _link(bpy.data.objects.new(name, me)); ob.location = o; return ob


def wordmark(at, w, yaw=0.0, on_dark=False, name="tl_word"):
    """the mark + the name, as painted on a trailer. Faces -Y at yaw 0; `at` = centre, w = total width"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = lambda u: V(at) + V((c * u, s * u, 0)); lw = w * 0.24
    lg = logo(q(-w / 2 + lw / 2), lw, yaw, on_dark, name=name + "_mark"); m = M("#ffffff" if on_dark else "#0b2f6b", rough=0.4)
    tx = text("TruLoader", q(-w / 2 + lw * 1.14) + V((s * 0.01, -c * 0.01, 0)), w * 0.158, m, rot=(90, 0, yaw), align="LEFT", font=km.FONT, extrude=0.004, name=name + "_text"); return [lg, tx]


# ------------------------------------------------------------------------------------------------ the cab
def _driver(o, x, y, z, name, hat="#0069ff", shirt="#c8352f", seed=1):
    W_ = M("#f7f6f2", rough=0.5, emit=0.12); K = M("#0c0c0e", rough=0.4); hm = M(hat or "#7a3a1a", rough=0.6); A = lambda a, b, c: V(o) + V((x + a, y + b, z + c)); R = 0.23
    P = [ball(0.21, A(-0.02, 0, 0.22), M(shirt, rough=0.8), scale=(0.9, 1.0, 1.35), name=name + "_drv"), ball(R, A(0.03, 0, 0.68), W_, name=name + "_drv")]
    for s in (-1, 1):
        P.append(ball(0.03, A(0.03 + R * 0.95, s * 0.075, 0.70), K, scale=(0.4, 1, 1.5), name=name + "_drv")); P.append(tube([A(0, s * 0.19, 0.36), A(0.2, s * 0.26, 0.22), A(0.42, s * 0.13, 0.33)], 0.028, K, name=name + "_drv")); P.append(ball(0.05, A(0.42, s * 0.13, 0.34), K, name=name + "_drv"))
    P.append(box((0.02, 0.1, 0.018), A(0.03 + R * 0.97, 0, 0.60), K, bevel=0.0, name=name + "_drv"))
    if not hat: P.append(ball(R * 1.05, A(-0.02, 0, 0.76), hm, scale=(0.98, 1.03, 0.78), name=name + "_drv"))
    if hat:
        P.append(ball(R * 1.08, A(0.02, 0, 0.77), hm, scale=(1.02, 1.02, 0.72), name=name + "_drv")); P.append(ball(R * 0.75, A(0.23, 0, 0.785), hm, scale=(0.8, 1, 0.07), name=name + "_drv"))
        P.append(logo(A(0.02 + R * 1.0, 0, 0.865), 0.15, 90, is_dark(hat), tilt=-35, name=name + "_drv"))
    return P


def cab(o, name, col, xb, xf, xt, z0, zs, zt, hw, split=False, crew=False, driver=True, door_logo=True, rear_window=True, stripe=None, hat="#0069ff", seed=1, big=True):
    """the cab shell with real openings: doors, glass, seals, dash, seats, steering wheel, a driver. x's and z's in vehicle space"""
    P, PM, GL = [], PAINT(col), glass(); n = name + "_cab"; A = lambda x, y, z: V(o) + V((x, y, z)); ap = lambda z: xt + (xf - xt) * (zt - z) / (zt - zs)      # the A pillar line
    top, sill, k = zt - 0.17 * (zt - zs) - 0.04, zs + 0.03, (1.0 if big else 0.7)
    dw = 1.18 * k; wins = [[(xf - dw, sill), (ap(sill) - 0.15 * k, sill), (ap(top) - 0.15 * k, top), (xf - dw, top)]]; doors = [(xf - dw - 0.08, xf - 0.06)]
    if crew: wins.append([(xf - 2 * dw - 0.1, sill), (xf - dw - 0.13, sill), (xf - dw - 0.13, top), (xf - 2 * dw + 0.12, top)]); doors.append((xf - 2 * dw - 0.14, xf - dw - 0.1))
    outl = rounded([(xb, z0), (xf, z0), (xf, zs), (xt, zt), (xb, zt)], 0.05); wr = [rounded(w, 0.07 * k) for w in wins]
    for sy in (-1, 1):
        S = lambda d: V(o) + V((0, sy * (hw + d), 0)); U = (sy * -1.0, 0, 0); mir = lambda pts: [(p[0] * -sy, p[1]) for p in pts]      # U x W points outward on both sides
        th = 0.05
        P.append(plate(mir(outl), [mir(w) for w in wr], S(-th), U, (0, 0, 1), th, PM, n + "_side"))
        for w, ww, (d0, d1) in zip(wr, wins, doors):
            P.append(plate(mir(w), [], S(-0.03), U, (0, 0, 1), 0.008, GL, n + "_glass"))
            P.append(plate(mir(rounded(grow(ww, 0.035 * k), 0.09 * k)), [mir(w)], S(-0.004), U, (0, 0, 1), 0.016, BLK, n + "_seal"))
            dz0 = z0 + 0.10; dt = zt - 0.05; dr = rounded([(d0, dz0), (d1, dz0), (d1, zs - 0.02), (min(d1, ap(dt) - 0.05), dt), (d0, dt)], 0.08 * k); di = rounded([(d0 + 0.016, dz0 + 0.016), (d1 - 0.016, dz0 + 0.016), (d1 - 0.016, zs - 0.03), (min(d1, ap(dt) - 0.05) - 0.016, dt - 0.016), (d0 + 0.016, dt - 0.016)], 0.07 * k)
            P.append(plate(mir(dr), [mir(di)], S(-0.004), U, (0, 0, 1), 0.007, BLK, n + "_doorgap"))
            P.append(box((0.20 * k, 0.045, 0.045 * k), A(d0 + 0.18 * k, sy * (hw + 0.03), zs - 0.16 * k), CHROME, bevel=0.015, origin="center", name=n + "_handle"))
            for hz in (0.25, 0.8): P.append(box((0.05, 0.03, 0.09 * k), A(d1 - 0.01, sy * (hw + 0.012), z0 + (zs - z0) * hz), PM, bevel=0.008, name=n + "_hinge"))
        vx = xf - 0.40 * k; P.append(box((0.025, 0.02, top - sill - 0.0), A(min(vx, ap(top) - 0.18), sy * (hw - 0.015), sill), BLK, bevel=0.0, name=n + "_vent"))
        if stripe:
            zc = z0 + (zs - z0) * 0.30
            P.append(plate(mir([(xb + 0.02, zc), (xf - 0.02, zc + 0.10), (xf - 0.02, zc + 0.22 * k), (xb + 0.02, zc + 0.12 * k)]), [], S(-0.004), U, (0, 0, 1), 0.009, PAINT(stripe), n + "_stripe"))
        if door_logo: P.append(logo(A((doors[0][0] + doors[0][1]) / 2, sy * (hw + 0.012), z0 + (zs - z0) * 0.62), 0.62 * k, 0 if sy < 0 else 180, is_dark(col), name=n + "_logo"))
        if big:
            P.append(cyl(0.017, zt - z0 - 0.9, A(doors[0][0] - 0.07, sy * (hw + 0.07), z0 + 0.45), CHROME, seg=10, name=n + "_grab"))
            P.append(box((0.55, 0.16, 0.035), A(xf - 0.62, sy * (hw + 0.03), z0 - 0.20), STEEL, bevel=0.01, name=n + "_step"))
        mx = xf - 0.02; mz = zs + (0.28 if big else 0.12); mh = 0.62 if big else 0.20                                         # mirrors: arm, housing, silvered face, convex
        for dz in ((0.08, mh - 0.06) if big else (0.06,)): P.append(tube([A(mx - 0.05, sy * hw, mz + dz), A(mx + 0.06, sy * (hw + 0.16), mz + dz), A(mx + 0.05, sy * (hw + 0.28), mz + dz)], 0.014, CHROME if big else BLK, name=n + "_arm"))
        P.append(box((0.10, 0.24 * k, mh), A(mx + 0.06, sy * (hw + 0.28), mz), CHROME if split else BLK if big else PM, bevel=0.03, name=n + "_mirror")); P.append(box((0.006, 0.19 * k, mh * 0.62), A(mx + 0.006, sy * (hw + 0.28), mz + mh * 0.32), M("#dfe8ee", rough=0.02, metal=1.0), bevel=0.0, name=n + "_mirface"))
        if big: P.append(ball(0.09, A(mx + 0.012, sy * (hw + 0.28), mz + mh * 0.17), M("#dfe8ee", rough=0.02, metal=1.0), scale=(0.15, 1, 0.8), name=n + "_convex"))
    # windshield frame + glass on the raked plane
    B, T_ = V((xf, 0, zs)), V((xt, 0, zt)); W = (T_ - B).normalized(); H = (T_ - B).length; U = V((0, 1, 0)); e = 0.10 * k; O = V(o) + B; inn = [(-hw + e, 0.05), (hw - e, 0.05), (hw - e - 0.03, H - 0.13 * k), (-hw + e + 0.03, H - 0.13 * k)]
    holes = [rounded([(-hw + e, .05), (-0.035, .05), (-0.035, H - .13 * k), (-hw + e + .03, H - .13 * k)], .07), rounded([(0.035, .05), (hw - e, .05), (hw - e - .03, H - .13 * k), (0.035, H - .13 * k)], .07)] if split else [rounded(inn, 0.10 * k)]
    sg = 1 if U.cross(W).x > 0 else -1; P.append(plate([(-hw, 0), (hw, 0), (hw, H), (-hw, H)], holes, O - U.cross(W) * sg * 0.05, U, W, sg * 0.05, PM, n + "_wframe"))
    for h_ in holes: P.append(plate(h_, [], O - U.cross(W) * sg * 0.03, U, W, 0.006, GL, n + "_wglass")); P.append(plate(grow(h_, 0.028), [h_], O - U.cross(W) * sg * 0.004, U, W, sg * 0.016, BLK, n + "_wseal"))
    out = U.cross(W) * sg
    for y0, y1 in ((-hw * .55, -hw * .10), (hw * .12, hw * .60)): P.append(tube([O + U * y0 + W * 0.03 + out * .03, O + U * ((y0 + y1) / 2) + W * (0.10 * k + .06) + out * .035, O + U * y1 + W * (0.22 * k + .08) + out * .03], 0.012, BLK, name=n + "_wiper"))
    # firewall, floor, back wall, roof skin
    P.append(box((0.05, 2 * hw - 0.02, zs - z0), A(xf - 0.03, 0, z0), PM, bevel=0.0, name=n + "_fire")); P.append(box((xf - xb, 2 * hw - 0.08, 0.05), A((xf + xb) / 2, 0, z0), INT, bevel=0.0, name=n + "_floor"))
    bz = zt - z0; hole = [rounded([(-hw * .62, zs - z0 + .06), (hw * .62, zs - z0 + .06), (hw * .62, bz - .2), (-hw * .62, bz - .2)], .08)] if rear_window else []
    P.append(plate([(-hw, 0), (hw, 0), (hw, bz), (-hw, bz)], hole, A(xb, 0, z0), (0, 1, 0), (0, 0, 1), 0.05, PM, n + "_back"))
    for h_ in hole: P.append(plate(h_, [], A(xb + .02, 0, z0), (0, 1, 0), (0, 0, 1), 0.006, GL, n + "_bglass"))
    P.append(loft(o, [(xb - .01, zt - .03, zt + .05, hw, hw - .07, .04), ((xb + xt) / 2, zt - .03, zt + .10 * k, hw, hw - .08, .05), (xt - .05, zt - .03, zt + .07 * k, hw, hw - .08, .04), (xt + .03, zt - .03, zt + .01, hw - .01, hw - .04, .02)], PM, n + "_skin"))
    P.append(box((xt - xb - .1, 2 * hw - .12, .02), A((xt + xb) / 2, 0, zt - .06), INT, bevel=0.0, name=n + "_liner"))
    # inside
    sx = xf - 0.98 * k; sz = z0 + (0.56 if big else 0.14); rows = [sx] + ([sx - dw] if crew else [])
    for rx in rows:
        for sy in (-1, 1): y = sy * hw * 0.48; P += [box((.50 * k, .50 * k, .14), A(rx, y, sz), SEAT, bevel=.04, name=n + "_seat"), box((.13, .50 * k, .66 * k), A(rx - .25 * k, y, sz + .1), SEAT, bevel=.05, name=n + "_seat"), box((.09, .26 * k, .17 * k), A(rx - .26 * k, y, sz + .1 + .68 * k), SEAT, bevel=.04, name=n + "_seat")]
    P.append(loft(o, [(xf - .46 * k, zs - .30 * k, zs - .04, hw - .06, hw - .06, .06), (xf - .10, zs - .34 * k, zs + .02, hw - .06, hw - .06, .03)], M("#262a31", rough=.7), n + "_dash"))
    P.append(box((.01, .34 * k, .11 * k), A(xf - .47 * k, hw * .48, zs - .16 * k), emit_mat(name + "_gauge", (.35, .75, 1.0), 1.2), bevel=0.0, name=n + "_gauge"))
    P.append(torus(.19 * k, .02, A(xf - .58 * k, hw * .48, zs - .06), BLK, rot=(0, 62, 0), name=n + "_steer"))
    if driver: P += _driver(o, sx + .02, hw * .48, sz + .10 - (0 if big else .08), n, hat=hat, seed=seed)
    return P


# ------------------------------------------------------------------------------------------------ whole trucks
def truck(at, yaw=0.0, model="longnose", sleeper=0.0, cab="#b3202a", stripe=None, trailer_type="van", trailer="#f0efe9", length=14.6, name="semi", logo_on=True, lights_on=True, driver=True, tape=True, hat="#0069ff", load="lumber", cab_col=None, seed=1):
    """a full rig; front +X, trailer nose at x = +1 (as the old semi). -> dict(root, tapeR, tapeW, head, tail, trailer_len, cab_x, nose, height)"""
    o = V(at); A = lambda x, y, z: o + V((x, y, z)); PM = PAINT(cab); ST = PAINT(stripe) if stripe else CHROME; P = []; hl = emit_mat(name + "_head", (1.0, .95, .82), 9.0 if lights_on else .25); amb = emit_mat(name + "_amber", (1.0, .5, .04), 4.0 if lights_on else .4); tl = emit_mat(name + "_tail", (1.0, .05, .03), 5.0 if lights_on else .5)
    tR, tW = emit_mat(name + "_tapeR", (.85, .04, .04), .15), emit_mat(name + "_tapeW", (.95, .95, .92), .15); S = float(sleeper); c = 1.0; dark = is_dark(cab); n = name; body = globals()["cab"]
    if trailer_type: P += _trailer(o, trailer_type, trailer, length, n, logo_on, tl, tR, tW, tape, load)
    D = dict(longnose=dict(xb=1.3, xf=3.0, xt=2.72, z0=1.02, zs=2.18, zt=3.12, hw=1.08, xn=5.12, ax=4.42), aero=dict(xb=1.3, xf=3.45, xt=2.72, z0=1.0, zs=2.08, zt=3.12, hw=1.12, xn=5.1, ax=4.22),
             vocational=dict(xb=1.45, xf=3.2, xt=2.98, z0=1.05, zs=2.2, zt=3.12, hw=1.10, xn=4.98, ax=4.2), cabover=dict(xb=2.55, xf=4.75, xt=4.58, z0=1.18, zs=2.22, zt=3.42, hw=1.16, xn=4.8, ax=3.75))[model]
    xb, xf, xt, xn, ax = (D[k] + c + S for k in ("xb", "xf", "xt", "xn", "ax")); z0, zs, zt, hw = (D[k] for k in ("z0", "zs", "zt", "hw"))
    P += body(o, n, cab, xb, xf, xt, z0, zs, zt, hw, split=model in ("longnose", "vocational"), driver=driver, door_logo=logo_on, rear_window=S == 0, stripe=stripe, hat=hat, seed=seed)
    # frame, fifth wheel, axles, tanks, steps, air lines
    P += [box((xn - .4 - (c - 1.3), .95, .28), A((xn - .4 + c - 1.3) / 2, 0, .72), DARK, bevel=.01, name=n + "_frame"), cyl(.55, .08, A(c - .2, 0, 1.05), STEEL, seg=36, name=n + "_5th"), box((.9, 1.6, .03), A(xb - S - .45, 0, 1.02), STEEL, bevel=.0, name=n + "_deck")]
    for sy in (-1, 1):
        for x in (ax, c - .3, c + .95): P += wheel(A(x, sy * 1.02, .52), name=n + "_cw")
        x0, x1 = c + 1.62, ax - .75; L = x1 - x0
        if L > .6:
            P.append(cyl(.33, L, A(x0, sy * .98, .64), CHROME, rot=(0, 90, 0), seg=40, bevel=.03, name=n + "_tank"))
            for q in (.12, .5, .88): P.append(torus(.335, .014, A(x0 + L * q, sy * .98, .64), DARK, rot=(0, 90, 0), name=n + "_strap"))
            P.append(cyl(.06, .05, A(x0 + L * .3, sy * 1.12, .93), CHROME, seg=16, name=n + "_cap")); P.append(box((min(.7, L * .5), .22, .03), A(x1 - .4, sy * 1.0, .985), STEEL, bevel=.005, name=n + "_tstep"))
        for x in ((c - .3, c + .95) if model in ("longnose",) else ()): P.append(fender(o, x, sy * 1.02, .52, .60, .40, 25, 155, CHROME, n + "_dfend"))
        P.append(box((.025, .52, .55), A(c - 1.1, sy * 1.0, .28), RUBBER, bevel=.0, name=n + "_flap")); 
        if logo_on: P.append(logo(A(c - 1.118, sy * 1.0, .52), .34, -90, True, name=n + "_flaplogo"))
        P.append(box((.05, .28, .12), A(c - 1.25, sy * .55, .74), tl, bevel=.02, name=n + "_ttail"))
    if trailer_type:
        for k, cc in enumerate(("#c8202a", "#1c56c8", "#121214")): P.append(tube([A(xb - S - .05, -.25 + k * .22, 2.0), A(xb - S - .35, -.3 + k * .25, 1.45), A(c + .25, -.2 + k * .2, 1.4), A(c + .01, -.2 + k * .2, 1.75)], .018, M(cc, rough=.5), name=n + "_airline"))
    # sleeper
    ztop = zt + .05; tall = model == "aero" and (S > 0 or True)
    if S:
        P.append(loft(o, [(xb - S, z0, zt + .02, hw, hw - .04, .06), (xb + .02, z0, zt + .02, hw, hw - .04, .06)], PM, n + "_cab_sleeper")); 
        for sy in (-1, 1):
            U = (-sy, 0, 0); mir = lambda pts: [(p[0] * -sy, p[1]) for p in pts]; F = o + V((0, sy * (hw + .001), 0)); wx = xb - S * .5; w = [(wx - .26, 2.42), (wx + .26, 2.42), (wx + .26, 2.86), (wx - .26, 2.86)]
            P.append(plate(mir(rounded(grow(w, .035), .1)), [], F, U, (0, 0, 1), .012, BLK, n + "_cab_sseal")); P.append(plate(mir(rounded(w, .08)), [], F, U, (0, 0, 1), .02, M("#1b2733", rough=.04, spec=.9), n + "_cab_swin"))
            d = [(wx - S * .36, z0 + .12), (wx + S * .36, z0 + .12), (wx + S * .36, z0 + .72), (wx - S * .36, z0 + .72)]; P.append(plate(mir(rounded(d, .06)), [mir(rounded(grow(d, -.015), .05))], F, U, (0, 0, 1), .006, BLK, n + "_cab_bay")); P.append(box((.14, .03, .05), A(wx, sy * (hw + .015), z0 + .62), CHROME, bevel=.01, name=n + "_cab_latch"))
            if stripe: P.append(plate(mir([(xb - S + .03, z0 + .20), (xb - .01, z0 + .35), (xb - .01, z0 + .47), (xb - S + .03, z0 + .32)]), [], F, U, (0, 0, 1), .009, PAINT(stripe), n + "_cab_sstripe"))
    if model == "aero":
        P.append(loft(o, [(xt - .02, zt - .02, zt + .10, hw - .05, hw - .25, .04), (xt - .5, zt - .02, zt + .48, hw - .02, hw - .22, .12), (xt - 1.15, zt - .02, zt + .74, hw, hw - .14, .14), (xb - S + .02, zt - .02, zt + .80, hw, hw - .10, .14)], PM, n + "_cab_fairing")); ztop = zt + .8
        for sy in (-1, 1): P.append(loft(o, [(c + 1.55, .42, 1.02, .02, .02, .008), (ax - .70, .42, 1.02, .02, .02, .008)], PM, n + "_skirt")); P[-1].location = A(0, sy * 1.17, 0); P.append(loft(o, [(xb - S - .42, z0 + .1, ztop, .02, .02, .008), (xb - S + .02, z0 + .1, ztop, .025, .025, .008)], PM, n + "_cab_wing")); P[-1].location = A(0, sy * (hw - .04), 0)
        if logo_on: P.append(logo(A(xt - .30, 0, zt + .40), .8, 90, dark, tilt=-48, name=n + "_cab_rooflogo"))
    lx = xt + .02 if model != "aero" else xt - .42; lz = zt + .055 if model != "aero" else zt + .47
    for k in range(5): P.append(box((.09, .11, .055), A(lx - (.02 if model != "aero" else 0), (k - 2) * .40, lz), amb, bevel=.02, name=n + "_clear"))
    if model in ("longnose", "vocational"):
        P.append(plate([(-hw - .02, 0), (hw + .02, 0), (hw - .02, .34), (-hw + .02, .34)], [], A(xt + .30, 0, zt - .20), (0, 1, 0), V((-.75, 0, .5)).normalized(), .02, ST, n + "_cab_visor"))
        for sy in (-.45, .45): P.append(cyl(.035, .55, A(xt - .75, sy, zt + .17), CHROME, r2=.085, rot=(0, 90, 0), seg=20, name=n + "_cab_horn"))
    if model != "aero":
        for sy in ((-1, 1) if model == "longnose" else (-1,)):
            sx_ = xb - S - .14; P.append(cyl(.085, 2.75 if model == "longnose" else 2.3, A(sx_, sy * .98, 1.35), CHROME, seg=24, name=n + "_stack")); P.append(cyl(.13, 1.05, A(sx_, sy * .98, 1.5), STEEL, seg=24, name=n + "_shield")); P.append(cyl(.087, .16, A(sx_, sy * .98, 1.35 + (2.75 if model == "longnose" else 2.3)), CHROME, rot=(0, -28, 0), seg=24, name=n + "_stip"))
            for q in range(6): P.append(box((.012, .16, .05), A(sx_ + .128, sy * .98, 1.6 + q * .15), BLK, bevel=.0, name=n + "_louver"))
    P += _face(o, n, model, cab, stripe, xf, xn, ax, zs, z0, hw, hl, amb, logo_on)
    root = group(n, [p for p in P if p is not None], at=o); root.rotation_euler.z = math.radians(yaw)
    return dict(root=root, tapeR=tR, tapeW=tW, head=hl, tail=tl, trailer_len=length, cab_x=c, nose=xn + .25, height=max(ztop, 4.0 if trailer_type else 0), door=(xf - .6, -hw, zs - .4))


def _grille(P, A, n, x, w, z0, z1, m_fr, bars=9, vertical=False, back=BLK):
    P.append(plate(rounded([(-w - .05, z0 - .05), (w + .05, z0 - .05), (w + .05, z1 + .05), (-w - .05, z1 + .05)], .10), [rounded([(-w, z0), (w, z0), (w, z1), (-w, z1)], .07)], A(x - .03, 0, 0), (0, 1, 0), (0, 0, 1), .09, m_fr, n + "_grille"))
    P.append(box((.03, 2 * w, z1 - z0), A(x - .02, 0, z0), back, bevel=.0, name=n + "_grille_back"))
    for k in range(bars):
        q = (k + .5) / bars
        if vertical: P.append(box((.035, .022, z1 - z0), A(x + .022, -w + 2 * w * q, z0), CHROME, bevel=.006, name=n + "_slat"))
        else: P.append(box((.045, 2 * w, .032), A(x + .02, 0, z0 + (z1 - z0) * q - .016), CHROME, bevel=.008, name=n + "_slat"))


def _face(o, n, model, col, stripe, xf, xn, ax, zs, z0, hw, hl, amb, logo_on):
    A = lambda x, y, z: o + V((x, y, z)); PM = PAINT(col); P = []; dark = is_dark(col); lens = glass()
    def bumper(x, h, z, m, w=2.36):
        P.append(loft(o, [(x - .30, z, z + h, w / 2 - .01, w / 2 - .01, .04), (x - .04, z, z + h, w / 2, w / 2, .05), (x + .04, z + .02, z + h - .03, w / 2 - .16, w / 2 - .16, .05)], m, n + "_bumper"))
        P.append(box((.012, .34, .17), A(x + .045, 0, z + h * .3), M("#f2f3ee", rough=.4), bevel=.0, name=n + "_plate"))
        for sy in (-1, 1): P[len(P):] = [cyl(.065, .03, A(x + .03, sy * .72, z + h * .52), hl, rot=(0, 90, 0), seg=20, name=n + "_fog"), torus(.05, .014, A(x + .06, sy * .42, z + .07), M("#c8202a", rough=.4), rot=(90, 0, 0), name=n + "_tow")]
    if model == "longnose":
        P.append(loft(o, [(xf - .04, 1.05, zs - .02, .84, .80, .09), (xf + .8, 1.05, zs - .08, .74, .70, .10), (xn - .06, 1.02, zs - .16, .64, .60, .10), (xn, 1.04, zs - .20, .61, .57, .09)], PM, n + "_hood")); _grille(P, A, n, xn + .02, .47, 1.10, zs - .30, CHROME, 11, True)
        for sy in (-1, 1):
            P.append(fender(o, ax, sy * .98, .50, .66, .50, -8, 196, PM, n + "_fender")); P.append(box((1.0, .30, .05), A(ax - 1.1, sy * .95, .98), PM, bevel=.02, name=n + "_fendertail"))
            P += [cyl(.17, .78, A(xf + .24, sy * 1.02, 1.42), CHROME, seg=32, bevel=.03, name=n + "_aircleaner"), torus(.172, .012, A(xf + .24, sy * 1.02, 1.62), DARK, name=n + "_acband"), torus(.172, .012, A(xf + .24, sy * 1.02, 2.0), DARK, name=n + "_acband")]
            for y_ in (0, .19): P += [cyl(.105, .22, A(xn - .22, sy * (.80 + y_), 1.36), CHROME, rot=(0, 90, 0), seg=28, bevel=.02, name=n + "_hlpod"), cyl(.088, .02, A(xn - .005, sy * (.80 + y_), 1.36), hl, rot=(0, 90, 0), seg=28, name=n + "_hl")]
            P += [box((.10, .06, .30), A(xn - .14, sy * .86, 1.05), CHROME, bevel=.01, name=n + "_hlarm"), box((.07, .13, .07), A(xn - .12, sy * .90, 1.50), amb, bevel=.02, name=n + "_turn")]
            for k in range(6): P.append(box((.05, .015, .26), A(xf + .85 + k * .1, sy * (.755 - k * .010), 1.52), BLK, bevel=.0, name=n + "_vent"))
            if stripe: P.append(loft(o, [(xf + .02, zs - .42, zs - .32, .012, .012, .004), (xn - .1, zs - .50, zs - .42, .012, .012, .004)], PAINT(stripe), n + "_hstripe")); P[-1].location = A(0, sy * .775, 0); P[-1].rotation_euler.z = -sy * .083; P[-1].location.x += 0; P[-1].location.y += sy * .083 * xf
        P += [cyl(.012, .16, A(xn - .02, 0, zs - .20), CHROME, seg=10, name=n + "_ornpost")]
        if logo_on: P.append(logo(A(xn + .10, 0, zs - .22), .26, 90, dark, name=n + "_nose"))
        bumper(xn + .24, .46, .34, CHROME)
    elif model == "aero":
        P.append(loft(o, [(xf - .06, .95, zs + .02, 1.12, 1.02, .10), (xf + .55, .92, zs - .12, 1.12, .94, .16), (xf + 1.15, .86, zs - .38, 1.10, .84, .20), (xn - .08, .80, zs - .72, 1.02, .74, .20), (xn + .04, .84, zs - .86, .94, .66, .16)], PM, n + "_hood"))
        _grille(P, A, n, xn + .07, .50, .84, 1.30, STEEL, 6); 
        for sy in (-1, 1):
            P.append(cyl(.63, .02, A(ax, sy * 1.125 - .01, .54), BLK, rot=(-90, 0, 0), seg=48, name=n + "_arch")); P.append(fender(o, ax, sy * 1.11, .54, .62, .10, -4, 184, PM, n + "_lip"))
            pts = [(-.02, 0), (.48, .10), (.52, .30), (.10, .22)]; P.append(plate(rounded(pts, .05), [], A(xn - .02, sy * .66, .98), V((-.55, sy * .83, 0)).normalized(), (0, 0, 1), .05 * sy * 1, lens, n + "_hllens")); P.append(plate(rounded([(.05, .05), (.42, .12), (.44, .24), (.12, .19)], .03), [], A(xn - .02, sy * .66, .98), V((-.55, sy * .83, 0)).normalized(), (0, 0, 1), .03 * sy, hl, n + "_hl"))
            P.append(box((.22, .015, .05), A(xf + .35, sy * 1.12, 1.62), amb, bevel=.01, name=n + "_turn"))
        if logo_on: P.append(logo(A(xn + .10, 0, 1.40), .34, 90, dark, tilt=-20, name=n + "_nose"))
        bumper(xn + .20, .50, .30, M("#2a2d33", rough=.5))
    elif model == "vocational":
        P.append(loft(o, [(xf - .04, 1.0, zs - .04, .98, .92, .10), (xn - .1, .98, zs - .20, .90, .82, .12), (xn, 1.02, zs - .26, .84, .76, .10)], PM, n + "_hood")); _grille(P, A, n, xn + .02, .58, 1.06, zs - .36, CHROME, 7)
        for sy in (-1, 1):
            P.append(fender(o, ax, sy * 1.0, .52, .64, .52, -10, 200, PM, n + "_fender")); P.append(box((.52, .46, .34), A(xn - .22, sy * .98, .98), PM, bevel=.07, name=n + "_fbox")); P.append(box((.03, .30, .19), A(xn + .045, sy * .98, 1.06), hl, bevel=.02, name=n + "_hl")); P.append(plate(rounded([(-.18, 1.03), (.18, 1.03), (.18, 1.28), (-.18, 1.28)], .03), [rounded([(-.15, 1.06), (.15, 1.06), (.15, 1.25), (-.15, 1.25)], .02)], A(xn + .035, sy * .98, 0), (0, 1, 0), (0, 0, 1), .04, CHROME, n + "_hlring")); P.append(box((.04, .10, .10), A(xn + .03, sy * 1.18, 1.10), amb, bevel=.01, name=n + "_turn"))
        if logo_on: P.append(logo(A(xn + .02, 0, zs - .28), .34, 90, dark, tilt=-60, name=n + "_nose"))
        bumper(xn + .22, .42, .40, STEEL)
    else:                                                  # cabover: the whole face is cab
        _grille(P, A, n, xn + .0, .72, 1.42, 1.98, CHROME, 5)
        for sy in (-1, 1):
            P.append(cyl(.62, .02, A(ax, sy * 1.165 - .01, .54), BLK, rot=(-90, 0, 0), seg=48, name=n + "_arch")); P.append(fender(o, ax, sy * 1.08, .54, .62, .22, 0, 180, BLK, n + "_lip"))
            P.append(plate(rounded([(-.17, 1.0), (.17, 1.0), (.17, 1.26), (-.17, 1.26)], .04), [], A(xn - .02, sy * .92, 0), (0, 1, 0), (0, 0, 1), .06, CHROME, n + "_hlpod")); P += [cyl(.075, .02, A(xn + .035, sy * .92 + q, 1.13), hl, rot=(0, 90, 0), seg=24, name=n + "_hl") for q in (-.08, .08)]
        P.append(box((.35, 2.30, .55), A(xn - .20, 0, .92), PM, bevel=.05, name=n + "_apron"))
        if logo_on: P.append(logo(A(xn + .035, 0, 1.22), .44, 90, dark, name=n + "_nose"))
        bumper(xn + .14, .44, .44, CHROME, 2.4)
    return P


def _trailer(o, kind, col, length, n, logo_on, tl, tR, tW, tape, load):
    A = lambda x, y, z: o + V((x, y, z)); P = []; x0, x1 = 1.0 - length, 1.0; mid = (x0 + x1) / 2; zt, ht, w = 1.25, 2.75, 2.6; TR = M(col, rough=.35, spec=.5); dk = is_dark(col); RIB = M("#c9cac6", rough=.4, metal=.5)
    if kind in ("van", "reefer", "container"):
        P.append(box((length, w, ht), A(mid, 0, zt), TR, bevel=.035, name=n + "_van"))
        if kind == "container":
            for k in range(int(length / .28)):
                for sy in (-1, 1): P.append(box((.13, .05, ht - .30), A(x0 + .2 + k * .28, sy * (w / 2 + .012), zt + .15), TR, bevel=.02, name=n + "_corr"))
            for x in (x0 + .09, x1 - .09):
                for sy in (-1, 1): P.append(box((.18, .10, ht), A(x, sy * (w / 2 - .02), zt), TR, bevel=.01, name=n + "_post"))
        else:
            for k in range(int(length / 1.2)):
                for sy in (-1, 1): P.append(box((.05, .02, ht - .24), A(x0 + .6 + k * 1.2, sy * (w / 2 + .006), zt + .12), RIB, bevel=.0, name=n + "_rib"))
        for sy in (-1, 1):
            for z in (zt, zt + ht - .10): P.append(box((length - .04, .05, .10), A(mid, sy * (w / 2 + .012), z), RIB if kind != "container" else TR, bevel=.008, name=n + "_railing"))
            for k in range(5): P.append(box((.08, .03, .045), A(x0 + .25 + k * (length - .5) / 4, sy * (w / 2 + .035), zt + ht - .07), emit_mat(n + "_mark", (1.0, .45, .03), 2.5), bevel=.01, name=n + "_marker"))
            if logo_on: P += wordmark(A(mid, sy * (w / 2 + (.05 if kind != "container" else .075)), zt + ht * .54), min(7.4, length * .55), 0 if sy < 0 else 180, dk, name=n + "_word")
        # rear doors: two leaves, lock rods, hinges, handles
        P.append(box((.04, w - .10, ht - .16), A(x0 - .012, 0, zt + .08), TR, bevel=.01, name=n + "_doors")); P.append(box((.012, .025, ht - .16), A(x0 - .036, 0, zt + .08), BLK, bevel=.0, name=n + "_seam"))
        for y in (-.85, -.32, .32, .85): P += [cyl(.019, ht - .26, A(x0 - .06, y, zt + .13), STEEL, seg=10, name=n + "_rod"), box((.03, .30, .05), A(x0 - .075, y + (.14 if y < 0 else -.14), zt + .95), STEEL, bevel=.01, name=n + "_rodhandle")]
        for sy in (-1, 1):
            for q in range(4): P.append(box((.05, .15, .06), A(x0 - .035, sy * (w / 2 - .09), zt + .35 + q * .68), STEEL, bevel=.01, name=n + "_hinge"))
        for k in range(3): P.append(box((.03, .10, .05), A(x0 - .04, (k - 1) * .22, zt + ht - .08), tl, bevel=.01, name=n + "_rmark"))
        if logo_on: P.append(logo(A(x0 - .05, .0, zt + ht * .72), .9, -90, dk, name=n + "_rearlogo"))
        if kind == "reefer":
            U_ = M("#eceff1", rough=.35); P += [box((.55, 2.0, 1.25), A(x1 + .27, 0, zt + ht - 1.35), U_, bevel=.10, name=n + "_unit"), box((.02, 1.5, .42), A(x1 + .55, 0, zt + ht - .72), BLK, bevel=.01, name=n + "_unitgrille"), box((.02, .5, .14), A(x1 + .55, .45, zt + ht - 1.15), emit_mat(n + "_temp", (.2, .9, .5), 1.6), bevel=.01, name=n + "_unitdisp")]
            for k in range(6): P.append(box((.03, 1.5, .018), A(x1 + .56, 0, zt + ht - .69 + k * .065), U_, bevel=.0, name=n + "_unitslat"))
            P.append(cyl(.24, 1.3, A(mid + 1.2, -.9, .82), M("#d7dade", rough=.3, metal=.7), rot=(0, 90, 0), seg=28, name=n + "_rtank"))
    else:
        WD = M("#8a6340", rough=.85); P.append(box((length, w, .14), A(mid, 0, zt - .06), DARK, bevel=.01, name=n + "_deckrail")); top = zt + .10
        for k in range(12): P.append(box((length - .1, w / 12 - .014, .04), A(mid, -w / 2 + (k + .5) * w / 12, zt + .07), WD, bevel=.004, name=n + "_plank"))
        P.append(box((.08, w, 1.25), A(x1 - .06, 0, zt + .08), STEEL, bevel=.02, name=n + "_headboard"))
        if logo_on: P.append(logo(A(x1 - .11, 0, zt + .78), 1.1, -90, False, name=n + "_hblogo"))
        r = random.Random(5); xs = []
        if load == "coils":
            for k in range(4): x = x0 + 2.4 + k * 3.1; P.append(cyl(.80, 1.25, A(x, -.62, top + .82), M("#9aa1a9", rough=.25, metal=.95), rot=(-90, 0, 0), seg=56, bevel=.02, name=n + "_coil")); P.append(cyl(.30, 1.27, A(x, -.63, top + .82), BLK, rot=(-90, 0, 0), seg=32, name=n + "_coilhole")); xs.append((x, 1.64))
        elif load == "lumber":
            for q in range(3):
                xc = x0 + 2.5 + q * 4.55
                for L_ in range(2):
                    for sy in (-.62, .62):
                        P.append(box((4.2, 1.16, .74), A(xc, sy, top + .06 + L_ * .82), M(("#d6ac72", "#cda064", "#dcb680")[(q + L_) % 3], rough=.8), bevel=.01, name=n + "_lumber"))
                        for z in range(1, 6): P.append(box((4.21, 1.17, .008), A(xc, sy, top + .06 + L_ * .82 + z * .123), M("#8a6238", rough=.9), bevel=.0, name=n + "_lline"))
                        for y in range(1, 5): P.append(box((4.21, .008, .74), A(xc, sy - .58 + y * .232, top + .06 + L_ * .82), M("#8a6238", rough=.9), bevel=.0, name=n + "_lline"))
                    for d in (-1.5, 0, 1.5): P.append(box((.09, 2.4, .08), A(xc + d, 0, top - .02 + L_ * .82), WD, bevel=.0, name=n + "_dunnage"))
                xs += [(xc - 1.2, 1.64), (xc + 1.2, 1.64)]
        for x, h in xs:                                    # yellow straps + ratchets
            Y = M("#f2c21a", rough=.7); P.append(box((.09, 2.50 if load == "lumber" else 1.36, .012), A(x, 0, top + h), Y, bevel=.0, name=n + "_strap"))
            if load == "lumber":
                for sy in (-1, 1): P += [box((.09, .012, h + .12), A(x, sy * 1.25, top - .12), Y, bevel=.0, name=n + "_strap"), box((.13, .06, .16), A(x, sy * 1.30, zt - .06), STEEL, bevel=.01, name=n + "_ratchet")]
    P.append(box((length, w - .12, .20), A(mid, 0, zt - .22), DARK, bevel=.01, name=n + "_rail"))
    for sy in (-1, 1):
        P += [box((.12, .12, zt - .26), A(x1 - 3.6 + (0 if length > 9 else 1.2), sy * .85, .22), DARK, bevel=.01, name=n + "_leg"), box((.26, .26, .04), A(x1 - 3.6 + (0 if length > 9 else 1.2), sy * .85, .20), DARK, bevel=.0, name=n + "_pad"), box((.025, .55, .62), A(x0 + .72, sy * 1.0, .30), RUBBER, bevel=.0, name=n + "_flap"),
              box((.05, .34, .13), A(x0 - .05, sy * 1.02, zt - .12), tl, bevel=.02, name=n + "_taillight"), box((.10, .06, .62), A(x0 + .20, sy * .6, .48), DARK, bevel=.0, name=n + "_iccleg")]
        if logo_on: P.append(logo(A(x0 + .702, sy * 1.0, .60), .36, -90, True, name=n + "_flaplogo"))
        if kind in ("van", "reefer") and length > 9: P.append(box((length - 7.6, .03, .62), A(x0 + 3.7 + (length - 7.6) / 2, sy * 1.24, .46), M("#d9dad6", rough=.5), bevel=.01, name=n + "_sideskirt"))
    P += [cyl(.022, .5, A(x1 - 3.6, -1.0, .8), STEEL, rot=(90, 0, 0), seg=8, name=n + "_crank"), box((.12, w - .2, .12), A(x0 + .2, 0, .44), M("#d8d9d4", rough=.4), bevel=.01, name=n + "_icc"), box((.012, .34, .17), A(x0 - .05, .0, zt - .14), M("#f2f3ee", rough=.4), bevel=.0, name=n + "_plate")]
    for x in ((x0 + 1.6, x0 + 2.9) if length > 9 else (x0 + 1.5,)):
        for sy in (-1, 1): P += wheel(A(x, sy * 1.0, .52), name=n + "_tw")
        P.append(box((.9, w - .7, .26), A(x, 0, .74), DARK, bevel=.0, name=n + "_axle"))
    if tape:
        for i in range(int(length / .3)):
            if i % 4 < 2:
                for sy in (-1, 1): P.append(box((.3, .010, .055), A(x0 + .15 + i * .3, sy * (w / 2 + .045), zt + .03), tR if i % 2 == 0 else tW, bevel=.0, name=n + "_tape"))
        for k in range(8): P.append(box((.012, .3, .055), A(x0 - .055, -1.05 + k * .3, zt - .02), tR if k % 2 == 0 else tW, bevel=.0, name=n + "_tape"))
    return P


def box_truck(at, yaw=0.0, col="#f1f1ec", body="#f4f4f0", stripe="#0069ff", length=6.2, name="boxtruck", lights_on=True, driver=True, logo_on=True, hat="#0069ff"):
    """a 26 ft straight truck: city deliveries"""
    o = V(at); A = lambda x, y, z: o + V((x, y, z)); hl = emit_mat(name + "_head", (1, .95, .82), 8.0 if lights_on else .25); amb = emit_mat(name + "_amber", (1, .5, .04), 3.0); tl = emit_mat(name + "_tail", (1, .05, .03), 4.0); PM = PAINT(col); n = name
    P = cab(o, n, col, .75, 2.35, 1.85, .82, 1.72, 2.52, 1.0, driver=driver, door_logo=logo_on, stripe=stripe, hat=hat, rear_window=False)
    P.append(loft(o, [(2.30, .70, 1.72, 1.02, .94, .10), (2.9, .66, 1.52, 1.0, .82, .14), (3.35, .66, 1.28, .96, .74, .14), (3.45, .70, 1.18, .90, .68, .10)], PM, n + "_hood")); _grille(P, A, n, 3.47, .48, .78, 1.10, STEEL, 5); P.append(loft(o, [(3.2, .42, .70, 1.05, 1.05, .05), (3.58, .44, .68, .98, .98, .05)], M("#2a2d33", rough=.5), n + "_bumper"))
    x1, x0 = .62, .62 - length; mid = (x0 + x1) / 2; P.append(box((length, 2.4, 2.35), A(mid, 0, 1.02), M(body, rough=.35), bevel=.05, name=n + "_box")); P.append(box((length + 2.2, .9, .22), A(mid + 1.0, 0, .66), DARK, bevel=.0, name=n + "_frame")); P.append(loft(o, [(.60, 2.5, 3.36, 1.15, 1.1, .08), (1.15, 2.5, 3.1, 1.0, .8, .14), (1.7, 2.5, 2.64, .85, .7, .04)], PM, n + "_cab_dome"))
    for k in range(9): P.append(box((.03, 2.1, .225), A(x0 - .012, 0, 1.12 + k * .235), M("#dfe0db", rough=.5), bevel=.012, name=n + "_rolldoor"))
    P.append(box((.5, 2.2, .06), A(x0 - .25, 0, .62), STEEL, bevel=.01, name=n + "_liftgate"))
    for sy in (-1, 1):
        if logo_on: P += wordmark(A(mid, sy * 1.225, 2.35), 4.2, 0 if sy < 0 else 180, is_dark(body), name=n + "_word")
        P.append(plate([((x0 + .05) * -sy, 1.12), ((x1 - .05) * -sy, 1.35), ((x1 - .05) * -sy, 1.60), ((x0 + .05) * -sy, 1.22)][::1], [], A(0, sy * 1.202, 0), (-sy, 0, 0), (0, 0, 1), .008, PAINT(stripe), n + "_stripe"))
        for x in (2.72, x0 + 1.7): P += wheel(A(x, sy * .92, .46), r=.46, w=.28, name=n + "_cw"); P.append(cyl(.55, .02, A(x, sy * (1.03 if x > 0 else 1.0) - .01, .48), BLK, rot=(-90, 0, 0), seg=40, name=n + "_arch"))
        P += [box((.05, .36, .18), A(3.46, sy * .74, .96), hl, bevel=.03, name=n + "_hl"), box((.05, .10, .16), A(3.42, sy * .96, .97), amb, bevel=.02, name=n + "_turn"), box((.04, .14, .26), A(x0 - .03, sy * 1.08, .92), tl, bevel=.01, name=n + "_tl")]
    root = group(n, P, at=o); root.rotation_euler.z = math.radians(yaw); return dict(root=root, head=hl, tail=tl, nose=3.6)


def pickup(at, yaw=0.0, col="#2f5d8a", name="pickup", lights_on=True, beams=True, driver=True, logo_on=False, hat="#0069ff"):
    """a crew-cab pickup with real glass and an open bed"""
    o = V(at); A = lambda x, y, z: o + V((x, y, z)); PM = PAINT(col); n = name; hl = emit_mat(n + "_head", (1, .97, .88), 12.0 if lights_on else .25); tl = emit_mat(n + "_tail", (1, .04, .03), 4.0); amb = emit_mat(n + "_amber", (1, .5, .04), 2.0)
    P = cab(o, n, col, -.80, 1.32, .62, .55, 1.20, 1.88, .92, crew=True, driver=driver, door_logo=logo_on, hat=hat, big=False)
    P.append(loft(o, [(1.26, .52, 1.20, .94, .88, .08), (2.1, .50, 1.14, .95, .84, .12), (2.66, .52, 1.06, .92, .80, .12), (2.76, .56, 1.0, .88, .76, .08)], PM, n + "_hood")); _grille(P, A, n, 2.77, .52, .66, .98, CHROME, 4)
    for x, sx, sy_ in ((-1.80, 1.98, .07), ): 
        for sy in (-1, 1): P.append(loft(o, [(-2.78, .55, 1.20, .035, .035, .015), (-.80, .55, 1.20, .035, .035, .015)], PM, n + "_bedside")); P[-1].location = A(0, sy * .91, 0)
    P += [box((1.98, 1.75, .06), A(-1.79, 0, .72), BLK, bevel=.0, name=n + "_bed"), box((.07, 1.8, .62), A(-2.76, 0, .57), PM, bevel=.02, name=n + "_tailgate"), box((.03, .34, .06), A(-2.80, 0, 1.02), CHROME, bevel=.01, name=n + "_tghandle"), box((.16, 1.9, .18), A(-2.88, 0, .42), CHROME, bevel=.04, name=n + "_rb"), box((.20, 1.92, .20), A(2.80, 0, .40), CHROME, bevel=.05, name=n + "_fb"), box((5.2, 1.6, .16), A(0, 0, .38), DARK, bevel=.0, name=n + "_under"), box((.012, .32, .15), A(-2.97, 0, .46), M("#f2f3ee", rough=.4), bevel=.0, name=n + "_plate")]
    for sy in (-1, 1):
        for x in (1.85, -1.75): P += wheel(A(x, sy * .84, .41), r=.41, w=.26, name=n + "_w"); P.append(cyl(.50, .02, A(x, sy * .955 - .01, .45), BLK, rot=(-90, 0, 0), seg=40, name=n + "_arch"))
        P += [box((.06, .30, .19), A(2.72, sy * .70, .78), hl, bevel=.03, name=n + "_hl"), box((.10, .05, .16), A(2.62, sy * .90, .79), amb, bevel=.02, name=n + "_turn"), box((.05, .13, .34), A(-2.79, sy * .88, .82), tl, bevel=.02, name=n + "_tl")]
    L = []
    if beams and lights_on:
        for sy in (-.7, .7): s = light("SPOT", A(2.85, sy, .88), 2600, col=(1, .95, .85), size=.05, rot=(90, 0, -90), name=n + "_beam", spot=55); s.data.spot_blend = .6; P.append(s); L.append(s)
    root = group(n, P, at=o); root.rotation_euler.z = math.radians(yaw); return dict(root=root, head=hl, tail=tl, beams=L)


# ------------------------------------------------------------------------------------------------ trees with real foliage (shared meshes: hundreds cost little)
def _foliage(kind, v):
    key = f"rt_{kind}_{v}"; me = bpy.data.meshes.get(key)
    if me: return me
    r = random.Random(v * 17 + (3 if kind == "pine" else 0)); bm = bmesh.new()
    def trunk(rad, h, top):
        q = bmesh.ops.create_cone(bm, cap_ends=True, segments=9, radius1=rad, radius2=top, depth=h)
        for a in q["verts"]: a.co.z += h / 2; a.co.x += .02 * math.sin(a.co.z * 9 + v)
        for f in {f for a in q["verts"] for f in a.link_faces}: f.material_index = 0
    if kind == "leaf":
        trunk(.032, .62, .016)
        for k in range(15):
            a = r.uniform(0, 6.28); d = r.uniform(0, .20) if k else 0; z = r.uniform(.46, .86); rad = r.uniform(.10, .17) * (1.15 - abs(z - .62)); c = V((math.cos(a) * d, math.sin(a) * d, z)); q = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=rad); mi = r.choice((1, 1, 2, 3))
            for p in q["verts"]: nrm = p.co.normalized(); p.co = nrm * rad * (1 + .34 * mnoise.noise(nrm * 3.1 + c * 9) + .26 * mnoise.noise(nrm * 9 + c * 5)); p.co.z *= .82; p.co += c
            for f in {f for p in q["verts"] for f in p.link_faces}: f.material_index = mi
    else:
        trunk(.022, .9, .006); T_ = 11
        for t in range(T_):
            u = t / (T_ - 1); z = .12 + .80 * u; R = .23 * (1 - u) ** .85 + .018; seg = 26; cn = bm.verts.new((0, 0, z + .10 + .02 * (1 - u))); a0 = r.uniform(0, 1); ring = []
            for i in range(seg): a = (i + a0) * math.tau / seg; k = R * (1.0 if i % 2 else .62) * r.uniform(.85, 1.12); ring.append(bm.verts.new((math.cos(a) * k, math.sin(a) * k, z - (.045 if i % 2 else .0) * (1.2 - u) + r.uniform(-.006, .006))))
            und = bm.verts.new((0, 0, z + .015)); mi = 1 + (t % 3)
            for i in range(seg):
                j = (i + 1) % seg; f = bm.faces.new((cn, ring[i], ring[j])); f.material_index = mi; f = bm.faces.new((und, ring[j], ring[i])); f.material_index = mi
    me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = kind == "leaf"
    for c in (("#4a3525", "#3f6b2a", "#4f7d33", "#35602a") if kind == "leaf" else ("#4a3525", "#23482a", "#2b5531", "#1e3f27")): me.materials.append(M(c, rough=.92))
    return me


def _plant(kind, at, h, name):
    s = int(abs(at[0] * 7.3 + at[1] * 3.1 + h * 11)); o = _link(bpy.data.objects.new(name, _foliage(kind, s % 6))); o.location = at; o.scale = (h, h, h * (0.94 + (s % 7) * .02)); o.rotation_euler.z = s % 63 / 10; return [o]
def tree(at, h=6.0, name="tree"): return _plant("leaf", V(at), h, name)
def pine(at, h=8.0, name="pine"): return _plant("pine", V(at), h, name)
