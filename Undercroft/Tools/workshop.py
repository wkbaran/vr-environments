"""Refresh the public kitchen and shelves in a closed project via Author.ps1."""
from pathlib import Path
import runpy,unreal as u
p=Path(__file__).resolve().parents[1]
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
assert p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert not any((p/'Content'/d).exists() for d in ('PrivateLinen','CyberpunkUrbanEssentials','CitySampleBuildings','BenchTableProps','PrivateABKit'))
def step(name,**kw):
 print('ROOM_STEP',name)
 runpy.run_path(str(p/'Tools'/(name+'.py')),init_globals=kw)
step('bottle_material')
step('sink_material')
step('hob_materials')
step('patina',generated=True,targets=['Timber','Petrol','Skin'])
step('door_paint')
step('galley_fit')
step('hob_fit')
print('WORKSHOP_UPDATED')
