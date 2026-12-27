"""Rock Moss Set 01. Reuse UVs from the closed scans, reducing each only once per detail level."""
from mathutils import Euler
def stone_templates():
 path=root/'Saved/StoneSource/rock_moss_set_01_4k.blend'
 if not path.is_file():raise RuntimeError('Run Tools/stage_scans.py with the shared asset cache first')
 with bpy.data.libraries.load(str(path),link=False) as (src,dst):
  dst.objects=sorted(n for n in src.objects if n.startswith('rock_moss_set_01_rock'))
 assert len(dst.objects)==6
 templates=[]
 for ob in dst.objects:
  # 02 and 04 retain non-manifold edges after decimation. 02 also
  # produces pinched UVs and invalid Mikk tangents on wet surfaces.
  if ob.name.endswith(('02','04')):
   bpy.data.objects.remove(ob,do_unlink=True)
   templates.append(None)
   continue
  bpy.context.scene.collection.objects.link(ob)
  modifier=ob.modifiers.new('Distance','DECIMATE')
  lod=[]
  for count in [125,330,830]:
   modifier.ratio=min(1.,count/len(ob.data.polygons))
   graph=bpy.context.evaluated_depsgraph_get()
   ev=ob.evaluated_get(graph)
   mesh=ev.to_mesh()
   uv=mesh.uv_layers.active.data
   verts=[];faces=[];lookup={}
   for tri in mesh.loop_triangles:
    face=[]
    for li in tri.loops:
     vi=mesh.loops[li].vertex_index
     key=(vi,*uv[li].uv)
     if key not in lookup:
      lookup[key]=len(verts)
      verts.append((ob.matrix_world.to_3x3()@mesh.vertices[vi].co,tuple(uv[li].uv)))
     face.append(lookup[key])
    faces.append(tuple(face))
   assert len(faces)>65
   lod.append((verts,faces))
   ev.to_mesh_clear()
  templates.append(lod)
  bpy.data.objects.remove(ob,do_unlink=True)
 return templates
