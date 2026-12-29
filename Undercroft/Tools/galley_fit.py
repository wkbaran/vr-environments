"""Apply the Bay 17 rear rack, breaker and galley in the saved level for the standalone edition."""
from pathlib import Path
import unreal as u,json
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
S=u.get_editor_subsystem
L=S(u.LevelEditorSubsystem)
F=u.EditorLoadingAndSavingUtils
A=S(u.EditorActorSubsystem)
assert F.load_map('/Game/Undercroft/Maps/L_Undercroft')
w=S(u.UnrealEditorSubsystem).get_editor_world()
assert w.get_path_name()=='/Game/Undercroft/Maps/L_Undercroft.L_Undercroft' and not L.is_in_play_in_editor() and not getattr(u,'_vr_capture_busy',False)
assert not F.get_dirty_map_packages() and not F.get_dirty_content_packages()
actors={a.get_actor_label().removeprefix('Undercroft | '):a for a in A.get_all_level_actors()}
folder=p/'Art/Galley'
data=json.loads((folder/'manifest.json').read_text())
base='/Game/Undercroft/'
dst=base+'Meshes'
plan={'Stores 002':('Stores','PantryTray'),'StockRack 003':('StockRack','GardenRack'),'Scullery 001':('UsedScullery','GalleyFit'),'Breakers 001':('Breakers','ServicePanel'),'LateDinner 001':('LateDinner','Gyoza'),'Cups 001':('Cups','DryMugs'),'Cups 002':('Cups','DryMugs')}
plan['Stores 001']=('Stores','PantryTray')
for i,variant in enumerate((0,1,2,1,0,2,3,1,0,2,3,1,3),1):
 plan['Tins %03d'%i]=('Sprays','Supplies'+str(variant))
moves={
 # The mesh carries the doubled dimensions. Keep each shelf's original scale.
 'Tins 001':(-408,-393.6,140,90,None),
 'Tins 003':(-508.9,363.8,163.671,-90,None),
 'Tins 004':(-45.2,289,57,178,None),
 'Tins 005':(-37.6,216,57,175,None),
 'Tins 007':(-221,-389.8,164.64,93,None),
 'Tins 008':(-257,-389.8,164.64,88,None),
 'Tins 010':(-620,357.6,48.963,-95,None),
 'Tins 011':(-633,76,274.4,4,None),
 'Tins 012':(-702,35,274.4,7,None),
 'Tins 013':(-22,293,57,177,None),
 'Parcels 017':(-28,254,57,174,None),
 'Stores 001':(-42.1,288.4,146,174,.88),
 'Stores 002':(-669,351.5,88.477,-84,.86),
 'Breakers 001':(-671,-186,108.7,90,1),
 'LateDinner 001':(-766.5,-132,87.9,0,1),
 'Cups 002':(-790,144,87.9,-4,1),
 'Cups 001':(-625,353,168.364,-82,.97),
 'Monographs 004':(-678,352.8,168.364,None,None),
 'Badges 002':(-654.5,361.2,168.364,None,None),
 'Aloe 004':(-639.8,345,125.414,None,None),
 'Fig 003':(-719,352,124.742,None,None),
 'Receiver 003':(-665,348,125.414,-98,.84)
}
def component(n):return actors[n].get_component_by_class(u.StaticMeshComponent)
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def shapes(mesh):
 g=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
 return [len(g.get_editor_property(q)) for q in ('convex_elems','box_elems','sphere_elems','sphyl_elems')]
collision={n:component(n).get_collision_enabled() for n in set(plan)|set(moves)}
for n,(old,new) in plan.items():
 assert component(n).static_mesh.get_name() in ('SM_'+old,'SM_'+new),n
 assert not any(shapes(component(n).static_mesh)),n
assert component('Receiver 003').static_mesh.get_name() =='SM_Portable'
cache={}
for key in data:
 mesh=u.load_asset(dst+'/SM_'+key)
 assert mesh and not any(shapes(mesh)),key
 slots=[str(s.get_editor_property('material_slot_name')).split('.')[0].split('_')[1] for s in mesh.get_editor_property('static_materials')]
 assert set(slots)==set(data[key]['slots']),key
 materials=[u.load_asset(base+'Materials/M_'+k) for k in slots]
 assert all(materials),key
 cache[key]=mesh,materials
assert not F.get_dirty_content_packages()
assert not F.get_dirty_map_packages() or (all(q.get_path_name()==w.get_path_name().split('.')[0] for q in F.get_dirty_map_packages()))
with u.ScopedEditorTransaction('Galley supper and reachable shelf plants'):
 for n,(_,key) in plan.items():
  a=actors[n];c=component(n);a.modify();c.modify()
  mesh,mats=cache[key]
  c.set_static_mesh(mesh);prop(c,override_materials=mats,cast_shadow=True)
  if c.get_collision_enabled()!=collision[n]:c.set_collision_enabled(collision[n])
  assert c.static_mesh==mesh and c.get_materials()==mats
 for n,(x,y,z,yaw,s) in moves.items():
  a=actors[n];a.modify()
  if s:a.set_actor_scale3d(u.Vector(s,s,s))
  if yaw is not None:a.set_actor_rotation(u.Rotator(roll=0,pitch=0,yaw=yaw),False)
  a.set_actor_location(u.Vector(x,y,z),False,True)
  if n=='Receiver 003':
   c=component(n);c.modify();prop(c,cast_shadow=True)
  assert (a.get_actor_location()-u.Vector(x,y,z)).length()<.02,n
 for n in collision:assert component(n).get_collision_enabled()==collision[n],n

assert F.save_map(w,'/Game/Undercroft/Maps/L_Undercroft')
print('GALLEY_OK',len(plan),len(moves),len(cache))
