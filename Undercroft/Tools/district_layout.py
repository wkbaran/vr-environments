"""Apply named replacements only, preserving rail spline, train actors, lights and user edits."""
import unreal as u
from pathlib import Path
import math,random,json,runpy
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
A=u.get_editor_subsystem(u.EditorActorSubsystem)
F=u.EditorLoadingAndSavingUtils
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
live=globals().get('live_patch',False)
assert live or globals().get('generated',False)
if live:
 assert not lv.is_in_play_in_editor() and not F.get_dirty_map_packages() and not F.get_dirty_content_packages()
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name()=='/Game/Undercroft/Maps/L_Undercroft.L_Undercroft'
keys=json.loads((p/'Art/Exchange/district.json').read_text())
base='/Game/Undercroft/'
if not all(u.EditorAssetLibrary.does_asset_exist(base+'Meshes/SM_'+k) for k in keys):
 runpy.run_path(str(p/'Tools/import_kit.py'),init_globals={'only_meshes':keys})
loaded={}
S=None if '-run=pythonscript' in u.SystemLibrary.get_command_line().lower() else u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
# Preserve all modelling at arm's length. Reduce subpixel bevels on the far shelves.
shelf_lods={'FlightCases','ColdRack0','ColdRack1','Sprays','PullBins','Freight0','Freight1'}
for key in keys:
 mesh=u.load_asset(base+'Meshes/SM_'+key)
 if S and key in shelf_lods and not globals().get('check_only',False) and S.get_lod_count(mesh)==1:
  options=u.StaticMeshReductionOptions(auto_compute_lod_screen_size=False,reduction_settings=[
   u.StaticMeshReductionSettings(percent_triangles=q,screen_size=h) for q,h in ((1.,1.),(.48,.29),(.22,.115))])
  mesh.modify()
  S.set_lods(mesh,options)
  assert S.get_lod_count(mesh)==3,key
  assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
 geom=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
 fields=['convex_elems','box_elems','sphere_elems','sphyl_elems']
 if any(geom.get_editor_property(k) for k in fields):
  mesh.modify()
  for k in fields:geom.set_editor_property(k,[])
  mesh.get_editor_property('body_setup').set_editor_property('agg_geom',geom)
  assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
 slots=[str(s.get_editor_property('material_slot_name')).split('_')[1] for s in mesh.get_editor_property('static_materials')]
 mats=[u.load_asset(base+'Materials/M_'+s) for s in slots]
 assert all(mats),key
 loaded[key]=mesh,mats
prefix='Undercroft | '
actors={a.get_actor_label()[len(prefix):]:a for a in A.get_all_level_actors() if a.get_actor_label().startswith(prefix) and isinstance(a,u.StaticMeshActor)}
def comp(a):return a.get_component_by_class(u.StaticMeshComponent)
def move(a,x,y,z,yaw=None,s=None):
 a.modify()
 if s is not None:a.set_actor_scale3d(u.Vector(*s))
 rot=a.get_actor_rotation() if yaw is None else u.Rotator(pitch=0,yaw=yaw,roll=0)
 a.set_actor_location_and_rotation(u.Vector(x,y,z),rot,False,True)
def swap(a,key):
 m,mats=loaded[key];c=comp(a);a.modify();c.modify()
 if key.startswith('ExpressCab'):
  # Keep each carriage's existing glass, cabin lighting and trim.
  names=lambda mesh:[str(s.get_editor_property('material_slot_name')).split('_')[1] for s in mesh.get_editor_property('static_materials')]
  old={name:c.get_material(i) for i,name in enumerate(names(c.static_mesh))}
  mats=[old.get(name,mat) for name,mat in zip(names(m),mats)]
 c.set_static_mesh(m);c.set_editor_property('override_materials',mats)
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 assert c.static_mesh==m and all(c.get_material(i)==mat for i,mat in enumerate(mats))
def add(key,x,y,z):
 label='District / '+key
 a=actors.get(label)
 if not a:
  a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x,y,z))
  a.set_actor_label(prefix+label)
 else:move(a,x,y,z)
 swap(a,key)
 comp(a).set_editor_property('cast_shadow',False)
# Lay out purchased instruments on their actual contact surfaces. Keep the galley bowl unchanged.
props=[]
plan=[]
extras=[('SortBins 001',-520,-394.2,183.9,90,(.76,)*3),('Iron 001',-495,-392.9,85.7,90,None),('Repair 001',-293,-354,85.7,83,None)]
for key,*pos in extras:plan.append((actors[key],*pos))
replacements={'Cutout':'TerminatedBank','Receiver':'Portable','Stack':'FlightCases','SortBins':'PullBins','Tins':'Sprays','TrackWeb':'LineFascia','Pier':'SignalPier'}
swaps=[]
rng=random.Random(1701)
high=[]
for label,a in sorted(actors.items()):
 k=label.split()[0]
 v=a.get_actor_location()
 key=replacements.get(k)
 if k in ['Servers','Parcels']:key=('ColdRack' if k=='Servers' else 'Freight')+str(int(label[-3:])%2)
 if k.startswith('LineCar'):key='ExpressCab'+k[-1]
 if k=='Viaduct':key='LocalWay' if abs(v.x-1200)<1 and abs(v.y)<2500 else 'ThroughWay'
 if label=='Quay / Arcade':key='ShopWalk'
 if key:
  assert comp(a).static_mesh.get_name() in ('SM_'+label.split(' / ')[-1].split()[0],'SM_'+key) or (key=='ShopWalk' and comp(a).static_mesh.get_name()=='SM_MarketDeck'),label
  swaps.append((a,key))
 # Origin is 236 m below Solenne floor 68. Preserve the short infill blocks.
 if k in ('Crown0','Crown1','Crown2','TerraceTower','Oriel'):
  h={'Crown0':203,'Crown1':255,'Crown2':257,'TerraceTower':215,'Oriel':155}[k]
  plan.append((a,v.x,v.y,h*100,None,None))
 if k.startswith('Spire') and v.x>10900:
  height=rng.uniform(147,328)
  nominal=[98,128,164,200,132,240][int(k[-1])]
  scale=height/nominal
  high.append(round(height))
  plan.append((a,v.x,v.y,0,None,(1,1,scale)))
assert len(high)>25 and len(swaps)>90
if not globals().get('check_only',False):
 selected=A.get_selected_level_actors()
 with u.ScopedEditorTransaction('Undercroft district and bench'):
  for a,key in swaps:swap(a,key)
  for entry in plan:move(*entry)
  add('OrielPlinth',16200,2300,0)
  add('WardServices',0,0,0)
  add('CanalDetails',0,0,0)
  A.set_selected_level_actors(selected)
 runpy.run_path(str(p/'Tools/age_layout.py'),init_globals={'generated':True})
 if live:assert lv.save_current_level()
result=[len(swaps),len(props),len(high),min(high),max(high),len(F.get_dirty_content_packages()),len(F.get_dirty_map_packages())]
