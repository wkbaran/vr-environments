from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('rail_pass.py')),init_globals={'material_subset':['NightNetwork','DispatchSlips']})
