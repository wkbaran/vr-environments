"""Bake the static cabin at the midpoint of the two sencha surfaces."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
level='/Game/Sidereal/Maps/L_Sidereal'
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
ee=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
assert not ee.get_game_world() and not ls.is_in_play_in_editor()
assert ls.load_level(level) and ee.get_editor_world().get_path_name().split('.')[0]==level
actors=ea.get_all_level_actors()
tray,=[a for a in actors if a.get_actor_label()=='Sidereal | Celadon']
assert (tray.get_actor_location()-u.Vector(24,81.4,55.4)).length()<.1
print('SIDEREAL_TRAY', [m.get_name() for m in tray.static_mesh_component.get_materials()])
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
rt=prop(u.TextureRenderTargetCube(),size_x=512,hdr=True)
tmp=ea.spawn_actor_from_class(u.SceneCaptureCube,u.Vector(16.1,80.75,62.4),transient=True)
try:
 c=tmp.get_component_by_class(u.SceneCaptureComponentCube)
 prop(c,capture_every_frame=False,capture_on_movement=False,capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR,texture_target=rt)
 for a in actors:
  if a.get_actor_label().split(' | ')[-1] in ('Celadon','Scanner','Sky','Optics','Glow') or a.actor_has_tag('LoosePillow'):
   c.hide_actor_components(a)
  elif isinstance(a,u.StaticMeshActor):
   # Omit changing graphics and luminous strips. Restore their light in the shader.
   mesh=a.static_mesh_component
   for i,m in enumerate(mesh.get_materials()):
    if m and m.get_name().startswith(('M_LCD','M_Glow','M_Signal','M_Service')):
     mesh.set_material(i,u.load_asset('/Game/Sidereal/Materials/M_Dark'))
 c.capture_scene()
 path='/Game/Sidereal/Textures/T_TeaRoom'
 if u.EditorAssetLibrary.does_asset_exist(path):
  cube=u.load_asset(path)
  u.RenderingLibrary.convert_render_target_to_texture_cube_editor_only(tmp,rt,cube)
 else:
  cube=u.RenderingLibrary.render_target_create_static_texture_cube_editor_only(rt,path,u.TextureCompressionSettings.TC_HDR,u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
 assert cube and u.EditorAssetLibrary.save_loaded_asset(cube,False)
 print('SIDEREAL_CAPTURE',cube.get_path_name())
finally:
 ea.destroy_actor(tmp)
