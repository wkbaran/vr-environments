"""Capture static HDR reflection probes in the saved UE level. No active capture actor is retained."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='Undercroft' and root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
F=u.EditorLoadingAndSavingUtils
assert not F.get_dirty_map_packages() and not F.get_dirty_content_packages()
assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
assert F.load_map('/Game/Undercroft/Maps/L_Undercroft')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith('/Game/Undercroft/Maps/L_Undercroft.')
A=u.get_editor_subsystem(u.EditorActorSubsystem)
E=u.EditorAssetLibrary
def probe(name,loc):
 target='/Game/Undercroft/Optics/'+name
 assert not E.does_asset_exist(target)
 rt=u.new_object(u.TextureRenderTargetCube)
 rt.set_editor_property('hdr',True)
 rt.set_editor_property('size_x',512)
 cam=A.spawn_actor_from_class(u.SceneCaptureCube,u.Vector(*loc),transient=True)
 try:
  cap=cam.get_editor_property('capture_component_cube')
  cap.set_editor_property('capture_every_frame',False)
  cap.set_editor_property('capture_on_movement',False)
  cap.set_editor_property('capture_source',u.SceneCaptureSource.SCS_SCENE_COLOR_HDR_NO_ALPHA)
  for o in A.get_all_level_actors():
   if o.get_actor_label().startswith(('Undercroft | Courier','Undercroft | StormGlass','Undercroft | NightCar','Undercroft | Coach','Undercroft | Gutter','Undercroft | FoldLoose','Undercroft | Pane ','Undercroft | CrossRain ','Undercroft | Readers ','Undercroft | Vellum ','Undercroft | Squall ','Undercroft | Kilim','Undercroft | Kyusu ','Undercroft | Journal ')):cap.hide_actor_components(o)
  cap.set_editor_property('texture_target',rt)
  cap.capture_scene()
  asset=u.RenderingLibrary.render_target_create_static_texture_cube_editor_only(rt,target,u.TextureCompressionSettings.TC_HDR,u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
  assert asset
  assert E.save_loaded_asset(asset,False)
  return asset.get_path_name()
 finally:A.destroy_actor(cam)
for key,pos in [('LandingTray',(-137,-28,62)),('LandingView',(-97,-42,137))]:
 if not E.does_asset_exist('/Game/Undercroft/Optics/TC_'+key):print('REFLECT',probe('TC_'+key,pos))
