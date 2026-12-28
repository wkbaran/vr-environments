from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('surfaces.py')),init_globals={'subset':'Glass Tea Pot Timber Metal Steel Enamel Skin Wet Petrol TransitGlass'.split()})
