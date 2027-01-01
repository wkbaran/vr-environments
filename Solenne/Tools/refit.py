import runpy
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='Solenne' and root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
runpy.run_path(str(root/'Tools/import_fixtures.py'))
world=u.EditorLoadingAndSavingUtils.load_map('/Game/Solenne/Maps/L_Solenne')
assert world and world.get_name()=='L_Solenne'
actors={a.get_actor_label().removeprefix('Solenne | '):a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
def vec(v):return tuple(round(q,2) for q in (v.x,v.y,v.z))
# Exact labels from the enhanced map. Positions in UE centimetres.
placements={
 'Aloe 001':('SM_Aloe',(-412,-224,240.6),(-416,-153,78.5),None),
 'Monographs 001':('SM_Monographs',(-416,-153,78.5),(-412,-224,240.5),None),
 'Fig 002':('SM_Fig',(-418,-58,240.5),(-416,-107.9,132.06),(.325,.325,.325)),
 'Bronze 001':('SM_Bronze',(-416,-107.9,132.5),(-418,-58,240.5),None),
 'Shutter 001':('SM_Shutter',(-9.2,26,14.6),(0,0,0),(1,1,1)),
}
vinyl=u.load_asset('/Game/Solenne/Materials/M_Vinyl')
assert vinyl
for key,(name,old,new,scale) in placements.items():
 a=actors[key]
 assert a.static_mesh_component.static_mesh.get_name()==name
 assert vec(a.get_actor_location()) in (old,new),(key,vec(a.get_actor_location()))
 a.modify()
 a.static_mesh_component.modify()
 a.set_actor_location(u.Vector(*new),False,True)
 if scale:a.set_actor_scale3d(u.Vector(*scale))
 assert vec(a.get_actor_location())==new
 o,e=a.get_actor_bounds(False)
 print('ATELIER fitted',key,vec(o-e),vec(o+e))
 if key in ('Aloe 001','Fig 002'):assert (o+e).z<new[2]+47
a=actors['Deck 001']
c=a.static_mesh_component
assert c.static_mesh.get_name()=='SM_Deck'
slot=c.get_material_index('NL_Rust')
assert slot>=0 and c.get_material(slot).get_name() in ('M_Rust','M_Vinyl')
a.modify()
c.modify()
c.set_material(slot,vinyl)
assert c.get_material(slot)==vinyl
assert u.EditorLoadingAndSavingUtils.save_map(world,'/Game/Solenne/Maps/L_Solenne')
print('ATELIER saved',world.get_path_name(),len(actors))
