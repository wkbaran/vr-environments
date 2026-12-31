"""Run from UE Python with the Xpedition level open and Play stopped.
Exercise actual desktop PIE input. Leave the editor stopped at the end.
"""
import unreal as u
import traceback
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not levels.is_in_play_in_editor()
assert editor.get_editor_world().get_path_name().split('.')[0]=='/Game/Xpedition/L_Xpedition'
assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
held=set()
def check():
 for _ in range(5):yield
 levels.editor_request_begin_play_with_settings(levels.get_play_settings())
 for _ in range(180):
  if levels.is_in_play_in_editor() and editor.get_game_world():break
  yield
 world=editor.get_game_world()
 assert world
 for _ in range(35):yield
 pc=u.GameplayStatics.get_player_controller(world,0)
 pawn=u.GameplayStatics.get_player_pawn(world,0)
 cam=pawn.get_component_by_class(u.CameraComponent)
 def state():
  return (round(cam.get_editor_property('relative_rotation').pitch,3),pc.get_editor_property('show_mouse_cursor'),
          any(c.is_visible() for c in pawn.get_components_by_class(u.WidgetComponent)))
 def key(name,value=1):
  held.add(name)
  u.SystemLibrary.execute_console_command(world,'Input.+key '+name+' '+str(value),pc)
  for _ in range(6):yield
  u.SystemLibrary.execute_console_command(world,'Input.-key '+name,pc)
  held.remove(name)
  for _ in range(4):yield
 start=state()
 yield from key('Up')
 up=state()
 yield from key('MouseY',9)
 mouse=state()
 yield from key('M')
 opened=state()
 yield from key('MouseY',9)
 paused=state()
 yield from key('M')
 closed=state()
 yield from key('Down')
 down=state()
 yield from key('F')
 home=state()
 print('XP DESKTOP test',start,up,mouse,opened,paused,closed,down,home)
 assert up[0]>start[0] and abs(mouse[0]-up[0])>.1
 assert opened[1:]==(True,True) and paused==opened and closed[1:]==(False,False)
 assert down[0]<closed[0] and abs(home[0]-start[0])<.1
 print('XP DESKTOP PASS')
steps=check()
def tick(delta):
 try:
  next(steps)
  return
 except StopIteration:pass
 except Exception: u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle)
 world=editor.get_game_world()
 if world:
  for name in held:u.SystemLibrary.execute_console_command(world,'Input.-key '+name)
 if levels.is_in_play_in_editor():levels.editor_request_end_play()
handle=u.register_slate_post_tick_callback(tick)
