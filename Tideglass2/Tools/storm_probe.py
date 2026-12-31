"""Capture the coast from between the tea surfaces with the variable light sources excluded."""
from pathlib import Path
import unreal as u
root=Path(__file__).resolve().parents[1]
assert root.name=='Tideglass2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
A=u.get_editor_subsystem(u.EditorActorSubsystem)
E=u.EditorAssetLibrary
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
LEVEL='/Game/Tideglass2/Maps/L_Tideglass2'
PROBE='/Game/Tideglass2/Storm/T_Tray'
def bake():
 w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 assert not levels.is_in_play_in_editor() and w.get_path_name().split('.')[0]==LEVEL
 scene=A.get_all_level_actors()
 origin=u.Vector(20000-24.1,4.85,-15000+51.)
 E.make_directory('/Game/Tideglass2/Storm')
 rt=u.TextureRenderTargetCube()
 rt.set_editor_property('size_x',512)
 rt.set_editor_property('hdr',True)
 temp=A.spawn_actor_from_class(u.SceneCaptureCube,origin,transient=True)
 try:
  c=temp.get_component_by_class(u.SceneCaptureComponentCube)
  for k,v in dict(capture_every_frame=False,capture_on_movement=False,capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR,texture_target=rt).items():c.set_editor_property(k,v)
  for a in scene:
   if a.get_actor_label() in ['Perch Ceramic','Perch Tea','Perch Ember','Perch Flame','Perch Glow','Perch Charcoal','Rain depth layers','Canopy edge drips','Rain impact rings','Firelight'] or any(a.actor_has_tag(t) for t in ['LoosePillow','StormBand','PerchDownlight']) or (isinstance(a,u.Light) and a.actor_has_tag('PerchV3')):
    c.hide_actor_components(a)
  c.capture_scene()
  if E.does_asset_exist(PROBE):
   cube=u.load_asset(PROBE)
   u.RenderingLibrary.convert_render_target_to_texture_cube_editor_only(temp,rt,cube)
  else:
   cube=u.RenderingLibrary.render_target_create_static_texture_cube_editor_only(rt,PROBE,u.TextureCompressionSettings.TC_HDR,u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
  assert cube and E.save_loaded_asset(cube,False)
  print('SENCHA baked',cube.get_path_name())
 finally:A.destroy_actor(temp)
if __name__=='__main__':bake()
