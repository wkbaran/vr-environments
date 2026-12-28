"""Shared service-bay layout for the saved map and the rebuild. UE cm. No per-pack material overrides."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='Undercroft' and root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
A=u.get_editor_subsystem(u.EditorActorSubsystem)
F=u.EditorLoadingAndSavingUtils
E=u.EditorAssetLibrary
live=globals().get('live_patch',False)
first=globals().get('first_patch',False)
prefix='Undercroft | Bay17 / '
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
if live:
 assert not lv.is_in_play_in_editor() and not F.get_dirty_map_packages() and not F.get_dirty_content_packages()
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name()=='/Game/Undercroft/Maps/L_Undercroft.L_Undercroft'
assert live or globals().get('generated')==True
props=[]
raised=['ReturnDuct','BenchExtract','FeedLines','Dogleg']
services=raised+['HighBay','SalvagedLights','CableSwags','RiserCaps']
# Balance the two existing pendants and the bench task light with a little light against the ceiling.
lights=[('Duct return',-330,93,312,46,312,(255,181,108)),
 ('Work light return',-405,-244,297,32,253,(150,203,220)),
 ('Shelf return',-583,96,323,27,223,(249,182,118)),
 ('Street return',-90,-41,301,23,211,(123,191,227)),
 ('Salvage A',-107.6,-232.5,341,24,208,(114,217,244)),
 ('Salvage B',-107.6,-338.,341,17,179,(105,202,222)),
 ('Salvage C',-265.6,-290.6,341,26,215,(113,207,236)),
 ('Salvage D',-518.6,118.8,365,21,171,(147,214,225)),
 ('Repair light',-504,-335,144,12,161,(255,214,162))]
meshes={}
def load(key,path):
 mesh=u.load_asset(path)
 assert mesh and isinstance(mesh,u.StaticMesh),key
 mats=[]
 for slot in mesh.get_editor_property('static_materials'):
  if key in services:
   n=str(slot.get_editor_property('material_slot_name')).split('_')[1]
   mat=u.load_asset('/Game/Undercroft/Materials/'+('Inspection/M_Glow' if key=='SalvagedLights' and n=='Ice' else 'M_'+n))
  else:mat=slot.material_interface
  assert mat,key
  mats.append(mat)
 meshes[key]=(mesh,mats)
for key in services:load(key,'/Game/Undercroft/Meshes/SM_'+key)
before=list(A.get_all_level_actors())
old=[a for a in before if a.get_actor_label().startswith(prefix)]
if first:
 assert not old
 for name,x in [('Waybill 002',-480.2),('HandMeter 001',-404.9),('TestKit 001',-364.8)]:
  group=[a for a in before if a.get_actor_label()=='Undercroft | '+name and abs(a.get_actor_location().x-x)<.01]
  assert len(group)==1,name
  old.extend(group)
elif live:assert len(old)>=len(services)
if live:
 old.extend(a for a in before if a.get_actor_label()=='Undercroft | RelayShell 001')
created=[]
def put(cls,key,x,y,z,yaw=0):
 a=A.spawn_actor_from_class(cls,u.Vector(x,y,z),u.Rotator(yaw=yaw,pitch=0,roll=0))
 assert a
 created.append(a)
 return a
names=[]
try:
 for key,x,y,z,yaw in [(k,0,0,32 if k in raised else 0,0) for k in services]+props:
  m,mats=meshes[key]
  if key not in services:
   bounds=m.get_bounds();z+=bounds.box_extent.z-bounds.origin.z
  a=put(u.StaticMeshActor,key,x,y,z,yaw)
  names.append(key)
  c=a.get_component_by_class(u.StaticMeshComponent)
  c.set_static_mesh(m)
  if key in services:
   for idx,mat in enumerate(mats):c.set_material(idx,mat)
  c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  c.set_editor_property('cast_shadow',key!='HighBay')
 for key,x,y,z,power,spread,tint in lights:
  a=put(u.PointLight,key,x,y,z)
  names.append(key)
  a.set_editor_property('tags',[u.Name('UndercroftLantern')])
  c=a.get_component_by_class(u.PointLightComponent)
  c.set_mobility(u.ComponentMobility.MOVABLE)
  for field,value in dict(intensity=power,intensity_units=u.LightUnits.LUMENS,attenuation_radius=spread,light_color=u.Color(r=tint[0],g=tint[1],b=tint[2],a=255),cast_shadows=False,source_radius=24.,soft_source_radius=16.,specular_scale=.19).items():
   c.set_editor_property(field,value)
except Exception:
 for a in created:A.destroy_actor(a)
 raise
for a in old:assert A.destroy_actor(a)
for a,key in zip(created,names):a.set_actor_label(prefix+key)
A.set_selected_level_actors([])
if live:
 import runpy
 runpy.run_path(str(root/'Tools/district_layout.py'),init_globals={'generated':True})
 assert lv.save_current_level()
result=[len(old),len(created),len(A.get_all_level_actors()),len(F.get_dirty_content_packages()),len(F.get_dirty_map_packages())]
print('SERVICE_LAYOUT',result)
