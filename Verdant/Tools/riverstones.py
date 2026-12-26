"""Rock Moss Set 01. Reuse UVs from the closed scans, reducing each only once per detail level."""
from mathutils import Euler
def stone_templates():
 path=root/'Saved/StoneSource/rock_moss_set_01_4k.blend'
 if not path.is_file():raise RuntimeError('Run Tools/stage_finishes.py with the shared asset cache first')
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
  for count in [84,246,738]:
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
stone_sets=stone_templates()
def stone_lod(g,level,position):
 # Preserve the six-way seeded draw and every subsequent orientation.
 lod=g.choice(stone_sets)
 if lod is None:
  lod=stone_sets[(0,2,4,5)[int(abs(position)*137)%4]]
 return lod[level]
stone_rng=random.Random(20375)
def boulder(x,y,top,dx,dy,dz,tilt=.25):
 # Fit the oriented scan to a buried envelope. The Z argument is the exposed summit.
 g=stone_rng
 level=2 if 49<y<60 and -38<top<15 and dx>1.24 else (1 if dx>.79 and top>-55 else 0)
 vertices,faces=stone_lod(g,level,x+y+top)
 rot=Euler((g.uniform(-tilt,tilt),g.uniform(-tilt,tilt),g.uniform(0,tau))).to_matrix()
 pts=[rot@v for v,_ in vertices]
 minimum=Vector(tuple(min(a) for a in zip(*pts)))
 maximum=Vector(tuple(max(a) for a in zip(*pts)))
 extent=maximum-minimum
 center=(minimum+maximum)*.5
 b=batches['CascadeRock']
 start=len(b.v)
 for point,(_,uv) in zip(pts,vertices):
  d=point-center
  # Batch converts UE metres to Blender by reversing Y and winding.
  b.point((x+dx*d.x/extent.x,y-dy*d.y/extent.y,top+dz*(d.z/extent.z-.5)),(uv[0],1-uv[1]))
 for i,j,k in faces:b.face(start+k,start+j,start+i,smooth=True)
