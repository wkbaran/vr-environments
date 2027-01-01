"""Generate the Meridian residential district in an empty editor world."""
import unreal as u, math, random, json, runpy, re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
n=root.name;low=n=='Undercroft';base='/Game/'+n+'/'
assert n in ('Solenne','Undercroft') and root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
if '-run=pythonscript' not in u.SystemLibrary.get_command_line().lower():
 F=u.EditorLoadingAndSavingUtils
 subs=u.get_editor_subsystem(u.UnrealEditorSubsystem)
 assert globals().get('confirmed_live')==n
 assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
 assert not F.get_dirty_content_packages() and not F.get_dirty_map_packages()
 assert subs.get_editor_world().get_path_name().split('.')[0]==base+'Maps/L_'+n
 assert u.EditorAssetLibrary.does_asset_exist(base+'Meshes/SM_Exchange')
 assert u.EditorAssetLibrary.does_asset_exist(base+'Meshes/SM_Crown1')

if not u.EditorAssetLibrary.does_asset_exist(base+'Meshes/SM_Kilim1'):
 runpy.run_path(str(root/'Tools/import_kit.py'))

layout=runpy.run_path(str(root/'Tools/layout.py'))
data=json.loads((root/'Art/Exchange/kit.json').read_text())
exec((root/'Tools/helpers.py').read_text(encoding='utf-8-sig'))
level=base+'Maps/L_'+n
panel=base+'Materials/M_'+n+'Panel'
if not E.does_asset_exist(panel):
 assert E.duplicate_asset('/Engine/EngineMaterials/Widget3DPassThrough',panel)
 assert E.save_asset(panel,False)
mats={}
for k in data['palette']:
 m=u.load_asset(base+'Materials/M_'+dict(Glass='PaneRain',Rain='ValleyRain',Linen='Pillow').get(k,k))
 assert m,k
 mats[k]=m
mats['Vinyl']=u.load_asset(base+'Materials/M_Vinyl')
assert mats['Vinyl']
meshes={}
count={}
def add(key,x=0,y=0,z=0,yaw=0,s=1,over=None):
 if key not in meshes:
  mesh=u.load_asset(base+'Meshes/SM_'+key)
  slots=[str(t.get_editor_property('material_slot_name')).split('_')[1] for t in mesh.get_editor_property('static_materials')]
  assert sorted(slots)==sorted(data['assets'][key]['slots']),(key,slots)
  meshes[key]=mesh,slots
 mesh,slots=meshes[key]
 count[key]=count.get(key,0)+1
 o=spawn(u.StaticMeshActor,key+' %03d'%count[key],(100*x,100*y,100*z),yaw)
 c=o.get_component_by_class(u.StaticMeshComponent)
 if key in ('Kilim1','Kilim2'):
  c.set_mobility(u.ComponentMobility.MOVABLE)
  prop(o,tags=[u.Name('LoosePillow')])
 c.set_static_mesh(mesh)
 for i,k in enumerate(slots):c.set_material(i,mats[(over or {}).get(k,k)])
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 o.set_actor_scale3d(u.Vector(*(s if isinstance(s,tuple) else [s]*3)))
 prop(c,cast_shadow=key in ('Table','Down','Knot','CloudPine','LineStage','Nearfields','Airband','ForecastFrame','Divan','Gather','Chair','Kyusu','Kilim1','Kilim2','Porcelain','Bronze','Library','Folio','Editions','Monographs','Notebook','Vellum','Readers','Aloe','Fig','Servers','CapLamp','SilkLamp','Blossom','Fan','Drape','TideStudy'))
 if key=='Pane':prop(c,translucency_sort_priority=5)
 if key=='CrossRain':prop(c,bounds_scale=2.)
 return o
rng=random.Random(462)
add('Door',-1.51,-2.725,0,90,over=({'Timber':'Skin','Metal':'Rust'} if low else {}))
if not low:
 add('Soffit');add('Moulding')
 add('Gather',-.41,-1.113,.4953,0,1,{'Petrol':'Pillow'})
 add('BedRail',-2.22,-.58,0)
 add('Down',-2.22,-.58,0,over={'Pillow':'Linen','Cove':'Glow'})
 add('FloorNumber',-.767,-2.769,1.361)
 add('Trio',-3.566,1.239,3.019,10,.7)
 add('Bronze',-4.18,-.58,2.405,127,.809)
 add('Bronze',-4.142,-1.397,1.325,59,.571)
 add('Porcelain',-4.133,-.194,1.866,33,1.165)
 add('PineSprays',-1.861,1.843,1.332,0,(1.025,-1.025,1.025))
 add('CloudPine',-1.861,1.843,1.332,0,1.025)
 add('Porcelain',-.896,1.889,.339,82,.667)
 add('TideStudy',-3.135,-2.811,.634,90)
 add('Drape',-3.82,1.441,.4953,0,(1,.91,1),{'Petrol':'Pillow'})
 add('SilkLamp',-1.142,1.905,.339,0,.78)
 add('Votive',-1.393,1.837,1.332,0,.872)
 add('Blossom',-.896,1.889,.54,8,.537)
 add('Blossom',-4.133,-.194,2.217,87,.732)
 add('Aloe',-4.16,-1.53,.785,0,1.34)
add('Knot',-2.989,1.861,1.332,12,1.025)
add('Backdrop',s=2.4);add('CrossRain')
add('GalleryLiner')
add('GalleryShell',over=({'Metal':'Rust','Stone':'Skin','Rug':'Steel','Glow':'Dim'} if low else {}))
add('Reveal',over=({'Metal':'Rust','Cyan':'Dim'} if low else {}))
if not low:add('Pane')
for k,b in [('Table','table'),('Divan','bed'),('Chair','nook'),('Divan','bench')]:
 x,y,z=layout[b][:3];add(k,x*.01,y*.01,z*.01,s=(.6096/.68,1.9304/1.81,1.) if b=='bed' else 1)
add('Kyusu',-1.34,-.4048,.4445)
add('Vellum',-1.38,.0692,.4445,12)
add('Readers',-1.347,-.129,.4445,-16)
add('Kilim1',-.371,-2.011,.591,-12)
add('Kilim2',-3.865,.909,.591,11)
add('Lantern',-1.455,1.825,.811)
add('CapLamp',-4.14,-1.94,.785)
add('Fig',-.438,1.872,.339,159,.572)
add('Fig',-4.16,-1.079,1.3206,34,.325)
for i,(x,y,z,yaw) in enumerate([(-4.16,-1.08,.785,0),(-4.12,-2.24,2.405,0),(-4.16,-2.21,1.325,0),(-4.16,.18,1.865,0),(-2.788,1.864,1.853,-90),(-1.919,1.864,.811,-90),(-3.76,1.864,1.853,-90)]):
 add(('Editions','Monographs','Folio','Monographs','Editions','Folio','Library')[i],x,y,z,yaw,(.94,rng.uniform(.76,.99),rng.uniform(.84,1.18)),{'Petrol':rng.choice(['Rust','Petrol','Thread']),'Stone':rng.choice(['Petrol','Rust','Timber'])})
for device in ('ForecastFrame','ForecastGlass','Selectors','Nearfields','LineStage','Airband','AccessPad'):add(device)
add('Notebook',-3.847,1.853,1.332,-79)
add('Monographs',-4.157,-.148,1.325,0,.96,{'Petrol':'Rust'})
add('Aloe',-4.168,-1.996,1.865,-6,.97)
add('Notebook',-4.162,-1.56,1.865,-21)
add('Aloe',-4.19,.246,1.325,34,1.19)
add('Votive',-4.038,-.533,1.325)
add('Votive',-4.068,-.406,1.325,0,.759)
if not low:
 add('Deck',-4.18,-2.48,.785,over={'Rust':'Vinyl'})
 add('Bronze',-3.73,1.818,.811,-64,.808)
 add('Notebook',-.45,-2.432,.4953,-8)
else:
 add('CeilingPlant',-2.204,0,0)
 add('Cups',-1.362,.2632,.4445,-13,.72)
 add('Stack',.48,1.566,0,11)
 add('Balcony',0,-5.35)
 add('Stair',1.39,-3.557,0)
 add('Balcony',-1.91,-5.35,2.975,180)
add('Shutter')
if low:
 add('Balcony',0,-.4)
 add('PipeRack',-.152,1.667)
 add('PipeRack',.173,-2.583)
 add('Fan',.34,-2.26,.01,180)
 add('Loom',.14,-.775,2.72)
 add('Loom',.22,.429,2.63)
 add('Servers',-2.075,1.831,1.853,-90)
 add('Fan',-3.813,1.797,1.332,-90,.68)
# At 67 typical 3.94 m intervals above the lower district. The host continues
# above this floor. There is no high-level track and no train audio emitter.
# Shift the district as a unit, including roofs, street, signage, skybridges and lift landings.
rise=layout['district_rise_cm']
outlook=runpy.run_path(str(root/'Tools/outlook.py'))
def exterior(key,x,y,z,*args,**kwargs):
 group=outlook['zone'](key,x,y)
 dx,dy,dz=outlook['shifts'][group]
 lift=layout['terrace_rise_cm'] if group in ('east','garden') else rise
 return add(key,x+dx,y+dy,z+dz+lift*.01,*args,**kwargs)
street=-264.
exterior('Street',112,0,street,0,(10,8,1))
exterior('Avenue',24,0,street+.64)
exterior('Avenue',93,0,street+.64)
exterior('Crown2',57,-33,21,0,1,{'Blue':'Rose'})
exterior('ServiceBay',51.54,-20.07,-28.71,-90,(1.,.68,.91))
exterior('ServiceBay',116.24,76.78,-10.72,90,(1.,.63,.99))
exterior('ServiceBay',114.72,76.81,15.01,90,(1.,.54,.693))
exterior('ServiceBay',133.71,-8.5,-32.,0,(1.,1.14,1.07))
exterior('SignRose',42.97,-27.4,-6-7*3.94,0,1.39)
exterior('TerraceTower',48,68,-21,0,1,{'Gold':'Blue'})
exterior('SkyLounge',48,68,-21)
exterior('Cradle',40.5,57.36,-24.92,90)
exterior('PlantRoom',32.48,72,-32.78)
exterior('PlantRoom',63.16,-19.61,-9.71,-90)
exterior('Cradle',49.68,-19.55,13.12,-90)
exterior('PlantRoom',110.91,97.9,-19.83)
exterior('SignCyan',31.14,64,-20,0,1.216)
# Recessed rooftop terraces directly below the right-hand return
exterior('Crown0',-1,51,-33,90)
exterior('Crown0',2,-63,-18,-90)
exterior('Crown1',-41,31,19,125)
exterior('Crown2',-54,104,32,139)
exterior('Crown2',-13,128,-31,73)
exterior('Crown1',34,130,1,90)
exterior('Crown0',55,-86,-72)
exterior('Exchange',75,2,-40,0,(1.33,1.33,1.18),{'Cyan':'Blue'})
exterior('LiftBank',43.45,-33.1,21.)
exterior('LiftBank',109.45,89.,11.3)
exterior('Lanai',75,2,-40,0,(1.33,1.33,1.18))
exterior('ExchangeRim',75,2,-40,0,(1.33,1.33,1.18))
exterior('SkyDeck',75,2,-40+23.30*1.18,0,1.33)
exterior('Spire2',76,2,-269,0,(.783,1.126,1.074))
exterior('Crown0',66,33,-76)
# Two sky lobbies separated by a covered footbridge. Both ends land in a facade.
exterior('Crown1',122,28,-49)
exterior('Crown0',122,90,31,0,1,{'Cyan':'Dim'})
exterior('Crossing',117,58,-51,0,(1,1.07,1))
exterior('Twins',122,-37,3)
exterior('Nox',109.91,-37,-5,0,.914)
exterior('Rialto',146,-11,-8,0,.935)
# The hotel name sits on the south face of the lower terrace.
exterior('WinterFin',122,90,31)
exterior('Mira',106.91,96,.62,12,1.01)
exterior('Rig',106.91,96,.62,12,1.01)
exterior('Prism',108.48,90,24.4,0,.842,{'Cyan':'Lit'})
exterior('Rotunda',162,92,16,0,(1.1,1.1,.94),{'Azure':'Lit','Cyan':'Warm','HazeA':'HazeC'})
exterior('Triptych',93,137,11,0,1)
exterior('Kurenai',78.91,137,2-4*3.94,0,1.06)
exterior('Vesper',53.8,55.74,-14.69,90,.61,{'Snow':'Lit'})
exterior('Kasumi',53.42,-17.06,-.78-7*3.94,-90,.54,{'Amethyst':'Midnight','Jade':'Jade','HazeD':'HazeA'})
exterior('Nox',60.61,-18.74,12.11-7*3.94,-90,.555)

# Low skybridge sightline deliberately clear.
exterior('Prism',28.84,64,-25.2,0,.63)
exterior('Rotunda',86,-51,9)
exterior('Arcade',86,-51,9)
exterior('Triptych',214,96,25,0,1.23,{'Jade':'Lit'})
exterior('Sora',197.01,96,6.66,0,1.27)
exterior('Rialto',206,38,-27)
exterior('Twins',248,42,35,0,1.27)
exterior('Kasumi',232.55,41,10.77,0,1.3)
# West-facing and south-facing loggias. Keep off the transfer floors and sign spines.
for floor in [2,4,5,8,12,13,16,18]:
 exterior('Loggia',57+(-1 if floor%3 else 2),-20.5,21-3.94*floor,-90,(1,.95 if floor%2 else 1.22,1))
for floor in [3,6,9,13,16,17]:
 exterior('Loggia',45,-39.98,21-3.94*floor,0,(.95,.50,1))
for floor in [2,3,4,8,9,14,15,19,23]:
 exterior('Loggia',111,81.57,31-3.94*floor,0,(1.06,.63,1),{'Warm':'Lit'} if floor%3==0 else {})
for floor in [2,7,8,12,16,18]:
 exterior('Loggia',127,76.5,31-3.94*floor,90,(.95,.73,1))
exterior('Atrium',49.54,68,-6.59,26,(1.15,.98,1.14))
for y in (64.6,71.4):exterior('Chiller',40.511,y,-6.59,90,.714)
exterior('Relay',57.61,71.56,-6.59,43,.77)
for y in (24,32):exterior('Chiller',115.04,y,-34.59,90,.79)
exterior('Relay',131.16,24,-34.59,87,1.16)
exterior('Relay',57.9,39.5,-66.39,0,1.06)
exterior('Chiller',58.72,28.97,-66.39,90,.749)
exterior('Oriel',162,51,-81,0,(1.14,1.14,1.055))
exterior('Spire4',162,51,-226,0,(.944,.956,1.10))
exterior('Crown0',117,154,-41)
exterior('Crown1',112,-104,31)
exterior('SunBlue',108,-35,-25,0,1.1)
exterior('Crown2',87,111,-52)
# Stagger the skyline with visibly lower roofs and sporadic supertalls.
for i in range(7):
 for j in range(-6,9):
  x=178+61*i+rng.uniform(-6,6);y=j*55+19*(i%2)+rng.uniform(-5,5)
  if x>448 and abs(y)>310:continue
  height=rng.uniform(-126,22)
  if (j+2*i)%7==0:height=rng.uniform(41,108)
  idx=rng.randrange(6)
  H=[98,128,164,200,132,240][idx]
  scale=(height+264)/(H+100)
  if x<204 and abs(y-51)<36:continue
  yaw=rng.choice([-11,0,0,9,90]);sx=rng.uniform(.88,1.26);sy=rng.uniform(.93,1.24)
  profile=(3*i+7*j)%11
  if i==0 and j==0:
   exterior('Triptych',x,y,32,0,(1.08,1.07,1.))
   exterior('Sora',x-15.18,y,10.58,0,1.08)
  elif i==0 and j==-1:
   exterior('Rotunda',x,y,19,0,1.216,{'Azure':'Warm','Cyan':'Gold'})
  elif i==1 and j==0:
   exterior('Rialto',x,y,-29,0,1.12)
  elif profile<5:
   exterior(['Rialto','Rotunda','Twins','Triptych','Twins'][profile],x,y,height,yaw,(sx,sy,max(1.,(height+265.)/320.)))
   if profile in (0,3) and yaw==0:
    exterior('Prism' if i%2 else 'Nox',x-14.22*sx,y,height-6,0,1.2)
  else:exterior('Spire'+str(idx),x,y,street+100*scale,yaw,(sx,sy,scale))
  if rng.random()<.29:
   logo=rng.choice(['SunRose','SunGold','SunBlue'])
   if profile>=5 and i>0 and (j<0 or (j+2*i)%7!=0):exterior(logo,x-18,y,height-18,0,1.42)
for i in range(4):
 for j in [-1,1]:
  for t in range(4):
   x=-72+59*i;y=(204+t*59)*j
   exterior('Spire5',x,y,rng.uniform(-248,-137),90*j,(1.5,1.22,1))
# Close-by wings of the inhabited tower. Curtain wall mechanicals end four storeys overhead.
for j in [-1,1]:
 exterior('Crown2',-6,j*28,15,90*j,(.78,.75,1),{'Blue':'Dim'})
 for k in range(-8,4):
  exterior('Gallery'+str(rng.randrange(3)),.86,j*18.85,k*3.94,90*j,over={'Cyan':'Dim','Gold':'Warm','Rose':'Dim'})

def lamp(label,pos,lumens,reach,size,tint,shadow=False,city=False,length=0):
 if label in outlook['lampZone']:pos=outlook['mount'](label,pos,rise,layout['terrace_rise_cm'])
 o=spawn(u.PointLight,label,pos)
 if not city:prop(o,tags=[u.Name(n+'Lantern')])
 c=o.get_component_by_class(u.PointLightComponent)
 c.set_mobility(u.ComponentMobility.MOVABLE)
 prop(c,intensity=lumens,intensity_units=u.LightUnits.LUMENS,light_color=u.Color(r=tint[0],g=tint[1],b=tint[2],a=255),source_radius=size,soft_source_radius=size*.62,source_length=length,attenuation_radius=reach,cast_shadows=shadow,shadow_bias=.36,specular_scale=.26)
amber=(206,231,255)
lamp('Recess',(-319,-229,164),9 if low else 13,235,28,(131,194,240))
lamp('Tea',(-142,-5,244),38 if low else 52,411,20,(255,218,177),True)
lamp('Shelf',(-155,155,109),14,205,25,amber)
lamp('Desk',(-397,-194,105),16,129,13,(255,189,125))
for i in range(3):
 lamp('Study '+str(i),(-246-i*47,166,118+i*49),5 if low else [5,7,5][i],193,29,amber)
 lamp('West '+str(i),(-385,-165+i*57,111+i*52),4 if low else [6,6,6][i],198,30,amber)
lamp('Tree niche',(-186,171,209),9,103,17,(255,182,102))
lamp('Shelf knot',(-302,162,171),5,106,16,(255,199,148))
lamp('Window terminal',(-34,32,53),4,109,13,(19,170,246),False,True)
lamp('Cove return',(-108,-22,267),36,242,31,(86,153,249),False,True)
lamp('Votive west',(-395,-49,149),4,112,12,(255,143,61))
lamp('Library fill',(-288,-43,202),19,363,73,(157,210,255))
lamp('Reading pool',(-245,-120,108),6,111,14,(255,163,84))
lamp('Pillow return',(-247,5,109),4,94,16,(255,181,109))
lamp('Entry cove',(-168,-232,221),15,246,33,(97,192,255))
lamp('City bounce',(-63,-58,131),53,358,56,(68,144,255),False,True)
lamp('Overhead',(-222,-88,266),19 if low else 19,355,46,amber)
if not low:lamp('Corner',(-109,177,58),6,134,10,(255,171,81))
lamp('Pendant spill',(-356,122,202),29,252,29,(255,214,161))
lamp('Blue hour',(-12,127,168),74,471,49,(77,156,255),False,True)
lamp('Reflected rose',(-15,-225,173),34,284,39,(236,101,149),False,True)
lamp('Neon west',(3515,-2011,113-2758),3600,1780,126,(255,38,90),False,True)
lamp('Neon east',(2540,5752,111),3800,1850,129,(28,185,251),False,True)
# Local pack dependencies are separate from the portable Meridian library.
fab=[]
if not low:
 catalog=runpy.run_path(str(root/'Tools/local_fab.py'))
 if all(E.does_asset_exist(i) for i in catalog['REQUIRED']):
  fab=catalog['furnish_district'](spawn,mats,rise,layout['terrace_rise_cm'],outlook)
  lamp('Atrium pool',(4783,6296,-224),836,1194,106,(255,168,101),False,True)
  lamp('Exchange rail',(7040,212,-902),940,992,67,(255,182,116),False,True)
  lamp('West canopy',(5140,-1191,214),3360,2265,318,(215,166,214),False,True)
  lamp('West canopy lower',(5904,-1335,-1053),2410,1640,163,(99,177,244),False,True)
  lamp('Western return',(3480,-3570,99),4750,2480,319,(132,170,243),False,True)
 else:u.log_warning('Missing optional Fab dependency, retaining local skyline only')
lamp('Sora spill',(5348,-1559,202-2758),4840,1830,212,(13,184,255),False,True)
lamp('Mira spill',(10572,9591,2),6210,2573,315,(246,57,154),False,True)
lamp('Aerial cyan',(16140,294,816),7060,3532,211,(31,188,246),False,True)
fog=spawn(u.ExponentialHeightFog,'Steam')
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
fc.set_fog_density(.046)
fc.set_fog_height_falloff(.218)
fc.set_fog_inscattering_color(u.LinearColor(.033,.147,.179,1) if low else u.LinearColor(.021,.076,.144,1))
fc.set_start_distance(1630)
pp=spawn(u.PostProcessVolume,'Night exposure')
st=pp.get_editor_property('settings')
prop(st,override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=0.,override_bloom_intensity=True,bloom_intensity=1.79,override_vignette_intensity=True,vignette_intensity=.27)
velvet=runpy.run_path(str(root/'Tools/velvet.py'))
velvet['tone'](u,st)
prop(pp,unbound=True,settings=st)
velvet['dress'](u,actors,root)
a={};A=actors;prefix=n+' | '
layers={k:(v[0],v[1],v[2]*(.91 if low else .47),*v[3:]) for k,v in layers.items() if k in ('Roof','Ground','LeftEave','RightEave')}
sounds()
for i,(x,y,z,pitch,yaw,_,_) in enumerate(layout['seats']):
 cam=spawn(u.CameraActor,'Seat %d'%i,(x,y,z),yaw,pitch)
 prop(cam.get_component_by_class(u.CameraComponent),field_of_view=90.,constrain_aspect_ratio=False)
spawn(u.PlayerStart,'Start',(-222,-58,129),17)
runpy.run_path(str(root/'Tools/airway.py'))['install'](actors)
runpy.run_path(str(root/'Tools/flyby.py'))['install'](actors)
assert F.save_map(world,level)
print('MERIDIAN_SAVED',world.get_path_name(),len(actors.get_all_level_actors()),count)
