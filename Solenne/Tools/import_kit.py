import unreal as u,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
base='/Game/'+root.name+'/'
out=root/'Art/Exchange'
data=json.loads((out/'kit.json').read_text())
E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def load(f,group,opts=None):
 dst=base+group
 path=dst+'/'+f.stem
 if not E.does_asset_exist(path):
  task=prop(u.AssetImportTask(),filename=str(f),destination_path=dst,automated=True,replace_existing=False,save=True)
  if opts:prop(task,options=opts,factory=u.FbxFactory())
  tools.import_asset_tasks([task])
 obj=u.load_asset(path)
 assert obj,path
 return obj
for key,rec in data['assets'].items():
 opts=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
 prop(opts.get_editor_property('static_mesh_import_data'),combine_meshes=True,auto_generate_collision=key in ('Pillow','Kilim1','Kilim2'),generate_lightmap_u_vs=False,build_nanite=False)
 mesh=load(out/('SM_'+key+'.fbx'),'Meshes',opts)
 slots=[str(s.get_editor_property('material_slot_name')) for s in mesh.get_editor_property('static_materials')]
 print('NL_MESH',key,mesh.get_bounds().box_extent,slots)
 assert len(slots)==len(rec['slots']),key
for f in (root/'Art/Maps').glob('T_*.*'):
 if f.suffix not in ('.jpg','.png'):continue
 if E.does_asset_exist(base+'Textures/'+f.stem):continue
 tex=load(f,'Textures')
 normal=f.stem.endswith('_N')
 prop(tex,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP if normal else u.TextureCompressionSettings.TC_BC7,flip_green_channel=normal,srgb=not normal and not f.stem.endswith(('_R','_A')))
 if f.stem.startswith('T_Boucle_'):prop(tex,power_of_two_mode=u.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO,max_texture_size=2048)
 assert E.save_loaded_asset(tex,False)
print('NL_IMPORT_COMPLETE')
