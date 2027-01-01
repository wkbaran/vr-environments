"""Build the distributable map in a clean project copy with NO Fab or private imports."""
from pathlib import Path
import runpy,unreal as u
p=Path(__file__).resolve().parents[1]
assert p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
assert not (p/'Content/Solenne/Maps/L_Solenne.umap').exists(), 'Use a clean export, never replace a working map'
for name in ('CitySampleBuildings','CyberpunkUrbanEssentials','PrivateLinen'):
 assert not (p/'Content'/name).exists(),name
runpy.run_path(str(p/'Tools/surfaces.py'),init_globals=dict(subset={'Panel','Steel','Glaze','Skin'}))
runpy.run_path(str(p/'Tools/storm.py'))
runpy.run_path(str(p/'Tools/scene.py'))
