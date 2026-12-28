"""Create the standalone edition in a clean copy without any licensed extras."""
import runpy,unreal as u
from pathlib import Path
p=Path(__file__).resolve().parents[1]
assert p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
assert not (p/'Content/Undercroft/Maps/L_Undercroft.umap').exists()
for k in ('PrivateLinen','CyberpunkUrbanEssentials','CitySampleBuildings','BenchTableProps'):
 assert not (p/'Content'/k).exists()
def step(file,**kw):return runpy.run_path(str(p/'Tools'/file),init_globals=kw)
step('import_kit.py',only_meshes=['Down'])
step('surfaces.py',subset='Concrete Enamel Guard Linen Panel Petrol Skin Rust Rug Timber Lens Glass Tea'.split())
step('scene.py')
