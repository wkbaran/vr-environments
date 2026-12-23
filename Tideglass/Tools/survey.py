import unreal as u
from pathlib import Path
p=Path(__file__).resolve().parents[1]
a=u.get_editor_subsystem(u.EditorActorSubsystem)
l=u.get_editor_subsystem(u.LevelEditorSubsystem)
l.load_level('/Game/Retreat/Maps/L_RainCity_V2')
with (p/'Review/actors.txt').open('w') as f:
 for o in a.get_all_level_actors():
  v=o.get_actor_location()
  print(str(o.get_folder_path()),o.get_actor_label(),o.get_class().get_name(),*[round(t) for t in v.to_tuple()],*[c.static_mesh.get_name() for c in o.get_components_by_class(u.StaticMeshComponent) if c.static_mesh],sep='|',file=f)

