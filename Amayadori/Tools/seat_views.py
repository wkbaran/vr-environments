"""Create and wire desktop seat shortcuts for an idle staging map in UE 5.9."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve() in (root,root/'Saved/Probe')
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not editor.get_game_world() and editor.get_editor_world().get_path_name().split('.')[0]=='/Game/Amayadori/Maps/L_Amayadori'
A=u.get_editor_subsystem(u.EditorActorSubsystem)
B=u.BlueprintToolset
p='/Game/Amayadori/Controls/BP_SeatViews'
views=[('One','home'),('Two','window'),('Three','pillow'),('Four','tea')]
if not u.EditorAssetLibrary.does_asset_exist(p):
 bp=B.create('/Game/Amayadori/Controls','BP_SeatViews',u.Actor)
 g=B.get_graph(bp,'EventGraph')
 for key,n in views:
  B.add_object_variable(bp,'Seat_'+n,u.CameraActor)
 B.compile_blueprint(bp)
 groups=[]
 for i,(key,n) in enumerate(views):
  y=i*485
  e=B.add_event(bp,'entry Key|'+key,u.IntPoint(0,y))
  c=B.create_node(g,'GameplayStatics.GetPlayerController',u.IntPoint(178,y+136))
  v=B.create_node(g,'self.Seat_'+n,u.IntPoint(256,y+291))
  dest=B.create_node(g,'PlayerController.SetViewTargetWithBlend',u.IntPoint(605,y))
  groups.append([e,c,v,dest])
 for i,row in enumerate(groups):
  infos=B.get_node_infos(row)
  for idx in range(3):
   B.connect_pins(infos[idx].output_pins[0].pin_id,infos[3].input_pins[idx].pin_id)
 result=B.compile_blueprint(bp)
 for key,n in views:
  u.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp,'Seat_'+n,True)
 B.compile_blueprint(bp)
else:
 bp=u.load_asset(p)
a={o.get_actor_label().split(' | ')[-1]:o for o in A.get_all_level_actors()}
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
assert u.EditorAssetLibrary.save_loaded_asset(bp,True)
actor=a.get('Seat views')
if not actor:
 actor=A.spawn_actor_from_class(bp.generated_class(),u.Vector(-400,0,30))
 actor.set_actor_label('Amayadori | Seat views')
actor.set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0)
for key,n in views:
 actor.set_editor_property('Seat_'+n,a['View '+n])
 assert actor.get_editor_property('Seat_'+n)==a['View '+n]
