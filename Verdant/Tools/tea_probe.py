"""Run inside a clean Verdant editor with Play stopped. Build again to bind the new cube."""
from pathlib import Path
import unreal as u
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not ed.get_game_world()
level='/Game/Verdant/Maps/L_Verdant'
assert ed.get_editor_world().get_path_name().split('.')[0]==level
E=u.EditorAssetLibrary
A=u.get_editor_subsystem(u.EditorActorSubsystem)
probe='/Game/Verdant/Textures/T_TeaRoom'
def prop(obj,**kw):
 for k,v in kw.items():obj.set_editor_property(k,v)
 return obj
def bake():
 actors=A.get_all_level_actors()
 center=u.Vector(-141.9,-22.65,51.55)
 rt=prop(u.TextureRenderTargetCube(),size_x=512,hdr=True)
 tmp=A.spawn_actor_from_class(u.SceneCaptureCube,center,transient=True)
 try:
  c=tmp.get_component_by_class(u.SceneCaptureComponentCube)
  prop(c,capture_every_frame=False,capture_on_movement=False,capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR,texture_target=rt)
  for o in actors:
   if o.get_actor_label().split(' | ')[-1] in ('Tea','Pot','Metal','Seal','TipRain','Glass','Pane','Drizzle','Shuttle','Glow') or o.actor_has_tag('LoosePillow'):
    c.hide_actor_components(o)
  c.capture_scene()
  if E.does_asset_exist(probe):
   cube=u.load_asset(probe)
   u.RenderingLibrary.convert_render_target_to_texture_cube_editor_only(tmp,rt,cube)
  else:
   cube=u.RenderingLibrary.render_target_create_static_texture_cube_editor_only(rt,probe,u.TextureCompressionSettings.TC_HDR,u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
  assert cube and E.save_loaded_asset(cube,False)
  print('VERDANT TRAY CAPTURED',cube.get_path_name())
 finally:
  A.destroy_actor(tmp)
bake()
