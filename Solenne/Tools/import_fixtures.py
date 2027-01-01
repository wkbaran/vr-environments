# Run in a closed Solenne project using the Python commandlet.
from pathlib import Path
import unreal as u, json,runpy
root=Path(__file__).resolve().parents[1]
assert root.name=='Solenne' and root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
base='/Game/Solenne/Meshes'
art=root/'Art/Exchange'
def prop(obj,**values):
 for key,v in values.items():obj.set_editor_property(key,v)
 return obj
def slots(mesh):return [str(m.material_slot_name) for m in mesh.get_editor_property('static_materials')]
for key,rec in json.loads((art/'fixtures.json').read_text()).items():
 assert key in ('Soffit','Reveal','Moulding','CrossRain','Deck','Shutter','GalleryShell')
 if key not in ('Soffit','Shutter','GalleryShell','Deck') and '-SolenneAtelier' in u.SystemLibrary.get_command_line():continue
 if key=='Moulding' and '-SolenneFullTrim' not in u.SystemLibrary.get_command_line():continue
 name='SM_'+key
 mesh=u.load_asset(base+'/'+name)
 original=slots(mesh)
 print('FIXTURE BEFORE',name,original)
 opt=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
 prop(opt.static_mesh_import_data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False)
 task=prop(u.AssetImportTask(),filename=str(art/(name+'.fbx')),destination_path=base,automated=True,replace_existing=True,replace_existing_settings=True,save=False,options=opt,factory=u.FbxFactory())
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 mesh=u.load_asset(base+'/'+name)
 count=mesh.get_num_triangles(0)
 print('FIXTURE IMPORT',name,count,slots(mesh))
 assert slots(mesh)==original and count==rec['tris'],(key,count,rec['tris'])
 assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
subset={'Glow','Vinyl'}
if '-SolenneAtelier' not in u.SystemLibrary.get_command_line():subset.update(('Rain','Cascade'))
if '-SolenneFullTrim' in u.SystemLibrary.get_command_line():subset.add('Cyan')
runpy.run_path(str(root/'Tools/surfaces.py'),init_globals={'subset':subset})
