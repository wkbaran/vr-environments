"""Entry point for the explicit Build Coast shortcut."""
import json, runpy, unreal as ue
from pathlib import Path
home=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
assert home.resolve().name=='Tideglass'
marker=home/'Review/ready.json'
ready=json.loads(marker.read_text()) if marker.exists() else {}
if (ready.get('revision')!=2 or not (home/'Content/Retreat/Maps/L_Tideglass.umap').is_file()
    or not all((home/'Content/Tideglass'/('SM_'+name+'.uasset')).is_file()
               for name in ('Habitat','Glazing','Canopy','Headland','Sound','Spindrift','SeaFret'))):
    runpy.run_path(str(home/'Tools/tideglass.py'))
else:
    ue.log('Tideglass coast revision 2 is already built.')
    if not ue.SystemLibrary.is_unattended():
        runpy.run_path(str(home/'Tools/views.py'))
