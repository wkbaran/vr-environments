"""Apply the assembled window storm without touching unrelated actors."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
s=runpy.run_path(str(root/'Tools/storm_sources.py'),run_name='storm_helpers')
prop,E,base=[s[k] for k in ('prop','E','base')]
A=u.get_editor_subsystem(u.EditorActorSubsystem)
prefix='Amayadori | '
a={o.get_actor_label()[len(prefix):]:o for o in A.get_all_level_actors() if o.get_actor_label().startswith(prefix)}
def get(name,cls,pos):
 if name not in a:
  o=A.spawn_actor_from_class(cls,u.Vector(*pos))
  o.set_actor_label(prefix+name)
  a[name]=o
 assert isinstance(a[name],cls) if isinstance(cls,type) else a[name].get_class()==cls
 return a[name]
def weather():
 for name,mat in [('Drizzle','ForestRain'),('PaneRain','PaneRain'),('Cascade','Cascade'),('Catchment','WetSaplings')]:
  obj=get(name,u.StaticMeshActor,(0,0,0))
  c=obj.get_component_by_class(u.StaticMeshComponent)
  c.modify()
  c.set_static_mesh(u.load_asset(base+'Meshes/SM_'+name))
  c.set_material(0,u.load_asset(base+'Materials/M_'+mat))
  c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  prop(c,cast_shadow=False)
  if name=='Cascade':prop(c,bounds_scale=4.6,translucency_sort_priority=1)
  if name=='PaneRain':prop(c,translucency_sort_priority=3)
# sound, anchor, component gain, inner radius, falloff, HP-muffled LPF, off ramp, mix group
layers={
 'Roof':('CanopyRain',(-209,-21,282),.53,200,466,4100,1.55,'Roof'),
 'Distant':('BasinRain',(1040,-101,180),.29,0,0,0,3.3,'Forest'),
 'Ground':('RainExterior',(212,20,30),.39,168,534,5200,1.25,'Forest'),
 'LeftEave':('EaveWest',(110,-178,125),.26,90,455,7400,13.,'Drips'),
 'RightEave':('EaveEast',(110,108,114),.23,90,475,7400,16.,'Drips'),
 'Splash':('RunoffWest',(109,-66,21),.19,85,410,6300,14.,'Drips')}
def sounds():
 for name,(src,pos,gain,inner,outer,cutoff,_,_) in layers.items():
  obj=get('Rain '+name,u.AmbientSound,pos)
  c=obj.get_component_by_class(u.AudioComponent)
  c.modify()
  snd=u.load_asset(base+'Audio/A_'+src)
  assert snd and snd.get_editor_property('looping')
  c.set_sound(snd)
  prop(c,auto_activate=False,volume_multiplier=gain,allow_spatialization=bool(outer),override_attenuation=bool(outer))
  if outer:
   att=c.get_editor_property('attenuation_overrides')
   prop(att,attenuate=True,spatialize=True,attenuation_shape=u.AttenuationShape.SPHERE,
        attenuation_shape_extents=u.Vector(inner,0,0),falloff_distance=outer,
        distance_algorithm=u.AttenuationDistanceModel.LINEAR,non_spatialized_radius_start=inner*.35,
        non_spatialized_radius_end=inner*1.15)
   prop(c,attenuation_overrides=att,low_pass_filter_frequency=cutoff,enable_low_pass_filter=True)
if __name__ in ('<run_path>','__main__'):
 weather()
 sounds()
