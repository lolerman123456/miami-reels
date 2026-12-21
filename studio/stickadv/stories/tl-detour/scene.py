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
ground(loc(0,0,-5),m=M('#248ba5',rough=.19))
for side in [-1,1]:
 block(loc(96*side,0,-5),(150,220,5),M('#78a455'))
 for j in range(23):
  if -22 < j*5-45 < 6:continue
  tree(loc(side*(24+j%6),j*5-45),h=5+j%5,seed=j+1)
 for i in range(3):
  block(loc(side*(5+7*i),0,-5),(1,8,4.8),steel)
 for i in range(2):block(loc(0,side*5,-.35+i*.96),(43,.21,.29),red)
 for j in range(-14,15):block(loc(j*1.5,side*5,-.35),(.16,.15,1.15),red)
block(loc(0,0,-.45),(43,10,.45),navy)
road(A,length=200)
for j in range(60):
 block(loc((j*17%37)-18,j*7%67-35,-4.997),(1.3,.08,.02),M('#67cfd6'))
S=loc(-22,-4.8)
block(S,(.12,.15,1.2),steel);sign(S+loc(0,0,1.16),['WEIGHT','LIMIT','30 TONS'],1.42,1.83,'#fcf7df','#142234')
root=semi(loc(-37,-1.85,.05),cab='#f3a213',name='hauler',logo='IRON')['root']
for t,x in [(0,-37),(L(4),-30),(L(5),-28),(L(6),5),(L(7),22),(DUR,68)]:key(root,t,loc=loc(x,-1.85,.05))
P=loc(32,-5);host(P,'Ray','#256ab8')
warehouse(loc(43,15),w=30,d=12,h=6,doors=3,sign='RIVER STEEL')
D=loc(50,-20)
block(D+loc(0,0,-.01),(19,12,.78),navy)
for i,v in enumerate(['$150','10,000 LB','7,000 LB','14 x $150','$2,250']):
 block(D+loc(-6+3*i,0,.78),(.13,.14,1.16),steel)
 sign(D+loc(-6+3*i,0,1.93),[v],2.45,1.18,['#194085','#b72f21','#1747a2','#193352','#12613a'][i],'#fffbdc')
for j in range(14):
 o=block(D+loc(.45+j%7*.85,-1.5,.78+.52*(j//7)),(.8,.69,.5),gold)
 key(o,L(9)+j*.13,scale=.001);key(o,L(9)+j*.13+.2,scale=1)
# miniature road diagram
M0=loc(-46,-20)
block(M0,(14,.24,10),M('#689945'))
block(M0+loc(0,-.18,0),(2,.16,10),M('#308ccd'))
for z in [4,7.5]:
 block(M0+loc(0,-.3,z),(10,.07,.25),gold if z==4 else white)
for x in [-4.9,4.9]:block(M0+loc(x,-.31,4),(.24,.07,3.5),white)
sign(M0+loc(0,-.5,5),["+7 MIN"],3.1,1)
for z,col in [(4.1,red),(7.61,navy)]:
 o=block(M0+loc(0,-.6,z),(.77,.28,.49),col)
 for a,b in [(L(3),L(4)),(L(11),DUR)]:
  key(o,a,loc=M0+loc(-4.8,-.6,4.1));key(o,a+(b-a)*.25,loc=M0+loc(-4.8,-.6,z));key(o,a+(b-a)*.77,loc=M0+loc(4.8,-.6,z));key(o,b,loc=M0+loc(4.8,-.6,4.1))
view(0,loc(-33,-2),13,9,4,1.5,1.8,42,22)
view(1,loc(-6,0),36,27,19,8,0,-51,-78)
arc(L(2),cue(2,'road'),loc(-30,-2),9,11,1.3,4,1.7,50,20)
arc(cue(2,'road'),L(4),M0,20,16,6,5,5.5,-16,8)
view(4,S,4.9,3.2,1.5,2.25,2,-27,6)
view(5,loc(-11,0),29,21,15,8,1,55,24)
view(6,P,3,4.5,1.45,1.62,1.2)
view(7,D+loc(-6,0),5,4,2,2.3,2.4)
arc(L(8),cue(8,"that"),D+loc(-3,0),5,4.6,2.5,2.2,2.5,-9,6)
arc(cue(8,"that"),L(9),D,5,4.7,2.1,2.5,2.5,8,-9)
view(9,D+loc(3,0),10,9,4,2.4,1.8,18,-15)
arc(L(10),cue(10,"two"),D+loc(3,0),8,6,3.5,2.5,2.15,6,-10)
arc(cue(10,"two"),L(11),D+loc(6,0),5,4.2,2.1,2.7,2.5,-9,6)
arc(L(11),DUR,M0,19,16,6,5,5.6,12,-5)
