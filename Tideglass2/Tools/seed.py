"""One-time local migration of the reviewed coastal assembly into a separate 5.9 map."""
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert root.name=='Tideglass2'
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.EditorAssetLibrary
level='/Game/Tideglass2/Maps/L_Tideglass2'
assert not E.does_asset_exist(level)
assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
assert L.new_level_from_template(level,'/Game/Retreat/Maps/L_Tideglass_V3')
A=u.get_editor_subsystem(u.EditorActorSubsystem)
actors=A.get_all_level_actors()
assert len(actors)>=50
for a in actors:
 f=str(a.get_folder_path())
 if f.startswith('Tideglass V3'): a.set_folder_path(f.replace('Tideglass V3','Tideglass 2'))
assert L.save_current_level()
(root/'Saved/seed.txt').write_text(str(len(actors)))
