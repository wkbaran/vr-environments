"""Update just the small-leaf shrub motion on an existing forest-hours map."""
from pathlib import Path
import runpy
import unreal as u
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
assert not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
def script(name):return runpy.run_path(str(root/'Tools'/f'{name}.py'))
code=script('leaf_response')['bend']('Shrub',script('forest_air')['GUST'])
m=u.load_asset('/Game/Amayadori/Materials/M_Shrub')
M=u.MaterialEditingLibrary
node=M.get_material_property_input_node(m,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
assert node and node.get_editor_property('desc')=='Cedar bend'
assert 'float down=' in node.get_editor_property('code')
if node.get_editor_property('code')!=code:
 m.modify()
 node.modify()
 node.set_editor_property('code',code)
 M.recompile_material(m)
 assert u.EditorAssetLibrary.save_loaded_asset(m,False)
u.log('AMAYA verified shrub bend')
