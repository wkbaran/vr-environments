"""Optional live editor review. Coordinates in UE cm. Restores prior camera."""
from pathlib import Path
import unreal as u,runpy
root=Path(__file__).resolve().parents[1]
queue=runpy.run_path(str(root.parent/'VRWorkflow/capture_views.py'))['capture']
views=[
 ('Spire',-222,-58,129,3.2,19),
 ('Gallery',1100,2000,755,1,64),
 ('CupLeft',-167.5,-24.2,74,-38,3),
 ('CupRight',-167.5,-17.8,74,-38,3),
 ('Welt',-171,-111,58,-19,150),
 ('Floor',-114,-102,37,-31,155),
 ('Books',-184,123,153,-15,81),
 ('Return',-74,124,127,-6,72),
 ('Glass',-45,-194,128,-7,69),
 ('North',-44,-188,140,4,-14),
 ('RainRoom',-269,-126,143,-11,37),
 ('Reverse',-67,-107,135,-12,148),
 ('Throw',-186,-79,104,-24,147),
 ('Lamp',-145,140,102,-9,72),
 ('Pendant',-249,-60,145,36,29),
 ('Leaves',-41,-191,97,-27,-8),
 ('Journal',-156,27,70,-38,6),
 ('Drop',-24,-48,153,-65,20),
 ('Garden',1400,3190,1170,-22,65),
 ('SpireLater',-222,-58,129,3.2,19)]
if '-verdantgardenreview' in u.SystemLibrary.get_command_line().lower():
 views=[
 ('Door',-166,-136,139,7,-126),
 ('WindowThrow',-136,-130,116,-31,-36),
 ('DayPillow',-141,-101,122,-25,133),
 ('NookPillow',-234,47,139,-23,158),
 ('TreeLine',-43,-202,130,4,-36),
 ('Ravine',-222,-58,129,1,28),
 ('Weir',4010,2995,560,-10,47),
 ('Plunge',4440,3910,-395,-26,50),
 ('Galleries',-65,-81,131,5,57),
 ('Roots',-34,57,112,-12,58),
 ('WeirLater',4010,2995,560,-10,47),
 ('RavineLater',-222,-58,129,1,28)]
if '-verdantspillreview' in u.SystemLibrary.get_command_line().lower():
 views=[
 ('Left',-25,-110,132,7,-49),
 ('MainLeft',-222,-58,129,0,-12.44),
 ('OpenLeft',-16,-180,130,5,-40),
 ('West',-14,-202,138,6,-47),
 ('TreeLine',-43,-202,130,4,-36),
 ('Ravine',-222,-58,129,1,28),
 ('Weir',4010,2995,560,-10,47),
 ('Plunge',4440,3910,-395,-26,50),
 ('Lip',4450,4740,-745,-22,40),
 ('Galleries',-65,-81,131,5,57),
 ('Roots',-34,57,112,-12,58),
 ('PlungeLater',4440,3910,-395,-26,50)]
if '-verdantcrownreview' in u.SystemLibrary.get_command_line().lower():
 views=[
 ('Seat',-222,-58,129,1,28),
 ('Spire',-222,-58,129,3.2,19),
 ('Skyline',-42,-156,134,4,5),
 ('Pillow',-222,-119,90,4,28),
 ('Upper',-48,-114,128,13,6),
 ('Crown',17600,-1200,10500,5,10),
 ('Front',18400,-620,1800,1,8),
 ('Flank',22200,11000,4600,6,-45),
 ('West',-14,-202,138,6,-47),
 ('Lower',-39,10,126,-23,5),
 ('SpireLater',-222,-58,129,3.2,19),
 ('UpperLater',-48,-114,128,13,6)]
if '-verdantsquallreview' in u.SystemLibrary.get_command_line().lower():
 views=[
 ('Overhead',-25,-100,125,23,6),
 ('Sky',-40,-95,136,14,15),
 ('Spire',-222,-58,129,3.2,19),
 ('Basin',-38,21,125,-13,16),
 ('Right',-48,-114,128,-6,36),
 ('Gap',14300,3500,-1170,-12,12),
 ('West',-41,-166,127,-2,-29),
 ('Roof',16600,-1600,4550,-13,-20),
 ('Glass',-109,-85,132,0,12),
 ('Trees',-41,95,129,-5,52),
 ('Seat',-222,-58,129,-6,28),
 ('Low',-37,15,106,-29,8),
 ('GlassLater',-109,-85,132,0,12),
 ('SkyLater',-40,-95,136,14,15),
 ('OverheadLater',-25,-100,125,23,6),
 ('SpireLater',-222,-58,129,3.2,19)]
if '-verdantliftreview' in u.SystemLibrary.get_command_line().lower():
 views.insert(1,('Car',17400,-550,-2180,0,1))
 views.append(('CarLater',17400,-550,-2180,0,1))
command=u.SystemLibrary.get_command_line().lower()
if all(flag in command for flag in ('-verdantglassreview','-verdantclosereview','-renderoffscreen')):
 views.extend([('PaneOn',-86,-128,128,-5,56),('PaneOff',-86,-128,128,-5,56)])
 glass_obj=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Verdant | Glass')
 def hide_after_lit(t):
  if (folder/'PaneOn.png').exists():
   u.unregister_slate_post_tick_callback(hide_token)
   glass_obj.get_component_by_class(u.StaticMeshComponent).set_visibility(False)
   glass_obj.set_is_temporarily_hidden_in_editor(True)
   print('VERDANT HIDDEN GLASS TEST',glass_obj.is_temporarily_hidden_in_editor())
 hide_token=u.register_slate_post_tick_callback(hide_after_lit)
folder=queue(root,'/Game/Verdant/Maps/L_Verdant',views)
print('VERDANT CLOSE VIEWS',folder)

# Only keep a dedicated offscreen editor alive when explicitly requested.
if '-verdantclosereview' in u.SystemLibrary.get_command_line().lower():
 import time
 deadline=time.monotonic()+130
 def stop(t):
  if not u._vr_capture_busy or time.monotonic()>deadline:
   u.unregister_slate_post_tick_callback(handle)
   if not (folder/'complete.txt').exists():
    u.log_error('Incomplete Verdant close review '+str(folder))
   u.EditorPythonScripting.set_keep_python_script_alive(False)
 handle=u.register_slate_post_tick_callback(stop)
 u.EditorPythonScripting.set_keep_python_script_alive(True)
