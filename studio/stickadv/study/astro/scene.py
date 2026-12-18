# STUDY REMAKE (private, never posted): shot-for-shot practice copy of a reference Short, to learn its 3D look and motion.
import math, os, json
from mathutils import Vector as V, Matrix
from rk import *
import rk
from char3d import Person
HERE = os.path.dirname(os.path.abspath(__file__))
REF = json.load(open(os.path.join(HERE, "ref_timing.json")))
WORDS = [w for s in REF for w in s["w"]]
def W(word, k=1, after=0.0):
    n = 0
    for (w, s, e) in WORDS:
        if s >= after and w.strip().lower().strip(".,?!") == word.lower().strip(".,?!"):
            n += 1
            if n == k: return s
    raise KeyError(word)
DUR = 61.25
setup(dur=DUR)
SKY = os.path.join(rk.ASSET, "stars.png")
wt = rk.SC.world.node_tree; env = wt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(SKY)
wt.links.new(env.outputs[0], wt.nodes["Background"].inputs[0]); wt.nodes["Background"].inputs[1].default_value = 1.0

def earth(at, r, rot=(0, 0, 0), name="earth"):
    em = img_mat(os.path.join(rk.ASSET, "earth_atmos_2048.jpg"), "earthm", rough=0.6, emit=0.35)
    e = ball(r, at, em, name=name, seg=96); e.rotation_euler = [math.radians(a) for a in rot]
    me = e.data; uv = me.uv_layers.new()
    import mathutils
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co.normalized()
            uv.data[li].uv = (0.5 + math.atan2(co.y, co.x) / (2 * math.pi), 0.5 + math.asin(max(-1, min(1, co.z))) / math.pi)
    cm = img_mat(os.path.join(rk.ASSET, "earth_clouds_1024.png"), "cloudm", emit=0.6, rough=0.8)
    nt = cm.node_tree; b = nt.nodes["Principled BSDF"]; tx = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    nt.links.new(tx.outputs["Color"], b.inputs["Alpha"]); b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    for l in list(nt.links):
        if l.to_socket == b.inputs["Base Color"]: nt.links.remove(l)
    try: cm.surface_render_method = "BLENDED"
    except Exception: pass
    c = ball(r * 1.008, at, cm, name=name + "_clouds", seg=96); c.rotation_euler = e.rotation_euler
    me = c.data; uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co.normalized()
            uv.data[li].uv = (0.5 + math.atan2(co.y, co.x) / (2 * math.pi), 0.5 + math.asin(max(-1, min(1, co.z))) / math.pi)
    am = bpy.data.materials.new("atmo"); am.use_nodes = True; nt = am.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); emn = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.25
    emn.inputs[0].default_value = (0.3, 0.6, 1.0, 1); emn.inputs[1].default_value = 4.0
    nt.links.new(lw.outputs["Facing"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(emn.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    try: am.surface_render_method = "BLENDED"
    except Exception: pass
    ball(r * 1.035, at, am, name=name + "_atmo", seg=96)
    return e, c

# ============================================================== SET A: ship bathroom (origin)
A = V((0, 0, 0))
NAVY = M("#1b1f2c", rough=0.42, metal=0.35); PANEL = M("#232838", rough=0.5, metal=0.3); SEAM = M("#0c0e15", rough=0.6)
chk = bpy.data.materials.new("checker"); chk.use_nodes = True; nt = chk.node_tree
ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0
ck.inputs["Color1"].default_value = (0.82, 0.82, 0.83, 1); ck.inputs["Color2"].default_value = (0.006, 0.006, 0.008, 1)
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 0.84, 1 / 0.84, 1)
nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ck.inputs["Vector"])
pb = nt.nodes["Principled BSDF"]; nt.links.new(ck.outputs[0], pb.inputs["Base Color"]); pb.inputs["Roughness"].default_value = 0.12
floor = box((8, 8, 0.05), A + V((0, 0, -0.05)), chk, bevel=0, name="a_floor")
# back wall y=2.3 with a window hole (built from panels around it)
WX, WZ, WW, WH = -0.25, 2.3, 1.85, 1.6          # window centre x, centre z, w, h
for (x0, x1, z0, z1) in ((-4, WX - WW / 2, 0, 3.6), (WX + WW / 2, 4, 0, 3.6), (WX - WW / 2, WX + WW / 2, 0, WZ - WH / 2), (WX - WW / 2, WX + WW / 2, WZ + WH / 2, 3.6)):
    box((x1 - x0, 0.3, z1 - z0), A + V(((x0 + x1) / 2, 2.45, z0)), NAVY, bevel=0.005, name="a_wall")
# panel seams + rivets on the wall face (y 2.3)
for x in (-2.4, -1.35, 0.85, 1.9):
    box((0.025, 0.02, 3.6), A + V((x, 2.295, 0)), SEAM, bevel=0, name="a_seam")
for z in (0.42, 0.84, 1.26):
    box((8, 0.02, 0.022), A + V((0, 2.295, z)), SEAM, bevel=0, name="a_hseam")
RIV = M("#5b6275", rough=0.3, metal=0.8)
for x in (-2.3, -1.45, 0.95, 1.8):
    for z in (1.6, 2.0, 2.4, 2.8, 3.2):
        ball(0.012, A + V((x, 2.29, z)), RIV, name="a_rivet", seg=10)
fr = rrect(WW + 0.22, WH + 0.22, 0.28, 0.16, A + V((WX, 2.27, WZ)), M("#3a4152", rough=0.3, metal=0.7), hole=(WW, WH, 0.2), name="a_winframe")
rrect(WW + 0.34, WH + 0.34, 0.34, 0.05, A + V((WX, 2.31, WZ)), M("#141722", rough=0.4, metal=0.5), hole=(WW + 0.2, WH + 0.2, 0.28), name="a_winrim")
for (x, z) in ((WX - WW / 2 - 0.05, WZ + WH / 2 - 0.1), (WX + WW / 2 + 0.05, WZ + WH / 2 - 0.1), (WX - WW / 2 - 0.05, WZ - WH / 2 + 0.1), (WX + WW / 2 + 0.05, WZ - WH / 2 + 0.1)):
    ball(0.02, A + V((x, 2.18, z)), RIV, name="a_bolt", seg=12)
# glass
glass = bpy.data.materials.new("glass"); glass.use_nodes = True; g = glass.node_tree.nodes["Principled BSDF"]
g.inputs["Transmission Weight"].default_value = 1.0; g.inputs["Roughness"].default_value = 0.02; g.inputs["IOR"].default_value = 1.05
g.inputs["Alpha"].default_value = 0.12
try: glass.surface_render_method = "BLENDED"
except Exception: pass
plane(WW, WH, A + V((WX, 2.3, WZ)), glass, name="a_glass")
# counter ledge under the window + cabinet
box((4.2, 0.32, 0.05), A + V((0.3, 2.14, 1.34)), M("#6a4126", rough=0.45), bevel=0.01, name="a_ledge")
box((4.2, 0.28, 1.3), A + V((0.3, 2.16, 0.04)), M("#20242f", rough=0.45, metal=0.3), bevel=0.01, name="a_cab")
for x in (-1.5, -0.5, 0.5, 1.5): box((0.012, 0.01, 1.2), A + V((x, 2.015, 0.09)), SEAM, bevel=0, name="a_cabseam")
# plant
cyl(0.05, 0.08, A + V((0.62, 2.12, 1.39)), M("#f0f0ee", rough=0.4), name="a_pot")
for k in range(6):
    a = k * 1.05
    tube([A + V((0.62, 2.12, 1.45)), A + V((0.62 + 0.03 * math.cos(a), 2.12 + 0.03 * math.sin(a), 1.52)), A + V((0.62 + 0.06 * math.cos(a), 2.12 + 0.06 * math.sin(a), 1.58))], 0.008, M("#3fa34d", rough=0.6), name="a_leaf")
# orange light strip right of the window
strip = box((0.05, 0.04, 1.4), A + V((WX + WW / 2 + 0.32, 2.27, 1.45)), M("#ff8a1f", emit=6.0), bevel=0.01, name="a_strip")
light("AREA", A + V((WX + WW / 2 + 0.32, 2.1, 2.1)), 40, col=(1, 0.55, 0.2), size=1.0, rot=(90, 0, 0), name="a_striplight")
# toilet (white ceramic) facing -y, a little turned
CER = M("#f2f2ef", rough=0.18, spec=0.6)
tl = []
tl.append(cyl(0.15, 0.34, A + V((0, 0, 0)), CER, r2=0.19, name="a_tbase"))
tl.append(ball(0.25, A + V((0, -0.06, 0.38)), CER, scale=(0.82, 1.08, 0.42), name="a_tbowl"))
tl.append(torus(0.2, 0.035, A + V((0, -0.07, 0.48)), CER, scale=(0.95, 1.25, 1), name="a_tseat"))
tl.append(box((0.42, 0.2, 0.42), A + V((0, 0.26, 0.42)), CER, bevel=0.04, name="a_tank"))
tl.append(box((0.45, 0.23, 0.04), A + V((0, 0.26, 0.84)), CER, bevel=0.015, name="a_tanklid"))
lid = box((0.4, 0.04, 0.48), A + V((0, 0.14, 0.5)), CER, bevel=0.03, rot=(-8, 0, 0), name="a_tlid"); tl.append(lid)
tl.append(cyl(0.012, 0.09, A + V((-0.2, 0.17, 0.74)), M("#c9ccd2", rough=0.2, metal=1.0), rot=(0, 90, 0), name="a_handle"))
toilet = group("a_toilet", tl, at=(0, 0, 0)); toilet.location = A + V((0.36, 0.95, 0)); toilet.scale = (1.3, 1.3, 1.3); toilet.rotation_euler = (0, 0, math.radians(-28))
for o in tl: outline(o, 0.008)
tp = cyl(0.06, 0.11, A + V((0.95, 2.2, 0.95)), M("#f4f2ec", rough=0.8), rot=(0, 90, 0), name="a_tp"); outline(tp, 0.006)
cyl(0.008, 0.16, A + V((0.92, 2.28, 0.95)), M("#c9ccd2", rough=0.2, metal=1.0), rot=(0, 90, 0), name="a_tpbar")
# lights: soft cool key from the window side, warm fill, rim
light("AREA", A + V((-1.2, -1.5, 3.0)), 260, col=(0.85, 0.9, 1.0), size=2.5, rot=(40, 0, -25), name="a_key")
light("AREA", A + V((1.8, -1.0, 2.0)), 110, col=(1, 0.92, 0.85), size=2.5, rot=(55, 0, 45), name="a_fill")
light("AREA", A + V((WX, 1.6, 2.2)), 80, col=(0.6, 0.75, 1.0), size=1.6, rot=(-80, 0, 0), name="a_winlight")
light("AREA", A + V((0, 0.8, 3.5)), 140, col=(0.9, 0.92, 1.0), size=3.0, rot=(0, 0, 0), name="a_top")
earth(A + V((-10, 62, -61)), 70, rot=(20, -10, 200), name="a_earth")
box((8, 3, 0.1), A + V((0, 1.0, 3.4)), PANEL, bevel=0, name="a_ceiling")
# the new guy
ng = Person("newguy", at=A + V((-0.45, 0.5, 0)), yaw=-8, outfit="#f2c11d", hair="#b07a3c", tag_text="NEW GUY", seed=2)
ng.expr(0, "happy"); ng.pose(0, "hips", dur=0.01); ng.say(0.0, W("back") - 0.1 if False else 1.0)

UI = os.path.join(rk.ASSET, "ui")
def ui(name, w, h, at, rot=(90, 0, 0), emit=1.6, t_on=None, t_off=None):
    pl = plane(w, h, at, img_mat(os.path.join(UI, name), "ui_" + name + str(at[0]) + str(at[1]), emit=emit, rough=0.35), rot=rot, name="ui_" + name)
    if t_on is not None or t_off is not None: show(pl, t_on, t_off)
    return pl
HAZ = bpy.data.materials.new("hazard"); HAZ.use_nodes = True; _n = HAZ.node_tree
_w = _n.nodes.new("ShaderNodeTexWave"); _w.wave_type = "BANDS"; _w.inputs["Scale"].default_value = 6; _w.bands_direction = "DIAGONAL"
_r = _n.nodes.new("ShaderNodeValToRGB"); _r.color_ramp.interpolation = "CONSTANT"; _r.color_ramp.elements[0].color = (0.9, 0.62, 0.02, 1); _r.color_ramp.elements[1].position = 0.5; _r.color_ramp.elements[1].color = (0.01, 0.01, 0.012, 1)
_n.links.new(_w.outputs["Fac"], _r.inputs[0]); _n.links.new(_r.outputs[0], _n.nodes["Principled BSDF"].inputs["Base Color"]); _n.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
HULL = M("#5a6170", rough=0.38, metal=0.3); HULLD = M("#30353f", rough=0.4, metal=0.3); ORNG = M("#ff7a14", rough=0.3, emit=1.2)
WARM = M("#ffd27a", emit=5.0); GLASS = glass

def ship(at, name="ship"):
    P = []
    P.append(box((12, 2.3, 2.1), at + V((0, 0, -1.05)), HULL, bevel=0.55, seg=5, name=name + "_hull"))
    P.append(box((12.1, 2.36, 0.16), at + V((0, 0, -0.28)), ORNG, bevel=0.06, name=name + "_stripe"))
    for k in range(9):
        face = {4: "port_ng.jpg", 6: "port_capt.jpg", 7: "port_nav.jpg"}.get(k)
        if face: P.append(plane(0.42, 0.5, at + V((-3.6 + k * 0.85, -1.175, 0.18)), img_mat(os.path.join(HERE, face), "win" + face, emit=0.55), name=name + "_winface"))
        else: P.append(rrect(0.42, 0.5, 0.12, 0.06, at + V((-3.6 + k * 0.85, -1.17, 0.18)), WARM, name=name + "_win"))
        P.append(rrect(0.56, 0.64, 0.16, 0.05, at + V((-3.6 + k * 0.85, -1.15, 0.18)), HULLD, hole=(0.42, 0.5, 0.12), name=name + "_winf"))
    P.append(ui("lodestar.png", 4.2, 0.63, at + V((-1.2, -1.19, 0.72)), emit=0.8))
    nose = cyl(1.05, 2.4, at + V((6.0, 0, 0)), HULLD, r2=0.55, rot=(0, 90, 0), name=name + "_nose", seg=48); P.append(nose)
    can = cyl(0.98, 1.6, at + V((6.3, 0, 0.25)), GLASS, r2=0.45, rot=(0, 90, 0), name=name + "_canopy", seg=48); P.append(can)
    for dz in (-0.55, 0.0, 0.55):
        P.append(cyl(0.42, 0.9, at + V((-6.0, 0, dz * 1.1)), HULLD, r2=0.55, rot=(0, -90, 0), name=name + "_noz", seg=36))
        P.append(cyl(0.3, 0.5, at + V((-6.2, 0, dz * 1.1)), HAZ, r2=0.36, rot=(0, -90, 0), name=name + "_nozring", seg=36))
    for sy in (-1, 1):
        P.append(cyl(0.06, 2.6, at + V((-2.2, sy * 1.1, 0.4)), HULLD, rot=(sy * 90, 0, 0), name=name + "_arm"))
        disc = cyl(1.4, 0.06, at + V((-2.2, sy * 3.9, 0.4)), M("#2b6fd6", rough=0.25, metal=0.4, emit=0.15), rot=(90, 0, 0), name=name + "_panel", seg=64)
        P.append(disc)
        for a in range(0, 180, 30):
            P.append(box((2.7, 0.08, 0.03), at + V((-2.2, sy * 3.94, 0.4)), HULLD, bevel=0, rot=(90, a, 0), name=name + "_panelrib"))
    P.append(box((2.2, 0.5, 0.35), at + V((2.0, 0, 1.0)), HAZ, bevel=0.08, name=name + "_hazbox"))
    g = group(name, P, at=at)
    flames = []
    for dz in (-0.55, 0.0, 0.55):
        fm = M("#9fd0ff", emit=14.0); fl = cyl(0.3, 3.0, at + V((-6.5, 0, dz * 1.1)), fm, r2=0.02, rot=(0, -90, 0), name=name + "_flame", seg=24)
        fl.parent = g; fl.matrix_parent_inverse = Matrix.Translation(V(at)).inverted(); flames.append(fl)
    return g, flames

# ============================================================== SET B: space (Earth + LODESTAR)
B = V((1000, 0, 0))
earth(B + V((0, 60, -78)), 70, rot=(10, 30, 120), name="b_earth")
light("SUN", B + V((0, 0, 20)), 6.0, col=(1, 0.97, 0.92), size=2, rot=(-55, 25, 40), name="b_sun")
light("AREA", B + V((0, -14, 6)), 3500, col=(0.7, 0.8, 1.0), size=12, rot=(70, 0, 0), name="b_fill")
shipB, flB = ship(B + V((0, 0, 0)), "shipB")
for fl in flB: show(fl, W("make") + 0.1, W("Mission")); show(fl, W("real", 1, 59.9), None) if False else None
key(shipB, 1.1, loc=B + V((-14, 6, 2)), rot=(0, 0, -6)); key(shipB, 2.6, loc=B + V((-1, 6, 3)), rot=(0, 0, 10))
key(shipB, 3.3, loc=B + V((4, 14, 6)), rot=(0, -12, 55)); key(shipB, 4.1, loc=B + V((10, 60, 14)), rot=(0, -14, 70))
key(shipB, 28.0, loc=B + V((10, 60, 14)), rot=(0, -14, 70)); key(shipB, 28.05, loc=B, rot=(0, 0, 0)); key(shipB, 30.5, loc=B, rot=(0, 0, 0))
key(shipB, 33.4, loc=B + V((4, 18, 1)), rot=(0, 0, 25)); ease_keys(shipB)

# ============================================================== SET C: mission control
C = V((0, 1000, 0))
box((20, 16, 0.05), C + V((0, 0, -0.05)), M("#23306a", rough=0.55), bevel=0, name="c_floor")
box((20, 0.3, 6), C + V((0, 3.4, 0)), M("#1b2452", rough=0.5, metal=0.2), bevel=0, name="c_wall")
box((20, 16, 0.2), C + V((0, 0, 4.6)), M("#3a3f7a", rough=0.5), bevel=0, name="c_ceil")
for x in range(-8, 9, 2): box((0.05, 16, 0.04), C + V((x, 0, 4.55)), M("#5a64a8", rough=0.5), bevel=0, name="c_grid")
box((20, 0.1, 0.08), C + V((0, 3.2, 4.25)), M("#59c8ff", emit=6.0), bevel=0, name="c_ledstrip")
rrect(6.2, 3.6, 0.12, 0.2, C + V((0, 3.15, 2.35)), M("#0b0d16", rough=0.3, metal=0.5), hole=(5.9, 3.3, 0.06), name="c_screenframe")
SCR = dict(w=5.9, h=3.3, at=C + V((0, 3.12, 2.35)))
ui("worldmap.png", **SCR, t_off=W("exactly") + 0.5)
ui("clock.png", 5.9, 0.3, C + V((0, 3.12, 4.18)), emit=1.4)
for nm, a, b in (("cd_3.png", W("exactly") + 0.5, W("when", 1, 6) + 0.25), ("cd_2.png", W("when", 1, 6) + 0.25, W("they're") - 0.05),
                 ("cd_1.png", W("they're") - 0.05, W("allowed") + 0.3), ("cd_GO.png", W("allowed") + 0.3, W("order") - 0.25),
                 ("cd_NOGO.png", W("order") - 0.25, W("flushing,") - 0.15), ("noflush.png", W("flushing,") - 0.15, None)):
    ui(nm, **SCR, t_on=a, t_off=b)
ui("offcourse.png", 5.9, 3.3, C + V((0, 3.11, 2.35)), t_on=W("You're") - 0.2)
ins = plane(0.95, 1.69, C + V((-1.9, 3.1, 2.55)), img_mat(os.path.join(HERE, "inset.jpg"), "inset", emit=1.4), name="c_inset"); show(ins, None, W("exactly") + 0.5)
insf = rrect(1.03, 1.77, 0.03, 0.02, C + V((-1.9, 3.105, 2.55)), M("#3a8cff", emit=3.0), hole=(0.95, 1.69, 0.02), name="c_insetframe"); show(insf, None, W("exactly") + 0.5)
# desks + operators
DESK = M("#2a2f45", rough=0.4, metal=0.3)
for x in (-2.2, -0.9):
    box((1.25, 0.7, 0.9), C + V((x, 0.9, 0)), DESK, bevel=0.03, name="c_desk"); box((1.3, 0.75, 0.05), C + V((x, 0.9, 0.9)), M("#e8e8ec", rough=0.4), bevel=0.01, name="c_desktop")
    box((0.5, 0.05, 0.32), C + V((x + 0.2, 1.08, 0.95)), M("#10121a", rough=0.3), bevel=0.01, rot=(-15, 0, 0), name="c_mon")
    plane(0.46, 0.28, C + V((x + 0.2, 1.05, 1.1)), M("#4fd1a0", emit=2.5), rot=(75, 0, 0), name="c_monscr")
for k, x in enumerate((-2.0, 1.95)):
    for j, c in enumerate(("#f2c230", "#e8505b", "#2f6fd6", "#f4f4f0")):
        box((0.06, 0.24, 0.3), C + V((-1.1 + k * 1.25 + 0.6 + j * 0.07, 0.75, 0.95)), M(c, rough=0.6), bevel=0.005, name="c_binder")
text("CAPCOM", C + V((-2.2, 0.54, 0.6)), 0.08, M("#e8e8ec"), name="c_lbl"); text("GUIDO", C + V((-0.9, 0.54, 0.6)), 0.08, M("#e8e8ec"), name="c_lbl")
for x in (1.0, 1.9):
    cyl(0.05, 1.0, C + V((x, 0.6, 0)), M("#1a1c22", metal=0.6, rough=0.3), name="c_post")
    box((0.42, 0.34, 0.14), C + V((x, 0.6, 1.0)), M("#e8e8ec", rough=0.35), bevel=0.02, rot=(-20, 0, 0), name="c_podium")
    torus(0.32, 0.025, C + V((x, 0.6, 0.01)), M("#ffc21a", emit=4.0), name="c_ring")
btnG = ball(0.09, C + V((1.0, 0.56, 1.13)), M("#3fd28a", emit=0.6, rough=0.25), scale=(1, 1, 0.5), name="c_btn_go")
btnR = ball(0.09, C + V((1.9, 0.56, 1.13)), M("#ff6a4a", emit=0.6, rough=0.25), scale=(1, 1, 0.5), name="c_btn_no")
box((0.36, 0.3, 0.08), C + V((1.9, 0.6, 1.16)), M("#ffd21a", rough=0.3, emit=0.4), bevel=0.02, rot=(-20, 0, 0), name="c_cover")
ops = []
for k, (x, col, hair) in enumerate(((-2.55, "#2f6fd6", "#a8743c"), (-1.95, "#2f6fd6", "#3a2a1e"), (-1.25, "#2f6fd6", "#3a2a1e"))):
    p = Person(f"op{k}", at=C + V((x, 1.38, 0)), yaw=-8 * (k - 1), outfit=col, hair=hair, hat="headset", seed=10 + k, tag_text="")
    p.rise(0, -0.32, 0.01); p.expr(0, "neutral"); p.pose(0, "press", dur=0.01); ops.append(p)
for k, p in enumerate(ops):
    p.look(W("tells"), yaw=20); p.look(W("exactly"), yaw=-10)
    p.expr(W("You're"), "shocked"); p.look(W("You're"), yaw=10, pitch=-8)
fd = Person("flightdir", at=C + V((0.35, 0.55, 0)), yaw=-12, outfit="#f4f4f0", hair="#2a1a12", hat="headset", seed=21, patches=("flag",), trim="#f4f4f0")
fd.expr(0, "neutral"); fd.pose(0, "rest", dur=0.01)
fd.walk(W("control") - 0.2, W("astronauts") + 0.1, C + V((0.6, 0.45, 0)), hz=1.4); fd.turn(W("astronauts") + 0.2, 0)
fd.say(W("tells"), W("flush.") + 0.3); fd.pose(W("exactly"), "headset"); fd.expr(W("exactly"), "smug")
fd.walk(W("So,"), W("order"), C + V((1.0, 0.25, 0)), hz=1.3); fd.pose(W("order") - 0.2, "press"); fd.expr(W("no", 1, 8), "determined")
fd.jump(W("You're") - 0.05, C + V((0.0, -0.6, 0))); fd.turn(W("You're") - 0.05, 0, 0.01); fd.pose(W("You're") - 0.05, "fist", dur=0.15)
fd.expr(W("You're") - 0.05, "angry"); fd.say(W("You're"), W("flushed?") + 0.4); fd.shake(W("course!"), W("course!") + 0.4, 5)
light("AREA", C + V((0, -3, 4)), 900, col=(0.75, 0.8, 1.0), size=6, rot=(35, 0, 0), name="c_key")
light("AREA", C + V((0, 2.4, 2.3)), 300, col=(0.5, 0.6, 1.0), size=5, rot=(-90, 0, 0), name="c_screenlight")
for x in (-6, 0, 6): light("POINT", C + V((x, 0, 4.2)), 120, col=(0.8, 0.85, 1.0), size=0.5, name="c_ceilpt")

# ============================================================== SET D: crew hall (screen on the wall)
D = V((1000, 1000, 0))
QUILT = M("#c9ccd4", rough=0.55, metal=0.1)
box((14, 10, 0.05), D + V((0, 0, -0.05)), M("#9c9ea3", rough=0.6), bevel=0, name="d_floor")
box((14, 10, 0.2), D + V((0, 0, 4.0)), M("#d9dce2", rough=0.5), bevel=0, name="d_ceil")
for sx in (-1, 1): box((0.3, 10, 4.2), D + V((sx * 3.2, 0, 0)), M("#c3c7cf", rough=0.55), bevel=0, name="d_side")
box((6.4, 0.25, 1.05), D + V((0, 3.1, 0)), M("#8d929c", rough=0.6), bevel=0.02, name="d_quiltlow")
box((6.4, 0.35, 0.06), D + V((0, 2.95, 1.05)), M("#2bb3a3", rough=0.3, metal=0.3), bevel=0.02, name="d_rail")
for k, (x, c) in enumerate(((-1.6, "#2f5fb8"), (1.05, "#ff8a1f"))): box((0.55, 0.3, 0.42), D + V((x, 3.05, 3.1)), M(c, rough=0.6), bevel=0.06, name="d_bag")
hatch = torus(0.5, 0.12, D + V((1.95, 3.15, 1.75)), M("#1fd1c1", rough=0.25, metal=0.4, emit=0.5), rot=(90, 0, 0), name="d_hatch")
box((0.42, 0.06, 0.55), D + V((1.45, 3.15, 2.55)), M("#1f5a36", emit=0.5), bevel=0.01, name="d_headsign")
text("HEAD", D + V((1.45, 3.11, 2.92)), 0.13, M("#ffffff", emit=1.0), name="d_headtxt")
for k in range(5): cyl(0.05, 0.12, D + V((-2.3 + k * 0.2, 2.9, 1.1)), M("#e8332f", rough=0.4), name="d_redcan")
box((14, 0.3, 4), D + V((0, 3.4, 0)), M("#bfc3cc", rough=0.6), bevel=0, name="d_wall")
for x in [k * 0.5 - 6 for k in range(25)]:
    box((0.03, 0.02, 4.0), D + V((x, 3.24, 0)), M("#9aa0ab", rough=0.6), bevel=0, rot=(0, 30, 0), name="d_quilt")
    box((0.03, 0.02, 4.0), D + V((x, 3.24, 0)), M("#9aa0ab", rough=0.6), bevel=0, rot=(0, -30, 0), name="d_quilt")
rrect(1.5 * 1.25, 2.1 * 1.25, 0.08, 0.12, D + V((-0.25, 3.18, 2.45)), M("#0b0d16", rough=0.3, metal=0.5), hole=(1.38, 1.98, 0.05), name="d_screenframe")
ui("noflush.png", 1.38, 1.98 * 0 + 1.98, D + V((0, 3.15, 2.0)), emit=1.5) if False else None
# the wall screen shows the mission-control picture (portrait crop)
dscr = ui("noflush.png", 1.72, 0.97, D + V((-0.25, 3.15, 3.0)), emit=1.5)
plane(1.72, 2.47, D + V((-0.25, 3.16, 2.45)), M("#1b2452", emit=0.4), name="d_screenbg")
box((0.4, 0.1, 0.2), D + V((0.9, 3.2, 2.9)), M("#2fbf5a", emit=2.0), bevel=0.01, name="d_exit")
box((0.08, 0.14, 0.55), D + V((-0.95, 3.15, 1.75)), M("#ff8a1f", emit=4.0), bevel=0.02, name="d_lamp")
box((3.6, 1.1, 0.06), D + V((0, 1.6, 0.9)), M("#e8e8ec", rough=0.4), bevel=0.02, name="d_table")
cyl(0.08, 0.9, D + V((0, 1.6, 0)), M("#7a808c", metal=0.8, rough=0.3), name="d_tableleg")
for x in (-1.2, 1.2): box((0.5, 0.12, 0.16), D + V((x, 1.5, 0.96)), M("#5ab0ff", emit=0.3), bevel=0.02, name="d_tray")
capt = Person("captain", at=D + V((-0.78, 0.55, 0)), yaw=15, outfit="#c8352f", hair_style="none", hat="cap", hat_color="#24345a", seed=31)
capt.expr(0, "neutral"); capt.pose(0, "cross", dur=0.01); capt.floaty(0, 1.0, 0.01); capt.look(W("rolls"), yaw=-20); capt.expr(W("What's"), "worried")
navg = Person("navigator", at=D + V((0.8, 0.6, 0)), yaw=-15, outfit="#7a4fd0", hair="#7a4a2a", hair_style="bun", seed=32)
navg.expr(0, "neutral"); navg.pose(0, "hold2", dur=0.01); navg.floaty(0, 1.0, 0.01); navg.look(W("rolls"), yaw=20); navg.expr(W("What's"), "smug")
ngD = Person("newguyD", at=D + V((0.02, 0.1, 0)), yaw=0, outfit="#f2c11d", hair="#b07a3c", tag_text="NEW GUY", seed=2)
ngD.expr(0, "neutral"); ngD.pose(0, "hold2", dur=0.01); ngD.floaty(0, 1.0, 0.01); ngD.expr(W("rolls") - 0.2, "stare")
cereal = box((0.2, 0.08, 0.28), V((0, 0, 0)), M("#43c86a", rough=0.5), bevel=0.02, name="d_box"); ngD.hold("L", cereal, offset=(0, -0.06, -0.05))
box((0.16, 0.002, 0.1), V((0, -0.045, 0.06)), M("#ffd21a", emit=0.3), bevel=0, name="d_boxlabel").parent = cereal
ngD.expr(W("eyes.") - 0.15, "smug"); ngD.look(W("eyes.") - 0.15, pitch=12, roll=10); ngD.look(W("eyes.") + 0.3, pitch=0)
ngD.expr(W("It's", 1, 11) - 0.05, "happy"); ngD.say(W("It's", 1, 11), W("do?") + 0.3); ngD.pose(W("What's"), "shrug", side=-1)
ngD.expr(W("What's"), "grin")
light("AREA", D + V((0, -2.5, 3.5)), 380, col=(1, 0.97, 0.94), size=5, rot=(40, 0, 0), name="d_key")
light("SPOT", D + V((0.2, 0.3, 3.9)), 900, col=(1, 0.98, 0.95), size=0.15, rot=(0, 0, 0), spot=70, name="d_top"); bpy.data.objects["d_top"].data.shadow_soft_size = 0.03
light("AREA", D + V((2.5, 0, 2.2)), 160, col=(0.75, 0.85, 1.0), size=3, rot=(60, 0, 60), name="d_rim")

# ============================================================== SET E: sleeping bays
E = V((2000, 0, 0))
box((12, 8, 0.05), E + V((0, 0, -0.05)), M("#141a3a", rough=0.5), bevel=0, name="e_floor")
box((12, 0.3, 4), E + V((0, 2.2, 0)), M("#1a2560", rough=0.45, metal=0.3), bevel=0, name="e_wall")
for x in (-1.5, -0.5, 0.5, 1.5): box((0.04, 0.03, 4), E + V((x, 2.04, 0)), M("#0d1230"), bevel=0, name="e_seam")
rrect(0.7, 0.9, 0.18, 0.08, E + V((-0.1, 2.02, 1.7)), M("#c9b07a", rough=0.3, metal=0.7), hole=(0.55, 0.75, 0.14), name="e_port")
plane(0.55, 0.75, E + V((-0.1, 2.05, 1.7)), M("#020308"), name="e_portdark")
plane(0.5, 0.4, E + V((-0.9, 2.04, 2.4)), M("#f4f2e6", rough=0.8), name="e_drawing")
BAG = []
sleepers = []
for k, (x, col, who) in enumerate(((-1.7, "#2f6fd6", "captain"), (-0.6, "#c8352f", None), (0.55, "#3fd24a", "ng"), (1.55, "#7a4fd0", "navigator"))):
    bag = ball(0.36, E + V((x, 1.6, 1.25)), M(col, rough=0.55), scale=(0.95, 0.7, 2.0), name="e_bag"); outline(bag, 0.02); BAG.append(bag)
    tube([E + V((x, 1.62, 2.0)), E + V((x, 1.95, 2.6))], 0.012, M("#c9ccd2", metal=0.8), name="e_strap")
for k, (x, col, hair) in enumerate(((-1.7, "#24345a", None), (-0.6, "#c8352f", "#3a2a1e"), (1.55, "#7a4fd0", "#7a4a2a"))):
    sp = Person(f"sleep{k}", at=E + V((x, 1.35, 1.0)), yaw=0, outfit=col, hair=hair or "#222", hair_style="none" if hair is None else "short",
                hat="cap" if hair is None else None, seed=40 + k, collar=False, patches=())
    sp.expr(0, "sleep"); sp.floaty(0, 0.2, 0.01); sleepers.append(sp)
ngE = Person("newguyE", at=E + V((0.55, 1.35, 1.0)), yaw=0, outfit="#f2c11d", hair="#b07a3c", tag_text="NEW GUY", seed=2)
ngE.expr(0, "sleep"); ngE.floaty(0, 0.2, 0.01); ngE.expr(W("floats") - 0.6, "determined"); ngE.look(W("floats") - 0.6, yaw=25)
ngE.move(W("floats") - 0.1, W("flushes.") + 0.5, E + V((1.6, -0.4, 1.4))); ngE.floaty(W("floats") - 0.1, 1.0); ngE.pose(W("floats"), "float")
light("AREA", E + V((0, -2, 3)), 220, col=(0.55, 0.65, 1.0), size=4, rot=(40, 0, 0), name="e_moon")
light("POINT", E + V((-0.1, 1.5, 1.7)), 40, col=(0.7, 0.8, 1.0), size=0.3, name="e_portlight")

# ============================================================== SET F: cockpit (navigator, star map, radio)
F_ = V((2000, 1000, 0))
box((10, 8, 0.05), F_ + V((0, 0, -0.05)), M("#20242e", rough=0.4, metal=0.4), bevel=0, name="f_floor")
for sx in (-1, 1): box((0.3, 6, 3.6), F_ + V((sx * 1.8, 0, 0)), M("#2a2f3a", rough=0.4, metal=0.4), bevel=0.05, name="f_side")
box((3.6, 0.3, 0.95), F_ + V((0, 2.1, 0)), M("#2a2f3a", rough=0.4, metal=0.4), bevel=0.04, name="f_dashbase")
box((3.4, 0.9, 0.12), F_ + V((0, 1.75, 0.95)), M("#1a1d24", rough=0.35, metal=0.4), bevel=0.03, rot=(-18, 0, 0), name="f_dash")
for k in range(30):
    x = -1.5 + (k % 10) * 0.33; y = 1.55 + (k // 10) * 0.2
    box((0.07, 0.07, 0.03), F_ + V((x, y, 1.07 + (k // 10) * 0.06)), M(("#ff5a4a", "#ffd21a", "#4fd1a0", "#59c8ff")[k % 4], emit=2.5), bevel=0.01, name="f_btn")
rrect(3.4, 2.0, 0.3, 0.12, F_ + V((0, 2.3, 2.1)), M("#2a2f3a", rough=0.4, metal=0.5), hole=(3.1, 1.75, 0.25), name="f_winframe")
plane(3.1, 1.75, F_ + V((0, 2.33, 2.1)), glass, name="f_glass")
ui("starmap.png", 0.55, 0.73, F_ + V((-1.64, 0.8, 1.8)), rot=(90, 0, -90), emit=0.25)
for (dy, dz) in ((-0.3, 0.4), (0.3, 0.4), (-0.3, -0.4), (0.3, -0.4)): box((0.002, 0.1, 0.04), F_ + V((-1.635, 0.8 + dy, 1.8 + dz - 0.02)), M("#f0f0e8", rough=0.9), bevel=0, rot=(0, 0, 0), name="f_tape")
radio = box((0.7, 0.35, 0.4), F_ + V((1.2, 1.2, 1.0)), M("#2d3039", rough=0.35, metal=0.5), bevel=0.03, name="f_radio")
plane(0.34, 0.12, F_ + V((1.05, 1.02, 1.28)), M("#ff8a1f", emit=4.0), name="f_radiodisp")
text("12:12", F_ + V((1.05, 1.01, 1.28)), 0.1, M("#ffd27a", emit=6.0), name="f_radiotxt")
for k in range(6): cyl(0.012, 0.01, F_ + V((1.3 + (k % 3) * 0.07, 1.02, 1.12 + (k // 3) * 0.08)), M("#0a0a0c"), rot=(90, 0, 0), name="f_grill")
radled = box((0.05, 0.02, 0.05), F_ + V((0.9, 1.02, 1.12)), M("#ff2a2a", emit=8.0), bevel=0, name="f_led"); show(radled, W("crackles.") - 0.1, None)
navF = Person("navigatorF", at=F_ + V((0.0, 0.65, 0)), yaw=180, outfit="#7a4fd0", hair="#7a4a2a", hair_style="bun", seed=32)
navF.rise(0, -0.3, 0.01); navF.expr(0, "neutral"); navF.pose(0, "press", dur=0.01); navF.expr(W("window,"), "shocked"); navF.look(W("navigator") + 0.3, yaw=15, pitch=10)
light("AREA", F_ + V((0, -1.5, 3)), 300, col=(0.9, 0.92, 1.0), size=3, rot=(30, 0, 0), name="f_key")
light("AREA", F_ + V((0, 2.6, 2.2)), 150, col=(0.6, 0.75, 1.0), size=3, rot=(-80, 0, 0), name="f_win")
# glitter cloud next to the ship (flush crystals)
def glitter(center, n, spread, t_on, seed=1, name="glit"):
    r = random.Random(seed); obs = []
    gm = M("#ffffff", emit=18.0)
    for k in range(n):
        p = center + V((r.gauss(0, spread[0]), r.gauss(0, spread[1]), r.gauss(0, spread[2])))
        o = ball(r.uniform(0.006, 0.022), p, gm, name=name, seg=6); obs.append(o)
    g = group(name + "_grp", obs, at=center); show(g, t_on, None)
    return g
import random
glitB = glitter(B + V((3, -3, 1.5)), 400, (4, 2.5, 1.6), W("hundreds") - 0.2, seed=3, name="b_glit")
# outside the cockpit window: the same glitter (seen from inside)
glitF = glitter(F_ + V((0.5, 7, 2.6)), 260, (3, 2.5, 1.2), W("hundreds") - 0.2, seed=4, name="f_glit")

# ============================================================== cameras (reference shot timeline)
cam_shot(0.0, 1.12, [(0.0, A + V((-0.1, -1.7, 1.45)), A + V((-0.1, 1.5, 1.42)), 17.0), (1.12, A + V((-0.1, -1.45, 1.45)), A + V((-0.1, 1.5, 1.42)), 17.0)])
cam_shot(1.12, W("You", 2) - 0.1, [(1.12, B + V((-9, -9, 6.5)), B + V((-8, 6, 0.0)), 24.0), (2.6, B + V((-3, -9, 7.0)), B + V((-1, 6, 0.5)), 24.0),
                                (W("You", 2) - 0.1, B + V((1, -6, 3.5)), B + V((8, 40, 12)), 24.0)])
cam_shot(W("You", 2) - 0.1, 10.0, [(W("You", 2) - 0.1, C + V((-1.75, 2.05, 2.75)), C + V((-1.9, 3.1, 2.6)), 24.0), (W("mission") + 0.2, C + V((0, 0.0, 2.1)), C + V((0, 3.1, 2.2)), 20.0),
                                 (W("astronauts") + 0.2, C + V((-0.3, -3.9, 2.05)), C + V((-0.3, 3.1, 1.75)), 16.0), (W("order"), C + V((0.1, -3.5, 2.05)), C + V((0.1, 3.1, 1.8)), 16.0),
                                 (W("flushing,"), C + V((0.0, -1.2, 2.1)), C + V((0, 3.1, 2.3)), 20.0), (10.0, C + V((0.0, 1.4, 2.45)), C + V((0, 3.1, 2.45)), 24.0)])
cam_shot(10.0, 13.88, [(10.0, D + V((0.05, -0.75, 1.75)), D + V((0.05, 2.0, 1.6)), 16.0), (10.55, D + V((0.0, -2.35, 1.85)), D + V((0.0, 2.0, 1.6)), 16.0), (13.88, D + V((0.1, -2.2, 1.85)), D + V((0.05, 2.0, 1.55)), 16.0)])
cam_shot(13.88, 16.58, [(13.88, E + V((0.1, -2.4, 1.75)), E + V((0.0, 1.6, 1.55)), 16.0), (16.58, E + V((0.5, -1.9, 1.8)), E + V((0.8, 1.0, 1.55)), 16.0)])
cam_shot(16.58, 17.75, [(16.58, A + V((-0.2, -1.2, 1.5)), A + V((0.25, 1.1, 1.0)), 17.0), (17.75, A + V((-0.15, -1.0, 1.48)), A + V((0.25, 1.1, 1.0)), 17.0)])
cam_shot(17.75, 23.67, [(17.75, F_ + V((0.1, 1.5, 1.55)), F_ + V((0, 0.6, 1.2)), 17.0), (W("window,"), F_ + V((0.05, 1.3, 1.5)), F_ + V((0, 0.6, 1.25)), 17.0),
                        (W("hundreds"), F_ + V((1.6, 4.2, 3.6)), F_ + V((0, 0.8, 1.3)), 20.0), (23.67, F_ + V((2.6, 5.6, 4.2)), F_ + V((0, 0.8, 1.3)), 20.0)])
cam_shot(23.67, 25.62, [(23.67, F_ + V((0.1, 0.9, 1.8)), F_ + V((-1.64, 0.8, 1.8)), 20.0), (25.62, F_ + V((-0.25, 0.85, 1.8)), F_ + V((-1.64, 0.8, 1.8)), 20.0)])
cam_shot(25.62, 26.4, [(25.62, F_ + V((0.7, -0.6, 1.8)), F_ + V((1.1, 1.3, 1.0)), 17.0), (26.4, F_ + V((0.75, -0.45, 1.75)), F_ + V((1.1, 1.3, 1.0)), 17.0)])
cam_shot(26.4, 28.92, [(26.4, C + V((0.05, -2.6, 1.7)), C + V((0.0, 0.5, 1.85)), 17.0), (28.92, C + V((0.05, -2.3, 1.7)), C + V((0.0, 0.5, 1.85)), 17.0)])
cam_shot(28.92, 33.42, [(28.92, B + V((-0.2, -2.9, 0.2)), B + V((-0.2, 0, 0.18)), 24.0), (30.5, B + V((1.0, -4.6, 0.9)), B + V((-0.6, 0, 0.5)), 22.0),   # Dec 18: was x -2.0, flew through the blue solar disc (x -3.6..-0.8 at y -3.9)
                        (33.42, B + V((-6, -22, 4)), B + V((0, 0, 0)), 26.0)])

# ============================================================== second half
# bathroom side wall with a blue door (for the second bathroom angle)
box((0.3, 6, 3.6), A + V((-2.2, 0, 0)), NAVY, bevel=0.005, name="a_sidewall")
dr = rrect(0.95, 2.0, 0.35, 0.1, A + V((-2.04, 0.6, 1.05)), M("#2f5fb8", rough=0.35, metal=0.3), rot=(0, 0, 90), name="a_door")
rrect(1.15, 2.2, 0.42, 0.06, A + V((-2.06, 0.6, 1.05)), M("#5a6275", rough=0.3, metal=0.7), rot=(0, 0, 90), hole=(0.95, 2.0, 0.35), name="a_doorframe")
for k in range(4): box((0.02, 0.7, 0.03), A + V((-1.99, 0.6, 0.6 + k * 0.25)), M("#24478a", rough=0.4), bevel=0, name="a_doorslat")
captA = Person("captainA", at=A + V((-1.75, 0.6, 0)), yaw=70, outfit="#c8352f", hair_style="none", hat="cap", hat_color="#24345a", seed=31)
captA.hide(-1); captA.show(W("But") - 0.1); captA.expr(0, "smug"); captA.pose(0, "cross", dur=0.01); captA.say(W("how"), W("flush?", 1, 33))
ng.pose(W("how") - 0.1, "shrug"); ng.expr(W("how") - 0.1, "worried"); ng.say(W("how"), W("flush?", 1, 33) + 0.2)
ng.expr(W("Well,"), "smug"); ng.pose(W("Well,"), "point", side=1); ng.look(W("pipes."), yaw=-20)
ng.expr(0.9, "happy"); ng.say(0.0, 1.0)
# night: dim bathroom for the flush (16.6-17.8) + NG at the handle
ngA2 = Person("newguyA2", at=A + V((0.05, 0.85, 0)), yaw=-60, outfit="#f2c11d", hair="#b07a3c", tag_text="NEW GUY", seed=2)
ngA2.hide(-1); ngA2.show(W("flushes.") - 0.5); ngA2.hide(W("flushes.") + 1.2); ngA2.expr(0, "determined"); ngA2.floaty(0, 0.6, 0.01)
ngA2.pose(W("flushes.") - 0.4, "reach", side=-1, dur=0.25); ngA2.expr(W("flushes.") + 0.1, "grin")
ng.hide(W("flushes.") - 0.5); ng.show(W("flushes.") + 1.2)
# ---------------- H: the hose tunnel (inside the hull pipe) + nozzle
H = V((3000, 0, 0))
for k in range(26):
    torus(0.42, 0.07, H + V((0, k * 0.5, 0)), HAZ, rot=(90, 0, 0), name="h_rib")
cyl(0.44, 13, H + V((0, -0.2, 0)), M("#2a2a2e", rough=0.4, metal=0.5), rot=(-90, 0, 0), name="h_pipe", cap=False)
light("POINT", H + V((0, 6, 0)), 60, col=(1, 0.85, 0.4), size=0.3, name="h_lamp")
light("POINT", H + V((0, 12.8, 0)), 220, col=(0.6, 0.85, 1.0), size=0.4, name="h_end")
noz = cyl(0.3, 0.4, H + V((0, 13.2, 0)), M("#c9ccd2", rough=0.2, metal=0.9), r2=0.18, rot=(-90, 0, 0), name="h_nozzle")
ball(0.16, H + V((0, 13.6, 0)), M("#8fd8ff", emit=3.0), name="h_glowend")
# nozzle on the ship's side (B): a white jet that kicks the ship sideways
jetm = M("#e8f4ff", emit=10.0)
jets = []
_jr = random.Random(5)
for k in range(320):
    d_ = _jr.random() ** 0.7 * 6.0
    j = ball(0.006 + 0.014 * _jr.random(), B + V((1.0 + _jr.gauss(0, 0.06 + 0.08 * d_), -1.3 - d_, -0.55 + _jr.gauss(0, 0.05 + 0.07 * d_))), jetm, name="b_jet", seg=6); jets.append(j)
jetg = group("b_jetg", jets, at=B); jetg.parent = shipB; jetg.matrix_parent_inverse = Matrix.Translation(B).inverted()
show(jetg, W("sprays") - 0.1, W("tiny", 1, 43) + 0.9)
cyl(0.12, 0.25, B + V((1.0, -1.15, -0.55)), M("#c9ccd2", rough=0.2, metal=0.9), r2=0.08, rot=(90, 0, 0), name="b_sidenozzle").parent = None
key(shipB, 40.7, loc=B, rot=(0, 0, 0)); key(shipB, 43.9, loc=B + V((0, 3.5, 0)), rot=(0, 0, 9)); key(shipB, 44.0, loc=B, rot=(0, 0, 0))
key(shipB, 60.05, loc=B, rot=(0, 0, 0)); key(shipB, 60.1, loc=B, rot=(0, 0, 90)); key(shipB, DUR, loc=B + V((0, 9, 0.6)), rot=(0, 0, 90)); ease_keys(shipB)
for fl in flB: show(fl, W("make") + 0.1, W("drift,") + 0.0) if False else None
# ---------------- I: droplet -> boil -> freeze -> snowflake (macro, black space + hull edge)
I_ = V((3000, 1000, 0))
box((6, 0.4, 3), I_ + V((0, 3.0, -1.6)), HULL, bevel=0.2, name="i_hull"); box((6, 0.42, 0.12), I_ + V((0, 3.0, -0.2)), ORNG, bevel=0.04, name="i_stripe")
water = bpy.data.materials.new("water"); water.use_nodes = True; wb = water.node_tree.nodes["Principled BSDF"]
wb.inputs["Base Color"].default_value = (0.45, 0.75, 1.0, 1); wb.inputs["Transmission Weight"].default_value = 0.55; wb.inputs["Roughness"].default_value = 0.05; wb.inputs["Emission Color"].default_value = (0.3, 0.6, 1.0, 1); wb.inputs["Emission Strength"].default_value = 0.6; wb.inputs["IOR"].default_value = 1.33
water.use_raytrace_refraction = True if hasattr(water, "use_raytrace_refraction") else None
wb.inputs["Transmission Weight"].default_value = 1.0; wb.inputs["Emission Strength"].default_value = 0.15
drop = ball(0.32, I_ + V((0, 0, 0.6)), water, name="i_drop", seg=64); show(drop, None, W("freezes"))
for k in range(30):
    b_ = ball(0.03 + 0.03 * random.random(), I_ + V((random.uniform(-0.35, 0.35), random.uniform(-0.35, 0.35), 0.6 + random.uniform(-0.35, 0.35))), M("#ffffff", rough=0.1, emit=1.5), name="i_bub", seg=10)
    show(b_, W("boils"), W("freezes"))
icem = M("#dff3ff", rough=0.35, emit=0.8)
ice = ball(0.5, I_ + V((0, 0, 0.6)), icem, name="i_ice", seg=64); show(ice, W("freezes"), W("into", 1, 46))
flake = []
for a in range(0, 360, 60):
    ra = math.radians(a)
    flake.append(tube([I_ + V((0, -0.2, 0.6)), I_ + V((0.7 * math.cos(ra), -0.2, 0.6 + 0.7 * math.sin(ra)))], 0.03, M("#e8f6ff", emit=6.0), name="i_arm"))
    for f_ in (0.35, 0.55):
        p0 = V((0.7 * f_ * math.cos(ra), -0.2, 0.6 + 0.7 * f_ * math.sin(ra)))
        for sgn in (-1, 1):
            rb = ra + sgn * math.radians(45)
            flake.append(tube([I_ + p0, I_ + p0 + V((0.18 * math.cos(rb), 0, 0.18 * math.sin(rb)))], 0.018, M("#e8f6ff", emit=6.0), name="i_twig"))
flg = group("i_flake", flake, at=I_ + V((0, -0.2, 0.6))); show(flg, W("into", 1, 46), W("tiny", 1, 47.5) + 0.3)
key(flg, W("into", 1, 46), rot=(0, 0, 0)); key(flg, W("tiny", 1, 47.5), rot=(0, 40, 0))
glitI = glitter(I_ + V((0, 0, 0.6)), 500, (2.5, 2.5, 1.8), W("millions"), seed=9, name="i_glit")
light("AREA", I_ + V((-2, -3, 3)), 400, col=(0.9, 0.95, 1.0), size=3, rot=(40, 0, -30), name="i_key")
# ---------------- the sun (for 'catch the sun')
sunb = ball(6, B + V((-60, 120, 40)), M("#ffffff", emit=60.0), name="b_sundisc")
glitB2 = glitter(B + V((1.5, -3.5, 0.5)), 900, (5, 2.5, 2.0), W("catch") - 0.3, seed=11, name="b_glit2")
# ---------------- cockpit crew for the ending
captF = Person("captainF", at=F_ + V((-0.75, 0.75, 0)), yaw=180, outfit="#c8352f", hair_style="none", hat="cap", hat_color="#24345a", seed=31)
captF.rise(0, -0.3, 0.01); captF.expr(0, "neutral"); captF.expr(W("even"), "worried"); captF.look(W("can't"), yaw=-15)
navF.jump(W("So", 2) - 0.1, F_ + V((0.75, 0.75, 0))); navF.expr(W("So", 2) - 0.1, "smug"); navF.look(W("can't"), yaw=15)
ngF = Person("newguyF", at=F_ + V((0.0, 1.05, 0.25)), yaw=180, outfit="#f2c11d", hair="#b07a3c", tag_text="NEW GUY", seed=2)
ngF.floaty(0, 1.0, 0.01); ngF.hide(-1); ngF.show(W("So", 2) - 0.1); captF.hide(-1); captF.show(W("So", 2) - 0.1); ngF.expr(0, "neutral"); ngF.pose(W("So", 2) - 0.1, "chin"); ngF.expr(W("can't"), "worried")
phone = box((0.09, 0.012, 0.18), V((0, 0, 0)), M("#16181d", rough=0.25, metal=0.4), bevel=0.012, name="j_phone")
ps = plane(0.08, 0.165, V((0, -0.008, 0)), img_mat(os.path.join(UI, "phone.png"), "phonescr", emit=1.6), name="j_phonescr"); ps.parent = phone
ngF.hold("L", phone, offset=(0, -0.06, 0.06)); show(phone, W("And", 1, 55) - 0.1, W("only") - 0.2)
ngF.pose(W("And", 1, 55) - 0.2, "hold"); ngF.expr(W("GPS"), "worried")
sext = []
sext.append(torus(0.1, 0.012, V((0, 0, 0)), M("#e3b341", rough=0.25, metal=1.0), rot=(90, 0, 0), name="k_arc"))
sext.append(cyl(0.02, 0.22, V((0, 0, 0)), M("#e3b341", rough=0.25, metal=1.0), rot=(90, 0, 0), name="k_scope"))
sext.append(box((0.2, 0.01, 0.02), V((0, 0, -0.08)), M("#e3b341", rough=0.25, metal=1.0), bevel=0, name="k_bar"))
sx = group("k_sextant", sext, at=(0, 0, 0)); ngF.hold("L", sx, offset=(0, -0.08, 0.04)); show(sx, W("find") - 0.4, None)
ngF.turn(57.9, 0, 0.01); ngF.pose(W("find") - 0.5, "salute"); ngF.expr(W("find"), "determined")
# sextant eyepiece view: a gold reticle ring in front of the camera over the stars
K = V((4000, 0, 0))
torus(0.5, 0.06, K + V((0, 0, 0)), M("#d9a23a", rough=0.25, metal=1.0, emit=0.3), rot=(90, 0, 0), name="k_ring")
for a in (0, 90): box((1.0, 0.005, 0.008), K + V((0, 0, 0)), M("#ffd27a", emit=3.0), bevel=0, rot=(0, a, 0), name="k_cross")
plane(6, 6, K + V((0, -0.2, 0)), M("#3a2208", rough=0.5), name="k_back") if False else None
for (x, z) in ((0.0, 0.0), (0.2, 0.15), (-0.25, -0.1)): ball(0.02, K + V((x, 3.0, z)), M("#ffffff", emit=30.0), name="k_star", seg=10)
light("POINT", K + V((0, -0.6, 0.3)), 30, col=(1, 0.8, 0.4), size=0.2, name="k_lamp")

cam_shot(33.42, 37.92, [(33.42, A + V((1.6, -2.2, 1.6)), A + V((-0.8, 1.0, 1.15)), 16.0), (37.92, A + V((1.35, -1.9, 1.55)), A + V((-0.7, 1.0, 1.1)), 16.0)])
cam_shot(37.92, 38.45, [(37.92, A + V((0.0, -0.3, 1.2)), A + V((0.36, 0.95, 0.55)), 20.0), (38.45, A + V((0.1, 0.0, 1.05)), A + V((0.36, 0.95, 0.45)), 20.0)])
cam_shot(38.45, 40.75, [(38.45, H + V((0, 0.5, 0.05)), H + V((0, 8, 0)), 16.0), (W("straight"), H + V((0, 10.5, 0.0)), H + V((0, 14, 0)), 18.0), (40.75, H + V((0, 12.4, 0.0)), H + V((0, 14, 0)), 18.0)])
cam_shot(40.75, 42.79, [(40.75, B + V((3.5, -4.0, -0.2)), B + V((0.8, -1.6, -0.5)), 22.0), (42.79, B + V((4.0, -4.6, 0.2)), B + V((0.8, -1.6, -0.5)), 22.0)])
cam_shot(42.79, 43.92, [(42.79, B + V((12, -22, 4)), B + V((0, 0, 0)), 30.0), (43.92, B + V((12, -20, 4)), B + V((0, 2, 0)), 30.0)])
cam_shot(43.92, 48.88, [(43.92, I_ + V((0.0, -2.2, 0.75)), I_ + V((0, 0, 0.6)), 26.0), (W("freezes"), I_ + V((0.0, -1.8, 0.7)), I_ + V((0, 0, 0.6)), 26.0), (48.88, I_ + V((0.2, -3.6, 0.9)), I_ + V((0, 0, 0.6)), 22.0)])
cam_shot(48.88, 52.04, [(48.88, B + V((2, -9, 1.5)), B + V((-30, 60, 25)), 22.0), (W("glitter", 1, 50), B + V((4, -9, 1.5)), B + V((0, 0, 0.3)), 22.0), (52.04, B + V((5, -8.5, 1.6)), B + V((0, 0, 0.3)), 22.0)])
cam_shot(52.04, 55.75, [(52.04, F_ + V((0, 4.2, 2.4)), F_ + V((0, 0.9, 1.5)), 18.0), (55.75, F_ + V((0, 3.7, 2.2)), F_ + V((0, 0.9, 1.5)), 18.0)])
cam_shot(55.75, 56.71, [(55.75, F_ + V((0.25, 0.35, 1.5)), F_ + V((0.15, 0.85, 1.35)), 24.0), (56.71, F_ + V((0.25, 0.45, 1.48)), F_ + V((0.15, 0.85, 1.35)), 24.0)])
cam_shot(56.71, 57.92, [(56.71, B + V((0, -30, 10)), B + V((0, 200, 60)), 22.0), (57.92, B + V((0, -30, 10)), B + V((0, 200, 70)), 22.0)])
cam_shot(57.92, 59.42, [(57.92, F_ + V((0.5, -0.7, 1.75)), F_ + V((0.0, 1.05, 1.75)), 20.0), (59.42, F_ + V((0.45, -0.5, 1.75)), F_ + V((0.0, 1.05, 1.75)), 20.0)])
cam_shot(59.42, 60.12, [(59.42, K + V((0, -1.1, 0)), K + V((0, 3, 0)), 24.0), (60.12, K + V((0, -0.95, 0)), K + V((0, 3, 0)), 24.0)])
cam_shot(60.12, DUR, [(60.12, B + V((0.5, -16, 3.5)), B + V((0, 6, 0.5)), 24.0), (DUR, B + V((0.4, -15, 3.4)), B + V((0, 14, 1.2)), 24.0)])
for fl in flB: key(fl, 60.1, hide=False)
rk._const(flB)
