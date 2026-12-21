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
def push(a,b,p,q,target,lens=21):
    fly(a,b,[p,q],target,lens=lens,into='cut',energy=0)
def arc(a,b,p,r,R,z,Z,look,aa=-25,bb=19):
    orbit(a,b,p,r,aa,bb,h0=z,h1=Z,look_z=look,lens=21,r1=R,into='cut')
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
A=loc(0,0)
gold=M('#ffb31f')
sun(loc(0,0,25),energy=2.65,rot=(-38,-20,26))
light('AREA',loc(0,-9,13),1650,size=16,rot=(38,0,0))
def host(p,name,col):
 h=Person(name,at=p,yaw=5,outfit=col,hair_style='bun',hat='cap',hat_color='#14365b',tag_text=name.upper(),seed=46)
 h.liven(0,DUR,every=1.9,seed=4,poses=('point','hips','chin','shrug','rest'),faces=('neutral','worried','determined'))
 fit_hair(h)
 return h
def sign(p,lines,w=2,h=1,bg='#102244',fg='#ffcf48'):
 return board(p,w,h,lines,bg=bg,fg=fg,name='panel'+str(p))
def woods(y):
 for j in range(-16,17):
    tree(loc(j*4,y+math.sin(j)*2),h=5+j%5,seed=j,col=['#447434','#245143','#769c35'][j%3])
def view(i,p,r,R,z,Z,t,a=-25,b=19):
 arc(L(i),L(i+1) if i+1<len(TM['lines']) else DUR,p,r,R,z,Z,t,a,b)
ground(A,m=M('#687785'));road(A,length=130)
woods(30)
woods(45);woods(57);woods(70)
warehouse(loc(6,18),w=50,d=15,h=7,doors=5,sign='CENTRAL    CALIFORNIA')
semi(loc(-2,-1.8,.05),cab='#ee4526',name='LuisRig',logo='PACIFIC')
blue=semi(loc(-25,-1.8,.05),cab='#0767b5',name='Liner',logo='COAST')['root']
for t,x in [(0,-25),(L(6),-25),(L(7),-22),(L(7)+.6,-22),(L(8),-20),(L(9),-20)]:key(blue,t,loc=loc(x,-1.8,.05))
for j in range(19):cone(loc(4-j*2,-4.5))
P=loc(1,-4)
u=host(P,'Luis','#ed5620');u.say(L(5),L(6)-.3);u.pose(L(5),'shrug')
G=loc(7,-2)
parts=[]
for j in range(-9,10):parts.append(block(G+loc(0,j*.32),(.07,.065,2.9),navy))
for z in [.3,2.6]:parts.append(block(G+loc(0,0,z),(.09,6,.12),steel))
gate=group('Gate',parts,at=G)
key(gate,L(6),loc=G);key(gate,L(7),loc=G+loc(0,6.5))
B=loc(7,-5)
block(B,(.38,.38,3),gold)
sign(B+loc(0,-.21,1.9),['OPEN','6:00 AM'],1.45,.85)
lock=B+loc(0,-.35,1.16)
block(lock,(.42,.16,.31),gold)
tube([lock+loc(.14*math.cos(j*math.pi/24),0,.3+.2*math.sin(j*math.pi/24)) for j in range(25)],.033,steel)
block(lock+loc(0,-.085,.1),(.045,.02,.12),navy)
for i in range(2):
 Q=loc(-6-i*21,-4.3)
 block(Q,(.15,.15,1.4),steel)
 sign(Q+loc(0,0,1.3),[['05:50','GATE  1'],['06:03','CHECK IN']][i],2,1)
C=loc(-6,-4.3)
H=loc(24,-2)
warehouse(H+loc(0,6),w=12,d=6,h=4,doors=1,sign='SECURITY')
g=host(H,'Jo','#f59311');g.pose(L(7),'wave')
for i in range(3):row_house(loc(50+i*8,6),seed=i)
sign(loc(49,-.2,1.1),['SCHOOL'],2.4,.8,'#ffbc10','#161832')
block(loc(49,0),(.14,.14,1.2),steel)
view(0,P,4,2.6,1.2,1.65,1.3,38,0)
view(1,loc(-14,0),28,19,16,8,1,66,45)
arc(L(2),cue(2,'gate'),C,4.1,3.1,1.5,2.2,1.85)
arc(cue(2,'gate'),L(3),B,4,2.8,1.6,2.7,2.25,23,-8)
view(3,P,7,2.5,3.2,1.5,1.18,-42,-6)
view(4,loc(-2,0),15,10,2,5,1.65,32,5)
view(5,P,2.5,3.3,1.5,1.3,1.26,19,-24)
view(6,G,12,8,6,3,1.45,-48,-72)
push(L(7),L(8),loc(-15,-10,1),loc(-11,-9,4),[loc(-22,-2,2),loc(-17,-2,1.9)])
view(8,H,3,4.6,1.6,1.3,1.15)
push(L(9),cue(9,'restricted'),loc(8,-24,31),loc(32,-18,38),[loc(7,0),loc(39,0)])
arc(cue(9,'restricted'),L(10),loc(50,0),11,6,5,2,2)
view(10,P,3,5.6,1.5,1.1,1.2,0,30)
view(11,lock,1.6,.91,.6,.19,.22,22,-6)
