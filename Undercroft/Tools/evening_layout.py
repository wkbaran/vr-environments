"""Apply the local after-hours pass after age_layout. Reuse only our own named actors."""
from pathlib import Path
import unreal as u,runpy,math,random
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==p
A=u.get_editor_subsystem(u.EditorActorSubsystem)
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
F=u.EditorLoadingAndSavingUtils
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert not lv.is_in_play_in_editor()
if not globals().get('generated'):
 assert world.get_path_name()=='/Game/Undercroft/Maps/L_Undercroft.L_Undercroft'
 assert globals().get('resume') or not (F.get_dirty_map_packages() or F.get_dirty_content_packages())
runpy.run_path(str(p/'Tools/evening_materials.py'))
base='/Game/Undercroft/'
prefix='Undercroft | '
actors={a.get_actor_label()[len(prefix):]:a for a in A.get_all_level_actors() if a.get_actor_label().startswith(prefix)}
selected=A.get_selected_level_actors()
def asset(path):
 a=u.load_asset(base+path)
 assert a,path
 return a
def mat(k):return asset('Materials/M_'+k)
def comp(a):return a.get_component_by_class(u.StaticMeshComponent)
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def mesh(a,key,override):
 m=asset('Meshes/SM_'+key)
 c=comp(a);a.modify();c.modify()
 slots=[str(s.get_editor_property('material_slot_name')).split('_')[1] for s in m.get_editor_property('static_materials')]
 mats=[mat(override.get(k,k)) for k in slots]
 c.set_static_mesh(m)
 prop(c,override_materials=mats)
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 return slots
def place(cls,key,xyz,yaw=0):
 name='Evening / '+key
 pos=u.Vector(*xyz);rot=u.Rotator(pitch=0,yaw=yaw,roll=0)
 if name in actors:
  a=actors[name];assert isinstance(a,cls)
  a.modify();a.set_actor_location_and_rotation(pos,rot,False,True)
 else:
  a=A.spawn_actor_from_class(cls,pos,rot)
  a.set_actor_label(prefix+name)
 return a
# Workbench dimensions include the extra scale on the imported shop tools.
rng=random.Random(170467)
sites=[]
for name,a in sorted(actors.items()):
 if not name.startswith(('Gallery','Walkup','Balcony ')):continue
 pos=a.get_actor_location();rot=a.get_actor_rotation().yaw;scale=a.get_actor_scale3d()
 def add(x,y,z,turn=0):
  t=math.radians(rot)
  sites.append((name,(pos.x+scale.x*x*math.cos(t)-scale.y*y*math.sin(t),pos.y+scale.x*x*math.sin(t)+scale.y*y*math.cos(t),pos.z+scale.z*z),rot+turn))
 if name.startswith('Gallery'):
  # Existing open sides face -X. Avoid the suspended louver on the last two bays.
  bays=[-294,-94,106]
  for y in rng.sample(bays,2 if rng.random()<.69 else 1):
   add(-20,y,rng.choice([215,224,235]))
 elif name.startswith('Walkup'):
  width=[620,810,570][int(name[6])]
  # Side posts at 1.86 m sit in front of the shutters. Face out over the railing.
  for side in rng.sample([-1,1],2 if rng.random()<.23 else 1):
   add(193.4,side*width*.463,231,180)
 else:
  add(193.4,0.3,96)
assert len(set(n for n,_,_ in sites))==104
# Balance each group independently, and keep some light on both sides of the train.
on=set()
groups={}
for i,(name,(x,y,z),yaw) in enumerate(sites):
 group=(name.split()[0][:-1] if not name.startswith('Balcony') else 'Landing',int(y>0) if x>350 else 0)
 groups.setdefault(group,[]).append(i)
for ids in groups.values():on.update(rng.sample(ids,round(len(ids)*.45)))
visible=lambda i:abs(sites[i][1][2]-139)<775 and abs(sites[i][1][1])<2700
def rotating(active):
 ids=[i for i in range(len(sites)) if (i in on)==active and not sites[i][0].startswith('Balcony')]
 rng.shuffle(ids);ids.sort(key=lambda i:not visible(i))
 return ids[:12]+rng.sample(ids[12:],10)
lit=rotating(True);dark=rotating(False)
order=list(zip(lit,dark))
rng.shuffle(order)
order.sort(key=lambda pair:not all(map(visible,pair)))
# Irregular, staggered changes. Return each circuit to its starting state before looping.
keys={i:[(0,int(i in on))] for pair in order for i in pair}
t=15
for reverse in (False,True):
 for a,b in order:
  if reverse:a,b=b,a
  for i,new in ([(a,0),(b,1)] if rng.random()<.5 else [(b,1),(a,0)]):
   keys[i].extend([(t*25,1-new),(t*25+rng.randint(7,16),new)])
   t+=rng.randint(12,32)
 rng.shuffle(order)
frames=t*25
count=len(on);counts=[count]
for _,v in sorted((f,v) for row in keys.values() for f,v in row[2::2]):
 count+=2*v-1;counts.append(count)
assert count==len(on) and min(counts)>=len(sites)*.4 and max(counts)<=len(sites)*.5
E=u.EditorAssetLibrary
seqname='LS_PatioLights'
seqpath=base+'Maps/'+seqname
seq=E.load_asset(seqpath) if E.does_asset_exist(seqpath) else u.AssetToolsHelpers.get_asset_tools().create_asset(seqname,base+'Maps',u.LevelSequence,u.LevelSequenceFactoryNew())
seq.modify()
for binding in reversed(seq.get_bindings()):
 if binding.is_valid():binding.remove()
seq.set_tick_resolution_directly(u.FrameRate(25000,1))
seq.set_display_rate(u.FrameRate(25,1))
seq.set_playback_range(0,frames)
def channel(a,c,kind):
 parent=seq.add_possessable(a)
 child=seq.add_possessable(c)
 child.set_parent(parent)
 return child.add_track(kind)
def animate(lamp,slot,light,c,watts,row):
 track=channel(light,c,u.MovieSceneFloatTrack)
 track.set_property_name_and_path('Intensity','Intensity')
 section=track.add_section();section.set_range(0,frames)
 intensity=section.get_all_channels()[0]
 track=channel(lamp,comp(lamp),u.MovieSceneComponentMaterialTrack)
 info=prop(u.ComponentMaterialInfo(),material_slot_index=slot,material_slot_name='NL_Warm',material_type=u.ComponentMaterialType.INDEXED_MATERIAL)
 track.set_material_info(info)
 lens=track.add_section();lens.set_range(0,frames)
 k=prop(u.MaterialParameterInfo(),name='Power')
 for f,v in row:
  intensity.add_key(u.FrameNumber(f),watts*v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
  lens.add_scalar_parameter_key(k,u.FrameNumber(f*1000),float(v),'','',u.MovieSceneKeyInterpolation.LINEAR)
with u.ScopedEditorTransaction('Undercroft / Quay Market and night shift'):
 mesh(actors['ColdStore 001'],'ColdLetters',{'Paper':'DispatchSlips'})
 mesh(actors['Console 001'],'TradingPC',{'Panel':'QuayMarket'})
 gaps={}
 cars=[a for name,a in actors.items() if name.startswith('LineCar')]
 assert len(cars)==7
 for a in cars:
  c=comp(a);a.modify();c.modify()
  assert c.static_mesh.get_name().startswith('SM_ExpressCab')
  for i,k in [(1,'Seal'),(3,'Metal')]:
   assert c.get_material(i).get_name() in ('M_'+k,'M_Cab'+k)
   c.set_material(i,mat('Cab'+k))
 for i,(name,xyz,yaw) in enumerate(sites):
  lamp=place(u.StaticMeshActor,'Lamp %03d'%i,xyz,yaw)
  slot=mesh(lamp,'PorchLamp',{'Warm':'PorchLit' if i in on else 'PorchDark'}).index('Warm')
  prop(comp(lamp),cast_shadow=False)
  angle=math.radians(yaw);x,y,z=xyz
  light=place(u.PointLight,'Pool %03d'%i,(x-39*math.cos(angle),y-39*math.sin(angle),z-37))
  c=light.get_component_by_class(u.PointLightComponent);c.modify()
  c.set_mobility(u.ComponentMobility.MOVABLE)
  nearby=name.startswith('Balcony')
  power=rng.randint(68,96) if nearby else rng.randint(340,595)
  tint=rng.choice([(255,182,117),(255,196,139),(255,217,171),(255,174,108)])
  prop(c,intensity_units=u.LightUnits.LUMENS,intensity=float(power if i in on else 0),attenuation_radius=181. if nearby else 294.,light_color=u.Color(r=tint[0],g=tint[1],b=tint[2],a=255),cast_shadows=False,source_radius=14.,soft_source_radius=9.,specular_scale=.24)
  if i in keys:animate(lamp,slot,light,c,power,keys[i])
 player=place(u.LevelSequenceActor,'Occupancy',(0,0,0))
 player.set_sequence(seq)
 settings=player.get_editor_property('playback_settings')
 prop(settings,auto_play=True,loop_count=prop(u.MovieSceneSequenceLoopCount(),value=-1))
 prop(player,playback_settings=settings)
 A.set_selected_level_actors(selected)
assert E.save_loaded_asset(seq,False)
result=[len(sites),len(on),min(counts),max(counts),len(keys),frames/25,len(seq.get_bindings()),gaps,[(i,sites[i],row[:3]) for i,row in keys.items() if row[1][0]<1500]]
print('AFTER_HOURS',result)
if globals().get('save_level'):assert lv.save_current_level()
