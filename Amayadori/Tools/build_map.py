"""UE 5.9 Python commandlet. Only generate in a clean staging project."""
import unreal as u
import json
from pathlib import Path
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
root=Path(__file__).resolve().parents[1]
assert project==root/'Saved/Probe',project
base='/Game/Amayadori/'
out=root/'Saved/Exchange'
scene=json.loads((out/'scene.json').read_text())
layout=json.loads((root/'Planning/layout.json').read_text())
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
tex={}
for n in ['shrub_04_diff_4k','shrub_04_alpha_4k','fern_02_diff_4k','fern_02_alpha_4k','T_Walnut_C','T_Flax_C','T_Twill_C','tree_bark_03_diff_4k']:
 path=next((root/'Saved/SourceReview').rglob(n+'.*'))
 t=asset(path,'Textures')
 assert isinstance(t,u.Texture2D)
 if 'alpha' in n:prop(t,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
 if n in ('T_Flax_C','T_Twill_C'):
  prop(t,compression_settings=u.TextureCompressionSettings.TC_BC7,srgb=True,never_stream=False)
  prop(t,power_of_two_mode=u.TexturePowerOfTwoSetting.RESIZE_TO_SPECIFIC_RESOLUTION,resize_during_build_x=4096,resize_during_build_y=4096)
 prop(t,max_texture_size=4096)
 assert E.save_loaded_asset(t,False)
 tex[n]=t
print('AMAYA IMPORTED',len(meshes),len(tex))
M=u.MaterialEditingLibrary
P=u.MaterialProperty
def node(m,kind,x,y,**kw):
 return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y),**kw)
def plug(src,dest,port,pin=''):
 assert M.connect_material_expressions(src,pin,dest,port),port
def send(n,port,pin=''):
 assert M.connect_material_property(n,pin,getattr(P,'MP_'+port)),port
def surface(key,color):
 folder=base+'Materials'
 name='M_'+key
 path=folder+'/'+name
 m=u.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(m)
 def rgb(c):return node(m,'Constant3Vector',-670,30,constant=u.LinearColor(*c,1))
 def sample(k,y):
  return node(m,'TextureSample',-900,y,texture=tex[k],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS if 'alpha' in k else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
 plant={'Shrub':'shrub_04','Fern':'fern_02'}.get(key)
 swatch={'Timber':'T_Walnut_C','Ebony':'T_Walnut_C','Linen':'T_Flax_C','Throw':'T_Twill_C','Bark':'tree_bark_03_diff_4k'}.get(key)
 if plant:
  prop(m,blend_mode=u.BlendMode.BLEND_MASKED,two_sided=True,opacity_mask_clip_value=.42)
  send(sample(plant+'_alpha_4k',140),'OPACITY_MASK','R')
  n=sample(plant+'_diff_4k',-220)
 elif swatch:
  n=node(m,'Multiply',-300,0)
  plug(sample(swatch,-250),n,'A','RGB')
  plug(rgb([min(1,c*3.3) for c in color]),n,'B')
 else:n=rgb(color)
 if key in ('Crown','Throw'):prop(m,two_sided=True)
 if key in ('Glow','Sky'):
  prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
  if key=='Glow':prop(n,constant=u.LinearColor(5,2.13,.6,1))
  send(n,'EMISSIVE_COLOR')
 else:
  send(n,'BASE_COLOR','RGB' if plant else '')
  send(node(m,'Constant',-300,245,r=.38 if plant or key=='Ceramic' else .74),'ROUGHNESS')
  if key=='Paper':send(node(m,'Constant3Vector',-300,400,constant=u.LinearColor(.27,.114,.037,1)),'EMISSIVE_COLOR')
 # Compile on first load with an active renderer.
 assert E.save_loaded_asset(m,False)
 return m
mats={k:surface(k,v) for k,v in dict(scene['materials'],Fern=[],Shrub=[]).items()}
print('AMAYA MATERIALS',len(mats))
F=u.EditorLoadingAndSavingUtils
world=F.new_blank_map(False)
assert world
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
def spawn(cls,label,pos=(0,0,0),yaw=0,pitch=0):
 a=actors.spawn_actor_from_class(cls,u.Vector(*pos),u.Rotator(yaw=yaw,pitch=pitch,roll=0))
 assert a,label
 a.set_actor_label('Amayadori | '+label)
 return a
def shape(key,pos=(0,0,0),yaw=0,scale=1,idx=''):
 a=spawn(u.StaticMeshActor,key+str(idx),pos,yaw)
 a.set_actor_scale3d(u.Vector(scale,scale,scale))
 c=a.get_component_by_class(u.StaticMeshComponent)
 c.set_static_mesh(meshes[key])
 c.set_material(0,mats[key[:-1] if idx!='' else key])
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 if key in ('Glow','Sky') or idx!='':prop(c,cast_shadow=False)
for key in scene['materials']:shape(key)
for i,(key,x,y,z,yaw,s) in enumerate(scene['plants']):shape(key,(x,y,z),yaw,s,i)
print('AMAYA GEOMETRY')
for label,p,power,radius,color in [
 ('Sill lantern',(-12,-207,79),9,219,(255,171,92)),
 ('Paper lamp',(-80,255,102),21,297,(255,165,87)),
 ('Window spill',(-26,-38,196),63,544,(132,182,231)),
 ('Wet foliage',(157,31,250),108,623,(126,181,221)),
 ('Understory',(626,-190,338),264,1190,(126,183,208))]:
 a=spawn(u.PointLight,label,p)
 lc=a.get_component_by_class(u.PointLightComponent)
 lc.set_mobility(u.ComponentMobility.MOVABLE)
 prop(lc,intensity=power,intensity_units=u.LightUnits.LUMENS,light_color=u.Color(r=color[0],g=color[1],b=color[2],a=255),source_radius=8.,attenuation_radius=radius,cast_shadows=False)
 if label in ('Wet foliage','Understory','Window spill'):prop(lc,specular_scale=.22)
sun=spawn(u.DirectionalLight,'Cloud cover',(300,0,900),157,-47)
lc=sun.get_component_by_class(u.DirectionalLightComponent)
lc.set_mobility(u.ComponentMobility.MOVABLE)
prop(lc,intensity=0.69,light_color=u.Color(r=114,g=171,b=215,a=255),cast_shadows=True)
fog=spawn(u.ExponentialHeightFog,'Forest mist')
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
fc.set_fog_density(.235)
fc.set_fog_height_falloff(.06)
fc.set_fog_inscattering_color(u.LinearColor(.067,.127,.178,1))
fc.set_start_distance(246)
pp=spawn(u.PostProcessVolume,'Fixed exposure')
st=pp.get_editor_property('settings')
prop(st,override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=0.,override_bloom_intensity=True,bloom_intensity=.19,override_vignette_intensity=True,vignette_intensity=.06)
prop(pp,unbound=True,settings=st)
for name,v in layout['views'].items():
 cam=spawn(u.CameraActor,'View '+name,v['eye'],v['yaw'],v['pitch'])
 prop(cam.get_component_by_class(u.CameraComponent),field_of_view=90.,constrain_aspect_ratio=False)
 if name=='home':prop(cam,auto_activate_for_player=u.AutoReceiveInput.PLAYER0)
spawn(u.PlayerStart,'Home start',layout['views']['home']['eye'])
for label,p,power,radius,color in [('Linen bounce',(-220,-68,182),83,333,(211,204,194)),('Reading light bounce',(-118,183,156),38,232,(255,195,138))]:
 c=spawn(u.PointLight,label,p).get_component_by_class(u.PointLightComponent)
 c.set_mobility(u.ComponentMobility.MOVABLE)
 prop(c,intensity=power,intensity_units=u.LightUnits.LUMENS,light_color=u.Color(r=color[0],g=color[1],b=color[2],a=255),source_radius=28.,attenuation_radius=radius,cast_shadows=False,specular_scale=.14)
# Carry the stand around the left edge of the tea view.
for key in ['Bark','Crown']:
 o=spawn(u.StaticMeshActor,'West '+key,(360,-695,0),-74)
 c=o.get_component_by_class(u.StaticMeshComponent)
 c.set_static_mesh(meshes[key])
 c.set_material(0,mats[key])
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
for key in ['Bark','Crown']:
 o=spawn(u.StaticMeshActor,'East '+key,(360,695,0),74)
 c=o.get_component_by_class(u.StaticMeshComponent)
 c.set_static_mesh(meshes[key])
 c.set_material(0,mats[key])
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
assert F.save_map(world,layout['map'])
print('AMAYA SAVED',world.get_path_name(),len(actors.get_all_level_actors()))
