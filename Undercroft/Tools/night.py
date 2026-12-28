from pathlib import Path
import runpy
root=Path(__file__).resolve().parents[1]
runpy.run_path(str(root/'Tools/surfaces.py'),init_globals={'subset':'Gutter Timber Skin Rug Petrol Concrete Pot Paper Linen Ad Steel Wet Enamel'.split()})
runpy.run_path(str(root/'Tools/scene.py'))
