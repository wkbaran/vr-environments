from pathlib import Path
import runpy
root=Path(__file__).resolve().parents[1]
# Limit the recess falloff to the actual bowl instead of the cabinet facade.
runpy.run_path(str(root/'Tools/surfaces.py'),init_globals={'subset':['Enamel','Steel','Skin','Metal','Timber','Pot']})
runpy.run_path(str(root/'Tools/audit.py'))
