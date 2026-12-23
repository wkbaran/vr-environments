"""Three atmosphere stages: basin depth, light diffusion, and rain/wet details."""
import unreal as u,json,sys,math,importlib,traceback
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
import basin_mood
ROOT='/Game/Retreat/V2/AtmosphereV1';GROUP='V2/WeatherPolish'
assets=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary

def material(name,color,opacity=None,offset=None,translucent=False,depth_fade=0):
 path=ROOT+'/Materials/'+name
 mat=u.load_asset(path) if assets.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
 lib.delete_all_material_expressions(mat);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);mat.set_editor_property('two_sided',True)
 mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT if translucent else u.BlendMode.BLEND_ADDITIVE if opacity else u.BlendMode.BLEND_OPAQUE)
 if opacity:mat.set_editor_property('use_translucency_vertex_fog',False)
 fields={'P':u.MaterialExpressionWorldPosition,'N':u.MaterialExpressionVertexNormalWS,'UV':u.MaterialExpressionTextureCoordinate,'C':u.MaterialExpressionVertexColor,'T':u.MaterialExpressionTime}
 nodes={k:lib.create_material_expression(mat,cls) for k,cls in fields.items()}
 def expr(code,out):
  e=lib.create_material_expression(mat,u.MaterialExpressionCustom);e.set_editor_property('code',code);e.set_editor_property('output_type',out)
  ins=[]
  for k in fields:
   i=u.CustomInput();i.set_editor_property('input_name',k);ins.append(i)
  e.set_editor_property('inputs',ins)
  for k,n in nodes.items():assert lib.connect_material_expressions(n,'',e,k),k
  return e
 e=expr(color,u.CustomMaterialOutputType.CMOT_FLOAT3);assert lib.connect_material_property(e,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 if opacity:
  e=expr(opacity,u.CustomMaterialOutputType.CMOT_FLOAT1)
  if depth_fade:
   fade=lib.create_material_expression(mat,u.MaterialExpressionDepthFade);fade.set_editor_property('fade_distance_default',depth_fade)
   assert lib.connect_material_expressions(e,'',fade,'Opacity');e=fade
  assert lib.connect_material_property(e,'',u.MaterialProperty.MP_OPACITY)
 if offset:assert lib.connect_material_property(expr(offset,u.CustomMaterialOutputType.CMOT_FLOAT3),'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
 errors=list(lib.recompile_material(mat));assert not errors,(name,errors)
 assets.save_loaded_asset(mat);return mat

def weather_mesh(name):
 path=ROOT+'/Meshes/'+name
 if not assets.does_asset_exist(path):
  task=u.AssetImportTask();task.filename=str(P/'Tools/weather_polish_sources'/(name+'.fbx'));task.destination_path=ROOT+'/Meshes';task.destination_name=name;task.automated=True;task.save=True
  opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.generate_lightmap_u_vs=False;opt.static_mesh_import_data.vertex_color_import_option=u.VertexColorImportOption.REPLACE
  task.options=opt;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 mesh=u.load_asset(path);assert mesh,path
 mesh.set_editor_property('positive_bounds_extension',u.Vector(120,120,1000));mesh.set_editor_property('negative_bounds_extension',u.Vector(120,120,1000));assets.save_loaded_asset(mesh)
 return mesh

def apply(rebuild_city=True):
 importlib.reload(basin_mood);cfg=basin_mood.polish()
 if not cfg.get('enabled'):return {'enabled':False}
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
 actors=u.get_editor_subsystem(u.EditorActorSubsystem)
 for folder in ['Materials','Meshes']:assets.make_directory(ROOT+'/'+folder)
 report={'ok':False,'stages':{},'material_errors':[]}
 if rebuild_city:
  import city_lighting,city_ground
  importlib.reload(city_lighting);importlib.reload(city_ground)
  report['stages']['city_haze']=city_lighting.apply()
  report['stages']['ground_haze']=city_ground.apply()
 else:
  for key,filename in [('city_haze','city_lighting.json'),('ground_haze','city_ground.json')]:
   report['stages'][key]=json.loads((P/'Validation'/filename).read_text())
   assert report['stages'][key]['ok'] and report['stages'][key]['material_root'].startswith(ROOT+'/')
 # Cubic terraced foundations share their district's windows but are not district kit meshes.
 for a in actors.get_all_level_actors():
  if str(a.get_folder_path())=='V2/City/RearTerraces':
   ident=a.get_actor_label().split(' · ')[-1].title();mat=u.load_asset(ROOT+'/City/M_Lit_'+ident+'_Glass');assert mat,ident
   for c in a.get_components_by_class(u.StaticMeshComponent):c.set_material(0,mat)
 for a in list(actors.get_all_level_actors()):
  if str(a.get_folder_path())==GROUP:actors.destroy_actor(a)
 offset=[v*100 for v in basin_mood.profile()['terrace_offset_m']]
 def spawn(label,mesh,mat,loc,scale=(1,1,1),pitch=0,yaw=0):
  a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*loc),u.Rotator(pitch=pitch,yaw=yaw,roll=0));a.set_actor_label(label);a.set_folder_path(GROUP);a.tags=['RainCityV2','AtmospherePolish']
  c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,mat);c.set_cast_shadow(False);c.set_collision_profile_name('NoCollision');a.set_actor_scale3d(u.Vector(*scale));return a
 # Soft low-lying curtains are real depth-tested world geometry, not a screen overlay.
 mist=material('M_LowBasinMist','return float3(.35,.53,.61);',
  'float2 q=(UV-.5)*2;float shape=pow(saturate(1-dot(q,q)),2);float w=.65+.22*sin(UV.y*17+sin(UV.x*9)+T*.008)+.13*sin(UV.y*31-UV.x*11-T*.005);return shape*w*'+str(cfg['mist_opacity'])+';',translucent=True,depth_fade=14000)
 plane=u.load_asset('/Engine/BasicShapes/Plane')
 mist_rows=[(1800,-1150,-630,650,2400),(2450,1300,-510,750,2900),(3250,-1700,-380,800,2600),(3700,1900,-350,850,3100),(4800,-2100,-80,1000,2700),(5200,1450,50,1100,3300),(6200,-900,180,1200,3200),(7100,2200,320,1300,3500)]
 for i,(x,y,z,h,w) in enumerate(mist_rows):spawn('Basin mist · '+str(i+1),plane,mist,(x*100,y*100,z*100),(h,w,1),90,math.degrees(math.atan2(y,x-200)))
 # Light diffusion is restrained bloom plus stronger selected signs/accents above.
 posts=[]
 for a in actors.get_all_level_actors():
  if isinstance(a,u.PostProcessVolume) and a.get_actor_label()=='Stable exposure':
   settings=a.settings
   for key,value in {'override_bloom_intensity':True,'bloom_intensity':cfg['bloom_intensity'],'override_bloom_threshold':True,'bloom_threshold':cfg['bloom_threshold']}.items():settings.set_editor_property(key,value)
   a.settings=settings;posts.append(a.get_actor_label())
 assert len(posts)==1,posts
 # Surface-based reflections on the river: slow broad colored trails broken by small ripples.
 water=material('M_SlateRiverWeather',basin_mood.ground_haze()+'''
float wave=sin(P.x*.0018+P.y*.0011-T*.38)+.45*sin(P.x*.004-P.y*.002-T*.65);
float broken=.25+.75*pow(saturate(.5+.5*sin(P.x*.004+wave*1.5-T*.85)),4);
float cyan=exp(-pow((P.y+15000+wave*900)/60000,2));
float red=exp(-pow((P.y+228000+wave*700)/42000,2));
float amber=pow(saturate(.5+.5*sin(P.y*.000065)),10)*.30;
float3 reflection=float3(.07,.53,.69)*cyan+float3(.47,.055,.045)*red+float3(.55,.25,.07)*amber;
return ground*.70+reflection*broken*.65;
''')
 water_slots=0
 for a in actors.get_all_level_actors():
  if str(a.get_folder_path())=='V2/City/Water':
   for c in a.get_components_by_class(u.StaticMeshComponent):c.set_material(0,water);water_slots+=1
 assert water_slots>0
 rain=material('M_DepthRain','return lerp(float3(.26,.39,.48),float3(.14,.23,.30),C.b)*(.3+C.g*.7)*'+str(cfg['rain_gain'])+';',
  'return pow(saturate(1-abs(UV.x-.5)*2),.5)*sin(UV.y*3.14159)*.78;',
  'float a=frac(T*'+str(cfg['rain_speed'])+'*(.68-C.b*.14)+C.r);return float3(-32*a,8*sin(T*.08)*a,700-1250*a);')
 drips=material('M_EaveDrops','return float3(.40,.44,.45)*C.g;',
  'return sin(UV.y*3.14159)*saturate(1-abs(UV.x-.5)*2)*.5;',
  'float a=frac(T*.62+C.r);return float3(-5*a,0,-470*a*a);')
 splash=material('M_RainImpactRings','return float3(.17,.24,.28);',
  'float a=frac(T*.65+C.r);float r=length((UV-.5)*2);float ring=exp(-pow((r-a*.85)/.055,2));return ring*(1-a)*(1-a)*.40;')
 for name,label,mat in [('SM_RainDepthLayers','Rain depth layers',rain),('SM_EaveDrips','Canopy edge drips',drips),('SM_RainSplashes','Rain impact rings',splash)]:spawn(label,weather_mesh(name),mat,offset)
 for a in actors.get_all_level_actors():
  if str(a.get_folder_path())=='Atmosphere' and a.get_actor_label().startswith('Rain '):a.static_mesh_component.set_visibility(False)
 # Independent wet variants preserve the prior map and reuse existing 4K texture assets.
 import stone_texture,wood_texture
 importlib.reload(stone_texture);importlib.reload(wood_texture)
 stone_maps={k:u.load_asset('/Game/Retreat/V2/Terrazzo003/Textures/Terrazzo003_4K_PNG_'+k) for k in ['Color','NormalDX','Roughness']}
 wood_maps={k:u.load_asset('/Game/Retreat/V2/Wood067/Textures/Wood067_4K_PNG_'+k) for k in ['Color','NormalDX','Roughness']}
 stone_texture.ROOT=ROOT+'/WetStone';wood_texture.ROOT=ROOT+'/WetWood'
 for root in [stone_texture.ROOT,wood_texture.ROOT]:assets.make_directory(root+'/Materials')
 wetstone=stone_texture.make_material('Exposed',stone_maps,wet=True);wetwood=wood_texture.make_material('Deck',wood_maps,wet=True)
 wetcounts={'apron':0,'deck':0}
 for a in actors.get_all_level_actors():
  for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
   if a.get_actor_label()=='Wood067 · Deck':c.set_material(0,wetwood);wetcounts['deck']+=c.get_instance_count()
   elif str(a.get_folder_path())=='V2/Platform':
    for i in range(c.get_num_materials()):
     old=c.get_material(i)
     if old and old.get_name()=='M_Terrazzo003_Exposed':c.set_material(i,wetstone);wetcounts['apron']+=c.get_instance_count()
 assert wetcounts=={'apron':1,'deck':17},wetcounts
 assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
 report.update(ok=True,mist_layers=len(mist_rows),rain_drops=2100,eave_drips=90,splash_cards=120,weather_actors=11,wet_instances=wetcounts,water_components=water_slots,bloom_intensity=cfg['bloom_intensity'],exposure_changed=False,dynamic_lights_added=0,volumetric_fog_enabled=False,headset_performance_measured=False)
 (P/'Validation/atmosphere_polish.json').write_text(json.dumps(report,indent=2));return report

if __name__=='__main__':
 try:apply()
 except Exception:
  (P/'Validation/atmosphere_polish.json').write_text(json.dumps({'ok':False,'error':traceback.format_exc()},indent=2));raise
