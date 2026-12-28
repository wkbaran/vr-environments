"""Validate the saved aggregate without touching source meshes."""
from pathlib import Path
import bpy,json
from mathutils import Vector
p=Path(__file__).resolve().parent
manifest=json.loads((p/'CollectionSignal.json').read_text())
scene=bpy.context.scene
assert 'Index' in scene.name and len(scene.objects)==len(manifest)==151
assert not bpy.data.libraries
for k,info in manifest.items():
 o=bpy.data.objects['SM_'+k]
 assert o.asset_data and bpy.data.collections['NL_'+k].asset_data and len(o.data.uv_layers)
 assert max(abs(a-b) for a,b in zip(o.dimensions,info['size']))<.0001,k
 assert sum(len(f.vertices)-2 for f in o.data.polygons)==info['tris']
 assert [m.name[3:] for m in o.data.materials]==info['slots'],k

# Test the two former sightlines in asset coordinates before index transforms.
from mathutils.bvhtree import BVHTree
mesh=bpy.data.objects['SM_GalleryLiner'].data
tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[f.vertices[:] for f in mesh.polygons])
for eye in map(Vector,[(-1.427537,-.740759,1.203142),(-2.22,.58,1.29),(-2.9,-.2,1.69)]):
 for z in (.812,1.04,1.285,1.333,1.77,2.327):
  for x in (-1.436,-1.36,-1.3,-1.24,-1.187,-1.1):
   target=Vector((x,-2.033,z))
   hit=tree.ray_cast(eye,(target-eye).normalized())[0]
   if x==-1.1:assert hit is None,hit
   else:assert hit is not None and (hit-target).length<.0001,(eye,target,hit)
print('GalleryLiner passed 90 coverage and 18 window clearance rays')
# Keep the fitted backs outside the usable seat and check both contact lines.
mesh=bpy.data.objects['SM_Down'].data
cloth=[v.co for v in mesh.vertices if v.co.z>.503 and v.co.x>-.41 and v.co.z<1.013]
assert max(v.co.x for v in mesh.vertices)<-.3048
assert all(sum(1 for v in cloth if v.y*sign>0 and v.z<.522)>100 for sign in (-1,1))
rain=bpy.data.objects['SM_CrossRain'].data
assert len(rain.polygons)==6144
uv=rain.uv_layers.active.data
ids=set()
for face in rain.polygons:
 corners=[uv[j].uv for j in face.loop_indices]
 keys={(round(u),round(v)) for u,v in corners}
 assert len(keys)==1 and len(set(map(tuple,corners)))==4
 assert all(abs(abs(c-round(c))-.25)<1.e-5 for pair in corners for c in pair)
 ids.update(keys)
assert len(ids)==6144
print('Drift seat clearance and 6144 independent streak IDs passed')
print('REOPENED',len(manifest),'marked objects plus collections, no external library links')
