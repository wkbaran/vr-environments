"""Blender regression checks for the distant shoreline and both low homes."""
import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree

assert bpy.app.background
art=Path(__file__).resolve().parents[1]/'Art'
sites=json.loads((art/'villa_layout.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[f.vertices[:] for f in o.data.polygons])
def mesh(name):
 bpy.ops.import_scene.fbx(filepath=str(art/('SM_'+name+'.fbx')))
 o,=bpy.context.selected_objects
 return o
bank=tree(mesh('Banks'))
with bpy.data.libraries.load(str(art/'Villas.blend')) as (src,dst):
 dst.objects=[label for label in src.objects if label in ('03 | Cove','04 | Last light')]
assert len(dst.objects)==2
for home in dst.objects:
 matches=bank.overlap(tree(home))
 print(home.name,'bank intersections',len(matches),flush=True)
 assert matches,home.name
# Each new group must break the surface and the mesh must have two usable distances.
for x,y in [(91,44.8),(137,54.4),(65,15.2),(78,19.)]:
 hit=bank.ray_cast((x,-y,12.),(0,0,-1))[0]
 assert hit and hit.z>-10.28,(x,y,hit)
water=mesh('TidalShelf').data
assert len(water.uv_layers)==1
uv=water.uv_layers[0].data
for x,y in [(91,44.8),(78,19.)]:
 values=[uv[l.index].uv for l in water.loops if abs(water.vertices[l.vertex_index].co.x-x)<8 and abs(water.vertices[l.vertex_index].co.y+y)<6]
 assert min(a for a,b in values)<.14 and min(1-b for a,b in values)<.14
 assert max(abs(a+b-1) for a,b in values)>.42
# The combined spray batch is also the runtime sea-spray switch. Check
# the original batch, all new anchors, and the emitted UVs after FBX export.
jets=mesh('SpindriftHQ').data
assert len(jets.uv_layers)==3
jets.calc_loop_triangles()
parts,anchors={},{}
from math import floor,hypot
for a,b,c in zip(*(layer.data for layer in jets.uv_layers)):
 site,part=floor(a.uv.x),floor(1.-a.uv.y+.00001)
 if site<24:continue
 parts.setdefault(site,set()).add(part)
 anchor=(round(b.uv.x,3),round(1.-b.uv.y,3),round(hypot(c.uv.x,1.-c.uv.y),3))
 assert anchors.setdefault(site,anchor)==anchor
assert len(anchors)>=20 and all(p==set(range(18)) for p in parts.values())
assert len(jets.loop_triangles)==79712+754*len(anchors)
assert all(48<x<160 and 5<y<70 and .46<h<2. for x,y,h in anchors.values())
for x,y in [(91,44.8),(137,54.4),(65,15.2),(78,19.)]:
 assert any(hypot(a-x,b-y)<10. for a,b,_ in anchors.values()),(x,y)
print(len(anchors),'spray and runoff anchors with complete UV data',flush=True)
bpy.ops.object.select_all(action='DESELECT')
for key in ('Residences','Buttresses'):
 bpy.ops.import_scene.fbx(filepath=str(art/('SM_'+key+'.fbx')))
 assert len(bpy.context.selected_objects)==len(sites)
 for home in bpy.context.selected_objects:
  m=home.data
  assert len(m.uv_layers)==3
  assert all(len(face.vertices)==3 for face in m.polygons),home.name
  m.calc_tangents(uvmap=m.uv_layers[0].name)
  bad=[loop.index for loop in m.loops if loop.tangent.length<.9 or loop.normal.length<.9]
  assert not bad,(home.name,len(bad),[str(m.vertices[m.loops[i].vertex_index].co) for i in bad[:5]])
  bends=m.uv_layers[1].data
  assert any(v.uv.x>1. for v in bends),home.name
  # Never move the architecture. Finish 2 includes garden trunks and metal trim.
  assert all(0.<=v.uv.x<=25. and (v.uv.x==0. or round(u.uv.x) in (2,8))
             for u,v in zip(m.uv_layers[0].data,bends)),home.name
 bpy.ops.object.select_all(action='DESELECT')
print('Residential tangent frames, planted bases, rock contacts and both contours verified.')
