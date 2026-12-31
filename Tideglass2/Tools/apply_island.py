from pathlib import Path
import runpy, unreal as u
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not editor.get_game_world()
assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
assert not u.EditorLoadingAndSavingUtils.get_dirty_content_packages()
assert editor.get_editor_world().get_path_name().split('.')[0]=='/Game/Tideglass2/Maps/L_Tideglass2'
m=u.MaterialEditingLibrary
graphs=runpy.run_path(str(root/'Tools/tides.py'))['graphs']
for name,texts in graphs.items():
 mat=u.load_asset('/Game/TideglassV3/M_'+name)
 changes=[]
 for prop,new in zip((u.MaterialProperty.MP_EMISSIVE_COLOR,u.MaterialProperty.MP_WORLD_POSITION_OFFSET),texts):
  node=m.get_material_property_input_node(mat,prop)
  assert isinstance(node,u.MaterialExpressionCustom)
  prior=node.get_editor_property('code')
  pins=[str(v.get_editor_property('input_name')) for v in node.get_editor_property('inputs')]
  if name=='SoundHQ':
   assert 'float shelfStage=' in prior and 'float stackZone=' in new
   if prop==u.MaterialProperty.MP_EMISSIVE_COLOR:
    assert 'islandFoamGain=' in new
   assert m.get_inputs_for_material_expression(mat,node)[pins.index('UV')].get_editor_property('coordinate_index')==1
  else:
   assert 'float siteId=' in prior and 'if(siteId==15.' in new
   assert {'Contact','Outlet','UV'}.issubset(pins)
  if prior!=new:changes.append((node,new))
 if changes:
  mat.modify()
  for node,new in changes:
   node.modify()
   node.set_editor_property('code',new)
  errors=list(m.recompile_material(mat))
  assert not errors,errors
  assert u.EditorAssetLibrary.save_loaded_asset(mat,False)
 u.log('ISLAND FOAM UPDATED '+name+' edits='+str(len(changes)))
rock=u.load_asset('/Game/TideglassV3/M_HeadlandHQ')
node=m.get_material_property_input_node(rock,u.MaterialProperty.MP_EMISSIVE_COLOR)
assert isinstance(node,u.MaterialExpressionCustom)
prior=node.get_editor_property('code')
new=runpy.run_path(str(root/'Tools/island.py'))['shelter_wash'](prior)
if prior!=new:
 rock.modify()
 node.modify()
 node.set_editor_property('code',new)
 errors=list(m.recompile_material(rock))
 assert not errors,errors
 assert u.EditorAssetLibrary.save_loaded_asset(rock,False)
u.log('STACK WATERLINE READY')
