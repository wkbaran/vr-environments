"""Bounded UE5.9 GPU timing sweep in a stopped editor. Does not enter XR or move the viewport.
Use runpy.run_path with an optional alphanumeric tag, view='seat', 'rail', 'sky', 'reef', 'homes', 'fern' or 'vine' and samples=3.
Read the resulting GPU log with read_coast_profile.py. Omission costs include changes in occlusion.
"""
import unreal as u
import builtins, time, traceback, math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='Tideglass2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
w=u.get_editor_subsystem(u.UnrealEditorSubsystem)
a=u.get_editor_subsystem(u.EditorActorSubsystem)
d=u.EditorLoadingAndSavingUtils
world=w.get_editor_world()
assert world.get_path_name().endswith('/L_Tideglass2.L_Tideglass2') and not w.get_game_world()
assert not d.get_dirty_map_packages() and not d.get_dirty_content_packages()
assert not hasattr(builtins,'_tideglass_sweep')
tag=globals().get('tag',time.strftime('T%H%M%S'))
samples=globals().get('samples',3)
view=globals().get('view','seat')
# Optional single-eye-size monoscopic capture for relative AA and resolution comparisons.
width,height=globals().get('size',(3560,3560))
assert 640<=width<=3560 and 360<=height<=3560
repeats=globals().get('repeats',1)
assert repeats in (1,2,3)
assert tag.isalnum() and 1<=samples<=6
x,y,z,pitch,yaw={'seat':(-183,11,135,-5,18),'rail':(167,84,152,-16,28), 'sky':(167,84,152,21,63), 'reef':(167,84,152,-31,38),
 'fern':(172,-113,74,-24,0),'homes':(140,-107,148,2,-29),'vine':(113,119,167,26,46)}[view]
eye_cm=globals().get('eye_cm',0.)
assert abs(eye_cm)<=4
x-=eye_cm*math.sin(math.radians(yaw))
y+=eye_cm*math.cos(math.radians(yaw))
actors={o.get_actor_label():o for o in a.get_all_level_actors()}
groups={'All':[], 'Ocean':['Sound']+[label for label in actors if label.startswith('Surf | ')], 'Spray':['Spindrift'], 'Canopy':['Canopy']+[label for label in actors if label.startswith('Grove | ')],
 'Gardens':['Salt coast | WindGarden','Coast | Thrift','Perch Fern','Winter gardens','Western ferns'],
 'Homes':['Habitat','Cliff galleries','Salt coast | Eaves','Glazing'],
 'Rock':['Headland','Coast | Banks','Coast | Talus','Coast | Upland','Salt coast | Littoral'],
 'Weather':['Cloudbank','Rain depth layers','Rain impact rings','Canopy edge drips','SeaFret'],
 'Cape':['Cliff galleries','Coast | Upland','Coast | Banks','Headland'],
 'Tower':['Cliff galleries'],'Cliffs':['Coast | Banks','Headland','Coast | Upland'],
 'Planters':['Perch Fern'],'Hillside':['Salt coast | WindGarden','Coast | Thrift'],
 'Sky':['Cloudbank'], 'AllEnd':[]}
cases=globals().get('cases',list(groups))
assert all(label in actors for k in cases for label in groups[k])
out=root/'Saved/Profiling'/('TG_'+tag+'.txt')
out.parent.mkdir(parents=True,exist_ok=True)
assert not out.exists(),out
lib=u.RenderingLibrary
started=time.monotonic()
frame=0
target=cam=handle=None
old_msaa=u.SystemLibrary.get_console_variable_int_value('r.MSAACount')
msaa=globals().get('msaa',4)
assert msaa in (1,2,4,8)
def finish(status):
 global handle
 if handle is not None:
  u.unregister_slate_post_tick_callback(handle)
  handle=None
 if hasattr(builtins,'_tideglass_sweep'):del builtins._tideglass_sweep
 if cam and u.SystemLibrary.is_valid(cam):a.destroy_actor(cam)
 if target:lib.release_render_target2d(target)
 if msaa!=old_msaa:u.SystemLibrary.execute_console_command(world,'r.MSAACount '+str(old_msaa))
 out.write_text(status)
 u.log('TG sweep '+tag+' '+status)
def tick(dt):
 global frame
 try:
  if w.get_game_world() or w.get_editor_world()!=world or time.monotonic()-started>150:
   finish('aborted')
   return
  slot=5+samples*3
  idx,j=divmod(frame,slot)
  if idx==len(cases):
   finish('complete')
   return
  key=cases[idx]
  if j==0:
   comp.clear_hidden_components()
   for label in groups[key]:comp.hide_actor_components(actors[label])
   comp.set_editor_property('profiling_event_name','TG_'+tag+'_'+key)
  if j>=2 and j<slot-3 and (j-2)%3==0:
   u.SystemLibrary.execute_console_command(world,'ProfileGPU')
  for _ in range(repeats):comp.capture_scene()
  frame+=1
 except Exception:
  finish(traceback.format_exc())
try:
 if msaa!=old_msaa:u.SystemLibrary.execute_console_command(world,'r.MSAACount '+str(msaa))
 assert u.SystemLibrary.get_console_variable_int_value('r.MSAACount')==msaa
 u.log(f'TG {tag} {view} eye_cm={eye_cm} {width}x{height} MSAA={msaa}')
 target=lib.create_render_target2d(world,width,height,u.TextureRenderTargetFormat.RTF_RGBA8)
 assert (target.get_editor_property('size_x'),target.get_editor_property('size_y'))==(width,height)
 cam=a.spawn_actor_from_class(u.SceneCapture2D,u.Vector(20000+x,y,-15000+z),u.Rotator(pitch=pitch,yaw=yaw,roll=0),True)
 comp=cam.get_component_by_class(u.SceneCaptureComponent2D)
 for k,v in dict(capture_every_frame=False,capture_on_movement=False,texture_target=target,
   capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR,always_persist_rendering_state=True,
   post_process_settings=actors['Stable exposure'].get_editor_property('settings')).items():
  comp.set_editor_property(k,v)
 out.write_text('running')
 handle=u.register_slate_post_tick_callback(tick)
 builtins._tideglass_sweep=finish
except Exception:
 finish(traceback.format_exc())
 raise
