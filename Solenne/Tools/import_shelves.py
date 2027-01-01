import unreal as u, runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='Solenne' and root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
task=u.AssetImportTask()
task.filename=str(root/'Art/Maps/T_Signal_A.png')
task.destination_path='/Game/Solenne/Textures'
task.automated=True
task.replace_existing=True
task.replace_existing_settings=False
task.save=False
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
assert len(task.imported_object_paths)==1
tex=u.load_asset('/Game/Solenne/Textures/T_Signal_A')
tex.set_editor_property('srgb',False)
tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_BC7)
assert u.EditorAssetLibrary.save_loaded_asset(tex,False)
print('ATELIER saved',task.imported_object_paths)
runpy.run_path(str(root/'Tools/surfaces.py'),init_globals={'subset':{'Vinyl'}})
