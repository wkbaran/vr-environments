"""Bake rib coordinates and attach one small drop to each exposed broad tip."""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import bpy, bmesh, random, json
from math import sin, cos
root=Path(__file__).resolve().parents[1]
saved=root/'Saved'
out=saved/'LeafWater'/'Meshes'
out.mkdir(parents=True,exist_ok=True)
def load(file):
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.import_scene.fbx(filepath=str(file),use_anim=False)
 obj,=bpy.context.selected_objects
 assert obj.matrix_world.translation.length<.0001
 return obj
def groups(m):
 links=[[] for v in m.vertices]
 for e in m.edges:
  a,b=e.vertices
  links[a].append(b);links[b].append(a)
 used=set()
 for j in range(len(links)):
  if j in used:continue
  stack=[j];group=[]
  while stack:
   k=stack.pop()
   if k in used:continue
   used.add(k);group.append(k);stack.extend(links[k])
  yield group
def canopy():
 vertices=[];faces=[]
 for key in ('Canopy','Sprays'):
  obj=load(saved/'Tailor'/('SM_'+key+'.fbx'))
  first=len(vertices)
  vertices.extend(obj.matrix_world@v.co for v in obj.data.vertices)
  faces.extend(tuple(first+i for i in f.vertices) for f in obj.data.polygons)
 return BVHTree.FromPolygons(vertices,faces)
tree=canopy()
# Replay the eave layout in Blender space (+Y is left). Verify against the geometry.
s=random.Random(6240)
landings={}
for i in range(68):
 y=-3.16+i*.082+s.uniform(-.023,.023)
 x=1.094+s.uniform(-.005,.005)
 if i%7==3:
  landings[i]=Vector((x,-y,.68+.12*(i%4)-.001))
  s.uniform(-1.18,1.18)
seen=set()
report={}
def drops(obj,points):
 # Encode the undeformed unit normal in a sheared UV chart. UV0.x > 20 marks
 # a drop. All its vertices share the phase, size and emitter of the host tip.
 bm=bmesh.new()
 bm.from_mesh(obj.data)
 layers=[bm.loops.layers.uv[k] for k in bm.loops.layers.uv.keys()]
 inv=obj.matrix_world.inverted()
 for tip,phase,shade,emitter,size in points:
  verts=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1.)['verts']
  for v in verts:
   x,y,z=v.co
   v.co=inv@(tip+v.co*.0016)
   for loop in v.link_loops:
    loop.face.smooth=True
    for layer,(u,t) in zip(layers,[(24.+x+.17*z,-y+.23*z),(phase,1.),(shade,emitter),(z,size)]):
     loop[layer].uv=(u,1.-t)
 bm.to_mesh(obj.data)
 bm.free()
for key in ('FernA','FernB','FernC','FernD','ShrubA','ShrubB','ShrubC','ShrubD','Saplings','Catchment','Underwood'):
 fern=key.startswith('Fern')
 shrub=key.startswith('Shrub')
 obj=load(saved/('Exchange' if fern or shrub else 'Tailor')/('SM_'+key+'.fbx'))
 m=obj.data
 assert len(m.uv_layers)==1
 loc=[obj.matrix_world@v.co for v in m.vertices]
 longitudinal=[0.]*len(loc)
 for loop in m.loops:longitudinal[loop.vertex_index]=1.-m.uv_layers[0].data[loop.index].uv.y
 attrs=[None]*len(loc)
 rng=random.Random('rain-'+key)
 count=covered=0
 islands=list(groups(m))
 points=[]
 if shrub:
  wood=[v for group in islands if len(group)>24 for v in group]
  stems=KDTree(len(wood))
  for v in wood:stems.insert(loc[v],v)
  stems.balance()
 for island in islands:
  if (key=='Catchment' and len(island)!=65) or (shrub and len(island) not in (18,21)):
   for v in island:attrs[v]=(0.,)*6
   continue
  count+=1
  phase=rng.random()
  if fern or shrub:
   # Find each lamina's attachment, then project across its long axis.
   start=min(island,key=(lambda v:stems.find(loc[v])[2]) if shrub else (lambda v:loc[v].length))
   end=max(island,key=lambda v:(loc[v]-loc[start]).length)
   axis=loc[end]-loc[start]
   reach=axis.length
   cross=axis.cross(Vector((0,0,1))).normalized()
   weights={v:(loc[v]-loc[start]).dot(cross) for v in island}
   width=max(.002,max(map(abs,weights.values())))
   for v in island:
    t=max(0.,((loc[v]-loc[start]).length/reach-.12)/.88)
    attrs[v]=(phase,t,1.,0.,weights[v]/width,min(1.25,reach/(.048 if shrub else .37)))
   continue
  tip=loc[max(island,key=lambda v:longitudinal[v])]
  base=loc[min(island,key=lambda v:longitudinal[v])]
  assert .07<(tip-base).length<.65,(key,tip,base)
  center=base.lerp(tip,.68)
  overhead=tree.ray_cast(center,(0,0,1),24)[0]
  shade=.63 if overhead else 1.
  if overhead:covered+=1
  emitter=0
  if key=='Catchment':
   for i,landing in landings.items():
    if min((loc[v]-landing).length for v in island)<.00015:
     assert i not in seen
     seen.add(i);emitter=i
  size=min(1.2,(tip-base).length/.26)
  if key=='Catchment':
   tip=sum((loc[v] for v in island if longitudinal[v]>.999),Vector())/5.
   if tip.z>.255 and all(min(p[j] for p in loc)+.002<tip[j]<max(p[j] for p in loc)-.002 for j in range(3)):
    points.append((tip,phase,shade,emitter,size))
  for v in island:
   t=max(0.,min(1.,longitudinal[v]))
   attrs[v]=(phase,t,shade,emitter,0.,size)
 for j,channel in enumerate(('Blade','Shelter','Rib')):
  layer=m.uv_layers.new(name=channel)
  for loop in m.loops:
   a=attrs[loop.vertex_index]
   layer.data[loop.index].uv=(a[2*j],1.-a[2*j+1])
 if points:
  drops(obj,points)
  print('TIP DROPS',len(points))
  assert len(points)>80
 m.uv_layers.active_index=0
 m.uv_layers[0].active_render=True
 assert bpy.ops.export_scene.fbx(filepath=str(out/('SM_'+key+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')=={'FINISHED'}
 report[key]=dict(blades=count,covered=covered,vertices=len(loc))
 print(key,report[key])
assert seen==set(landings),seen
report['events']=sorted(seen)
print('EAVE MATCH',sorted(seen))
(out/'weights.json').write_text(json.dumps(report,indent=2))
