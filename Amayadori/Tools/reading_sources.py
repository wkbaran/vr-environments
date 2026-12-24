"""Import only versioned new geometry and missing maps, with the level idle."""
import unreal as u,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert project in (root,root/'Saved/Probe')
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not editor.get_game_world() and editor.get_editor_world().get_path_name().split('.')[0]=='/Game/Amayadori/Maps/L_Amayadori'
base='/Game/Amayadori/'
out=root/'Saved/Reading'
scene=json.loads((out/'reading.json').read_text())
E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def asset(file,group,opts=None):
 dst=base+group
 name=dst+'/'+file.stem
 if not E.does_asset_exist(name):
  task=prop(u.AssetImportTask(),filename=str(file),destination_path=dst,automated=True,replace_existing=False,save=True)
  if opts:
   prop(task,options=opts,factory=u.FbxFactory())
  tools.import_asset_tasks([task])
  print('AMAYA IMPORT',name,task.get_editor_property('imported_object_paths')[:3])
 obj=u.load_asset(name)
 assert obj,name
 return obj
meshes={}
for key in scene['stats']:
 opts=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
 prop(opts.get_editor_property('static_mesh_import_data'),combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False)
 mesh=asset(out/('SM_'+key+'.fbx'),'Meshes',opts)
 assert isinstance(mesh,u.StaticMesh)
 bound=mesh.get_bounds()
 print('AMAYA BOUNDS',key,bound.origin,bound.box_extent)
 meshes[key]=mesh


for path in sorted(out.glob('T_Reading*.png'))+sorted((root/'Saved/SourceReview/polyhaven-leather-white@1').glob('*.jpg')):
 if E.does_asset_exist(base+'Textures/'+path.stem):continue
 t=asset(path,'Textures')
 assert isinstance(t,u.Texture2D)
 if 'nor_dx' in path.stem:
  prop(t,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False,flip_green_channel=False)
 else:prop(t,compression_settings=u.TextureCompressionSettings.TC_DEFAULT,srgb=True)
 prop(t,max_texture_size=4096,never_stream=False)
 assert E.save_loaded_asset(t,False)
print('READING SOURCES READY',len(meshes))
