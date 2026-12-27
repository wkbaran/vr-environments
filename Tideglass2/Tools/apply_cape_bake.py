"""Install visibility-baked meshes without changing original meshes, materials or transforms."""
import json,runpy
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py'))).items() if not k.startswith('__')})
keys={"Skyport":"Cliff galleries","HeadlandHQ":"Headland","Banks":"Coast | Banks","Upland":"Coast | Upland","Residences":"Habitat","Buttresses":"Salt coast | Eaves","Foreshore":"Salt coast | WindGarden","Thrift":"Coast | Thrift","CanopyShared":"Canopy"}
folder=root/'Art/Visible'
stats=json.loads((folder/'counts.json').read_text())
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
def original(key):
 base='/Game/TideglassV3/' if key=='HeadlandHQ' else dst+'/'
 return u.load_asset(base+'SM_'+key)
def prepare(key):
 src=original(key)
 name='SM_View'+key
 path='/Game/Tideglass2/Visible/'+name
 if not E.does_asset_exist(path) or 'Visible' in globals().get('refresh',()):
  task=u.AssetImportTask()
  task.filename=str(folder/(name+'.fbx'))
  task.destination_path='/Game/Tideglass2/Visible'
  task.destination_name=name
  task.automated=True
  task.replace_existing=task.replace_existing_settings=True
  task.save=False
  opt=u.FbxImportUI()
  opt.import_mesh=True
  opt.import_materials=opt.import_textures=opt.import_as_skeletal=False
  opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  data=opt.static_mesh_import_data
  data.combine_meshes=True
  data.auto_generate_collision=data.generate_lightmap_u_vs=False
  data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
  task.options=opt
  T.import_asset_tasks([task])
  mesh=u.load_asset(path)
  assert mesh,name
  ns=mesh.get_editor_property('nanite_settings')
  if ns.get_editor_property('enabled'):
   ns.set_editor_property('enabled',False)
   mesh.set_editor_property('nanite_settings',ns)
  b=sm.get_lod_build_settings(mesh,0)
  prev=sm.get_lod_build_settings(src,0)
  b.use_mikk_t_space=prev.use_mikk_t_space
  b.use_full_precision_u_vs=prev.use_full_precision_u_vs
  b.build_reversed_index_buffer=False
  sm.set_lod_build_settings(mesh,0,b)
  assert E.save_loaded_asset(mesh,False)
 mesh=u.load_asset(path)
 info=(key,src.get_num_triangles(0),mesh.get_num_triangles(0),sm.get_number_verts(src,0),sm.get_number_verts(mesh,0),sm.get_num_uv_channels(mesh,0))
 u.log('Cape visibility '+str(info))
 assert sm.get_num_uv_channels(src,0)==info[-1] and list(info[1:3])==stats[key],info
 assert len(mesh.get_editor_property('static_materials'))==1
 return mesh
picked=globals().get('picked',["Skyport","HeadlandHQ","Banks","Upland","Foreshore","Thrift","CanopyShared"])
pairs={key:prepare(key) for key in picked}
if not globals().get('prepare_only',False):
 for key,label in keys.items():
  a=actors[label]
  c=a.static_mesh_component
  if key=='CanopyShared' and c.static_mesh.get_name().startswith('SM_Grove_'):continue
  assert c.static_mesh.get_name() in ('SM_View'+key,'SM_'+key)
  mesh=pairs[key] if key in pairs else original(key)
  if c.static_mesh==mesh:continue
  mat=c.get_material(0)
  a.modify();c.modify()
  assert c.set_static_mesh(mesh)
  c.set_material(0,mat)
  assert c.get_material(0)==mat
 assert L.save_current_level()
 L.editor_invalidate_viewports()
 u.log('Cape visibility installed '+str(picked))

if not globals().get("prepare_only",False) and "CanopyShared" in picked and (root/"Art/Canopy/pieces.json").is_file():
 runpy.run_path(str(root/"Tools/apply_canopy.py"),init_globals={"refresh":["Canopy"] if "Visible" in globals().get("refresh",()) else []})
