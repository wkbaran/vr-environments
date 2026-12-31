import unreal as u
def rgb(r,g,b,a=255):
 return u.Color(r=r,g=g,b=b,a=a)
def fit_window_shadow(c):
 # At the tea table the default offset pushes the inside of each cup's
 # shadow beyond the cloth. Keep enough slope bias for the grazing rays.
 c.set_editor_property('shadow_bias',.22)
 c.set_editor_property('shadow_slope_bias',.26)

def light(env):
 p=env['present'];prop=env['prop']
 def locate(label,cls,xyz,rot,tags=()):
  a=env['at'](label,cls,xyz,rot,tags)
  a.set_actor_location(u.Vector(*xyz),False,True)
  a.set_actor_rotation(u.Rotator(roll=rot[0],pitch=rot[1],yaw=rot[2]),False)
  return a
 sun=p['XP | Morning']
 sun.set_actor_rotation(u.Rotator(pitch=-72,yaw=216,roll=0),False)
 lc=sun.get_component_by_class(u.DirectionalLightComponent)
 prop(lc,atmosphere_sun_disk_color_scale=u.LinearColor(0.,0.,0.,1.),cast_cloud_shadows=False,intensity=12.8,light_source_angle=3.5,indirect_lighting_intensity=1.03,light_color=rgb(235,244,255,255))
 vc=p['XP | Cumulus'].get_component_by_class(u.VolumetricCloudComponent)
 prop(vc,layer_bottom_altitude=2.15,layer_height=5.,view_sample_count_scale=10.,shadow_view_sample_count_scale=3.5,tracing_max_distance=110.,shadow_tracing_distance=3.6,sky_light_cloud_bottom_occlusion=.08,use_per_sample_atmospheric_light_transmittance=True,reflection_view_sample_count_scale_value=1.,shadow_reflection_view_sample_count_scale_value=1.,stop_tracing_transmittance_threshold=.005)
 prop(p['XP | Atmosphere'].get_component_by_class(u.SkyAtmosphereComponent),mie_scattering_scale=.012,mie_exponential_distribution=4.03,mie_anisotropy=.78)
 sk=p['XP | Skylight'].get_component_by_class(u.SkyLightComponent)
 prop(sk,real_time_capture=False,intensity=1.69,light_color=rgb(255,244,233,255))
 for label,xyz,rot,w,h,power,tint in [
 ('Window daylight',(308,35,246),(0,-21,180),238,105,375,(249,245,240)),
 ('Flight deck daylight',(63,-1377,189),(0,-4,135),582,166,147,(207,226,255)),
 ('Pool bounce',(225,-17,25),(0,73,178),421,93,11,(151,203,255)),
 ('Linen bounce',(-154,12,103),(0,62,1),306,68,0,(255,224,191))]:
  a=locate(label,u.RectLight,xyz,rot)
  c=a.get_component_by_class(u.RectLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE)
  prop(c,source_width=w,source_height=h,intensity_units=u.LightUnits.LUMENS,intensity=float(power),light_color=rgb(*tint,255),attenuation_radius=758.,cast_shadows=label=="Window daylight",specular_scale=.065)
  if label=='Window daylight':fit_window_shadow(c)
 # Aim below the trim. Keep legacy helper actors inert on rebuilds.
 for j in range(-10,6):
  y=j*145-45
  if j%2 and -5<=j<5:
   c=p['XP | Cabin bulb '+str(j)].get_component_by_class(u.PointLightComponent)
   p['XP | Cabin bulb '+str(j)].set_actor_location(u.Vector(-115.5,y,401),False,True)
   prop(c,cast_shadows=False,intensity=0.,attenuation_radius=63.,light_color=rgb(255,167,105))
  a=locate('Downlight '+str(j),u.SpotLight,(-115.5,y,395),(0,-78,176 if j%2 else 5),['CabinLight'])
  c=a.get_component_by_class(u.SpotLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE)
  prop(c,intensity_units=u.LightUnits.LUMENS,intensity=30. if j%2 else 21.,light_color=rgb(255,182,119,255),source_radius=2.,inner_cone_angle=13.,outer_cone_angle=32.,attenuation_radius=498.,cast_shadows=False)
 def strip(label,xyz,rot,w,h,pow,color,extent):
  a=locate(label,u.RectLight,xyz,rot,['CabinLight'])
  c=a.get_component_by_class(u.RectLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE)
  prop(c,source_width=w,source_height=h,intensity_units=u.LightUnits.LUMENS,intensity=pow,light_color=rgb(*color,255),attenuation_radius=extent,cast_shadows=False)
 for j in [-10,-8,-6,-4,-2,0,2,4]:
  strip('Canopy '+str(j),(140,j*145+27.5,402),(0,-89,90),83.,83.,14.,(142,201,255),348.)
 for j in [-10,-9,-8,-7,-6,-5,-3,-2,-1,0,1,3,4,5]:
  strip('Toe kick '+str(j),(-389,j*145-45,7),(0,-18,0),75.,2.,.68,(255,165,96),106.)
 for side in [-1,1]:
  strip('Waterline '+str(side),(282,side*309,24),(0,-28,180),19.,2.,1.18,(255,211,155),102.)
  strip('Instrument glow '+str(side),(5+side*50,-1319+side*50,104),(0,-19,135),97.,17.,1.1,(84,199,255),134.)
 for j in [-4,2]:
  y=j*145-45
  for k in range(4):
   strip('Passage '+str(j)+' '+str(k),(-402-k*82.4,y,216),(0,-88,0),64.,9.,4.2,(135,199,255) if k else (255,193,141),244.)
  strip('Gallery light '+str(j),(-394,y,164),(0,6,0),120.,183.,28.,(156,200,255),406.)
 for j in [-11,-7,-3,1,5]:
  strip('Deck reflection '+str(j),(-40,j*118,12),(0,89,0),221.,348.,23.,(191,213,241),505.)
 strip('Hatch light',(-46,721,248),(0,-58,-90),150.,12.,9.,(157,210,255),301.)
 for actor in p.values():
  if actor.get_actor_label().startswith('XP | Toe kick '):
   prop(actor.get_component_by_class(u.RectLightComponent),cast_shadows=False)
 pp=p['XP | Eye adaptation']
 st=pp.get_editor_property('settings')
 prop(st,auto_exposure_bias=-.47,bloom_intensity=.38,
      override_dynamic_global_illumination_method=True,dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.NONE,
      override_reflection_method=True,reflection_method=u.ReflectionMethod.LUMEN,
      override_lumen_ray_lighting_mode=True,lumen_ray_lighting_mode=u.LumenRayLightingModeOverride.HIT_LIGHTING_FOR_REFLECTIONS,
      override_lumen_max_roughness_to_trace_reflections=True,lumen_max_roughness_to_trace_reflections=.07,
      override_lumen_front_layer_translucency_reflections=True,lumen_front_layer_translucency_reflections=False,
      override_lumen_reflection_quality=True,lumen_reflection_quality=1.,
      override_lumen_final_gather_quality=False,override_lumen_scene_detail=False,override_lumen_scene_lighting_quality=False,
      override_ambient_occlusion_intensity=True,ambient_occlusion_intensity=.83,
      override_ambient_occlusion_radius=True,ambient_occlusion_radius=54.,
      override_ambient_occlusion_quality=True,ambient_occlusion_quality=55.,
      override_lumen_max_reflection_bounces=True,lumen_max_reflection_bounces=1)
 prop(pp,settings=st)
 strip('Bridge header',(20,-1334,236),(0,37,-45),400.,40.,25.,(181,206,236),226.)
 for j in [-10,-8,-6,-4,-2,0,2,4]:
  strip('Skylight rim '+str(j),(140,j*145+27.5,377),(0,89,90),74.,74.,0.,(128,196,255),106.)
  strip('Lamp rim '+str(j),(-115.5,j*145-45,373),(0,89,90),69.,17.,0.,(255,181,122),97.)
 strip('Plotter glow',(-76,-529,84),(0,86,90),65.,137.,5.,(95,185,239),180.)
 strip('Forward bay',(-251,-1470,212),(0,24,-90),236.,97.,52.,(165,206,242),326.)
 strip('Vault fill',(-291,-244,188),(0,61,176),550.,160.,78.,(196,216,239),510.)
