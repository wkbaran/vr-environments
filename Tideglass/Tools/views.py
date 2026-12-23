"""Capture each view only after Unreal has finished the preceding exposure."""
from pathlib import Path
import unreal as u, time, sys, json
p=Path(__file__).resolve().parents[1]
W=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==p and p.name=='Tideglass'
sys.path.insert(0,str(p/'Tools'))
from scene import survey,write_survey,LEVEL,LEVEL_V3,validate_v3
level=W.get_editor_world().get_path_name().split('.')[0]
assert level in (LEVEL,LEVEL_V3),level
if level==LEVEL_V3:
 review=p/'Review'/'V3';review.mkdir(exist_ok=True)
 layout=json.loads((p/'Tools'/'SourcesV3'/'perch_layout.json').read_text())
 x,y,yaw,*_=layout['views'][0]
 views=[('Seat',x,y,135,-5,yaw),('Planter',67,-74,104,-21,-51),('Garden',-122,75,99,-14,143),('Lounge',118,53,119,-16,-165),('Tea',-53,6,96,-48,5),('Bays',140,-107,148,2,-29),('Island',174,27,159,1,58),('Coast',188,38,156,-2,-19),('Surf',188,38,161,-37,23),
        ('Horizon',188,38,155,2,28),('Fireplace',-55,46,124,-15,38),('Architecture',545,580,365,-18,-133)]
 res=(2560,1440)
else:
 review=p/'Review'
 views=[('Sofa',-205,0,135,-7,0),('Homes',165,0,156,1,-31),('Surf',184,0,161,-30,38),('Horizon',184,0,155,4,6),('Rail',184,0,155,-15,0)]
 res=(1440,810)
records=survey(level)
if level==LEVEL_V3:validate_v3(records)
write_survey(review/'scene.json',records)
u.EditorLevelLibrary.editor_set_game_view(True)
class Shots:
 def __init__(self):
  self.i=0;self.state='move';self.start=time.monotonic()+1
  self.token=u.register_slate_post_tick_callback(self.tick)
 def tick(self,dt):
  now=time.monotonic()
  if now<self.start:return
  try:
   if self.i==len(views):
    u.unregister_slate_post_tick_callback(self.token)
    # Return to the primary seated view instead of leaving the editor outside the perch.
    _,x,y,z,pitch,yaw=views[0]
    W.set_level_viewport_camera_info(u.Vector(20000+x,y,-15000+z),u.Rotator(pitch=pitch,yaw=yaw,roll=0))
    u.log('TIDEGLASS VIEWS DONE');return
   name,x,y,z,pitch,yaw=views[self.i]
   path=review/(name+'.png')
   if self.state=='move':
    W.set_level_viewport_camera_info(u.Vector(20000+x,y,-15000+z),u.Rotator(pitch=pitch,yaw=yaw,roll=0))
    self.state='capture';self.start=now+1.4
   elif self.state=='capture':
    self.old=path.stat().st_mtime_ns if path.exists() else None
    self.task=u.AutomationLibrary.take_high_res_screenshot(*res,path.as_posix())
    # On the first HQ run the shader workers and an unfocused editor may delay
    # rendering beyond two minutes, despite the screenshot ultimately succeeding.
    self.deadline=now+600;self.start=now+.5;self.state='wait'
   elif path.exists() and path.stat().st_mtime_ns!=self.old and path.stat().st_size>10000:
    u.log('TIDEGLASS CAPTURE '+name);self.state='move';self.i+=1;self.start=now+.5
   elif now>self.deadline: raise RuntimeError('No capture for '+name)
  except Exception:
   u.unregister_slate_post_tick_callback(self.token)
   raise
shots=Shots()
