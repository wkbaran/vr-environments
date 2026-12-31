"""Refresh the tray cube and its two users in the saved Xpedition level."""
from pathlib import Path
import unreal as u
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().split('.')[0]=='/Game/Xpedition/L_Xpedition'
assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
A=u.get_editor_subsystem(u.EditorActorSubsystem)
E=u.EditorAssetLibrary
actors=A.get_all_level_actors()
cube_path='/Game/Xpedition/Surfaces/T_CabinTray'
tea=next(a for a in actors if a.get_actor_label()=='XP | Tea')
origin=tea.get_actor_bounds(False)[0]
print('CABIN tea',origin.to_tuple(),tea.get_actor_bounds(False)[1].to_tuple())
print('CABIN fixtures',[(a.get_actor_label(),a.get_actor_location().to_tuple()) for a in actors if a.actor_has_tag('CabinLight') and ('glow' in a.get_actor_label() or 'bulb' in a.get_actor_label())])
assert abs(origin.x+5.9)<.2 and abs(origin.z-44.3)<.2
rt=u.TextureRenderTargetCube()
rt.set_editor_property('size_x',512)
rt.set_editor_property('hdr',True)
temp=A.spawn_actor_from_class(u.SceneCaptureCube,origin,transient=True)
hidden=[]
try:
 c=temp.get_component_by_class(u.SceneCaptureComponentCube)
 for k,v in dict(capture_every_frame=False,capture_on_movement=False,capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR,texture_target=rt).items():c.set_editor_property(k,v)
 for a in actors:
  if a.actor_has_tag('CabinLight') and not a.is_hidden_ed():
   a.set_is_temporarily_hidden_in_editor(True)
   hidden.append(a)
  if a.actor_has_tag('LoosePillow') or a.get_actor_label() in ['XP | Tea','XP | Pot','XP | Display','XP | Chart','XP | Amber','XP | Ice']:
   c.hide_actor_components(a)
 c.capture_scene()
 if E.does_asset_exist(cube_path):
  cube=u.load_asset(cube_path)
  u.RenderingLibrary.convert_render_target_to_texture_cube_editor_only(temp,rt,cube)
 else:
  cube=u.RenderingLibrary.render_target_create_static_texture_cube_editor_only(rt,cube_path,u.TextureCompressionSettings.TC_HDR,u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
 assert cube and E.save_loaded_asset(cube,False)
 print('CABIN baked',cube.get_path_name(),len(hidden))
finally:
 for a in hidden:a.set_is_temporarily_hidden_in_editor(False)
 A.destroy_actor(temp)


if __name__=='__main__':
 import runpy
 service=runpy.run_path(str(root/'Tools/cabin_tea.py'))
 for liquid in (False,True):
  print('CABIN refreshed',service['material'](liquid).get_path_name())
