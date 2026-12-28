"""Material and dressing layer for scene.py. The private textile overrides are optional."""
def tone(u,st):
 for k,v in dict(bloom_intensity=5.2,bloom_threshold=-1.,bloom_size_scale=5.7,auto_exposure_bias=-.32,color_contrast=u.Vector4(1.,1.,1.,.949),color_saturation=u.Vector4(1.,1.,1.,.93),film_slope=.847,vignette_intensity=.233).items():
  st.set_editor_property('override_'+k,True)
  st.set_editor_property(k,v)
def ready(u,root):
 E=u.EditorAssetLibrary
 import json
 def resolve(path,private=False):
  mesh=u.load_asset(path)
  assert mesh,path
  slots=[str(q.get_editor_property('material_slot_name')).split('_')[1].split('.')[0] for q in mesh.get_editor_property('static_materials')]
  mats=[]
  for name in slots:
   name=dict(Cove='Glow',Pillow='Linen').get(name,name)
   loc='/Game/PrivateLinen/' if private and name in ('Honey','Spice','Sea','Ink','Cedar','Braid') else '/Game/Solenne/Materials/'
   mat=u.load_asset(loc+'M_'+name)
   assert mat,(path,name)
   mats.append(mat)
  return mesh,mats
 city={k:resolve('/Game/Solenne/District/'+('Edition' if k=='Marquee' else 'Media')+'/SM_'+k) for k in json.loads((root/'Art/Outlook/district.json').read_text())}
 city['Loges']=resolve('/Game/Solenne/Loges/SM_Loges')
 city['Glacier']=resolve('/Game/Solenne/Glacier/SM_Glacier')
 private={}
 fitted='Lustre' if E.does_asset_exist('/Game/PrivateLinen/SM_Lustre') else 'Settled'
 if E.does_asset_exist('/Game/PrivateLinen/SM_'+fitted):
  private={k+' 001':resolve('/Game/PrivateLinen/SM_'+v,True) for k,v in [('Down',fitted),('Kilim1','FoldLoose1'),('Kilim2','FoldLoose2')]}
 for k,name in [('Monographs 002','Octavo'),('Monographs 003','Dial'),('Aloe 002','Coffer')]:
  private[k]=resolve('/Game/Solenne/Glacier/SM_'+name)
 return city,private
def dress(u,A,root):
 city,private=ready(u,root)
 actors={a.get_actor_label().removeprefix('Solenne | '):a for a in A.get_all_level_actors()}
 for k,(mesh,mats) in {**city,**private}.items():
  a=actors.get(k)
  if not a:
   assert k in city
   a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0.,0.,0.))
   a.set_actor_label('Solenne | '+k)
  c=a.static_mesh_component
  a.modify();c.modify()
  if k=='Aloe 002':a.set_actor_rotation(u.Rotator(roll=0,pitch=0,yaw=-6),False)
  c.set_static_mesh(mesh)
  c.set_editor_property('override_materials',mats)
  c.set_editor_property('cast_shadow',k in private)
  c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  assert [v.get_name() for v in c.get_materials()]==[v.get_name() for v in mats]
 # Keep selected crown accents. The main structural members read as dark metal.
 edge=u.load_asset('/Game/Solenne/Materials/M_Edge')
 for label,a in actors.items():
  key=label.split(' ')[0]
  if key in ('Prism','Nox'):
   c=a.static_mesh_component
   c.modify()
   c.set_visibility(label in ('Prism 002','Nox 001'))
  if key.startswith('Spire') or key in ('Twins','Triptych','Crown0','Crown1','Crown2','Rialto','TerraceTower'):
   c=a.static_mesh_component
   slots=c.get_materials()
   for j,current in enumerate(slots):
    if not current:continue
    k=current.get_name()[2:]
    mute=(key.startswith('Spire') and k in ('Rose','Cyan','Blue','Gold') and int(label[-3:])%4!=0) or (key in ('Triptych','Twins') and k in ('Jade','Orchid')) or (key=='Rialto' and k=='Rose') or (key.startswith('Crown') and k in ('Rose','Blue','Gold','Cyan')) or (key=='TerraceTower' and k=='Blue')
    if mute:
     c.modify()
     c.set_material(j,edge)
 return list(city),list(private)
