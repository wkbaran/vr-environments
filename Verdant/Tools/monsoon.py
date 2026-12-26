"""Rain at three depths. One draw and the existing continuous weather controls."""
from pathlib import Path
import runpy, unreal as u
root=Path(__file__).resolve().parents[1]
api=runpy.run_path(str(root/'Tools/storm_materials.py'))
expr,M,custom,setp,E,storm=[api[n] for n in ('expr','M','custom','setp','E','storm')]
def wire(m,src,key):
 assert M.connect_material_property(src,'',getattr(u.MaterialProperty,'MP_'+key))
# UVs are continuous over each quad. Remove the 14.5 cm base length to
# recover one stable drop phase for all its vertices and fragments.
fall="""float initial=(P.z+126.-(Tex.y-.5)*14.5)/550.;
 float seed=frac(initial*43.17);
 float z=frac(initial-Clock*(.82+seed*.51));
 """
offset="""if(Tex.x>1.5)return float3(0.,0.,0.);
 """+storm('Clock-.45')+fall+"""
 float side=.38+.74*sin(frontAngle*3.-.8)+.16*cos(frontAngle*5.);
 float wind=(.028+.22*gust)*side+.03*sin(Clock*1.87+seed*3.);
 float dz=(z-initial)*550.;
 float tail=(Tex.y-.5)*14.5;
 return float3(0.,-wind*(dz+tail)*(.88+.19*seed),dz+tail*(.39*seed-.25));"""
# Adapt the integrated drift, folds and transient gaps of Rain City
# (nocturne_13.py) to two much closer arcs with wind shear across height.
alpha="""float age=DryStart>.5?60.:(StopAt<0.?0.:max(0.,Clock-StopAt));
 if(RainDensity<=.0001||age>2.)return 0.;
 [branch]if(Tex.x<1.5){
 """+storm("Clock-.45")+fall+"""
 float drive=RainDensity*lerp(.32,1.12,squall);
 float keep=smoothstep(-.036,.021,drive-frac(initial*17.71))*saturate(100.*drive);
 float life=smoothstep(.035,.14,z)*(1.-smoothstep(.8,.97,z));
 float tip=1.-abs(Tex.y*2.-1.);
 float edge=1.-.57*abs(Tex.x*2.-1.);
 return keep*(.095+seed*.095)*(.65+.45*squall)*tip*edge*life*(1.-smoothstep(.01,.17+seed*.33,age));
 }
 float farBand=step(3.5,Tex.x);
 float r=lerp(118.,405.,farBand);
 float along=Tex.x-2.-2.*farBand;
 float y=(along*4.91-1.91)*r;
 float h=P.z*.01;
 float t=Clock-4.6*farBand-.0014*y;
 """+storm('t')+"""
 float edge=smoothstep(.0,.087,min(along,1.-along))*smoothstep(.01,.24,min(Tex.y,1.-Tex.y));
 float scale=1.+1.12*farBand;
 // Integral of the changing lateral wind. No phase jump when it changes sign.
 float drift=3.15*t-11.7*cos(3.*frontAngle-.8)-2.2*sin(5.*frontAngle)-3.4*cos(7.*frontAngle+.58);
 float u=(y-drift*(1.+.48*farBand))/scale+99.*farBand;
 float z=h/scale;
 float arch=sin(.027*u+.031*z+.17*t+1.29*sin(.033*z-.103*t));
 float curl=sin(.076*u-.056*z-.36*t+.86*arch+.51*sin(.13*u+.046*z));
 float d=u+z*(.13+.075*farBand)+(2.57+4.17*gust)*arch+(1.32+2.11*gust)*curl;
 float2 st=float2(d*.0069,(z+9.2*t)*.0047);
 float3 field=Texture2DSampleLevel(Body,BodySampler,st,1.).rgb;
 float3 veil=Texture2DSampleLevel(Body,BodySampler,st*float2(2.17,.81)+float2(0.,.016*t),2.).rgb;
 float rib=.65+.21*sin(d*.42+.013*z+curl)+.14*sin(.93*d+.024*z)+.36*(veil.g-.5);
 float gap=.46*sin(.023*u+.015*z+.19*t)+.29*cos(.044*u-.018*z-.15*t)+.69*(field.r-.5);
 float pulse=.42+.27*sin(.193*t+.75)+.21*sin(.113*t+1.34)+.13*cos(.43*t)+.2*(gust-.5);
 float window=smoothstep(.1,.69,pulse+.17*gap);
 float front=sin(.058*d-1.1)+.47*sin(.106*d+.4+.013*z)+.39*sin(.19*d+1.7+.093*t);
 float bank=smoothstep(-.39,1.24,front+gap+.48*gust-.32);
 float fall=.74+.24*sin(.081*(z+10.*t)+.37*d+.99*curl);
 float base=lerp(.148,.113,farBand)*(.71+.45*squall);
 return edge*window*bank*base*(.36+.59*rib*fall)*(.88+.18*curl+.32*field.g)
  *RainDensity*(1.-smoothstep(.08,1.7,age));"""
tint="""float band=step(1.5,Tex.x);
 float h=saturate(.49+.00006*P.z);
 return lerp(float3(.204,.353,.409),lerp(float3(.106,.194,.201),float3(.19,.315,.346),h),band);"""
pane="""float age=DryStart>.5?60.:(StopAt<0.?0.:max(0.,Clock-StopAt));

 // Canopy drainage
 float2 q=Tex*float2(395.,192.);
 float px=max(.018,length(fwidth(q))*.52);
 float frontAngle=(Clock-age-2.75-.0019*q.x)*.0556034098;
 float cover=.51+.23*cos(2.*frontAngle-.63)+.145*sin(3.*frontAngle+.68)+.088*cos(5.*frontAngle-1.2);
 float gust=saturate(.33+.36*cover+.253*sin(7.*frontAngle+.58)+.19*cos(11.*frontAngle-1.77)+.104*sin(19.*frontAngle+.42));
 float squall=saturate(.22+.48*cover+.38*gust);
 float exposed=RainDensity*(.48+.66*squall);
 float lane=floor(q.x/10.);
 float seed=frac(sin(lane*37.71+1.3)*1837.27);
 float run=10.+12.*seed;
 float cycle=(Clock-age)/run+seed*7.;
 float stamp=floor(cycle);
 float t=frac(cycle)+age/run;
 float nonce=frac(sin(stamp+lane*105.9)*3845.);
 float x0=lane*10.+1.3+nonce*7.4;
 float drift=.31*sin(stamp*.61+seed*2.5);
 float path=x0+drift*smoothstep(14.,174.,q.y)+.31*sin(.31*q.y+lane)+.12*sin(.87*q.y+seed*19.);
 float dx=q.x-path;
 float start=32.+nonce*70.;
 float fall=saturate((t-.21)*1.55);
 float head=start+(202.-start)*(.46*fall+.54*fall*fall)+.63*sin(fall*31.+seed)*fall;
 float behind=head-q.y;
 float trail=smoothstep(0.,3.,q.y-start)*smoothstep(-.2,1.,behind)*(1.-smoothstep(4.,61.,behind));
 float pathMask=1.-smoothstep(.10,.46+px,abs(dx));
 // Thin lanes and smaller beads. Dry paths retain the original drainage clock.
 float laneWet=saturate(1.+(exposed-frac(lane*.75487766+.39))*20.);
 float wet=(1.-smoothstep(12.,31.,age))*laneWet;
 float rivulet=trail*(1.-smoothstep(.026,.071+px,abs(dx)))*wet;
 float shade=0., alpha=0.;
 for(int i=0;i<3;i++){
  float spacing=i==0?2.23:.94;
  float2 g=q/spacing+float(i)*8.65;
  float2 id=floor(g);
  float3 rnd=frac(float3(id.xyx)*float3(.1031,.11369,.13787));
  rnd+=dot(rnd,rnd.yzx+19.19);
  rnd=frac((rnd.xxy+rnd.yzz)*rnd.zyx);
  float2 v=(frac(g)-.17-.66*rnd.xy)*spacing;
  float radius=(i==0?.054+.094*rnd.z:.028+.045*rnd.z);
  float vis=smoothstep(.21,.4,rnd.z)*smoothstep(13.,84.,q.y+29.*rnd.y);
  float life=frac((Clock-age)*(.018+.034*rnd.x)+rnd.y);
  radius*=.52+.48*smoothstep(0.,.7,life);
  vis*=smoothstep(0.,.16,life)*(1.-smoothstep(.91,1.,life));
  vis*=1.-smoothstep(3.+20.*rnd.x,12.+21.*rnd.x,age);
  vis*=saturate(1.+(exposed-frac(rnd.x*7.31+rnd.y*17.47))*20.);
  vis*=1.-pathMask*trail*laneWet;
  if(i==2){
   radius=.267*(.3+.7*smoothstep(0.,.22,t));
   v=float2(dx,-behind/(1.+fall*.85));
   vis=smoothstep(.01,.12,t)*(1.-smoothstep(.84,.97,t))*wet;
  }else v.y*=.86;
  float d=length(v);
  float coverage=(1.-smoothstep(max(0.,radius-.64*px),radius+.66*px,d))*saturate(radius/px);
  float2 n=v/max(radius,.01);
  float glint=exp(-dot(n+float2(.32,.43),n+float2(.32,.43))*14.);
  float rim=exp(-pow(abs(length(n)-.74)*4.,2.))*smoothstep(-.23,.61,n.y);
  float a=coverage*vis;
  shade+=a*(.004+.63*glint+.21*rim);
  alpha+=a*.64;
 }
 float ledge=smoothstep(185.,192.,q.y)*(1.-smoothstep(12.,31.,age))*RainDensity;
 float3 sheen=float3(.49,.73,.89);
 float lamp=exp(-.033*abs(q.x-27.5)-.026*abs(q.y-160.));
 float3 color=lerp(sheen,float3(1.16,.54,.145),lamp);
 float haze=.009*(1.-smoothstep(11.,33.,age))*exposed+.024*ledge;
 float strength=saturate(alpha+.26*rivulet+haze);
 return float4(color*((shade+.065*rivulet+haze*.067)/max(.001,strength)),strength);
 """
def edit(k):
 m=u.load_asset('/Game/Verdant/Materials/M_'+k)
 assert m
 m.modify()
 if k=='PaneRain':
  c=M.get_material_property_input_node(m,u.MaterialProperty.MP_OPACITY)
  custom_node=next(v for v in M.get_inputs_for_material_expression(m,c) if isinstance(v,u.MaterialExpressionCustom))
  assert 'RainDensity' in str(custom_node.get_editor_property('code'))
  custom_node.modify()
  setp(custom_node,code=pane)
 else:
  assert k=='ValleyRain'
  M.delete_all_material_expressions(m)
  def add(kind,**kw):return expr(m,kind,-1200,0,**kw)
  def scalar(name,x):return add('ScalarParameter',parameter_name=name,default_value=x)
  P=add('WorldPosition',world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
  Tex=add('TextureCoordinate')
  Clock=add('Time')
  body=add('TextureObject',texture=u.load_asset('/Game/Verdant/Textures/T_Patina'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
  pins=dict(Tex=Tex,P=P,Clock=Clock)
  wire(m,custom(m,offset,pins),'WORLD_POSITION_OFFSET')
  wire(m,custom(m,tint,dict(Tex=Tex,P=P)),'EMISSIVE_COLOR')
  wire(m,custom(m,alpha,dict(**pins,Body=body,RainDensity=scalar('RainDensity',1.),DryStart=scalar('DryStart',0.),StopAt=scalar('StopAt',-1.)),1),'OPACITY')
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 return k
