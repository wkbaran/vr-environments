"""Blender 5.3, background only. Attach scan faces and hanging gardens to V3 in metres."""
import bpy,random,sys,math,json
from math import sin,cos,tau
from mathutils import Vector as V,Euler
from mathutils.bvhtree import BVHTree
from pathlib import Path
assert bpy.app.background
root=Path(__file__).resolve().parents[1]
art=root/'Art'
bpy.ops.wm.read_factory_settings(use_empty=True)
for module in ['island','stone_forms']:
 exec((root/'Tools'/(module+'.py')).read_text())
bpy.ops.import_scene.fbx(filepath=str(art/'SM_HeadlandHQ.fbx'))
o=bpy.context.selected_objects[0]
for v in o.data.vertices:
 if (v.co.x-82)**2+(v.co.y+141)**2<729:v.co=deform(v.co)
o.data.update()
bpy.context.view_layer.update()
terrain=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
scans=[a for a in stone_templates() if a]
g=random.Random(65177);U=g.uniform
def vector(x,y,z):return V((x,-y,z))
class Batch:
 def __init__(self,name):self.v=[];self.uv=[];self.f=[];self.name=name
 def add(self,p,u,v):
  self.v.append(tuple(p));self.uv.append((u,1-v));return len(self.v)-1
 def save(self):
  me=bpy.data.meshes.new(self.name);me.from_pydata(self.v,[],self.f);me.update()
  assert not me.validate()
  layer=me.uv_layers.new(name='Surface')
  for loop in me.loops:layer.data[loop.index].uv=self.uv[loop.vertex_index]
  if hasattr(self,'light'):
   exposure=me.uv_layers.new(name='Exposure')
   for loop in me.loops:
    sky,sun=self.light[loop.vertex_index]
    exposure.data[loop.index].uv=(sky,1.-sun)
   me.uv_layers.active_index=0
  for poly in me.polygons:poly.use_smooth=True
  obj=bpy.data.objects.new(self.name,me);bpy.context.collection.objects.link(obj)
  bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
  bpy.ops.export_scene.fbx(filepath=str(art/(self.name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
  print(self.name,len(self.v),len(self.f),flush=True)
rocks=Batch('SM_Littoral');garden=Batch('SM_WindGarden');metal=Batch('SM_Eaves')
def stone(pos,sz,flat,tilt,angle):
 vertices,faces=g.choice(scans)[2 if pos.length<30 and sz>1.4 else 1 if sz>1.6 or pos.length<35 else 0]
 rot=Euler((U(-.22,.22),tilt,angle)).to_matrix()
 pts=[v for v,uv in vertices]
 lo=V(tuple(map(min,zip(*pts))));hi=V(tuple(map(max,zip(*pts))))
 size=hi-lo;mid=(hi+lo)*.5;base=len(rocks.v)
 w=U(.42,.82)
 for v,uv in vertices:
  x,y,z=v-mid
  a=pos+rot@V((sz*x/size.x,sz*w*y/size.y,sz*flat*z/size.z))
  rocks.add(a,uv[0],1-uv[1])
 for f in faces:rocks.f.append(tuple(base+i for i in f))
def blade(p,t,l,w,h,shade):
 d=V((cos(t),sin(t),0));b=V((-sin(t),cos(t),0))
 rib=U(.14,.4)*w;curl=U(.15,.55)*l
 prev=None
 for q,r in [(0,.09),(.36,.91),(.68,1.),(1,.028)]:
  center=p+q*l*d+V((0,0,q*h+4*q*(1-q)*curl))
  ids=[garden.add(center+side*r*w*b+V((0,0,abs(side)*rib*r)),side*.5+.5,q+shade) for side in [-1,0,1]]
  if prev:
   for j in range(2):garden.f.append((prev[j],ids[j],ids[j+1],prev[j+1]))
  prev=ids
def tuft(p,s,n):
 t=U(0,tau);shade=g.choice([0,2,4,6])
 for i in range(n):
  l=U(.33,1)*s
  blade(p,t+i*2.4,l,l*U(.085,.235),U(-.26,.97)*s,shade)
def rod(batch,p,q,r,k):
 axis=(q-p).normalized();a=axis.orthogonal().normalized();b=axis.cross(a)
 rings=[]
 for point,uv in [(p,0),(q,1)]:
  ring=[batch.add(point+r*(a*cos(tau*i/6)+b*sin(tau*i/6)),i*.15,k+uv*.75) for i in range(6)]
  if rings:
   for i in range(6):batch.f.append((rings[i-1],rings[i],ring[i],ring[i-1]))
  rings=ring
def trail(p,length,t):
 freq=U(1.4,3.8);seed=U(0,6)
 prev=p
 for j in range(1,int(length/.105)+1):
  h=j*.105;side=.08*sin(h*freq+seed)*min(h,1.)
  a=p+V((.13*cos(t)*min(h*4,1)+side,.13*sin(t)*min(h*4,1)+.043*sin(h*3),-h))
  rod(garden,prev,a,.012,8);prev=a
  if g.random()<.89:
   size=U(.10,.25)*(1.-.54*h/length)
   blade(a,t+(-1)**j*1.31+U(-.55,.55),size,size*.45,-size*U(.5,1.2),g.choice([0,2,4]))
homes=[(17,-12.3,-1.9,5.4,4.6),(17.8,-13.2,1.96,5.5,4.55),(11,-16,6.6,4.2,3.8),(28,-12.6,6,6.6,5.4),(33,-14.2,10.1,5,4),(38,-5.7,-4.3,5,4.4),(47,-4.8,-1,5,4),(53,-1,-5,4,4),(59,-7,5,5,4),(70,2,-3,4,4),(80,3,-6,4,4)]
def clearance(p):
 return all(abs(p.x-x)>a+1.25 or abs(p.y+y)>b+1.25 or p.z>z+4.9 or p.z<z-1.45 for x,y,z,a,b in homes)
def hit(p,d):
 a,n,idx,dist=terrain.ray_cast(p,d,240)
 if a is None or a.x<3.9 or a.x>185. or a.z<-8.16 or a.z>48 or not clearance(a):return
 if n.dot(d)>0:n.negate()
 s=min(U(.72,3.8)*(1+min(.86,a.length/120)),(a.z+8.6)*.87)
 if a.z>1 and a.x>84:s*=1.54
 if a.y<-80:s*=.89
 stone(a-n*s*.136,s,U(.33,.58),U(-.2,.14)-.16,U(-.28,.24)-.08)
 if a.z>-7.7 and a.y>-80 and a.x<95 and a.z<27 and -a.y<.17*a.x-2.:
  tuft(a+n*.065,min(1.48,.57*s),g.randint(10,17))
  if g.random()<.23:trail(a+n*.22,min(U(1.1,3.7),a.z+9),-1.9)
if '--slope' in sys.argv:
 exec((root/'Tools/slope.py').read_text())
 raise SystemExit(0)
for _ in range(865):
 x=U(4.8,83)
 hit(vector(x,3+max(0,x-28)*.23,U(-8,23)),V((0,1,0)))
for _ in range(145):hit(vector(U(76,171),64,U(-7,36)),V((0,1,0)))
for _ in range(125):hit(vector(U(109,170),U(4,38),U(-6,29)),V((1,0,0)))
for x,y,r in [(10,6,1.5),(25,1,3.7),(43,16,4.3),(70,11,4.6),(96,31,5.6),(39,128,17)]:
 for _ in range(22 if r<10 else 93):
  t=U(0,tau);d=r*U(.12,1.09)
  hit(vector(x+cos(t)*d,y+sin(t)*d,24),V((0,0,-1)))
def curve(x,y,z,a,b,t):
 return vector(x+a*math.copysign(abs(cos(t))**.56,cos(t)),y+b*math.copysign(abs(sin(t))**.56,sin(t)),z)
coast_only='--coast-only' in sys.argv
for i,(x,y,z,a,b) in enumerate([] if coast_only else homes):
 for j in range(5):
  t=U(.42,3.16)
  for k in range(g.randint(4,10)):
   ang=t+U(-.18,.18)
   p=curve(x,y,z+3.77,a-.31,b-.31,ang)
   tuft(p,U(.36,.98),10)
   if k<3:trail(curve(x,y,z+3.76,a-.01,b-.01,ang),U(.64,2.18),-ang)
 # Exposed service rails recessed under the plinth, small groups of warm lenses.
 for j in range(34):
  t=.25+j*.089
  def pt(dt,h,offset):return curve(x,y,z+h,a-offset,b-offset,t+dt)
  rod(metal,pt(0,-.086,.48),pt(.089,-.086,.48),.082,0)
  if (i+j)%6==0:
   rod(metal,pt(.01,-.107,.41),pt(.078,-.107,.41),.045,2)
  if j%4==0:
   rod(metal,pt(0,-.12,.51),pt(0,-.72,1.38),.075,0)
# Wind-sheared groundcover tracks the creases of each terrace. Low rosettes only on sea stacks.
for i in range(460):
 x=U(6,67);y=-5+.173*x+1.6*sin(.19*x)-5.3*math.exp(-((x-25)/16)**2)
 p,n,idx,d=terrain.ray_cast(vector(x,y+6,U(-7.6,14)),V((0,1,0)),30)
 if p is None or p.x<5 or not clearance(p) or p.y<-5:continue
 if n.y>0:n.negate()
 for j in range(3):
  size=U(.23,.78)
  tuft(p+n*.04+V((U(-.15,.15),0,U(-.16,.16))),size,g.randint(8,12))
 if i%5==0:trail(p+n*.1,U(.5,1.69),-1.53)
if coast_only:
 garden.name='SM_Foreshore'
 garden.save()
 raise SystemExit(0)
for b in [rocks,garden,metal]:b.save()
(art/'batches.json').write_text(json.dumps({b.name:len(b.f) for b in [rocks,garden,metal]},indent=2))
