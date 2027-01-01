# Rebuild only weather shaders and separate outdoor variants, never the level.
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('surfaces.py')),init_globals=dict(
    storm_variants=True,subset={'Rain','Sky','Glass','Panel','Steel','Glaze','Skin'}))
