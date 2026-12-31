"""Rain City 2, local terrace shelter, runoff and world-space rain. Distances in cm."""
import sys, math, unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='RainCity2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
sys.path.insert(0,str(root/'Tools'))
from nocturne import A,M,E,LEVEL,levels,actors,lab,comps

# Keep the slow front shared with wind sheets / fronds. Faster pulses advect along Y.
GUST="""
struct RainAir {
 float2 wind(float t,float y,float x){
  float s=t-.00105*y-.00018*x;
  float front=saturate(.48+.31*sin(.207*s+.62)+.24*sin(.12*s+1.3)+.17*sin(.45*s-.7)+.09*sin(.73*s+1.7));
  float pulse=smoothstep(-.48,.84,sin(1.43*s+.63*sin(.71*s))+.28*sin(2.7*s+.63));
  float gust=(.55+.45*front)*pulse;
  float eddy=sin(2.87*t-.0068*y-.0032*x+.75*sin(t*1.023+.002*y));
  return float2(-12.-gust*(139.+40.*sin(.72*s)),-18.+56.*front+gust*334.)+float2(12.,27.)*eddy;
 }
};
RainAir air;
"""
FALL=GUST+"""
// RC11 rain depth. Use the rotated mesh bounds to identify each sector.
float3 q=P-float3(20000.,0.,-15000.);
float face=abs(Bounds.y)>4500.?sign(Bounds.y):0.;
float2 id=floor(C.rg*255.+.5);
float seed=dot(id,float2(.19731,.80137))+C.b*1.345+face*3.194;
float4 h=frac(seed*float4(1.28283,2.64821,5.04371,3.76537));
float speed=590.+h.z*340.;
float cycle=T*speed/1590.+frac(C.r+.318*face);
float a=frac(cycle);
float4 j=frac(h+floor(cycle)*float4(.618034,.414214,.754878,.328176));
float depth=C.b<.25?500.+j.x*885.:(C.b<.85?1385.+j.x*1540.:2925.+j.x*3080.);
float across=(2.*j.y-1.)*depth;
float x=face==0.?depth:across;
float y=face==0.?across:face*depth;
// Anchor the paths at seated eye height so wind cannot open a hole at the sector seams.
float age=(a*1590.-780.)/speed;
float start=T-age;
float2 v0=air.wind(start,y,x);
float2 vm=air.wind(start+.5*age,y,x);
float2 v=air.wind(T,y,x);
float2 v1=air.wind(start+.25*age,y,x);
float2 v3=air.wind(start+.75*age,y,x);
float2 adv=age*(v0+4.*v1+2.*vm+4.*v3+v)/12.;
float len=(speed*.019+depth*.002)*(.67+.65*j.z);
float dz=sign(q.z)*.5*len;
// Translucent diagonals need a little more coverage in the lulls-to-gust transition.
float footprint=.00134+.00026*smoothstep(55.,270.,length(v));
float width=clamp(depth*footprint,.63,8.3)*(.9+.2*h.w);
float2 side=float2(N.y,-N.x)*(2.*UV.x-1.)*width;
float3 center=float3(float2(x,y)+adv,915.-a*1590.);
return center+float3(side-v*(dz/speed),dz)-q;
"""
LIGHT="""
// RC11 glints. Keep the shelter dry, even on the upwind side of the terrace.
float3 q=P-float3(20000.,0.,-15000.);
float depth=length(q.xy);
float edge=smoothstep(-660.,-375.,q.z)*(1.-smoothstep(650.,905.,q.z));
edge*=max(smoothstep(390.,530.,q.x),smoothstep(310.,470.,abs(q.y)));
float pack=.5+.5*sin(.0071*q.y+.0031*q.x+.0018*q.z-2.93*T+.76*sin(T*1.13-.004*q.y));
float band=sin(.0065*q.z+.0042*q.y+.0016*depth);
float sparkle=smoothstep(.62,.995,.53*C.g+.29*band+.23*pack+.12*C.r);
float nearLamp=exp2(-.004*abs(depth-325.)-.006*abs(abs(q.y)-185.)-.006*abs(q.z-87.));
float3 tint=lerp(float3(.45,.64,.81),float3(1.16,.65,.33),nearLamp);
float energy=(.38+.84*C.g*C.g)*(.60+.80*pack+.43*sparkle);
energy*=.88*smoothstep(0.,.55,1.-abs(UV.x*2.-1.));
return tint*energy*edge*lerp(.56,.16,smoothstep(670.,4350.,depth))*(1.+nearLamp);
"""
# Drip clock shared between motion and light. Reuse each card for the impact
# so that the splash starts where and when its own falling drop hits the water.
DRIP_TIME="""
float period=1.65+1.45*frac(C.g*7.12+C.r*.43);
float age=frac(T/period+C.r)*period;
"""
DRIP=DRIP_TIME+"""
float3 q=P-float3(20000.,0.,-15000.);
bool lip=abs(q.y)<273.5;
float z0=lip?399.:314.;
float endZ=lip?-97.55:-99.55;
float flight=sqrt(2.*(z0-endZ)/981.);
float t=min(age,flight);
// The grates start at |Y|=216. Keep front impacts in open water.
float2 origin=lip?float2(365.,398.*(frac(3.39*C.r+5.67*C.g)-.5)-9.):
 float2(-278.+445.*frac(4.51*C.r+C.g),277.*sign(q.y));
// Sample at release, limit drift to keep even the strongest bursts inside the 64 cm trough.
float wind=.5+.5*sin(1.43*(T-age-.00105*origin.y)+.63*sin(.71*(T-age)));
float2 drift=float2(-1.-6.*wind,2.+14.*wind)*t*t;
float3 center=float3(origin+drift,z0-490.5*t*t);
float2 uv=UV*2.-1.;
float dz=sign(q.z-314.)*(.39+3.85*t);
float3 card=float3(float2(N.y,-N.x)*uv.x*.27-drift*dz/(245.25*t*t+.01),dz);
if(age>=flight)card=float3(uv*6.5,0.);
return center+card-q;
"""
DROP_LIGHT=DRIP_TIME+"""
float3 q=P-float3(20000.,0.,-15000.);
float flight=q.x>312.?sqrt(2.*496.55/981.):sqrt(2.*413.55/981.);
// After shutoff only drops already airborne may finish their descent and impact.
if (DrainAge >= 0. && age < DrainAge) return float3(0.,0.,0.);
float p=saturate((age-flight)/.43);
float d=(length(2.*UV-1.)-.88*p)/.078;
float impact=exp2(-d*d)*(1.-p);
return age<flight?float3(.54,.62,.7)*C.g:float3(.36,.54,.64)*impact;
"""
SPLASH="""
// Rehome the former exposed deck splashes in the trough below the new lip.
float3 q=P-float3(20000.,0.,-15000.);
return q.z>0.?float3(165.,0.,-102.05):float3(0.,0.,0.);
"""

def update(name,move,light=None):
 path='/Game/Retreat/V2/'+('Nocturne' if name=='SilverRain' else 'AtmosphereV1')+'/Materials/M_'+name
 m=u.load_asset(path)
 assert m and E.get_metadata_tag(m,'RainCity2Control')=='1'
 for prop,code in [('MP_WORLD_POSITION_OFFSET',move),('MP_EMISSIVE_COLOR',light)]:
  if code is None:continue
  output=getattr(u.MaterialProperty,prop)
  node=M.get_material_property_input_node(m,output)
  if not node:
   assert name=='RainImpactRings' and prop=='MP_WORLD_POSITION_OFFSET'
   node=M.create_material_expression(m,u.MaterialExpressionCustom)
   node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
   inputs=[]
  else:
   assert isinstance(node,u.MaterialExpressionCustom)
   inputs=list(node.get_editor_property('inputs'))
  node.set_editor_property('code',code)
  for key,cls in [('Bounds',u.MaterialExpressionObjectPositionWS),('P',u.MaterialExpressionWorldPosition)]:
   if key not in code or any(str(i.get_editor_property('input_name'))==key for i in inputs):continue
   i=u.CustomInput();i.set_editor_property('input_name',key);inputs.append(i)
   node.set_editor_property('inputs',inputs)
   assert M.connect_material_expressions(M.create_material_expression(m,cls),'',node,key)
  if 'DrainAge' in code and not any(str(i.get_editor_property('input_name'))=='DrainAge' for i in inputs):
   scalar=M.create_material_expression(m,u.MaterialExpressionScalarParameter,-560,430)
   scalar.set_editor_property('parameter_name','DrainAge')
   scalar.set_editor_property('default_value',-1.)
   pin=u.CustomInput(); pin.set_editor_property('input_name','DrainAge'); inputs.append(pin)
   node.set_editor_property('inputs',inputs)
   assert M.connect_material_expressions(scalar,'',node,'DrainAge')
  if not M.get_material_property_input_node(m,output):assert M.connect_material_property(node,'',output)
 errors=list(M.recompile_material(m))
 assert not errors,(name,errors)
 assert E.save_loaded_asset(m,False)
 print('RAIN applied',name)
def shelter():
 byname={lab(a):a for a in actors()}
 models={};mats={}
 for a in byname.values():
  for c in comps(a):
   if not c.static_mesh:continue
   models[c.static_mesh.get_name()]=c.static_mesh
   m=c.get_material(0)
   if m:mats[m.get_name()]=m
 def place(label,loc,dims,material,model='Cube',pitch=0.,yaw=0.):
  name='Terrace weather / '+label
  a=byname.get(name)
  if not a:
   a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector())
   a.set_actor_label(name);a.set_folder_path('V2/TerraceWeather')
   a.tags=['RainCityV2']
  c=a.static_mesh_component
  a.modify();c.modify()
  c.set_mobility(u.ComponentMobility.STATIC)
  c.set_static_mesh(models[model]);c.set_material(0,mats['M_'+material])
  c.set_cast_shadow(False);c.set_collision_profile_name('NoCollision')
  x,y,z=loc
  a.set_actor_transform(u.Transform(location=u.Vector(20000+x,y,z-15000),
   rotation=u.Rotator(pitch=pitch,yaw=yaw,roll=0.),scale=u.Vector(*(d/100 for d in dims))),False,True)
  return c
 # Rise along the original sightline (eye x=-205 z=135, soffit x=170 z=314).
 pitch=math.degrees(math.atan2(93,195))
 place('Upturned canopy',(263,0,366),(222,550,14),'BlackenedSteel',pitch=pitch)
 for i in range(9):
  place('Rafter %02d'%i,(267,60*(i-4),354.5),(219,7,13.8),'Wood067_Timber','SM_RoundedJoinery',pitch)
 place('Fascia',(363,0,412),(10,551,25),'BlackenedSteel')
 place('Drip edge',(365,0,399.6),(4,550,1.6),'BurnishedBronze')
 place('Weather cap',(364,0,425),(14,552,2.4),'BurnishedBronze',pitch=-6.)
 for label,yaw in [('West',-90.),('East',90.)]:
  rain=place(label,(0,0,0),(100,100,100),'SilverRain','SM_RainDepthLayers',yaw=yaw)
  rain.set_editor_property('bounds_scale',1.3)
 for label in ('Canopy edge drips','Rain impact rings'):
  c=byname[label].static_mesh_component
  c.modify();c.set_editor_property('bounds_scale',2.)
def install():
 assert not levels.is_in_play_in_editor()
 shelter()
 update('SilverRain',FALL,LIGHT)
 update('EaveDrops',DRIP,DROP_LIGHT)
 update('RainImpactRings',SPLASH)
if __name__=='__main__':
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 assert world.get_path_name().split('.')[0]==LEVEL
 assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
 install()
 assert levels.save_current_level()
 u.SystemLibrary.execute_console_command(world,'MAP CHECK')
 print('RAIN installed')
