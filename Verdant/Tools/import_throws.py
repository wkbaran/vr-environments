from pathlib import Path
import runpy
tools=Path(__file__).resolve().parent
runpy.run_path(str(tools/'import_storm.py'))['reload'](['Throw','Thread'])
runpy.run_path(str(tools/'throw_border.py'))['tailor']()
