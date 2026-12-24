"""Xpedition UE editor only. Loading defines the tools without changing the map.
See HANDOFF.md for bake settings, backups and preview views.
"""
import unreal as u
import runpy
from pathlib import Path
project=Path(u.Paths.project_dir())
assert project.name=='Xpedition'
env=runpy.run_path(str(project/'Tools/place.py'))
w=env['world']
p=env['present']
prop=env['prop']
vc=p['XP | Cumulus'].get_component_by_class(u.VolumetricCloudComponent)
sk=p['XP | Skylight'].get_component_by_class(u.SkyLightComponent)
def cmd(s):
 u.SystemLibrary.execute_console_command(w,s)
def freeze():
 import re
 root='/Game/Xpedition/'
 sky=root+'Sky/'
 E=u.EditorAssetLibrary
 M=u.MaterialEditingLibrary
 source=root+'Surfaces/M_CloudSea'
 still=sky+'M_DaylightSource'
 if not E.does_asset_exist(still):
  m=E.duplicate_asset(source,still)
  assert m
 else:m=u.load_asset(still)
 nodes=[u.find_object(m,'MaterialExpressionCustom_'+str(i)) for i in range(200)]
 n=0
 for node in nodes:
  if not node:continue
  raw=node.get_editor_property('code')
  if 'float3 r=p+' in raw:
   prop(node,code=re.sub(r'\bT\b','(4.0)',raw))
   n+=1
 assert n==2
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 assert not M.get_material_error_expressions(m)
 return m
import math
R=u.RenderingLibrary
E=u.EditorAssetLibrary
sky='/Game/Xpedition/Sky/'
faces={'East':(0,0),'South':(0,90),'West':(0,180),'North':(0,-90),'Up':(90,0),'Down':(-90,0)}
def bake(name,size=None,frames=10,save=True,replace=False):
 size=size or {'Up':1024,'Down':1536}.get(name,2048)
 existing=E.does_asset_exist(sky+'T_Drift'+name)
 assert not save or not existing or replace,'Pass replace=True only after backing up the sky textures.'
 previous={k:vc.get_editor_property(k) for k in ['visible','hidden_in_game']}
 pitch,yaw=faces[name]
 src=vc.get_editor_property('material')
 m=u.load_asset(sky+'M_DaylightSource')
 assert m and not u.MaterialEditingLibrary.get_material_error_expressions(m)
 rt=R.create_render_target2d(w,size,size,u.TextureRenderTargetFormat.RTF_RGBA16F)
 actor=env['actor']
 a=actor.spawn_actor_from_class(u.SceneCapture2D,u.Vector(0,0,130),u.Rotator(pitch=pitch,yaw=yaw,roll=0),transient=True)
 changes={'r.AntiAliasingMethod':2,'r.VolumetricCloud.ViewRaySampleMaxCount':960,'r.VolumetricCloud.Shadow.ViewRaySampleMaxCount':35,'r.VolumetricCloud.StepSizeOnZeroConservativeDensity':1,'r.Tonemapper.Sharpen':0,'r.BloomQuality':0}
 initial={k:u.SystemLibrary.get_console_variable_float_value(k) for k in changes}
 try:
  for k,v in changes.items():cmd(k+' '+str(v))
  prop(vc,visible=True,hidden_in_game=False)
  vc.set_material(m)
  c=a.get_component_by_class(u.SceneCaptureComponent2D)
  prop(c,always_persist_rendering_state=True,capture_every_frame=False,capture_on_movement=False,capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_HDR,fov_angle=math.degrees(2*math.atan(1.035)),texture_target=rt)
  local=c.get_editor_property('post_process_settings')
  prop(local,override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_bias=True,auto_exposure_bias=0.,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_vignette_intensity=True,vignette_intensity=0.,override_bloom_intensity=True,bloom_intensity=0.)
  prop(c,post_process_settings=local,post_process_blend_weight=1.)
  for v in p.values():
   if v.get_component_by_class(u.StaticMeshComponent):c.hide_actor_components(v)
  for i in range(frames):c.capture_scene()
  data=[list(map(lambda k:round(getattr(color,k),3),'rgb')) for color in [R.read_render_target_raw_pixel(w,rt,size//2,int(y*size),False) for y in (.25,.55,.75,.90)]]
  if save:
   if existing:
    tx=u.load_asset(sky+'T_Drift'+name)
    R.convert_render_target_to_texture2d_editor_only(w,rt,tx)
   else:tx=R.render_target_create_static_texture2d_editor_only(rt,sky+'T_Drift'+name,u.TextureCompressionSettings.TC_HDR_COMPRESSED,u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
   assert tx and tx.get_name()=='T_Drift'+name
   prop(tx,compression_settings=u.TextureCompressionSettings.TC_HDR_COMPRESSED,mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE,srgb=False,never_stream=True,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP)
   assert E.save_loaded_asset(tx,False)
  return name,data
 finally:
  actor.destroy_actor(a)
  vc.set_material(src)
  prop(vc,**previous)
  R.release_render_target2d(rt)
  for k,v in initial.items():cmd(k+' '+str(v))

shader="""// Camera-relative direction and a world-space observer offset in km.
float3 ray=normalize(-Eye);
float3 origin=(Observer-float3(0.,0.,130.))*.00001;
float dip=saturate(-ray.z);
float3 result=0.;
float2 pix=abs(ddx(ray.xy))+abs(ddy(ray.xy));
// Distant banks need a wider filter than the nearby crowns. Preserve detail in the near layer.
float sampleSpan=1000.*max(max(pix.x,pix.y),abs(ddx(ray.z))+abs(ddy(ray.z)));
float horizon=1.-smoothstep(.022,.17,abs(ray.z));
float lod=clamp(log2(max(.001,sampleSpan))+.02+.62*horizon,.08+1.08*horizon,3.8);
float skyStill=smoothstep(-.016,.002,ray.z);
float middle=smoothstep(.076,.117,dip);
float front=smoothstep(.30,.383,dip);
// Feather adjacent projections in the extra 3.5% overscan around each face.
[unroll] for(int layer=-1;layer<3;layer++){
 float weight=layer<0?skyStill:layer==0?1.-middle-skyStill:(layer==1?middle-front:front);
 [branch] if(weight>.0001){
  float speed=layer<0?0.:(layer==0?.00080:(layer==1?.00275:.00565));
  float ang=T*(1.5*speed);
  float si,co; sincos(ang,si,co);
  float dist=layer<0?10000.:(layer==0?23.:(layer==1?8.2:3.35));
  float3 D=normalize(ray+origin/dist);
  D.xy=float2(co*D.x-si*D.y,si*D.x+co*D.y);
  float3 a=abs(D);
  float peak=max(a.x,max(a.y,a.z));
  float3 wgt=smoothstep(.968,1.,a/peak);
  wgt/=dot(wgt,float3(1.,1.,1.));
  float3 col=0.;
  [branch] if(wgt.x>0.){
   float2 uv=.5+float2(sign(D.x)*D.y,-D.z)*(.5/1.035/a.x);
   if(D.x>0.)col+=wgt.x*Texture2DSampleLevel(East,EastSampler,uv,lod).rgb;
   else col+=wgt.x*Texture2DSampleLevel(West,WestSampler,uv,lod).rgb;
  }
  [branch] if(wgt.y>0.){
   float2 uv=.5+float2(-sign(D.y)*D.x,-D.z)*(.5/1.035/a.y);
   if(D.y>0.)col+=wgt.y*Texture2DSampleLevel(South,SouthSampler,uv,lod).rgb;
   else col+=wgt.y*Texture2DSampleLevel(North,NorthSampler,uv,lod).rgb;
  }
  [branch] if(wgt.z>0.){
   float2 uv=.5+float2(D.y,sign(D.z)*D.x)*(.5/1.035/a.z);
   if(D.z>0.)col+=wgt.z*Texture2DSampleLevel(Up,UpSampler,uv,lod).rgb;
   else col+=wgt.z*Texture2DSampleLevel(Down,DownSampler,uv,lod).rgb;
  }
  result+=col*weight;
 }
}
// The overhead sun is outside the window. Keep the horizon free of a fixed hotspot.
float bank=smoothstep(.012,.09,dip);
float bright=smoothstep(.40,.73,result.r);
float3 relief=lerp(result*float3(.98,.955,.925),result*float3(1.32,1.19,1.05),bright);
return lerp(result,relief,bank);"""
def build():
 code=runpy.run_path(str(project/'Tools/surfaces.py'))
 mat=code['material']('DriftingSky')
 prop(mat,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True,is_sky=True)
 inputs={'Eye':'CameraVectorWS','Observer':'CameraPositionWS','T':'Time'}
 for i,k in enumerate(['East','South','West','North','Up','Down']):
  inputs[k]=code['add'](mat,'TextureObject',-1060,660+i*234,texture=u.load_asset(sky+'T_Drift'+k),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 code['custom'](mat,shader,inputs,'EMISSIVE_COLOR')
 code['finish'](mat)
 return mat
def install():
 mat=u.load_asset('/Game/Xpedition/Surfaces/M_DriftingSky')
 assert mat and not u.MaterialEditingLibrary.get_material_error_expressions(mat)
 a=env['at']('Drifting sky',u.StaticMeshActor,(0,0,130))
 c=a.get_component_by_class(u.StaticMeshComponent)
 if not c.get_editor_property('static_mesh'):
  c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Sphere'))
 c.set_material(0,mat)
 prop(c,cast_shadow=False,visible_in_ray_tracing=False,affect_distance_field_lighting=False,affect_dynamic_indirect_lighting=False,receives_decals=False,can_ever_affect_navigation=False)
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 a.set_actor_enable_collision(False)
 a.set_actor_scale3d(u.Vector(800.,800.,800.))
 prop(sk,sky_distance_threshold=20000.,real_time_capture=False)
 prop(vc,visible=False,hidden_in_game=True)
 prop(c,visible=True,hidden_in_game=False)
 sk.recapture_sky()
 return str(c.get_material(0))

def use_volume():
 """Return to the live volume without removing the baked assets."""
 a=p.get('XP | Drifting sky')
 if a:prop(a.get_component_by_class(u.StaticMeshComponent),visible=False,hidden_in_game=True)
 prop(vc,visible=True,hidden_in_game=False)
 prop(sk,sky_distance_threshold=150000.,real_time_capture=False)
 sk.recapture_sky()
