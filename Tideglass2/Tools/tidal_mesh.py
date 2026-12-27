"""Sample the deformed headland's two tide contours into the water mesh in Blender."""
from pathlib import Path
import bpy,math,runpy
from mathutils import Vector as V
from mathutils.kdtree import KDTree
assert bpy.app.background
root=Path(__file__).resolve().parents[1];art=root/'Art'
bpy.ops.wm.read_factory_settings(use_empty=True)
deform=runpy.run_path(str(root/'Tools/island.py'))['deform']
bpy.ops.import_scene.fbx(filepath=str(art/'SM_HeadlandHQ.fbx'))
obj=bpy.context.selected_objects[0];m=obj.data
for v in m.vertices:
 if (v.co.x-82)**2+(v.co.y+141)**2<729:v.co=deform(v.co)
for name in ['SM_Banks','SM_Talus']:
 bpy.ops.import_scene.fbx(filepath=str(art/(name+'.fbx')))
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active=obj
bpy.ops.object.join()
m=obj.data
xyz=[v.co.copy() for v in m.vertices]
m.calc_loop_triangles()
def trace(z):
 points=[]
 for tri in m.loop_triangles:
  a,b,c=[xyz[i] for i in tri.vertices]
  if min(a.z,b.z,c.z)>z or max(a.z,b.z,c.z)<=z:continue
  cross=[i.lerp(j,(z-i.z)/(j.z-i.z)) for i,j in [(a,b),(b,c),(c,a)] if (i.z<=z)!=(j.z<=z)]
  if len(cross)!=2:continue
  u,v=cross;u.z=v.z=0
  n=max(1,math.ceil((v-u).length/.07))
  points.extend(u.lerp(v,i/n) for i in range(n))
 print('contour',z,len(points),flush=True)
 assert len(points)>500
 tree=KDTree(len(points))
 for i,v in enumerate(points):tree.insert(v,i)
 tree.balance()
 return tree
low,high=trace(-11.38),trace(-10.28)
# Dense centre, smoothly expanding to the horizon. Distances stay in metres.
def axis(n,shift):
 return [shift+math.sinh(4.13*i/n)*16.45 for i in range(-n,n+1)]
v=[];f=[];uv=[]
ax,ay=axis(361,18),axis(289,8)
# Resolve the narrow front of a pitching lip on the viewed shelf. Split
# only the coarser spans. Keep the original horizon and deck-side spacing.
def refine(values,lo,hi,step):
 out=[]
 for a,b in zip(values,values[1:]):
  count=math.ceil((b-a)/step) if lo<a<hi else 1
  out.extend(a+(b-a)*i/count for i in range(count))
 return out+[values[-1]]
ax=refine(ax,36.,108.,.56)
ay=refine(ay,-14.,68.,.265)
print('Shelf grid',len(ax),len(ay),flush=True)
for i,x in enumerate(ax):
 for j,y in enumerate(ay):
  pos=(x,-y,0)
  a,b=[min(60,t.find(pos)[2]) for t in (low,high)]
  uv.append((a,1.-b))
  k=len(v);v.append((x,-y,-11))
  if i and j:f.append((k,k-1,k-1-len(ay),k-len(ay)))
me=bpy.data.meshes.new('SM_TidalShelf');me.from_pydata(v,[],f);me.update()
layer=me.uv_layers.new(name='LowHighMetres')
for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str(art/'SM_TidalShelf.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
print('Water',len(v),len(f),flush=True)
