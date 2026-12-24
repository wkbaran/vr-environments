"""Import per-world effects with existing UE import options."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Storm'
base='/Game/Amayadori/'
E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve() in [root,root/'Saved/Probe']
e=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not e.get_game_world() and e.get_editor_world().get_path_name().split('.')[0]==base+'Maps/L_Amayadori'
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def asset(file,group,opts=None):
 dst=base+group
 name=dst+'/'+file.stem
 if not E.does_asset_exist(name):
  task=prop(u.AssetImportTask(),filename=str(file),destination_path=dst,automated=True,replace_existing=False,save=True)
  if opts:prop(task,options=opts,factory=u.FbxFactory())
  tools.import_asset_tasks([task])
 obj=u.load_asset(name)
 assert obj,name
 return obj
def imports():
 for key in ('PaneRain','Cascade','Catchment'):
  opts=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
  prop(opts.get_editor_property('static_mesh_import_data'),combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False)
  mesh=asset(out/('SM_'+key+'.fbx'),'Meshes',opts)
  assert isinstance(mesh,u.StaticMesh)
 for name in ('CanopyRain','RainExterior','BasinRain','EaveEast','EaveWest','RunoffWest'):
  wave=asset(root/'Art/Weather'/('A_'+name+'.wav'),'Audio')
  assert isinstance(wave,u.SoundWave) and wave.get_editor_property('duration')>=40
  prop(wave,looping=True,virtualization_mode=u.VirtualizationMode.PLAY_WHEN_SILENT)
  assert E.save_loaded_asset(wave,False)
if __name__ in ('<run_path>','__main__'):imports()
