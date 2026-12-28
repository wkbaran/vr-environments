"""Read back the four schedules, compare every transform key with its route and refresh bounds."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
A=u.get_editor_subsystem(u.EditorActorSubsystem)
actors={a.get_actor_label().removeprefix('Solenne | Flight '):a for a in A.get_all_level_actors()}
lanes=runpy.run_path(str(root/'Tools/lanes.py'))
checked={}
for i,(name,model,_,radius,rows) in enumerate(lanes['routes']):
 clock=actors[name+' schedule']
 settings=clock.get_editor_property('playback_settings')
 assert settings.get_editor_property('auto_play') and settings.get_editor_property('loop_count').get_editor_property('value')==-1
 assert settings.get_editor_property('disable_camera_cuts')
 mesh=actors[name].static_mesh_component
 assert mesh.static_mesh.get_name()=='SM_'+model and mesh.get_material(0).get_name()=='M_Airframe'
 seq=u.load_asset('/Game/Solenne/Airway/LS_'+name)
 assert seq.get_playback_end()==rows[-1][0]*5 and seq.get_display_rate().numerator==5
 binding,=seq.get_bindings()
 track,=binding.get_tracks()
 section,=track.get_sections()
 channels=section.get_channels_by_type(u.MovieSceneScriptingDoubleChannel)
 updates=[]
 samples=list(lanes['samples'](i))
 for j,ch in enumerate(channels[:6]):
  keys=ch.get_keys()
  assert len(keys)==len(samples)
  for (index,pose),key in zip(samples,keys):
   expect=pose[j]*(100 if j<3 else 1)
   if abs(key.get_value()-expect)>.0001:updates.append((index,key,expect))
 if updates:
  assert name=='Parcel' and globals().get('refresh_courier') and min(k for k,_,_ in updates)>75
  seq.modify()
  for k,key,expect in updates:key.set_value(expect)
  assert all(abs(key.get_value()-expect)<.0001 for k,key,expect in updates)
  assert u.EditorAssetLibrary.save_loaded_asset(seq,False)
 checked[name]=(len(samples)*6,len(updates))
lanes['snapshot'](A)
lanes['check']()
