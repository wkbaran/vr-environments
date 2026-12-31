"""Bake a single HDR reflection at tray height. No scene captures run during play."""
from pathlib import Path
import sys,unreal as u, math
root=Path(__file__).resolve().parents[1]
assert root.name=='RainCity2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
sys.path.insert(0,str(root/'Tools'))
from nocturne import A,E,ROOT,LEVEL,levels,lab,actors,comps
PROBE=ROOT+'/Textures/T_SenchaTerrace512'
def bake():
 w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 assert not levels.is_in_play_in_editor() and w.get_path_name().split('.')[0]==LEVEL
 scene=actors()
 tray=next(a for a in scene if lab(a)=='Tea and fire / Celadon')
 origin=tray.get_actor_location()
 model=comps(tray)[0].static_mesh
 for i,m in enumerate(comps(tray)[0].get_materials()):
  if m.get_name() not in ['M_TeaCeladon','M_TeaSencha']:continue
  vs=u.ProceduralMeshLibrary.get_section_from_static_mesh(model,0,i)[0]
  for x,y in [(-9.5,6.3),(-6.3,-7.6)]:
   print('SENCHA profile',m.get_name(),x,sorted(set((round(v.z,3),round(math.hypot(v.x-x,v.y-y),3)) for v in vs if math.hypot(v.x-x,v.y-y)<4.4))[:28])
 rt=u.TextureRenderTargetCube()
 rt.set_editor_property('size_x',512)
 rt.set_editor_property('hdr',True)
 temp=A.spawn_actor_from_class(u.SceneCaptureCube,origin+u.Vector(-7.9,-.65,7.),transient=True)
 try:
  c=temp.get_component_by_class(u.SceneCaptureComponentCube)
  for k,v in dict(capture_every_frame=False,capture_on_movement=False,capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR,texture_target=rt).items():c.set_editor_property(k,v)
  for a in scene:
   if a==tray or any(a.actor_has_tag(t) for t in ['LoosePillow','RainCurtain','LampDiffuser','DimmableLamp','ReflectsBurner']) or any(p.static_mesh and p.static_mesh.get_name() in ['SM_RainDepthLayers','SM_EaveDrips','SM_RainSplashes','SM_RainVolume'] for p in comps(a)) or 'Hearth' in lab(a) or 'Burner' in lab(a):
    c.hide_actor_components(a)
   if isinstance(a,u.PointLight):
    loc=a.get_actor_location()-origin
    if loc.length()<450:print('SENCHA light',lab(a),loc.to_tuple())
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
