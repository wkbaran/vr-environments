"""Import the shelf patches in the stopped editor, then swap the saved Sound surface."""
import runpy,json
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py'))).items() if not k.startswith('__')})
folder=root/'Art/Shelf'
patches=json.loads((folder/'tiles.json').read_text())
assert len(patches)==64
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
dst='/Game/Tideglass2/Shelf'
def label(p):
 return 'Sound' if p['name']=='SM_Surf_33' else 'Surf | '+p['name'][-2:]
def prepare(batch):
 tasks=[]
 for p in batch:
  name=p['name']
  if E.does_asset_exist(dst+'/'+name) and 'Shelf' not in globals().get('refresh',()):continue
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
  if build.use_mikk_t_space or build.build_reversed_index_buffer or not build.use_full_precision_u_vs:
   build.use_mikk_t_space=False
   build.build_reversed_index_buffer=False
   build.use_full_precision_u_vs=True
   sm.set_lod_build_settings(mesh,0,build)
  # Include the advancing barrel and high spray-side crests even when the flat grid is edge-on.
  for key in ['positive_bounds_extension','negative_bounds_extension']:
   pad=u.Vector(260,850,530)
   if mesh.get_editor_property(key)!=pad:mesh.set_editor_property(key,pad)
  assert E.save_loaded_asset(mesh,True)
  assert sm.get_num_uv_channels(mesh,0)==2 and mesh.get_num_triangles(0)==p['tris'] and sm.get_number_verts(mesh,0)==p['verts'],p
  bb=mesh.get_bounds()
  x0,x1,y0,y1=p['xy']
  assert (bb.origin-u.Vector(50*(x0+x1),50*(y0+y1),-1100)).length()<1 and bb.box_extent.z>=529,(p,bb)
  assets[p['name']]=mesh
assets={}
subset=patches[globals().get('start',0):globals().get('stop',len(patches))]
for index in range(0,len(subset),8):
 prepare(subset[index:index+8])
 u.log('Tideglass patches prepared '+str(len(assets)))
if not globals().get('prepare_only',False):
 assert len(assets)==len(patches)
 a=actors['Sound']
 mi=a.static_mesh_component.get_material(0)
 assert mi.get_name()=='MI_CoastalSwell'
 mat=u.load_asset('/Game/TideglassV3/M_SoundHQ')
 surf=runpy.run_path(str(root/'Tools/tides.py'))
 changed=False
 for prop,code in zip((u.MaterialProperty.MP_EMISSIVE_COLOR,u.MaterialProperty.MP_WORLD_POSITION_OFFSET),surf['graphs']['SoundHQ']):
  node=M.get_material_property_input_node(mat,prop)
  idx=[str(p.get_editor_property('input_name')) for p in node.get_editor_property('inputs')].index('UV')
  coord=M.get_inputs_for_material_expression(mat,node)[idx]
  assert coord.get_editor_property('coordinate_index')==1
  if node.get_editor_property('code')!=code:
   mat.modify();node.modify();node.set_editor_property('code',code)
   changed=True
 if changed:
  assert not list(M.recompile_material(mat))
  assert E.save_loaded_asset(mat,False)
 for p in patches:
  name=label(p)
  actor=actors.get(name)
  if not actor:
   actor=A.spawn_actor_from_class(u.StaticMeshActor,a.get_actor_location(),a.get_actor_rotation())
   actor.set_actor_label(name)
   actor.set_folder_path('Ocean')
   actor.set_editor_property('tags',['TidalPatch'])
  assert actor==a or actor.actor_has_tag('TidalPatch')
  actor.modify()
  c=actor.static_mesh_component
  c.modify()
  c.set_static_mesh(assets[p['name']])
  c.set_material(0,mi)
  c.set_collision_profile_name('NoCollision')
  c.set_cast_shadow(False)
  c.set_editor_property('bounds_scale',1.)
  assert c.static_mesh==assets[p['name']] and c.get_material(0)==mi
 assert L.save_current_level()
 L.editor_invalidate_viewports()
 u.log('Tideglass shelf installed')
