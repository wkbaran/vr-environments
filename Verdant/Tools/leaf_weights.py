"""Blender 5.3. Tag the local Poly Haven foliage and match the 42 runoff anchors."""
import bpy,math,random,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
root=Path(__file__).resolve().parents[1]
saved=root/'Saved'
out=saved/'Exchange'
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

placed=json.loads((out/'Fronds.json').read_text())
anchors=json.loads((out/'LeafTips.json').read_text())
plants={}
for key in sorted(set(row[1][3:] for row in placed)):
 fern=key.startswith('Fern')
 shrub=not fern
 obj=load(saved/'LeafSource'/('SM_'+key+'.fbx'))
 m=obj.data
 assert len(m.uv_layers)==1
 loc=[obj.matrix_world@v.co for v in m.vertices]
 attrs=[None]*len(loc)
 rng=random.Random('rain-'+key)
 count=0
 islands=list(groups(m))
 if shrub:
  wood=[v for group in islands if len(group)>24 for v in group]
  stems=KDTree(len(wood))
  for v in wood:stems.insert(loc[v],v)
  stems.balance()
 for island in islands:
  if shrub and len(island) not in (18,21):
   for v in island:attrs[v]=(0.,)*6
   continue
  count+=1
  phase=rng.random()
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
 for j,channel in enumerate(('Blade','Shelter','Rib')):
  layer=m.uv_layers.new(name=channel)
  for loop in m.loops:
   a=attrs[loop.vertex_index]
   layer.data[loop.index].uv=(a[2*j],1.-a[2*j+1])

 plants['SM_'+key]=[(Vector((x,-y,z))*100,a) for (x,y,z),a in zip(loc,attrs)]
 m.uv_layers.active_index=0
 m.uv_layers[0].active_render=True
 assert bpy.ops.export_scene.fbx(filepath=str(out/('SM_'+key+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')=={'FINISHED'}

 print(key,count)
lookup=[]
for label,key,base,yaw,scale in placed:
 rotation=Matrix.Rotation(math.radians(yaw),3,'Z')
 for pt,(phase,t,_,__,side,length) in plants[key]:
  pos=Vector(base)+rotation@(scale*pt)
  if length>0:lookup.append((pos,(phase,t,side,-length if key.startswith("SM_Fern") else length,round(base[0]),round(base[1]))))
tree=KDTree(len(lookup))
for i,(pt,_) in enumerate(lookup):tree.insert(pt,i)
tree.balance()
records=[]
for x,y,z,travel in anchors:
 p,i,d=tree.find((x,y,z))
 # The earlier sampler could pick a woody stem. Re-evaluate the drop
 # distance below the newly matched vertex when shifting to its nearest blade.
 if d>.02:
  below=[q.z for q,_,__ in tree.find_range(p,48) if q.z<p.z-2 and (p.x-q.x)**2+(p.y-q.y)**2<2.25]
  travel=min(38.,p.z-max(below)) if below else min(travel,p.z-32.)
 records.append([*p,travel,*lookup[i][1]])
print('MATCH',len(records),max(math.dist(a[:3],b[:3]) for a,b in zip(anchors,records)))
(out/'TipWeights.json').write_text(json.dumps(records))
