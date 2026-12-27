"""Update the live map and retain the original sea parameters and instance."""
import runpy
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py')),init_globals={'refresh':globals().get('refresh',())}).items() if not k.startswith('__')})
surf=runpy.run_path(str(root/'Tools/tides.py'))
graphs=surf['graphs']
for key in ('Littoral','HeadlandHQ'):
 base='/Game/Tideglass2/Shore/' if key=='Littoral' else '/Game/TideglassV3/'
 mat=u.load_asset(base+'M_'+key)
 node=M.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
 code=surf['s']['materials'][key]
 if node.get_editor_property('code')!=code:
  mat.modify();node.modify();node.set_editor_property('code',code)
  assert not list(M.recompile_material(mat))
  assert E.save_loaded_asset(mat,False)
# Pick the paired shader layout and mesh together. Keep old projects rebuildable.
shared=(root/'Art/SM_ShelfShared.fbx').is_file()
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
if shared:
 installed=runpy.run_path(str(root/'Tools/apply_shared.py'),init_globals={'refresh':refresh})
 mesh=installed['pairs']['Sound']
else:
 mesh=fetch('SM_TidalShelf','.fbx')
 opt=mesh.get_editor_property('nanite_settings');opt.set_editor_property('enabled',False);mesh.set_editor_property('nanite_settings',opt)
 build=sm.get_lod_build_settings(mesh,0)
 if build.use_mikk_t_space:
  build.use_mikk_t_space=False
  sm.set_lod_build_settings(mesh,0,build)
 assert E.save_loaded_asset(mesh,False)
jets=fetch('SM_SpindriftHQ','.fbx')
assert sm.get_num_uv_channels(jets,0)==3
opt=jets.get_editor_property('nanite_settings');opt.set_editor_property('enabled',False);jets.set_editor_property('nanite_settings',opt)
build=sm.get_lod_build_settings(jets,0)
build.use_mikk_t_space=False
build.use_full_precision_u_vs=True
sm.set_lod_build_settings(jets,0,build)
assert E.save_loaded_asset(jets,False)
for key,texts in graphs.items():
 mat=u.load_asset('/Game/TideglassV3/M_'+key)
 mat.modify()
 for prop,txt in zip((u.MaterialProperty.MP_EMISSIVE_COLOR,u.MaterialProperty.MP_WORLD_POSITION_OFFSET),texts):
  node=M.get_material_property_input_node(mat,prop)
  assert isinstance(node,u.MaterialExpressionCustom)
  node.modify()
  if key=='SoundHQ' and prop==u.MaterialProperty.MP_EMISSIVE_COLOR:
   runpy.run_path(str(root/'Tools/sky_input.py'))['connect'](u,root,mat,node,'SurfCorners')
  pins=list(node.get_editor_property('inputs'))
  if key=='SoundHQ' and 'UV' not in [str(i.get_editor_property('input_name')) for i in pins]:
   pin=u.CustomInput();pin.set_editor_property('input_name','UV')
   node.set_editor_property('inputs',pins+[pin])
   inp=M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-940,1650 if prop==u.MaterialProperty.MP_EMISSIVE_COLOR else 1990)
   assert M.connect_material_expressions(inp,'',node,'UV')
  if key=='SoundHQ':
   idx=[str(p.get_editor_property('input_name')) for p in node.get_editor_property('inputs')].index('UV')
   coord=M.get_inputs_for_material_expression(mat,node)[idx]
   assert isinstance(coord,u.MaterialExpressionTextureCoordinate)
   coord.modify();coord.set_editor_property('coordinate_index',int(shared))
  if key=='SpindriftHQ':
   existing=[str(i.get_editor_property('input_name')) for i in pins]
   missing=[k for k in ('Contact','Outlet') if k not in existing]
   if missing:
    for k in missing:
     pin=u.CustomInput();pin.set_editor_property('input_name',k);pins.append(pin)
    node.set_editor_property('inputs',pins)
    for k in missing:
     index=1 if k=='Contact' else 2
     coord=M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-1100,1400+index*180+(900 if prop==u.MaterialProperty.MP_WORLD_POSITION_OFFSET else 0))
     coord.set_editor_property('coordinate_index',index)
     assert M.connect_material_expressions(coord,'',node,k)
  if key=='SoundHQ' and prop==u.MaterialProperty.MP_EMISSIVE_COLOR:
   pos=M.get_inputs_for_material_expression(mat,node)[0]
   assert isinstance(pos,u.MaterialExpressionWorldPosition)
   pos.modify();pos.set_editor_property('world_position_shader_offset',u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
  node.set_editor_property('code',txt)
 errors=list(M.recompile_material(mat))
 assert not errors,errors
 assert E.save_loaded_asset(mat,False)
a=actors['Sound'];c=a.static_mesh_component;mi=c.get_material(0)
assert mi.get_name()=='MI_CoastalSwell'
a.modify();c.modify();c.set_static_mesh(mesh);c.set_material(0,mi)
c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
a=actors['Spindrift'];c=a.static_mesh_component
mat=c.get_material(0)
assert a.actor_has_tag('SaltSpray') and mat.get_name()=='M_SpindriftHQ'
a.modify();c.modify();c.set_static_mesh(jets);c.set_material(0,mat)
c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
c.set_editor_property('bounds_scale',1.12)
# Retimed transients with the original noise spectrum, leaving the ambient reef alone.
audio=dst+'/A_Breakers'
if not E.does_asset_exist(audio) or 'Breakers' in globals().get('refresh',()):
 task=u.AssetImportTask();task.filename=str(root/'Art/A_Breakers.wav')
 task.destination_path=dst;task.destination_name='A_Breakers'
 task.automated=True;task.save=True;task.replace_existing=True
 T.import_asset_tasks([task])
wave=u.load_asset(audio)
assert abs(wave.duration-86.8323)<.01
wave.set_editor_property('looping',True)
assert E.save_loaded_asset(wave,False)
sound=actors['Breakers'].audio_component
sound.modify();sound.set_sound(wave)
assert L.save_current_level()
L.editor_invalidate_viewports()
if (root/'Art/Shelf/tiles.json').is_file():
 runpy.run_path(str(root/'Tools/apply_tiles.py'),init_globals={'refresh':refresh})
u.log('TIDAL SHELF INSTALLED')
