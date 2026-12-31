"""Capture one static environment at the tea tray. Refresh after changing the room."""
import runpy,unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
g=runpy.run_path(str(root/'Tools/window_glass.py'),run_name='tea')
a,A,E,prop=[g[k] for k in ('a','A','E','prop')]
probe=g['base']+'Textures/T_TeaRoom'
def bake():
 editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
 assert not editor.get_game_world() and editor.get_editor_world().get_path_name().split('.')[0]=='/Game/Amayadori/Maps/L_Amayadori'
 center=a['Reading Tea'].get_actor_bounds(False)[0]
 rt=prop(u.TextureRenderTargetCube(),size_x=512,hdr=True)
 actor=A.spawn_actor_from_class(u.SceneCaptureCube,center+u.Vector(0,0,2.4),transient=True)
 try:
  c=actor.get_component_by_class(u.SceneCaptureComponentCube)
  prop(c,capture_every_frame=False,capture_on_movement=False,capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR,texture_target=rt)
  # Keep the reflection independent of transient rain, loose pillows and switchable bulbs.
  for key in ('Reading Tea','Ceramic','Reading Metal','Reading Seal','Glow','Window glass','PaneRain','Drizzle','Cascade','Reading Lamp','Reading Washi','Reading Shoji'):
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
if __name__ in ('__main__','<run_path>'):
 bake()
 material=runpy.run_path(str(root/'Tools/reading_materials.py'),run_name='tea')['material']
 material('Tea')
 material('Pot')
 material('Metal')
 g['bake']()
 runpy.run_path(str(root/'Tools/verify_map.py'),init_globals={'LIVE':True})
