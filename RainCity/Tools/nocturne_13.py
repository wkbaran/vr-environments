"""Ambient wind in the terrace planting, distant rain bands and two new loop beds."""
from nocturne import *
from nocturne_util import Batch
from nocturne_12 import material

# A shared displacement on stems and blades keeps every pinna attached.
WIND="""
float2 xy=L.xy*.01;
float z=max(0,L.z*.01);
float r=length(xy);
float flex=smoothstep(.05,1.49,length(float2(r,z)))*(.42+.58*saturate(r+.22*z));
float time=T-P.y*.00105;
float gust=.61+.21*sin(.53247*time)+.14*sin(.31948*time+1.7)+.075*sin(1.17146*time);
float phase=time-.37*z-.4*r+R*5.1;
float blade=dot(xy,float2(2.42,1.34));
float wave=sin(1.63*phase+blade)+.38*sin(2.31*phase-1.8*blade);
float tips=smoothstep(.42,1.5,r);
float flutter=tips*(.26*sin(4.1*phase+6.1*blade)+.14*sin(5.56*phase+7.75*z-3.5*blade));
float amp=flex*gust*lerp(.79,.36,smoothstep(20304,20368,P.x));
return amp*float3(1.7+.87*wave,3.25+2.16*wave+flutter,-1.19*xy.y*wave+.78*flutter+.44*sin(phase*1.2+blade));
"""
def foliage(k,base):
 name='Breeze'+k
 path=ROOT+'/Materials/M_'+name
 if E.does_asset_exist(path) and E.get_metadata_tag(mat(name),'WindCode')==WIND:return mat(name)
 m=texture(name,base,lit=True,rough=.47 if k=='Palm' else .67)
 def node(cls):return M.create_material_expression(m,cls)
 pos=node(u.MaterialExpressionWorldPosition)
 local=node(u.MaterialExpressionTransformPosition)
 pt=u.MaterialPositionTransformSource
 local.set_editor_property('transform_source_type',pt.TRANSFORMPOSSOURCE_WORLD)
 local.set_editor_property('transform_type',pt.TRANSFORMPOSSOURCE_INSTANCE)
 assert M.connect_material_expressions(pos,'',local,'')
 fields={'P':pos,'T':node(u.MaterialExpressionTime),'R':node(u.MaterialExpressionPerInstanceRandom),'L':local}
 e=node(u.MaterialExpressionCustom);e.set_editor_property('code',WIND);e.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
 inputs=[]
 for key in fields:
  i=u.CustomInput();i.set_editor_property('input_name',key);inputs.append(i)
 e.set_editor_property('inputs',inputs)
 for k,v in fields.items():assert M.connect_material_expressions(v,'',e,k)
 assert M.connect_material_property(e,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
 errors=list(M.recompile_material(m));assert not errors,str(errors)[:700]
 E.set_metadata_tag(m,'WindCode',WIND);E.save_loaded_asset(m,False)
 return m

def loop_asset(name):
 root=ROOT+'/Audio';E.make_directory(root)
 path=root+'/'+name
 if not E.does_asset_exist(path):
  task=u.AssetImportTask();task.filename=str(P/'Tools/nocturne_sources'/(name+'.wav'));task.destination_path=root
  task.automated=True;task.save=True;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 wave=u.load_asset(path);assert wave,name
 wave.set_editor_property('looping',True)
 wave.set_editor_property('virtualization_mode',u.VirtualizationMode.PLAY_WHEN_SILENT)
 E.save_loaded_asset(wave,False)
 return wave

def sound(name,label,volume,spatial):
 wave=loop_asset(name)
 a=A.spawn_actor_from_class(u.AmbientSound,u.Vector(19930,0,-14940) if spatial else u.Vector(20177,0,-14848))
 a.set_actor_label(label);a.set_folder_path('V2/Nocturne/Breeze');a.tags=['RainCityV2','Nocturne',name]
 c=a.audio_component;c.set_sound(wave);c.set_volume_multiplier(volume)
 c.set_editor_property('auto_activate',True);c.set_editor_property('override_attenuation',True)
 settings=u.SoundAttenuationSettings()
 settings.set_editor_property('attenuate',spatial);settings.set_editor_property('spatialize',spatial)
 settings.set_editor_property('attenuation_shape_extents',u.Vector(102,0,0));settings.set_editor_property('falloff_distance',366)
 c.set_editor_property('attenuation_overrides',settings)
 return wave.get_editor_property('duration')

def shower_sounds():
 # Reuse the two atmosphere actors so older levels keep their own original waves.
 beds={'A_BasinRain':('A_RainExterior',.54),'A_CanopyRain':('A_RoofPatters',.46)}
 for name,(old,gain) in beds.items():
  existing=[a for a in actors() if isinstance(a,u.AmbientSound) and a.audio_component.sound and a.audio_component.sound.get_name() in (old,name)]
  assert len(existing)==1,(name,len(existing))
  c=existing[0].audio_component;c.modify();c.set_sound(loop_asset(name));c.set_volume_multiplier(gain)
  if name=='A_CanopyRain':
   existing[0].modify();existing[0].set_actor_location(u.Vector(20045,0,-14692),False,True)
   settings=c.get_editor_property('attenuation_overrides')
   settings.set_editor_property('non_spatialized_radius_start',385.)
   settings.set_editor_property('non_spatialized_radius_end',291.)
   c.set_editor_property('attenuation_overrides',settings)
 for side,y in [('West',-171),('East',171)]:
  name='A_Runoff'+side
  sound(name,'Gutter '+side.lower(),.35,True)
  a=next(a for a in actors() if a.actor_has_tag(name))
  a.set_actor_location(u.Vector(20365,y,-15085),False,True)
  c=a.audio_component;settings=c.get_editor_property('attenuation_overrides')
  settings.set_editor_property('attenuation_shape_extents',u.Vector(165,0,0))
  settings.set_editor_property('falloff_distance',904)
  c.set_editor_property('attenuation_overrides',settings)

  edge='A_Eave'+side
  sound(edge,'Rain along '+side.lower()+' eave',.47,True)
  a=next(a for a in actors() if a.actor_has_tag(edge))
  a.set_actor_location(u.Vector(20101,y*1.85,-14721),False,True)
  c=a.audio_component;settings=c.get_editor_property('attenuation_overrides')
  settings.set_editor_property('attenuation_shape_extents',u.Vector(154,0,0))
  settings.set_editor_property('falloff_distance',517)
  c.set_editor_property('attenuation_overrides',settings)

def fan_sounds():
 for side,name in [('West','A_FanGold'),('East','A_FanPearl')]:
  cab=next(a for a in actors() if a.actor_has_tag('AirTaxi'+side))
  sound(name,side+' taxi fans',.295,True)
  a=next(a for a in actors() if a.actor_has_tag(name))
  c=a.audio_component
  c.set_mobility(u.ComponentMobility.MOVABLE)
  snap=u.AttachmentRule.SNAP_TO_TARGET
  a.attach_to_actor(cab,'',snap,snap,u.AttachmentRule.KEEP_WORLD,False)
  assert a.get_attach_parent_actor()==cab
  settings=c.get_editor_property('attenuation_overrides')
  settings.set_editor_property('attenuation_shape_extents',u.Vector(3300,0,0))
  settings.set_editor_property('falloff_distance',9600)
  c.set_editor_property('attenuation_overrides',settings)

# Match TerraceWeather.cpp. Both layers can dissolve together in a lull.
RAIN="""
float3 m=P*.01;
float farLayer=step(2100,m.x);
float h=m.z+180;
float2 q=abs(UV-.5)*2;
float mask=(1-smoothstep(.68,.996,q.x))*(1-smoothstep(.52,.999,q.y));
float t=T-1.85*farLayer;
float w=saturate(.48+.31*sin(.207*t+.62)+.24*sin(.12*t+1.3)+.17*sin(.45*t-.7)+.09*sin(.73*t+1.7));
// Integrate the wind instead of multiplying time by a changing speed.
float drift=8.8*t-10.8*cos(.207*t+.62)-14.4*cos(.12*t+1.3)-2.72*cos(.45*t-.7)-.89*cos(.73*t+1.7);
float y=m.y-drift*(1+.42*farLayer)+837*farLayer;
float z=h+t*11;
float arch=sin(.0057*y+.0071*h+.27*t+1.3*sin(.0049*h-.085*t));
float curl=sin(.014*y-.014*h-.33*t+.97*arch+.4*sin(.041*y+.009*z));
float hem=sin(.027*y+.025*h+.43*t+.8*curl);
float d=y+h*(.15+.062*farLayer)+(13+23*w)*arch+(8+9*w)*curl+(2+3*w)*hem;
float fronts=sin(d*.0104-1.1)+.46*sin(d*.0161+.4+h*.001)+.34*sin(d*.0321+1.7+.07*t);
float gap=.48*sin(y*.0047+.004*h+.29*t)+.31*cos(y*.012-.0051*z+.19*t)+.16*hem;
float envelope=smoothstep(.12,.64,w+.21*gap)*smoothstep(.07,.25,w);
float bank=smoothstep(-.27,1.05,fronts+gap+.32*w-.22);
float fold=d+.95*sin(.067*d+.014*z+.63*hem);
float rib=.51+.16*sin(.096*fold)+.107*sin(.175*fold+1.2)+.085*cos(.346*fold+.006*h)+.068*sin(.63*fold-t*.11);
float fall=.77+.23*sin(.033*z+.067*d+.85*sin(.115*d));
float lit=1-.58*smoothstep(105,510,h);
return mask*envelope*bank*(.13+.55*rib*fall)*lit*(.92+.13*curl+.12*hem)*(1-.33*farLayer);
"""
COLOR="""
float3 m=P*.01;
float height=exp2(-abs(m.z+185)*.0035);
float core=exp2(-abs(m.y)*.0028);
float warm=exp2(-abs(m.y+680)*.006)+.51*exp2(-abs(m.y-540)*.009);
return float3(.09,.21,.39)+height*(float3(.32,.67,.92)+core*float3(.06,.28,.42)+warm*float3(.44,.057,.053));
"""
def curtain_material():
 import atmosphere_polish as atm
 old=atm.ROOT
 try:
  atm.ROOT=ROOT
  return atm.material('M_WindRain',COLOR,RAIN,translucent=True,depth_fade=6800)
 finally:atm.ROOT=old

def showers():
 rain=curtain_material()
 for i,(x,z,h,w) in enumerate([(1280,-193,1740,4900),(2950,-130,2850,10600)]):
  a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x*100,0,z*100),u.Rotator(pitch=90))
  a.set_actor_label('Rain curtains '+str(i+1));a.set_folder_path('V2/Nocturne/Breeze');a.tags=['RainCityV2','Nocturne','RainCurtain']
  c=a.static_mesh_component;c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Plane'));c.set_material(0,rain)
  c.set_cast_shadow(False);c.set_collision_profile_name('NoCollision');a.set_actor_scale3d(u.Vector(h,w,1))
  c.set_editor_property('translucency_sort_priority',-2-i)

def build():
 assert E.does_asset_exist(LEVEL+'_BeforeBreeze')
 Batch('Breeze')
 durations=[sound('A_BlueFlame','Hearth gas',.48,True),sound('A_TerraceAir','Soft breeze',.29,False)]
 shower_sounds();fan_sounds()
 leaf=foliage('Palm','return float3(.021,.156,.085)*(.65+.36*R);')
 stem=foliage('Stem','return float3(.095,.18,.057);')
 n=0
 for a in actors():
  for c in comps(a):
   if not c.static_mesh or c.static_mesh.get_name()!='SM_Areca':continue
   c.set_material(0,leaf);c.set_material(1,stem);c.set_editor_property('bounds_scale',1.12)
   n+=c.get_instance_count()
 assert n==16,n
 showers()
 return dict(palms=n,loops=durations,rain_layers=2)
