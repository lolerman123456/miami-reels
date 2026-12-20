import math, os, json, random
from mathutils import Vector as V, Matrix
from rk import *
import rk
from char3d import Person
import char3d
char3d.TEMPO = 1.6; char3d.BOUNCE = 0.6

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, "timing.json")))
WORDS = [(w["w"], w["s"], w["e"]) for l in TM["lines"] for w in l["words"]]
def W(word, k=1, after=0.0):
    n = 0
    for (w, s, e) in WORDS:
        if s >= after and w.lower().strip(".,?!") == word.lower().strip(".,?!"):
            n += 1
            if n == k: return s
    raise KeyError(word)
def L(i): return TM["lines"][i]["words"][0]["s"]
DUR = round(TM["video_end"], 2)
setup(dur=DUR)
from rk_modern import *
day_sky(top=(0.18, 0.42, 0.95), horizon=(0.78, 0.88, 1.0), warm=0.05, strength=1.0)      # bright midday
rk.CAM_ENERGY = 24.0; rk.CAM_EASE = "flow"
t = W


def loc(x,y,z=0):return V((x,y,z))
def cue(i,word):
    return next((w['s'] for w in TM['lines'][i]['words'] if w['w'].lower().strip('.,?!')==word), (L(i)+L(i+1))*.5)
navy=M('#132238');steel=M('#a2adbc',metal=.55);white=M('#fff9df');red=M('#cb2131')
def block(p,size,m):return box(size,p,m,bevel=.012)
A=loc(0,0)
ground(A,m=M('#78934a'));road(A,length=180)
sun(loc(0,0,25),energy=2.6,rot=(-34,-18,32))
light('AREA',loc(0,-11,13),1450,size=16,rot=(38,0,0))
for j in range(-13,14):
    tree(loc(j*5,32+3*math.sin(j)),h=6+j%4,seed=j)
    if j%2==0:utility_pole(loc(j*5+2,7),h=7)
for j in range(44):
    x=-54+j*2.45
    if min(abs(x),abs(x-36))<4:continue
    for y in [11,-38]:
        block(loc(x,y+10), (2.27,20,1.2),M(['#dbaf3d','#b99836','#d4a02e'][j%3]))
        for k in range(4):cyl(.09,1.7,loc(x+k*.42-.67,y),M('#eec557'),seg=6,r2=.018)
warehouse(loc(-22,20),w=18,d=12,h=5,doors=2,sign='MILL ROAD   GRAIN')
semi(loc(5,-1.84,.05),cab='#e94a26',name='mayaTruck',logo='VALLEY')
pickup(loc(-24,-1.85,.05),col='#1c598c',beams=False)
for j in range(6):
    p=Person('crew'+str(j),at=loc(-16-j*1.7,10),outfit=['#194877','#e68122'][j%2],hat='cap',seed=5+j)
    p.liven(0,DUR,every=1.1)
def crossing(x,tag):
    for k in range(-48,49):
        block(loc(x,k*.9,.004),(3.12,.27,.045),M('#604331'))
    for dx in [-.72,.72]:block(loc(x+dx,0,.049),(.11,88,.034),steel)
    for side in [-1,1]:
        a=loc(x+side*4.4,side*5.25)
        cyl(.104,4.6,a,steel)
        block(a+loc(0,0,2.82),(1.95,.1,.106),steel)
        for z in [-1,1]:
            box((1.85,.084,.21),a+loc(0,0,4.03),white,rot=(0,z*33,0),origin='center')
            b=a+loc(z*.53,-.1,2.88)
            cyl(.415,.144,b,navy,rot=(90,0,0))
            bulb=emit_mat('signal'+str(x)+str(side)+str(z),'#ff2024',.45)
            cyl(.262,.084,b+loc(0,-.144),bulb,rot=(90,0,0))
            if x==0:
                for k in range(int(DUR*2)+2):kmat(bulb,k*.5,5 if k%2==(z+1)//2 else .18)
        board(a+loc(0,-.22,1.15),1.67,1.02,['REPORT EMERGENCY','1-800-XXX-XXXX','CROSSING  '+tag],bg='#064fa4',fg='#ffffff',frame='#ffffff',name='ENS')
        block(a+loc(1.1,0),(.35,.35,1.25),steel)
        for k in range(10):block(a+loc(1.1,0,1.25+k*.45),(.128,.135,.45),red if k%2 else white)
crossing(0,'XXX XXX A');crossing(36,'XXX XXX B')
P=loc(-26,-8)
fence(loc(-40,-11),loc(-14,-11),posts=14)
maya=Person('Maya',at=P,yaw=10,outfit='#dc5124',hair_style='bun',hat='cap',hat_color='#14365b',tag_text='MAYA',seed=46)
maya.pose(0,'hold',side=-1,dur=.01);maya.expr(0,'worried')
maya.hold('R',phone(screen='CALL',col='#097263'),offset=(0,-.049,.065))
maya.say(0,L(1)-.18);maya.look(L(2),yaw=31);maya.pose(cue(2,'well'),'point',side=1)
maya.pose(L(5),'hold',side=-1);maya.look(L(6),pitch=-15)
maya.hand_to(cue(6,'emergency'),'R',(-.404,-.16,1.24));maya.expr(L(6),'determined')
maya.look(cue(6,'reads'),yaw=-8);maya.say(cue(6,'reads'),L(7)-.12)
D=loc(1000,0)
ground(D,size=(42,42),m=M('#33556b'))
block(D+loc(0,6),(26,.25,6),M('#143155'))
for j in range(-4,5):
    block(D+loc(2.35*j,5.82,1),(2.14,.08,2.8),emit_mat('window'+str(j),'#579cdc',.75))
    block(D+loc(2.35*j,5.71,2.3),(2.15,.09,.07),navy)
for j in range(6):
    x=(-1 if j%2 else 1)*(2.75+j//2*2.55)
    desk(D+loc(x,2.36))
    op=Person('operator'+str(j),at=D+loc(x,3),hat='headset',outfit='#197392',seed=55+j)
    op.liven(0,DUR,every=1.1)
    board(D+loc(x,2.27,.81),1.26,.65,['RAIL OPS'],bg='#132950')
desk(D+loc(0,-.62),w=2.5)
paper_stack(D+loc(-.72,-.55,.8))
radio=Person('dispatch',at=D,hat='headset',outfit='#156080',tag_text='RAIL',seed=66)
radio.pose(0,'headset',side=-1);radio.expr(0,'worried');radio.say(L(1),L(2)-.1)
radio.look(L(1),pitch=9);radio.pose(L(7),'point');radio.expr(L(7),'determined')
radio.pose(L(8),'headset',side=-1);radio.say(L(8),cue(8,'then'))
light('AREA',D+loc(0,-3,5),440,size=5,rot=(35,0,0))
B=D+loc(0,3,1.02)
board(B,4.5,2.65,['MILL ROAD','','',''],bg='#122641')
for x in [-1.15,1.15]:
    block(B+loc(x,-.1,.32),(.08,.045,1.56),steel)
    board(B+loc(x,-.14,1.5),.74,.4,['A' if x<0 else 'B'],bg='#1061ac')
block(B+loc(0,-.155,.98),(4,.04,.13),white)
dot=emit_mat('pin','#ff3620',.24)
ball(.188,B+loc(-1.15,-.27,1.04),dot)
for k in range(7):kmat(dot,L(7)+k*.29,4 if k%2 else .5)
# A separate stretch of line, well upstream from the crossing.
T=loc(0,1000)
ground(T,m=M('#808c46'))
sun(T+loc(0,0,30),energy=2.5,rot=(-32,-22,30))
for j in range(-44,45):
    block(T+loc(0,j*.9),(3.2,.29,.095),M('#644933'))
    if j%3==0:
        for side in [-1,1]:pine(T+loc(side*(8+j%5),j),h=6+j%4)
for side in [-1,1]:block(T+loc(.72*side,0,.095),(.13,98,.11),steel)
parts=[]
def unit(x,y,z,w,d,h,m):parts.append(block(T+loc(x,y,z),(w,d,h),m))
gold=M('#ffad16')
for j in range(4):
    y=j*11
    unit(0,y,.98,3,10.95,.44,navy)
    for ky in [-4,-2.8,2.8,4]:
        for dx in [-1,1]:parts.append(cyl(.51,.48,T+loc(dx*.72,y+ky,.71),navy,rot=(0,90*dx,0)))
    if j:
        unit(0,y,1.42,2.9,10.5,3.2,[gold,red,steel,navy][j])
        for dx in [-1,1]:
            for k in range(-9,10):unit(1.46*dx,y+.52*k,1.48,.08,.09,3,steel)
    else:
        unit(0,0,1.42,2.84,10.4,1.46,gold)
        unit(0,-2.4,2.87,3,3,1.81,gold)
        unit(0,-2.4,4.68,3.22,3.36,.19,navy)
        unit(0,1.98,2.86,2.44,6,1.37,navy)
        unit(0,-5.24,1.55,2.9,.14,.38,red)
        for dx in [-1,1]:
            unit(dx*.71,-3.92,3.31,1.22,.08,.93,navy)
            parts.append(cyl(.21,.19,T+loc(dx*.93,-5.2,2.24),emit_mat('beam','#ffe9ac',6),rot=(90,0,0)))
train=group('westbound',parts,T)
ta,tb=cue(8,'trains'),cue(8,'then')
key(train,ta,loc=T+loc(0,8));key(train,tb,loc=T+loc(0,-6))
for fc in rk._fcurves(train.animation_data.action):
    for k in fc.keyframe_points:k.interpolation='LINEAR'

# Camera moves start on transcript words. The office is a separate set.
def push(a,b,p,q,target,lens=21):
    fly(a,b,[p,q],target,lens=lens,into='cut',energy=0)
def arc(a,b,p,r,R,z,Z,look,aa=-25,bb=19):
    orbit(a,b,p,r,aa,bb,h0=z,h1=Z,look_z=look,lens=21,r1=R,into='cut')
S=loc(-4.4,-5.25)
arc(0,cue(0,'tracks'),S,5,10,2.5,5,2.18,12,-23)
arc(cue(0,'tracks'),L(1),P,3.5,2.25,1.65,1.42,1.21,35,2)
arc(L(1),L(2),D,2.9,2.05,1.6,1.46,1.29)
arc(L(2),cue(2,'but'),P,3,5.8,1.51,2.6,1.12,-21,34)
push(cue(2,'but'),L(3),loc(20,-24,83),loc(17,-13,68),loc(18,0,0),18)
arc(L(3),cue(3,'and'),S,3.7,5.7,3,2.1,2.87,-24,23)
arc(cue(3,'and'),L(4),loc(36,0),20,14,12,6,2,-46,-16)
push(L(4),cue(4,'look'),S+loc(2,-8,4.4),S+loc(.1,-4.5,2.25),S+loc(0,-.19,1.96))
push(cue(4,'look'),L(5),S+loc(-.53,-4.25,1.92),S+loc(0,-3.68,1.64),S+loc(0,-.2,1.61))
arc(L(5),cue(5,'one'),S,3.86,3.55,1.54,1.7,1.7,-11,9)
arc(cue(5,'one'),L(6),S+loc(36,0),5.6,3.7,2.26,1.53,1.69,24,-8)
arc(L(6),cue(6,'reads'),P,4,2.24,1.7,1.47,1.27,32,-8)
arc(cue(6,'reads'),L(7),P,2.5,1.78,1.57,1.51,1.32,-38,-14)
push(L(7),L(8),D+loc(-1,-6.3,4.3),D+loc(.7,-5.2,3.5),B+loc(0,0,1.36),18)
arc(L(8),cue(8,'trains'),D,3.6,2.15,2,1.46,1.32,21,-7)
fly(ta,tb,[T+loc(7,-12,6),T+loc(1,-21,2.4)],[T+loc(0,4,2.5),T+loc(0,-10,2.5)],lens=20,into='cut',energy=0)
arc(cue(8,'then'),L(9),D,2.25,4.9,1.49,2.12,1.42,-9,15)
arc(L(9),cue(9,'see'),loc(36,0),17,9,10,5,1.4,-38,21)
push(cue(9,'see'),L(10),S+loc(-4,-8,3.2),S+loc(.16,-4.2,2),S+loc(0,-.2,1.83))
arc(L(10),DUR,S,3.79,4.36,1.55,1.87,1.72,6,-12)

# Keep the silhouette stable throughout the orbit. The headset follows the
# outside of a continuous scalp shell, and the bun exits behind the cap.
def fit_hair(person):
    name=person.name
    R=person.R
    obj=bpy.data.objects[name+'_hair']
    mat_h=obj.data.materials[0]
    obj.modifiers.clear()
    obj.scale=(1,1,1)
    verts=[(0,0,1.094*R)]
    faces=[]
    n=96
    for j in range(1,25):
        for i in range(n):
            a=math.tau*i/n
            edge=1.48-.62*max(0,math.cos(a))+.042*math.sin(5*a)+.025*math.sin(9*a)
            t=edge*min(j,23)/23
            r=R*(1.061 if j<24 else .955)
            verts.append((r*math.sin(t)*math.sin(a),-r*.97*math.sin(t)*math.cos(a),r*1.032*math.cos(t)))
        for i in range(n):
            u=1+(j-1)*n+i
            v=1+(j-1)*n+(i+1)%n
            faces.append((0,u,v) if j==1 else (u-n,u,v,v-n))
    mesh=bpy.data.meshes.new(name+'_smoothScalp')
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat_h)
    for poly in mesh.polygons:poly.use_smooth=True
    obj.data=mesh
    for node in mat_h.node_tree.nodes:
        if node.type=='TEX_WAVE':node.inputs['Scale'].default_value=4
    bpy.data.objects[name+'_headmesh'].modifiers['ink'].thickness=.011
    band=bpy.data.objects.get(name+'_headset')
    if band:
        curve=band.data
        curve.splines.clear()
        sp=curve.splines.new('POLY')
        sp.points.add(64)
        for i,p in enumerate(sp.points):
            a=math.pi*(i/64-.5)
            p.co=(1.121*R*math.sin(a),.025*R,1.16*R*math.cos(a),1)
        curve.bevel_depth=.014
    bun=bpy.data.objects.get(name+'_bun')
    if bun:
        bun.location=(0,1.095*R,.13*R)
        bun.scale=(.93,.93,.93)
for moment in (0,L(8)):
    radio.hand_to(moment,'R',(-.349,-.074,1.317),dur=.07)
for actor in char3d.PEOPLE:fit_hair(actor)
