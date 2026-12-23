"""Run from Tools > Execute Python Script with the current V3 level saved and Play stopped."""
import unreal as u
from pathlib import Path
import sys,runpy,importlib
home=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert home.name=='Tideglass'
world=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not world.get_game_world(),'Stop Play before updating the map'
assert world.get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_Tideglass_V3'
assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'Save your changes before rebuilding'
assert not any(a.get_path_name().startswith('/Game/TideglassV3/') for a in u.EditorLoadingAndSavingUtils.get_dirty_content_packages()),'Save changed V3 assets first'
tools=home/'Tools'
if str(tools) not in sys.path:sys.path.insert(0,str(tools))
importlib.invalidate_caches()
for name in ('shaders','shorebreak','storm','perch_materials','scene','perch_fingerprint'):
 mod=sys.modules.get(name)
 if mod:
  assert Path(mod.__file__).resolve().parent==tools,name
  importlib.reload(mod)
u.log('TIDEGLASS LIVE BUILD')
runpy.run_path(str(tools/'tideglass_v3.py'))
