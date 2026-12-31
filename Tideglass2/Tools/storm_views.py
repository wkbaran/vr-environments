"""Offscreen review in a dedicated, disposable editor session only."""
import unreal as u, time, traceback, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='Tideglass2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
w=u.get_editor_subsystem(u.UnrealEditorSubsystem)
world=w.get_editor_world()
assert world.get_path_name().split('.')[0]=='/Game/Tideglass2/Maps/L_Tideglass2' and not w.get_game_world()
tag='StormAfter' if (root/'Content/Tideglass2/Storm/M_Sencha.uasset').exists() else 'StormBefore'
out=root/'Saved'/tag
out.mkdir(exist_ok=True)
with (out/'actors.txt').open('w') as f:
 for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  c=a.get_component_by_class(u.StaticMeshComponent)
  if c and c.static_mesh:print(a.get_actor_label(),c.static_mesh.get_name(),[m.get_name() if m else '-' for m in c.get_materials()],a.tags,a.get_actor_location()-u.Vector(20000,0,-15000),a.get_actor_scale3d(),file=f)
  elif isinstance(a,u.Light): print(a.get_actor_label(),a.tags,a.get_actor_location()-u.Vector(20000,0,-15000),file=f)
views=[('Seat',-183,11,135,-5,18),('Left',6,-186,135,-5,90),('Right',-57,186,135,-5,-90),('Rail',188,38,156,-3,18),('Tea',-61,-9,80,-36,20),('Hearth',-47,126,114,-21,26),('Pillows',-49,-39,103,-24,176)]
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
level.editor_set_game_view(True)
u.SystemLibrary.execute_console_command(world,'t.MaxFPS 36')
u.EditorPythonScripting.set_keep_python_script_alive(True)
class Queue:
 def __init__(self):
  self.i=0;self.due=time.monotonic()+4;self.busy=False
  self.handle=u.register_slate_post_tick_callback(self.tick)
 def end(self):
  u.unregister_slate_post_tick_callback(self.handle)
  u.EditorPythonScripting.set_keep_python_script_alive(False)
 def tick(self,dt):
  try:
   now=time.monotonic()
   if now<self.due:return
   if self.i==len(views):
    (out/'done.txt').write_text(str(now));self.end();return
   name,x,y,z,pitch,yaw=views[self.i]
   dest=out/(name+'.png')
   if self.busy:
    if dest.exists() and dest.stat().st_mtime_ns!=self.old and dest.stat().st_size>10000:
     self.i+=1;self.busy=False;self.due=now+.15
    elif now>self.limit:raise RuntimeError('Timeout '+name)
   elif getattr(self,'ready',False):
    self.old=dest.stat().st_mtime_ns if dest.exists() else None
    u.log('REVIEW TIME '+name+' '+str(u.GameplayStatics.get_time_seconds(world))+' '+str(u.GameplayStatics.get_real_time_seconds(world)))
    self.shot=u.AutomationLibrary.take_high_res_screenshot(1600,900,dest.as_posix())
    self.busy=True;self.ready=False;self.limit=now+120
   else:
    w.set_level_viewport_camera_info(u.Vector(20000+x,y,-15000+z),u.Rotator(pitch=pitch,yaw=yaw,roll=0))
    # The editor briefly suspends world time around high-resolution captures.
    # Let it resume before sampling the next crest at the same camera position.
    self.due=now+1.5;self.ready=True
  except:
   u.log_error(traceback.format_exc());self.end()
q=Queue()
