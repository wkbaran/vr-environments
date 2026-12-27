"""Install in the open Tideglass2 editor, with Play stopped. Rebuild FBXs first."""
from pathlib import Path
import unreal as u,re,sys,runpy
root=Path(__file__).resolve().parents[1]
w=u.get_editor_subsystem(u.UnrealEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
D=u.EditorLoadingAndSavingUtils
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
assert not w.get_game_world() and w.get_editor_world().get_path_name().split('.')[0]=='/Game/Tideglass2/Maps/L_Tideglass2'
assert not D.get_dirty_map_packages() and not any(p.get_path_name().startswith('/Game/') for p in D.get_dirty_content_packages())
dst='/Game/Tideglass2/Villas'
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
def fetch(name,ext):
 path=dst+'/'+name
 if not E.does_asset_exist(path) or name[3:] in globals().get('refresh',()):
  task=u.AssetImportTask();task.filename=str(root/'Art'/(name+ext));task.destination_path=dst;task.destination_name=name
  task.automated=True;task.save=True;task.replace_existing=True;task.replace_existing_settings=True
  if ext=='.fbx':
   opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False
   opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
   data=opt.static_mesh_import_data;data.combine_meshes=True;data.auto_generate_collision=False;data.generate_lightmap_u_vs=False
   data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
   # Derive tangents from Finish (UV0). Bend and Leaf contain pinned regions.
   task.options=opt
  T.import_asset_tasks([task])
 asset=u.load_asset(path);assert asset,name
 return asset
