"""Import the generated courts, cloud optical depth and weather mixes in Verdant."""
from pathlib import Path
import unreal as u
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
out=root/'Saved/Exchange'
E=u.EditorAssetLibrary
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def asset(file,group,mesh=False):
 dst='/Game/Verdant/'+group
 assert file.is_file(),file
 path=dst+'/'+file.stem
 task=prop(u.AssetImportTask(),filename=str(file),destination_path=dst,automated=True,replace_existing=True,save=True)
 if mesh:
  opts=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
  prop(opts.get_editor_property('static_mesh_import_data'),combine_meshes=True,auto_generate_collision=file.stem=='SM_Pillow',generate_lightmap_u_vs=False,build_nanite=False)
  prop(task,options=opts,factory=u.FbxFactory())
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 assert any(v.split('.')[0]==path for v in task.get_editor_property('imported_object_paths')),(path,task.get_editor_property('imported_object_paths'))
 obj=u.load_asset(path)
 if mesh:assert isinstance(obj,u.StaticMesh)
 elif group=='Textures':
  prop(obj,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS,mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
 else:
  assert isinstance(obj,u.SoundWave) and abs(obj.get_editor_property('duration')-113)<.02
  prop(obj,looping=True)
 assert E.save_loaded_asset(obj,False)
 return obj.get_name()
def reload(keys):
 return [asset(out/('SM_'+key+'.fbx'),'Meshes',True) for key in keys]
def weather():
 return [asset(out/'T_CloudDeck.tga','Textures')]+[asset(x,'Audio/Showers') for x in sorted((out/'Showers').glob('A_*.wav'))]
if __name__=='__main__':weather()
