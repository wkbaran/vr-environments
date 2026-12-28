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
 assert u.EditorAssetLibrary.does_asset_exist(base+'Audio/A_Express')

if not u.EditorAssetLibrary.does_asset_exist(base+'Meshes/SM_Drain'):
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
for k in [*data['palette'],'Gutter','TransitGlass']:
 m=u.load_asset(base+'Materials/M_'+dict(Glass='PaneRain',Rain='ValleyRain').get(k,k))
 assert m,k
 mats[k]=m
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
 if key in ('Pillow','Coach','Impeller','NightCar0','NightCar1','LineCar0','LineCar1','LineCar2'):
  c.set_mobility(u.ComponentMobility.MOVABLE)
  prop(o,tags=[u.Name('LoosePillow' if key=='Pillow' else 'Express' if key in ('Coach','NightCar0','NightCar1','LineCar0','LineCar1','LineCar2') else 'Rotor')])
 c.set_static_mesh(mesh)
 for i,k in enumerate(slots):c.set_material(i,mats[(over or {}).get(k,k)])
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 o.set_actor_scale3d(u.Vector(*(s if isinstance(s,tuple) else [s]*3)))
 prop(c,cast_shadow=key in ('Table','Daybed','LockerBench','Chair','Fig','Kyusu','Divan','Gather','Trestle','Interlock','Iron','TraceBench','HandMeter','SortBins','Pillow','Library','Notebook','BirdsNest','Servers','CapLamp','Fan','Scullery','Stair','StairJoints','BedRail','Rail','StockRack','Parcels','Folio','Vellum','Readers','Tins','Monographs','Aloe','Stack','Table','SortBins','Console','Nearfields','TestKit','Cups','Badges'))
 if key=='StormGlass':prop(c,translucency_sort_priority=5)
 if key in ('CrossRain','Gutter'):prop(c,bounds_scale=3.)
 return o
exec((root/'Tools/bay.py').read_text())
def lamp(label,pos,lumens,reach,size,tint,shadow=False,city=False,length=0):
 o=spawn(u.PointLight,label,pos)
 if not city:prop(o,tags=[u.Name(n+'Lantern')])
 c=o.get_component_by_class(u.PointLightComponent)
 c.set_mobility(u.ComponentMobility.MOVABLE)
 prop(c,intensity=lumens,intensity_units=u.LightUnits.LUMENS,light_color=u.Color(r=tint[0],g=tint[1],b=tint[2],a=255),source_radius=size,soft_source_radius=size*.62,source_length=length,attenuation_radius=reach,cast_shadows=shadow,shadow_bias=.197,specular_scale=.26)
 return o
exec((root/'Tools/lighting.py').read_text())
fog=spawn(u.ExponentialHeightFog,'Steam')
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
fc.set_fog_density(.085 if low else .142)
fc.set_fog_height_falloff(.014)
fc.set_fog_inscattering_color(u.LinearColor(.055,.111,.173,1) if low else u.LinearColor(.039,.097,.206,1))
fc.set_start_distance(290)
pp=spawn(u.PostProcessVolume,'Night exposure')
st=pp.get_editor_property('settings')
prop(st,override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=0.,override_bloom_intensity=True,bloom_intensity=.42,override_vignette_intensity=True,vignette_intensity=.07)
for k,v in dict(bloom_intensity=3.7,bloom_threshold=-1.,bloom_size_scale=4.5,auto_exposure_bias=-.18,color_contrast=u.Vector4(1.,1.,1.,.949),color_saturation=u.Vector4(1.,1.,1.,.87),film_slope=.847,vignette_intensity=.158).items(): prop(st,**{'override_'+k:True,k:v})
prop(pp,unbound=True,settings=st)
a={};A=actors;prefix=n+' | '
layers={k:(v[0],v[1],v[2]*(.91 if low else .47),*v[3:]) for k,v in layers.items() if k in ('Roof','Ground','LeftEave','RightEave')}
sounds()
railpath=base+'Audio/A_Express'
if not E.does_asset_exist(railpath):
 task=prop(u.AssetImportTask(),filename=str(root/'Art/A_Express.wav'),destination_path=base+'Audio',automated=True,replace_existing=False,save=True)
 tools.import_asset_tasks([task])
wave=u.load_asset(railpath)
assert wave
if not wave.get_editor_property('looping'):
 prop(wave,looping=True)
 assert E.save_loaded_asset(wave,False)
rail=spawn(u.AmbientSound,'Rail resonance',(1200,-3900,100*alt+90))
prop(rail,tags=[u.Name('TrainSound')])
c=rail.get_component_by_class(u.AudioComponent)
c.set_mobility(u.ComponentMobility.MOVABLE)
c.set_sound(wave)
prop(c,auto_activate=True,volume_multiplier=.62 if low else .32,allow_spatialization=True,override_attenuation=True,enable_low_pass_filter=True,low_pass_filter_frequency=2700 if low else 880)
att=c.get_editor_property('attenuation_overrides')
prop(att,attenuate=True,spatialize=True,attenuation_shape=u.AttenuationShape.SPHERE,attenuation_shape_extents=u.Vector(1750,0,0),falloff_distance=9200.,distance_algorithm=u.AttenuationDistanceModel.LINEAR)
prop(c,attenuation_overrides=att)
exec((root/'Tools/sounds.py').read_text())
for i,(x,y,z,pitch,yaw,_,_) in enumerate(layout['seats']):
 cam=spawn(u.CameraActor,'Seat %d'%i,(x,y,z),yaw,pitch)
 prop(cam.get_component_by_class(u.CameraComponent),field_of_view=90.,constrain_aspect_ratio=False)
spawn(u.PlayerStart,'Start',(-222,-58,129),5)
runpy.run_path(str(root/'Tools/tasklight.py'))
runpy.run_path(str(root/'Tools/fitout.py'),init_globals={'generated':True})
runpy.run_path(str(root/'Tools/rail_layout.py'),init_globals={'generated':True})
if low:runpy.run_path(str(root/'Tools/district_layout.py'),init_globals={'generated':True})
assert F.save_map(world,level)
print('MERIDIAN_SAVED',world.get_path_name(),len(actors.get_all_level_actors()),count)
