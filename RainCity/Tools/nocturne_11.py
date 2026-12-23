"""Two continuous hotel shuttles and widely staggered evening occupancy changes."""
from nocturne import *
from nocturne_util import Batch,mesh
import cab_routes as routes
from hashlib import sha1

def finish(name,code):
 # Reuse compiled versions between rebuilds if the shader is unchanged.
 path=ROOT+'/Materials/M_'+name
 tag=sha1(code.encode()).hexdigest()
 if E.does_asset_exist(path):
  m=mat(name)
  if E.get_metadata_tag(m,'EveningSource')==tag:return m
 m=texture(name,code)
 E.set_metadata_tag(m,'EveningSource',tag);E.save_loaded_asset(m,False)
 return m

def livery():
 paint='''
float3 n=normalize(N);
float shade=.62+.65*saturate(n.z)+.24*abs(n.x);
float rim=pow(1-saturate(abs(dot(n,V))),3);
float3 sheen=pow(saturate(dot(reflect(-V,n),normalize(float3(-.87,.16,.4)))),10)*float3(.23,.52,.74);
return COLOR*shade+float3(.15,.34,.47)*rim+sheen;'''
 colors={'Hull':'.038,.067,.093','Gold':'1.14,.376,.035','Pearl':'.61,.83,.98'}
 m={k:finish('Shuttle'+k,paint.replace('COLOR','float3('+v+')')) for k,v in colors.items()}
 for k,v in {'Glass':'float3(.016,.054,.1)+float3(.07,.28,.46)*pow(1-abs(dot(N,V)),2)',
 'Cabin':'float3(2.55,1.27,.44)*(.73+.27*abs(V.z))','Ice':'float3(1.7,5.4,8.1)',
 'Amber':'float3(5.6,2,.26)','Stop':'float3(7,.082,.024)'}.items():m[k]=finish('Shuttle'+k,'return '+v+';')
 return m

def terminals(b,m):
 # Ground staff switch on the gallery ahead of an arrival. Both clocks start at Play.
 welcome=finish('LandingGallery',f"""
float t=frac((T+(P.y<0?{routes.PHASE[0]}.0:{routes.PHASE[1]}.0)+24)/{routes.PERIOD}.0)*{routes.PERIOD}.0;
float active=smoothstep(5,11,t)*(1-smoothstep(42,50,t));
return lerp(float3(.12,.19,.24),float3(4.75,1.98,.46),active);""")
 for i,(x,y,z) in enumerate(routes.PADS):
  b.put('Dock',(x-6,y,z-1.18),(34,22,1.91),m['Hull'])
  b.put('Landing circle',(x,y,z-.15),(18,18,.3),m['Glass'],mesh='Cylinder')
  b.put('Covered access',(x-30,y,z+2),(18,6,4),m['Glass'])
  b.put('Awning',(x-30,y,z+4),(19,7,.46),m['Hull'])
  for s in (-1,1):
   b.beam('Knee braces',(x-14,y+s*9,z-18),(x+9,y+s*9,z-2),1.25,m['Hull'])
   b.put('Apron',(x-6,y+10.86*s,z-.72),(33,.38,.27),m['Amber'])
   b.put('Guide',(x-16,y+s*2,z-.17),(13,.31,.11),welcome)
   b.put('Gallery',(x-30,y+s*3,z+2),(17,.21,1.78),welcome)
   for j in range(5):b.put('Jamb',(x-22-3.6*j,y+s*3.16,z+2),(.53,.4,4),m['Hull'])
  for j in range(24):
   a=j*math.pi/12
   b.put('Approach lights',(x+7*math.cos(a),y+7*math.sin(a),z+.05),(.38,1.38,.14),m['Ice'],(0,0,15*j))

def mark(a,name):
 a.set_actor_label(name);a.set_folder_path('V2/Nocturne/AirCabs');a.tags=['RainCityV2','Nocturne',name]

def service(m):
 import skyline_cab
 model=mesh('SM_SkylineCabV3');paints=skyline_cab.materials()
 name='LS_AirCabs'
 seq=u.load_asset(ROOT+'/'+name) if E.does_asset_exist(ROOT+'/'+name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT,u.LevelSequence,u.LevelSequenceFactoryNew())
 for old in seq.get_bindings():old.remove()
 rate=8;end=rate*routes.PERIOD
 seq.set_display_rate(u.FrameRate(rate,1));seq.set_playback_start(0);seq.set_playback_end(end)
 slots=[str(s.material_slot_name) for s in model.static_materials]
 for i,title in enumerate(['AirTaxiWest','AirTaxiEast']):
  a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector());mark(a,title)
  c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(model)
  c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False);a.set_actor_enable_collision(False)
  skyline_cab.outfit(c,i,model,paints)
  keys=list(routes.samples(i,rate))
  x,y,z,r,p,h=keys[0][1]
  a.set_actor_location_and_rotation(u.Vector(100*x,100*y,100*z),u.Rotator(roll=r,pitch=p,yaw=h),False,False)
  track=seq.add_possessable(a).add_track(u.MovieScene3DTransformTrack)
  section=track.add_section();section.set_range(0,end+1)
  channels=section.get_channels_by_type(u.MovieSceneScriptingDoubleChannel)
  assert len(channels)>=9,len(channels)
  for ch in channels[6:9]:ch.set_default(1.)
  for k,v in keys:
   for j,ch in enumerate(channels[:6]):
    ch.add_key(u.FrameNumber(k),v[j]*(100 if j<3 else 1),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
 E.save_loaded_asset(seq,False)
 a=A.spawn_actor_from_class(u.LevelSequenceActor,u.Vector());mark(a,'AirCabSchedule')
 a.set_sequence(seq)
 settings=a.get_editor_property('playback_settings')
 settings.set_editor_property('auto_play',True)
 loop=settings.get_editor_property('loop_count');loop.set_editor_property('value',-1)
 settings.set_editor_property('loop_count',loop);settings.set_editor_property('disable_camera_cuts',True)
 a.set_editor_property('playback_settings',settings)
 return dict(slots=slots,extent=str(model.get_bounds().box_extent),seconds=routes.PERIOD)

def windows():
 import basin_windows as w,basin_night,basin_mood,city_lighting
 importlib.reload(w)
 profiles=json.loads((P/'Tools/city_lighting_profile.json').read_text())['districts']
 district={}
 for ident,v in profiles.items():
  original=basin_mood.building_haze()+city_lighting.GLASS.replace('WARM_FRACTION',str(v['warm_fraction'])).replace('DISTRICT_GAIN',str(v['window_gain']))
  district[ident]=finish('Evening'+ident.title(),w.evening(original,'float buildingGain','cell','occupied',.063,3))
 home=w.HILLSIDESUITES.replace('return lerp(local,','local=lerp(local,stone,step(.7,abs(N.z)));\nreturn lerp(local,')
 state='step(.74,h+.51*block)*step(.4,block+h*.6)'
 home=home.replace(state,'awake').replace('float3 rooms=',f'float awake={state};\nfloat3 rooms=')
 other={'Tenements':w.evening(w.TENEMENTS,'float3 local=base','cells','lit',.081,2),
        'HillsideSuites':w.evening(home,'float3 rooms=','p','awake',.155,3),
        'StripGlass':w.evening(basin_night.GLASS,'float3 reflection','f','lit',.075,3)}
 overrides={}
 for key,code in other.items():
  m=finish('Evening'+key,code)
  overrides['M_'+key]=overrides[m.get_name()]=m
 counts={}
 for a in actors():
  folder=group(a)
  if not folder.startswith(('V2/City/Districts/','V2/Nocturne/')):continue
  for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
   if not c.static_mesh:continue
   for i,slot in enumerate(c.static_mesh.static_materials):
    old=c.get_material(i)
    if not old:continue
    m=overrides.get(old.get_name())
    if folder.startswith('V2/City/Districts/'):
     ident=folder.split('/')[-1]
     if str(slot.material_slot_name)==ident.title()+'_Glass':m=district[ident]
    if m:
     c.set_material(i,m)
     counts[m.get_name()]=counts.get(m.get_name(),0)+c.get_instance_count()
 assert len(counts)==len(profiles)+len(other),counts
 return counts

def build():
 importlib.reload(routes)
 checks=routes.verify()
 b=Batch('AirCabs')
 m=livery();terminals(b,m)
 return dict(routes=checks,terminals=b.counts(),service=service(m),windows=windows())
