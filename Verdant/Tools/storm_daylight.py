"""Loop a slow daylight change on the four exterior sources only.
Do not key exposure, camera cuts, lanterns or the user's weather controls.
"""
from pathlib import Path
import unreal as u,runpy
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
weather=runpy.run_path(str(root/'Tools/storm_clock.py'))
A=u.get_editor_subsystem(u.EditorActorSubsystem)
F=u.EditorLoadingAndSavingUtils
E=u.EditorAssetLibrary
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not ed.get_game_world()
world=ed.get_editor_world()
level='/Game/Verdant/Maps/L_Verdant'
assert world.get_path_name().split('.')[0]==level
actors={a.get_actor_label().removeprefix('Verdant | '):a for a in A.get_all_level_actors()}
def connect_sound():
 for key in ['Roof','Ground','LeftEave','RightEave','Distant','Splash']:
  c=actors['Rain '+key].get_component_by_class(u.AudioComponent)
  old=c.get_editor_property('sound')
  new=u.load_asset('/Game/Verdant/Audio/Showers/'+old.get_name())
  assert new and new.get_editor_property('looping')
  c.modify()
  c.set_sound(new)
def daylight():
 name='LS_Daylight'
 path='/Game/Verdant/Weather'
 seq=E.load_asset(path+'/'+name) if E.does_asset_exist(path+'/'+name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,path,u.LevelSequence,u.LevelSequenceFactoryNew())
 assert seq
 for b in seq.get_bindings():b.remove()
 seq.set_display_rate(u.FrameRate(numerator=24,denominator=1))
 frames=24*weather['period']
 seq.set_playback_start(0)
 seq.set_playback_end(frames)
 for label,power in [('Overcast',.61),('Main glazing',97.),('Bench glazing',41.),('Return glazing',48.)]:
  actor=actors[label]
  component=actor.get_component_by_class(u.LightComponent)
  assert component and not actor.actor_has_tag('VerdantLantern')
  binding=seq.add_possessable(component)
  track=binding.add_track(u.MovieSceneFloatTrack)
  track.set_property_name_and_path('Intensity','Intensity')
  section=track.add_section()
  section.set_range(0,frames)
  ch=section.get_all_channels()[0]
  for j in range(0,frames+1,12):
   ch.add_key(u.FrameNumber(value=j),power*weather['gain'](j/24),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
 assert E.save_loaded_asset(seq,False)
 a=actors.get('Passing clouds')
 if not a:
  a=A.spawn_actor_from_class(u.LevelSequenceActor,u.Vector(0.,0.,0.))
  a.set_actor_label('Verdant | Passing clouds')
 a.modify()
 a.set_sequence(seq)
 settings=a.get_editor_property('playback_settings')
 settings.set_editor_property('auto_play',True)
 settings.set_editor_property('loop_count',u.MovieSceneSequenceLoopCount(value=-1))
 a.set_editor_property('playback_settings',settings)
 return [b.get_display_name() for b in seq.get_bindings()]
if __name__=='__main__':
 connect_sound()
 print(daylight())
 assert F.save_map(world,level)
