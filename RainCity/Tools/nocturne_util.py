import unreal as u,math
from nocturne import A,E,ROOT,P,actors,lab,group,comps
class Batch:
 def __init__(self,tag):
  self.tag=tag;self.all={};self.sub=u.get_engine_subsystem(u.SubobjectDataSubsystem);self.data=u.SubobjectDataBlueprintFunctionLibrary
  for a in actors():
   if group(a)=='V2/Nocturne/'+tag:A.destroy_actor(a)
 def put(self,name,xyz,dims,m,rot=(0,0,0),mesh='Cube',cm=False,shadow=False):
  if name not in self.all:
   a=A.spawn_actor_from_class(u.Actor,u.Vector());a.set_actor_label(self.tag+' / '+name);a.set_folder_path('V2/Nocturne/'+self.tag);a.tags=['RainCityV2','Nocturne']
   parent=self.sub.k2_gather_subobject_data_for_instance(a)[0];handle,reason=self.sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,new_class=u.InstancedStaticMeshComponent));assert self.data.is_handle_valid(handle),str(reason)
   c=self.data.get_associated_object(self.data.get_data(handle));a.get_editor_property('root_component').set_mobility(u.ComponentMobility.STATIC)
   c.set_static_mesh(u.load_asset('/Engine/BasicShapes/'+mesh) if isinstance(mesh,str) else mesh);c.set_mobility(u.ComponentMobility.STATIC);c.set_cast_shadow(shadow);c.set_collision_profile_name('NoCollision')
   for i,ma in enumerate(m if isinstance(m,list) else [m]):assert ma,name;c.set_material(i,ma)
   self.all[name]=c
  xyz=[xyz[0]+20000,xyz[1],xyz[2]-15000] if cm else [v*100 for v in xyz]
  dims=[v/100 for v in dims] if cm else dims
  self.all[name].add_instance(u.Transform(location=u.Vector(*xyz),rotation=u.Rotator(roll=rot[0],pitch=rot[1],yaw=rot[2]),scale=u.Vector(*dims)),world_space=True)
 def beam(self,name,a,b,width,m):
  x,y,z=[b[i]-a[i] for i in range(3)]
  self.put(name,[(v+w)*.5 for v,w in zip(a,b)],(math.dist(a,b),width,width),m,(0,math.degrees(math.atan2(z,math.hypot(x,y))),math.degrees(math.atan2(y,x))))
 def counts(self):return {k:c.get_instance_count() for k,c in self.all.items()}
def mesh(name):
 path=ROOT+'/Meshes/'+name;E.make_directory(ROOT+'/Meshes')
 if not E.does_asset_exist(path):
  task=u.AssetImportTask();task.filename=str(P/'Tools/nocturne_sources'/(name+'.fbx'));task.destination_path=ROOT+'/Meshes';task.destination_name=name;task.automated=True;task.save=True
  opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.generate_lightmap_u_vs=False
  task.options=opt;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 m=u.load_asset(path);assert m,name;return m
