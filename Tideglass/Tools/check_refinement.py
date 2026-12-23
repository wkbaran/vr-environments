"""Validate re-imported refined cloth geometry and UVs, not just in-memory sources."""
import bpy,json,math
from mathutils.bvhtree import BVHTree
from pathlib import Path

project=Path(__file__).resolve().parent.parent;source=project/'Tools'/'SourcesV3'
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name):
 before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(source/('SM_Perch'+name+'.fbx')))
 objs=[o for o in bpy.data.objects if o not in before and o.type=='MESH'];assert len(objs)==1,name
 obj=objs[0];obj.data.calc_loop_triangles();return obj
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
meshes={k:load(k) for k in ('Stone','Timber','Linen','Sage','Throw','Rug','Seam','Glow','Metal')}
# Inward-facing chairs, measured at the backmost point of the steel frame.
layout=json.loads((source/'perch_layout.json').read_text())
for x,y,yaw,d,w,_ in layout['seats'][1:]:
 assert yaw==-math.copysign(90,y)
 gap=2.465-abs(y)-.47*d-.024
 assert .03<gap<.10, gap
 print('Back frame to rail centreline (cm)',round(100*gap,2))
cloth=tree(meshes['Throw']);hits={k:len(cloth.overlap(tree(meshes[k]))) for k in ('Linen','Timber')}
assert all(n==0 for n in hits.values()),hits
# Reimported armchair upholstery and the outer metal rim, in deck coordinates.
def world_points(name):
 o=meshes[name]
 return [o.matrix_world@v.co for v in o.data.vertices]
chair=[p for p in world_points('Sage') if p.y<-.85]
rim=[p for p in world_points('Metal') if .37<p.z<.43 and .49<math.hypot(p.x-.79,p.y+1.89)<.56]
assert rim and max(p.x for p in chair if p.y<0)<min(p.x for p in rim)
print('Fire bowl to upholstery horizontal clearance, minimum cm:',100*(min(p.x for p in rim)-max(p.x for p in chair if p.y<0)))
uv_report={}
for k in ('Stone','Timber','Linen','Sage','Throw','Rug','Seam'):
 mesh=meshes[k].data;uv=mesh.uv_layers.active.data
 # The rounded mesh includes many small edges; all real projected triangles
 # should still have nonzero UV area. Count as a diagnostic, fail on broad UV loss.
 zero=0
 for tri in mesh.loop_triangles:
  a,b,c=(uv[i].uv for i in tri.loops);u=b-a;v=c-a
  if abs(u.x*v.y-u.y*v.x)<1e-10:zero+=1
 uv_report[k]={'triangles':len(mesh.loop_triangles),'collapsed_uv_triangles':zero}
 assert zero/max(1,len(mesh.loop_triangles))<.01,(k,zero,len(mesh.loop_triangles))
for f in layout['fixtures']:
 x,y,z=f['location'];assert 60<=z<=165 and 45<=f['lumens']<=1500,f
# The FBXs are mirrored on Y in Blender. Test startup and the seat contact
# height of the unscaled 32 cm collision box, with 0.1 mm contact tolerance.
from mathutils import Matrix
bolster=load('Bolster')
shells={key:tree(meshes[key]) for key in ['Timber','Metal','Sage','Linen','Throw','Seam']}
assert abs(bolster.dimensions.z-.32)<.0001
for state,height in [('startup',.6965),('contact',.6951)]:
 others=[]
 for i,(x,y,z,yaw) in enumerate(layout['pillows']):
  assert abs(z-69.65)<.001
  mat=Matrix.Translation((x/100,-y/100,height))@Matrix.Rotation(math.radians(-yaw),4,'Z')@bolster.matrix_world
  shape=BVHTree.FromPolygons([mat@v.co for v in bolster.data.vertices],[tuple(p.vertices) for p in bolster.data.polygons])
  for key,mesh in shells.items():assert not shape.overlap(mesh),(state,i,key)
  for mesh in others:assert not shape.overlap(mesh),(state,i,'other pillow')
  others.append(shape)
 print(state,'all four lumbar pillows clear')
result={'blanket_intersections':hits,'uvs':uv_report,'fixtures':layout['fixtures']}
out=project/'Saved'/'GeometryChecksV3'/'refinement.json';out.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
