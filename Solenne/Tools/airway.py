"""Native looping transform tracks. No game camera cuts, lights, collisions, pawn or sound changes."""
import unreal as u,runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
E=u.EditorAssetLibrary
path='/Game/Solenne/Airway'
route=runpy.run_path(str(root/'Tools/lanes.py'))
def install(A):
 rate=5
 paint=u.load_asset(path+'/M_Airframe')
 assert paint
 labels={a.get_actor_label():a for a in A.get_all_level_actors()}
 result=[]
 def add(cls,title):
  label='Solenne | Flight '+title
  if label in labels:return labels[label]
  a=A.spawn_actor_from_class(cls,u.Vector(0.,0.,0.))
  assert a
  a.set_actor_label(label)
  a.set_folder_path('Solenne/Air traffic')
  return a
 for i,(title,model,start,r,rows) in enumerate(route['routes']):
  name='LS_'+title
  mesh=u.load_asset(path+'/SM_'+model)
  assert mesh
  seq=u.load_asset(path+'/'+name) if E.does_asset_exist(path+'/'+name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,path,u.LevelSequence,u.LevelSequenceFactoryNew())
  assert seq
  keys=list(route['samples'](i,rate));end=keys[-1][0]
  for old in seq.get_bindings():old.remove()
  seq.set_display_rate(u.FrameRate(rate,1));seq.set_playback_start(0);seq.set_playback_end(end)
  a=add(u.StaticMeshActor,title);a.modify()
  c=a.static_mesh_component;c.modify()
  c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(mesh)
  c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False);a.set_actor_enable_collision(False)
  c.set_material(0,paint)
  x,y,z,roll,pitch,yaw=keys[0][1]
  a.set_actor_location_and_rotation(u.Vector(100*x,100*y,100*z),u.Rotator(roll=roll,pitch=pitch,yaw=yaw),False,False)
  track=seq.add_possessable(a).add_track(u.MovieScene3DTransformTrack)
  section=track.add_section();section.set_range(0,end+1)
  channels=section.get_channels_by_type(u.MovieSceneScriptingDoubleChannel)
  assert len(channels)>=9
  for ch in channels[6:9]:ch.set_default(1.)
  for k,v in keys:
   for j,ch in enumerate(channels[:6]):
    ch.add_key(u.FrameNumber(k),v[j]*(100 if j<3 else 1),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
  assert len(seq.get_bindings())==1
  clock=add(u.LevelSequenceActor,title+' schedule');clock.modify()
  clock.set_sequence(seq)
  settings=clock.get_editor_property('playback_settings')
  settings.set_editor_property('auto_play',True)
  loop=settings.get_editor_property('loop_count');loop.set_editor_property('value',-1)
  settings.set_editor_property('loop_count',loop);settings.set_editor_property('disable_camera_cuts',True)
  clock.set_editor_property('playback_settings',settings)
  assert E.save_loaded_asset(seq,False)
  result.append([name,len(keys)])
 return result
