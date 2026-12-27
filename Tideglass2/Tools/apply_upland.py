"""Targeted upper cliff refresh. The bank and impact meshes retain their existing contacts."""
import runpy
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py')),init_globals={'refresh':globals().get('refresh',())}).items() if not k.startswith('__')})
mat=actors['Headland'].static_mesh_component.get_material(0)
node=M.get_material_property_input_node(mat,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
src=(root/'Tools/Original/HeadlandHQ_WORLD_POSITION_OFFSET.usf').read_text()
code=src.split('float2 coastXY=')[0]+(root/'Tools/CrestOffset.usf').read_text()
if node.get_editor_property('code')!=code:
 mat.modify();node.modify();node.set_editor_property('code',code)
 assert not list(M.recompile_material(mat))
 assert E.save_loaded_asset(mat,False)
asset=fetch('SM_Upland','.fbx')
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
assert sm.get_num_uv_channels(asset,0)>=2
opt=asset.get_editor_property('nanite_settings')
opt.set_editor_property('enabled',False)
asset.set_editor_property('nanite_settings',opt)
assert E.save_loaded_asset(asset,False)
label='Coast | Upland'
a=actors.get(label)
if not a:
 a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(20000,0,-15000))
 a.set_actor_label(label);a.set_folder_path('Tideglass 2/Coast')
c=a.static_mesh_component
a.modify();c.modify()
c.set_static_mesh(asset)
c.set_material(0,actors['Coast | Banks'].static_mesh_component.get_material(0))
c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
assert L.save_current_level()
L.editor_invalidate_viewports()
