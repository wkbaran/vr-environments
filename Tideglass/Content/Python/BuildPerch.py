"""Explicit candidate-map builder. The old Tideglass map remains the default."""
import json,runpy,sys,unreal as u
from pathlib import Path
home=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert home.name=='Tideglass'
level='/Game/Retreat/Maps/L_Tideglass_V3';marker=home/'Review/V3/ready.json'
ready=json.loads(marker.read_text()) if marker.exists() else {}
sys.path.insert(0,str(home/'Tools'))
from perch_fingerprint import fingerprint
if ready.get('revision')==3 and ready.get('level')==level and ready.get('source_fingerprint')==fingerprint(home) and (home/'Content/Retreat/Maps/L_Tideglass_V3.umap').is_file():
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(level)
    if not u.SystemLibrary.is_unattended():runpy.run_path(str(home/'Tools/views.py'))
else:
    runpy.run_path(str(home/'Tools/tideglass_v3.py'))
