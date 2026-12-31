"""Blender 5.3. Export only the two throws and the retained seat/book stitching."""
import bpy,bmesh,random,math,runpy
from math import pi,tau,sin,cos
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Exchange'
scene=bpy.data.scenes.new('Blankets')
bpy.context.window.scene=scene
materials=runpy.run_path(str(root/'Tools/layout.py'))
solids=materials['solids']
materials={k:(.3,.25,.19) for k in ('Linen','Twill','Thread','Throw','Pages','Hide','Seal','Metal','Timber','Stone','Brass','Creeper')}
def source(file):exec((root/'Tools'/file).read_text(encoding='utf8'),globals())
for name in ('shapes','handcraft','upholstery'):source(name+'.py')
for x,y,z,w,d,h in solids[:3]:
 upholstery(x/100,y/100,w/100,d/100,h/100)
source('details.py')
stats={}
for key in ('Throw','Thread'):
 ob,info=batches[key].object()
 if key=='Throw':
  mesh=bmesh.new()
  mesh.from_mesh(ob.data)
  assert all(e.is_manifold and e.is_contiguous for e in mesh.edges)
  print('CLOSED volume',mesh.calc_volume(signed=True))
  mesh.free()
  bad=0
  for tri in ob.data.loop_triangles:
   a,b,c=[ob.data.uv_layers.active.data[i].uv for i in tri.loops]
   bad+=abs((b-a).cross(c-a))<1.e-10
  assert not bad,bad
 export(ob,key)
print('VERDANT DRAPE',stats)
