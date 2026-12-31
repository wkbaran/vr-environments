"""Blender background export of only the movable throw."""
import bpy,bmesh
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Exchange'
out.mkdir(exist_ok=True,parents=True)
scene=bpy.data.scenes.new('Linen')
bpy.context.window.scene=scene
materials={'Pillow':(.34,.39,.38)}
stats={}
for src in ('shapes','handcraft','pillow'):
 exec((root/'Tools'/(src+'.py')).read_text(encoding='utf8'),globals())
ob,info=batches['Pillow'].object()
bm=bmesh.new()
bm.from_mesh(ob.data)
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert bm.calc_volume(signed=True)>0
bm.free()
for tri in ob.data.loop_triangles:
 a,b,c=(ob.data.uv_layers.active.data[i].uv for i in tri.loops)
 assert abs((b-a).cross(c-a))>1e-10
export(ob,'Pillow')
print('VERDANT PILLOW',stats)
