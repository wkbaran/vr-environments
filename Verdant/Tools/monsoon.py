"""Rain at three depths. One draw and the existing continuous weather controls."""
from pathlib import Path
import runpy, unreal as u
root=Path(__file__).resolve().parents[1]
api=runpy.run_path(str(root/'Tools/storm_materials.py'))
expr,M,custom,setp,E,storm=[api[n] for n in ('expr','M','custom','setp','E','storm')]
def wire(m,src,key):
 assert M.connect_material_property(src,'',getattr(u.MaterialProperty,'MP_'+key))
# UV0 separates the two crossed cards, valley banks, roof paths and impact fans.
# UV1 identifies a complete path. Compute travel once in the vertex stage.
offset="""if(Tex.x>1.5 && Tex.x<5.5)return float4(0.,0.,0.,0.);
 float age=DryStart>.5?60.:(StopAt<0.?0.:max(0.,Clock-StopAt));
 float tag=floor(Tex.x*.125);
 float u=Tex.x-8.*tag;
 float2 axis=u>1.5?float2(1.,0.):float2(0.,1.);
 float2 edge=axis*(2.*(u-6.*axis.x)-1.);
 float2 anchor=P.xy-edge*.2;
 float x=anchor.x,y=anchor.y;
 float seed=Seeds.y;
 float rank=frac(Seeds.x*7.131+seed*11.71);
 float keep=1.-smoothstep(RainDensity,RainDensity+.012,rank);
 if(DryStart>.5 || RainDensity<=0.)keep=0.;
 float s=Clock-.00091*y+.00022*x;
 """+storm('s')+"""
 float side=.38+.74*sin(frontAngle*3.-.8)+.16*cos(frontAngle*5.);
 if(tag>.5){
  // Roof lip to wet planter top. Use the wind at release for both splash and drop.
  float period=1.54+2.69*seed;
  float t=frac(Clock/period+Seeds.x)*period;
  bool front=x>0.;
  float base=front?33.5:28.3;
  float flight=sqrt((302.-base)/490.5);
  float a=t-.23, fall=clamp(a,0.,flight), after=a-flight;
  float wind=sin(1.43*(s-a)+.63*sin(.71*(s-a)));
  float2 drift=front?float2(3.+1.8*wind,6.*wind):float2(-3.*wind,3.+2.*wind);
  float3 center=float3(anchor+drift*fall*fall,302.-490.5*fall*fall);
  float width=.235, dz=(Tex.y-.5)*(.52+9.*fall);
  float fade=smoothstep(0.,.22,t)*(1.-smoothstep(-.025,.0,after));
  if(tag>1.5){
   float r=saturate(after/.17);
   center.z=base+.13+8.*r*(1.-r);
   width=.28+2.3*r;
   dz=(Tex.y-.5)*(.25+1.58*sin(r*3.14159));
   fade=step(0.,after)*(1.-smoothstep(.02,.17,after));
  }
  float live=age<=0. || a>=age?1.:0.;
  return float4(center+float3(edge*width,dz)-P,keep*live*fade*.44);
 }
 float speed=590.+340.*frac(seed*8.71);
 float cycle=Clock*speed/1490.+Seeds.x;
 float elapsed=frac(cycle)*1490./speed;
 float z=870.-elapsed*speed;
 float dt=(129.-z)/speed;
 float depth=length(anchor-float2(-70.,-30.));
 float far=smoothstep(520.,3300.,depth);
 float2 jitter=frac(float2(seed,Seeds.x)+floor(cycle)*float2(.618034,.414214))-.5;
 anchor+=jitter*lerp(37.,270.,far);
 // Simpson integration anchored at the viewer's eye height. Local eddies move
 // through the same 113 s pressure front as the branch, roof and audio layers.
 struct RavineAir{
  float2 wind(float t,float g,float dir,float phase){
   float pulse=smoothstep(-.48,.84,sin(1.43*t+.63*sin(.71*t))+.28*sin(2.7*t+.63));
   float eddy=sin(2.87*t+phase+.75*sin(t*1.023));
   float burst=(.48+.52*g)*pulse;
   return float2(-14.-burst*(89.+39.*sin(.72*t)),24.*dir+burst*334.*dir)+float2(14.,31.)*eddy;
  }
 };
 RavineAir air;
 float phase=.003*y-.004*x;
 float2 v0=air.wind(s-dt,gust,side,phase);
 float2 vm=air.wind(s-.5*dt,gust,side,phase);
 float2 v=air.wind(s,gust,side,phase);
 float2 center=anchor+dt*(v0+4.*vm+v)/6.;
 float shelter=max(smoothstep(39.,96.,center.x),smoothstep(245.,303.,center.y));
 float width=clamp(.00077*depth+.104,.17,2.8)*(.86+.26*seed);
 float dz=(Tex.y-.5)*(speed*.019+depth*.0018)*(.72+.55*seed);
 float3 pos=float3(center+edge*width-v*dz/speed,z+dz);
 float life=smoothstep(-620.,-346.,z)*(1.-smoothstep(636.,865.,z));
 float pack=.5+.5*sin(.0071*y+.0031*x+.0018*z-2.93*Clock+.76*sin(Clock*1.13-.004*y));
 float lane=.01*(y+.23*x)-3.15*s+11.7*cos(3.*frontAngle-.8)+2.2*sin(5.*frontAngle);
 float wave=.5+.5*sin(lane*.24+.66*sin(.31*s+.071*lane)+z*.001);
 float alive=step(age,elapsed)*(1.-smoothstep(.1,1.48,age));
 float mask=keep*shelter*life*alive*(.42+.82*squall)*(.58+.8*pack);
 float brightness=lerp(.31,.105,far)*(.52+.85*seed*seed)*lerp(1.,.42+1.17*wave,far);
 return float4(pos-P,mask*brightness);"""
alpha="""float age=DryStart>.5?60.:(StopAt<0.?0.:max(0.,Clock-StopAt));
 if(RainDensity<=.0001||age>2.)return 0.;
 [branch]if(Tex.x<1.5 || Tex.x>5.5){
  float x=Tex.x-2.*floor(.5*Tex.x);
  float edge=1.-abs(x*2.-1.);
  float tip=1.-abs(Tex.y*2.-1.);
  if(Tex.x>15.5)edge*=.32+.68*smoothstep(.1,.6,1.-edge);
  return Bright*tip*(.28+.72*edge);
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
tint="""float band=step(1.5,Tex.x)*step(Tex.x,5.5);
 float h=saturate(.49+.00006*P.z);
 return lerp(float3(.204,.353,.409),lerp(float3(.106,.194,.201),float3(.19,.315,.346),h),band);"""
pane="""float age=DryStart>.5?60.:(StopAt<0.?0.:max(0.,Clock-StopAt));

 // Canopy drainage
 // Physical centimetres, with an independent seed on the short return.
 float2 q=Tex*float2(395.,281.);
 q.x+=step(208.,Position.y)*537.;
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
 float path=x0+drift*smoothstep(14.,252.,q.y)+.31*sin(.31*q.y+lane)+.12*sin(.87*q.y+seed*19.);
 float dx=q.x-path;
 float start=32.+nonce*70.;
 float fall=saturate((t-.21)*1.55);
 float head=start+(291.-start)*(.46*fall+.54*fall*fall)+.63*sin(fall*31.+seed)*fall;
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
  alpha+=a*(.13+.51*saturate(dot(n,n)));
 }
 float ledge=smoothstep(274.,281.,q.y)*(1.-smoothstep(12.,31.,age))*RainDensity;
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
  pins=list(custom_node.get_editor_property('inputs'))
  if 'Position' not in [str(v.get_editor_property('input_name')) for v in pins]:
   pins.append(setp(u.CustomInput(),input_name='Position'))
   setp(custom_node,inputs=pins)
   api['send'](expr(m,'WorldPosition',-1280,440),custom_node,'Position')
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
  pins=dict(Tex=Tex,P=P,Clock=Clock,RainDensity=scalar('RainDensity',1.),DryStart=scalar('DryStart',0.),StopAt=scalar('StopAt',-1.))
  path=custom(m,offset,dict(**pins,Seeds=add('TextureCoordinate',coordinate_index=1)),4)
  xyz=add('ComponentMask',r=True,g=True,b=True,a=False)
  level=add('ComponentMask',r=False,g=False,b=False,a=True)
  interp=add('VertexInterpolator')
  for dest in (xyz,level):api['send'](path,dest,'')
  api['send'](level,interp,'')
  wire(m,xyz,'WORLD_POSITION_OFFSET')
  wire(m,custom(m,tint,dict(Tex=Tex,P=P)),'EMISSIVE_COLOR')
  wire(m,custom(m,alpha,dict(**pins,Body=body,Bright=interp),1),'OPACITY')
  setp(m,two_sided=True)
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 return k
