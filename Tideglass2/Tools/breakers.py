"""Bake the new contact fans and draining ledges into the existing spray batch."""
import bpy, random, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
assert bpy.app.background
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(path):
 bpy.ops.import_scene.fbx(filepath=str(path))
 ob,=bpy.context.selected_objects
 return ob
ob=load(root/'Tools/Original/SM_SpindriftHQ.fbx')
me=ob.data
me.calc_loop_triangles()
print('Original sheets',len(me.loop_triangles),ob.matrix_world,flush=True)
assert len(me.loop_triangles)==79712
bpy.ops.object.select_all(action='DESELECT')
for name in ['Banks','Talus']:
 obj=load(root/'Art'/('SM_'+name+'.fbx'))
 if name=='Banks':first=obj
first.select_set(True)
bpy.context.view_layer.objects.active=first
bpy.ops.object.join()
tree=BVHTree.FromObject(first,bpy.context.evaluated_depsgraph_get())
def at(q,z):return V((q.x,-q.y,z-11))
def hit(q,d,z,span):
 p=tree.ray_cast(at(q+d*span,z),V((-d.x,d.y,0.)),span*2)[0]
 return V((p.x,-p.y)) if p is not None else None
# Test the waveward arc and both shoulders. Keep only coherent, exposed
# strips with an unbroken path to sea level. Sort by head-on incidence.
groups=[(91,44.8,6.4),(89,47.6,3.8),(137,54.4,6.7),(134,58,3.8),(148,57.2,4.7),
 (58,27,5.8),(69,34.4,5.),(82,33,5.),(61,35,4.),(87,44,4.),(117,49,4.)]
for x,y,az,sizes in [(54,13.2,.94,[5.7,4.3,2.45]),(65,15.2,.99,[6.4,5.3,3.5,2.6]),
                      (78,19.,.86,[7.2,5.,3.7,3.1]),(90,26.7,.41,[6.8,4.2,2.7])]:
 for size in sizes:
  groups.append((x,y,size*.74))
  x+=math.cos(az)*size*.79;y+=math.sin(az)*size*.79
U=random.Random(48113).uniform
outlets=[]
for x,y,r in groups:
 picks=[]
 for j in range(32):
  angle=.12+j*.101
  d=V((math.cos(angle),math.sin(angle)))
  s=V((-d.y,d.x))
  center=V((x,y))
  q=hit(center,d,.12,r+2.5)
  if q is None or (q-center).length>r+1.5:continue
  if tree.ray_cast(at(q+d*.08,.14),V((d.x,-d.y,.045)),2.5)[0] is not None:continue
  for height in (1.94,1.46,1.05,.73,.47):
   path=[hit(q,d,.12+(height-.12)*i/9,2.35) for i in range(10)]
   if any(v is None for v in path):continue
   if max((a-b).length for a,b in zip(path,path[1:]))>.59:continue
   if (path[-1]-q).dot(d)>.5:continue
   sides=[hit(q+s*dx,d,height,2.35) for dx in (-.32,.32)]
   if not all(v is not None and (v-path[-1]).length<.75 for v in sides):continue
   score=height+.65*d.y-.26*d.x+U(-.28,.28)
   picks.append((score,q,d,height))
   break
 count=0
 for score,q,d,height in sorted(picks,key=lambda a:-a[0]):
  if any((q-p).length<1.76 for p,_,_ in outlets):continue
  outlets.append((q,d,height));count+=1
  if count>=(6 if r>5 else 3):break
print('Outlets',len(outlets),flush=True)
assert len(outlets)>=20
v=[];f=[];uv=[];anchors=[];exits=[]
def grid(nx,ny,part,fn):
 for j in range(ny+1):
  for i in range(nx+1):
   u,t=i/nx,j/ny
   pos,z=fn(u,t)
   k=len(v);v.append(at(pos,z))
   uv.append((24+index+.75*u,1-part-.75*t))
   anchors.append((q.x,1-q.y));exits.append((d.x*height,1-d.y*height))
   if i and j:f.append((k-nx-2,k-nx-1,k,k-1))
for index,(q,d,height) in enumerate(outlets):
 s=V((-d.y,d.x))
 width=U(1.05,2.56)*(.58+.32*height)
 def fan(u,t):
  base=q+s*(u-.5)*width
  a=hit(base,d,.12,.86)
  return (a if a is not None else base)+d*(.055+t*.16),-.29+.61*t
 grid(17,9,0,fan)
 # Trace each rivulet down the surface. Where the wall recedes the
 # stream leaves it tangentially, then splinters as it falls.
 def spill(u,t):
  z=height-(height+1.1)*t*t
  origin=q+s*(u-.5)*min(width*.61,1.09)
  top=hit(origin,d,height,2.35) or hit(q,d,height,2.35)+origin-q
  pt=top+d*(.034+.48*t+.19*t*t)
  wall=hit(origin,d,z,2.35)
  if wall is not None:pt+=d*max(0.,(wall-pt).dot(d)+.032)
  return pt,z
 grid(10,15,1,spill)
 # Crossed spray volumes and ballistic beads, all in world space.
 for layer in range(2):
  grid(5,6,2+layer,lambda u,t:(q+(s if not layer else V((.78,.625)))*(u-.5)*width*1.94+d*(.19+layer*.29),.04+2.93*t))
 for j in range(14):
  seed=U(-.5,.5)
  a=q+s*seed*width+d*.09
  r=U(.012,.043)
  grid(1,1,4+j,lambda u,t:(a+s*r*(u-.5)*2,.16+(t-.5)*r*4.3))
for name in ['Contact','Outlet']:me.uv_layers.new(name=name)
me.uv_layers.active_index=0
m=bpy.data.meshes.new('Outer breakers')
m.from_pydata(v,[],f);m.update()
assert not m.validate()
for name,data in zip([a.name for a in me.uv_layers],[uv,anchors,exits]):
 layer=m.uv_layers.new(name=name)
 for l in m.loops:layer.data[l.index].uv=data[l.vertex_index]
m.uv_layers.active_index=0
o=bpy.data.objects.new(m.name,m);bpy.context.collection.objects.link(o)
bpy.ops.object.select_all(action='DESELECT')
o.select_set(True);ob.select_set(True)
bpy.context.view_layer.objects.active=ob
bpy.ops.object.join()
assert len(ob.data.uv_layers)==3
bpy.ops.export_scene.fbx(filepath=str(root/'Art/SM_SpindriftHQ.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
print('Contact mesh',len(v),len(f),flush=True)
print('Contact coordinates',[(round(q.x,2),round(q.y,2),h) for q,d,h in outlets])
