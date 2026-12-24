"""Record actual PIE frames and Unreal mix. Start in the pillow view."""
import unreal as u,time
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
e=u.get_editor_subsystem(u.UnrealEditorSubsystem)
w=e.get_game_world()
assert w and 'UEDPIE_0_L_Amayadori' in w.get_path_name()
pc=u.GameplayStatics.get_player_controller(w,0)
token=time.strftime('%Y%m%d_%H%M%S')
path=root/'Saved/Storm'/('WeatherTake_'+token)
path.mkdir(parents=True,exist_ok=False)
master='RainMix_'+token
clock=time.monotonic
marks=[]
u.AudioMixerLibrary.start_recording_output(w,48.)
start=clock()
def tick(dt):
 elapsed=clock()-start
 if e.get_game_world()!=w or elapsed>=44.:
  u.unregister_slate_post_tick_callback(handle)
  if e.get_game_world()==w:
   u.AudioMixerLibrary.stop_recording_output(w,u.AudioRecordingExportType.WAV_FILE,master,'')
  (path/'times.txt').write_text('\n'.join(map(str,marks)))
  return
 if elapsed*20<len(marks):return
 dest=(path/('f%04d.png'%len(marks))).as_posix()
 marks.append(elapsed)
 u.SystemLibrary.execute_console_command(w,'Shot filename="'+dest+'"',pc)
handle=u.register_slate_post_tick_callback(tick)
