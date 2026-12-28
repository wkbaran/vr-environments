"""Optional local Fab detail pass. Place only verified packages. All coordinates are centimetres."""
import unreal as u
import math
REQUIRED=['/Game/CitySampleBuildings/Building/CH/D/Kit_Bldg_CHD_L4_A/Mesh/SM_BLDG_CHD_L4_A_Wall_01_N1','/Game/CyberpunkUrbanEssentials/Models/SM_StreetLightB','/Game/CyberpunkUrbanEssentials/Models/SM_Bench']
def furnish_district(spawn,mats,rise,terrace_rise,outlook):
 # Set the generated facade usage here. UE 5.9 sets the lamp instance usage on first draw.
 # After a clean Fab install, save the prompted MI_StreetLightB-Light usage change and rerun Review.
 for path in ['/Game/Solenne/Materials/M_Panel' ]:
  m=u.load_asset(path)
  assert m and isinstance(m,u.Material)
  if not m.get_editor_property('used_with_instanced_static_meshes'):
   m.set_editor_property('used_with_instanced_static_meshes',True)
   u.MaterialEditingLibrary.recompile_material(m)
   assert u.EditorAssetLibrary.save_loaded_asset(m,False)
 external=[]
 def module(label,path,poses,overrides=None):
  mesh=u.load_asset(path)
  assert mesh and mesh.get_num_triangles(0)>0,path
  a=spawn(u.StaticMeshActor,'Fab '+label,outlook['fabMount'](label,rise,terrace_rise))
  base=a.get_component_by_class(u.StaticMeshComponent)
  base.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  # Use the actor root as an instance host, preserving the source assets.
  part=u.get_engine_subsystem(u.SubobjectDataSubsystem)
  handle=part.k2_gather_subobject_data_for_instance(a)[0]
  params=u.AddNewSubobjectParams(parent_handle=handle,new_class=u.InstancedStaticMeshComponent)
  new,err=part.add_new_subobject(params=params)
  assert not str(err),str(err)
  c=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(new))
  c.set_mobility(u.ComponentMobility.STATIC)
  c.set_static_mesh(mesh)
  c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  c.set_editor_property('cast_shadow',False)
  for i,mat in (overrides or {}).items():
   c.set_material(i,mats[mat])
  for x,y,z,yaw,sx,sy,sz in poses:
   c.add_instance(u.Transform(location=[x,y,z],rotation=u.Rotator(yaw=yaw,pitch=0,roll=0),scale=[sx,sy,sz]))
  assert c.get_instance_count()==len(poses)
  external.append((label,len(poses),mesh.get_num_triangles(0)))
 # CHD local front normal +X. Glass is at X -397.48. Span 825 and nominal story 548.55.
 bays=[]
 for floor in range(1,18):
  if floor%10 in (0,1):continue
  for bay in range(3):
   bays.append((4500+800*bay,-2050+51+397.48,2100-394*floor,90,1,800/825,394/548.55))
  for bay in range(2):
   bays.append((4500-53-397.48,-4550+825*bay,2100-394*floor,180,1,1,394/548.55))
 module('West copper bays','/Game/CitySampleBuildings/Building/CH/D/Kit_Bldg_CHD_L4_A/Mesh/SM_BLDG_CHD_L4_A_Wall_01_N1',bays,{0:'Panel'})
 # The Exchange public deck follows the foreground tower. Keep outside the roof access core.
 lamps=[];benches=[]
 for angle in (83,158,225,282):
  t=math.radians(angle)
  x,y=math.cos(t),math.sin(t)
  lamps.append((7500+576*x,200+576*y,-1206,angle+180,1,1,1))
 for angle in (110,191,255):
  t=math.radians(angle)
  benches.append((7500+493*math.cos(t),200+493*math.sin(t),-1206,angle+90,1,1,1))
 module('Terrace lanterns','/Game/CyberpunkUrbanEssentials/Models/SM_StreetLightB',lamps)
 module('Terrace benches','/Game/CyberpunkUrbanEssentials/Models/SM_Bench',benches)
 u.log('SOLENNE_LOCAL_FAB '+str(external))
 return external
