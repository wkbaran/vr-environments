import unreal as u
import runpy,json
from pathlib import Path
root=Path(u.Paths.project_dir())
assert root.name=='Xpedition'
actor=u.get_editor_subsystem(u.EditorActorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().split('.')[0]=='/Game/Xpedition/L_Xpedition'
assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
present={a.get_actor_label():a for a in actor.get_all_level_actors()}
def prop(x,**kw):
 for k,v in kw.items():x.set_editor_property(k,v)
 return x
def at(name,cls,p=(0,0,0),r=(0,0,0),tags=()):
 label='XP | '+name
 a=present.get(label)
 if not a:
  a=actor.spawn_actor_from_class(cls,u.Vector(*p),u.Rotator(roll=r[0],pitch=r[1],yaw=r[2]))
  assert a,name
  a.set_actor_label(label);present[label]=a
 prop(a,tags=['Xpedition',*tags])
 return a
def ship(key,i='',p=(0,0,0),rot=(0,0,0),shade=None):
 loose=key=='Bolster'
 a=at(key+str(i),u.StaticMeshActor,p,rot,['LoosePillow'] if loose else [])
 c=a.get_component_by_class(u.StaticMeshComponent)
 mesh_key='SeamTrimmed' if key=='Seam' and u.EditorAssetLibrary.does_asset_exist('/Game/Xpedition/Ship/SM_SeamTrimmed') else key
 mesh=u.load_asset('/Game/Xpedition/Ship/SM_'+mesh_key);m=u.load_asset('/Game/Xpedition/Surfaces/M_'+(shade or key))
 assert mesh and m,key
 c.set_mobility(u.ComponentMobility.MOVABLE if loose else u.ComponentMobility.STATIC)
 if key in ('Water','Tea'):
  prop(c,disallow_nanite=True)
  ns=mesh.get_editor_property('nanite_settings')
  if ns.get_editor_property('enabled'):
   prop(ns,enabled=False)
   prop(mesh,nanite_settings=ns)
   assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
 c.set_static_mesh(mesh);c.set_material(0,m)
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 return a
# Keep the seated 76-inch span open. Match the five sewn throws in cabin.py.
throws={2:(-74,-204,74),3:(-68,204,-79),4:(12,206,-101),5:(5,-202,105),9:(-159,129,-7)}
def furniture():
 for i,(x,y,yaw) in throws.items():
  a=ship('Bolster',i,(x,y,65.4+.52*((i*5)%3)),((i*13%31-15)*.61,16+i*11%18,yaw),'Sage' if i%3 else 'Linen')
  a.set_actor_scale3d(u.Vector(1.+.035*((i*7)%3-1),.91+.04*((i*3)%5),.95+.035*((i*7)%4)))
  a.set_actor_location(u.Vector(x,y,65.4+.52*((i*5)%3)),False,True)
  a.set_actor_rotation(u.Rotator(roll=(i*13%31-15)*.61,pitch=16+i*11%18,yaw=yaw),False)
 at('Home',u.PlayerStart,(-148,0,3))
def sky():
 sun=at('Morning',u.DirectionalLight,(0,0,380),(0,-21,154))
 lc=sun.get_component_by_class(u.DirectionalLightComponent);lc.set_mobility(u.ComponentMobility.MOVABLE)
 prop(lc,intensity=8.0,atmosphere_sun_light=True,light_color=u.Color(255,235,212,255),light_source_angle=1.4,cast_cloud_shadows=True)
 sky=at('Atmosphere',u.SkyAtmosphere,(0,0,-630000))
 ac=sky.get_component_by_class(u.SkyAtmosphereComponent)
 prop(ac,transform_mode=u.SkyAtmosphereTransformMode.PLANET_TOP_AT_COMPONENT_TRANSFORM)
 cloud=at('Cumulus',u.VolumetricCloud,(0,0,0))
 vc=cloud.get_component_by_class(u.VolumetricCloudComponent)
 prop(vc,layer_bottom_altitude=2.7,layer_height=3.22,tracing_start_max_distance=350.,tracing_max_distance=180.,view_sample_count_scale=4.,shadow_view_sample_count_scale=2.)
 sk=at('Skylight',u.SkyLight,(0,0,345))
 sc=sk.get_component_by_class(u.SkyLightComponent);sc.set_mobility(u.ComponentMobility.MOVABLE)
 prop(sc,intensity=1.23,real_time_capture=True)
 pp=at('Eye adaptation',u.PostProcessVolume)
 st=pp.get_editor_property('settings')
 prop(st,override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=-.52,override_bloom_intensity=True,bloom_intensity=.21,override_vignette_intensity=True,vignette_intensity=.03)
 prop(pp,unbound=True,settings=st)
 for j in range(-5,5,2):
  a=at('Cabin bulb '+str(j),u.PointLight,(-74.5,j*104+3,251),tags=['CabinLight'])
  c=a.get_component_by_class(u.PointLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE)
  prop(c,intensity=13.,intensity_units=u.LightUnits.LUMENS,light_color=u.Color(255,196,132,255),source_radius=6.,attenuation_radius=274.)
def sounds():
 # Keep the pool and optional music. Replace the two original cabin loops.
 for old in ('Engines','Air'):
  label='XP | Sound '+old
  if label in present:
   obj=present[label]
   assert isinstance(obj,u.AmbientSound) and obj.get_component_by_class(u.AudioComponent).get_editor_property('sound').get_name()=='A_'+old
   assert actor.destroy_actor(obj)
   del present[label]
 for key,xyz,gain in [('Water',(227,0,17),.57),('Music',(0,0,150),.39)]:
  wave=u.load_asset('/Game/Xpedition/Audio/A_'+key)
  assert wave and wave.get_editor_property('looping')
  a=at('Sound '+key,u.AmbientSound,xyz)
  c=a.get_component_by_class(u.AudioComponent)
  c.set_sound(wave)
  prop(c,volume_multiplier=gain,auto_activate=False)
  if key=='Water':
   att=c.get_editor_property('attenuation_overrides')
   prop(att,attenuation_shape_extents=u.Vector(218,0,0),falloff_distance=610.,spatialize=True,attenuate=True)
   prop(c,override_attenuation=True,attenuation_overrides=att)

 # Sidereal ship mix. All coordinates are local to this cabin.
 def sound(src,xyz,gain,inner):
  snd=u.load_asset('/Game/Xpedition/Audio/A_'+src)
  assert snd,src
  o=at('Sound '+src,u.AmbientSound,xyz)
  o.set_actor_location(u.Vector(*xyz),False,True)
  c=o.get_component_by_class(u.AudioComponent)
  c.set_mobility(u.ComponentMobility.MOVABLE)
  c.set_sound(snd)
  prop(c,auto_activate=False,volume_multiplier=gain,allow_spatialization=inner>0,override_attenuation=True)
  att=c.get_editor_property('attenuation_overrides')
  prop(att,attenuate=inner>0,spatialize=inner>0,attenuation_shape=u.AttenuationShape.SPHERE,attenuation_shape_extents=u.Vector(inner,0,0),falloff_distance=900.,distance_algorithm=u.AttenuationDistanceModel.LINEAR)
  prop(c,attenuation_overrides=att)
 sound('Brown',(0,0,32),.85,0)
 sound('Thrum',(-370,-12,-205),.85,430)
 sound('Supply',(95,-228,281),.55,206)
 sound('Return',(-147,236,288),.55,180)
 for i,p in enumerate([(-311,174,187),(208,-183,74),(-193,-264,288),(191,166,225),(-161,224,18),(43,-261,142)]):
  sound('Flex'+str(i+1),p,.53,188)
