"""Run from Unreal Editor in the Tideglass project. All project paths are local."""
import unreal as u,sys,importlib,json,re,traceback
from pathlib import Path
tools=Path(__file__).resolve().parent
p=tools.parent
assert p.name=='Tideglass' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==p
sys.path.insert(0,str(tools))
import shaders as s
importlib.reload(s)
root='/Game/Tideglass'
source=tools/'Sources'
A=u.get_editor_subsystem(u.EditorActorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
W=u.get_editor_subsystem(u.UnrealEditorSubsystem)
template='/Game/Retreat/Maps/L_RainCity_V2'
level='/Game/Retreat/Maps/L_Tideglass'
def material(name,code,wpo=None,blend=False):
 path=root+'/M_'+name
 m=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset('M_'+name,root,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(m)
 for k,val in [('two_sided',True),('shading_model',u.MaterialShadingModel.MSM_UNLIT),('blend_mode',u.BlendMode.BLEND_ADDITIVE if blend else u.BlendMode.BLEND_OPAQUE)]:
  m.set_editor_property(k,val)
 if blend:
  m.set_editor_property('use_translucency_vertex_fog',False)
  alpha=M.create_material_expression(m,u.MaterialExpressionConstant);alpha.r=1
  M.connect_material_property(alpha,'',u.MaterialProperty.MP_OPACITY)
 def graph(code,prop,y):
  e=M.create_material_expression(m,u.MaterialExpressionCustom,-360,y)
  e.set_editor_property('code',code);e.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
  fields={'P':u.MaterialExpressionWorldPosition,'UV':u.MaterialExpressionTextureCoordinate,'V':u.MaterialExpressionCameraVectorWS,'T':u.MaterialExpressionTime}
  inputs=[]
  for k in fields:
   if re.search(r'\b'+k+r'\b',code):
    i=u.CustomInput();i.set_editor_property('input_name',k);inputs.append(i)
  e.set_editor_property('inputs',inputs)
  for j,i in enumerate(inputs):
   k=str(i.get_editor_property('input_name'))
   assert M.connect_material_expressions(M.create_material_expression(m,fields[k],-790,y+170*j),'',e,k)
  assert M.connect_material_property(e,'',prop)
 graph(code,u.MaterialProperty.MP_EMISSIVE_COLOR,0)
 if wpo:graph(wpo,u.MaterialProperty.MP_WORLD_POSITION_OFFSET,820)
 err=list(M.recompile_material(m));assert not err,(name,str(err)[:1200])
 assert E.save_loaded_asset(m,False),name;return m
def load(name):
 path=root+'/'+name
 if not E.does_asset_exist(path):
  mesh=name.startswith('SM_')
  task=u.AssetImportTask();task.filename=str(source/(name+('.fbx' if mesh else '.wav')));task.destination_path=root
  task.destination_name=name;task.automated=True;task.save=True
  if mesh:
   opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False
   opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
   data=opt.static_mesh_import_data;data.combine_meshes=True;data.auto_generate_collision=False;data.generate_lightmap_u_vs=False
   task.options=opt
  T.import_asset_tasks([task])
 obj=u.load_asset(path);assert obj,name
 if name.startswith('A_'):
  obj.set_editor_property('looping',True);obj.set_editor_property('virtualization_mode',u.VirtualizationMode.PLAY_WHEN_SILENT)
  assert E.save_loaded_asset(obj,False),name
 return obj
def tag(a,name):
 a.set_actor_label(name);a.set_folder_path('Tideglass');a.tags=['Coast']
def build():
 current=W.get_editor_world().get_path_name().split('.')[0]
 if current==template:
  assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'Save edits before building Tideglass'
  if E.does_asset_exist(level):
   assert L.load_level(level)
  else:
   assert L.new_level_from_template(level,template)
 assert W.get_editor_world().get_path_name().split('.')[0]==level,'Open L_Tideglass or its template first'
 E.make_directory(root)
 assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'Save edits before rebuilding Tideglass'
 defs=[('Headland',s.rock,None,False),('Habitat',s.residence,None,False),('Glazing',s.glass,None,True),('Canopy',s.garden,s.sway,False),('Sound',s.ocean,s.lift,False),('Spindrift',s.spray,None,True),('SeaFret',s.mist,None,True)]
 models={k:load('SM_'+k) for k,*_ in defs}
 sounds={k:load('A_'+k) for k in ['Reef','Breakers']}
 mats={k:material(k,*args) for k,*args in defs}
 sky=material('Cloudbank',s.sky)
 names=[];rain=[];trim=[]
 for a in list(A.get_all_level_actors()):
  folder=str(a.get_folder_path());label=a.get_actor_label();cl=a.get_class().get_name()
  meshes=[c.static_mesh.get_name() for c in a.get_components_by_class(u.StaticMeshComponent) if c.static_mesh]
  names.append([folder,label,cl,meshes])
  remove=folder.startswith('V2/City') or a.actor_has_tag('Coast') or a.actor_has_tag('RainCurtain') or cl=='LevelSequenceActor'
  if folder.startswith('V2/Nocturne/'):
   sub=folder.split('/')[2]
   if sub not in ('Upholstery','Breeze','Hearth','Lanterns','Rain garden'):remove=True
   if sub=='Rain garden' and label.split(' / ')[-1] not in ('Trough','Surface','Lips','Inlay','Grate','Lamp shoe','Lamp louvre','Lamp hood','Planter','Ferns','Garden marker','Reflected city fill'):remove=True
  if isinstance(a,u.AmbientSound):
   snd=a.audio_component.sound
   key=snd.get_name() if snd else ''
   if key in ('A_BasinRain','A_CanopyRain','A_EaveEast','A_EaveWest','A_RunoffWest','A_RunoffEast'):rain.append(key)
   elif key=='A_DistantCity' or label in ('Sound - distant city','West taxi fans','East taxi fans'):remove=True
  if remove:trim.append(a);continue
  if label in ('Dusk sky','Cloudbank'):
   a.modify();a.static_mesh_component.set_material(0,sky);a.set_actor_label('Cloudbank')
  if label=='Distance haze':a.component.set_editor_property('fog_density',0.0)
  if label=='Sky fill':a.light_component.set_intensity(.76)
  if label=='Moon':a.light_component.set_intensity(.74)
  if label=='Stable exposure':
   st=a.settings
   for key,value in [('bloom_intensity',.63),('bloom_threshold',2.45),('auto_exposure_bias',-2.5)]:
    st.set_editor_property('override_'+key,True);st.set_editor_property(key,value)
   a.settings=st
 (p/'Review/actors.json').write_text(json.dumps(names,indent=1))
 assert len(set(rain))==6,rain
 A.clear_actor_selection_set()
 for a in trim:A.destroy_actor(a)
 bounds={}
 for k,model in models.items():
  a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(20000,0,-15000));tag(a,k)
  if k=='Spindrift':a.tags=['Coast','SaltSpray']
  c=a.static_mesh_component;c.set_static_mesh(model);c.set_cast_shadow(False);c.set_collision_profile_name('NoCollision');c.set_material(0,mats[k])
  if k=='Sound':c.set_editor_property('bounds_scale',1.5)
  bounds[k]=[list(t.to_tuple()) for t in a.get_actor_bounds(False)]
 for k,x,y,g in [('Reef',1240,-145,.35),('Breakers',673,852,.46)]:
  a=A.spawn_actor_from_class(u.AmbientSound,u.Vector(20000+x,y,-15920));tag(a,k)
  c=a.audio_component;c.set_sound(sounds[k]);c.set_volume_multiplier(g);c.set_editor_property('auto_activate',True);c.set_editor_property('override_attenuation',True)
  st=u.SoundAttenuationSettings()
  st.set_editor_property('attenuate',True);st.set_editor_property('spatialize',True);st.set_editor_property('attenuation_shape_extents',u.Vector(1240,0,0));st.set_editor_property('falloff_distance',2400)
  c.set_editor_property('attenuation_overrides',st)
 A.clear_actor_selection_set()
 if not u.SystemLibrary.is_unattended():
  W.set_level_viewport_camera_info(u.Vector(19795,0,-14865),u.Rotator(pitch=-6,yaw=0,roll=0))
 for wood in ['M_Wood067_Timber','M_Wood067_Furniture']:
  path='/Game/Retreat/V2/Wood067/Materials/'+wood
  if E.does_asset_exist(path):
   m=u.load_asset(path)
   m.set_editor_property('used_with_instanced_static_meshes',True)
   assert E.save_loaded_asset(m,False),wood
 actors=list(A.get_all_level_actors())
 assert not any(a.actor_has_tag('RainCurtain') for a in actors)
 assert sorted(a.get_actor_label() for a in actors if a.actor_has_tag('Coast'))==sorted([*models,*sounds])
 audio=sorted(a.audio_component.sound.get_name() for a in actors if isinstance(a,u.AmbientSound) and a.audio_component.sound)
 assert audio==sorted(rain+['A_BlueFlame','A_TerraceAir','A_Reef','A_Breakers']),audio
 assert all(a.get_actor_label()=='Spindrift' for a in actors if a.actor_has_tag('SaltSpray'))
 assert L.save_current_level()
 info=dict(level=level,revision=2,rain=rain,removed=len(trim),bounds=bounds,surf=list(sounds),audio=audio)
 marker=p/'Review/ready.json'
 marker.with_suffix('.tmp').write_text(json.dumps(info,indent=2))
 marker.with_suffix('.tmp').replace(marker)
 u.log('TIDEGLASS OK '+str(info))
try:build()
except Exception:
 (p/'Review/failure.txt').write_text(traceback.format_exc())
 raise


if not u.SystemLibrary.is_unattended():
 import runpy;runpy.run_path(str(tools/"views.py"))
