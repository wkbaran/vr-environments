"""Keep the exact near objects from the mixed coastal FBX batches."""
import bpy,bmesh,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert bpy.app.background
for source,target in [('Bracken','PerchFerns'),('WinterGardens','PerchVase')]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(root/f'Art/SM_{source}.fbx'))
 o=bpy.context.selected_objects[0]
 m=bmesh.new();m.from_mesh(o.data)
 bmesh.ops.delete(m,geom=[v for v in m.verts if abs(v.co.x)>4],context='VERTS')
 assert len(m.faces)>12
 print(target,len(m.faces),flush=True)
 m.to_mesh(o.data);m.free();o.name=o.data.name='SM_'+target
 bpy.ops.export_scene.fbx(filepath=str(root/f'Art/SM_{target}.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
sys.argv.append('--coast-only')
exec((root/'Tools/littoral.py').read_text())
