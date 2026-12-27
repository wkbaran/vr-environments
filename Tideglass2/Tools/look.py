"""Offscreen review in a dedicated, disposable editor session only."""
import unreal as u, time, traceback, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='Tideglass2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
w=u.get_editor_subsystem(u.UnrealEditorSubsystem)
world=w.get_editor_world()
assert world.get_path_name().split('.')[0]=='/Game/Tideglass2/Maps/L_Tideglass2' and not w.get_game_world()
tag=u.SystemLibrary.get_command_line().split('-ReviewTag=')[1].split()[0]
assert tag.isalnum()
out=root/'Review'/tag
out.mkdir(parents=True,exist_ok=True)
M=u.MaterialEditingLibrary
def record():
 for k in ['HeadlandHQ','CanopyHQ','HabitatHQ','SoundHQ','SpindriftHQ','SeaFretHQ','GlazingHQ','CloudbankV3','HeadlandGalleries','WinterGardens','Bracken']:
  mat=u.load_asset('/Game/TideglassV3/M_'+k)
  for prop in ['EMISSIVE_COLOR','WORLD_POSITION_OFFSET','BASE_COLOR']:
   x=M.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
   if isinstance(x,u.MaterialExpressionCustom):
    (out/(k+'_'+prop+'.usf')).write_text(x.get_editor_property('code'))
 actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
 (out/'meshes.txt').write_text('\n'.join(a.get_actor_label()+' '+a.static_mesh_component.static_mesh.get_path_name() for a in actors if isinstance(a,u.StaticMeshActor) and a.static_mesh_component.static_mesh))
 if tag.startswith('Villas'):
  mat=u.load_asset('/Game/Tideglass2/Villas/M_Villas')
  (out/'Villas.usf').write_text(M.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code'))
 (out/'scene.txt').write_text('\n'.join(str((a.get_actor_label(),str(a.get_actor_location()),str(a.get_actor_rotation()))) for a in actors))
record()
views=[('Seat',-183,11,135,-5,18),('Homes',140,-107,148,2,-29),('Surf',188,38,146,-29,31),('Island',174,27,159,1,58),('Station',180,62,148,8,5)]
if tag!='Baseline':views += [('SeatLater',-183,11,135,-5,18),('Wave1',188,38,146,-29,31),('Wave2',188,38,146,-29,31),('Wave3',188,38,146,-29,31),('Left',6,-186,135,-5,90),('Right',-57,186,135,-5,-90),('Rail',188,38,156,-3,18),('Runoff',430,260,-500,-47,31),('RunoffB',430,260,-500,-47,31)]
if tag=='Outcrop':
 for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  if a.get_actor_label() in ['Habitat','Glazing','Cliff galleries','Winter gardens','Salt coast | Eaves','Western ferns','Salt coast | WindGarden']:
   a.set_is_temporarily_hidden_in_editor(True)
 views=views[:3]
elif tag.startswith('Villas'):
 views=views[:5]+[views[11],('Pavilion',1200,180,400,3,-10),('Crown',6400,2200,1280,15,12),('Bank',1730,2140,540,-13,-31),('Row',2520,2440,440,1,-22)]+views[5:11]+views[12:]
 # Editor view from the four-colour placement review. Do not change the runtime seat.
 views.insert(0,('MarkedView',-193.84,-28.51,96.34,5,4.8))
 views+=[('WaveEdge'+str(i),390,245,-190,-25,28) for i in range(10)]
if tag=='BotanyBefore' or tag.startswith('VillasRain'):
 plants=[('Throw',-49,-39,103,-24,176),('Hem',-103,-16,54,-8,-153),
         ('Weave',-147,-42,83,-79,164),('Fern',172,-113,74,-24,0),
         ('Leaves',196,-88,51,-19,0),('Vine',113,119,167,26,46),
         ('Study',-91,-83,108,9,-21)]
 if tag=='BotanyBefore':views=views[:1]+plants
 else:
  views=views[:2]+plants+[(k+'Later',*args) for k,*args in plants[3:]]+views[2:]
if tag.startswith('VillasCape'):
 # Camera used for the green ridge, blue tower and red bluff markup.
 views.insert(0,('Bluff',-58.2533,-33.6072,116.86,4.8,-12.6))
 if tag.endswith(('Before','Study')):
  views=[v for v in views if v[0] in ('Bluff','Seat','Crown','MarkedView','Rail')]
if tag.startswith('VillasCapeRoof'):
 views=views[:3]+[('CouchUp',-183,11,135,8,18),('Recline',-187.28,25.794,96.79,4.4,-2.8),
    ('Ceiling',-174,7,120,46,2),('Lamp',75,110,191,64,-8),
    ('Undercroft',13400,6500,3010,36,-7),('Mist',-183,11,135,6,2)]+views[3:]
 if tag.endswith(('Prior','Trial')):
  views=[v for v in views if v[0] in ('Seat','Bluff','CouchUp','Recline','Ceiling','Lamp','Undercroft','Crown','Mist')]
if tag.startswith('VillasCapeRoofFire'):
 views[3:3]=[('Neck',12700,4400,5350,14,11),('Base',10900,6300,4700,15,-4),
   ('Hearth',-47,126,114,-21,26),('Coal',36,135,87,-27,52),
   ('Wide',-178,12,123,-9,35),('Spill',0,3,76,-10,73),('HearthB',-47,126,114,-21,26)]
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
