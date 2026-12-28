E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
M=u.MaterialEditingLibrary
P=u.MaterialProperty
def node(m,kind,x,y,**kw):
 return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y),**kw)
def plug(src,dest,port,pin=''):
 assert M.connect_material_expressions(src,pin,dest,port),port
def send(n,port,pin=''):
 assert M.connect_material_property(n,pin,getattr(P,'MP_'+port)),port

def h(m,code,pins,size=3,y=0):
 c=node(m,'Custom',-420,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)),inputs=[prop(u.CustomInput(),input_name=k) for k in pins])
 for k,x in pins.items():plug(x,c,k)
 return c
F=u.EditorLoadingAndSavingUtils
world=F.new_blank_map(False)
assert world
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
def spawn(cls,label,pos=(0,0,0),yaw=0,pitch=0):
 a=actors.spawn_actor_from_class(cls,u.Vector(*pos),u.Rotator(yaw=yaw,pitch=pitch,roll=0))
 assert a,label
 a.set_actor_label('Undercroft | '+label)
 return a
def get(name,cls,pos):
 if name not in a:
  o=A.spawn_actor_from_class(cls,u.Vector(*pos))
  o.set_actor_label(prefix+name)
  a[name]=o
 assert isinstance(a[name],cls) if isinstance(cls,type) else a[name].get_class()==cls
 return a[name]
layers={
 'Roof':('CanopyRain',(-209,-21,329),.53,200,466,4100,1.55,'Roof'),
 'Distant':('BasinRain',(1040,-101,180),.29,0,0,0,3.3,'Forest'),
 'Ground':('RainExterior',(212,20,30),.39,168,534,5200,1.25,'Forest'),
 'LeftEave':('EaveWest',(110,-178,125),.26,90,455,7400,13.,'Drips'),
 'RightEave':('EaveEast',(-54,277,114),.23,90,475,7400,16.,'Drips'),
 'Splash':('RunoffWest',(-120,245,21),.19,85,410,6300,14.,'Drips')}
# The built-in mixer routes by short asset name. Separate packages preserve
# the rain layers. Two storm-fed sources sit at the visible plunge pools.
layers.update({
 'Falls main':('BasinRain',(5670,5400,-1090),.21,4300,7400,1740,3.3,'Forest'),
 'Falls lower':('RunoffWest',(510,4100,-5260),.135,2700,6700,2650,14.,'Drips')})
def sounds():
 for name,(src,pos,gain,inner,outer,cutoff,_,_) in layers.items():
  obj=get('Rain '+name,u.AmbientSound,pos)
  c=obj.get_component_by_class(u.AudioComponent)
  c.modify()
  snd=u.load_asset(base+('Audio/Falls/A_' if name.startswith('Falls') else 'Audio/A_')+src)
  assert snd and snd.get_editor_property('looping')
  c.set_sound(snd)
  prop(c,auto_activate=True,volume_multiplier=gain,allow_spatialization=bool(outer),override_attenuation=bool(outer))
  if outer:
   att=c.get_editor_property('attenuation_overrides')
   prop(att,attenuate=True,spatialize=True,attenuation_shape=u.AttenuationShape.SPHERE,
        attenuation_shape_extents=u.Vector(inner,0,0),falloff_distance=outer,
        distance_algorithm=u.AttenuationDistanceModel.LINEAR,non_spatialized_radius_start=inner*.35,
        non_spatialized_radius_end=inner*1.15)
   prop(c,attenuation_overrides=att,low_pass_filter_frequency=cutoff,enable_low_pass_filter=True)
