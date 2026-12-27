"""One-shot, editor-only VR diagnostic. Never starts Play or modifies the editor level."""
import builtins,time,statistics
from pathlib import Path

# Stage boundaries are measured against returned editor ticks. These are not GPU timings.
groups={
 'ocean':{'SM_ShelfShared','SM_TidalShelf'},
 'coast':{'SM_HeadlandHQ','SM_Banks','SM_Talus','SM_Upland','SM_Littoral','SM_SpindriftHQ'},
 'homes':{'SM_Residences','SM_Skyport','SM_LanternGlass','SM_Buttresses'},
 'gardens':{'SM_Foreshore','SM_Thrift','SM_Tendrils','SM_PerchVase','SM_PerchFerns'},
 'canopy':{'SM_CanopyShared','SM_CanopyHQ'},
}
def group(name):
 if name.startswith("SM_View"):name="SM_"+name[7:]
 if name.startswith('SM_Grove_'):return 'canopy'
 if name.startswith('SM_Surf_'):return 'ocean'
 return next((k for k,n in groups.items() if name in n),None)

def decision(times):
 # Allow an isolated cold shader hitch. Never step up while startup is still struggling.
 if times and (times[-1]>4000 or (len(times)>=2 and min(times[-2:])>500)
               or (len(times)>=8 and min(times[-8:])>100)):return 'stop'
 if len(times)>=60 and max(times[-24:])<80 and statistics.median(times[-24:])<28:return 'advance'
 return 'wait'

def arm(staged=True,trial_scale=None):
 import unreal as u
 root=Path(__file__).resolve().parents[1]
 w=u.get_editor_subsystem(u.UnrealEditorSubsystem)
 level=u.get_editor_subsystem(u.LevelEditorSubsystem)
 assert root.name=='Tideglass2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
 assert w.get_editor_world().get_name()=='L_Tideglass2' and not w.get_game_world()
 assert not hasattr(builtins,'_tg_disarm')
 out=root/'Saved/Profiling'
 out.mkdir(parents=True,exist_ok=True)
 sl=u.SystemLibrary
 scale_cvar='xr.SecondaryScreenPercentage.HMDRenderTarget'
 previous=sl.get_console_variable_float_value(scale_cvar)
 capture_frames=720 if trial_scale is not None else 360
 if trial_scale is not None:
  assert previous==70 and trial_scale==75 and sl.get_console_variable_int_value('r.MSAACount')==2
 active=None
 log=None
 stage='perch' if staged else 'full'
 pending={k:[] for k in groups} if staged else {}
 times=[]
 last=None
 count=0
 def show(actors):
  for actor in actors:
   if u.SystemLibrary.is_valid(actor) and actor.get_world()==active:
    actor.set_actor_hidden_in_game(False)
 def finish(reason):
  if log:log.close()
  if hasattr(builtins,'_tg_disarm'):del builtins._tg_disarm
  # Never resize the headset swapchain while the preview is running.
  if trial_scale is not None:
   def restore(dt):
    if w.get_game_world():return True
    if sl.get_console_variable_float_value(scale_cvar)==trial_scale:
     sl.execute_console_command(w.get_editor_world(),f'{scale_cvar} {previous:g}')
     u.log('TG VR trial restored scale to %g%%'%previous)
    return False
   if restore(0):u.register_ticker_callback(restore,0.5)
  u.log('TG VR diagnostic '+reason)
  return False
 def disarm():
  u.unregister_ticker_callback(handle)
  for actors in pending.values():show(actors)
  finish('disarmed')
 def poll(dt):
  nonlocal active,log,stage,last,count
  try:
   game=w.get_game_world()
   now=time.monotonic()
   if active is None:
    if not game or not game.get_name().endswith('L_Tideglass2') or not u.HeadMountedDisplayFunctionLibrary.is_head_mounted_display_enabled():return True
    assert game!=w.get_editor_world() and level.is_in_play_in_editor()
    active=game
    target=out/('VRStartup_'+time.strftime('%Y%m%d_%H%M%S')+'.csv')
    log=target.open('x',encoding='ascii',buffering=1)
    log.write('tick,engine_frame,stage,interval_ms,decision\n')
    log.write(f'0,{sl.get_frame_count()},{stage},,start\n')
    if staged:
     for a in u.GameplayStatics.get_all_actors_of_class(game,u.StaticMeshActor):
      if a.get_world()!=active or a.get_editor_property('hidden'):continue
      m=a.static_mesh_component.static_mesh
      key=group(m.get_name()) if m else None
      if key:pending[key].append(a)
     assert len(pending['ocean'])==64 and pending['canopy']
     for actors in pending.values():
      for a in actors:a.set_actor_hidden_in_game(True)
    scale=sl.get_console_variable_float_value('xr.SecondaryScreenPercentage.HMDRenderTarget')
    samples=sl.get_console_variable_int_value('r.MSAACount')
    u.log('TG VR preview scale=%g%% MSAA=%d groups=%s trace=%s'%(scale,samples,{k:len(v) for k,v in pending.items()},target.name))
    sl.execute_console_command(game,f'CsvProfile FRAMES={capture_frames}')
    last=now
    return True
   if not game or game!=active or not level.is_in_play_in_editor():return finish('preview ended')
   elapsed=(now-last)*1000
   last=now
   times.append(elapsed)
   count+=1
   action=decision(times)
   if action=='advance' and not pending:action='wait'
   if pending and len(times)>=300 and action=='wait':action='stop'
   log.write(f'{count},{sl.get_frame_count()},{stage},{elapsed:.3f},{action}\n')
   if action=='stop':
    u.log_warning('TG VR preview too slow at '+stage+', requesting End Play')
    level.editor_request_end_play()
    return finish('stop requested')
   if action=='advance':
    stage=next(iter(pending))
    show(pending.pop(stage))
    u.log('TG VR added '+stage)
    times.clear()
   if not pending and len(times)>=120 and count>=capture_frames:return finish('complete')
   return True
  except Exception:
   if active is not None and w.get_game_world()==active and level.is_in_play_in_editor():
    level.editor_request_end_play()
   finish('exception')
   raise
 handle=u.register_ticker_callback(poll)
 builtins._tg_disarm=disarm
 if trial_scale is not None:
  sl.execute_console_command(w.get_editor_world(),f'{scale_cvar} {trial_scale:g}')
  if sl.get_console_variable_float_value(scale_cvar)!=trial_scale:
   disarm()
   raise RuntimeError('Could not apply trial resolution')
 u.log('TG VR startup diagnostic armed, staged='+str(staged))

if __name__!='profile_test':arm(globals().get('staged',True),globals().get('trial_scale'))
