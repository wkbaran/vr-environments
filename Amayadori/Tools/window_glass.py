"""Bake an interior probe once in the open map, then install the window."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
fit=runpy.run_path(str(root/'Tools/fit_room.py'),run_name='glass')
a,get,A=fit['a'],fit['get'],fit['s']['A']
z=runpy.run_path(str(root/'Tools/storm_materials.py'),run_name='glass')
prop,node,send,h,plug,M,E,base,tools,surface,finish,rgba=[z[k] for k in 'prop node send h plug M E base tools surface finish rgba'.split()]
probe=base+'Textures/T_Room'
def bake():
 rt=prop(u.TextureRenderTargetCube(),size_x=512,hdr=True)
 actor=A.spawn_actor_from_class(u.SceneCaptureCube,u.Vector(-4,-32.5,146),transient=True)
 try:
  c=actor.get_component_by_class(u.SceneCaptureComponentCube)
  prop(c,capture_every_frame=False,capture_on_movement=False,capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR,texture_target=rt)
  for key in ('PaneRain','Window glass','Drizzle','Cascade'):
   if key in a:c.hide_actor_components(a[key])
  for o in a.values():
   if 'LoosePillow' in o.get_editor_property('tags'):c.hide_actor_components(o)
  c.capture_scene()
  if E.does_asset_exist(probe):
   cube=u.load_asset(probe)
   u.RenderingLibrary.convert_render_target_to_texture_cube_editor_only(actor,rt,cube)
  else:
   cube=u.RenderingLibrary.render_target_create_static_texture_cube_editor_only(rt,probe,u.TextureCompressionSettings.TC_HDR,u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
  assert cube and E.save_loaded_asset(cube,False)
  return cube
 finally:
  A.destroy_actor(actor)
def install():
 cube=u.load_asset(probe) if E.does_asset_exist(probe) else bake()
 mesh=fit['mesh'](root/'Saved/Storm/SM_WindowGlass.fbx','Meshes')
 m,_=surface('M_WindowGlass')
 for unused in _.values():M.delete_material_expression(m,unused)
 prop(m,two_sided=False,refraction_method=u.RefractionMode.RM_2D_OFFSET,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF,refraction_depth_bias=0.)
 P=node(m,'WorldPosition',-1650,0)
 V=node(m,'CameraVectorWS',-1650,260)
 level=node(m,'ScalarParameter',-780,360,parameter_name='Lanterns',default_value=1.)
 # Intersect the reflected ray with the room shell, then sample from the probe origin.
 ray=h(m,"""
 float3 D=float3(-abs(V.x),-V.y,-V.z);
 float3 t=(lerp(float3(-460,-280,0),float3(0,280,265),step(0,D))-P)/(D+1e-6);
 return normalize(P+min(t.x,min(t.y,t.z))*D-float3(-4,-32.5,146));
 """,dict(P=P,V=V))
 ray.set_editor_property('material_expression_editor_x',-1260)
 tex=node(m,'TextureSample',-930,-60,texture=cube,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 plug(ray,tex,'UVs')
 rgba(m,"""
 float f=pow(saturate(1.-abs(V.x)),5.);
 return float4(min(max(Reflected,0.),1.8)*lerp(.18,1.,Power),.082+.115*f);
 """,dict(Reflected=tex,V=V,Power=level))
 # Parallel faces give a lateral shift, not a permanent change in direction.
 send(h(m,"""
 float3 side=float3(0,V.yz);
 float c=max(.25,abs(V.x));
 float3 offset=side*(1.2*(1./c-rsqrt(1.52*1.52-dot(side,side))));
 float2 shift=TransformWorldVectorToView(offset).xy;
 // Stop distortion sampling adjacent wood when the eye approaches the rebate.
 float border=min(P.y+230.,165.-P.y);
 float vertical=P.z<231.?min(P.z-64.,228.-P.z):min(P.z-234.8,256.-P.z);
 float fade=smoothstep(.35,4.,min(border,vertical));
 return fade*clamp(shift*float2(.004,-.006),-.003,.003);
 """,dict(V=V,P=P),2,560),'REFRACTION')
 finish(m)
 obj=get('Window glass',u.StaticMeshActor,(0,0,0))
 c=obj.get_component_by_class(u.StaticMeshComponent)
 c.modify()
 c.set_static_mesh(mesh)
 c.set_material(0,m)
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 prop(c,cast_shadow=False,translucency_sort_priority=4)
 return obj
if __name__ in ('<run_path>','__main__'):
 glass=install()
