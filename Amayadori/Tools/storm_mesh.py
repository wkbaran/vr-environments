"""Run in background Blender. UV bands encode emitter index, splash and ring corners."""
from pathlib import Path
import bpy, json, math, random
from math import sin,cos,tau
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Storm'
out.mkdir(exist_ok=True,parents=True)
scene=bpy.data.scenes.new('Storm')
materials=dict(PaneRain=(.15,.22,.28),Cascade=(.24,.41,.5),Catchment=(.045,.13,.044),WindowGlass=(.29,.42,.47))
exec((root/'Tools/shapes.py').read_text())
room=(root/'Tools/room.py').read_text()
p=batches['PaneRain']
thickness=json.loads((root/'Planning/layout.json').read_text())['window']['glass_cm']/100
for bottom,top in [(.638,2.282),(2.346,2.562)]:
 box('WindowGlass',.0307-thickness/2,-.325,bottom,thickness,3.952,top-bottom,.001,0,.0007,2)
 p.face(*(p.point((.031,y,z),((y+2.3)/3.95,(2.56-z)/1.92)) for y,z in [(-2.301,top),(1.651,top),(1.651,bottom),(-2.301,bottom)]))
c=batches['Cascade']
U=random.Random(6240).uniform
def card(seed,kind,x,y,z,w,h):
 def pt(i,j):
  pos=(x+i*w,y+j*w,z) if kind==5 else (x,y+i*w,z-j*h)
  return c.point(pos,(seed+.5+i*.25,kind+.5+j*.25))
 c.face(pt(-1,-1),pt(1,-1),pt(1,1),pt(-1,1))
leaf=batches['Catchment']
for i in range(68):
 y=-3.16+i*.082+U(-.023,.023)
 x=1.094+U(-.005,.005)
 hit=i%7==3
 z=(.68+.12*(i%4)) if hit else .139
 card(i,0,x,y,z,.0038,.015)
 for k in range(1,5):card(i,k,x,y,z,.0026,.0034)
 if not hit:card(i,5,x,y,z+.002,.068,.068)
 if hit:
  a=U(-1.18,1.18)
  d=Vector((cos(a),sin(a),0))
  side=Vector((-d.y,d.x,0))
  mid=Vector((x,y,z-.001))
  stem=mid-d*.15+Vector((0,0,.019))
  # A small colony of arching leaves. Do not advance the runoff generator.
  gen=random.Random(55091+i)
  pick=gen.uniform
  Z=Vector((0,0,1))
  foot=Vector((stem.x-.107*d.x,stem.y-.107*d.y,.096))
  def branch(p,q,r):
   elbow=p.lerp(q,.52)+Z*.024
   tube('Catchment',p,elbow,r,r*.76,7)
   tube('Catchment',elbow,q,r*.76,r*.36,6)
  def blade(p,f,L,W,lift,sag,bank,catch=False):
   across=Vector((-f.y,f.x,0))
   tint=gen.randrange(1,15)
   prev=[]
   for j in range(13):
    t=j/12
    arc=sin(math.pi*t)
    axis=p+f*(L*t)+Z*(lift*t-sag*arc)
    if catch:axis=mid+d*((t-.5)*.30)+Z*(.076*(t-.5)**2)
    width=W*(.018+arc**.8)*(1.18-.4*t)
    ids=[]
    for v in (-1,-.36,0,.36,1):
     fold=width*(.28*abs(v)+bank*v+.057*v*v*sin(16*t+v))
     ids.append(leaf.point(axis+across*v*width+Z*fold,(tint+.5+.42*v*arc,t)))
    if prev:
     for k in range(4):leaf.face(prev[k],ids[k],ids[k+1],prev[k+1],smooth=True)
    prev=ids
  branch(foot,stem,.008)
  blade(stem,d,.30,.066,0,0,0,True)
  for j in range(gen.randint(12,17)):
   t=2.39996*j+a+pick(-.23,.23)
   f=Vector((cos(t),sin(t),0))
   h=pick(.24,.47) if j<7 else pick(.52,.92)
   tip=foot+Z*((stem.z-foot.z)*h)+f*pick(.064,.20)
   branch(foot,tip,pick(.0031,.006))
   blade(tip,f,pick(.145,.285),pick(.032,.066),pick(-.115,.034),pick(-.082,-.026),pick(-.48,.48))
stats={}
bpy.context.window.scene=scene
exec(room[room.index('def export('):room.index('plants=[]')])
for k,b in batches.items():
 obj,_=b.object()
 export(obj,k)
(out/'storm.json').write_text(json.dumps(stats,indent=1))
from shutil import copyfile
(root/'Saved/Tailor').mkdir(exist_ok=True)
copyfile(out/'SM_Catchment.fbx',root/'Saved/Tailor/SM_Catchment.fbx')
print(stats)
