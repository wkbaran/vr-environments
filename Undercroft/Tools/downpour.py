"""Refresh Bay 17 rain and the exterior finishes without resaving the map."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
assert root.name=='Undercroft' and root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
def prop(obj,**values):
 for key,value in values.items():obj.set_editor_property(key,value)
 return obj
base='/Game/Undercroft/Meshes'
mesh=u.load_asset(base+'/SM_CrossRain')
def slots(m):return [str(s.material_slot_name) for s in m.get_editor_property('static_materials')]
original=slots(mesh)
assert len(original)==1 and 'Rain' in original[0]
if mesh.get_num_triangles(0)!=15360:
 opt=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
 prop(opt.static_mesh_import_data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False)
 task=prop(u.AssetImportTask(),filename=str(root/'Art/Exchange/SM_CrossRain.fbx'),destination_path=base,automated=True,replace_existing=True,replace_existing_settings=True,save=False,options=opt,factory=u.FbxFactory())
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 mesh=u.load_asset(base+'/SM_CrossRain')
 assert slots(mesh)==original and mesh.get_num_triangles(0)==15360
 assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
runpy.run_path(str(root/'Tools/surfaces.py'),init_globals={'subset':{'Rain','Glass','Panel','Sky'}})
runpy.run_path(str(root/'Tools/weathering.py'),init_globals={'generated':True,'refresh':True,'materials_only':True})
print('BAY17 STORM',mesh.get_num_triangles(0),slots(mesh))
