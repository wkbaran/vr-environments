# Commandlet for the backed-up HighBay floor, TraceBench faceplate and note board.
from pathlib import Path
import unreal as u,runpy
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
assets=globals().get('refit_assets',['HighBay','TraceBench','DispatchSlips'])
base='/Game/Undercroft/Meshes/SM_'
def slots(k):
 m=u.load_asset(base+k)
 return [str(slot.material_slot_name) for slot in m.get_editor_property('static_materials')]
before={k:slots(k) for k in assets}
runpy.run_path(str(p/'Tools/import_kit.py'),init_globals={'only_meshes':assets,'reimport_meshes':['SM_'+k for k in assets]})
assert before=={k:slots(k) for k in assets}
print('REFIT_IMPORTED',before)
runpy.run_path(str(p/'Tools/refit_collision.py'))
runpy.run_path(str(p/'Tools/surfaces.py'),init_globals={'subset':{'Timber','Petrol','Enamel','Rust','Skin','Linen','Twill'}})
