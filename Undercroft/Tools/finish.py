from pathlib import Path
import runpy
root=Path(__file__).resolve().parents[1]
runpy.run_path(str(root/'Tools/surfaces.py'),init_globals={'subset':['Pillow','Tea','Steel','Skin','Timber','Metal']})
runpy.run_path(str(root/'Tools/scene.py'))
runpy.run_path(str(root/'Tools/audit.py'))
