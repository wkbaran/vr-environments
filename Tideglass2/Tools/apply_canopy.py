"""Partition Canopy into separately culled actors while preserving its material and weather tags."""
import runpy,json
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py'))).items() if not k.startswith('__')})
folder=root/'Art/Canopy'
patches=json.loads((folder/'pieces.json').read_text())
assert {p['name'] for p in patches}=={f'SM_Grove_{i}' for i in range(31,35)} and len(patches)==4
source=u.load_asset('/Game/Tideglass2/Visible/SM_ViewCanopyShared')
assert sum(p['tris'] for p in patches)==source.get_num_triangles(0)
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
dst='/Game/Tideglass2/Canopy'
def label(p):
 return 'Canopy' if p['name']=='SM_Grove_34' else 'Grove | '+p['name'][-2:]
def prepare(batch):
 tasks=[]
 for p in batch:
  name=p['name']
  if E.does_asset_exist(dst+'/'+name) and 'Canopy' not in globals().get('refresh',()):continue
  task=u.AssetImportTask()
  task.filename=str(folder/(name+'.fbx'))
  task.destination_path=dst
  task.destination_name=name
  task.automated=True
  task.replace_existing=True
  task.replace_existing_settings=True
  task.save=False
  opt=u.FbxImportUI()
  opt.import_mesh=True
  opt.import_materials=False
  opt.import_textures=False
  opt.import_as_skeletal=False
  opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  data=opt.static_mesh_import_data
  data.combine_meshes=True
  data.auto_generate_collision=False
  data.generate_lightmap_u_vs=False
  data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
  data.set_editor_property('normal_generation_method',u.FBXNormalGenerationMethod.BUILT_IN)
  task.options=opt
  tasks.append(task)
 if tasks:T.import_asset_tasks(tasks)
 for p in batch:
  mesh=u.load_asset(dst+'/'+p['name'])
  assert mesh,p
  opt=mesh.get_editor_property('nanite_settings')
  if opt.get_editor_property('enabled'):
   opt.set_editor_property('enabled',False)
   mesh.set_editor_property('nanite_settings',opt)
  build=sm.get_lod_build_settings(mesh,0)
  prev=sm.get_lod_build_settings(source,0)
  if build.use_mikk_t_space!=prev.use_mikk_t_space or build.build_reversed_index_buffer or build.use_full_precision_u_vs!=prev.use_full_precision_u_vs:
   build.use_mikk_t_space=prev.use_mikk_t_space
   build.build_reversed_index_buffer=False
   build.use_full_precision_u_vs=prev.use_full_precision_u_vs
   sm.set_lod_build_settings(mesh,0,build)
  for prop,k in [('positive_bounds_extension','pos'),('negative_bounds_extension','neg')]:
   pad=u.Vector(*p[k])
   if mesh.get_editor_property(prop)!=pad:mesh.set_editor_property(prop,pad)
  assert E.save_loaded_asset(mesh,True)
  assert sm.get_num_uv_channels(mesh,0)==2 and mesh.get_num_triangles(0)==p['tris'],p
  assets[p['name']]=mesh
assets={}
for p in range(0,len(patches),5):
 prepare(patches[p:p+5])
if not globals().get('prepare_only',False):
 a=actors['Canopy']
 mat=a.static_mesh_component.get_material(0)
 assert mat.get_name()=='M_CanopyHQ' and a.actor_has_tag('SaltFoliage')
 assert not any(k.startswith('Grove | ') and k not in {label(p) for p in patches} for k in actors)
 for p in patches:
  name=label(p)
  actor=actors.get(name)
  if not actor:
   actor=A.duplicate_actor(a)
   assert actor
   actor.set_actor_label(name)
   actor.set_folder_path('Hillside')
   actor.set_editor_property('tags',list(a.tags)+[u.Name('GrovePatch')])
  assert actor==a or actor.actor_has_tag('GrovePatch')
  assert actor.actor_has_tag('SaltFoliage')
  assert (actor.get_actor_location()-a.get_actor_location()).length()<.01
  c=actor.static_mesh_component
  target=assets[p['name']]
  if c.static_mesh!=target:
   actor.modify()
   c.modify()
   assert c.set_static_mesh(target)
   c.set_material(0,mat)
  assert c.static_mesh==target and c.get_material(0)==mat
 assert L.save_current_level()
 L.editor_invalidate_viewports()
 u.log('Canopy partition installed')
