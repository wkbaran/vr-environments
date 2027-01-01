"""Fit the original shop repairs in the standalone edition, after workshop.py."""
import unreal as u,runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
art=root/'Art/Entry'
base='/Game/Undercroft/'
folder=base+'Entry'
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def node(k,x,y,**kw):return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+k),x,y),**kw)
def bind(a,k):assert M.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+k)),k
def import_file(f,**opts):
 task=prop(u.AssetImportTask(),filename=str(f),destination_path=folder,automated=True,save=False,replace_existing=True,replace_existing_settings=True,**opts)
 tools.import_asset_tasks([task])
 path=task.get_editor_property('imported_object_paths')[0]
 print('ENTRY IMPORT',path)
 return u.load_asset(path)

assert not any((root/'Content'/k).exists() for k in ['PrivateLinen','CyberpunkUrbanEssentials','CitySampleBuildings','BenchTableProps','PrivateABKit'])
for step,opts in [('downpour',{}),('patina',{'generated':True,'targets':['Concrete','Timber']})]:
 runpy.run_path(str(root/'Tools'/(step+'.py')),init_globals=opts)
mats={}
name='M_Entry_StairFrost'
m=E.load_asset(folder+'/'+name) if E.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
m.modify();M.delete_all_material_expressions(m)
bind(node('Constant3Vector',-330,-190,constant=u.LinearColor(.33,.22,.12,1)),'BASE_COLOR')
bind(node('Constant3Vector',-330,110,constant=u.LinearColor(.64,.325,.12,1)),'EMISSIVE_COLOR')
bind(node('Constant',-330,-20,r=.72),'ROUGHNESS')
M.recompile_material(m)
assert E.save_loaded_asset(m,False)
mats['StairFrost']=m
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
u.EditorLoadingAndSavingUtils.load_map('/Game/Undercroft/Maps/L_Undercroft')
actors={a.get_actor_label().removeprefix('Undercroft | '):a for a in A.get_all_level_actors()}
print('ENTRY ACTORS',[k for k in actors if any(x in k for x in ['Light','QuayReturns','Hooks','Drink_Lemon','AmberReagent','HighBay','Loom'])])
built={}
def swap(label,name):
 a=actors[label];c=a.get_component_by_class(u.StaticMeshComponent)
 if name in built:
  mesh,overrides=built[name]
  a.modify();c.modify();c.set_static_mesh(mesh);prop(c,override_materials=overrides)
  return
 opt=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
 prop(opt.static_mesh_import_data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False)
 mesh=import_file(art/('SM_'+name+'.fbx'),options=opt,factory=u.FbxFactory())
 slots=mesh.get_editor_property('static_materials')
 overrides=[]
 for i,slot in enumerate(slots):
  key=str(slot.material_slot_name).removeprefix('NL_')
  if name=='StairSconce' and key=='Glow':key='Entry_StairFrost'
  if name=='LockerThrow' and key=='Petrol':key='Pillow'
  if name=='HungNotice':
   key={'Steel':'OutsideSteel','Skin':'OutsideSkin','Concrete':'OutsideConcrete'}.get(key,key)
  if name=='BayLights' and key=='Ice':key='Inspection/M_Glow'
  v=mats.get(key[6:]) if key.startswith('Entry_') else u.load_asset(base+'Materials/'+(key if '/' in key else 'M_'+key))
  assert v,(key,name)
  overrides.append(v)
  mesh.set_material(i,v)
 assert E.save_loaded_asset(mesh,False)
 a.modify();c.modify();c.set_static_mesh(mesh);prop(c,override_materials=overrides)
 built[name]=(mesh,overrides)
 if name in ('Junctions','CabinetEnds'):c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 print('ENTRY READY',label,name,mesh.get_num_triangles(0),a.get_actor_bounds(False))
for label,name in [('Understairs 001','StairSconce'),('PartsCart 001','CardCart')]:swap(label,name)
if 'Drape 001' in actors:assert A.destroy_actor(actors['Drape 001'])
for label,power,radius in [('Upper access',83,243),('Relay stair glass',49,189)]:
 a=actors[label];c=a.get_component_by_class(u.PointLightComponent)
 print('STAIR LIGHT',label,c.get_editor_property('intensity'),c.get_editor_property('attenuation_radius'))
 a.modify();c.modify();prop(c,intensity=power,attenuation_radius=radius)
label='Galley end panels'
cabinet=actors['Scullery 001']
if label not in actors:
 a=A.spawn_actor_from_class(u.StaticMeshActor,cabinet.get_actor_location())
 a.set_actor_label('Undercroft | '+label);a.set_folder_path(cabinet.get_folder_path())
 actors[label]=a
actors[label].set_actor_transform(cabinet.get_actor_transform(),False,True)
swap(label,'CabinetEnds')
swap('Gather 001','LockerThrow')
a=actors['Gather 001'];a.modify()
a.set_actor_location(u.Vector(-55,-127,49.53),False,True)
for index in (1,2,3):swap('PipeRack %03d'%index,'PipeBands')
for index in (1,2):swap('StockRack %03d'%index,'SlottedRack')
for label,name in [('Catch 001','ServiceDrain'),('Bay17 / HighBay','JoinedBay'),('Bay17 / SalvagedLights','BayLights'),('Quay / QuayReturns','HungNotice'),('Loom 003','Junctions')]:swap(label,name)
for label in ['Loom 004']:
 if label in actors:assert A.destroy_actor(actors[label])
a=actors['Loom 003']
a.set_actor_location(u.Vector(0,0,0),False,True)

# Fit the original gear as one assembly inside the 114 cm recess.
for label in ['Hooks 001','Hangers 001','Collars 001']:
 if label in actors:
  a=actors[label]
  a.modify()
  a.set_actor_scale3d(u.Vector(1,.70,1))
  a.set_actor_location(u.Vector(-805.8,333,0),False,True)
  print('GEAR',label,a.get_actor_bounds(False))
for label,a in actors.items():
 if label.startswith('Parcels ') and abs(a.get_actor_location().x+442)<2 and abs(a.get_actor_location().z-163.7)<1:
  a.modify()
  a.set_actor_scale3d(u.Vector(.45,.45,.45))
 if label=='HandMeter 001':
  a.modify()
  a.set_actor_scale3d(u.Vector(.6075,.6075,.6075))
print('PUBLIC_ROOM',[(label,a.get_actor_location()) for label,a in actors.items() if 'Meter' in label or 'Drink' in label or 'Hanger' in label])
assert L.save_current_level()
print('ROOM_READY')
