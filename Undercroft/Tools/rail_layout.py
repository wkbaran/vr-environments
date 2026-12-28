"""Shared rail view layout. Change only named pieces. The room and train keep their existing references."""
import unreal as u
from pathlib import Path
import runpy
p=Path(__file__).resolve().parents[1]
assert p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve() and p.name=='Undercroft'
A=u.get_editor_subsystem(u.EditorActorSubsystem)
prefix='Undercroft | '
tag=prefix+'Quay / '
before=list(A.get_all_level_actors())
base='/Game/Undercroft/'
def find(label):
 return [a for a in before if a.get_actor_label()==prefix+label]
def mat(k):
 m=u.load_asset(base+'Materials/M_'+k)
 assert m,k
 return m
assert globals().get('update',False) or globals().get('generated',False)
old=[a for a in before if a.get_actor_label().startswith(tag)]
for name in ['RouteMap 001','Dispatch 001','Balcony 001']:
 for obj in find(name):
  if name=='Balcony 001':assert abs(obj.get_actor_location().y+40)<.01
  old.append(obj)
if globals().get('update'):assert len(old)>=3
for a in old:assert A.destroy_actor(a)
def put(cls,key,x,y,z,yaw=0,pitch=0):
 a=A.spawn_actor_from_class(cls,u.Vector(x,y,z),u.Rotator(yaw=yaw,pitch=pitch,roll=0))
 assert a
 a.set_actor_label(tag+key)
 return a
for key,x,y,z,scale in [('NightNetwork',-598,-294.6,104.3,1),('DispatchSlips',-589.7,-81.4,71,1.18),('BayGuard',0,0,0,1),('LowerWard',0,0,0,1),('QuayReturns',0,0,0,1),('Apron',0,0,0,1),('Arcade',0,0,0,1)]:
 m=u.load_asset(base+'Meshes/SM_'+key)
 assert m,key
 a=put(u.StaticMeshActor,key,x,y,z)
 c=a.get_component_by_class(u.StaticMeshComponent)
 c.set_static_mesh(m)
 a.set_actor_scale3d(u.Vector(scale,scale,scale))
 for i,v in enumerate(m.get_editor_property('static_materials')):
  k=str(v.get_editor_property('material_slot_name')).split('_')[1]
  if key in ('NightNetwork','DispatchSlips') and k=='Paper':k=key
  if key=='BayGuard' and k=='Steel':k='Guard'
  if key=='LowerWard' and k=='Concrete':
   # Use the weathered road surface on the low road and sidewalks.
   k='Road'
  c.set_material(i,mat(k))
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 c.set_editor_property('cast_shadow',key not in ['Arcade','LowerWard'])
 if key in ['BayGuard','LowerWard']:print('RAIN_SLOT',key,c.get_material(0).get_name())
def light(name,x,y,z,power,radius,tint,size=30,interior=False):
 a=put(u.PointLight,name,x,y,z)
 if interior:a.set_editor_property('tags',[u.Name('UndercroftLantern')])
 c=a.get_component_by_class(u.PointLightComponent)
 c.set_mobility(u.ComponentMobility.MOVABLE)
 for k,v in dict(intensity=power,intensity_units=u.LightUnits.LUMENS,attenuation_radius=radius,light_color=u.Color(r=tint[0],g=tint[1],b=tint[2],a=255),cast_shadows=False,source_radius=size,soft_source_radius=size*.58,specular_scale=.19).items():c.set_editor_property(k,v)
light('Stair lip',163,-204,299,43,331,(253,157,77))
light('North lip',163,239,298,61,337,(121,213,255))
light('Dispatch',-532,-93,210,12,175,(255,206,149),21,True)
light('Map lip',-558,-294,183,2,123,(255,233,204),17,True)
light('Arcade spill',1654,93,-967,512,578,(255,149,82),71)
light('Brake light',651,-491,-1743,167,311,(233,41,21),55)
light('Crosswalk',714,586,-1548,712,584,(127,201,255),81)
light('Intake',345,23,-381,248,471,(96,191,237),51)
light('Delivery',1047,-516,-1503,842,721,(236,152,71),78)
light('West return',1014,-883,-320,548,509,(238,115,63),46)
light('East return',1014,883,-320,476,509,(73,161,220),46)
light('Tower',1614,-601,-1251,424,679,(199,47,98),65)
light('Shutters',318,301,-797,299,520,(238,151,77),47)
if not find('Seat 4'):
 x,y,z,pitch,yaw,*_=runpy.run_path(str(p/'Tools/layout.py'))['seats'][4]
 cam=put(u.CameraActor,'Railing',x,y,z,yaw,pitch)
 cam.get_component_by_class(u.CameraComponent).set_editor_property('constrain_aspect_ratio',False)
 cam.set_actor_label(prefix+'Seat 4')
A.set_selected_level_actors([])
print('RAIL_ACTORS',len(A.get_all_level_actors()))
