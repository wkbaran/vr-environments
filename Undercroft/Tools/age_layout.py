"""Local retrofit for the existing map, after district_layout.py. All coordinates in cm."""
from pathlib import Path
import runpy,unreal as u
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==p
A=u.get_editor_subsystem(u.EditorActorSubsystem)
F=u.EditorLoadingAndSavingUtils
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
live=globals().get('live_patch',False)
assert live or globals().get('generated',False)
if live:
 assert not lv.is_in_play_in_editor() and not F.get_dirty_map_packages() and not F.get_dirty_content_packages()
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name()=='/Game/Undercroft/Maps/L_Undercroft.L_Undercroft'
prefix='Undercroft | '
actors={a.get_actor_label()[len(prefix):]:a for a in A.get_all_level_actors() if a.get_actor_label().startswith(prefix)}
base='/Game/Undercroft/'
plan={'Noodle %03d'%i:key for i,key in enumerate(['QuaySupper','NightSupper','QuaySupper','NightSupper','ShutterBay','QuaySupper','NightSupper'],1)}
plan['Quay / Arcade']='MarketDeck'
for i,v in enumerate([1,0,2,2,1,0,0,2,1,2,0,1],1):plan['Laundry %03d'%i]='WashLine'+str(v)
plan['Interlock 001']='ServiceBoard'
plan['Scullery 001']='UsedScullery'
plan['GalleyHandle 001']='HobKnobs'
world_modules={'Mezzanine 001':'PlyLoft','Console 001':'BenchPC','Keys 001':'Peripherals'}
plan.update(world_modules)
runpy.run_path(str(p/'Tools/equipment.py'),init_globals={'generated':True})
additions={'Mends':(0,0,0)}
keys=set(plan.values())|set(additions)
runpy.run_path(str(p/'Tools/import_kit.py'),init_globals={'only_meshes':keys})
mods={}
for key in keys:
 mesh=u.load_asset(base+'Meshes/SM_'+key)
 geom=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
 assert not any(geom.get_editor_property(k) for k in ['convex_elems','box_elems','sphere_elems','sphyl_elems']),key
 mats=[u.load_asset(base+'Materials/M_'+str(s.get_editor_property('material_slot_name')).split('_')[1]) for s in mesh.get_editor_property('static_materials')]
 for i,slot in enumerate(mesh.get_editor_property('static_materials')):
  override={('PlyLoft','NL_Timber'):'Ply',('BenchPC','NL_Panel'):'RelayLCD'}.get((key,str(slot.get_editor_property('material_slot_name'))))
  if override:mats[i]=u.load_asset(base+'Materials/M_'+override)
 assert all(mats),key
 mods[key]=mesh,mats
def put(a,key):
 c=a.get_component_by_class(u.StaticMeshComponent);a.modify();c.modify()
 mesh,mats=mods[key]
 c.set_static_mesh(mesh);c.set_editor_property('override_materials',mats)
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 assert all(c.get_material(i)==m for i,m in enumerate(mats))
def place(a,x,y,z):
 a.modify();a.set_actor_location(u.Vector(x,y,z),False,True)
selected=A.get_selected_level_actors()
assert all(k in actors for k in plan)
with u.ScopedEditorTransaction('Night market and repair shop'):
 for k,key in plan.items():put(actors[k],key)
 for name in world_modules:
  a=actors[name]
  a.set_actor_transform(u.Transform(),False,True)
 # Keep the ladder opening clear of the large flight case.
 place(actors['Stack 008'],-769,-146.8,274.4)
 for key,xyz in additions.items():
  name='Repairs / '+key
  a=actors.get(name)
  if not a:
   a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*xyz));a.set_actor_label(prefix+name)
  else:place(a,*xyz)
  put(a,key)
  a.get_component_by_class(u.StaticMeshComponent).set_editor_property('cast_shadow',False)
 for name,x,y,z,power,radius in [('Instrument cupboard',-410,-374,167,.82,82),('Low food stall',1940,173,-796,330,416),('Quay / Arcade spill',1766,114,-917,310,517)]:
  a=actors[name];place(a,x,y,z)
  c=a.get_component_by_class(u.PointLightComponent);c.modify()
  if name=='Instrument cupboard':c.set_editor_property('specular_scale',.006)
  for field,value in [('attenuation_radius',radius),('intensity',power),('source_radius',28),('soft_source_radius',18),('source_length',96)]:
   c.set_editor_property(field,float(value))
 for k,a in actors.items():
  if k.startswith('Walkup') and abs(a.get_actor_location().z+1355)<1 and abs(a.get_actor_location().y)<900:
   a.modify();a.set_actor_scale3d(u.Vector(1,1,2.97/[3.321,3.651,3.481][int(k[6])]))
 # Leave haze on the entire built district, stop before the distant sky mesh.
 fog=actors['Steam'].get_component_by_class(u.ExponentialHeightFogComponent)
 fog.modify();fog.set_editor_property('fog_cutoff_distance',100000.)
 place(actors['Vapour 005'],1902,266,-644)
 A.set_selected_level_actors(selected)
runpy.run_path(str(p/'Tools/evening_layout.py'),init_globals={'generated':True})
runpy.run_path(str(p/'Tools/weathering.py'),init_globals={'generated':True})
if live:assert lv.save_current_level()
result=(len(plan),len(additions),len(F.get_dirty_map_packages()),len(F.get_dirty_content_packages()))
